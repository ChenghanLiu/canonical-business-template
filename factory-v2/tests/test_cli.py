import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from factory import runner
from factory.codex_agents import CodexBuilder, CodexFixer
from factory.provider import DEFAULT_MODEL, CodexProvider
from test_contracts import REQUIREMENTS

ROOT = runner.ROOT


class CliTests(unittest.TestCase):
    def setUp(self):
        output = Path(os.environ.get('V2_CLI_TEST_OUTPUT', ROOT / 'validation'))
        output.mkdir(parents=True, exist_ok=True)
        self.folder = Path(tempfile.mkdtemp(prefix=self._testMethodName + '-', dir=output))
        if 'V2_CLI_TEST_OUTPUT' not in os.environ:
            self.addCleanup(shutil.rmtree, self.folder)
        self.requirements = self.folder / 'requirements with spaces.md'
        self.requirements.write_text(REQUIREMENTS)
        self.output = self.folder / 'run'

    def execute(self, *args, mode='success', model=None, literal=False, cwd=None):
        env = dict(os.environ, PYTHONPATH=str(ROOT), V2_CLI_TEST_CASE=mode)
        env.pop('CODEX_MODEL', None)
        if model is not None:
            env['CODEX_MODEL'] = model
        command = [sys.executable, '-B'] + (['-m', 'factory.runner'] if literal else [str(ROOT / 'tests/fixtures/cli_fixture.py')])
        result = subprocess.run(command + [str(a) for a in args], cwd=cwd or self.folder, env=env,
                                capture_output=True, text=True, timeout=15)
        (self.folder / ('command-' + str(len(list(self.folder.glob('command-*.json')))) + '.json')).write_text(
            json.dumps({'command': command + [str(a) for a in args], 'exitCode': result.returncode,
                        'stdout': result.stdout, 'stderr': result.stderr, 'controlledFixture': not literal}, indent=2))
        return result

    def normal(self, **kwargs):
        return self.execute(self.requirements, '--provider', 'codex', '--output', self.output, **kwargs)

    def test_missing_requirements_argument_exits_two_without_run(self):
        result = self.execute('--output', self.output, '--provider', 'codex', literal=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('requirements', result.stderr)
        self.assertFalse(self.output.exists())

    def test_nonexistent_or_directory_requirements_fail_before_provider(self):
        for path in (self.folder / 'absent.md', self.folder):
            result = self.execute(path, '--output', self.output, '--provider', 'codex', literal=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('FAIL: Requirements file', result.stderr)
            self.assertFalse(self.output.exists())

    def test_relative_path_success_uses_actual_module_cli_and_runner(self):
        result = self.execute(self.requirements.name, '--output', 'run', '--provider', 'codex')
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        saved = json.loads((self.output / 'result.json').read_text())
        self.assertEqual(saved['status'], 'PASS')
        self.assertIn('\nPASS\n', result.stdout)
        for text in (str(self.output), str(self.output / 'source'), str(self.output / 'result.json'),
                     'Repair rounds: 0', DEFAULT_MODEL, 'input_tokens=12', 'output_tokens=4'):
            self.assertIn(text, result.stdout)
        self.assertLess(len(result.stdout.splitlines()), 12)
        self.assertFalse(result.stdout.startswith('{'))
        events = json.loads((self.output / 'cli-fixture.json').read_text())
        self.assertEqual([e['event'] for e in events if e['event'] in ('api', 'browser')], ['api', 'browser', 'api', 'browser'])
        self.assertEqual([e['event'] for e in events].count('runtime-stop'), 1)
        self.assertTrue((self.output / 'source/controlled-customer.txt').is_file())
        self.assertFalse((ROOT / 'starter/controlled-customer.txt').exists())
        self.assertEqual((self.output / 'requirements.md').read_text(), self.requirements.read_text())

    def test_absolute_path_override_and_real_classes_with_controlled_repair(self):
        result = self.normal(mode='repair', model='gpt-6-astra')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        saved = json.loads((self.output / 'result.json').read_text())
        self.assertEqual(saved['repairRounds'], 1)
        self.assertEqual([r['model'] for r in saved['provider']], ['gpt-6-astra'] * 2)
        events = json.loads((self.output / 'cli-fixture.json').read_text())
        self.assertEqual([e['implementation'] for e in events if 'implementation' in e],
                         ['CodexBuilder', 'CodexFixer'])
        self.assertEqual([e['event'] for e in events].count('rebuild'), 1)
        self.assertIn('Repair rounds: 1', result.stdout)

    def test_pipeline_failure_exit_one_reports_result_reason_and_cleanup(self):
        result = self.normal(mode='failure')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('\nFAIL\n', result.stdout)
        self.assertIn('api smoke failed', result.stdout)
        self.assertIn(str(self.output / 'result.json'), result.stdout)
        saved = json.loads((self.output / 'result.json').read_text())
        self.assertEqual((saved['status'], saved['repairRounds']), ('FAIL', 2))
        events = json.loads((self.output / 'cli-fixture.json').read_text())
        self.assertEqual(events[-1]['event'], 'runtime-stop')

    def test_sigint_during_start_or_smoke_finalizes_and_exits_130(self):
        for mode in ('start-interrupt', 'smoke-interrupt'):
            self.output = self.folder / mode
            result = self.normal(mode=mode)
            self.assertEqual(result.returncode, 130, result.stderr + result.stdout)
            self.assertNotIn('Traceback', result.stderr)
            self.assertIn('Interrupted by operator', result.stdout)
            saved = json.loads((self.output / 'result.json').read_text())
            self.assertEqual(saved['status'], 'FAIL')
            self.assertTrue(saved['interrupted'])
            events = json.loads((self.output / 'cli-fixture.json').read_text())
            self.assertEqual([e['event'] for e in events].count('runtime-stop'), 1)

    def test_errors_reach_cleanup_and_remain_visible(self):
        for mode in ('start-error', 'smoke-error', 'cleanup-error'):
            self.output = self.folder / mode
            result = self.normal(mode=mode)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn('\nFAIL\n', result.stdout)
            self.assertIn('controlled', result.stdout)
            self.assertEqual(json.loads((self.output / 'cli-fixture.json').read_text())[-1]['event'], 'runtime-stop')
            self.assertEqual(json.loads((self.output / 'result.json').read_text())['status'], 'FAIL')

    def test_existing_output_is_not_overwritten(self):
        self.output.mkdir()
        (self.output / 'result.json').write_text('historical sentinel')
        result = self.normal(literal=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('already exists', result.stderr)
        self.assertEqual((self.output / 'result.json').read_text(), 'historical sentinel')

    def test_starter_output_is_rejected_before_any_mutation(self):
        result = self.execute(self.requirements, '--provider', 'codex', '--output', ROOT / 'starter/forbidden-cli-run', literal=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('outside factory-v2/starter', result.stderr)
        self.assertFalse((ROOT / 'starter/forbidden-cli-run').exists())

    def test_invalid_model_fails_without_invocation_or_result_fabrication(self):
        result = self.normal(literal=True, model='')
        self.assertEqual(result.returncode, 1)
        self.assertIn('CODEX_MODEL', result.stdout)
        self.assertIn('not written', result.stdout)
        self.assertFalse(self.output.exists())

    def test_production_selection_passes_real_instances_to_existing_runner(self):
        with patch.dict(os.environ, {'CODEX_MODEL': 'gpt-5.6-sol'}), \
             patch('factory.provider.resolve_executable', return_value='/controlled/codex'), \
             patch.object(CodexProvider, 'invoke', side_effect=AssertionError('No provider allowed')), \
             patch.object(runner, 'run', return_value={'status': 'PASS', 'durationSeconds': 0}) as run, \
             contextlib.redirect_stdout(io.StringIO()):
            code = runner.main([str(self.requirements), '--provider', 'codex', '--output', str(self.output)])
        self.assertEqual(code, 0)
        args, kwargs = run.call_args
        self.assertEqual(args[:2], (self.requirements.resolve(), self.output.resolve()))
        self.assertEqual(len(args), 3)
        self.assertIsInstance(args[2], CodexBuilder)
        self.assertIsInstance(kwargs['fixer'], CodexFixer)
        self.assertIs(args[2].provider, kwargs['fixer'].provider)
        self.assertEqual(args[2].provider.model, 'gpt-5.6-sol')
        run.assert_called_once()

    def test_existing_source_copies_input_and_skips_builder_in_actual_cli(self):
        source = runner.copy_starter(self.folder / 'input-source')
        (source / 'original.txt').write_text('preserve original')
        result = self.execute(self.requirements, '--provider', 'codex', '--existing-source', source,
                              '--output', self.output, mode='repair')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        saved = json.loads((self.output / 'result.json').read_text())
        self.assertEqual([r['role'] for r in saved['provider']], ['fixer'])
        self.assertEqual(saved['timing']['builderSeconds'], 0)
        self.assertFalse((self.output / 'builder').exists())
        self.assertEqual((self.output / 'source/original.txt').read_text(), 'preserve original')
        self.assertFalse((source / 'dist').exists())
        events = json.loads((self.output / 'cli-fixture.json').read_text())
        self.assertNotIn('builder', [e['event'] for e in events])
        self.assertEqual([e['event'] for e in events if e['event'] in ('api', 'browser')],
                         ['api', 'browser', 'api', 'api', 'browser', 'api', 'browser'])
        batches = [Path(e['path']).parent.name for e in events if e['event'] in ('api', 'browser')]
        self.assertEqual(batches, ['smoke', 'smoke', 'targeted', 'remaining', 'remaining', 'final-smoke', 'final-smoke'])

    def test_existing_source_argument_must_have_an_existing_directory(self):
        for args in (['--existing-source'], ['--existing-source', self.folder / 'missing'],
                     ['--existing-source', self.requirements]):
            result = self.execute(self.requirements, '--output', self.output, *args, literal=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(self.output.exists())

    def test_docker_unavailable_prevents_cli_builder(self):
        result = self.normal(mode='docker-unavailable')
        self.assertEqual(result.returncode, 1)
        self.assertIn('Docker daemon unavailable', result.stdout)
        saved = json.loads((self.output / 'result.json').read_text())
        self.assertEqual((saved['provider'], saved['repairRounds'], saved['runtimeStarts']), ([], 0, 0))
        self.assertFalse((self.output / 'source').exists())
        self.assertFalse((self.output / 'cli-fixture.json').exists())

    def test_unsupported_python_fails_before_importing_agents(self):
        code = "import runpy,sys; sys.version_info=(3,6,8); runpy.run_module('factory.runner',run_name='__main__')"
        result = subprocess.run([sys.executable, '-B', '-c', code], cwd=ROOT, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 1)
        self.assertIn('requires Python 3.11+', result.stderr)
        self.assertNotIn('Traceback', result.stderr)

    def test_finisher_opt_in_requires_codex_and_media_requires_finisher(self):
        for flags in (['--finish-product'], ['--product-media', 'selected.json']):
            result = self.execute(self.requirements, '--output', self.output, *flags, literal=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(self.output.exists())

    def test_finisher_cli_uses_configured_model_and_stays_optional(self):
        from factory.codex_agents import CodexProductFinisher
        with patch.dict(os.environ, {'CODEX_MODEL': 'operator-model-v1'}), \
             patch('factory.provider.resolve_executable', return_value='/controlled/codex'), \
             patch.object(CodexProvider, 'invoke', side_effect=AssertionError('No provider allowed')), \
             patch.object(runner, 'run', return_value={'status': 'PASS', 'durationSeconds': 0}) as run, \
             contextlib.redirect_stdout(io.StringIO()):
            code = runner.main([str(self.requirements), '--provider', 'codex', '--finish-product', '--output', str(self.output)])
        self.assertEqual(code, 0)
        agent = run.call_args.kwargs['finisher']
        self.assertIsInstance(agent, CodexProductFinisher)
        self.assertIs(agent.provider, run.call_args.args[2].provider)
        self.assertEqual(agent.provider.model, 'operator-model-v1')
