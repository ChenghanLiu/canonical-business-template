import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from generation import demo_assets
from generation.provider import boundary
from generation.revalidation import verify_engineering
from generation.tests.demo_asset_fixture import asset_entry, png_bytes, write_manifest
from input_attribution import attribute_process_failure
from repair.bounded_repair import route_findings, run_bounded_repair


def source(root, script=None):
    frontend = root / 'frontend'
    (frontend / 'node_modules').mkdir(parents=True)
    (frontend / 'package.json').write_text(json.dumps({'scripts': {
        'build': 'node build.cjs', 'test': 'node --check build.cjs'}}))
    path = '../' + asset_entry()['localPath']
    (frontend / 'build.cjs').write_text(script or 'require("fs").readFileSync(%s);' % json.dumps(path))
    write_manifest(root)


class BuildInputOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.customer = self.root / 'customer'
        source(self.customer)

    def verify(self):
        with patch.object(boundary, 'verify_runtime_startup', return_value={'status': 'PASS'}) as runtime:
            result = verify_engineering(self.customer, 'fixture', 3)
        return result, runtime

    def test_real_frontend_build_failure_retains_raw_failure_without_customer_blame(self):
        result, runtime = self.verify()
        build = result['frontendBuild']
        self.assertEqual('FAIL', build['status'])
        self.assertEqual('ENVIRONMENT', build['failureOwner'])
        self.assertFalse(build['repairable'])
        self.assertEqual('FAIL', build['commands'][-1]['result']['status'])
        self.assertNotEqual(0, build['commands'][-1]['result']['exitCode'])
        self.assertIn('ENOENT', build['commands'][-1]['result']['stderr'])
        self.assertEqual('PASS', result['customerTests']['status'])
        runtime.assert_not_called()
        self.assertEqual(['frontendBuild'], result['runtimeStartup']['blockedBy'])

    def test_pending_build_failure_consumes_no_customer_repair_budget(self):
        result, _ = self.verify()
        findings = boundary.stage2_findings(result, self.root / 'receipt.json')
        self.assertEqual([], route_findings(findings)['repairable'])
        provider = Mock()
        repair = run_bounded_repair(self.customer, findings, self.root / 'repair',
                                    customer_root=self.root, provider=provider)
        self.assertEqual('BLOCKED', repair['status'])
        self.assertEqual(0, repair['systemRepairRoundsUsed'])
        provider.repair.assert_not_called()

    def test_initial_native_generation_has_same_build_owner_as_revalidation(self):
        framework = self.root / 'framework'
        framework.mkdir()
        (framework / 'source.txt').write_text('framework fixture')
        prompt = self.root / 'prompt.md'
        prompt.write_text('fixture generation')
        digest = hashlib.sha256(prompt.read_bytes()).hexdigest()
        manifest = self.root / 'manifest.json'
        manifest.write_text(json.dumps({'hashes': {'compiledGenerationPromptHash': digest}}))

        class Provider:
            def run(self, prompt, workspace, timeout):
                source(workspace)
                (workspace / 'generation-result.json').write_text(json.dumps({
                    'schemaVersion': 1, 'status': 'GENERATED', 'customerWorkspace': str(workspace),
                    'compiledPromptHash': digest, 'backendBuild': 'NOT_PRESENT', 'frontendBuild': 'FAIL',
                    'customerTests': {'status': 'PASS', 'count': 1}, 'runtimeStartup': 'FAIL',
                    'generatedFilesSummary': ['frontend'], 'unresolvedGenerationIssues': [], 'notes': ''}))
                return {'status': 'PASS', 'exitCode': 0}

        error = demo_assets.AssetError('Controlled HTTP 429', 'ENVIRONMENT', 429, '0', True)
        with patch.object(demo_assets, 'download', side_effect=error):
            result = boundary.execute_stage2_generation(framework, prompt, manifest, [], 'fixture',
                                                        Provider(), 3, self.root / 'generated')
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('ENVIRONMENT', result['firstBlocker']['failureOwner'])
        self.assertEqual('ENVIRONMENT', result['frontendBuild']['failureOwner'])
        self.assertTrue(all(not finding['repairable'] for finding in result['findings']))

    def test_real_test_process_missing_pending_input_has_same_attribution(self):
        package = self.customer / 'frontend/package.json'
        package.write_text(json.dumps({'scripts': {'build': 'node --check build.cjs', 'test': 'node build.cjs'}}))
        result, runtime = self.verify()
        self.assertEqual('PASS', result['frontendBuild']['status'])
        self.assertEqual('FAIL', result['customerTests']['status'])
        self.assertEqual('ENVIRONMENT', result['customerTests']['failureOwner'])
        self.assertEqual('ENVIRONMENT', result['customerTests']['checks']['frontendTests']['failureOwner'])
        runtime.assert_called_once()

    def test_missing_build_metadata_is_still_customer_owned_without_execution(self):
        (self.customer / 'frontend/package.json').write_text('{}')
        result, _ = self.verify()
        self.assertEqual([], result['frontendBuild']['commands'])
        findings = boundary.stage2_findings(result, self.root / 'receipt.json')
        finding = next(f for f in findings if f['findingId'] == 'stage2:frontendBuild')
        self.assertEqual('CUSTOMER_CODE', finding['failureOwner'])
        self.assertTrue(finding['repairable'])

    def test_complete_inputs_leave_real_customer_failure_repairable(self):
        with patch.object(demo_assets, 'download', return_value=(png_bytes(), 'image/png')):
            self.assertEqual('PASS', demo_assets.check_assets(self.customer, True)['status'])
        (self.customer / 'frontend/build.cjs').write_text('throw Error("real customer defect");')
        result, _ = self.verify()
        finding = next(f for f in boundary.stage2_findings(result, self.root / 'receipt.json')
                       if f['findingId'] == 'stage2:frontendBuild')
        self.assertEqual('CUSTOMER_CODE', finding['failureOwner'])
        self.assertTrue(finding['repairable'])

    def test_valid_optional_placeholder_does_not_hide_real_build_failure(self):
        write_manifest(self.customer, [asset_entry(required=False)])
        with patch.object(demo_assets, 'download', side_effect=demo_assets.AssetError('HTTP 429', 'ENVIRONMENT', 429, '60', True)):
            self.assertTrue(demo_assets.presentation_degraded(demo_assets.check_assets(self.customer, True)))
        (self.customer / 'frontend/build.cjs').write_text('throw Error("real customer defect");')
        result, _ = self.verify()
        finding = next(f for f in boundary.stage2_findings(result, self.root / 'receipt.json')
                       if f['findingId'] == 'stage2:frontendBuild')
        self.assertEqual('FAIL', result['frontendBuild']['status'])
        self.assertEqual('CUSTOMER_CODE', finding['failureOwner'])
        self.assertTrue(finding['repairable'])

    def test_successful_independent_build_is_not_suppressed_by_pending_inputs(self):
        (self.customer / 'frontend/build.cjs').write_text('console.log("independent build");')
        result, runtime = self.verify()
        self.assertEqual('PASS', result['frontendBuild']['status'])
        self.assertEqual('PASS', result['customerTests']['status'])
        self.assertEqual('PASS', result['runtimeStartup']['status'])
        runtime.assert_called_once()

    def test_attribution_preserves_native_evidence_and_known_boundary_failures(self):
        assets = demo_assets.check_assets(self.customer)
        original = boundary.run_command([sys.executable, '-c', 'raise RuntimeError("fixture")'], self.customer, 3)
        before = copy.deepcopy(original)
        result = attribute_process_failure(original, assets)
        self.assertEqual(before, original)
        for key in ('status', 'exitCode', 'stdout', 'stderr', 'durationSeconds'):
            self.assertEqual(before[key], result[key])
        for override in ({'failureOwner': 'FRAMEWORK'}, {'status': 'UNSUPPORTED_BUILD_SYSTEM'},
                         {'status': 'TIMEOUT'}, {'status': 'PASS'}):
            row = dict(original, **override)
            self.assertIs(row, attribute_process_failure(row, assets))

    def test_deleted_completed_asset_does_not_get_pending_input_attribution(self):
        with patch.object(demo_assets, 'download', return_value=(png_bytes(), 'image/png')):
            self.assertEqual('PASS', demo_assets.check_assets(self.customer, True)['status'])
        (self.customer / asset_entry()['localPath']).unlink()
        raw = boundary.verify_frontend_build(self.customer)
        assets = demo_assets.check_assets(self.customer)
        self.assertEqual('CUSTOMER_CODE', assets['failureOwner'])
        self.assertIs(raw, attribute_process_failure(raw, assets))

    def test_backend_build_uses_same_shared_process_attribution(self):
        backend = self.customer / 'backend'
        backend.mkdir()
        (backend / 'pom.xml').write_text('<project/>')
        command = boundary.run_command
        script = 'from pathlib import Path; Path(%r).read_bytes()' % str(self.customer / asset_entry()['localPath'])
        with patch.object(boundary, 'run_command', side_effect=lambda *args: command(
                [sys.executable, '-c', script], self.customer, 3)):
            result = boundary.verify_backend_build(self.customer)
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('ENVIRONMENT', result['failureOwner'])
        self.assertIn('FileNotFoundError', result['stderr'])

    def test_known_test_metadata_failure_is_not_hidden_by_another_pending_input(self):
        backend = self.customer / 'backend'
        backend.mkdir()
        (backend / 'pom.xml').write_text('<project/>')
        (self.customer / 'frontend/package.json').write_text('invalid JSON')
        command = boundary.run_command
        with patch.object(boundary, 'run_command', side_effect=lambda *args: command(
                [sys.executable, '-c', 'raise RuntimeError("fixture process failure")'], self.customer, 3)):
            result = boundary.run_customer_tests(self.customer)
        self.assertEqual('ENVIRONMENT', result['checks']['backendTests']['failureOwner'])
        self.assertEqual('FAIL', result['checks']['frontendTests']['status'])
        self.assertEqual('CUSTOMER_CODE', result['failureOwner'])
