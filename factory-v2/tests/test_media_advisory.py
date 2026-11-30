"""Deterministic media observations and real bounded isolation, no model/network."""
import base64
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from factory.media_advisory import advise, scan
from factory.runner import ROOT
import test_runner as fixtures
from test_runner import Fixer, Builder
from test_failure_attribution import unsupported


class MediaScanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name)
        self.source = self.output / 'source'
        self.frontend = self.source / 'frontend'
        self.frontend.mkdir(parents=True)

    def put(self, name, content='fixture'):
        path = self.frontend / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def inspect(self):
        return scan(self.source, self.output)

    def test_vue_import_css_and_public_references_are_resolved(self):
        self.put('src/assets/tea.png')
        self.put('public/images/banner.webp')
        self.put('src/views/Home.vue', '''<script setup>import photo from '@/assets/tea.png'</script>
<template><img :src="photo"><img src="/images/banner.webp"></template>''')
        self.put('src/style.css', ".hero{background:url('./assets/tea.png')}")
        result = self.inspect()
        self.assertEqual(result['mediaFileCount'], 2)
        self.assertEqual(result['referencedLocalMediaCount'], 2)
        self.assertEqual(result['missingReferences'], [])
        self.assertEqual(result['runtime']['status'], 'NOT VERIFIED')

    def test_missing_image_is_concrete_finding_with_source_line_and_target(self):
        self.put('src/Home.vue', '<template>\n<img src="./banner.jpg"></template>')
        result = self.inspect()
        self.assertEqual(result['status'], 'FINDINGS')
        row = result['missingReferences'][0]
        self.assertEqual((row['file'], row['line'], row['target']), ('src/Home.vue', 2, 'src/banner.jpg'))
        self.assertTrue(Path(row['evidence']).is_file())

    def test_all_common_formats_icons_and_unreferenced_candidates_are_distinguished(self):
        for name in ('a.PNG', 'b.jpg', 'c.jpeg', 'd.webp', 'e.gif', 'scene.svg', 'icons/menu.svg'):
            self.put('public/' + name)
        result = self.inspect()
        self.assertEqual(result['mediaFileCount'], 7)
        self.assertEqual(result['photoCandidateCount'], 5)
        self.assertEqual(result['unreferencedMediaCount'], 7)
        self.assertEqual(next(r['kind'] for r in result['mediaFiles'] if r['file'].endswith('menu.svg')), 'likely-icon')
        self.assertEqual(result['status'], 'NOT VERIFIED')
        self.assertEqual(result['missingReferences'], [])

    def test_dynamic_paths_and_upload_endpoints_are_uncertain_not_missing(self):
        self.put('public/photo.jpg')
        self.put('src/Card.vue', '<template><img :src="product.image"><img src="/uploads/user.jpg"></template>')
        result = self.inspect()
        self.assertEqual(result['status'], 'NOT VERIFIED')
        self.assertIsNone(result['unreferencedMediaCount'])
        self.assertEqual(result['missingReferences'], [])

    def test_mapped_media_free_admin_and_css_illustration_are_not_penalized(self):
        self.put('src/Admin.vue', '<template><div class="illustration">Statistics</div></template>')
        self.put('screenshot-map.json', json.dumps({'pages': [{'page': 'Admin', 'module': 'src/Admin.vue',
                                                             'referenceFiles': ['photo-reference.png']}]}))
        result = self.inspect()
        self.assertNotEqual(result['status'], 'FINDINGS')
        self.assertEqual(len(result['pageObservations']), 1)
        self.assertIn('NOT VERIFIED', result['pageObservations'][0]['observation'])

    def test_references_caches_and_outside_symlinks_are_never_read(self):
        outside = self.output / 'outside'
        outside.mkdir()
        (outside / 'secret.jpg').write_text('not customer media')
        (self.frontend / 'linked').symlink_to(outside, target_is_directory=True)
        for name in ('references/r.png', 'ui-references/r.png', 'screenshots/r.png', 'node_modules/pkg/r.png',
                     'dist/r.png', 'validation/old/r.png', 'target/r.png', 'smoke/evidence.png'):
            self.put(name)
        self.put('src/Home.vue', '<img src="../linked/secret.jpg">')
        result = self.inspect()
        self.assertEqual(result['mediaFileCount'], 0)
        self.assertEqual(result['missingReferences'], [])
        self.assertTrue(result['limitations'])

    def report(self, body):
        path = self.output / 'final-smoke/browser/summary.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({'tests': [{'executed': True, 'status': 'PASS', 'attachments': [
            {'name': 'product-diagnostics', 'body': base64.b64encode(json.dumps(body).encode()).decode()}]}]}))
        return path

    def test_existing_runtime_404_and_decode_failures_are_reused(self):
        self.put('src/Home.vue', '<template>Home</template>')
        report = self.report({'url': 'http://127.0.0.1/home', 'images': [{'src': '/photo.png', 'loaded': False}],
                              'responseFailures': [{'url': 'http://127.0.0.1/banner.webp', 'status': 404}]})
        result = scan(self.source, self.output, [report])
        self.assertEqual(result['status'], 'FINDINGS')
        self.assertEqual(result['runtime']['status'], 'FINDINGS')
        self.assertEqual(len(result['brokenRuntimeImages']), 2)
        self.assertTrue(all(r['evidence'] == str(report) for r in result['brokenRuntimeImages']))

    def test_byte_identical_reference_copy_is_not_counted_as_application_media(self):
        image = self.put('public/banner.png', 'frozen reference fixture')
        self.put('index.html', '<img src="/banner.png">')
        manifest = self.output / 'builder/references.json'
        manifest.parent.mkdir()
        manifest.write_text(json.dumps([{'sha256': hashlib.sha256(image.read_bytes()).hexdigest(),
                                         'byteLength': image.stat().st_size}]))
        result = self.inspect()
        self.assertEqual(result['mediaFileCount'], 0)
        self.assertEqual(result['referencedLocalMediaCount'], 0)
        self.assertEqual(result['status'], 'FINDINGS')
        self.assertEqual(result['referenceScreenshots'][0]['confidence'], 'SHA-256 identity')

    def test_runtime_image_success_is_evidence_not_a_new_browser_invocation(self):
        report = self.report({'images': [{'src': '/photo.png', 'loaded': True}]})
        with patch('subprocess.Popen', side_effect=AssertionError('No browser allowed')):
            result = scan(self.source, self.output, [report])
        self.assertEqual(result['runtime']['status'], 'CLEAR')

    def test_stale_evidence_does_not_describe_current_source(self):
        report = self.report({'images': [{'src': '/photo.png', 'loaded': False}]})
        self.put('src/new.vue', '<template>Changed</template>')
        import os
        os.utime(report, ns=(1, 1))
        result = scan(self.source, self.output, [report])
        self.assertEqual(result['brokenRuntimeImages'], [])
        self.assertEqual(result['runtime']['status'], 'NOT VERIFIED')

    def test_real_worker_is_read_only_and_persists_advisory_receipt(self):
        self.put('public/photo.png')
        self.put('index.html', '<img src="/photo.png">')
        before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in self.frontend.rglob('*') if p.is_file()}
        result = advise(self.source, self.output, {})
        self.assertEqual(result['status'], 'CLEAR', result)
        self.assertTrue(result['nonBlocking'])
        self.assertEqual(result['runtime']['status'], 'NOT VERIFIED')
        self.assertEqual(before, {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in self.frontend.rglob('*') if p.is_file()})
        self.assertEqual(json.loads((self.output / 'media-advisory.json').read_text()), result)

    def test_real_timeout_kills_only_worker_and_returns_not_verified(self):
        real_run = subprocess.run
        started = time.monotonic()
        with patch('factory.media_advisory.TIMEOUT', .1), \
             patch('factory.media_advisory.subprocess.run', side_effect=lambda args, **kwargs:
                   real_run([sys.executable, '-c', 'import time; time.sleep(10)'], **kwargs)):
            result = advise(self.source, self.output, {})
        self.assertLess(time.monotonic() - started, 2)
        self.assertEqual(result['status'], 'NOT VERIFIED')

    def test_exception_invalid_output_and_resource_limits_fail_only_advisory(self):
        for effect in (OSError('worker unavailable'), subprocess.CompletedProcess([], 0, 'not JSON', '')):
            with patch('factory.media_advisory.subprocess.run', **(
                    {'side_effect': effect} if isinstance(effect, Exception) else {'return_value': effect})):
                self.assertEqual(advise(self.source, self.output, {})['status'], 'NOT VERIFIED')
        self.put('src/huge.js', 'x' * (512 * 1024 + 1))
        self.assertEqual(advise(self.source, self.output, {})['status'], 'NOT VERIFIED')


