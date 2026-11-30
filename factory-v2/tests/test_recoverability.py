"""Generic gate behavior with real local processes and descriptor permissions."""
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

from factory.recoverability import read_only_file
from factory.runtime import SourceFailure
import test_build_repair as build_fixtures


class RecoverabilityTests(unittest.TestCase):
    execute = build_fixtures.BuildRepairRunnerTests.execute

    def setUp(self):
        build_fixtures.BuildRepairRunnerTests.setUp(self)
        # The runner and command receipts are real; only the build tools/runtime are fixtures.
        self.bin = self.folder / 'bin'
        self.bin.mkdir()
        self.marker = self.folder / 'repaired'
        script = '''
import json, os, pathlib, sys
p=pathlib.Path.cwd()
failed=not pathlib.Path(os.environ['REPAIRED']).exists() or os.environ.get('PERSIST_FAILURE')
frontend=p.name=='frontend'
if os.environ.get('INFRA'):
 print('Docker global OOM; containerd input/output error'); sys.exit(137)
if failed and frontend==bool(os.environ.get('FRONTEND_FAILURE')):
 if os.environ.get('PACKAGE_FAILURE') and not frontend:
  print('maven-surefire-plugin: Tests run: 1, Errors: 0, Failures: 0')
  print('[ERROR] Failed to execute goal maven-jar-plugin: unknown packaging configuration problem')
  sys.exit(1)
 if frontend:
  print('A previously unknown component transformation problem at src/View.vue:17')
 else:
  from xml.etree.ElementTree import Element,SubElement,ElementTree
  folder=p/'target/surefire-reports'; folder.mkdir(parents=True,exist_ok=True)
  suite=Element('testsuite',tests='1',errors='1',failures='0')
  case=SubElement(suite,'testcase',classname='sample.WorkflowTest',name='workflow')
  error=SubElement(case,'error',type=os.environ.get('ERROR_TYPE','java.lang.NullPointerException'),message='customer execution failed')
  error.text='at sample.WorkflowTest.workflow(WorkflowTest.java:26)'
  ElementTree(suite).write(folder/'TEST-sample.xml')
  print('maven-surefire-plugin: tests executed; Errors: 1')
 sys.exit(1)
if frontend:
 (p/'dist').mkdir(exist_ok=True); (p/'dist/index.html').write_text('controlled fixture')
print('fixture build passed')
'''
        for name in ('mvn', 'npm'):
            executable = self.bin / name
            executable.write_text('#!' + sys.executable + '\n' + script)
            executable.chmod(0o755)
        env = patch.dict(os.environ, {'PATH': str(self.bin) + os.pathsep + os.environ['PATH'], 'REPAIRED': str(self.marker)})
        env.start()
        self.addCleanup(env.stop)
        original = self.fixer.fix
        def fix(*args):
            original(*args)
            self.marker.write_text('one bounded fixture repair')
        self.fixer.fix = fix
        self.command = __import__('factory.process', fromlist=['command']).command

    def test_npe_with_current_surefire_evidence_reaches_fixer(self):
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('PASS', 1))
        value = self.fixer.inputs[0]['build']
        self.assertIn('NullPointerException', value['compilerLog'])
        self.assertIn('WorkflowTest.java:26', value['compilerLog'])
        self.assertEqual(value['failureCategory'], 'UNKNOWN')
        self.assertEqual(value['recoveryContext']['remainingRoundsAfterInvocation'], 1)
        first = result['firstFailure']
        self.assertEqual((first['category'], first['executionTrust'], first['repairMode']), ('UNKNOWN', 'TRUSTED', 'repair'))
        self.assertEqual((first['repairResult'], first['revalidationResult']), ('COMPLETED', 'PASS'))
        self.assertIsNone(result['finalBlocker'])
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser', 'api', 'browser'])
        self.builder.build.assert_not_called()

    def test_unknown_java_error_is_not_required_to_match_exception_whitelist(self):
        with patch.dict(os.environ, {'ERROR_TYPE': 'example.PreviouslyUnknownFailure'}):
            result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('PASS', 1))
        self.assertIn('PreviouslyUnknownFailure', self.fixer.inputs[0]['build']['compilerLog'])

    def test_unknown_frontend_failure_reaches_same_fixer(self):
        with patch.dict(os.environ, {'FRONTEND_FAILURE': 'yes'}):
            result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('PASS', 1))
        self.assertIn('unknown component', self.fixer.inputs[0]['build']['compilerLog'])

    def test_unknown_packaging_failure_after_passing_tests_can_reach_fixer(self):
        with patch.dict(os.environ, {'PACKAGE_FAILURE': 'yes'}):
            result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('PASS', 1))
        self.assertIn('packaging configuration', self.fixer.inputs[0]['build']['compilerLog'])

    def test_unknown_executed_browser_assertion_is_repairable(self):
        self.marker.write_text('build already valid')
        original = self.smoke.run
        def smoke(layer, tests, urls, output):
            value = original(layer, tests, urls, output)
            if layer == 'browser' and not self.fixer.calls:
                value.update(ok=False, failedTitles=[tests[0]['title']])
                value['tests'][0].update(status='FAIL', errors=['unrecognized visible readback assertion'])
            return value
        self.smoke.run = smoke
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('PASS', 1))
        self.assertEqual(result['firstFailure']['category'], 'UNKNOWN')

    def test_two_rounds_no_third_attempt_or_false_promotion(self):
        with patch.dict(os.environ, {'PERSIST_FAILURE': 'yes'}):
            result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('FAIL', 2, 2))
        self.assertEqual(result['firstFailure']['revalidationResult'], 'FAIL')
        self.assertEqual(self.fixer.inputs[1]['build']['recoveryContext']['previousAttempts'][0]['round'], 1)
        self.assertEqual(result['finalBlocker']['executionTrust'], 'TRUSTED')
        self.assertFalse(result['finalBlocker']['fixerEligible'])
        self.assertIn('budget exhausted', result['finalBlocker']['continuationReason'])
        self.assertFalse((self.folder / 'run/repair-3').exists())

    def test_confirmed_oom_or_filesystem_corruption_stops_without_fixer(self):
        with patch.dict(os.environ, {'INFRA': 'yes'}):
            result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('FAIL', 0))
        self.assertEqual(result['finalBlocker']['category'], 'ENVIRONMENT_FAILURE')

    def test_untrustworthy_provider_stops_no_second_call(self):
        self.fixer.fix = Mock(side_effect=RuntimeError('Provider receipt not trustworthy'))
        result = self.execute()
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(self.fixer.fix.call_count, 1)
        self.assertEqual(result['finalBlocker']['category'], 'PROVIDER_FAILURE')
        self.assertEqual(result['firstFailure']['repairResult'], 'FAILED')

    def test_missing_evidence_stops_with_explicit_diagnostic_limitation(self):
        self.engineering.build = Mock(side_effect=SourceFailure('unproven', {'build': {'ok': False, 'error': 'unproven'}}))
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('FAIL', 0, 0))
        self.assertEqual(result['finalBlocker']['executionTrust'], 'INSUFFICIENT')
        self.assertEqual(result['finalBlocker']['repairMode'], 'diagnostic-unavailable')
        self.assertIn('read-only Provider diagnosis unavailable', result['error'])

    def test_no_hidden_diagnosis_budget_after_one_repair(self):
        original = self.engineering.build
        def build(*args):
            if self.fixer.calls:
                raise SourceFailure('unproven', {'build': {'ok': False, 'error': 'no evidence'}})
            return original(*args)
        self.engineering.build = build
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('FAIL', 1, 1))
        self.assertEqual(result['firstFailure']['revalidationResult'], 'STOPPED')
        self.assertEqual(result['finalBlocker']['executionTrust'], 'INSUFFICIENT')

    def test_read_only_descriptor_rejects_writes_and_preserves_file(self):
        path = self.folder / 'owned.json'
        path.write_text('{"fixed": true}')
        with read_only_file(self.folder, path) as stream:
            self.assertEqual(json.load(stream), {'fixed': True})
            with self.assertRaises(OSError):
                os.write(stream.fileno(), b'bad')
        self.assertEqual(path.read_text(), '{"fixed": true}')
        self.assertTrue(path.exists())

    def test_read_only_inspection_rejects_unrelated_projects_and_symlinks(self):
        owned = self.folder / 'owned'
        owned.mkdir()
        unrelated = self.folder / 'unrelated'
        unrelated.mkdir()
        secret = unrelated / 'source.json'
        secret.write_text('{"private": true}')
        with self.assertRaises(ValueError):
            read_only_file(owned, secret)
        (owned / 'escape.json').symlink_to(secret)
        with self.assertRaises(OSError):
            read_only_file(owned, owned / 'escape.json')
        (owned / 'escape-dir').symlink_to(unrelated, target_is_directory=True)
        with self.assertRaises(OSError):
            read_only_file(owned, owned / 'escape-dir/source.json')
        self.assertEqual(secret.read_text(), '{"private": true}')

    def test_source_scope_violation_prevents_repair(self):
        target = self.folder / 'outside'
        target.write_text('preserve')
        def build(source, output):
            (source / 'backend/escape').symlink_to(target)
            raise SourceFailure('bad', {'build': {'ok': False, 'compilerLog': 'diagnostic'}})
        self.engineering.build = Mock(side_effect=build)
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('FAIL', 0))
        self.assertEqual(result['finalBlocker']['category'], 'INTEGRITY_FAILURE')
        self.assertEqual(target.read_text(), 'preserve')

    def test_existing_host_dependency_cache_alias_is_not_a_source_violation(self):
        cache = self.folder / 'host-cache'
        cache.mkdir()
        (cache / 'preserve.txt').write_text('unchanged')
        original = self.engineering.dependencies
        def dependencies(source, output):
            original(source, output)
            path = source / 'frontend/node_modules'
            if not path.exists():
                path.symlink_to(cache, target_is_directory=True)
        self.engineering.dependencies = dependencies
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('PASS', 1))
        self.assertEqual((cache / 'preserve.txt').read_text(), 'unchanged')

    def test_read_only_inspector_refuses_fifo_without_blocking(self):
        pipe = self.folder / 'not-evidence'
        os.mkfifo(pipe)
        with self.assertRaises(ValueError):
            read_only_file(self.folder, pipe)

    def test_missing_current_surefire_report_is_not_trusted_from_log_text(self):
        from factory.process import write_json
        def command(argv, cwd, log):
            value = {'command': list(argv), 'ok': False, 'exitCode': 1,
                     'timeout': False, 'stdout': 'maven-surefire-plugin: test failed', 'stderr': ''}
            write_json(log, value)
            return value
        self.command = command
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('FAIL', 0))
        self.assertEqual(result['finalBlocker']['executionTrust'], 'INSUFFICIENT')
        self.assertIn('missing current test reports', result['error'])
