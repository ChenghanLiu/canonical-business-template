"""Explicit copied-source validation and preflight, without inference or Docker."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory import runner
from factory.codex_agents import CodexBuilder, CodexFixer
from factory.provider import CodexProvider
from test_contracts import REQUIREMENTS, checklist, suites
from test_runner import Builder, Engineering, Fixer, Runtime, Smoke


class ExistingSourceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=runner.ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.requirements = self.folder / 'requirements.md'
        self.requirements.write_text(REQUIREMENTS)
        self.original = runner.copy_starter(self.folder / 'input-source')
        (self.original / 'custom.txt').write_text('explicit input content')
        (self.original / 'frontend/node_modules').mkdir()
        (self.original / 'frontend/node_modules/cache.txt').write_text('exclude dependency cache')
        self.output = self.folder / 'validation-run'
        self.engineering, self.runtime, self.smoke = Engineering(), Runtime(None, None), Smoke(None)
        self.builder = Mock(spec=Builder)
        self.builder.usage = [{'historical': 'must not import this receipt'}]

    def execute(self, **kwargs):
        with patch.object(runner, 'preflight'):
            return runner.run(self.requirements, self.output, self.builder,
                              existing_source=kwargs.pop('existing_source', self.original),
                              engineering=self.engineering, runtime_factory=lambda *a: self.runtime,
                              smoke_factory=lambda *a: self.smoke, **kwargs)

    def digest(self):
        return {str(p.relative_to(self.original)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in self.original.rglob('*') if p.is_file()}

    def test_copied_source_original_requirements_checklist_and_shared_final_smoke(self):
        before = self.digest()
        result = self.execute()
        self.assertEqual(result['status'], 'PASS', result)
        self.builder.build.assert_not_called()
        self.assertEqual(result['provider'], [])
        self.assertFalse((self.output / 'builder').exists())
        self.assertEqual(result['timing']['builderSeconds'], 0)
        self.assertEqual((self.output / 'source/custom.txt').read_text(), 'explicit input content')
        self.assertFalse((self.output / 'source/frontend/node_modules').exists())
        self.assertEqual((self.output / 'requirements.md').read_text(), REQUIREMENTS)
        self.assertEqual(json.loads((self.output / 'checklist.json').read_text()), checklist())
        self.assertEqual(self.digest(), before)
        self.assertEqual(self.engineering.builds, 1)
        self.assertEqual((self.runtime.starts, self.runtime.stops, self.runtime.resets), (1, 1, 2))
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser', 'api', 'browser'])

    def test_fixer_edits_only_new_copy_and_requires_rebuild_and_final_smoke(self):
        before = self.digest()
        original = self.original
        output = self.output
        class EditingFixer(Fixer):
            def fix(self, source, items, requirements, failures, evidence):
                super().fix(source, items, requirements, failures, evidence)
                assert source == output / 'source' and source != original
                (source / 'custom.txt').write_text('corrected copy')
        fixer = EditingFixer()
        self.smoke.api_failures = 1
        result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], result['repairRounds'], fixer.calls), ('PASS', 1, 1))
        self.assertEqual((self.engineering.builds, self.runtime.rebuilds), (2, 1))
        self.assertEqual((self.output / 'source/custom.txt').read_text(), 'corrected copy')
        self.assertEqual(self.digest(), before)
        self.builder.build.assert_not_called()
        self.assertEqual([c[0] for c in self.smoke.calls][-2:], ['api', 'browser'])

    def test_stale_reports_are_ignored_and_missing_coverage_fails_before_build(self):
        (self.folder / 'result.json').write_text('{"status":"PASS"}')
        (self.folder / 'checklist.json').write_text('[]')
        self.smoke.discover = lambda output: {'api': [{'title': '@REQ-001 API'}],
                                             'browser': [{'title': '@REQ-001 UI'}]}
        fixer = Fixer()
        result = self.execute(fixer=fixer)
        self.assertIn('Missing requirement coverage', result['error'])
        self.assertEqual((self.engineering.builds, self.runtime.starts, fixer.calls), (0, 0, 0))
        self.assertEqual(json.loads((self.output / 'checklist.json').read_text()), checklist())

    def test_only_the_explicit_source_is_traversed(self):
        calls = []
        original = Path.rglob
        copied = self.output / 'source'
        owned = (copied / 'frontend/smoke', copied / 'smoke')
        def scoped(path, pattern):
            calls.append(path)
            self.assertIn(path, (self.original, copied / 'frontend/src', *owned))
            return original(path, pattern)
        with patch.object(Path, 'rglob', autospec=True, side_effect=scoped):
            self.assertEqual(self.execute()['status'], 'PASS')
        self.assertEqual(calls, [self.original, *owned, *owned, copied / 'frontend/src'])

    def test_explicit_source_required_and_missing_source_fails_without_writes(self):
        with self.assertRaisesRegex(ValueError, 'explicit existing_source'):
            runner.run(self.requirements, self.output)
        with self.assertRaisesRegex(ValueError, 'Source directory does not exist'):
            self.execute(existing_source=self.folder / 'absent')
        self.assertFalse(self.output.exists())
        self.builder.build.assert_not_called()

    def test_nested_destination_and_source_symlink_fail_without_original_mutation(self):
        self.output = self.original / 'forbidden'
        with self.assertRaisesRegex(ValueError, 'outside input source'):
            self.execute()
        self.assertFalse(self.output.exists())
        self.output = self.folder / 'validation-run'
        (self.original / 'linked.txt').symlink_to(self.requirements)
        result = self.execute()
        self.assertIn('source symlinks', result['error'])
        self.assertFalse((self.output / 'source').exists())
        self.builder.build.assert_not_called()

    def test_build_tool_or_runtime_failure_does_not_call_fixer(self):
        for point in ('build', 'start', 'smoke'):
            with self.subTest(point=point):
                self.output = self.folder / point
                fixer = Fixer()
                target, method = {'build': (self.engineering, 'build'), 'start': (self.runtime, 'start'),
                                  'smoke': (self.smoke, 'run')}[point]
                with patch.object(target, method, side_effect=RuntimeError('controlled prerequisite/tool failure')):
                    result = self.execute(fixer=fixer)
                self.assertEqual((result['status'], result['repairRounds'], fixer.calls), ('FAIL', 0, 0))

    def test_existing_mode_still_caps_repair_at_two_and_final_failure_is_fail(self):
        fixer = Fixer()
        self.smoke.api_failures = 9
        result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], result['repairRounds'], fixer.calls), ('FAIL', 2, 2))
        self.output = self.folder / 'final-failure'
        self.smoke.api_failures = 0
        normal = self.smoke.run
        def final_failure(layer, expected, urls, output):
            if 'final-smoke' in str(output):
                self.smoke.api_failures = 1
            return normal(layer, expected, urls, output)
        self.smoke.run = final_failure
        self.assertEqual(self.execute()['status'], 'FAIL')

    def test_cli_existing_mode_never_constructs_builder(self):
        with patch.object(CodexBuilder, '__init__', side_effect=AssertionError('Builder forbidden')), \
             patch.object(CodexProvider, 'invoke', side_effect=AssertionError('Inference forbidden')), \
             patch('factory.provider.resolve_executable', return_value='/controlled/codex'), \
             patch.object(runner, 'run', return_value={'status': 'PASS', 'durationSeconds': 0}) as run, \
             contextlib.redirect_stdout(io.StringIO()):
            code = runner.main([str(self.requirements), '--existing-source', str(self.original),
                                '--provider', 'codex', '--output', str(self.output)])
        self.assertEqual(code, 0)
        args, kwargs = run.call_args
        self.assertIsNone(args[2])
        self.assertEqual(kwargs['existing_source'], self.original)
        self.assertIsInstance(kwargs['fixer'], CodexFixer)

    def test_cli_existing_codex_mode_fails_before_fixer_when_codex_missing(self):
        with patch('factory.provider.resolve_executable', side_effect=FileNotFoundError('Codex executable not found')), \
             patch.object(CodexBuilder, '__init__') as builder, \
             patch.object(CodexFixer, '__init__') as fixer, \
             patch.object(CodexProvider, 'invoke') as invoke, \
             patch.object(runner, 'run') as run, contextlib.redirect_stdout(io.StringIO()) as terminal:
            code = runner.main([str(self.requirements), '--existing-source', str(self.original),
                                '--provider', 'codex', '--output', str(self.output)])
        self.assertEqual(code, 1)
        self.assertIn('Codex executable not found', terminal.getvalue())
        builder.assert_not_called()
        fixer.assert_not_called()
        invoke.assert_not_called()
        run.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_cli_provider_free_existing_source_does_not_require_codex(self):
        with patch('factory.provider.resolve_executable', side_effect=AssertionError('Codex lookup forbidden')) as resolve, \
             patch.object(CodexProvider, '__init__', side_effect=AssertionError('Provider construction forbidden')), \
             patch.object(runner, 'run', return_value={'status': 'PASS', 'durationSeconds': 0}) as run, \
             contextlib.redirect_stdout(io.StringIO()):
            code = runner.main([str(self.requirements), '--existing-source', str(self.original),
                                '--output', str(self.output)])
        self.assertEqual(code, 0)
        resolve.assert_not_called()
        self.assertIsNone(run.call_args.args[2])
        self.assertEqual(run.call_args.kwargs['existing_source'], self.original)


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=runner.ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.requirements = self.folder / 'input.md'
        self.requirements.write_text(REQUIREMENTS)
        self.builder = Mock(spec=Builder)
        self.builder.usage = []
        self.runtime, self.smoke = Runtime(None, None), Smoke(None)

    def execute(self):
        return runner.run(self.requirements, self.folder / 'run', self.builder,
                          engineering=Engineering(), runtime_factory=lambda *a: self.runtime,
                          smoke_factory=lambda *a: self.smoke)

    def test_daemon_failure_stops_fresh_run_before_builder(self):
        with patch('factory.runner.shutil.which', return_value='/controlled/tool'), \
             patch('factory.runner.checked', side_effect=RuntimeError('daemon down')) as checked:
            result = self.execute()
        self.assertIn('Docker daemon unavailable', result['error'])
        self.assertEqual((result['provider'], result['repairRounds'], self.runtime.starts), ([], 0, 0))
        self.assertEqual(checked.call_count, 1)
        self.assertEqual(checked.call_args.kwargs['timeout'], 10)
        self.builder.build.assert_not_called()

    def test_available_daemon_and_tools_allow_builder_after_bounded_checks(self):
        events = []
        def checked(argv, *args, **kwargs):
            events.append(argv[:2])
            self.assertLessEqual(kwargs['timeout'], 10)
            return {'ok': True}
        self.builder.build.side_effect = lambda *args: events.append('builder')
        with patch('factory.runner.shutil.which', return_value='/controlled/tool'), \
             patch('factory.runner.checked', side_effect=checked):
            result = self.execute()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(events, [['docker', 'info'], ['docker', 'compose'], 'builder'])

    def test_missing_required_executables_fail_before_builder(self):
        for name in ('docker', 'node', 'npm', 'java', 'mvn'):
            with self.subTest(name=name), patch('factory.runner.shutil.which', side_effect=lambda n: None if n == name else '/tool'), \
                 patch('factory.runner.checked') as checked:
                with self.assertRaisesRegex(RuntimeError, 'Docker daemon unavailable' if name == 'docker' else name):
                    runner.preflight(self.folder / name)
                checked.assert_not_called()

    def test_missing_compose_fails_before_builder(self):
        with patch('factory.runner.shutil.which', return_value='/controlled/tool'), \
             patch('factory.runner.checked', side_effect=[{'ok': True}, RuntimeError('plugin absent')]):
            result = self.execute()
        self.assertIn('Docker Compose unavailable', result['error'])
        self.builder.build.assert_not_called()

    def test_missing_codex_fails_cli_before_builder_or_run(self):
        with patch('factory.provider.resolve_executable', side_effect=FileNotFoundError('Codex executable not found')), \
             patch.object(CodexBuilder, '__init__') as builder, patch.object(runner, 'run') as run, \
             contextlib.redirect_stdout(io.StringIO()) as terminal:
            code = runner.main([str(self.requirements), '--provider', 'codex', '--output', str(self.folder / 'run')])
        self.assertEqual(code, 1)
        self.assertIn('Codex executable not found', terminal.getvalue())
        builder.assert_not_called()
        run.assert_not_called()
