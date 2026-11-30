"""Customer UI/build defects use the one existing, bounded Functional Fixer."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.codex_agents import CodexBuilder, CodexFixer
from factory.runner import ROOT, LocalEngineering, copy_starter, run
from factory.runtime import SourceFailure
from test_contracts import REQUIREMENTS
from test_runner import Engineering, Runtime, Smoke


class RecoverableRoutingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.requirements = self.folder / 'input.md'
        self.requirements.write_text(REQUIREMENTS)
        self.runtime, self.engineering, self.smoke = Runtime(None, None), Engineering(), Smoke(None)
        self.inputs = []
        self.provider = Mock()
        self.provider.invoke.side_effect = self.invoke
        self.builder, self.fixer = CodexBuilder(self.provider), CodexFixer(self.provider)
        self.repair = True

    def invoke(self, role, prompt, source, evidence, usage, **kwargs):
        view = source / 'frontend/src/views/AccountView.vue'
        if role == 'builder':
            view.write_text('<template><main><button>Save</button></main></template>')
        elif role == 'fixer':
            self.inputs.append(json.loads((evidence / 'failures.json').read_text()))
            self.assertIn('src/views/AccountView.vue:1', prompt)
            self.assertIn('unstyled native <button>', prompt)
            self.assertIn('ui-floor.json', prompt)
            if self.repair:
                view.write_text('<template><main><button class="customer-control">Save</button></main></template>')
        else:
            self.fail('Unexpected provider role: ' + role)

    def execute(self, **kwargs):
        with patch('factory.runner.preflight'):
            return run(self.requirements, self.folder / 'run', self.builder,
                       fixer=self.fixer, engineering=self.engineering,
                       runtime_factory=lambda *a: self.runtime,
                       smoke_factory=lambda *a: self.smoke, **kwargs)

    def test_real_builder_ui_failure_reaches_normal_fixer_and_full_validation(self):
        result = self.execute()
        self.assertEqual((result['status'], result['repairRounds']), ('PASS', 1))
        self.assertEqual([c.args[0] for c in self.provider.invoke.call_args_list], ['builder', 'fixer'])
        self.assertEqual(self.engineering.builds, 1)  # No expensive build before UI repair.
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser', 'api', 'browser'])
        self.assertTrue((self.folder / 'run/ui-floor.json').is_file())
        self.assertEqual(self.inputs[0]['uiFloor']['ok'], False)
        self.assertEqual((self.runtime.starts, self.runtime.stops), (1, 1))

    def test_persistent_ui_failure_exhausts_only_two_rounds_and_never_promotes(self):
        self.repair = False
        result = self.execute()
        self.assertEqual((result['status'], result['repairRounds'], len(self.inputs)), ('FAIL', 2, 2))
        self.assertEqual((self.engineering.builds, self.runtime.starts), (0, 0))
        self.assertFalse((self.folder / 'run/repair-3').exists())
        self.assertIn('UI floor regression', result['error'])

    def test_repaired_ui_cannot_bypass_final_acceptance_failure(self):
        original = self.smoke.run
        def final_failure(layer, tests, urls, output):
            if 'final-smoke' in output.parts:
                self.smoke.api_failures = 1
            return original(layer, tests, urls, output)
        self.smoke.run = final_failure
        result = self.execute()
        self.assertEqual((result['status'], result['repairRounds']), ('FAIL', 1))
        self.assertFalse(result['apiSmoke']['ok'])

    def test_existing_source_ui_check_and_repair_preserve_input(self):
        source = copy_starter(self.folder / 'accepted')
        view = source / 'frontend/src/views/AccountView.vue'
        view.write_text('<template><button>Save</button></template>')
        original = view.read_bytes()
        result = self.execute(existing_source=source)
        self.assertEqual((result['status'], result['repairRounds']), ('PASS', 1))
        self.assertEqual([c.args[0] for c in self.provider.invoke.call_args_list], ['fixer'])
        self.assertEqual(view.read_bytes(), original)

    def test_provider_timeout_capacity_auth_and_integrity_stop_before_fixer(self):
        for i, message in enumerate(('Untrustworthy receipt', 'Builder timeout', 'Selected model is at capacity',
                                     'Provider authentication failure', 'Builder reference images changed')):
            with self.subTest(message=message), tempfile.TemporaryDirectory(dir=self.folder) as directory:
                self.folder = Path(directory)
                self.provider.invoke.side_effect = RuntimeError(message)
                result = self.execute()
                self.assertEqual((result['status'], result['repairRounds']), ('FAIL', 0))
                self.assertEqual(self.inputs, [])
                self.assertEqual(self.engineering.builds, 0)
                self.assertIn(message, result['error'])
            self.folder = Path(self.temp.name)

    def test_source_integrity_violation_is_not_ui_repair(self):
        def break_source(role, prompt, source, *args, **kwargs):
            (source / 'frontend/src/api/http.ts').unlink()
        self.provider.invoke.side_effect = break_source
        result = self.execute()
        self.assertEqual((result['status'], result['repairRounds']), ('FAIL', 0))
        self.assertIn('infrastructure missing', result['error'])
        self.assertEqual(len(self.provider.invoke.call_args_list), 1)

    def test_unsafe_runtime_and_missing_infrastructure_never_reach_fixer(self):
        for message in ('Docker global OOM, exit 137', 'containerd input/output error', 'Docker daemon unavailable'):
            with self.subTest(message=message), tempfile.TemporaryDirectory(dir=self.folder) as directory:
                self.folder = Path(directory)
                self.provider.invoke.side_effect = lambda *a, **k: None  # Valid starter; no UI failure.
                self.runtime.start = Mock(side_effect=RuntimeError(message))
                result = self.execute()
                self.assertEqual((result['status'], result['repairRounds']), ('FAIL', 0))
                self.assertEqual(self.inputs, [])
                self.assertIn(message, result['error'])
            self.folder = Path(self.temp.name)

    def test_unrecognized_ui_parser_error_stops_without_repair(self):
        self.provider.invoke.side_effect = lambda *a, **k: None
        with patch('factory.runner.check_ui_floor', side_effect=ValueError('Invalid parser input')):
            result = self.execute()
        self.assertEqual((result['status'], result['repairRounds']), ('FAIL', 0))
        self.assertEqual(self.inputs, [])


class FrontendDiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def test_vite_customer_diagnostics_are_actionable_but_not_infrastructure(self):
        for text in (
            'error during build:\nCould not resolve "./absent" from "src/App.vue"',
            'error during build:\n[vite:vue] src/App.vue (3:2): Element is missing end tag.',
            'error during build:\nsrc/main.ts:4:8: ERROR: Unexpected token',
        ):
            def execute(argv, cwd, log):
                value = {'command': list(argv), 'ok': False, 'stdout': text, 'stderr': '', 'timeout': False, 'exitCode': 1}
                log.write_text(json.dumps(value))
                return value
            with self.subTest(text=text), patch('factory.runner.command', side_effect=execute), self.assertRaises(SourceFailure) as caught:
                LocalEngineering().compile(['npm', 'run', 'build'], self.folder, self.folder / 'receipt.json', 'frontend')
            self.assertIn('src/', caught.exception.failures['build']['compilerLog'])

    def test_mixed_compiler_and_resource_errors_fail_closed(self):
        for error in ('ENOSPC', 'Input/output error', 'OutOfMemoryError', 'ECONNRESET', 'containerd failed'):
            with self.subTest(error=error), patch('factory.runner.command', return_value={
                'ok': False, 'stdout': 'src/App.vue(4,7): error TS1005: missing token\n' + error,
                'stderr': '', 'timeout': False, 'exitCode': 1
            }), self.assertRaises(RuntimeError) as caught:
                LocalEngineering().compile(['npm', 'run', 'build'], ROOT, ROOT / 'validation/not-written.json', 'frontend')
            self.assertNotIsInstance(caught.exception, SourceFailure)
