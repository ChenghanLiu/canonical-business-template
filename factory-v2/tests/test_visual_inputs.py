"""Bounded references and one-pass input contract; no inference or network."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import unittest

from factory.process import checked
from factory.runner import ROOT
from factory.provider import DEFAULT_TIMEOUTS


class VisualInputTests(unittest.TestCase):
    def setUp(self):
        self.references = ROOT / 'visual/product-references'
        self.rows = json.loads((self.references / 'manifest.json').read_text())['references']

    def test_reference_set_bounded_complete_readable_and_short(self):
        self.assertTrue(4 <= len(self.rows) <= 6)
        self.assertEqual({row['id'] for row in self.rows},
                         {'entry', 'landing', 'discovery', 'workflow', 'operations', 'management'})
        for row in self.rows:
            with self.subTest(reference=row['id']):
                self.assertLessEqual(len(row['annotation']), 240)
                self.assertTrue(row['adaptedFrom'].startswith('frontend/src/'))
                self.assertTrue((self.references / row['source']).is_file())
                self.assertTrue((self.references / row['desktop']).read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))
                if row.get('mobile'):
                    self.assertTrue((self.references / row['mobile']).is_file())
        source = '\n'.join(path.read_text() for path in self.references.glob('*.vue'))
        for forbidden in ('axios', 'fetch(', '/api/', 'uiDna', 'router', 'pinia', 'progress=', 'eta='):
            self.assertNotIn(forbidden, source)
        self.assertIn('@golden/ProductHero.vue', source)
        self.assertIn('@golden/OperationalHero.vue', source)
        self.assertIn('@golden/ContextHero.vue', source)
        self.assertIn('<el-form', source)
        self.assertIn('<el-table', source)
        self.assertNotIn('<el-table', (self.references / 'Workflow.vue').read_text())

    def test_proven_real_reference_media_local_bytes_and_lightweight_provenance(self):
        row = json.loads((self.references / 'assets/provenance.json').read_text())
        image = self.references / row['localPath']
        self.assertEqual(hashlib.sha256(image.read_bytes()).hexdigest(), row['sha256'])
        self.assertEqual((row['width'], row['height']), (960, 638))
        self.assertIn(row['acquisitionMethod'], ('download', 'screenshot'))
        self.assertFalse(row['aiGenerated'])
        for key in ('sourceUrl', 'pageUrl', 'creator', 'license', 'licenseUrl', 'acquiredAt'):
            self.assertTrue(row[key])
        self.assertLess(len(json.dumps(row)), 2500)
        self.assertIn('/reference-assets/fieldwork.jpg', (self.references / 'Landing.vue').read_text())

    def test_short_reference_linked_contract_no_judge_or_extra_pass(self):
        prompt = (ROOT / 'prompts/product-finisher.md').read_text()
        self.assertLessEqual(len(prompt.splitlines()), 72)
        self.assertLessEqual(len(prompt.split()), 700)
        self.assertIn('Inputs/docs/product-references', prompt)
        for text in ("customer's visual language", 'engineering', 'optional',
                     'Identity:', 'First viewport:', 'Hero:', 'Actual-surface contrast:', 'User vs admin:',
                     'Current vs history:', 'Media:', 'Restraint:', 'no scores or visual judge',
                     'One invocation only', 'NEVER USE AI-GENERATED IMAGES', 'Backend source',
                     'business/role semantics are frozen', 'ONLY this copied frontend'):
            self.assertIn(text, prompt)
        self.assertIn('second pass', prompt)  # Explicit prohibition, not a new provider stage.
        hero = (ROOT / 'starter/frontend/src/components/ui/ProductHero.vue').read_text()
        self.assertNotIn('!important', hero)
        self.assertNotIn('gradient', hero)
        self.assertIn("tone?: 'light' | 'dark' | 'media'", hero)
        self.assertEqual(set(DEFAULT_TIMEOUTS), {'builder', 'fixer', 'finisher'})
        media = '\n'.join((ROOT / 'factory' / name).read_text() for name in
                          ('product_media.py', 'browser_media.py', 'media_search.py'))
        for capability in ('image_gen', 'imagegen', 'ImageGen'):
            self.assertNotIn(capability, media)

    def test_real_reference_rendering_desktop_mobile_and_local_interactions(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as temp:
            output = Path(temp) / 'render'
            checked(['node', ROOT / 'tools/render_product_references.mjs', output], ROOT,
                    Path(temp) / 'command.json', timeout=60)
            result = json.loads((output / 'result.json').read_text())
            self.assertTrue(result['ok'])
            self.assertEqual((result['providerCalls'], len(result['results'])), (0, 10))
            self.assertTrue(all(row['ok'] and row['backendRequests'] == 0 for row in result['results']))
            self.assertTrue(all(row['media']['loaded'] for row in result['results'] if row['id'] == 'landing'))
            self.assertEqual(len(result['entityMedia']), 2)
            self.assertTrue(all(row['ok'] and row['backendRequests'] == 0 and row['businessUnchanged'] and
                                row['brokenImageFallback'] and row['scopedRepeatedActions'] and row['stableGeometry']
                                for row in result['entityMedia']))

    def test_enrichment_contract_preserves_business_and_one_pass_boundaries(self):
        prompt = (ROOT / 'prompts/product-finisher.md').read_text()
        for rule in ('substantially restructure frontend presentation', 'preserving Builder layout',
                     'User-facing tables may become cards/lists/workspaces', 'role visibility', 'Functional Floor',
                     'Administrator management stays efficient', 'image management/upload/avatar editing/image CRUD',
                     'Builder -> backend -> database -> API -> frontend CRUD', 'Never fake it with a map',
                     'presentation-only metadata', 'stable existing ID/code/key', 'never display names',
                     'Representative imagery is not an authentic', 'invent no ratings, distance, availability, popularity',
                     '3-6 meaningful images', 'NOT a minimum or quota', '0-2 or none', 'Reuse intentionally',
                     'NO_MEDIA', 'no provider network grant, hotlinks', 'no scores or visual judge',
                     'repeated action test IDs', 'need not be globally unique', 'bounded dataset?',
                     'One invocation only', 'no image-count gate'):
            self.assertIn(rule.lower(), prompt.lower())
        self.assertEqual(set(DEFAULT_TIMEOUTS), {'builder', 'fixer', 'finisher'})
        discovery = (self.references / 'Discovery.vue').read_text()
        for text in ('EntityImage', 'getEntityMedia', ':key="item.id"', ':data-entity-id="item.id"',
                     'data-testid="inspect-resource"', 'Representative', 'provenance.json'):
            self.assertIn(text, discovery)
        self.assertNotIn('<el-table', discovery)
        self.assertIn('<el-table', (self.references / 'Management.vue').read_text())
        workflow = (self.references / 'Workflow.vue').read_text()
        self.assertLess(workflow.index('class="current-work"'), workflow.index('class="personal-history"'))
        self.assertNotIn('<el-table', workflow)

    def test_independent_fixture_caches_allow_concurrent_renderers(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as temp:
            processes = []
            try:
                for tool, name in [('check_product_heroes.mjs', 'heroes'), ('render_product_references.mjs', 'references')]:
                    processes.append(subprocess.Popen(['node', str(ROOT / 'tools' / tool), str(Path(temp) / name)],
                        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True))
                for process in processes:
                    stdout, stderr = process.communicate(timeout=60)
                    self.assertEqual(process.returncode, 0, stdout[-2000:] + stderr[-2000:])
                self.assertTrue(all(row['ok'] for row in json.loads((Path(temp) / 'heroes/result.json').read_text())))
                self.assertTrue(json.loads((Path(temp) / 'references/result.json').read_text())['ok'])
            finally:
                for process in processes:
                    if process.poll() is None:
                        os.killpg(process.pid, signal.SIGTERM)
                        try:
                            process.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            os.killpg(process.pid, signal.SIGKILL)
                            process.wait()
                    process.stdout.close()
                    process.stderr.close()


if __name__ == '__main__':
    unittest.main()
