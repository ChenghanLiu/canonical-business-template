"""Provider-free build routing at the real runner/Fixer boundary."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import xml.etree.ElementTree as ET

from factory.codex_agents import CodexFixer
from factory.process import write_json
from factory.runner import ROOT, LocalEngineering, copy_starter, run
from factory.runtime import SourceFailure
from factory.recoverability import RecoveryStop
from test_contracts import REQUIREMENTS, checklist
from test_autonomous_repair import RecordingFixer
from test_runner import Runtime, Smoke

JAVA = ('[ERROR] COMPILATION ERROR\n[ERROR] /copy/backend/src/main/java/App.java:[12,4] cannot find symbol\n'
        '[ERROR]   symbol: variable absent\n[ERROR] Failed to execute goal org.apache.maven.plugins:maven-compiler-plugin:compile')
SUREFIRE = ('[ERROR] ExampleTest.seed:55 expected: <true> but was: <false>\n'
            '[ERROR] Failed to execute goal org.apache.maven.plugins:maven-surefire-plugin:3.2.5:test '
            '(default-test): There are test failures.')


def receipt(text, argv=('mvn', '-B', 'clean', 'package'), **overrides):
    return dict({'command': list(argv), 'ok': False, 'exitCode': 1, 'timeout': False,
                 'durationSeconds': 0.01, 'stdout': text, 'stderr': ''}, **overrides)


def assertion_report(cwd, kind='failure', type_name='org.opentest4j.AssertionFailedError'):
    path = Path(cwd) / 'target/surefire-reports/TEST-example.ExampleTest.xml'
    path.parent.mkdir(parents=True, exist_ok=True)
    suite = ET.Element('testsuite', name='example.ExampleTest', tests='1', failures=str(int(kind == 'failure')),
                       errors=str(int(kind == 'error')))
    case = ET.SubElement(suite, 'testcase', classname='example.ExampleTest', name='seed')
    node = ET.SubElement(case, kind, type=type_name, message='expected: <true> but was: <false>')
    node.text = type_name + ': expected true\n\tat example.ExampleTest.seed(ExampleTest.java:55)'
    ET.ElementTree(suite).write(path, encoding='utf-8')
    return path


class BuildRoutingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.engineering = LocalEngineering()

    def compile(self, result, layer='backend', on_command=None):
        def execute(*args):
            if on_command:
                on_command()
            write_json(args[2], result)
            return result
        with patch('factory.runner.command', side_effect=execute):
            return self.engineering.compile(result['command'], self.folder, self.folder / 'build.json', layer)

    def test_java_syntax_missing_symbol_and_test_compile_are_repairable(self):
        for text in (JAVA, JAVA.replace('cannot find symbol', "';' expected"),
                     JAVA.replace('src/main/java', 'src/test/java').replace(':compile', ':testCompile')):
            with self.subTest(text=text), self.assertRaises(SourceFailure) as caught:
                self.compile(receipt(text))
            self.assertIn('App.java:[12,4]', caught.exception.failures['build']['compilerLog'])

    def test_frontend_typescript_vue_diagnostic_is_repairable(self):
        text = 'src/views/Editor.vue(15,9): error TS1005: expected token'
        with self.assertRaises(SourceFailure) as caught:
            self.compile(receipt(text, ['npm', 'run', 'build']), 'frontend')
        self.assertIn(text, caught.exception.failures['build']['compilerLog'])

    def test_actual_surefire_assertions_have_concise_file_line_command_evidence(self):
        noisy = '[INFO] harmless build noise\n' * 10000 + SUREFIRE
        with self.assertRaises(SourceFailure) as caught:
            self.compile(receipt(noisy), on_command=lambda: assertion_report(self.folder))
        build = caught.exception.failures['build']
        self.assertIn('ExampleTest.java:55', build['compilerLog'])
        self.assertIn('expected: <true> but was: <false>', build['compilerLog'])
        self.assertIn('TEST-example.ExampleTest.xml', build['compilerLog'])
        self.assertLessEqual(len(build['compilerLog']), 12000)
        self.assertNotIn('harmless build noise', build['compilerLog'])
        self.assertEqual(build['command'], ['mvn', '-B', 'clean', 'package'])
        self.assertEqual(build['cwd'], str(self.folder))
        self.assertEqual(json.loads(Path(build['evidence']).read_text())['stdout'], noisy)

    def test_compiler_diagnostics_are_bounded_not_last_noisy_log_tail(self):
        with self.assertRaises(SourceFailure) as caught:
            self.compile(receipt(JAVA + '\n' + '[INFO] after\n' * 20000))
        self.assertIn('cannot find symbol', caught.exception.failures['build']['compilerLog'])
        self.assertLessEqual(len(caught.exception.failures['build']['compilerLog']), 12000)

    def test_missing_maven_or_npm_executable_is_not_source_failure(self):
        for executable, layer in (('mvn', 'backend'), ('npm', 'frontend')):
            with self.subTest(executable=executable), patch('factory.runner.command', side_effect=FileNotFoundError(executable)):
                with self.assertRaises(RecoveryStop) as caught:
                    self.engineering.compile([executable], self.folder, self.folder / 'log.json', layer)
                self.assertEqual(caught.exception.category, 'ENVIRONMENT_FAILURE')

    def test_repository_cache_jdk_npm_tooling_and_timeout_are_not_repairable(self):
        for layer, text, extra in (
            ('backend', 'Could not resolve dependencies: repository unavailable', {}),
            ('backend', 'Could not transfer artifact: Network is unreachable', {}),
            ('backend', 'Could not create local repository .m2: Permission denied', {}),
            ('backend', 'Fatal error compiling: release version 21 not supported', {}),
            ('backend', JAVA, {'timeout': True}),
            ('backend', JAVA, {'exitCode': 137}),
            ('frontend', 'sh: vue-tsc: command not found', {}),
            ('frontend', 'npm error EACCES: permission denied, mkdir cache', {}),
            ('frontend', 'npm error ECONNRESET', {}),
        ):
            with self.subTest(text=text), self.assertRaises(RuntimeError) as caught:
                self.compile(receipt(text, **extra), layer)
            self.assertNotIsInstance(caught.exception, SourceFailure)

    def test_test_errors_or_jvm_failures_are_not_assertion_repairs(self):
        for kind, type_name in (('error', 'java.net.ConnectException'), ('failure', 'java.lang.OutOfMemoryError')):
            with self.subTest(kind=kind), self.assertRaises(RuntimeError) as caught:
                self.compile(receipt(SUREFIRE), on_command=lambda: assertion_report(self.folder, kind, type_name))
            self.assertNotIsInstance(caught.exception, SourceFailure)
        with self.assertRaises(RuntimeError) as caught:
            self.compile(receipt('maven-surefire-plugin: The forked VM terminated without properly saying goodbye'),
                         on_command=lambda: assertion_report(self.folder))
        self.assertNotIsInstance(caught.exception, SourceFailure)

    def test_missing_stale_or_malformed_xml_cannot_consume_repair(self):
        for mode in ('missing', 'stale', 'malformed'):
            if mode == 'stale':
                path = assertion_report(self.folder)
                os.utime(path, (1, 1))
            def prepare():
                if mode == 'malformed':
                    assertion_report(self.folder).write_text('<invalid')
            with self.subTest(mode=mode), self.assertRaises(RuntimeError) as caught:
                self.compile(receipt(SUREFIRE), on_command=prepare)
            self.assertNotIsInstance(caught.exception, SourceFailure)

    def test_mixed_assertions_and_environment_errors_fail_closed(self):
        def prepare():
            path = assertion_report(self.folder)
            tree = ET.parse(path)
            ET.SubElement(tree.getroot(), 'error', type='java.net.ConnectException')
            tree.write(path)
        with self.assertRaises(RuntimeError) as caught:
            self.compile(receipt(SUREFIRE), on_command=prepare)
        self.assertNotIsInstance(caught.exception, SourceFailure)

    def test_normal_fixer_receives_concrete_evidence_without_full_log(self):
        source = copy_starter(self.folder / 'source')
        with self.assertRaises(SourceFailure) as caught:
            self.compile(receipt(SUREFIRE), on_command=lambda: assertion_report(self.folder))
        provider = Mock()
        CodexFixer(provider).fix(source, checklist(), REQUIREMENTS, caught.exception.failures, self.folder / 'repair')
        args = provider.invoke.call_args.args
        self.assertEqual(args[0], 'fixer')
        self.assertIn('ExampleTest.java:55', args[1])
        self.assertIn('mvn', args[1])
        self.assertIn('expected: <true> but was: <false>', args[1])


class BuildRepairRunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.requirements = self.folder / 'input.md'
        self.requirements.write_text(REQUIREMENTS)
        self.original = copy_starter(self.folder / 'original')
        self.builder = Mock()
        self.fixer = RecordingFixer()
        self.runtime = Runtime(None, None)
        self.smoke = Smoke(None)
        self.smoke.complete = Mock(wraps=self.smoke.complete)
        self.engineering = LocalEngineering()
        self.engineering.dependencies = Mock()
        self.commands = []
        self.always_fail = False
        self.tool_error = None

    def command(self, argv, cwd, log):
        self.commands.append(argv)
        if self.tool_error:
            if isinstance(self.tool_error, Exception):
                raise self.tool_error
            result = receipt(self.tool_error, argv)
        elif argv[0] == 'mvn' and (self.always_fail or not self.fixer.calls):
            assertion_report(cwd)
            result = receipt(SUREFIRE, argv)
        else:
            result = receipt('', argv, ok=True, exitCode=0)
            if argv[0] == 'npm':
                (cwd / 'dist').mkdir(exist_ok=True)
                (cwd / 'dist/index.html').write_text('controlled build output')
        write_json(log, result)
        return result

    def execute(self, name='run', fixer=True):
        with patch('factory.runner.preflight'), patch('factory.runner.command', side_effect=self.command):
            return run(self.requirements, self.folder / name, self.builder, existing_source=self.original,
                       fixer=self.fixer if fixer else None, engineering=self.engineering,
                       runtime_factory=lambda *a: self.runtime, smoke_factory=lambda *a: self.smoke)

    def test_assertion_to_existing_fixer_rebuild_completeness_and_final_smoke(self):
        result = self.execute()
        self.assertEqual((result['status'], result['repairRounds'], self.fixer.calls), ('PASS', 1, 1))
        self.builder.build.assert_not_called()
        self.assertEqual(sum(c[0] == 'mvn' for c in self.commands), 2)
        self.assertEqual((self.runtime.starts, self.runtime.rebuilds, self.runtime.stops), (1, 0, 1))
        self.assertEqual(self.smoke.complete.call_count, 2)
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser', 'api', 'browser'])
        self.assertIn('ExampleTest.java:55', self.fixer.inputs[0]['build']['compilerLog'])
        self.assertTrue(result['completeness']['ok'])

    def test_persistent_assertions_stop_after_two_calls_without_builder_or_runtime(self):
        self.always_fail = True
        result = self.execute()
        self.assertEqual((result['status'], result['repairRounds'], self.fixer.calls), ('FAIL', 2, 2))
        self.assertEqual(sum(c[0] == 'mvn' for c in self.commands), 3)
        self.assertEqual(self.runtime.starts, 0)
        self.assertFalse((self.folder / 'run/repair-3').exists())
        self.builder.build.assert_not_called()

    def test_environment_and_missing_executable_do_not_invoke_fixer(self):
        for i, error in enumerate((FileNotFoundError('mvn'), 'Could not resolve dependencies: repository unavailable',
                                   'Permission denied: .m2/cache', 'sh: npm: command not found')):
            self.tool_error = error
            result = self.execute(str(i))
            self.assertEqual((result['status'], result['repairRounds'], self.fixer.calls), ('FAIL', 0, 0))
        self.assertEqual(self.runtime.starts, 0)
        self.smoke.complete.assert_not_called()

    def test_absent_fixer_does_not_consume_round(self):
        result = self.execute(fixer=False)
        self.assertEqual((result['status'], result['repairRounds'], self.fixer.calls), ('FAIL', 0, 0))

    def test_frontend_build_failure_reaches_fixer_then_rebuilds_all_gates(self):
        def frontend_command(argv, cwd, log):
            self.commands.append(argv)
            text = 'src/views/Editor.vue(15,9): error TS1005: expected token'
            failed = argv[0] == 'npm' and not self.fixer.calls
            result = receipt(text if failed else '', argv, ok=not failed, exitCode=1 if failed else 0)
            if argv[0] == 'npm' and not failed:
                (cwd / 'dist').mkdir(exist_ok=True)
                (cwd / 'dist/index.html').write_text('controlled build output')
            write_json(log, result)
            return result
        self.command = frontend_command
        result = self.execute()
        self.assertEqual((result['status'], result['repairRounds'], self.fixer.calls), ('PASS', 1, 1))
        self.assertIn('Editor.vue(15,9)', self.fixer.inputs[0]['build']['compilerLog'])
        self.assertEqual(sum(c[0] == 'mvn' for c in self.commands), 2)
        self.assertEqual(sum(c[0] == 'npm' for c in self.commands), 2)
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser', 'api', 'browser'])

    def test_new_completeness_failure_can_use_only_remaining_round(self):
        self.smoke.complete.side_effect = [
            {'ok': False, 'missing': {'endpoints': ['DELETE /api/items/{id}']}},
            {'ok': True}, {'ok': True}]
        result = self.execute()
        self.assertEqual((result['status'], result['repairRounds'], self.fixer.calls), ('PASS', 2, 2))
        self.assertEqual(self.fixer.inputs[1]['completeness']['missing']['endpoints'], ['DELETE /api/items/{id}'])
        self.assertEqual((self.runtime.starts, self.runtime.rebuilds), (1, 1))
        self.builder.build.assert_not_called()
