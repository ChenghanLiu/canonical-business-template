"""Post-repair public-asset preparation and native Stage-2 receipt coherence."""
import functools
import http.server
import json
import sys
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from generation import demo_assets
from generation.provider import boundary
from generation.revalidation import Stage2Revalidator, continue_stage2
from generation.tests.demo_asset_fixture import png_bytes, write_manifest
from generation.tests import test_early_repair as early
from repair.bounded_repair import validate_revalidation, source_file_hashes


class ManifestRepair:
    calls = 0

    def repair(self, prompt, customer, result_path, timeout):
        self.calls += 1
        manifest = customer / demo_assets.MANIFEST
        data = json.loads(manifest.read_text())
        for item in data['assets']:
            item.pop('unsupportedMetadata')
        manifest.write_text(json.dumps(data))
        result_path.write_text(json.dumps(dict(schemaVersion=1, round=self.calls, status='FIXED',
            customerWorkspace=str(customer), sourceFilesChanged=[demo_assets.MANIFEST],
            summary='Corrected fixture metadata only', findingsAddressed=['stage2:demoAssets'],
            findingsNotAddressed=[], customerLocalChecks=[], unresolvedIssues=[])))
        return {'status': 'PASS'}


class ManifestThenImageRepair:
    calls = 0

    def repair(self, prompt, customer, result_path, timeout):
        self.calls += 1
        manifest = customer / demo_assets.MANIFEST
        data = json.loads(manifest.read_text())
        if self.calls == 1:
            data['assets'][0].pop('unsupportedMetadata')
        else:
            data['assets'][0]['sourceUrl'] = 'https://assets.example.org/replacement.png'
        manifest.write_text(json.dumps(data))
        result_path.write_text(json.dumps(dict(schemaVersion=1, round=self.calls, status='FIXED',
            customerWorkspace=str(customer), sourceFilesChanged=[demo_assets.MANIFEST],
            summary='Corrected fixture metadata or unsupported source image',
            findingsAddressed=['stage2:demoAssets'], findingsNotAddressed=[],
            customerLocalChecks=[], unresolvedIssues=[])))
        return {'status': 'PASS'}


