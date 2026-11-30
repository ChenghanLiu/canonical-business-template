"""Optional slot completion, controlled acquisition and real desktop rendering; no provider."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.finishing import snapshot
from factory.media_completion import MAP, approved, complete_media, discover, load_json, slot_key
from factory.media_search import search_commons
from factory.product_media import MediaAcquirer, MediaUnavailable
from factory.process import checked, write_json
from factory.runner import ROOT, copy_starter
from test_finishing import accepted
from test_product_media import png_bytes

FIXTURE = ROOT / 'tests/fixtures/media_completion'
PHOTO = ROOT / 'visual/product-references'


def fixture(folder, profile='grid'):
    source = copy_starter(folder / 'input')
    frontend = source / 'frontend'
    shutil.copyfile(FIXTURE / 'App.vue', frontend / 'src/App.vue')
    shutil.copyfile(FIXTURE / 'main.ts', frontend / 'src/main.ts')
    shutil.copyfile(FIXTURE / 'desktop.mjs', frontend / 'smoke/media-desktop.mjs')
    shutil.copyfile(ROOT / 'tests/fixtures/presentation.css', frontend / 'src/fixture.css')
    write_json(frontend / 'src/config/fixture-layout.json', {'layout': profile})
    (source / 'requirements.md').write_text('1. Browse collections and inspect existing records.\n')
    return source


def requests():
    provenance = load_json(PHOTO / 'assets/provenance.json')
    base = {'query': 'representative fieldwork photograph', 'purpose': 'representative', 'aspect': 'landscape',
            'approvedLocal': {'path': str(PHOTO / provenance['localPath']), 'provenance': provenance}}
    return {'version': 1, 'requests': [dict(deepcopy(base), slot=slot) for slot in
        [{'kind': 'hero', 'key': 'overview'}, *[{'kind': 'entity', 'type': 'collection', 'id': i}
                                             for i in (0, 7, 'gamma')]]]}


def controlled_verify(*args):
    return {'build': {'ok': True, 'controlledFixture': True}, 'browser': {'ok': True, 'controlledFixture': True}}


class MediaCompletionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.source = fixture(self.folder)
        self.original = snapshot(self.source)
        self.accepted = dict(accepted(), output=str(self.source))
        self.intents = requests()
        self.counter = 0

    def execute(self, **kwargs):
        self.counter += 1
        params = dict(enabled=True, verifier=controlled_verify)
        params.update(kwargs)
        return complete_media(self.source, self.accepted, self.intents, self.folder / str(self.counter),
                              'frontend/smoke/media-desktop.mjs', **params)

    def test_disabled_by_default_no_writes_acquisition_or_extra_provider(self):
        with patch('factory.media_completion.discover') as scan, patch('factory.media_completion.acquire_selected') as acquire:
            result = complete_media(self.source, self.accepted, self.intents, self.folder / 'disabled', 'unused')
        self.assertTrue(result['disabled'])
        self.assertEqual(result['providerInvocations'], 0)
        self.assertFalse((self.folder / 'disabled').exists())
        scan.assert_not_called(); acquire.assert_not_called()
        cli = subprocess.run(['python3.11', '-B', '-m', 'factory.media_completion'], cwd=ROOT,
                             capture_output=True, text=True, timeout=10)
        self.assertEqual(cli.returncode, 0, cli.stderr)
        self.assertTrue(json.loads(cli.stdout)['disabled'])

    def test_parser_discovers_existing_explicit_hero_and_entity_slots_ignores_dom(self):
        app = self.source / 'frontend/src/App.vue'
        app.write_text(app.read_text().replace('</main>', '<div media-slot="fake" entity-type="unknown">Text only</div></main>'))
        found = discover(self.source, self.folder / 'discovery')
        self.assertEqual(found['heroes'][0]['key'], 'overview')
        self.assertEqual({row['type'] for row in found['entities']}, {'collection'})
        self.assertEqual(len(found['unsupported']), 1)
        self.assertNotIn('fake', str(found['heroes']))

    def test_direct_product_hero_hero_section_and_entity_image_props_detected(self):
        app = self.source / 'frontend/src/App.vue'
        app.write_text('''<script setup lang="ts">
import ProductHero from './components/ui/ProductHero.vue'
import HeroSection from './compositions/HeroSection.vue'
import EntityImage from './components/ui/EntityImage.vue'
</script><template><ProductHero media-slot="direct" title="Atlas" tone="dark" />
<HeroSection media-slot="section" title="Atlas" description="Reference" />
<EntityImage entity-type="collection" :entity-id="7" /></template>''')
        found = discover(self.source, self.folder / 'direct')
        self.assertEqual({row['key'] for row in found['heroes']}, {'direct', 'section'})
        self.assertEqual(found['entities'][0]['component'], 'EntityImage')

    def test_existing_adapted_composition_is_preserved_not_replaced_or_rejected(self):
        path = self.source / 'frontend/src/App.vue'
        before = path.read_bytes()
        self.assertIn(b'Collection highlights', before)
        result = self.execute()
        self.assertEqual(result['status'], 'COMPLETED', result)
        self.assertEqual((Path(result['promotedSource']) / 'frontend/src/App.vue').read_bytes(), before)

    def test_explicit_intent_local_reuse_stable_keys_and_presentation_only_diff(self):
        with patch('factory.media_completion.network_asset') as network:
            result = self.execute()
        self.assertEqual(result['status'], 'COMPLETED', result.get('error'))
        network.assert_not_called()
        self.assertEqual(len(result['assets']), 1, 'Intentional reuse, no image quota or duplicate copy')
        self.assertEqual(len(result['bindings']), 4)
        enhanced = Path(result['promotedSource'])
        mapping = load_json(enhanced / MAP)
        self.assertEqual(set(mapping['entities']), {'["collection","0"]', '["collection","7"]', '["collection","gamma"]'})
        self.assertEqual(slot_key({'kind': 'entity', 'type': 'collection', 'id': 7}),
                         slot_key({'kind': 'entity', 'type': 'collection', 'id': '7'}))
        self.assertEqual(snapshot(self.source), self.original)
        self.assertTrue(result['originalPreserved'])
        for name in result['changedFiles']:
            self.assertTrue(name == MAP or name.startswith('frontend/public/assets/product/completion/'), name)
        for name in ('frontend/src/App.vue', 'backend/pom.xml', 'docker-compose.yml', 'requirements.md',
                     'frontend/src/api/http.ts', 'frontend/src/stores/auth.ts', 'frontend/src/router/index.ts',
                     'frontend/smoke/expectations.json', 'frontend/src/config/ui-profile.json'):
            if name in self.original:
                self.assertEqual(snapshot(enhanced)[name], self.original[name], name)
        self.assertNotIn('99', str(mapping['entities']))
        self.assertEqual(result['assets'][0]['acquisitionMethod'], 'existing-local-reuse')
        self.assertFalse(result['assets'][0]['aiGenerated'])

    def test_layout_hero_text_cta_actions_metadata_backend_and_requirements_preserved(self):
        for profile in ('list', 'grid'):
            with self.subTest(profile=profile):
                write_json(self.source / 'frontend/src/config/fixture-layout.json', {'layout': profile})
                before = snapshot(self.source)
                result = self.execute()
                self.assertEqual(result['status'], 'COMPLETED', result.get('error'))
                after = snapshot(Path(result['promotedSource']))
                for name, value in before.items():
                    if name != MAP:
                        self.assertEqual(after[name], value, name)

    def test_missing_semantic_intent_no_media_preserves_fallback(self):
        self.intents['requests'][0].pop('query')
        self.intents['requests'] = self.intents['requests'][:1]
        build = Mock()
        result = self.execute(verifier=build)
        self.assertEqual(result['status'], 'NO_MEDIA')
        self.assertIsNone(result['promotedSource'])
        self.assertEqual(snapshot(self.source), self.original)
        build.assert_not_called()

    def test_partial_only_binds_supported_successes_no_fabricated_entity_media(self):
        self.intents['requests'][1].pop('query')
        result = self.execute()
        self.assertEqual(result['status'], 'PARTIAL')
        enhanced = load_json(Path(result['promotedSource']) / MAP)
        self.assertNotIn('["collection","0"]', enhanced['entities'])

    def test_existing_valid_local_media_never_overwritten_or_downloaded(self):
        first = self.execute()
        self.source = Path(first['promotedSource'])
        self.accepted['output'] = str(self.source)
        before = snapshot(self.source)
        with patch('factory.media_completion.local_asset') as acquire:
            result = self.execute()
        self.assertEqual(result['status'], 'COMPLETED')
        self.assertEqual(len(result['preserved']), 4)
        self.assertEqual(result['assets'], [])
        self.assertIsNone(result['promotedSource'])
        self.assertEqual(snapshot(self.source), before)
        acquire.assert_not_called()

    def test_existing_explicit_hero_image_prop_preserved_without_replacement(self):
        app = self.source / 'frontend/src/App.vue'
        app.write_text('''<script setup lang="ts">
import ProductHero from './components/ui/ProductHero.vue'
</script><template><ProductHero title="Atlas" media-slot="overview" image="/assets/existing.jpg" /></template>''')
        target = self.source / 'frontend/public/assets/existing.jpg'
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(PHOTO / 'public/assets/fieldwork.jpg', target)
        before = snapshot(self.source)
        self.intents['requests'] = self.intents['requests'][:1]
        with patch('factory.media_completion.local_asset') as acquire:
            result = self.execute()
        self.assertEqual(result['status'], 'COMPLETED')
        self.assertEqual(result['preserved'], [{'kind': 'hero', 'key': 'overview'}])
        acquire.assert_not_called()
        self.assertEqual(snapshot(self.source), before)

    def test_subsequent_missing_slot_preserves_prior_media_and_attribution(self):
        first = self.execute()
        self.source = Path(first['promotedSource'])
        self.accepted['output'] = str(self.source)
        self.intents['requests'][1]['slot']['id'] = 99
        result = self.execute()
        self.assertEqual(result['status'], 'COMPLETED', result.get('error'))
        after = Path(result['promotedSource'])
        manifest = load_json(after / 'frontend/public/assets/product/completion/provenance.json')
        self.assertEqual(len(manifest['assets']), 1)
        self.assertEqual(manifest['assets'][0], first['assets'][0])
        self.assertIn('["collection","99"]', load_json(after / MAP)['entities'])

    def test_unsupported_dom_binding_modified_bridge_or_unstable_identity_fail_closed(self):
        for change in ('dom', 'identity', 'bridge', 'duplicate'):
            with self.subTest(change=change):
                intents = deepcopy(self.intents)
                bridge = self.source / 'frontend/src/presentation/entity-media.ts'
                original_bridge = bridge.read_text()
                if change == 'dom':
                    self.intents['requests'][0]['slot']['key'] = 'arbitrary-div'
                elif change == 'identity':
                    self.intents['requests'][1]['slot']['id'] = {'name': 'Collection zero'}
                elif change == 'bridge':
                    bridge.write_text(original_bridge + '// custom bridge\n')
                else:
                    self.intents['requests'].append(self.intents['requests'][0])
                with patch('factory.media_completion.local_asset') as acquire:
                    result = self.execute()
                self.assertEqual(result['status'], 'UNSUPPORTED')
                self.assertIsNone(result['promotedSource'])
                acquire.assert_not_called()
                self.intents = intents
                bridge.write_text(original_bridge)

    def test_at_most_six_requests_no_quota_or_seventh_acquisition(self):
        self.intents['requests'] *= 2
        with patch('factory.media_completion.local_asset') as acquire:
            result = self.execute()
        self.assertEqual(result['status'], 'UNSUPPORTED')
        acquire.assert_not_called()

    def test_network_requests_share_one_bounded_deadline(self):
        native = MediaAcquirer(downloader=lambda _: (png_bytes(640, 360), 'image/png'))
        tracker = Mock(wraps=native)
        for index, request in enumerate(self.intents['requests']):
            provenance = request.pop('approvedLocal')['provenance']
            url = f'https://example.test/photo-{index}.png'
            request.update(sourceUrl=url, extension='.png', provenance=dict(provenance, sourceUrl=url))
        result = self.execute(acquirer=tracker)
        self.assertEqual(result['status'], 'COMPLETED', result)
        self.assertEqual(tracker.localize.call_count, 4)
        self.assertEqual(len({call.kwargs['deadline'] for call in tracker.localize.call_args_list}), 1)

    def test_invalid_image_hash_unsafe_path_no_ai_and_license_fail_closed(self):
        for change in ('bytes', 'hash', 'path', 'ai', 'ai-label', 'license'):
            with self.subTest(change=change):
                intents = deepcopy(self.intents)
                self.intents['requests'] = self.intents['requests'][:1]
                local = self.intents['requests'][0]['approvedLocal']
                if change == 'bytes':
                    corrupt = self.folder / 'corrupt.jpg'
                    corrupt.write_bytes(b'<html>not a real image</html>')
                    local['path'], local['provenance']['sha256'] = str(corrupt), hashlib.sha256(corrupt.read_bytes()).hexdigest()
                elif change == 'hash':
                    local['provenance']['sha256'] = 'bad'
                elif change == 'path':
                    local['path'] = '../backend/image.jpg'
                elif change == 'ai':
                    local['provenance']['aiGenerated'] = True
                elif change == 'ai-label':
                    local['provenance']['sourceDescription'] = 'Computer-generated synthetic photograph'
                else:
                    local['provenance']['licenseUrl'] = 'https://example.test/all-rights-reserved'
                result = self.execute()
                self.assertEqual(result['status'], 'NO_MEDIA')
                self.assertIsNone(result['promotedSource'])
                self.assertEqual(snapshot(self.source), self.original)
                self.intents = intents

    def test_symlinks_rejected_and_output_cannot_modify_input(self):
        with self.assertRaises(ValueError):
            complete_media(self.source, self.accepted, self.intents, self.source / 'out', 'unused', enabled=True)
        asset = self.folder / 'alias.jpg'
        asset.symlink_to(PHOTO / 'public/assets/fieldwork.jpg')
        for request in self.intents['requests']:
            request['approvedLocal']['path'] = str(asset)
        result = self.execute()
        self.assertEqual(result['status'], 'NO_MEDIA')

    def test_failed_build_browser_or_protected_hash_prevents_promotion_no_repair(self):
        for failure in ('build', 'browser', 'backend', 'map', 'profile', 'accepted', 'inputs'):
            def fail(source, evidence, *args):
                if failure in ('build', 'browser'):
                    return {'build': {'ok': failure != 'build'}, 'browser': {'ok': failure != 'browser'}}
                if failure == 'accepted':
                    self.accepted['status'] = 'FAIL'
                elif failure == 'inputs':
                    write_json(evidence.parent / 'functional-pass.json', {'fake': True})
                else:
                    target = {'backend': 'backend/pom.xml', 'map': MAP,
                              'profile': 'frontend/src/config/ui-profile.json'}[failure]
                    (source / target).write_text('unexpected validation change')
                return controlled_verify()
            with self.subTest(failure=failure):
                before = deepcopy(self.accepted)
                result = self.execute(verifier=fail)
                self.assertEqual(result['status'], 'VALIDATION_FAILED', result)
                self.assertIsNone(result['promotedSource'])
                self.assertEqual(snapshot(self.source), self.original)
                self.assertEqual(result['functionalStatus'], 'PASS')
                self.assertEqual((result['repairRounds'], result['providerInvocations']), (0, 0))
                self.accepted = before

    def test_failed_unexecuted_or_wrong_source_acceptance_rejected_before_acquisition(self):
        for failure in ('status', 'executed', 'source'):
            value = deepcopy(self.accepted)
            if failure == 'status':
                self.accepted['status'] = 'FAIL'
            elif failure == 'executed':
                self.accepted['browserSmoke']['tests'][0]['executed'] = False
            else:
                self.accepted['output'] = str(self.folder / 'other')
            with patch('factory.media_completion.local_asset') as acquire:
                self.assertEqual(self.execute()['status'], 'UNSUPPORTED')
            acquire.assert_not_called()
            self.accepted = value

    def test_interruption_records_unfinished_validation_without_promotion(self):
        with self.assertRaises(KeyboardInterrupt):
            self.execute(verifier=Mock(side_effect=KeyboardInterrupt))
        result = load_json(self.folder / str(self.counter) / 'result.json')
        self.assertEqual(result['status'], 'VALIDATION_FAILED')
        self.assertTrue(result['interrupted'])
        self.assertIsNone(result['promotedSource'])
        self.assertEqual(snapshot(self.source), self.original)

    def network(self):
        request = self.intents['requests'][0]
        provenance = request.pop('approvedLocal')['provenance']
        request.update(sourceUrl='https://example.test/real.png', extension='.png', provenance=provenance)
        provenance['sourceUrl'] = request['sourceUrl']
        request.update(width=32, height=32)
        self.intents['requests'] = [request]

    def test_direct_valid_acquisition_and_exact_image_screenshot_fallback_reused(self):
        for fallback in (False, True):
            self.intents = requests()
            self.network()
            capture = Mock(return_value=png_bytes())
            downloader = Mock(side_effect=MediaUnavailable('HTTP 403')) if fallback else Mock(return_value=(png_bytes(), 'image/png'))
            result = self.execute(acquirer=MediaAcquirer(downloader=downloader, screenshot=capture))
            self.assertEqual(result['status'], 'COMPLETED', result.get('error'))
            self.assertEqual(result['assets'][0]['acquisitionMethod'], 'screenshot' if fallback else 'download')
            if fallback:
                capture.assert_called_once()
            else:
                capture.assert_not_called()
            self.assertEqual(result['assets'][0]['creator'], self.intents['requests'][0]['provenance']['creator'])

    def test_offline_acquisition_is_advisory_no_media_not_functional_failure(self):
        self.network()
        result = self.execute(acquirer=MediaAcquirer(downloader=Mock(side_effect=MediaUnavailable('offline')),
                             screenshot=Mock(side_effect=MediaUnavailable('offline'))))
        self.assertEqual((result['status'], result['functionalStatus']), ('NO_MEDIA', 'PASS'))
        self.assertIsNone(result['promotedSource'])

    def test_later_completion_reuses_localized_network_asset_without_download_or_duplicate(self):
        self.network()
        first = self.execute(acquirer=MediaAcquirer(downloader=lambda _: (png_bytes(), 'image/png')))
        self.assertEqual(first['status'], 'COMPLETED', first)
        self.source = Path(first['promotedSource'])
        self.accepted['output'] = str(self.source)
        self.intents['requests'][0]['slot'] = {'kind': 'entity', 'type': 'collection', 'id': 7}
        download, capture = Mock(), Mock()
        result = self.execute(acquirer=MediaAcquirer(downloader=download, screenshot=capture))
        self.assertEqual(result['status'], 'COMPLETED', result)
        download.assert_not_called(); capture.assert_not_called()
        self.assertEqual(result['assets'][0]['localPath'], first['assets'][0]['localPath'])
        final = Path(result['promotedSource'])
        self.assertEqual(len(load_json(final / 'frontend/public/assets/product/completion/provenance.json')['assets']), 1)

    def test_search_reuses_catalog_and_preserves_reusable_metadata(self):
        row = requests()['requests'][0]['approvedLocal']['provenance']
        self.intents['requests'] = [dict(slot={'kind': 'hero', 'key': 'overview'}, query='fieldwork photo',
                                       purpose='representative', aspect='landscape', width=32, height=32)]
        candidate = dict(row, sourceUrl='https://example.test/image.png', width=64, height=32, mime='image/png')
        result = self.execute(search=lambda _: [candidate],
                              acquirer=MediaAcquirer(downloader=lambda _: (png_bytes(64, 32), 'image/png')))
        self.assertEqual(result['status'], 'COMPLETED', result)
        self.assertTrue(result['assets'][0]['localPath'].startswith('public/assets/product/completion/'))

    def test_catalog_reusable_mode_filters_missing_license_metadata_and_ai(self):
        intent = {'query': 'fieldwork photo', 'aspect': 'landscape'}
        def catalog(**meta):
            image = {'url': 'https://example.test/image.jpg', 'descriptionurl': 'https://example.test/page',
                     'width': 960, 'height': 638, 'mime': 'image/jpeg', 'extmetadata': {
                     key: {'value': value} for key, value in (dict(Categories='Photographs of fieldwork',
                       Artist='<b>Example photographer</b>', LicenseShortName='CC BY 4.0',
                       LicenseUrl='https://creativecommons.org/licenses/by/4.0/') | meta).items()}}
            return (json.dumps({'query': {'pages': [{'title': 'File:Fieldwork.jpg', 'imageinfo': [image]}]}}).encode(), 'application/json')
        rows = search_commons(intent, reusable=True, fetch=lambda _: catalog())
        self.assertEqual(approved(rows[0])['creator'], 'Example photographer')
        self.assertEqual(search_commons(intent, reusable=True,
                         fetch=lambda _: catalog(ImageDescription='AI-generated illustration')), [])
        self.assertEqual(search_commons(intent, reusable=True,
                         fetch=lambda _: catalog(Categories='Photographs generated with artificial intelligence')), [])
        self.assertEqual(search_commons(intent, reusable=True, fetch=lambda _: catalog(ImageDescription='Real scene', Categories='Logos')), [])

    def test_normal_runner_finisher_and_floors_have_no_new_stage_or_provider_role(self):
        from factory.provider import DEFAULT_TIMEOUTS
        self.assertEqual(set(DEFAULT_TIMEOUTS), {'builder', 'fixer', 'finisher'})
        for name in ('runner.py', 'codex_agents.py', 'completeness.py', 'ui_floor.py', 'finishing.py'):
            self.assertNotIn('media_completion', (ROOT / 'factory' / name).read_text())
        module = (ROOT / 'factory/media_completion.py').read_text()
        for forbidden in ('provider.invoke', 'image_gen', 'imagegen', 'MediaAgent', 'Planner', 'Judge', 'finisher.finish'):
            self.assertNotIn(forbidden, module)
        tool = (ROOT / 'tools/verify_media_slots.mjs').read_text()
        self.assertIn('width: 1440, height: 900', tool)
        self.assertNotIn('mobile', tool)


@patch.dict('os.environ', {'npm_config_offline': 'true'})
class DesktopMediaCompletionTests(unittest.TestCase):
    def test_one_neutral_fixture_real_local_photo_build_and_desktop_both_layouts(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as temp:
            folder = Path(temp)
            for profile in ('list', 'grid'):
                parent = folder / profile
                source = fixture(parent, profile)
                result = complete_media(source, dict(accepted(), output=str(source)), requests(),
                                        parent / 'completion', 'frontend/smoke/media-desktop.mjs', enabled=True)
                self.assertEqual(result['status'], 'COMPLETED', result.get('error'))
                browser = result['validation']['browser']
                self.assertTrue(browser['ok'])
                self.assertEqual(browser['viewport'], {'width': 1440, 'height': 900})
                self.assertEqual(browser['actions']['layout'], profile)
                self.assertTrue(browser['actions']['missingFallback'])
                self.assertTrue(browser['actions']['brokenImageFallback'])
                self.assertEqual(len(browser['observed']), 4)
                self.assertTrue(all(Path(c['screenshot']).read_bytes().startswith(b'\x89PNG') for c in browser['captures']))
                self.assertEqual(snapshot(source), load_json(parent / 'completion/source-before.json'))
                self.assertEqual(result['providerInvocations'], 0)
                if profile == 'grid':
                    for failure in ('identity', 'hash'):
                        bindings, assets = deepcopy(result['bindings']), deepcopy(result['assets'])
                        if failure == 'identity':
                            bindings[1]['id'] = 99
                        else:
                            assets[0]['sha256'] = '0' * 64
                        from factory.process import command
                        enhanced = Path(result['promotedSource'])
                        evidence = parent / ('rejected-' + failure)
                        check = command(['node', ROOT / 'tools/verify_media_slots.mjs'], ROOT,
                            parent / (failure + '.json'), timeout=60, stdin=json.dumps({
                              'frontend': str(enhanced / 'frontend'),
                              'smoke': str(enhanced / 'frontend/smoke/media-desktop.mjs'),
                              'output': str(evidence), 'bindings': bindings, 'assets': assets}))
                        self.assertFalse(check['ok'], 'Real browser must reject ' + failure)
                        self.assertFalse(load_json(evidence / 'result.json')['ok'])

    def test_finisher_golden_hero_helper_is_compatible_with_older_entity_maps(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as temp:
            folder = Path(temp)
            source = copy_starter(folder / 'older')
            frontend = source / 'frontend'
            media = frontend / 'src/presentation/entity-media.ts'
            media.write_text(media.read_text().replace("import slots from './media-slots.json'\n", '')
                .replace('Object.freeze(slots.entities as EntityMediaMap)', 'Object.freeze({})'))
            (frontend / 'src/presentation/media-slots.json').unlink()
            checked(['npm', 'ci', '--no-audit', '--no-fund'], frontend, folder / 'install.json')
            checked(['npm', 'run', 'build'], frontend, folder / 'build.json')
            self.assertTrue((frontend / 'dist/index.html').is_file())


if __name__ == '__main__':
    unittest.main()
