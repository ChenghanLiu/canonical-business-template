"""Pending localization is not a failed customer implementation assertion."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from generation import demo_assets as assets
from generation.tests.demo_asset_fixture import asset_entry, png_bytes, write_manifest
from generation.tests.test_asset_resilience import write_plan


class PendingAssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        write_manifest(self.root)

    def test_pending_offline_state_preserves_environment_ownership_without_fetch(self):
        before = (self.root / assets.MANIFEST).read_bytes()
        with patch.object(assets, 'download', side_effect=assets.AssetError('Rate limited', 'ENVIRONMENT', 429, '3600', True)):
            original = assets.check_assets(self.root, acquire=True)
        with patch.object(assets, 'download', side_effect=AssertionError('Offline acquisition')):
            offline = assets.check_assets(self.root)
            served = assets.verify_served_assets(self.root, 'http://127.0.0.1:1')
        for result in (original, offline, served):
            self.assertEqual(('DEGRADED', 'ENVIRONMENT'), (result['status'], result['failureOwner']), result)
            self.assertEqual('PENDING_ACQUISITION', result['unavailableAssets'][0]['state'])
        self.assertEqual(before, (self.root / assets.MANIFEST).read_bytes())

    def test_acquired_missing_file_remains_customer_failure(self):
        with patch.object(assets, 'download', return_value=(png_bytes(), 'image/png')):
            result = assets.check_assets(self.root, acquire=True)
        (self.root / result['assets'][0]['localPath']).unlink()
        result = assets.check_assets(self.root)
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (result['status'], result['failureOwner']))

    def test_pending_entry_cannot_hide_a_corrupt_completed_entry(self):
        with patch.object(assets, 'download', return_value=(png_bytes(), 'image/png')):
            acquired = assets.check_assets(self.root, acquire=True)['assets'][0]
        acquired['contentHash'] = '0' * 64
        write_manifest(self.root, [asset_entry(localPath='other.png', publicPath='/other.png'), acquired])
        result = assets.check_assets(self.root)
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (result['status'], result['failureOwner']))
        self.assertEqual(1, len(result['unavailableAssets']))

    def test_unavailable_asset_does_not_discard_independent_localization_or_dependencies(self):
        second = asset_entry(localPath='other.png', publicPath='/other.png', sourceUrl='https://assets.example.org/other.png')
        write_manifest(self.root, [asset_entry(), second])
        write_plan(self.root, ['frontendBuild'])
        with patch.object(assets, 'download', side_effect=[assets.AssetError('Unavailable', 'ENVIRONMENT', 404), (png_bytes(), 'image/png')]) as fetch:
            result = assets.check_assets(self.root, acquire=True)
        self.assertEqual('DEGRADED', result['status'], result)
        self.assertEqual(2, fetch.call_count)
        self.assertEqual(['frontendBuild'], result['blockedChecks'])
        self.assertEqual('other.png', result['assets'][0]['localPath'])
        self.assertEqual(png_bytes(), (self.root / 'other.png').read_bytes())
        plan = json.loads((self.root / assets.ACQUISITION_PLAN).read_text())
        self.assertEqual(hashlib.sha256((self.root / assets.MANIFEST).read_bytes()).hexdigest(), plan['manifestHash'])
        with patch.object(assets, 'download', return_value=(png_bytes(), 'image/png')) as fetch:
            final = assets.check_assets(self.root, acquire=True)
        self.assertEqual('PASS', final['status'], final)
        fetch.assert_called_once()
        self.assertEqual(2, len(final['assets']))

    def test_pending_path_with_existing_unverified_file_is_not_environment_absence(self):
        path = self.root / asset_entry()['localPath']
        path.parent.mkdir(parents=True)
        path.write_bytes(png_bytes())
        result = assets.check_assets(self.root)
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (result['status'], result['failureOwner']))


if __name__ == '__main__':
    unittest.main()
