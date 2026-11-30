import io
import json
import os
import socket
import stat
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from generation import demo_assets as assets
from generation.tests.demo_asset_fixture import asset_entry, png_bytes, write_manifest

class DemoAssetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.png = png_bytes()

    def acquire(self, entries=None):
        write_manifest(self.root, entries)
        with patch.object(assets, 'download', return_value=(self.png, 'image/png')) as fetch:
            result = assets.check_assets(self.root, acquire=True)
        return result, fetch

    def test_no_assets_is_backward_compatible_and_does_not_fetch(self):
        with patch.object(assets, 'download') as fetch:
            self.assertEqual('NOT_PRESENT', assets.check_assets(self.root, True)['status'])
            fetch.assert_not_called()

    def test_valid_local_web_asset_provenance_hash_and_offline_repeatability(self):
        result, fetch = self.acquire()
        self.assertEqual('PASS', result['status'], result)
        fetch.assert_called_once()
        item = result['assets'][0]
        self.assertEqual(64, len(item['contentHash']))
        self.assertTrue(item['retrievedAt'].endswith('Z'))
        self.assertEqual((24, 24), (item['width'], item['height']))
        before = (self.root / assets.MANIFEST).read_bytes()
        with patch.object(assets, 'download', side_effect=AssertionError('Offline validation must not download')):
            self.assertEqual('PASS', assets.check_assets(self.root)['status'])
            self.assertEqual('PASS', assets.check_assets(self.root, True)['status'])
        self.assertEqual(before, (self.root / assets.MANIFEST).read_bytes())

    def test_declared_ai_generated_asset_is_rejected_before_network(self):
        result, fetch = self.acquire([asset_entry(origin='AI_GENERATED')])
        self.assertEqual('FAIL', result['status'])
        fetch.assert_not_called()

    def test_license_section_anchor_is_preserved_without_changing_download(self):
        citation = 'https://credits.example.org/photo#Licensing'
        entry = asset_entry(licenseUrl=citation)
        result, fetch = self.acquire([entry])
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(entry['sourceUrl'], fetch.call_args.args[0])
        self.assertEqual(citation, result['assets'][0]['licenseUrl'])
        with patch.object(assets, 'download', side_effect=AssertionError('offline')):
            self.assertEqual('PASS', assets.check_assets(self.root)['status'])
        self.assertEqual(citation, assets.read_manifest(self.root)['assets'][0]['licenseUrl'])

    def test_license_anchor_does_not_allow_unsafe_citation_urls(self):
        for url in ['http://credits.example.org/#license', 'https://user:pass@example.org/#license',
                    'https://example.org:8443/#license', 'https://127.0.0.1/#license',
                    'https://localhost/#license', 'https://example.org/#bad\nanchor']:
            with self.subTest(url=url):
                result, fetch = self.acquire([asset_entry(licenseUrl=url)])
                self.assertEqual('FAIL', result['status'])
                fetch.assert_not_called()

    def test_download_urls_still_reject_fragments(self):
        result, fetch = self.acquire([asset_entry(sourceUrl='https://assets.example.org/photo.png#part')])
        self.assertEqual('FAIL', result['status'])
        fetch.assert_not_called()

    def test_acquired_public_files_are_readable_without_shared_write_or_execute_permissions(self):
        write_manifest(self.root)
        image_path = self.root / asset_entry()['localPath']
        image_path.parent.mkdir(parents=True)
        previous_umask = os.umask(0o077)
        try:
            with patch.object(assets, 'download', return_value=(self.png, 'image/png')):
                result = assets.check_assets(self.root, acquire=True)
        finally:
            os.umask(previous_umask)
        self.assertEqual('PASS', result['status'], result)
        for path in [image_path, self.root / assets.MANIFEST]:
            self.assertEqual(0o644, stat.S_IMODE(path.stat().st_mode), str(path))
        self.assertEqual(self.png, image_path.read_bytes())
        with patch.object(assets, 'download', side_effect=AssertionError('Offline check must not download')):
            self.assertEqual('PASS', assets.check_assets(self.root)['status'])
        self.assertFalse(list(image_path.parent.glob('.asset-*')))

    def test_remote_only_required_asset_is_rejected(self):
        for entry in [asset_entry(localPath='https://assets.example.org/photo.png'), asset_entry(publicPath='https://assets.example.org/photo.png')]:
            result, fetch = self.acquire([entry])
            self.assertEqual('FAIL', result['status'])
            fetch.assert_not_called()

    def test_missing_local_asset_is_not_silently_reacquired(self):
        result, _ = self.acquire()
        (self.root / result['assets'][0]['localPath']).unlink()
        with patch.object(assets, 'download') as fetch:
            self.assertEqual('FAIL', assets.check_assets(self.root, True)['status'])
            fetch.assert_not_called()

    def test_html_error_payload_rejected_without_partial_files(self):
        write_manifest(self.root)
        before = (self.root / assets.MANIFEST).read_bytes()
        with patch.object(assets, 'download', return_value=(b'<html>Not found</html>', 'image/png')):
            result = assets.check_assets(self.root, True)
        self.assertEqual('FAIL', result['status'])
        self.assertFalse((self.root / asset_entry()['localPath']).exists())
        self.assertEqual(before, (self.root / assets.MANIFEST).read_bytes())

    def test_mime_extension_dimensions_empty_and_truncation_are_checked(self):
        for data, mime, suffix in [(self.png, 'text/html', '.png'), (self.png, 'image/png', '.jpg'),
                                   (png_bytes((1, 1)), 'image/png', '.png'), (b'', 'image/png', '.png'),
                                   (self.png[:40], 'image/png', '.png')]:
            with self.assertRaises(assets.AssetError):
                assets.image_facts(data, mime, suffix)

    def test_byte_limit(self):
        with patch.object(assets, 'MAX_BYTES', 20):
            with self.assertRaises(assets.AssetError):
                assets.image_facts(self.png, 'image/png', '.png')

    def test_hash_tampering_rejected(self):
        result, _ = self.acquire()
        item = result['assets'][0]
        item['contentHash'] = '0' * 64
        write_manifest(self.root, [item])
        self.assertEqual('FAIL', assets.check_assets(self.root)['status'])

    def test_unknown_license_and_missing_attribution_rejected(self):
        for entry in [asset_entry(licenseId='UNKNOWN'), asset_entry(licenseNote=''), asset_entry(sourceProvider='')]:
            result, fetch = self.acquire([entry])
            self.assertEqual('FAIL', result['status'])
            fetch.assert_not_called()

    def test_duplicate_acquisition_uses_one_download(self):
        result, fetch = self.acquire([asset_entry(), asset_entry(localPath='frontend/public/demo-assets/other.png', publicPath='/demo-assets/other.png')])
        self.assertEqual('PASS', result['status'])
        self.assertEqual(2, result['acquiredCount'])
        fetch.assert_called_once()

    def test_duplicate_destinations_and_count_limit_rejected_before_fetch(self):
        for entries in [[asset_entry(), asset_entry()], [asset_entry() for _ in range(21)]]:
            result, fetch = self.acquire(entries)
            self.assertEqual('FAIL', result['status'])
            fetch.assert_not_called()

    def test_traversal_symlink_and_existing_file_not_overwritten(self):
        (self.root / 'link').symlink_to(self.root.parent, target_is_directory=True)
        for local in ['../escape.png', '/tmp/escape.png', 'link/escape.png']:
            result, fetch = self.acquire([asset_entry(localPath=local)])
            self.assertEqual('FAIL', result['status'])
            fetch.assert_not_called()
        existing = self.root / asset_entry()['localPath']
        existing.parent.mkdir(parents=True)
        existing.write_bytes(b'original')
        result, fetch = self.acquire()
        self.assertEqual('FAIL', result['status'])
        self.assertEqual(b'original', existing.read_bytes())
        fetch.assert_not_called()

    def test_network_unavailability_has_environment_owner(self):
        write_manifest(self.root)
        with patch.object(assets, 'download', side_effect=socket.timeout('test source unavailable')):
            result = assets.check_assets(self.root, True)
        self.assertEqual('DEGRADED', result['status'])
        self.assertEqual('ENVIRONMENT', result['failureOwner'])

    def test_public_https_only_and_private_dns_rejection(self):
        for url in ['http://example.org/a.png', 'file:///etc/passwd', 'https://user:pass@example.org/a.png', 'https://example.org:8443/a.png']:
            with self.assertRaises(assets.AssetError):
                assets.source_url(url)
        for ip in ['127.0.0.1', '10.0.0.1', '169.254.169.254', '::1', '192.0.2.1', '224.0.0.1']:
            with patch.object(socket, 'getaddrinfo', return_value=[(2, 1, 6, '', (ip, 443))]), patch.object(socket, 'create_connection') as connect:
                with self.assertRaises(assets.AssetError):
                    assets._download_https(asset_entry()['sourceUrl'], time.monotonic() + 10)
                connect.assert_not_called()

    def test_https_pins_public_address_and_rejects_redirect_without_following(self):
        response = MagicMock(status=302)
        connection = MagicMock()
        connection.getresponse.return_value = response
        with patch.object(socket, 'getaddrinfo', return_value=[(2, 1, 6, '', ('8.8.8.8', 443))]), patch.object(socket, 'create_connection') as connect, patch.object(assets.ssl, 'create_default_context') as tls, patch.object(assets.http.client, 'HTTPSConnection', return_value=connection):
            with self.assertRaises(assets.AssetError):
                assets._download_https(asset_entry()['sourceUrl'], time.monotonic() + 10)
            self.assertEqual(('8.8.8.8', 443), connect.call_args[0][0])
            self.assertEqual('assets.example.org', tls.return_value.wrap_socket.call_args[1]['server_hostname'])
            tls.return_value.set_alpn_protocols.assert_called_once_with(['http/1.1'])
            connection.request.assert_called_once()

    def test_response_read_is_bounded_and_deadline_enforced(self):
        connection = MagicMock()
        with self.assertRaises(assets.AssetError):
            assets._read_response(io.BytesIO(b'abc'), connection, time.monotonic() - 1)
        with patch.object(assets, 'MAX_BYTES', 2):
            with self.assertRaises(assets.AssetError):
                assets._read_response(io.BytesIO(b'abc'), connection, time.monotonic() + 1)

    def test_unknown_manifest_fields_and_partial_receipt_rejected(self):
        for entry in [asset_entry(aiGenerated=True), asset_entry(contentHash='0' * 64)]:
            result, fetch = self.acquire([entry])
            self.assertEqual('FAIL', result['status'])
            fetch.assert_not_called()

    def test_offline_policy_rejects_private_literal_source(self):
        for url in ['https://127.0.0.1/a.png', 'https://localhost/a.png', 'https://224.0.0.1/a.png']:
            result, fetch = self.acquire([asset_entry(sourceUrl=url)])
            self.assertEqual('FAIL', result['status'])
            fetch.assert_not_called()

    def test_worker_timeout_bounds_dns_tls_and_headers(self):
        import subprocess
        with patch.object(assets.subprocess, 'run', side_effect=subprocess.TimeoutExpired('test', 1)):
            with self.assertRaises(assets.AssetError) as raised:
                assets.download(asset_entry()['sourceUrl'], time.monotonic() + 1)
        self.assertEqual('ENVIRONMENT', raised.exception.owner)

    def test_worker_abrupt_failure_is_environment_owned(self):
        process = MagicMock(returncode=1, stdout=b'')
        with patch.object(assets.subprocess, 'run', return_value=process):
            with self.assertRaises(assets.AssetError) as raised:
                assets.download(asset_entry()['sourceUrl'], time.monotonic() + 1)
        self.assertEqual('ENVIRONMENT', raised.exception.owner)

    def test_worker_receipt_preserves_bytes_and_deadline(self):
        receipt = {'body': assets.base64.b64encode(self.png).decode('ascii'), 'mimeType': 'image/png'}
        process = MagicMock(returncode=0, stdout=json.dumps(receipt).encode('utf-8'))
        with patch.object(assets.subprocess, 'run', return_value=process) as worker:
            result = assets.download(asset_entry()['sourceUrl'], time.monotonic() + 1)
        self.assertEqual((self.png, 'image/png'), result)
        self.assertLessEqual(worker.call_args[1]['timeout'], 1)
        self.assertNotIn('shell', worker.call_args[1])

    def test_successful_transport_returns_actual_response_bytes(self):
        response = MagicMock(status=200)
        response.read1.side_effect = [self.png, b'']
        response.getheader.return_value = 'image/png; charset=binary'
        connection = MagicMock()
        connection.getresponse.return_value = response
        with patch.object(socket, 'getaddrinfo', return_value=[(2, 1, 6, '', ('8.8.8.8', 443))]), patch.object(socket, 'create_connection'), patch.object(assets.ssl, 'create_default_context'), patch.object(assets.http.client, 'HTTPSConnection', return_value=connection):
            result = assets._download_https(asset_entry()['sourceUrl'], time.monotonic() + 1)
        self.assertEqual((self.png, 'image/png'), result)
        connection.close.assert_called_once()

    def test_total_size_and_completed_manifest_size_fail_before_localization(self):
        for key, limit in [('MAX_TOTAL_BYTES', 1), ('MAX_MANIFEST_BYTES', 700)]:
            write_manifest(self.root)
            before = (self.root / assets.MANIFEST).read_bytes()
            self.assertLess(len(before), 700)
            with patch.object(assets, key, limit), patch.object(assets, 'download', return_value=(self.png, 'image/png')):
                result = assets.check_assets(self.root, True)
            self.assertEqual('FAIL', result['status'], result)
            self.assertFalse((self.root / asset_entry()['localPath']).exists())
            self.assertEqual(before, (self.root / assets.MANIFEST).read_bytes())

if __name__ == '__main__':
    unittest.main()