class MediaPipelineTests(unittest.TestCase):
    setUp = fixtures.RunnerTests.setUp
    execute = fixtures.RunnerTests.execute

    def test_all_advisory_statuses_preserve_functional_pass_and_never_invoke_fixer(self):
        original = self.folder
        for status in ('CLEAR', 'FINDINGS', 'NOT VERIFIED'):
            self.folder = original / status.replace(' ', '-')
            self.folder.mkdir()
            fixer = Fixer()
            value = {'status': status, 'nonBlocking': True, 'missingReferences': []}
            with patch('factory.media_advisory.advise', return_value=deepcopy(value)):
                result = self.execute(fixer=fixer)
            self.assertEqual((result['status'], result['functionalStatus'], result['executionStatus']), ('PASS', 'PASS', 'COMPLETED'))
            self.assertEqual((fixer.calls, result['repairRounds'], result['provider']), (0, 0, []))
            self.assertIsNone(result['firstFailure'])
            self.assertIsNone(result['finalBlocker'])
            self.assertIn('Media Advisory: ' + status, (self.folder / 'run/REPORT.md').read_text())

    def test_advisory_exception_cannot_stop_existing_source_or_change_verdicts(self):
        builder = Mock(spec=Builder)
        with patch('factory.media_advisory.advise', side_effect=RuntimeError('advisory only')):
            result = self.execute(builder=builder, existing_source=ROOT / 'starter')
        builder.build.assert_not_called()
        self.assertEqual((result['status'], result['functionalStatus'], result['architectureStatus']), ('PASS', 'PASS', 'PASS'))
        self.assertEqual(result['mediaAdvisory']['status'], 'NOT VERIFIED')
        self.assertEqual(result['provider'], [])
        self.assertEqual(self.runtime.stops, 1)

    def test_original_failure_and_final_blocker_are_not_overwritten(self):
        self.smoke.run = Mock(side_effect=RuntimeError('Original acceptance infrastructure failure'))
        with patch('factory.media_advisory.advise', side_effect=TimeoutError('not a new failure')):
            result = self.execute(fixer=Fixer())
        self.assertEqual(result['status'], 'FAIL')
        self.assertIn('Original acceptance infrastructure failure', result['error'])
        for key in ('firstFailure', 'finalBlocker'):
            self.assertEqual(result[key]['stage'], 'api')
            self.assertIn('Original acceptance infrastructure failure', result[key]['reason'])
        self.assertEqual(result['repairRounds'], 0)

    def test_actual_worker_timeout_is_nonblocking_in_native_finalization(self):
        real_run = subprocess.run
        fixer = Fixer()
        with patch('factory.media_advisory.TIMEOUT', .1), \
             patch('factory.media_advisory.subprocess.run', side_effect=lambda args, **kwargs:
                   real_run([sys.executable, '-c', 'import time; time.sleep(10)'], **kwargs)):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], result['executionStatus'], result['mediaAdvisory']['status']),
                         ('PASS', 'COMPLETED', 'NOT VERIFIED'))
        self.assertEqual((fixer.calls, result['repairRounds'], result['provider']), (0, 0, []))

    def test_architecture_security_and_execution_truth_remain_independent(self):
        self.smoke.complete = Mock(return_value={'ok': True, 'safety': {'ok': True, 'status': 'PASS', 'checks': []}})
        with patch('factory.runner.inspect_architecture', return_value=unsupported()), \
             patch('factory.media_advisory.advise', return_value={'status': 'FINDINGS', 'nonBlocking': True}):
            result = self.execute()
        self.assertEqual((result['status'], result['functionalStatus'], result['architectureStatus'], result['securityStatus']),
                         ('PARTIAL', 'PASS', 'NOT VERIFIED', 'PASS'))