class RepairAssetFinalizationTests(unittest.TestCase):
    setUp = early.EarlyRepairTests.setUp

    def checks(self):
        return dict(demoAssets=demo_assets.check_assets(self.customer), acceptanceHooks={'status': 'NOT_PRESENT'},
            backendBuild={'status': 'PASS'}, frontendBuild=boundary.verify_frontend_build(self.customer),
            customerTests={'status': 'NOT_PRESENT'}, runtimeStartup={'status': 'PASS'})

    def test_pending_receipt_is_valid_and_retains_environment_owner(self):
        write_manifest(self.customer)
        with patch('generation.revalidation.verify_engineering', return_value=self.checks()):
            result = Stage2Revalidator(self.context, self.framework)(self.customer, self.root / 'check')
        self.assertEqual('PASS', validate_revalidation(result)['status'], result)
        self.assertEqual('BLOCKED', result['stage2']['status'])
        self.assertEqual('COMPLETED_WITH_FINDINGS', result['engineeringStatus'])
        self.assertEqual('FREEZE_BINDINGS_AND_RUN_STAGE3_4_5', result['continuation'])
        self.assertEqual(['ENVIRONMENT'], [f['failureOwner'] for f in result['findings']])

    def test_validation_snapshot_omits_maven_cache_but_keeps_project_configuration(self):
        cache = self.customer / '.m2/repository/example/library.jar'
        cache.parent.mkdir(parents=True)
        cache.write_bytes(b'dependency')
        config = self.customer / '.mvn/maven.config'
        config.parent.mkdir()
        config.write_text('-Dfixture=true\n')

        def check(snapshot, *args, **kwargs):
            self.assertFalse((snapshot / '.m2').exists())
            self.assertEqual(config.read_text(), (snapshot / '.mvn/maven.config').read_text())
            self.assertEqual(boundary.tree_hash(self.customer), boundary.tree_hash(snapshot))
            return self.checks()

        with patch('generation.revalidation.verify_engineering', side_effect=check) as verify:
            result = Stage2Revalidator(self.context, self.framework)(self.customer, self.root / 'check')
        verify.assert_called_once()
        self.assertTrue(result['sourceHashVerified'])
        self.assertEqual('PASS', result['status'], result)

    def test_exception_after_checks_keeps_valid_status_and_original_receipts(self):
        checks = self.checks()
        with patch('generation.revalidation.verify_engineering', return_value=checks), \
                patch.object(boundary, 'engineering_status', side_effect=ValueError('fixture exception')):
            result = Stage2Revalidator(self.context, self.framework)(self.customer, self.root / 'check')
        self.assertEqual('PASS', validate_revalidation(result)['status'])
        self.assertEqual('PASS', result['stage2']['backendBuild']['status'])
        self.assertEqual('BLOCKED', result['stage2']['status'])
        self.assertEqual('FRAMEWORK', result['findings'][-1]['failureOwner'])

    def test_degradation_does_not_turn_unexecuted_runtime_into_success(self):
        write_manifest(self.customer)
        checks = self.checks()
        self.assertEqual('COMPLETED_WITH_FINDINGS', boundary.engineering_status(checks))
        checks['runtimeStartup'] = {'status': 'NOT_RUN'}
        self.assertEqual('FAIL', boundary.engineering_status(checks))

    def test_host_finalization_rejects_undeclared_source_mutation(self):
        def corrupt(*args, **kwargs):
            (self.customer / 'frontend/app.css').write_text('changed')
            return {'status': 'PASS'}
        revalidator = Stage2Revalidator(self.context, self.framework)
        with patch.object(boundary, 'check_assets', side_effect=corrupt), \
                self.assertRaisesRegex(Exception, 'undeclared source'):
            revalidator.prepare_source(self.customer, self.root / 'prepare')

    def runtime(self, workspace, run_id, timeout_seconds=30, assets=None):
        result = early.EarlyRepairTests.runtime(self, workspace, run_id, timeout_seconds, assets)
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(workspace / 'frontend/public'))
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            result['demoAssets'] = demo_assets.verify_served_assets(workspace, 'http://127.0.0.1:%s' % server.server_port)
        finally:
            server.shutdown()
            server.server_close()
            worker.join()
        return result

    def repair_flow(self, unavailable):
        source = self.customer / 'backend/src/main/java/fixture/App.java'
        source.write_text(early.JAVA.replace('BROKEN', 'false'))
        manifest = write_manifest(self.customer)
        data = json.loads(manifest.read_text())
        data['assets'][0]['unsupportedMetadata'] = 'fixture'
        manifest.write_text(json.dumps(data))
        initial = boundary.stage2_findings({'demoAssets': demo_assets.check_assets(self.customer)}, self.root / 'initial.json')
        self.assertEqual('CUSTOMER_CODE', initial[0]['failureOwner'])
        provider = ManifestRepair()
        download = dict(side_effect=demo_assets.AssetError('Unavailable fixture source', 'ENVIRONMENT', 404)) if unavailable else dict(return_value=(png_bytes(), 'image/png'))
        with patch.object(demo_assets, 'download', **download) as fetch, \
                patch.object(boundary, 'verify_runtime_startup', side_effect=self.runtime):
            result = continue_stage2(dict(status='FAIL', invocation={'status': 'PASS'}, findings=initial,
                customerWorkspace=str(self.customer), customerSourceHash=boundary.tree_hash(self.customer)), self.root / 'repair', self.context, self.framework, self.root, provider)
        self.assertEqual(1, fetch.call_count)
        self.assertEqual(1, provider.calls)
        self.assertEqual(1, result['roundsExecuted'])
        self.assertEqual(1, result['systemRepairRoundsUsed'])
        row = result['rounds'][0]
        validation = row['revalidation']
        self.assertEqual('PASS', validate_revalidation(validation)['status'])
        self.assertTrue(validation['sourceHashVerified'])
        self.assertEqual(boundary.tree_hash(self.customer), row['sourceHashAfter'])
        self.assertEqual(row['sourceHashAfter'], validation['sourceHash'])
        self.assertEqual([demo_assets.MANIFEST], row['agentSourceFilesChanged'])
        for key in ('backendBuild', 'frontendBuild', 'customerTests', 'runtimeStartup'):
            self.assertEqual('PASS', validation['stage2'][key]['status'], validation)
        if unavailable:
            self.assertEqual('BLOCKED', result['status'])
            self.assertEqual([], row['hostSourceFilesChanged'])
            self.assertEqual(['ENVIRONMENT'], [f['failureOwner'] for f in validation['findings']])
        else:
            self.assertEqual('PASS', result['status'], result)
            self.assertIn(demo_assets.MANIFEST, row['hostSourceFilesChanged'])
            self.assertNotEqual(row['agentSourceHashAfter'], row['sourceHashAfter'])
            self.assertEqual('PASS', validation['stage2']['runtimeStartup']['demoAssets']['status'])

    def test_repaired_manifest_is_acquired_then_real_maven_http_revalidated(self):
        self.repair_flow(False)

    def test_environment_unavailability_does_not_spend_second_customer_round(self):
        self.repair_flow(True)

    def test_invalid_download_after_manifest_repair_reaches_second_real_round(self):
        source = self.customer / 'backend/src/main/java/fixture/App.java'
        source.write_text(early.JAVA.replace('BROKEN', 'false'))
        manifest = write_manifest(self.customer)
        data = json.loads(manifest.read_text())
        data['assets'][0]['unsupportedMetadata'] = 'fixture'
        manifest.write_text(json.dumps(data))
        initial = boundary.stage2_findings({'demoAssets': demo_assets.check_assets(self.customer)}, self.root / 'initial.json')
        provider = ManifestThenImageRepair()

        def download(url, deadline):
            return (png_bytes() if url.endswith('/replacement.png') else b'not an image', 'image/png')

        with patch.object(demo_assets, 'download', side_effect=download) as fetch, \
                patch.object(boundary, 'verify_runtime_startup', side_effect=self.runtime):
            result = continue_stage2(dict(status='FAIL', invocation={'status': 'PASS'}, findings=initial,
                customerWorkspace=str(self.customer), customerSourceHash=boundary.tree_hash(self.customer)), self.root / 'repair', self.context, self.framework, self.root, provider)
        self.assertEqual(2, provider.calls, result)
        self.assertEqual(2, fetch.call_count, 'Finalization is not downloaded again during verification')
        self.assertEqual(2, result['systemRepairRoundsUsed'])
        first = result['rounds'][0]['revalidation']
        self.assertEqual('FAIL', first['stage2']['demoAssets']['status'])
        self.assertEqual('CUSTOMER_CODE', first['stage2']['demoAssets']['failureOwner'])
        self.assertEqual('DEGRADED', first['stage2']['demoAssets']['offlineValidation']['status'])
        self.assertEqual(['CUSTOMER_CODE'], [f['failureOwner'] for f in first['findings']])
        self.assertTrue(first['sourceHashVerified'])
        self.assertEqual('PASS', result['status'], result)
        final = result['rounds'][1]['revalidation']
        self.assertEqual('PASS', final['stage2']['demoAssets']['status'])
        self.assertEqual('PASS', final['stage2']['runtimeStartup']['demoAssets']['status'])
        self.assertTrue(final['sourceHashVerified'])

    def finalization_identity_check(self, change):
        write_manifest(self.customer)
        revalidator = Stage2Revalidator(self.context, self.framework)
        round_dir = self.root / 'round-one'
        with patch.object(demo_assets, 'download', return_value=(b'invalid image', 'image/png')):
            revalidator.prepare_source(self.customer, round_dir)
        target = round_dir
        if change == 'source':
            (self.customer / 'frontend/app.css').write_text('body { color: blue; }')
        elif change == 'round':
            target = self.root / 'round-two'
        else:
            (round_dir / 'host-asset-finalization.json').write_text('{"status":"PASS"}')
        with patch('generation.revalidation.verify_engineering', return_value=self.checks()) as verify:
            result = revalidator(self.customer, target)
        self.assertEqual('BLOCKED', result['status'])
        self.assertEqual('FRAMEWORK', result['findings'][0]['failureOwner'])
        self.assertIn('Asset finalization identity', result['findings'][0]['actualResult'])
        verify.assert_not_called()

    def test_finalization_cannot_cross_customer_source_identity(self):
        self.finalization_identity_check('source')

    def test_finalization_cannot_cross_repair_round(self):
        self.finalization_identity_check('round')

    def test_finalization_receipt_tampering_fails_closed(self):
        self.finalization_identity_check('receipt')

    def test_repair_file_accounting_is_relative_to_explicit_root(self):
        root = self.root / 'runs/fixture/customer'
        root.mkdir(parents=True)
        (root / 'app.txt').write_text('real source')
        self.assertEqual(['app.txt'], list(source_file_hashes(root)))


if __name__ == '__main__':
    unittest.main()
