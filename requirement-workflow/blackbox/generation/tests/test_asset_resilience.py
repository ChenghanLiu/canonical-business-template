import hashlib
import http.server
import json
import socket
import ssl
import sys
import tempfile
import threading
import time
import unittest
from contextlib import ExitStack
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from generation import demo_assets as assets
from generation.tests.demo_asset_fixture import asset_entry, png_bytes, write_manifest


def write_plan(root, dependencies=None, alternate=False):
    policy = {'localPath': asset_entry()['localPath'], 'buildDependencies': dependencies or []}
    if alternate:
        policy.update(expectedContentHash=hashlib.sha256(png_bytes()).hexdigest(), alternates=[{
            'sourceUrl': 'https://mirror.example.org/same.png', 'sourceProvider': 'Licensed fixture mirror',
            'licenseId': 'CC0-1.0', 'licenseUrl': 'https://creativecommons.org/publicdomain/zero/1.0/',
            'licenseNote': 'Same fixture bytes, public-domain test credit.',
        }])
    plan = {'schemaVersion': 1, 'manifestHash': hashlib.sha256((root / assets.MANIFEST).read_bytes()).hexdigest(), 'assets': [policy]}
    (root / assets.ACQUISITION_PLAN).write_text(json.dumps(plan))
    return plan


class AssetResilienceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        write_manifest(self.root)
        self.png = png_bytes()

    def run_fetch(self, responses):
        with patch.object(assets, 'download', side_effect=responses) as fetch, patch.object(assets.time, 'sleep') as sleeper:
            result = assets.check_assets(self.root, True)
        return result, fetch, sleeper

    def unavailable(self, status=429, retry_after=None):
        return assets.AssetError('Controlled HTTP %s' % status, 'ENVIRONMENT', status, retry_after, status in assets.RETRYABLE_STATUSES)

    def test_transient_retry_recovery(self):
        result, fetch, sleeper = self.run_fetch([self.unavailable(), (self.png, 'image/png')])
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(2, fetch.call_count)
        events = result['acquisition'][0]['attempts']
        self.assertEqual([429, 200], [e['httpStatus'] for e in events])
        self.assertEqual(1, events[0]['delayUsedSeconds'])
        self.assertEqual(asset_entry()['sourceUrl'], result['assets'][0]['sourceUrl'])
        sleeper.assert_called_once_with(1)

    def test_legacy_request_never_accepts_unproven_screenshot_provenance(self):
        from generation import browser_assets
        with patch.object(assets, 'download', side_effect=self.unavailable()), patch.object(assets.time, 'sleep'), \
                patch.object(browser_assets, 'capture') as capture:
            result = assets.check_assets(self.root, True)
        self.assertEqual('DEGRADED', result['status'], result)
        self.assertEqual([], result['assets'])
        capture.assert_not_called()

    def test_retry_exhaustion(self):
        result, fetch, sleeper = self.run_fetch([self.unavailable()] * 3)
        self.assertEqual('DEGRADED', result['status'])
        self.assertEqual('ENVIRONMENT', result['failureOwner'])
        self.assertEqual(3, fetch.call_count)
        self.assertEqual([1, 2], [c.args[0] for c in sleeper.call_args_list])
        self.assertEqual(3, len(result['acquisition'][0]['attempts']))
        self.assertFalse((self.root / asset_entry()['localPath']).exists())

    def test_retry_after_seconds_date_and_long_wait_are_bounded(self):
        for header in ['2', format_datetime(datetime.fromtimestamp(102, timezone.utc), usegmt=True)]:
            with self.subTest(header=header), patch.object(assets.time, 'time', return_value=100):
                result, fetch, sleeper = self.run_fetch([self.unavailable(503, header), (self.png, 'image/png')])
                self.assertEqual('PASS', result['status'])
                sleeper.assert_called_once_with(2)
            (self.root / asset_entry()['localPath']).unlink()
            write_manifest(self.root)
        result, fetch, sleeper = self.run_fetch([self.unavailable(429, '3600')])
        self.assertEqual('DEGRADED', result['status'])
        fetch.assert_called_once()
        sleeper.assert_not_called()
        self.assertIn('retrySuppressed', result['acquisition'][0]['attempts'][0])

    def test_ten_second_retry_after_is_honored_within_existing_batch_budget(self):
        result, fetch, sleeper = self.run_fetch([self.unavailable(429, '10'), (self.png, 'image/png')])
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(2, fetch.call_count)
        sleeper.assert_called_once_with(10)

    def test_permanent_404_not_retried(self):
        result, fetch, sleeper = self.run_fetch([self.unavailable(404)])
        self.assertEqual('DEGRADED', result['status'])
        fetch.assert_called_once()
        sleeper.assert_not_called()
        self.assertEqual(404, result['acquisition'][0]['attempts'][0]['httpStatus'])

    def test_invalid_image_does_not_retry_or_fallback(self):
        write_plan(self.root, alternate=True)
        result, fetch, sleeper = self.run_fetch([(b'<html>error</html>', 'image/png')])
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('CUSTOMER_CODE', result['failureOwner'])
        fetch.assert_called_once()
        sleeper.assert_not_called()

    def test_provider_fallback_preserves_failed_attempts_and_successful_provenance(self):
        plan = write_plan(self.root, alternate=True)
        result, fetch, _ = self.run_fetch([self.unavailable(), self.unavailable(), (self.png, 'image/png')])
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(3, fetch.call_count)
        accepted = result['assets'][0]
        alternate = plan['assets'][0]['alternates'][0]
        for key in assets.SOURCE_FIELDS:
            self.assertEqual(alternate[key], accepted[key])
        self.assertEqual(plan['assets'][0]['expectedContentHash'], accepted['contentHash'])
        self.assertEqual([429, 429, 200], [e['httpStatus'] for e in result['acquisition'][0]['attempts']])
        self.assertEqual('PASS', assets.check_assets(self.root)['status'])
        # Delivery uses the original completed manifest contract, not the plan.
        self.assertEqual(assets.REQUEST_FIELDS | assets.RECEIPT_FIELDS | {'acquisitionMethod'}, set(accepted))
        with patch.object(assets, 'download', side_effect=AssertionError('offline')):
            self.assertEqual('PASS', assets.check_assets(self.root, True)['status'])

    def test_all_providers_fail_with_one_total_attempt_budget(self):
        write_plan(self.root, alternate=True)
        result, fetch, _ = self.run_fetch([self.unavailable()] * 3)
        self.assertEqual('DEGRADED', result['status'])
        self.assertEqual(3, fetch.call_count)
        self.assertEqual(2, len({e['sourceProvider'] for e in result['acquisition'][0]['attempts']}))

    def test_alternate_license_citation_retains_section_anchor(self):
        plan = write_plan(self.root, alternate=True)
        citation = 'https://credits.example.org/mirror#License'
        plan['assets'][0]['alternates'][0]['licenseUrl'] = citation
        (self.root / assets.ACQUISITION_PLAN).write_text(json.dumps(plan))
        result, fetch, _ = self.run_fetch([self.unavailable(404), (self.png, 'image/png')])
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(2, fetch.call_count)
        self.assertEqual(citation, result['assets'][0]['licenseUrl'])
        self.assertEqual('PASS', assets.check_assets(self.root)['status'])

    def test_fallback_requires_exact_hash_safe_provenance_and_manifest_binding(self):
        for change in ['hash', 'license', 'private', 'manifest', 'deps']:
            plan = write_plan(self.root, alternate=True)
            policy = plan['assets'][0]
            if change == 'hash':
                del policy['expectedContentHash']
            elif change == 'license':
                policy['alternates'][0]['licenseId'] = 'UNKNOWN'
            elif change == 'private':
                policy['alternates'][0]['sourceUrl'] = 'https://127.0.0.1/private.png'
            elif change == 'manifest':
                plan['manifestHash'] = '0' * 64
            else:
                policy['buildDependencies'] = ['businessWorkflow']
            (self.root / assets.ACQUISITION_PLAN).write_text(json.dumps(plan))
            result, fetch, _ = self.run_fetch([])
            self.assertEqual('FAIL', result['status'], change)
            self.assertFalse(result['executionSafe'])
            fetch.assert_not_called()

    def test_fallback_hash_mismatch_is_not_retryable(self):
        plan = write_plan(self.root, alternate=True)
        plan['assets'][0]['expectedContentHash'] = '0' * 64
        (self.root / assets.ACQUISITION_PLAN).write_text(json.dumps(plan))
        result, fetch, _ = self.run_fetch([(self.png, 'image/png')])
        self.assertEqual('FAIL', result['status'])
        fetch.assert_called_once()

    def test_declared_build_dependencies_retained_on_failure(self):
        write_plan(self.root, ['frontendBuild', 'frontendTests'])
        result, _, _ = self.run_fetch([self.unavailable()] * 3)
        self.assertEqual(['frontendBuild', 'frontendTests'], result['blockedChecks'])
        self.assertTrue(result['executionSafe'])

    def test_framework_publication_loss_is_framework_owned(self):
        with patch.object(assets, '_atomic_write'), patch.object(assets, 'download', return_value=(self.png, 'image/png')):
            result = assets.check_assets(self.root, True)
        self.assertEqual('FRAMEWORK', result['failureOwner'])
        self.assertFalse(result['executionSafe'])

    def test_tls_failure_is_not_retried(self):
        result, fetch, sleeper = self.run_fetch([ssl.SSLCertVerificationError('invalid trust')])
        self.assertEqual('DEGRADED', result['status'])
        fetch.assert_called_once()
        sleeper.assert_not_called()

    def test_transient_reset_and_5xx_recover(self):
        for exc in [ConnectionResetError('reset')] + [self.unavailable(s) for s in [502, 503, 504]]:
            result, fetch, _ = self.run_fetch([exc, (self.png, 'image/png')])
            self.assertEqual('PASS', result['status'], result)
            self.assertEqual(2, fetch.call_count)
            (self.root / asset_entry()['localPath']).unlink()
            write_manifest(self.root)

    def test_retry_after_deadline_never_retries_early(self):
        attempts = []
        with patch.object(assets, 'download', side_effect=self.unavailable(429, '2')) as fetch, patch.object(assets.time, 'sleep') as sleeper:
            with self.assertRaises(assets.AssetError):
                assets.acquire_image(asset_entry(), {}, time.monotonic() + .1, attempts, {})
        fetch.assert_called_once()
        sleeper.assert_not_called()

    def test_real_controlled_http_server_429_then_image(self):
        data, requests = self.png, []
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append(self.path)
                self.send_response(429 if len(requests) == 1 else 200)
                self.send_header('Retry-After', '0')
                self.send_header('Content-Type', 'image/png')
                self.end_headers()
                if len(requests) > 1:
                    self.wfile.write(data)
            def log_message(self, *args):
                pass
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        connect = socket.create_connection
        try:
            # Only the test transport is redirected to a real controlled server.
            # Production still validates/pins public DNS and verifies TLS.
            with ExitStack() as stack:
                stack.enter_context(patch.object(assets, 'download', side_effect=assets._download_https))
                stack.enter_context(patch.object(assets.socket, 'getaddrinfo', return_value=[(2, 1, 6, '', ('8.8.8.8', 443))]))
                stack.enter_context(patch.object(assets.socket, 'create_connection', side_effect=lambda *a, **k: socket_connect(connect, server.server_address)))
                tls = stack.enter_context(patch.object(assets.ssl, 'create_default_context'))
                tls.return_value.wrap_socket.side_effect = lambda raw, **kwargs: raw
                result = assets.check_assets(self.root, True)
            self.assertEqual('PASS', result['status'], result)
            self.assertEqual(2, len(requests))
            self.assertEqual([429, 200], [e['httpStatus'] for e in result['acquisition'][0]['attempts']])
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


def socket_connect(unused, address):
    # Avoid the patched DNS resolver when connecting the fixture socket.
    connection = socket.socket()
    connection.settimeout(2)
    connection.connect(address)
    return connection


if __name__ == '__main__':
    unittest.main()
