"""Supported run-local CLI configuration, no inference or custom networking."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.provider import CodexProvider


class ProviderTransportTests(unittest.TestCase):
    def invoke(self, transport='auto', stdout='{"type":"turn.completed"}\n', exit_code=0, role='builder'):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / 'workspace'
            workspace.mkdir()
            process = Mock(returncode=exit_code)
            process.communicate.return_value = (stdout, '')
            receipts = []
            with patch('factory.provider.resolve_executable', return_value='/fixture/codex'), \
                    patch('factory.provider.subprocess.Popen', return_value=process) as spawn:
                try:
                    CodexProvider(executable='/fixture/codex', transport=transport, max_attempts=1).invoke(
                        role, 'Fixture', workspace, Path(temporary) / 'evidence', receipts)
                except RuntimeError:
                    pass
            spawn.assert_called_once()
            return receipts[0], spawn.call_args.kwargs

    def settings(self, receipt):
        args = receipt['command']
        return {args[i+1].split('=', 1)[0]: json.loads(args[i+1].split('=', 1)[1])
                for i in range(len(args)-1) if args[i] == '-c'}

    def test_default_transport_preserves_builtin_provider(self):
        receipt, _ = self.invoke()
        self.assertEqual(receipt['transport'], 'auto')
        self.assertNotIn('model_provider', self.settings(receipt))

    def test_https_propagates_only_supported_native_configuration(self):
        receipt, _ = self.invoke('https')
        settings = self.settings(receipt)
        self.assertEqual(settings['model_provider'], 'factory_openai_https')
        expected = {'name': 'OpenAI', 'wire_api': 'responses', 'requires_openai_auth': True, 'supports_websockets': False}
        self.assertEqual({k.removeprefix('model_providers.factory_openai_https.'): v
                          for k, v in settings.items() if k.startswith('model_providers.')}, expected)
        self.assertFalse(any(k.startswith('model_providers.openai.') for k in settings))
        self.assertNotIn('--disable', receipt['command'])

    def test_invalid_transport_rejected_without_process(self):
        for value in ('http', 'websocket', '', None, True, 'HTTPS'):
            with self.subTest(value=value), patch('factory.provider.subprocess.Popen') as spawn:
                with self.assertRaises(ValueError):
                    CodexProvider(transport=value)
                spawn.assert_not_called()

    def test_model_auth_and_sandbox_remain_unchanged(self):
        with patch.dict(os.environ, {'CODEX_MODEL': 'gpt-6.1-sol', 'FAKE_API_KEY': 'credential-canary'}):
            receipt, spawn = self.invoke('https')
        self.assertEqual(receipt['model'], 'gpt-6.1-sol')
        self.assertIn('--ignore-user-config', receipt['command'])
        self.assertEqual(receipt['sandbox'], 'workspace-write')
        self.assertNotIn('FAKE_API_KEY', spawn['env'])
        self.assertFalse(self.settings(receipt)['sandbox_workspace_write.network_access'])
        self.assertFalse(any('base_url' in k or 'env_key' in k or 'bearer_token' in k for k in self.settings(receipt)))

    def test_clean_completion_passes_under_https(self):
        self.assertEqual(self.invoke('https')[0]['status'], 'PASS')

    def test_transport_configuration_never_relaxes_errors(self):
        completion = {'type': 'turn.completed'}
        error = {'type': 'error', 'message': 'Reconnecting... (stream disconnected)'}
        failed = {'type': 'turn.failed', 'error': {'message': 'fatal'}}
        for events, code in (([error, completion], 0), ([error], 1), ([], 0),
                             ([completion, failed], 0), ([completion], 1),
                             (['...[truncated]...'], 0)):
            with self.subTest(events=events, code=code):
                stdout = '\n'.join(json.dumps(e) if isinstance(e, dict) else e for e in events)
                self.assertEqual(self.invoke('https', stdout, code)[0]['status'], 'FAIL')

    def test_legacy_roles_keep_model_and_configuration(self):
        for role in ('builder', 'fixer', 'finisher'):
            with self.subTest(role=role):
                receipt, _ = self.invoke('https', role=role)
                self.assertEqual(receipt['role'], role)
                self.assertEqual(receipt['model'], 'gpt-6.1-sol')
                self.assertEqual(receipt['status'], 'PASS')
