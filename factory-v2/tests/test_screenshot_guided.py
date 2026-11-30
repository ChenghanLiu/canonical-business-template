"""Image-aware optional stage boundaries; synthetic fixtures and no inference."""
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.provider import CodexProvider, DEFAULT_TIMEOUTS, ImageHandoffUnsupported, resolve_executable
from factory.runner import ROOT, copy_starter, main, run
from factory.screenshot_guided import (MODES, ScreenshotGuidedUI, adapt_ui, captured,
                                      mapping, reference_paths, scan_references, writable)
from factory.finishing import snapshot
from test_contracts import REQUIREMENTS, checklist, suites
from test_finishing import FrontendEngineering, accepted
from test_product_media import png_bytes
from test_runner import Builder, Runtime, Smoke


def fast_decoder(data, mime, destination, evidence):
    # Only used for orchestration fixtures; real decoding is separately exercised.
    return dict(zip(('width', 'height'), struct.unpack('>II', data[16:24])))


def page_map(mode='GUIDED_ADAPTATION'):
    return {'pages': [{'page': 'Account', 'module': 'src/views/AccountView.vue', 'mode': mode,
                      'referenceFiles': [] if mode == 'DESIGN_LANGUAGE_EXTENSION' else ['01.png'],
                      'browserTest': suites()['browser'][0]['title'], 'adaptations': 'Existing account actions preserved'}],
            'uncoveredPages': ['Users'], 'unusedReferences':
            [{'file': '01.png', 'reason': 'Shared language extension'}] if mode == 'DESIGN_LANGUAGE_EXTENSION' else []}


class Adaptation:
    def __init__(self, edit=lambda frontend, inputs: None, mode='GUIDED_ADAPTATION'):
        self.edit, self.mode, self.calls, self.usage = edit, mode, [], []

    def adapt(self, frontend, requirements, inputs, references, evidence):
        self.calls.append((frontend, inputs, references))
        path = frontend / 'src/views/AccountView.vue'
        path.write_text(path.read_text() + '\n<!-- fixture presentation -->\n')
        (frontend / 'screenshot-map.json').write_text(json.dumps(page_map(self.mode)))
        self.edit(frontend, inputs)


class CaptureSmoke(Smoke):
    def run(self, layer, expected, urls, output):
        report = super().run(layer, expected, urls, output)
        if layer == 'browser':
            report['tests'][0]['attachments'] = [{'contentType': 'image/png',
                'body': base64.b64encode(png_bytes(1440, 900)).decode()}]
        return report


class ScreenshotStageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name).resolve()
        self.refs = self.folder / 'references'
        self.refs.mkdir()
        (self.refs / '01.png').write_bytes(png_bytes())
        self.source = copy_starter(self.folder / 'source')
        self.before = snapshot(self.source)
        self.engineering = FrontendEngineering()
        self.runtime = Runtime(None, None)
        self.smoke = CaptureSmoke(None)

    def execute(self, agent=None, **kwargs):
        return adapt_ui(self.source, checklist(), REQUIREMENTS, kwargs.pop('accepted', accepted()),
                        suites(), ['GET /fixture'], self.engineering, agent or Adaptation(), self.refs,
                        self.folder / 'stage', runtime_factory=lambda *a: self.runtime,
                        smoke_factory=lambda *a: self.smoke, validator=kwargs.pop('validator', fast_decoder), **kwargs)

    def test_success_validates_before_promotion_and_retains_functional_baseline(self):
        original_build = self.engineering.build_frontend
        def build(source, output):
            self.assertNotEqual(source, self.source)
            self.assertEqual(snapshot(self.source), self.before)
            return original_build(source, output)
        self.engineering.build_frontend = build
        result = self.execute()
        self.assertEqual(result['status'], 'PASS', result)
        self.assertEqual((result['promotion'], result['providerInvocations'], result['repairRounds']), ('PROMOTED', 1, 0))
        self.assertTrue(result['functionalBaselineRetained'])
        self.assertFalse(result['originalPreserved'])
        self.assertEqual((self.runtime.starts, self.runtime.stops, self.runtime.resets), (1, 1, 1))
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser'])
        self.assertTrue(Path(result['gallery']).is_file())
        for name, facts in self.before.items():
            if name != 'frontend/src/views/AccountView.vue':
                self.assertEqual(snapshot(self.source)[name], facts, name)
        self.assertFalse((self.source / 'frontend/screenshot-map.json').exists())

    def test_functional_pass_prerequisite_and_no_provider(self):
        agent = Adaptation()
        result = self.execute(agent, accepted={'status': 'FAIL'})
        self.assertEqual(result['failureClass'], 'FUNCTIONAL_REGRESSION_FAILED')
        self.assertEqual((agent.calls, result['providerInvocations'], self.runtime.starts), ([], 0, 0))

    def test_frontend_only_staging_excludes_backend_and_oracles(self):
        def inspect(frontend, inputs):
            self.assertFalse((frontend / 'backend').exists())
            self.assertFalse((frontend / 'smoke').exists())
            self.assertFalse(inputs.is_relative_to(frontend))
            self.assertEqual((inputs / 'requirements.md').read_text(), REQUIREMENTS)
            self.assertEqual(snapshot(self.source), self.before)
        self.assertEqual(self.execute(Adaptation(inspect))['status'], 'PASS')

    def test_protected_api_auth_router_package_and_media_edits_not_writable(self):
        for name in ('src/api/http.ts', 'src/stores/auth.ts', 'src/router/index.ts',
                     'src/config/uiDna.ts', 'package.json', 'public/reference.png',
                     'src/assets/reference.png', 'src/assets/real-photo.JPG',
                     'src/presentation/entity-media.ts', 'src/presentation/media-slots.json'):
            self.assertFalse(writable(name), name)
        self.assertTrue(writable('src/views/AccountView.vue'))
        self.assertTrue(writable('src/styles.css'))

    def test_protected_modification_rejected_without_promotion(self):
        result = self.execute(Adaptation(lambda f, i: (f / 'src/api/http.ts').write_text('changed')))
        self.assertEqual(result['failureClass'], 'PRESERVATION_FAILED')
        self.assertEqual(snapshot(self.source), self.before)
        self.assertEqual(self.engineering.frontend_builds, 0)

    def test_requirements_and_frozen_inputs_tampering_rejected(self):
        result = self.execute(Adaptation(lambda f, i: (i / 'requirements.md').write_text('changed')))
        self.assertEqual(result['failureClass'], 'PRESERVATION_FAILED')
        self.assertEqual(snapshot(self.source), self.before)

    def test_reference_tampering_rejected(self):
        result = self.execute(Adaptation(lambda f, i: (self.refs / '01.png').write_bytes(png_bytes(64, 64))))
        self.assertEqual(result['failureClass'], 'PRESERVATION_FAILED')
        self.assertEqual(snapshot(self.source), self.before)

    def test_frontend_build_gate_preserves_source(self):
        self.engineering.build_frontend = Mock(return_value={'ok': False})
        result = self.execute()
        self.assertEqual(result['failureClass'], 'FRONTEND_BUILD_FAILED')
        self.assertEqual((self.runtime.starts, snapshot(self.source)), (0, self.before))

    def test_reference_cannot_be_promoted_as_frontend_raster_asset(self):
        def edit(frontend, inputs):
            path = frontend / 'src/assets/reference.png'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((self.refs / '01.png').read_bytes())
        result = self.execute(Adaptation(edit))
        self.assertEqual(result['failureClass'], 'PRESERVATION_FAILED')
        self.assertEqual(snapshot(self.source), self.before)

    def test_missing_dependency_tool_is_environment_not_customer_build_failure(self):
        self.engineering.dependencies = Mock(side_effect=FileNotFoundError('npm unavailable'))
        result = self.execute()
        self.assertEqual((result['status'], result['failureClass']), ('BLOCKED', 'ENVIRONMENT_BLOCKED'))
        self.assertEqual(snapshot(self.source), self.before)

    def test_missing_image_decoder_is_environment_not_invalid_image(self):
        result = self.execute(validator=Mock(side_effect=FileNotFoundError('node unavailable')))
        self.assertEqual((result['status'], result['failureClass'], result['providerInvocations']),
                         ('BLOCKED', 'ENVIRONMENT_BLOCKED', 0))

    def test_api_regression_gate_preserves_source(self):
        self.smoke.api_failures = 1
        result = self.execute()
        self.assertEqual(result['failureClass'], 'FUNCTIONAL_REGRESSION_FAILED')
        self.assertEqual(snapshot(self.source), self.before)
        self.assertEqual(self.runtime.stops, 1)

    def test_browser_regression_gate_preserves_source(self):
        original = self.smoke.run
        def fail(layer, *args):
            report = original(layer, *args)
            if layer == 'browser':
                report['ok'] = False
            return report
        self.smoke.run = fail
        result = self.execute()
        self.assertEqual(result['failureClass'], 'BROWSER_REGRESSION_FAILED')
        self.assertEqual(snapshot(self.source), self.before)

    def test_functional_floor_gate_preserves_source(self):
        self.smoke.complete = Mock(return_value={'ok': False})
        result = self.execute()
        self.assertEqual(result['failureClass'], 'FUNCTIONAL_REGRESSION_FAILED')
        self.assertEqual(snapshot(self.source), self.before)

    def test_endpoint_contract_change_rejected(self):
        self.runtime.endpoints = Mock(return_value=['POST /changed'])
        self.assertEqual(self.execute()['failureClass'], 'PRESERVATION_FAILED')
        self.assertEqual(snapshot(self.source), self.before)

    def test_validation_backend_or_oracle_mutation_blocks_promotion(self):
        original = self.engineering.build_frontend
        def build(source, output):
            (source / 'backend/pom.xml').write_text('unauthorized backend mutation')
            (source / 'frontend/smoke/expectations.json').write_text('{}')
            return original(source, output)
        self.engineering.build_frontend = build
        result = self.execute()
        self.assertEqual(result['failureClass'], 'PRESERVATION_FAILED')
        self.assertEqual(snapshot(self.source), self.before)

    def test_missing_real_desktop_evidence_blocks_no_fabrication(self):
        self.smoke = Smoke(None)
        result = self.execute()
        self.assertEqual((result['status'], result['failureClass']), ('BLOCKED', 'ENVIRONMENT_BLOCKED'))
        self.assertEqual(snapshot(self.source), self.before)
        self.assertFalse((self.folder / 'stage/comparison.html').exists())

    def test_runtime_failure_blocks_and_cleans_owned_runtime(self):
        self.runtime.start = Mock(side_effect=RuntimeError('offline fixture'))
        result = self.execute()
        self.assertEqual(result['failureClass'], 'ENVIRONMENT_BLOCKED')
        self.assertEqual(self.runtime.stops, 1)

    def test_provider_failure_has_one_call_no_visual_retry(self):
        def fail(*args):
            raise RuntimeError('stream disconnected fixture')
        agent = Adaptation(fail)
        result = self.execute(agent)
        self.assertEqual(result['failureClass'], 'PROVIDER_FAILURE')
        self.assertEqual((len(agent.calls), result['providerInvocations'], result['repairRounds']), (1, 1, 0))
        self.assertEqual(snapshot(self.source), self.before)

    def test_image_unsupported_blocks_without_invocation(self):
        provider = Mock()
        provider.supports_images.return_value = False
        result = self.execute(ScreenshotGuidedUI(provider))
        self.assertEqual((result['status'], result['failureClass'], result['providerInvocations']),
                         ('BLOCKED', 'IMAGE_HANDOFF_UNSUPPORTED', 0))
        provider.invoke.assert_not_called()

    def test_promotion_rename_failure_rolls_back(self):
        rename = Path.rename
        def fail(path, target):
            if path == self.folder / 'stage/candidate/frontend':
                raise OSError('controlled promotion failure')
            return rename(path, target)
        with patch.object(Path, 'rename', fail):
            result = self.execute()
        self.assertEqual((result['status'], result['promotion']), ('FAIL', 'ROLLED_BACK'))
        self.assertEqual(snapshot(self.source), self.before)

    def test_capture_only_executed_passing_and_desktop_bounded(self):
        attachment = {'contentType': 'image/png', 'body': base64.b64encode(png_bytes(1440, 900)).decode()}
        report = {'tests': [{'title': 'failed', 'status': 'FAIL', 'executed': True, 'attachments': [attachment]},
                            {'title': 'skipped', 'status': 'PASS', 'executed': False, 'attachments': [attachment]},
                            {'title': 'real', 'status': 'PASS', 'executed': True, 'attachments': [attachment] * 10}]}
        rows = captured(report, self.folder / 'captures', fast_decoder)
        self.assertEqual(len(rows), 6)
        self.assertEqual({r['test'] for r in rows}, {'real'})

    def test_capture_path_escape_rejected(self):
        report = {'tests': [{'title': 'real', 'status': 'PASS', 'executed': True,
                            'attachments': [{'contentType': 'image/png', 'path': str(ROOT / 'README.md')}]}]}
        with self.assertRaises(ValueError):
            captured(report, self.folder / 'stage/captures', fast_decoder)


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name).resolve()
        self.refs = self.folder / 'references'
        self.refs.mkdir()

    def test_missing_and_empty_directory(self):
        for path in (self.folder / 'missing', self.refs):
            with self.subTest(path=path), self.assertRaises(ValueError):
                reference_paths(path)

    def test_count_size_and_empty_file_limits(self):
        for count, size in ((13, 20), (1, 8 * 1024 * 1024 + 1), (1, 0), (5, 7 * 1024 * 1024)):
            for old in self.refs.iterdir():
                old.unlink()
            for index in range(count):
                with (self.refs / f'{index}.png').open('wb') as f:
                    f.truncate(size)
            with self.subTest(count=count, size=size), self.assertRaises(ValueError):
                reference_paths(self.refs)

    def test_symlink_traversal_nested_directory_rejection(self):
        image = self.folder / 'actual.png'
        image.write_bytes(png_bytes())
        (self.refs / 'link.png').symlink_to(image)
        with self.assertRaises(ValueError):
            reference_paths(self.refs)
        (self.refs / 'link.png').unlink()
        (self.refs / '01.png').write_bytes(png_bytes())
        with self.assertRaises(ValueError):
            reference_paths(self.refs / '../references')
        (self.folder / 'linked').symlink_to(self.refs)
        with self.assertRaises(ValueError):
            reference_paths(self.folder / 'linked')
        (self.refs / 'nested').mkdir()
        with self.assertRaises(ValueError):
            reference_paths(self.refs)

    def test_order_hash_and_original_reference_preservation(self):
        for name in ('b.png', 'A.png', '01.png'):
            (self.refs / name).write_bytes(png_bytes())
        before = snapshot(self.refs)
        rows = scan_references(self.refs, self.folder / 'decoded', fast_decoder)
        self.assertEqual([r['filename'] for r in rows], ['01.png', 'A.png', 'b.png'])
        self.assertEqual({r['sha256'] for r in rows}, {hashlib.sha256(png_bytes()).hexdigest()})
        self.assertEqual(snapshot(self.refs), before)

    def test_corrupt_actual_decoding_rejected(self):
        (self.refs / 'bad.png').write_bytes(b'\x89PNG\r\n\x1a\nbroken')
        with self.assertRaises((ValueError, RuntimeError)):
            scan_references(self.refs, self.folder / 'decoded')

    def test_dimension_limits(self):
        (self.refs / 'small.png').write_bytes(png_bytes(1, 1))
        with self.assertRaises(ValueError):
            scan_references(self.refs, self.folder / 'decoded', fast_decoder)

    def test_actual_png_jpeg_webp_decode_without_network(self):
        script = """import {chromium} from './starter/frontend/node_modules/playwright/index.mjs';
const browser=await chromium.launch();try{const page=await browser.newPage();
console.log(JSON.stringify(await page.evaluate(()=>{const c=document.createElement('canvas');c.width=c.height=32;
c.getContext('2d').fillRect(0,0,32,32);return ['image/png','image/jpeg','image/webp'].map(m=>c.toDataURL(m));})));}
finally{await browser.close();}"""
        run = subprocess.run(['node', '--input-type=module', '-e', script], cwd=ROOT,
                             capture_output=True, text=True, timeout=20, check=True)
        for ext, encoded in zip(('png', 'jpg', 'webp'), json.loads(run.stdout)):
            (self.refs / ('image.' + ext)).write_bytes(base64.b64decode(encoded.split(',')[1]))
        rows = scan_references(self.refs, self.folder / 'decoded')
        self.assertEqual(len(rows), 3)
        self.assertEqual({(r['width'], r['height']) for r in rows}, {(32, 32)})

    def test_all_mapping_modes_require_real_modules_and_existing_tests(self):
        frontend = copy_starter(self.folder / 'source') / 'frontend'
        path = frontend / 'screenshot-map.json'
        for mode in MODES:
            path.write_text(json.dumps(page_map(mode)))
            self.assertEqual(mapping(path, [{'filename': '01.png'}], suites(), frontend)['pages'][0]['mode'], mode)
        value = page_map()
        value['pages'][0]['module'] = '../backend/application.java'
        path.write_text(json.dumps(value))
        with self.assertRaises(ValueError):
            mapping(path, [{'filename': '01.png'}], suites(), frontend)


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name).resolve()

    def test_native_cli_image_arguments_hashes_and_single_attempt(self):
        frontend = self.folder / 'workspace'
        frontend.mkdir()
        executable = self.folder / 'fake-cli'
        fixture = (ROOT / 'tests/fixtures/fake_codex.py').read_text()
        executable.write_text('#!' + sys.executable + '\n' + fixture)
        executable.chmod(0o755)
        (frontend / 'fake-settings.json').write_text(json.dumps({'modes': ['transport', 'ok']}))
        image = self.folder / 'reference.png'
        image.write_bytes(png_bytes())
        provider = CodexProvider(executable=executable)
        receipts = []
        with patch.object(provider, 'supports_images', return_value=True), self.assertRaises(RuntimeError):
            provider.invoke('finisher', 'image-aware fixture', frontend, self.folder / 'provider', receipts,
                            images=[image])
        self.assertEqual(len(receipts), 1)
        args = json.loads((frontend / 'fake-calls.json').read_text())[0]['args']
        self.assertEqual(args[args.index('--image') + 1], str(image))
        self.assertLess(args.index('--image'), args.index('-'))
        self.assertEqual(receipts[0]['imageInputs'][0]['sha256'], hashlib.sha256(image.read_bytes()).hexdigest())
        self.assertEqual(set(DEFAULT_TIMEOUTS), {'builder', 'fixer', 'finisher'})

    def test_local_capability_probe_cached_and_unsupported_fail_closed(self):
        provider = CodexProvider()
        with patch('factory.provider.resolve_executable', return_value='/fake/codex'), \
                patch('factory.provider.subprocess.run', return_value=Mock(returncode=0, stdout='  -i, --image <FILE>')) as probe:
            self.assertTrue(provider.supports_images())
            self.assertTrue(provider.supports_images())
            probe.assert_called_once()
        provider = CodexProvider()
        with patch.object(provider, 'supports_images', return_value=False), self.assertRaises(ImageHandoffUnsupported):
            provider.invoke('finisher', 'no text fallback', self.folder, self.folder / 'provider', [], images=['missing'])

    def test_stage_prompt_actual_images_no_profile_injection_single_call(self):
        frontend = self.folder / 'agent/frontend'
        frontend.mkdir(parents=True)
        (frontend / 'package.json').write_text('{}')
        inputs = self.folder / 'inputs'
        inputs.mkdir()
        image = inputs / '01.png'
        image.write_bytes(png_bytes())
        provider = Mock()
        provider.supports_images.return_value = True
        agent = ScreenshotGuidedUI(provider)
        agent.adapt(frontend, REQUIREMENTS, inputs, [{'path': str(image)}], self.folder / 'provider')
        call = provider.invoke.call_args
        self.assertEqual(call.args[0], 'finisher')
        self.assertEqual(call.kwargs['images'], [str(image)])
        prompt = call.args[1]
        for mode in MODES:
            self.assertIn(mode, prompt)
        self.assertNotIn('## Selected UI Profile', prompt)
        self.assertNotIn('UI_DNA.yaml', prompt)
        self.assertNotIn('data-ui-profile=', prompt)
        with self.assertRaises(RuntimeError):
            agent.adapt(frontend, REQUIREMENTS, inputs, [{'path': str(image)}], self.folder / 'provider')
        provider.invoke.assert_called_once()

    def test_cannot_invoke_on_customer_or_factory_workspace(self):
        provider = Mock()
        provider.supports_images.return_value = True
        with self.assertRaises(ValueError):
            ScreenshotGuidedUI(provider).adapt(ROOT / 'starter/frontend', REQUIREMENTS,
                                              self.folder / 'inputs', [], self.folder / 'provider')
        provider.invoke.assert_not_called()

    def test_installed_cli_renders_real_image_payload_locally_no_inference(self):
        image = self.folder / 'synthetic.png'
        image.write_bytes(png_bytes())
        second = self.folder / 'second.png'
        second.write_bytes(png_bytes(64, 32))
        home = self.folder / 'empty-codex-home'
        home.mkdir()
        env = dict(os.environ, CODEX_HOME=str(home))
        result = subprocess.run([resolve_executable(), 'debug', 'prompt-input', '--image', str(image), '--image', str(second),
                                 '-c', 'project_doc_max_bytes=0', 'Local fixture; no inference'],
                                cwd=self.folder, env=env, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        urls = []
        def find(value):
            if isinstance(value, dict):
                for k, v in value.items():
                    if k == 'image_url' and isinstance(v, str):
                        urls.append(v)
                    else:
                        find(v)
            elif isinstance(value, list):
                for v in value:
                    find(v)
        find(json.loads(result.stdout))
        self.assertEqual([base64.b64decode(url.split(',')[1]) for url in urls], [image.read_bytes(), second.read_bytes()])


class OptionalLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name).resolve()
        self.input = self.folder / 'requirements.md'
        self.input.write_text(REQUIREMENTS)
        self.runtime = Runtime(None, None)
        self.smoke = Smoke(None)

    def execute(self, **kwargs):
        builder = Builder()
        if kwargs.get('screenshot_guided_ui') is not None:
            original = self.folder / 'baseline'
            if not original.exists():
                copy_starter(original)
            kwargs['existing_source'] = original
            builder = None
        with patch('factory.runner.preflight'):
            return run(self.input, self.folder / 'run', builder, engineering=FrontendEngineering(),
                       runtime_factory=lambda *a: self.runtime, smoke_factory=lambda *a: self.smoke, **kwargs)

    def test_default_off_no_scan_no_stage_no_extra_calls(self):
        with patch('factory.screenshot_guided.scan_references', side_effect=AssertionError('must not scan')):
            result = self.execute()
        self.assertEqual(result['status'], 'PASS')
        self.assertNotIn('screenshotGuidedUI', result)
        self.assertNotIn('screenshotGuidedUISeconds', result['timing'])
        self.assertEqual((self.runtime.starts, self.runtime.stops, result['provider']), (1, 1, []))

    def test_failed_functional_acceptance_never_enters_stage(self):
        self.smoke.api_failures = 20
        with patch('factory.screenshot_guided.adapt_ui') as stage:
            result = self.execute(screenshot_guided_ui=Adaptation(), reference_directory=self.folder)
        self.assertEqual(result['status'], 'FAIL')
        stage.assert_not_called()

    def test_opt_in_runs_only_after_baseline_runtime_stops(self):
        def stage(*args, **kwargs):
            self.assertEqual(self.runtime.stops, 1)
            self.assertEqual(args[3]['status'], 'PASS')
            return {'status': 'BLOCKED', 'runtimeStarts': 0, 'error': 'controlled image unsupported'}
        with patch('factory.screenshot_guided.adapt_ui', side_effect=stage) as mocked:
            result = self.execute(screenshot_guided_ui=Adaptation(), reference_directory=self.folder)
        mocked.assert_called_once()
        self.assertEqual((result['status'], result['functionalStatus'], self.runtime.stops), ('FAIL', 'PASS', 1))

    def test_finisher_and_orphan_options_rejected_before_writes(self):
        for kwargs in ({'finisher': Mock(), 'screenshot_guided_ui': Adaptation(), 'reference_directory': self.folder},
                       {'screenshot_guided_ui': Adaptation()}, {'reference_directory': self.folder}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.execute(**kwargs)
        self.assertFalse((self.folder / 'run').exists())

    def test_cli_requires_opt_in_provider_references_and_rejects_finisher_combo(self):
        common = [str(self.input), '--output', str(self.folder / 'run')]
        for options in (['--screenshot-guided-ui'], ['--ui-references', str(self.folder)],
                        ['--screenshot-guided-ui', '--ui-references', str(self.folder)],
                        ['--screenshot-guided-ui', '--ui-references', str(self.folder), '--provider', 'codex', '--finish-product']):
            with self.subTest(options=options), patch('sys.stderr', io.StringIO()), self.assertRaises(SystemExit) as exc:
                main(common + options)
            self.assertEqual(exc.exception.code, 2)
        self.assertFalse((self.folder / 'run').exists())

    def test_cli_opt_in_reuses_provider_without_generation(self):
        copy_starter(self.folder / 'source')
        refs = self.folder / 'refs'
        refs.mkdir()
        (refs / '01.png').write_bytes(png_bytes())
        with patch('factory.runner.run', return_value={'status': 'PASS', 'durationSeconds': 0}) as execute, \
                patch('factory.runner.print_summary'), patch('builtins.print'):
            self.assertEqual(main([str(self.input), '--output', str(self.folder / 'run'), '--provider', 'codex',
                                   '--existing-source', str(self.folder / 'source'),
                                   '--screenshot-guided-ui', '--ui-references', str(refs)]), 0)
        stage = execute.call_args.kwargs['screenshot_guided_ui']
        self.assertIsNone(execute.call_args.args[2])
        self.assertIs(stage.provider, execute.call_args.kwargs['fixer'].provider)
        self.assertEqual(stage.provider.model, 'gpt-6.1-sol')

    def test_real_served_playwright_stage_and_owned_sequential_runtime(self):
        from test_playwright import FIXTURES, FixtureBuilder, FixtureEngineering, FixtureRuntime
        engineering = FixtureEngineering()
        engineering.build_frontend = lambda *a: {'ok': True, 'controlledStaticFixture': True}
        runtimes = []
        def runtime(source, output):
            self.assertTrue(all(r.stops == 1 for r in runtimes))
            instance = FixtureRuntime(source, output)
            runtimes.append(instance)
            return instance
        def edit(frontend, inputs):
            value = page_map()
            value['pages'][0]['browserTest'] = '@REQ-001 counter UI'
            (frontend / 'screenshot-map.json').write_text(json.dumps(value))
        refs = self.folder / 'refs'
        refs.mkdir()
        (refs / '01.png').write_bytes(png_bytes())
        original = copy_starter(self.folder / 'baseline')
        FixtureBuilder().build(original, None, None, None)
        with patch('factory.runner.preflight'), patch.dict(os.environ, {'FIXTURE_FAILURE': ''}):
            result = run(FIXTURES / 'requirements.md', self.folder / 'run', existing_source=original,
                         engineering=engineering, runtime_factory=runtime,
                         screenshot_guided_ui=Adaptation(edit), reference_directory=refs)
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        self.assertEqual(result['runtimeStarts'], 2)
        self.assertEqual([(r.starts, r.stops) for r in runtimes], [(1, 1), (1, 1)])
        self.assertTrue(all(not r.thread.is_alive() for r in runtimes))
        stage = result['screenshotGuidedUI']
        self.assertTrue(stage['browserSmoke']['ok'])
        self.assertTrue(stage['completeness']['ok'])
        self.assertEqual((stage['screenshots'][0]['width'], stage['screenshots'][0]['height']), (1440, 900))
        self.assertTrue(Path(stage['gallery']).is_file())


if __name__ == '__main__':
    unittest.main()
