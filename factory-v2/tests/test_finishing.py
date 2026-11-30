"""Provider-free presentation boundary and orchestration regressions."""
import base64
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.codex_agents import CodexProductFinisher
from factory.finishing import require_functional_pass, screenshots_from, snapshot
from factory.runner import ROOT, copy_starter, run
from factory.process import checked
from test_contracts import REQUIREMENTS
from test_runner import Builder, Engineering, Fixer, Runtime, Smoke
from test_product_media import png_bytes


def accepted():
    return {'status': 'PASS', 'completeness': {'ok': True}, **{
        layer + 'Smoke': {'ok': True, 'tests': [{'title': layer, 'status': 'PASS', 'executed': True}]}
        for layer in ('api', 'browser')}}


class FrontendEngineering(Engineering):
    def __init__(self):
        super().__init__()
        self.frontend_builds = 0

    def build_frontend(self, source, output):
        self.frontend_builds += 1
        return {'ok': True, 'controlledFixture': True}


class FrontendRuntime(Runtime):
    def rebuild_frontend(self):
        self.rebuilds += 1


class Finisher:
    def __init__(self, edit=lambda frontend, inputs: None):
        self.edit, self.calls, self.usage = edit, [], []

    def finish(self, frontend, result, requirements, inputs, screenshots, evidence):
        require_functional_pass(result)
        self.calls.append((frontend, inputs, screenshots))
        self.edit(frontend, inputs)


class FinishingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.input = self.folder / 'requirements.md'
        self.input.write_text(REQUIREMENTS)
        self.engineering = FrontendEngineering()
        self.runtime = FrontendRuntime(None, None)
        self.smoke = Smoke(None)
        self.fixer = Fixer()

    def execute(self, finisher, **kwargs):
        output = self.folder / ('run-' + str(len(list(self.folder.glob('run-*')))))
        with patch('factory.runner.preflight'):
            return run(self.input, output, Builder(), fixer=self.fixer, finisher=finisher,
                       engineering=self.engineering, runtime_factory=lambda *a: self.runtime,
                       smoke_factory=lambda *a: self.smoke, **kwargs)

    def test_cannot_finish_failed_or_unexecuted_acceptance(self):
        for key in ('status', 'completeness', 'apiSmoke', 'browserSmoke'):
            value = accepted()
            value[key] = 'FAIL' if key == 'status' else {'ok': False}
            with self.subTest(key=key), self.assertRaises(ValueError):
                require_functional_pass(value)
        value = accepted()
        value['browserSmoke']['tests'][0]['executed'] = False
        with self.assertRaises(ValueError):
            require_functional_pass(value)
        self.smoke.api_failures = 20
        finisher = Finisher()
        result = self.execute(finisher)
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(finisher.calls, [])
        self.assertNotIn('productFinisher', result)

    def test_one_post_pass_call_frontend_only_build_no_backend_acceptance_repeat(self):
        def edit(frontend, inputs):
            path = frontend / 'src/App.vue'
            path.write_text(path.read_text() + '\n<!-- presentation fixture -->\n')
        finisher = Finisher(edit)
        result = self.execute(finisher)
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        stage = result['productFinisher']
        self.assertEqual((stage['status'], stage['repairRounds'], len(finisher.calls)), ('PASS', 0, 1))
        self.assertEqual((self.engineering.builds, self.engineering.frontend_builds), (1, 1))
        self.assertEqual([c[0] for c in self.smoke.calls].count('api'), 2)
        self.assertEqual([c[0] for c in self.smoke.calls].count('browser'), 3)
        self.assertEqual((self.runtime.starts, self.runtime.rebuilds, self.runtime.stops), (1, 1, 1))
        self.assertTrue(stage['backendUnchanged'])
        self.assertEqual(result['functionalStatus'], 'PASS')
        self.assertEqual(self.fixer.calls, 0)

    def test_frontend_writable_backend_and_truth_outside_provider_scope(self):
        finisher = Finisher()
        result = self.execute(finisher)
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        frontend, inputs, _ = finisher.calls[0]
        source = Path(result['output'])
        self.assertFalse((source / 'backend').is_relative_to(frontend))
        self.assertFalse(inputs.is_relative_to(frontend))
        self.assertFalse((frontend / 'smoke').exists())
        for relative in ('requirements.md', 'checklist.json', 'operations.json', 'endpoint-inventory.json',
                         'frontend/smoke/expectations.json', 'docs/ENGINEERING_STARTER.md'):
            self.assertTrue((inputs / relative).is_file(), relative)
        self.assertTrue((frontend / 'src/views/AccountView.vue').is_file())
        references = inputs / 'docs/product-references'
        manifest = json.loads((references / 'manifest.json').read_text())
        self.assertEqual(len(manifest['references']), 6)
        for row in manifest['references']:
            self.assertTrue((references / row['source']).is_file())
            self.assertTrue((references / row['desktop']).is_file())
        self.assertFalse(references.is_relative_to(frontend))

    def test_contract_auth_router_package_and_oracle_edits_fail_without_promotion_or_repair(self):
        for name in ('src/api/http.ts', 'src/stores/auth.ts', 'src/router/index.ts',
                     'src/config/navigation.ts', 'package.json', 'new-config.json', 'inputs/checklist.json'):
            def edit(frontend, inputs, name=name):
                path = inputs / 'checklist.json' if name.startswith('inputs/') else frontend / name
                path.write_text('unapproved fixture change')
            with self.subTest(name=name):
                finisher = Finisher(edit)
                result = self.execute(finisher)
                self.assertEqual(result['status'], 'FAIL')
                self.assertIn('frozen', result['productFinisher']['error'])
                self.assertEqual(len(finisher.calls), 1)
                self.assertEqual(self.engineering.frontend_builds, 0)
                self.assertEqual((self.fixer.calls, result['repairRounds']), (0, 0))

    def test_curated_reference_edits_fail_without_promotion(self):
        result = self.execute(Finisher(lambda frontend, inputs:
            (inputs / 'docs/product-references/Entry.vue').write_text('unapproved edit')))
        self.assertEqual(result['status'], 'FAIL')
        self.assertIn('frozen', result['productFinisher']['error'])
        self.assertEqual((self.engineering.frontend_builds, self.fixer.calls), (0, 0))

    def test_provider_failure_and_frontend_build_failure_never_reenter_fixer(self):
        def fail(*args):
            raise RuntimeError('controlled presentation failure')
        for failing_provider in (True, False):
            with self.subTest(provider=failing_provider):
                finisher = Finisher(fail if failing_provider else lambda *a: None)
                if not failing_provider:
                    self.engineering.build_frontend = fail
                result = self.execute(finisher)
                self.assertEqual(result['status'], 'FAIL')
                self.assertEqual(result['functionalStatus'], 'PASS')
                self.assertEqual((len(finisher.calls), self.fixer.calls, result['repairRounds']), (1, 0, 0))
                self.assertTrue((Path(result['output']).parent / 'product-finisher/result.json').is_file())

    def test_browser_regression_does_not_fake_pass_or_call_fixer(self):
        original = self.smoke.run
        def regress(layer, tests, urls, output):
            report = original(layer, tests, urls, output)
            if output.parent.name == 'product-finisher':
                report['ok'] = False
            return report
        self.smoke.run = regress
        result = self.execute(Finisher())
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['productFinisher']['status'], 'FAIL')
        self.assertEqual(self.fixer.calls, 0)

    def test_source_and_smoke_unchanged_except_frontend_presentation(self):
        result = self.execute(Finisher())
        source = Path(result['output'])
        frozen = json.loads((source.parent / 'product-finisher/freeze.json').read_text())['source']
        final = snapshot(source)
        for name, facts in frozen.items():
            if not name.startswith('frontend/src/components/ui/'):
                self.assertEqual(facts, final[name], name)
        self.assertEqual(self.input.read_text(), REQUIREMENTS)

    def test_entity_media_helpers_supplied_to_older_frontend_without_business_changes(self):
        from factory.finishing import finish_product
        source = copy_starter(self.folder / 'old-source')
        paths = ('src/components/ui/EntityImage.vue', 'src/presentation/entity-media.ts')
        for name in paths:
            (source / 'frontend' / name).unlink()
        before = snapshot(source)

        def inspect(frontend, inputs):
            for name in paths:
                self.assertEqual((frontend / name).read_bytes(), (ROOT / 'starter/frontend' / name).read_bytes())
            self.assertEqual((inputs / 'requirements.md').read_text(), REQUIREMENTS)
            self.assertFalse((frontend / 'backend').exists())

        finisher = Finisher(inspect)
        from test_contracts import checklist, suites
        result = finish_product(source, checklist(), REQUIREMENTS, accepted(), suites(), ['GET /fixture'],
                                self.runtime, self.smoke, self.engineering, finisher, self.folder / 'old-stage')
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        self.assertEqual(len(finisher.calls), 1)
        self.assertEqual(result['repairRounds'], 0)
        after = snapshot(source)
        for name in before:
            if not name.startswith('frontend/src/components/ui/'):
                self.assertEqual(before[name], after[name], name)
        for name in paths:
            self.assertTrue((source / 'frontend' / name).is_file())

    def test_existing_entity_media_mapping_is_not_replaced_by_empty_helper(self):
        def inspect(frontend, inputs):
            self.assertTrue((frontend / 'src/presentation/entity-media.ts').read_text().endswith('// existing presentation mapping\n'))
        original = Builder.build
        def build(builder, source, items, requirements, evidence):
            original(builder, source, items, requirements, evidence)
            path = source / 'frontend/src/presentation/entity-media.ts'
            path.write_text(path.read_text() + '// existing presentation mapping\n')
        with patch.object(Builder, 'build', build):
            result = self.execute(Finisher(inspect))
        self.assertEqual(result['status'], 'PASS', result.get('error'))

    def test_agent_gate_single_call_and_prompt_inputs(self):
        source = copy_starter(self.folder / 'source')
        evidence = self.folder / 'stage'
        frontend = copy_starter(evidence / 'workspace/frontend', source / 'frontend')
        inputs = evidence / 'inputs'
        inputs.mkdir()
        provider = Mock()
        agent = CodexProductFinisher(provider)
        with self.assertRaises(ValueError):
            agent.finish(frontend, {'status': 'FAIL'}, REQUIREMENTS, inputs, [], evidence / 'provider')
        provider.invoke.assert_not_called()
        screenshots = [{'path': str(inputs / 'accepted.png'), 'test': 'accepted landing'}]
        agent.finish(frontend, accepted(), REQUIREMENTS, inputs, screenshots, evidence / 'provider')
        with self.assertRaisesRegex(RuntimeError, 'exactly one'):
            agent.finish(frontend, accepted(), REQUIREMENTS, inputs, screenshots, evidence / 'other')
        provider.invoke.assert_called_once()
        role, prompt, writable, _, _ = provider.invoke.call_args.args
        self.assertEqual((role, writable), ('finisher', frontend))
        for text in ('NEVER USE AI-GENERATED IMAGES', 'business/role semantics are frozen',
                     "customer's visual language", 'not a different application', REQUIREMENTS,
                     screenshots[0]['path'], str(inputs)):
            self.assertIn(text, prompt)

    def test_screenshot_selection_is_bounded_and_rejects_failed_evidence(self):
        image = base64.b64encode(b'\x89PNG\r\n\x1a\nfixture').decode()
        test = {'title': 'accepted page', 'status': 'PASS', 'executed': True,
                'attachments': [{'contentType': 'image/png', 'body': image}]}
        rows = screenshots_from({'tests': [test] * 10}, self.folder / 'screenshots')
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(Path(row['path']).is_file() for row in rows))
        failed = deepcopy(test)
        failed['status'] = 'FAIL'
        self.assertEqual(screenshots_from({'tests': [failed]}, self.folder / 'failed'), [])

    def test_heroes_generic_responsive_and_local_media_optional(self):
        for name in ('ProductHero', 'OperationalHero', 'ContextHero'):
            text = (ROOT / 'starter/frontend/src/components/ui' / (name + '.vue')).read_text()
            self.assertIn('@media (max-width: 640px)', text)
            self.assertNotIn('https://', text)
            self.assertIn('var(--color-', text)
        product = (ROOT / 'starter/frontend/src/components/ui/ProductHero.vue').read_text()
        self.assertIn('v-if="localImage"', product)
        self.assertIn('product-hero--image', product)
        self.assertIn(':src="localImage"', product)

    def test_existing_customer_hero_is_not_replaced_by_optional_helper(self):
        from factory.runner import copy_starter
        original = copy_starter(self.folder / 'customer')
        hero = original / 'frontend/src/components/ui/ProductHero.vue'
        content = hero.read_text() + '\n<!-- accepted customer visual language -->\n'
        hero.write_text(content)
        result = self.execute(Finisher(), existing_source=original)
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        self.assertEqual((Path(result['output']) / 'frontend/src/components/ui/ProductHero.vue').read_text(), content)
        self.assertEqual(hero.read_text(), content)

    def test_missing_optional_media_does_not_stop_finishing(self):
        finisher = Finisher()
        result = self.execute(finisher, media_requests=[{
            'sourceUrl': 'http://invalid.example/never-fetch.png', 'localPath': 'public/assets/anchor.png'}])
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        self.assertEqual(len(finisher.calls), 1)
        self.assertEqual(result['productFinisher']['media']['assets'], [])
        self.assertTrue(result['productFinisher']['media']['warnings'])

    def test_semantic_media_is_localized_before_one_finisher_and_frozen(self):
        from factory.product_media import MediaAcquirer
        candidate = {'sourceUrl': 'https://example.test/photo.png', 'pageUrl': 'https://example.test/page',
                     'width': 640, 'height': 360, 'mime': 'image/png'}
        media = MediaAcquirer(downloader=lambda _: (png_bytes(640, 360), 'image/png'))

        def inspect(frontend, inputs):
            manifest = json.loads((inputs / 'media.json').read_text())
            self.assertEqual(manifest['status'], 'ACQUIRED')
            self.assertTrue((frontend / manifest['assets'][0]['localPath']).is_file())
            self.assertEqual(manifest['assets'][0]['query'], 'real landscape photograph')

        finisher = Finisher(inspect)
        with patch('factory.media_search.search_commons', return_value=[candidate]), \
                patch('factory.product_media.MediaAcquirer', return_value=media):
            result = self.execute(finisher, media_requests=[{'query': 'real landscape photograph'}])
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        self.assertEqual((len(finisher.calls), self.fixer.calls), (1, 0))
        self.assertTrue(result['productFinisher']['backendUnchanged'])

    def test_search_outage_is_advisory_and_does_not_create_finisher_retry(self):
        from factory.product_media import MediaUnavailable
        finisher = Finisher()
        with patch('factory.media_search.search_commons', side_effect=MediaUnavailable('catalog unavailable')):
            result = self.execute(finisher, media_requests=[{'query': 'real landscape photograph'}])
        self.assertEqual(result['status'], 'PASS', result.get('error'))
        self.assertEqual(result['productFinisher']['media']['status'], 'NO_MEDIA')
        self.assertEqual((len(finisher.calls), self.fixer.calls), (1, 0))

    def test_real_vue_hero_variants_desktop_mobile_and_actions(self):
        output = self.folder / 'hero-browser'
        checked(['node', ROOT / 'tools/check_product_heroes.mjs', output], ROOT,
                self.folder / 'hero-browser-command.json', timeout=60)
        rows = json.loads((output / 'result.json').read_text())
        self.assertEqual([row['width'] for row in rows], [1440, 390, 320])
        self.assertTrue(all(row['ok'] and row['localImageLoaded'] and row['actionsExecuted'] == 3 for row in rows))
        self.assertTrue(all((output / (row['name'] + '.png')).is_file() for row in rows))


if __name__ == '__main__':
    unittest.main()
