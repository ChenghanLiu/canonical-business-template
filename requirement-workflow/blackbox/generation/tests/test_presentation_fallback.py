"""Optional presentation is degraded honestly; functional assets stay mandatory."""
import functools
import hashlib
import http.server
import json
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from generation import demo_assets as assets, presentation_fallback as fallback
from generation.tests.demo_asset_fixture import asset_entry, png_bytes, write_manifest


class PresentationFallbackTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def acquire(self, entry=None, failure=None):
        path = write_manifest(self.root, [entry or asset_entry(required=False)])
        original = path.read_bytes()
        failure = failure or assets.AssetError('HTTP 429', 'ENVIRONMENT', 429, '60', True)
        with patch.object(assets, 'download', side_effect=failure) as fetch:
            result = assets.check_assets(self.root, acquire=True)
        self.assertEqual(original, path.read_bytes())
        return result, fetch.call_count

    def test_optional_rate_limit_is_local_degradation_not_acquisition_success(self):
        result, count = self.acquire()
        self.assertEqual(1, count)
        self.assertTrue(assets.presentation_degraded(result), result)
        self.assertEqual([], result['assets'])
        self.assertEqual(0, result['acquiredCount'])
        self.assertEqual(1, result['placeholderCount'])
        self.assertEqual([], result['blockedChecks'])
        receipt = result['fallbackAssets'][0]
        self.assertEqual(fallback.ORIGIN, receipt['origin'])
        self.assertNotIn('retrievedAt', receipt)
        self.assertNotIn('sourceUrl', receipt)
        self.assertEqual('FAIL', result['acquisition'][0]['attempts'][0]['status'])
        self.assertEqual(429, result['acquisition'][0]['attempts'][0]['httpStatus'])
        self.assertEqual(receipt['contentHash'], hashlib.sha256((self.root / receipt['localPath']).read_bytes()).hexdigest())

    def test_dns_failure_is_bounded_and_optional(self):
        with patch.object(assets.time, 'sleep'):
            result, count = self.acquire(failure=socket.gaierror(socket.EAI_AGAIN, 'temporary DNS failure'))
        self.assertLessEqual(count, assets.MAX_ACQUISITION_ATTEMPTS)
        self.assertTrue(assets.presentation_degraded(result), result)

    def test_unsupported_remote_payload_has_truthful_environment_receipt(self):
        write_manifest(self.root, [asset_entry(required=False)])
        with patch.object(assets, 'download', return_value=(b'<svg/>', 'image/svg+xml')) as fetch:
            result = assets.check_assets(self.root, True)
        self.assertEqual(1, fetch.call_count)
        self.assertTrue(assets.presentation_degraded(result), result)
        attempt = result['acquisition'][0]['attempts'][0]
        self.assertEqual('FAIL', attempt['status'])
        self.assertEqual('ENVIRONMENT', attempt['failureOwner'])
        self.assertTrue(attempt['presentationUnavailable'])

    def test_required_assets_are_not_substituted(self):
        result, _ = self.acquire(asset_entry(required=True))
        self.assertFalse(assets.presentation_degraded(result))
        self.assertEqual('REQUIRED_DEMO_ASSET', result['degradationClass'])
        self.assertFalse((self.root / fallback.MANIFEST).exists())
        with patch.object(assets, 'download', return_value=(b'<svg/>', 'image/svg+xml')):
            result = assets.check_assets(self.root, True)
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('CUSTOMER_CODE', result['failureOwner'])

    def test_valid_localized_assets_are_retained_without_network(self):
        write_manifest(self.root, [asset_entry(required=False)])
        with patch.object(assets, 'download', return_value=(png_bytes(), 'image/png')):
            self.assertEqual('PASS', assets.check_assets(self.root, True)['status'])
        before = (self.root / assets.MANIFEST).read_bytes()
        with patch.object(assets, 'download', side_effect=AssertionError('no reacquisition')):
            self.assertEqual('PASS', assets.check_assets(self.root, True)['status'])
        self.assertEqual(before, (self.root / assets.MANIFEST).read_bytes())
        self.assertFalse((self.root / fallback.MANIFEST).exists())

    def test_offline_restore_validates_and_serves_actual_placeholder_bytes(self):
        result, _ = self.acquire()
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(self.root / 'frontend/public'))
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with patch.object(assets, 'download', side_effect=AssertionError('offline')):
                serving = assets.verify_served_assets(self.root, 'http://127.0.0.1:%s' % server.server_port)
            self.assertTrue(assets.presentation_degraded(serving), serving)
            self.assertEqual(result['fallbackAssets'][0]['contentHash'], serving['served'][0]['contentHash'])
            self.assertEqual(200, serving['served'][0]['httpStatus'])
        finally:
            server.shutdown()
            server.server_close()
            worker.join()

    def test_tampered_placeholder_and_required_relabel_fail_closed(self):
        result, _ = self.acquire()
        manifest = self.root / assets.MANIFEST
        original = manifest.read_bytes()
        doc = json.loads(original)
        doc['assets'][0]['required'] = True
        manifest.write_text(json.dumps(doc))
        self.assertEqual('FAIL', assets.check_assets(self.root)['status'])
        manifest.write_bytes(original)
        (self.root / result['fallbackAssets'][0]['localPath']).write_bytes(png_bytes())
        self.assertEqual('FAIL', assets.check_assets(self.root)['status'])

    def test_changed_request_or_sidecar_identity_fails_closed(self):
        self.acquire()
        path = self.root / fallback.MANIFEST
        doc = json.loads(path.read_text())
        doc['assets'][0]['requestHash'] = '0' * 64
        path.write_text(json.dumps(doc))
        self.assertEqual('FAIL', assets.check_assets(self.root)['status'])

    def test_private_source_and_expected_hash_mismatch_never_fallback(self):
        write_manifest(self.root, [asset_entry(required=False, sourceUrl='https://127.0.0.1/private.png')])
        with patch.object(assets, 'download') as fetch:
            self.assertEqual('FAIL', assets.check_assets(self.root, True)['status'])
        fetch.assert_not_called()
        manifest = write_manifest(self.root, [asset_entry(required=False)])
        plan = {'schemaVersion': 1, 'manifestHash': hashlib.sha256(manifest.read_bytes()).hexdigest(),
                'assets': [{'localPath': asset_entry()['localPath'], 'buildDependencies': [], 'expectedContentHash': '0' * 64}]}
        (self.root / assets.ACQUISITION_PLAN).write_text(json.dumps(plan))
        with patch.object(assets, 'download', return_value=(png_bytes(), 'image/png')):
            self.assertEqual('FAIL', assets.check_assets(self.root, True)['status'])
        self.assertFalse((self.root / fallback.MANIFEST).exists())

    def test_supported_placeholder_formats_decode_and_are_deterministic(self):
        for suffix in ('png', 'jpg', 'jpeg', 'webp'):
            entry = asset_entry(required=False, localPath='frontend/public/asset.' + suffix)
            body, receipt = fallback.create(entry, 'DNS failure')
            self.assertEqual((body, receipt), fallback.create(entry, 'DNS failure'))
            self.assertEqual(256, receipt['width'])
            self.assertEqual(160, receipt['height'])

    def test_generation_module_carries_required_optional_and_truth_policy(self):
        from generation.prompt_compiler import load_prompt_modules
        module = next(m for m in load_prompt_modules() if m['title'] == 'Customer Completeness Rules')
        for text in ('required: true', 'required: false', 'Never relabel', 'DEGRADED',
                     'Do not fabricate that sidecar', 'AI-generated'):
            self.assertIn(text, module['content'])

    def test_valid_placeholder_keeps_customer_runtime_and_visual_failures_owned(self):
        from types import SimpleNamespace
        from acceptance_runtime import OwnedAcceptanceRuntime, RuntimeFailure
        from visual_qa.visual_qa import unavailable_asset_resources
        self.acquire()
        runtime = object.__new__(OwnedAcceptanceRuntime)
        runtime.created, runtime.workspace, runtime.evidence = True, self.root, {}
        failure = RuntimeFailure('Customer runtime failed', 'CUSTOMER_CODE')
        self.assertIs(failure, runtime.attribute_startup_failure(failure))
        context = SimpleNamespace(values=lambda: None, workspace=self.root, frontend_urls=['http://127.0.0.1:1234'])
        self.assertEqual({}, unavailable_asset_resources(context))

    def test_mixed_required_and_optional_dependencies_keep_required_blocking(self):
        from input_attribution import unavailable_input_attribution
        optional = asset_entry(required=False)
        required = asset_entry(localPath='frontend/public/required.png', publicPath='/required.png',
                               sourceUrl='https://assets.example.org/required.png')
        manifest = write_manifest(self.root, [optional, required])
        plan = {'schemaVersion': 1, 'manifestHash': hashlib.sha256(manifest.read_bytes()).hexdigest(),
                'assets': [{'localPath': optional['localPath'], 'buildDependencies': ['frontendBuild']},
                           {'localPath': required['localPath'], 'buildDependencies': ['backendTests']}]}
        (self.root / assets.ACQUISITION_PLAN).write_text(json.dumps(plan))
        with patch.object(assets, 'download', side_effect=assets.AssetError('HTTP 429', 'ENVIRONMENT', 429, '60', True)):
            result = assets.check_assets(self.root, True)
        self.assertEqual(['backendTests'], result['blockedChecks'])
        self.assertEqual('REQUIRED_DEMO_ASSET', result['degradationClass'])
        self.assertEqual(1, len(result['fallbackAssets']))
        attribution = unavailable_input_attribution(result, 'Controlled failure')
        self.assertEqual([required['localPath']], [a['localPath'] for a in attribution['unavailableInputs']])


if __name__ == '__main__':
    unittest.main()
