"""Initial native images, single-call generation and unchanged functional pipeline."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.codex_agents import CodexBuilder, CodexFixer
from factory.finishing import snapshot
from factory.provider import CodexProvider, ImageHandoffUnsupported
from factory.runner import ROOT, copy_starter, main, run
from factory.screenshot_guided import scan_references
from test_contracts import REQUIREMENTS, checklist, suites
from test_product_media import png_bytes
from test_runner import Engineering, Runtime, Smoke
import test_screenshot_guided as screenshot_tests


class VisualFirstTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name).resolve()
        self.source = copy_starter(self.folder / 'source')
        self.refs = self.folder / 'references'
        self.refs.mkdir()
        for name in ('z.png', 'A.png', 'a2.png'):
            (self.refs / name).write_bytes(png_bytes())
        self.provider = Mock()
        self.provider.supports_images.return_value = True
        self.agent = CodexBuilder(self.provider, self.refs)
        self.requirements = self.folder / 'requirements.md'
        self.requirements.write_text(REQUIREMENTS)

    def build(self):
        with patch('factory.screenshot_guided.scan_references',
                   side_effect=lambda d, o: scan_references(d, o, screenshot_tests.fast_decoder)):
            self.agent.build(self.source, checklist(), REQUIREMENTS, self.folder / 'builder')
        return self.provider.invoke.call_args

    def map(self, references=None, source=None):
        rows = references or self.agent.references
        value = screenshot_tests.page_map()
        value['pages'][0]['page'] = 'USER / Account'
        value['pages'][0]['referenceFiles'] = [r['filename'] for r in rows]
        ((source or self.source) / 'frontend/screenshot-map.json').write_text(json.dumps(value))
        return value

    def test_all_images_order_hash_copy_and_only_one_initial_call(self):
        before = snapshot(self.refs)
        call = self.build()
        self.provider.invoke.assert_called_once()
        self.assertEqual(call.args[0], 'builder')
        self.assertEqual([r['filename'] for r in self.agent.references], ['A.png', 'a2.png', 'z.png'])
        self.assertEqual(call.kwargs['images'], [r['path'] for r in self.agent.references])
        for row in self.agent.references:
            self.assertEqual(Path(row['path']).read_bytes(), (self.refs / row['filename']).read_bytes())
            self.assertFalse(Path(row['path']).is_relative_to(self.source))
        self.assertEqual(snapshot(self.refs), before)
        self.assertFalse((self.source / 'frontend/src/config/ui-profile.json').exists())

    def test_effective_contract_has_modes_navigation_and_no_legacy_injection(self):
        prompt = self.build().args[1]
        for text in ('functional authority', 'visual authority', 'DIRECT_REPRODUCTION',
                     'GUIDED_ADAPTATION', 'DESIGN_LANGUAGE_EXTENSION', 'one coherent navigation system per role',
                     'No nested duplicate AppShells', 'frontend/screenshot-map.json', 'AUTHORIZATION CONTRACT',
                     'FUNCTIONAL FLOOR', 'real persistence', 'No AI-generated logos or images'):
            self.assertIn(text, prompt)
        for text in ('UI DNA', 'DIRECTORY', 'DISCOVERY', 'Copied template page map:',
                     'UI_PATTERNS.md', 'UI_PROFILES.md', 'Golden UI', 'preserve-exact-composition'):
            self.assertNotIn(text, prompt)

    def test_no_images_still_one_builder_no_legacy_selection(self):
        agent = CodexBuilder(self.provider)
        agent.build(self.source, checklist(), REQUIREMENTS, self.folder / 'builder')
        self.provider.invoke.assert_called_once()
        self.assertEqual(self.provider.invoke.call_args.kwargs, {})
        self.provider.supports_images.assert_not_called()

    def test_invalid_image_decode_rejected_before_provider(self):
        (self.refs / 'bad.png').write_bytes(b'not an image')
        with self.assertRaises((ValueError, RuntimeError)):
            self.agent.build(self.source, checklist(), REQUIREMENTS, self.folder / 'builder')
        self.provider.invoke.assert_not_called()

    def test_symlink_reference_rejected_before_provider(self):
        (self.refs / 'linked.png').symlink_to(self.refs / 'A.png')
        with self.assertRaises(ValueError):
            self.build()
        self.provider.invoke.assert_not_called()

    def test_unsupported_image_handoff_has_no_text_fallback(self):
        self.provider.supports_images.return_value = False
        with self.assertRaises(ImageHandoffUnsupported):
            self.build()
        self.provider.invoke.assert_not_called()

    def test_reference_mutation_fails_closed(self):
        self.provider.invoke.side_effect = lambda *a, **k: Path(k['images'][0]).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'reference images changed'):
            self.build()

    def test_reference_manifest_mutation_fails_closed(self):
        self.provider.invoke.side_effect = lambda *a, **k: (self.folder / 'builder/references.json').write_text('[]')
        with self.assertRaisesRegex(ValueError, 'reference manifest changed'):
            self.build()

    def test_fixer_cannot_use_image_role_handoff(self):
        with patch.object(CodexProvider, 'supports_images', return_value=True), \
                patch('factory.provider.subprocess.Popen') as spawn:
            with self.assertRaises(ImageHandoffUnsupported):
                CodexProvider().invoke('fixer', 'fixture', self.source, self.folder / 'fix', [],
                                       images=[self.refs / 'A.png'])
        spawn.assert_not_called()

    def test_real_provider_command_uses_all_native_image_flags_and_https(self):
        self.agent = CodexBuilder(CodexProvider(transport='https', max_attempts=1), self.refs)
        process = Mock(returncode=0)
        process.communicate.return_value = ('{"type":"turn.completed"}\n', '')
        with patch.object(CodexProvider, 'supports_images', return_value=True), \
                patch('factory.provider.resolve_executable', return_value='/fixture/codex'), \
                patch('factory.provider.subprocess.Popen', return_value=process) as spawn:
            self.build()
        spawn.assert_called_once()
        args = self.agent.usage[0]['command']
        self.assertEqual([args[i + 1] for i, arg in enumerate(args) if arg == '--image'],
                         [row['path'] for row in self.agent.references])
        self.assertIn('model_provider="factory_openai_https"', args)
        self.assertEqual(self.agent.usage[0]['transport'], 'https')
        self.assertEqual(self.agent.usage[0]['status'], 'PASS')

    def test_bounded_mapping_links_existing_source_and_real_browser_title(self):
        self.build()
        value = self.map()
        self.agent.validate_mapping(self.source, suites(), self.folder / 'builder')
        self.assertEqual(json.loads((self.folder / 'builder/screenshot-map.json').read_text()), value)
        value['pages'][0]['browserTest'] = 'not discovered'
        (self.source / 'frontend/screenshot-map.json').write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError, 'browser evidence'):
            self.agent.validate_mapping(self.source, suites(), self.folder / 'builder')

    def test_missing_or_unaccounted_mapping_fails_closed(self):
        self.build()
        with self.assertRaisesRegex(ValueError, 'screenshot-map'):
            self.agent.validate_mapping(self.source, suites(), self.folder / 'builder')
        value = self.map()
        value['pages'][0]['referenceFiles'].pop()
        (self.source / 'frontend/screenshot-map.json').write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError, 'Each reference'):
            self.agent.validate_mapping(self.source, suites(), self.folder / 'builder')

    def test_functional_fixer_uses_same_provider_without_profile_contract(self):
        agent = CodexFixer(self.provider)
        agent.fix(self.source, checklist(), REQUIREMENTS, {'api': {'ok': False}}, self.folder / 'fix')
        self.provider.invoke.assert_called_once()
        self.assertEqual(self.provider.invoke.call_args.args[0], 'fixer')
        prompt = self.provider.invoke.call_args.args[1]
        self.assertIn('screenshot-derived visual language', prompt)
        self.assertNotIn('UI DNA', prompt)
        self.assertNotIn('ui-profile.json', prompt)

    def test_runner_executes_functional_gates_without_second_visual_call(self):
        self.provider.invoke.side_effect = lambda *a, **k: self.map(source=a[2])
        runtime, smoke = Runtime(None, None), Smoke(None)
        with patch('factory.runner.preflight'), \
                patch('factory.screenshot_guided.scan_references',
                      side_effect=lambda d, o: scan_references(d, o, screenshot_tests.fast_decoder)), \
                patch('factory.screenshot_guided.adapt_ui') as stage, \
                patch('factory.finishing.finish_product') as finish:
            result = run(self.requirements, self.folder / 'run', self.agent,
                         engineering=Engineering(), runtime_factory=lambda *a: runtime,
                         smoke_factory=lambda *a: smoke)
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        self.provider.invoke.assert_called_once()
        stage.assert_not_called()
        finish.assert_not_called()
        self.assertEqual([c[0] for c in smoke.calls], ['api', 'browser', 'api', 'browser'])
        self.assertEqual((runtime.starts, runtime.stops), (1, 1))
        self.assertTrue(result['completeness']['ok'])
        self.assertIn('architecture', result)

    def test_combined_visual_paths_rejected_without_writes(self):
        for extra in ({'finisher': Mock()}, {'screenshot_guided_ui': Mock(), 'reference_directory': self.refs}):
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, 'Visual-First'):
                run(self.requirements, self.folder / 'run', self.agent, **extra)
        self.assertFalse((self.folder / 'run').exists())

    def test_public_runner_maintenance_requires_existing_source_even_without_builder_images(self):
        with self.assertRaisesRegex(ValueError, 'existing-source maintenance'):
            run(self.requirements, self.folder / 'run', CodexBuilder(self.provider),
                screenshot_guided_ui=Mock(), reference_directory=self.refs)
        self.assertFalse((self.folder / 'run').exists())
        self.provider.invoke.assert_not_called()

    def test_cli_first_generation_images_without_post_stage(self):
        with patch('factory.provider.resolve_executable'), \
                patch('factory.runner.run', return_value={'status': 'PASS'}) as execute, \
                patch('factory.runner.print_summary'), patch('builtins.print'):
            self.assertEqual(main([str(self.requirements), '--provider', 'codex',
                                   '--output', str(self.folder / 'run'), '--ui-references', str(self.refs),
                                   '--codex-transport', 'https']), 0)
        builder = execute.call_args.args[2]
        self.assertEqual(builder.reference_directory, self.refs)
        self.assertEqual(builder.provider.transport, 'https')
        self.assertIs(builder.provider, execute.call_args.kwargs['fixer'].provider)
        self.assertNotIn('screenshot_guided_ui', execute.call_args.kwargs)
        self.assertNotIn('finisher', execute.call_args.kwargs)

    def test_cli_rejects_ambiguous_existing_source_or_second_stage(self):
        common = [str(self.requirements), '--provider', 'codex', '--output', str(self.folder / 'run'),
                  '--ui-references', str(self.refs)]
        for options in (['--screenshot-guided-ui'], ['--finish-product'],
                        ['--existing-source', str(self.source)]):
            with self.subTest(options=options), patch('sys.stderr', io.StringIO()), \
                    patch('factory.runner.run') as execute, self.assertRaises(SystemExit) as error:
                main(common + options)
            self.assertEqual(error.exception.code, 2)
            execute.assert_not_called()

    def test_provider_failure_preserves_original_starter_and_skips_runtime(self):
        before = snapshot(ROOT / 'starter')
        self.provider.invoke.side_effect = RuntimeError('ambiguous receipt')
        runtime = Mock()
        with patch('factory.runner.preflight'), \
                patch('factory.screenshot_guided.scan_references',
                      side_effect=lambda d, o: scan_references(d, o, screenshot_tests.fast_decoder)):
            result = run(self.requirements, self.folder / 'run', self.agent,
                         engineering=Engineering(), runtime_factory=runtime)
        self.assertEqual(result['status'], 'FAIL')
        self.assertIn('ambiguous receipt', result['error'])
        runtime.assert_not_called()
        self.assertEqual(snapshot(ROOT / 'starter'), before)
