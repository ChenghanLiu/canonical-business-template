"""Native CLI transport wiring without executing a provider or customer pipeline."""
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from factory.provider import CodexProvider
from factory.runner import main


class CLITransportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.requirements = self.root / 'requirements.md'
        self.requirements.write_text('Fixture requirements')
        self.source = self.root / 'source with spaces'
        self.source.mkdir()
        self.common = [str(self.requirements), '--output', str(self.root / 'fresh run'),
                       '--provider', 'codex']

    def execute(self, options=(), model='gpt-6.1-sol'):
        with patch.dict(os.environ, {'CODEX_MODEL': model}), \
                patch('factory.provider.CodexProvider', wraps=CodexProvider) as construct, \
                patch.object(CodexProvider, 'invoke') as invoke, \
                patch('factory.provider.resolve_executable') as resolve, \
                patch('factory.runner.run', return_value={'status': 'PASS'}) as run, \
                patch('factory.runner.print_summary'), patch('builtins.print'):
            self.assertEqual(main(self.common + list(options)), 0)
        run.assert_called_once()
        construct.assert_called_once()
        resolve.assert_called_once()
        invoke.assert_not_called()
        self.assertFalse((self.root / 'fresh run').exists())
        return construct.call_args, run.call_args

    def test_default_auto_preserves_legacy_builder_and_fixer(self):
        construction, call = self.execute()
        self.assertEqual(construction.kwargs, {'transport': 'auto'})
        provider = call.args[2].provider
        self.assertEqual(provider.transport, 'auto')
        self.assertIs(provider, call.kwargs['fixer'].provider)
        self.assertEqual((provider.model, provider.timeout, provider.max_attempts),
                         ('gpt-6.1-sol', None, 2))
        self.assertIsNone(call.kwargs['existing_source'])
        self.assertNotIn('finisher', call.kwargs)
        self.assertNotIn('screenshot_guided_ui', call.kwargs)

    def test_explicit_https_reaches_shared_builder_and_fixer(self):
        construction, call = self.execute(['--codex-transport', 'https'])
        self.assertEqual(construction.kwargs, {'transport': 'https'})
        self.assertEqual(call.args[2].provider.transport, 'https')
        self.assertIs(call.args[2].provider, call.kwargs['fixer'].provider)

    def test_explicit_auto_is_compatible(self):
        construction, call = self.execute(['--codex-transport', 'auto'])
        self.assertEqual(construction.kwargs, {'transport': 'auto'})
        self.assertEqual(call.kwargs['fixer'].provider.transport, 'auto')

    def test_invalid_transport_rejected_before_any_execution(self):
        for value in ('http', 'HTTPS', 'websocket', ''):
            with self.subTest(value=value), patch('sys.stderr', io.StringIO()) as stderr, \
                    patch('factory.provider.CodexProvider') as provider, \
                    patch('factory.runner.run') as run, self.assertRaises(SystemExit) as error:
                main(self.common + ['--codex-transport', value])
            self.assertEqual(error.exception.code, 2)
            self.assertIn('invalid choice', stderr.getvalue())
            provider.assert_not_called()
            run.assert_not_called()

    def test_existing_source_screenshot_stage_shares_https_without_builder(self):
        with patch('factory.screenshot_guided.reference_paths', return_value=[]):
            construction, call = self.execute([
                '--existing-source', str(self.source), '--codex-transport', 'https',
                '--screenshot-guided-ui', '--ui-references', str(self.root)])
        self.assertEqual(construction.kwargs, {'transport': 'https'})
        self.assertIsNone(call.args[2])
        self.assertEqual(call.kwargs['existing_source'], self.source.resolve())
        provider = call.kwargs['fixer'].provider
        self.assertIs(provider, call.kwargs['screenshot_guided_ui'].provider)
        self.assertEqual(provider.transport, 'https')
        self.assertEqual(call.kwargs['reference_directory'], self.root)
        self.assertNotIn('finisher', call.kwargs)

    def test_optional_product_finisher_shares_https(self):
        _, call = self.execute(['--codex-transport', 'https', '--finish-product'])
        provider = call.args[2].provider
        self.assertIs(provider, call.kwargs['finisher'].provider)
        self.assertIs(provider, call.kwargs['fixer'].provider)
        self.assertEqual(provider.transport, 'https')

    def test_environment_model_selection_is_unchanged(self):
        for options in ([], ['--codex-transport', 'https']):
            with self.subTest(options=options):
                _, call = self.execute(options, model='fixture-model')
                self.assertEqual(call.args[2].provider.model, 'fixture-model')

    def test_existing_source_default_transport_skips_builder(self):
        _, call = self.execute(['--existing-source', str(self.source)])
        self.assertIsNone(call.args[2])
        self.assertEqual(call.kwargs['fixer'].provider.transport, 'auto')

    def test_help_exposes_choices_and_default_without_execution(self):
        with patch('sys.stdout', io.StringIO()) as stdout, \
                patch('factory.runner.run') as run, self.assertRaises(SystemExit) as error:
            main(['--help'])
        self.assertEqual(error.exception.code, 0)
        self.assertIn('--codex-transport {auto,https}', stdout.getvalue())
        self.assertIn('default: auto', ' '.join(stdout.getvalue().split()))
        run.assert_not_called()
