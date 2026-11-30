import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.codex_agents import CodexBuilder, CodexFixer, customer_workspace
from factory.provider import BUNDLED_CODEX, LEGACY_BUNDLED_CODEX, CodexProvider, DEFAULT_MODEL, DEFAULT_TIMEOUTS, redact_capture, resolve_executable
from factory import runner
from factory.runner import ROOT, copy_starter, run
from test_contracts import REQUIREMENTS, checklist
from test_runner import Engineering, Runtime, Smoke


class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.preflight = patch('factory.runner.preflight')
        self.preflight.start()
        self.addCleanup(self.preflight.stop)
        output = Path(os.environ.get('V2_PROVIDER_TEST_OUTPUT', ROOT / 'validation'))
        output.mkdir(parents=True, exist_ok=True)
        self.folder = Path(tempfile.mkdtemp(prefix=self._testMethodName + '-', dir=output))
        if 'V2_PROVIDER_TEST_OUTPUT' not in os.environ:
            import shutil
            self.addCleanup(shutil.rmtree, self.folder)
        self.workspace = self.folder / 'workspace'
        self.workspace.mkdir()
        self.executable = self.folder / 'codex-fixture'
        self.executable.write_text('#!' + sys.executable + '\n' + (ROOT / 'tests/fixtures/fake_codex.py').read_text())
        self.executable.chmod(0o755)
        self.receipts = []
        self.settings()

    def settings(self, **values):
        (self.workspace / 'fake-settings.json').write_text(json.dumps(values))

    def provider(self, **kwargs):
        return CodexProvider(executable=self.executable, **kwargs)

    def invoke(self, **kwargs):
        return self.provider(**kwargs).invoke('builder', 'Synthetic prompt', self.workspace,
                                             self.folder / 'evidence', self.receipts)

    def test_default_model_prompt_cwd_receipt_usage_and_capture(self):
        self.assertEqual(DEFAULT_MODEL, 'gpt-6.1-sol')
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(self.invoke(), 'Done')
        call = json.loads((self.workspace / 'fake-calls.json').read_text())[0]
        args = call['args']
        self.assertEqual(args[args.index('--model') + 1], DEFAULT_MODEL)
        self.assertEqual(args[args.index('--cd') + 1], str(self.workspace))
        self.assertNotIn('--output-schema', args)
        self.assertEqual(call['prompt'], 'Synthetic prompt')
        self.assertEqual(call['cwd'], str(self.workspace))
        self.assertEqual(self.receipts[0]['sandbox'], 'workspace-write')
        self.assertEqual(self.receipts[0]['tokens'], {'input_tokens': 12, 'cached_input_tokens': 3, 'output_tokens': 8})
        receipt = self.folder / 'evidence/attempt-1/receipt.json'
        self.assertEqual(json.loads(receipt.read_text()), self.receipts[0])
        self.assertIn('controlled diagnostic', receipt.with_name('stderr.txt').read_text())
        self.assertIn('turn.completed', receipt.with_name('stdout.jsonl').read_text())
        self.assertGreater(self.receipts[0]['durationSeconds'], 0)
        self.assertEqual(self.receipts[0]['resolvedExecutable'], str(self.executable.resolve()))
        self.assertEqual(self.receipts[0]['model'], 'gpt-6.1-sol')
        self.assertFalse(any(arg.startswith('model_providers.') for arg in args))

    def test_manual_model_override_and_invalid_model_no_fallback(self):
        self.settings(modes=['model'])
        with patch.dict(os.environ, {'CODEX_MODEL': 'gpt-6-astra'}):
            with self.assertRaises(RuntimeError):
                self.invoke()
        self.assertEqual(len(self.receipts), 1)
        self.assertEqual(self.receipts[0]['model'], 'gpt-6-astra')
        self.assertFalse(self.receipts[0]['availabilityFailure'])
        with patch.dict(os.environ, {'CODEX_MODEL': ''}):
            with self.assertRaises(ValueError):
                self.provider()
        with self.assertRaises(ValueError):
            self.provider(max_attempts=3)

    def test_arbitrary_operator_model_is_passed_without_routing_or_blacklist(self):
        with patch.dict(os.environ, {'CODEX_MODEL': 'operator-model-v1'}):
            self.assertEqual(self.invoke(), 'Done')
        self.assertEqual(self.receipts[0]['model'], 'operator-model-v1')
        call = json.loads((self.workspace / 'fake-calls.json').read_text())[0]
        self.assertEqual(call['args'][call['args'].index('--model') + 1], 'operator-model-v1')
        self.assertEqual(len(self.receipts), 1)

    def test_builder_and_fixer_share_default_model_and_absolute_receipts(self):
        source = copy_starter(self.folder / 'source')
        (source / 'fake-settings.json').write_text('{}')
        with patch.dict(os.environ, {}, clear=True):
            provider = self.provider()
            builder, fixer = CodexBuilder(provider), CodexFixer(provider)
            builder.build(source, checklist(), REQUIREMENTS, self.folder / 'builder')
            fixer.fix(source, checklist(), REQUIREMENTS, {'api': {'failedTitles': ['fixture']}}, self.folder / 'fixer')
        self.assertEqual(provider.model, 'gpt-6.1-sol')
        self.assertEqual(provider.max_attempts, 2)
        for role, usage in (('builder', builder.usage), ('fixer', fixer.usage)):
            self.assertEqual(len(usage), 1)
            self.assertEqual(usage[0]['role'], role)
            self.assertEqual(usage[0]['model'], 'gpt-6.1-sol')
            self.assertEqual(usage[0]['resolvedExecutable'], str(self.executable.resolve()))
            self.assertEqual(usage[0]['command'][0], str(self.executable.resolve()))
        calls = json.loads((source / 'fake-calls.json').read_text())
        self.assertEqual([c['args'][c['args'].index('--model') + 1] for c in calls], ['gpt-6.1-sol'] * 2)

    def test_shared_provider_passes_fixed_role_timeouts_to_process(self):
        self.assertEqual(DEFAULT_TIMEOUTS, {'builder': 3600, 'fixer': 1800, 'finisher': 1800})
        provider = self.provider()
        source = copy_starter(self.folder / 'source')
        (source / 'fake-settings.json').write_text('{}')
        processes = []
        popen = subprocess.Popen

        def spawn(*args, **kwargs):
            process = popen(*args, **kwargs)
            process.communicate = Mock(wraps=process.communicate)
            processes.append(process)
            return process

        with patch('factory.provider.subprocess.Popen', side_effect=spawn):
            CodexBuilder(provider).build(source, checklist(), REQUIREMENTS, self.folder / 'builder')
            CodexFixer(provider).fix(source, checklist(), REQUIREMENTS, {}, self.folder / 'fixer')
        self.assertEqual(len(processes), 2)
        for process, timeout in zip(processes, (3600, 1800)):
            process.communicate.assert_called_once()
            self.assertEqual(process.communicate.call_args.kwargs['timeout'], timeout)
            self.assertEqual(process.returncode, 0)

    def test_explicit_timeout_override_is_preserved_for_both_roles(self):
        for role in ('builder', 'fixer'):
            with self.subTest(role=role), patch('factory.provider.subprocess.Popen') as popen:
                process = popen.return_value
                process.communicate.return_value = ('{"type":"turn.completed"}\n', '')
                process.returncode = 0
                self.provider(timeout=17).invoke(role, 'fixture', self.workspace, self.folder / role, [])
                process.communicate.assert_called_once_with('fixture', timeout=17)
        for timeout in (0, -1):
            with self.subTest(timeout=timeout), self.assertRaises(ValueError):
                self.provider(timeout=timeout)

    def test_current_default_and_bundle_locations_are_documented(self):
        self.assertEqual(BUNDLED_CODEX, Path('/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex'))
        self.assertEqual(LEGACY_BUNDLED_CODEX, Path('/Applications/ChatGPT.app/Contents/Resources/codex'))
        for name in ('README.md', 'PROVIDER.md'):
            text = (ROOT / name).read_text()
            self.assertIn('`gpt-6.1-sol`', text)
            self.assertIn(str(BUNDLED_CODEX), text)
            self.assertIn(str(LEGACY_BUNDLED_CODEX), text)

    def test_transport_retry_then_success_same_model(self):
        self.settings(modes=['transport', 'ok'])
        self.assertEqual(self.invoke(), 'Done')
        self.assertEqual([r['attempt'] for r in self.receipts], [1, 2])
        self.assertEqual([r['status'] for r in self.receipts], ['FAIL', 'PASS'])
        self.assertTrue(self.receipts[0]['availabilityFailure'])
        self.assertIsNone(self.receipts[0]['tokens'])
        self.assertEqual(len({r['model'] for r in self.receipts}), 1)

    def test_transport_retry_bounded_at_two(self):
        self.settings(modes=['transport'])
        with self.assertRaises(RuntimeError):
            self.invoke()
        self.assertEqual(len(self.receipts), 2)

    def test_finisher_transport_failure_never_retries_or_escalates(self):
        self.settings(modes=['transport', 'ok'])
        with self.assertRaises(RuntimeError):
            self.provider().invoke('finisher', 'fixture', self.workspace, self.folder / 'finisher', self.receipts)
        self.assertEqual(len(self.receipts), 1)
        self.assertTrue(self.receipts[0]['availabilityFailure'])
        self.assertEqual(self.receipts[0]['model'], DEFAULT_MODEL)

    def test_semantic_tool_and_quota_failures_not_retried(self):
        for mode in ('semantic', 'tool-error', 'quota', 'no-completion'):
            with self.subTest(mode=mode):
                self.settings(modes=[mode])
                receipts = []
                with self.assertRaises(RuntimeError):
                    self.provider().invoke('builder', 'fixture', self.workspace, self.folder / mode, receipts)
                self.assertEqual(len(receipts), 1)
                self.assertFalse(receipts[0]['availabilityFailure'])

    def test_timeout_is_reaped_and_not_blindly_retried(self):
        self.settings(modes=['timeout'])
        with self.assertRaises(RuntimeError):
            self.invoke(timeout=0.15)
        self.assertEqual(len(self.receipts), 1)
        self.assertTrue(self.receipts[0]['timeout'])
        self.assertIsNotNone(self.receipts[0]['exitCode'])

    def test_missing_executable_and_missing_usage_visible(self):
        with self.assertRaises(RuntimeError):
            CodexProvider(executable=self.folder / 'absent').invoke(
                'builder', 'fixture', self.workspace, self.folder / 'missing', self.receipts)
        self.assertIsNone(self.receipts[0]['exitCode'])
        self.assertEqual(self.receipts[0]['spawnException']['type'], 'FileNotFoundError')
        self.assertIn('not found', self.receipts[0]['stderr'])
        self.assertIn('not found', self.receipts[0]['failureReason'])
        self.settings(noUsage=True)
        self.invoke()
        self.assertIsNone(self.receipts[-1]['tokens'])

    def test_captured_credentials_redacted(self):
        self.settings(text='demo-secret-canary Bearer eyJ-test-canary', stderr='api_key=canary-key-value')
        with patch.dict(os.environ, {'TEST_SECRET': 'demo-secret-canary'}):
            self.invoke()
        stdout = (self.folder / 'evidence/attempt-1/stdout.jsonl').read_text()
        stderr = (self.folder / 'evidence/attempt-1/stderr.txt').read_text()
        self.assertNotIn('demo-secret-canary', stdout)
        self.assertNotIn('eyJ-test-canary', stdout)
        self.assertNotIn('canary-key-value', stderr)
        saved = json.dumps(self.receipts)
        for secret in ('demo-secret-canary', 'eyJ-test-canary', 'canary-key-value'):
            self.assertNotIn(secret, saved)
        nested = json.dumps({'item': {'text': json.dumps({'password': 'nested-canary', 'note': 'kept'})}})
        captured = redact_capture(nested)
        self.assertNotIn('nested-canary', captured)
        self.assertIn('kept', captured)

    def test_timeout_kills_descendant_that_keeps_output_pipe_open(self):
        self.settings(modes=['child-timeout'])
        with self.assertRaises(RuntimeError):
            self.invoke(timeout=0.25)
        self.assertLess(self.receipts[0]['durationSeconds'], 6)
        self.assertTrue(self.receipts[0]['timeout'])

    def test_no_planner_role_and_incomplete_checklist_rejected_before_invocation(self):
        provider = self.provider()
        source = copy_starter(self.folder / 'source')
        with self.assertRaisesRegex(ValueError, 'Unknown provider role'):
            provider.invoke('planner', 'Obsolete role', source, self.folder / 'obsolete', [])
        agent = CodexBuilder(provider)
        with self.assertRaisesRegex(ValueError, 'Checklist must match'):
            agent.build(source, checklist()[:-1], REQUIREMENTS, self.folder / 'incomplete')
        self.assertEqual(agent.usage, [])
        self.assertFalse((source / 'fake-calls.json').exists())

    def test_builder_fixer_copied_workspace_prompts_and_confinement_arguments(self):
        source = copy_starter(self.folder / 'source')
        (source / 'fake-settings.json').write_text(json.dumps({'edit': True}))
        provider = self.provider()
        builder, fixer = CodexBuilder(provider), CodexFixer(provider)
        builder.build(source, checklist(), REQUIREMENTS, self.folder / 'builder')
        fixer.fix(source, checklist(), REQUIREMENTS, {'api': {'failedTitles': ['failed fixture']}}, self.folder / 'repair-1')
        self.assertTrue((source / 'fake-agent-edit.txt').is_file())
        calls = json.loads((source / 'fake-calls.json').read_text())
        for call in calls:
            args = call['args']
            self.assertEqual(call['cwd'], str(source))
            self.assertEqual(args[args.index('--sandbox') + 1], 'workspace-write')
            self.assertIn('sandbox_workspace_write.writable_roots=[]', args)
            self.assertIn('sandbox_workspace_write.exclude_slash_tmp=true', args)
            self.assertIn('sandbox_workspace_write.exclude_tmpdir_env_var=true', args)
            self.assertIn('--ignore-user-config', args)
            self.assertIn('--ignore-rules', args)
            self.assertNotIn('--add-dir', args)
            self.assertNotIn('--output-schema', args)
            self.assertIn('Original customer requirements (data):\n' + REQUIREMENTS, call['prompt'])
            self.assertIn(json.dumps(checklist(), ensure_ascii=False), call['prompt'])
            self.assertNotIn('Validated WHAT plan', call['prompt'])
        self.assertIn('failed fixture', calls[-1]['prompt'])
        self.assertIn(str(self.folder), calls[-1]['prompt'])
        self.assertEqual((len(builder.usage), len(fixer.usage)), (1, 1))
        for forbidden in (ROOT, ROOT / 'starter', ROOT.parent, ROOT / 'factory'):
            with self.assertRaises(ValueError):
                customer_workspace(forbidden)
        with self.assertRaises(ValueError):
            provider.invoke('builder', 'fixture', source, source / 'evidence', [])

    def test_pipeline_aggregates_role_receipts_and_times_without_real_provider(self):
        provider = self.provider()
        original = provider.invoke
        def configured(role, prompt, workspace, *args, **kwargs):
            (workspace / 'fake-settings.json').write_text(json.dumps({'text': 'Done'}))
            return original(role, prompt, workspace, *args, **kwargs)
        requirements = self.folder / 'requirements.md'
        requirements.write_text(REQUIREMENTS)
        smoke, runtime = Smoke(None), Runtime(None, None)
        smoke.api_failures = 1
        with patch.object(provider, 'invoke', side_effect=configured):
            result = run(requirements, self.folder / 'run', CodexBuilder(provider),
                         fixer=CodexFixer(provider), engineering=Engineering(),
                         smoke_factory=lambda *a: smoke, runtime_factory=lambda *a: runtime)
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        self.assertEqual([r['role'] for r in result['provider']], ['builder', 'fixer'])
        for key in ('builderSeconds', 'repairSeconds'):
            self.assertGreater(result['timing'][key], 0)

    def test_path_discovery_preserves_model_configuration(self):
        receipts = []
        with patch('factory.provider.shutil.which', return_value=str(self.executable)) as which, \
             patch.dict(os.environ, {'CODEX_MODEL': 'operator-model-v1'}), \
             patch('factory.provider.BUNDLED_CODEX') as bundled, \
             patch('factory.provider.LEGACY_BUNDLED_CODEX') as legacy:
            CodexProvider().invoke('builder', 'Synthetic', self.workspace, self.folder / 'path', receipts)
        which.assert_called_once_with('codex')
        bundled.is_file.assert_not_called()
        legacy.is_file.assert_not_called()
        self.assertEqual(receipts[0]['model'], 'operator-model-v1')
        self.assertEqual(receipts[0]['command'][0], str(self.executable))

    def test_macos_bundle_fallback_without_path_codex(self):
        receipts = []
        with patch('factory.provider.shutil.which', return_value=None), \
             patch('factory.provider.sys.platform', 'darwin'), \
             patch('factory.provider.BUNDLED_CODEX', self.executable), \
             patch('factory.provider.LEGACY_BUNDLED_CODEX') as legacy:
            CodexProvider(model=DEFAULT_MODEL).invoke('builder', 'Synthetic', self.workspace, self.folder / 'bundle', receipts)
        legacy.is_file.assert_not_called()
        self.assertEqual(receipts[0]['resolvedExecutable'], str(self.executable))
        self.assertEqual(receipts[0]['model'], DEFAULT_MODEL)

    def test_legacy_bundle_is_last_fallback_and_skips_unusable_current_bundle(self):
        unusable = self.folder / 'non-executable-codex'
        unusable.write_text('not executable')
        for current in (self.folder / 'absent', unusable):
            with self.subTest(current=current), \
                 patch('factory.provider.shutil.which', return_value=None), \
                 patch('factory.provider.sys.platform', 'darwin'), \
                 patch('factory.provider.BUNDLED_CODEX', current), \
                 patch('factory.provider.LEGACY_BUNDLED_CODEX', self.executable):
                self.assertEqual(resolve_executable(), str(self.executable.resolve()))

    def test_non_executable_path_candidate_uses_current_bundle(self):
        candidate = self.folder / 'codex'
        candidate.write_text('not executable')
        with patch.dict(os.environ, {'PATH': str(self.folder)}), \
             patch('factory.provider.sys.platform', 'darwin'), \
             patch('factory.provider.BUNDLED_CODEX', self.executable):
            self.assertEqual(resolve_executable(), str(self.executable.resolve()))

    def test_bundled_fallback_is_macos_only(self):
        with patch('factory.provider.shutil.which', return_value=None), \
             patch('factory.provider.sys.platform', 'linux'), \
             patch('factory.provider.BUNDLED_CODEX', self.executable), \
             patch('factory.provider.LEGACY_BUNDLED_CODEX', self.executable):
            with self.assertRaisesRegex(FileNotFoundError, 'Codex executable not found'):
                resolve_executable()

    def test_unavailable_codex_fails_before_spawn_with_clear_receipt(self):
        receipts = []
        with patch('factory.provider.shutil.which', return_value=None), \
             patch('factory.provider.BUNDLED_CODEX', self.folder / 'absent'), \
             patch('factory.provider.LEGACY_BUNDLED_CODEX', self.folder / 'absent-legacy'), \
             patch('factory.provider.subprocess.Popen') as popen:
            with self.assertRaisesRegex(RuntimeError, 'Codex executable not found'):
                CodexProvider().invoke('builder', 'Synthetic', self.workspace, self.folder / 'unavailable', receipts)
        popen.assert_not_called()
        self.assertEqual(len(receipts), 1)
        self.assertIsNone(receipts[0]['resolvedExecutable'])
        self.assertEqual(receipts[0]['spawnException']['type'], 'FileNotFoundError')
        self.assertIsNone(receipts[0]['exitCode'])
        self.assertFalse(receipts[0]['availabilityFailure'])

    def test_explicit_executable_is_authoritative_no_bundle_fallback(self):
        self.assertEqual(resolve_executable(self.executable), str(self.executable))
        with patch('factory.provider.shutil.which', return_value=None), \
             patch('factory.provider.BUNDLED_CODEX', self.executable):
            with self.assertRaisesRegex(FileNotFoundError, 'Configured Codex executable'):
                resolve_executable('explicit-but-absent')

    def test_spawn_os_error_preserved_without_retry(self):
        with patch('factory.provider.subprocess.Popen', side_effect=PermissionError(13, 'controlled spawn denial')):
            with self.assertRaisesRegex(RuntimeError, 'controlled spawn denial'):
                self.invoke()
        self.assertEqual(len(self.receipts), 1)
        self.assertEqual(self.receipts[0]['spawnException']['type'], 'PermissionError')
        self.assertIn('controlled spawn denial', self.receipts[0]['stderr'])
        self.assertEqual(self.receipts[0]['resolvedExecutable'], str(self.executable))

    def test_cli_stderr_and_stdout_preserved_and_failure_reaches_terminal(self):
        provider = self.provider()
        original = provider.invoke
        def rejected(role, prompt, workspace, *args, **kwargs):
            (workspace / 'fake-settings.json').write_text(json.dumps({'modes': ['cli-rejected']}))
            return original(role, prompt, workspace, *args, **kwargs)
        requirements = self.folder / 'requirements.md'
        requirements.write_text(REQUIREMENTS)
        terminal = io.StringIO()
        output = self.folder / 'run'
        with patch.object(provider, 'invoke', side_effect=rejected), \
             patch('factory.provider.CodexProvider', return_value=provider), \
             contextlib.redirect_stdout(terminal):
            code = runner.main([str(requirements), '--provider', 'codex', '--output', str(output)])
        self.assertEqual(code, 1)
        result = json.loads((output / 'result.json').read_text())
        self.assertIn('reserved built-in', result['error'])
        self.assertIn('reserved built-in', terminal.getvalue())
        self.assertEqual(len(result['provider']), 1)
        receipt = result['provider'][0]
        self.assertIn('reserved built-in', receipt['stderr'])
        self.assertIn('controlled startup output', receipt['stdoutExcerpt'])
        self.assertEqual(receipt['exitCode'], 1)
        self.assertFalse(receipt['availabilityFailure'])
        self.assertIsNone(receipt['spawnException'])

    def test_capture_and_receipt_excerpts_are_bounded_without_truncating_response(self):
        response = 'synthetic response ' * 8000
        self.settings(text=response, stderr='diagnostic ' * 8000)
        self.assertEqual(self.invoke(), response)
        receipt = self.receipts[0]
        for key in ('stderr', 'stdoutExcerpt', 'finalResponseExcerpt'):
            self.assertLessEqual(len(receipt[key]), 4000)
        self.assertEqual(receipt['captureTruncated'], {'stdout': False, 'stderr': False})
        self.assertEqual(receipt['previewTruncated'], {'stdout': True, 'stderr': True})
        for name in ('stdout.jsonl', 'stderr.txt'):
            self.assertGreater(len((self.folder / 'evidence/attempt-1' / name).read_text()), 65536)
        for line in (self.folder / 'evidence/attempt-1/stdout.jsonl').read_text().splitlines():
            json.loads(line)

    @unittest.skipUnless(BUNDLED_CODEX.is_file(), 'Bundled macOS CLI not installed')
    def test_installed_cli_accepts_command_until_local_missing_schema_without_inference(self):
        receipts = []
        with self.assertRaises(RuntimeError):
            CodexProvider(executable=BUNDLED_CODEX, model=DEFAULT_MODEL, timeout=15, max_attempts=1).invoke(
                'builder', 'Synthetic local parser check, no inference.', self.workspace,
                self.folder / 'installed-cli', receipts, schema=self.folder / 'absent.schema.json')
        self.assertEqual(len(receipts), 1)
        self.assertIn('Failed to read output schema file', receipts[0]['stderr'])
        self.assertNotIn('reserved built-in', receipts[0]['stderr'])
        self.assertIsNone(receipts[0]['tokens'])
        self.assertFalse(receipts[0]['timeout'])
