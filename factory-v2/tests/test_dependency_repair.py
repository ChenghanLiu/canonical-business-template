"""Real subprocess receipts, local manifests and existing two-round orchestration."""
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from factory.dependencies import DependencyFailure, manifest_and_defect
from factory.runner import ROOT, LocalEngineering, copy_starter, run
from factory.runtime import SourceFailure
from test_autonomous_repair import RecordingFixer
from test_contracts import REQUIREMENTS
from test_runner import Builder, Runtime, Smoke


class DependencyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.source = copy_starter(self.folder / 'input')
        self.frontend = self.source / 'frontend'
        self.bin = self.folder / 'bin'
        self.bin.mkdir()
        self.calls = self.folder / 'calls.jsonl'
        executable = self.bin / 'npm'
        executable.write_text('''#!/usr/bin/env python3
import json, os, pathlib, sys
p = pathlib.Path.cwd()
a = sys.argv[1:]
with open(os.environ['NPM_TEST_CALLS'], 'a') as f:
    f.write(json.dumps({'argv': a, 'cwd': str(p), 'files': sorted(x.name for x in p.iterdir())}) + '\\n')
if a[0] == 'install':
    if os.environ.get('LOCK_FAIL'):
        print('npm error code ECONNRESET', file=sys.stderr); sys.exit(1)
    m = json.loads((p/'package.json').read_text())
    assert 'scripts' not in m
    (p/'package-lock.json').write_text(json.dumps({'lockfileVersion': 3, 'packages': {'': m}}))
    sys.exit(0)
if os.environ.get('NPM_TEST_ERROR'):
    print(os.environ['NPM_TEST_ERROR'], file=sys.stderr); sys.exit(1)
try:
    m = json.loads((p/'package.json').read_text())
    q = p/'npm-shrinkwrap.json'
    if not q.exists(): q = p/'package-lock.json'
    l = json.loads(q.read_text())
    assert l['lockfileVersion'] in (1, 2, 3)
    if l['lockfileVersion'] >= 2:
        assert all(l['packages'][''].get(k, {}) == m.get(k, {}) for k in ('dependencies','devDependencies','optionalDependencies'))
except Exception:
    print('npm error code EUSAGE\\nEXACT dependency diagnostic', file=sys.stderr); sys.exit(1)
''')
        executable.chmod(0o755)
        env = patch.dict(os.environ, {'PATH': str(self.bin) + os.pathsep + os.environ['PATH'],
                                     'NPM_TEST_CALLS': str(self.calls)})
        env.start()
        self.addCleanup(env.stop)
        self.engineering = LocalEngineering()
        self.real_path = os.pathsep.join(p for p in os.environ['PATH'].split(os.pathsep) if p != str(self.bin))

    def commands(self):
        return [json.loads(line) for line in self.calls.read_text().splitlines()] if self.calls.exists() else []

    def prepare(self, **kwargs):
        return self.engineering.dependencies(self.source, self.folder / 'logs', **kwargs)

    def missing(self):
        (self.frontend / 'package-lock.json').unlink()

    def test_missing_lock_customer_evidence_no_install_fallback(self):
        self.missing()
        with self.assertRaises(SourceFailure) as caught:
            self.prepare()
        value = caught.exception.failures['dependencies']
        self.assertIn('EXACT dependency diagnostic', value['diagnostics'])
        self.assertEqual(value['cwd'], str(self.frontend))
        self.assertTrue(Path(value['evidence']).exists())
        self.assertEqual([c['argv'][0] for c in self.commands()], ['ci'])

    def test_invalid_lock_and_mismatch_are_customer_defects(self):
        for contents in ('{broken', '{}', json.dumps({'lockfileVersion': 3, 'packages': {'': {}}})):
            with self.subTest(contents=contents):
                (self.frontend / 'package-lock.json').write_text(contents)
                with self.assertRaises(SourceFailure):
                    self.prepare()

    def test_invalid_manifest_is_customer_defect(self):
        (self.frontend / 'package.json').write_text('{broken')
        with self.assertRaises(SourceFailure):
            self.prepare()

    def test_valid_lock_no_resolution(self):
        self.assertTrue(self.prepare(resolve_lockfile=True)['ok'])
        self.assertEqual([c['argv'][0] for c in self.commands()], ['ci'])

    def test_shrinkwrap_precedence(self):
        lock = self.frontend / 'package-lock.json'
        (self.frontend / 'npm-shrinkwrap.json').write_bytes(lock.read_bytes())
        lock.write_text('{broken')
        self.assertTrue(self.prepare()['ok'])

    def test_missing_npm_fatal(self):
        with patch('factory.dependencies.command', side_effect=FileNotFoundError('npm')):
            with self.assertRaises(FileNotFoundError):
                self.prepare()

    def test_environment_wins_even_with_missing_lock_and_eusage(self):
        self.missing()
        for error in ('ECONNRESET', 'ENOTFOUND', 'E503', 'EACCES', 'EPERM', 'ENOSPC', 'EIO', 'ENOTCACHED', 'out of memory', 'containerd I/O error'):
            with self.subTest(error=error), patch.dict(os.environ, {'NPM_TEST_ERROR': 'EUSAGE ' + error}):
                with self.assertRaises(DependencyFailure) as caught:
                    self.prepare()
                self.assertEqual(caught.exception.category, 'ENVIRONMENT_FAILURE')

    def test_unknown_error_has_trusted_evidence_without_customer_attribution(self):
        for error in ('EUSAGE', 'unexpected npm problem'):
            with patch.dict(os.environ, {'NPM_TEST_ERROR': error}), self.assertRaises(SourceFailure) as caught:
                self.prepare()
            self.assertEqual(caught.exception.failures['dependencies']['failureCategory'], 'UNKNOWN')

    def test_timeout_and_abnormal_exit_never_become_customer_repair(self):
        self.missing()
        for options in ({'timeout': True}, {'exitCode': 137}):
            receipt = dict(command=['npm', 'ci'], stdout='', stderr='npm error code EUSAGE',
                           ok=False, timeout=False, exitCode=1)
            receipt.update(options)
            with patch('factory.dependencies.command', return_value=receipt), self.assertRaises(DependencyFailure) as caught:
                self.prepare()
            self.assertEqual(caught.exception.category, 'ENVIRONMENT_FAILURE')

    def test_controlled_resolution_is_isolated_script_disabled_then_ci(self):
        self.missing()
        manifest = (self.frontend / 'package.json').read_bytes()
        (self.frontend / '.npmrc').write_text('registry=https://untrusted.invalid')
        self.assertTrue(self.prepare(resolve_lockfile=True)['ok'])
        calls = self.commands()
        self.assertEqual([c['argv'][0] for c in calls], ['install', 'ci'])
        self.assertIn('--package-lock-only', calls[0]['argv'])
        self.assertIn('--ignore-scripts', calls[0]['argv'])
        self.assertIn('--registry=https://registry.npmjs.org', calls[0]['argv'])
        self.assertNotIn('.npmrc', calls[0]['files'])
        self.assertNotEqual(calls[0]['cwd'], str(self.frontend))
        self.assertFalse(Path(calls[0]['cwd']).exists())
        self.assertEqual((self.frontend / 'package.json').read_bytes(), manifest)
        self.assertIsNone(manifest_and_defect(self.frontend)[1])

    def test_unsupported_local_dependency_is_not_resolved(self):
        self.missing()
        path = self.frontend / 'package.json'
        value = json.loads(path.read_text())
        value['dependencies']['unsafe'] = 'file:../../elsewhere'
        path.write_text(json.dumps(value))
        with self.assertRaises(SourceFailure):
            self.prepare(resolve_lockfile=True)
        self.assertEqual([c['argv'][0] for c in self.commands()], ['ci'])

    def test_resolution_network_failure_keeps_lock_absent(self):
        self.missing()
        with patch.dict(os.environ, {'LOCK_FAIL': 'yes'}), self.assertRaises(DependencyFailure) as caught:
            self.prepare(resolve_lockfile=True)
        self.assertEqual(caught.exception.category, 'ENVIRONMENT_FAILURE')
        self.assertFalse((self.frontend / 'package-lock.json').exists())

    def test_dependency_symlink_fails_integrity(self):
        self.missing()
        (self.frontend / 'package-lock.json').symlink_to(self.source / 'README.md')
        with self.assertRaises(DependencyFailure) as caught:
            self.prepare(resolve_lockfile=True)
        self.assertEqual(caught.exception.category, 'INTEGRITY_FAILURE')
        self.assertEqual(self.commands(), [])

    def execute(self, *, existing=False, fixer=None):
        requirements = self.folder / 'requirements.md'
        requirements.write_text(REQUIREMENTS)
        self.smoke, self.runtime = Smoke(None), Runtime(None, None)
        self.builds = 0
        def build(*args):
            self.builds += 1
            return {'backend': True, 'frontend': True}
        self.engineering.build = build
        builder = Builder()
        original_build = builder.build
        def missing_builder(source, *args):
            original_build(source, *args)
            (source / 'frontend/package-lock.json').unlink()
        builder.build = missing_builder
        if existing:
            self.missing()
        with patch('factory.runner.preflight'):
            return run(requirements, self.folder / 'run', None if existing else builder,
                       existing_source=self.source if existing else None, fixer=fixer,
                       engineering=self.engineering, runtime_factory=lambda *a: self.runtime,
                       smoke_factory=lambda *a: self.smoke)

    def test_missing_lock_reaches_fixer_and_full_acceptance(self):
        fixer = RecordingFixer()
        result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], result['repairRounds'], fixer.calls), ('PASS', 1, 1))
        self.assertIn('EXACT dependency diagnostic', fixer.inputs[0]['dependencies']['diagnostics'])
        self.assertEqual([c['argv'][0] for c in self.commands()], ['ci', 'install', 'ci'])
        self.assertEqual(self.builds, 1)
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser', 'api', 'browser'])
        self.assertEqual(result['firstFailure']['category'], 'CUSTOMER_CODE_DEFECT')
        self.assertTrue(result['firstFailure']['fixerInvoked'])
        self.assertIsNone(result['finalBlocker'])

    def test_existing_source_reuses_dependency_recovery_without_editing_original(self):
        result = self.execute(existing=True, fixer=RecordingFixer())
        self.assertEqual(result['status'], 'PASS')
        self.assertFalse((self.frontend / 'package-lock.json').exists())
        self.assertEqual(result['timing']['builderSeconds'], 0)

    def test_failed_dependency_repair_exhausts_two_rounds_no_promotion(self):
        fixer = RecordingFixer()
        original = fixer.fix
        def break_manifest(source, *args):
            original(source, *args)
            (source / 'frontend/package.json').write_text('{broken')
        fixer.fix = break_manifest
        result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, result['repairRounds']), ('FAIL', 2, 2))
        self.assertEqual(self.builds, 0)
        self.assertEqual(self.smoke.calls, [])
        self.assertEqual(result['finalBlocker']['stage'], 'dependencies')
        self.assertIn('budget exhausted', result['finalBlocker']['continuationReason'])

    def test_environment_after_customer_failure_preserves_distinct_blocker(self):
        fixer = RecordingFixer()
        original = fixer.fix
        def network_failure(*args):
            original(*args)
            os.environ['LOCK_FAIL'] = 'yes'
        fixer.fix = network_failure
        with patch.dict(os.environ):
            result = self.execute(fixer=fixer)
        self.assertEqual(result['firstFailure']['category'], 'CUSTOMER_CODE_DEFECT')
        self.assertEqual(result['finalBlocker']['category'], 'ENVIRONMENT_FAILURE')
        self.assertEqual(fixer.calls, 1)
        self.assertEqual(result['status'], 'FAIL')

    def test_unknown_dependency_failure_uses_only_bounded_fixer(self):
        fixer = RecordingFixer()
        with patch.dict(os.environ, {'NPM_TEST_ERROR': 'unexpected tool problem'}):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls), ('FAIL', 2))
        self.assertEqual(result['finalBlocker']['category'], 'UNKNOWN')

    def test_lock_repair_does_not_bypass_failed_customer_acceptance(self):
        fixer = RecordingFixer()
        original_run = Smoke.run
        def failing(smoke, *args):
            smoke.api_failures = 1
            return original_run(smoke, *args)
        with patch.object(Smoke, 'run', failing):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls), ('FAIL', 2))
        self.assertTrue(self.smoke.calls)
        self.assertEqual(result['firstFailure']['stage'], 'dependencies')
        self.assertNotEqual(result['finalBlocker']['stage'], 'dependencies')

    def test_dependencies_are_ready_before_rediscovery(self):
        original = Smoke.discover
        def discovered(smoke, folder):
            calls = self.commands()
            self.assertEqual(calls[-1]['argv'][0], 'ci')
            return original(smoke, folder)
        with patch.object(Smoke, 'discover', discovered):
            result = self.execute(fixer=RecordingFixer())
        self.assertEqual(result['status'], 'PASS')

    def test_pre_discovery_oracle_mutation_rejected(self):
        fixer = RecordingFixer()
        original = fixer.fix
        def tamper(source, *args):
            original(source, *args)
            (source / 'frontend/smoke/expectations.json').write_text('{}')
        fixer.fix = tamper
        result = self.execute(fixer=fixer)
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['finalBlocker']['category'], 'INTEGRITY_FAILURE')
        self.assertEqual(self.smoke.calls, [])

    def test_prompt_contract(self):
        text = (ROOT / 'prompts/builder.md').read_text()
        self.assertIn('valid lockfile matching package.json', text)
        self.assertIn('Host acceptance uses npm ci', text)

    def test_real_npm_offline_missing_lock_then_controlled_zero_dependency_resolution(self):
        if not shutil.which('npm', path=self.real_path):
            self.skipTest('Local npm unavailable')
        self.missing()
        (self.frontend / 'package.json').write_text(json.dumps({'name': 'dependency-routing-fixture', 'version': '1.0.0'}))
        with patch.dict(os.environ, {'PATH': self.real_path, 'npm_config_offline': 'true'}):
            with self.assertRaises(SourceFailure) as caught:
                self.prepare()
            self.assertIn('EUSAGE', caught.exception.failures['dependencies']['diagnostics'])
            self.assertTrue(self.prepare(resolve_lockfile=True)['ok'])
        resolution = json.loads((self.folder / 'logs/npm-lock-resolution.json').read_text())
        self.assertTrue(resolution['ok'])
        self.assertIsNone(manifest_and_defect(self.frontend)[1])
