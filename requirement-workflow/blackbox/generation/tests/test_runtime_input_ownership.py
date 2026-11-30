import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from acceptance_runtime import OwnedAcceptanceRuntime, RuntimeFailure
from generation import demo_assets, stage2_runtime
from generation.provider import boundary
from generation.tests.demo_asset_fixture import asset_entry, png_bytes, write_manifest


class RuntimeInputOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for layer in ('backend', 'frontend'):
            (self.root / layer).mkdir()
        (self.root / 'docker-compose.yml').write_text('services: {}')
        write_manifest(self.root)
        self.config = {'services': {layer: {'build': {'context': str(self.root / layer)},
                       'ports': [{'target': port}]} for layer, port in [('backend', 8080), ('frontend', 8081)]}}
        self.calls = []
        self.up_script = "from pathlib import Path; Path(%r).read_bytes()" % asset_entry()['localPath']

    def command(self, args, cwd, timeout):
        self.calls.append(args)
        if '-p' in args:
            self.identity = args[args.index('-p') + 1]
        if 'up' in args:
            return boundary.run_command([sys.executable, '-c', self.up_script], self.root, 3)
        if 'config' in args:
            output = json.dumps(self.config)
        elif 'inspect' in args:
            output = json.dumps([{'Config': {'Labels': {'blackbox.acceptance.identity': self.identity}}}])
        elif 'ps' in args:
            output = 'owned-container'
        elif 'port' in args:
            output = '127.0.0.1:12345'
        else:
            output = 'fixture'
        return {'status': 'PASS', 'exitCode': 0, 'stdout': output}

    def stage2(self):
        with patch.object(stage2_runtime, 'probe_http', return_value={'status': 'PASS'}), \
                patch.object(stage2_runtime, 'verify_served_assets', return_value={'status': 'PASS'}):
            return stage2_runtime.verify_runtime(self.root, 'input-fixture', 3,
                demo_assets.check_assets(self.root), self.command)

    def acquire(self):
        with patch.object(demo_assets, 'download', return_value=(png_bytes(), 'image/png')):
            self.assertEqual('PASS', demo_assets.check_assets(self.root, True)['status'])

    def test_stage2_failed_process_with_pending_input_is_not_customer_repair(self):
        result = self.stage2()
        self.assertEqual('ENVIRONMENT_BLOCKED', result['status'], result)
        self.assertEqual('ENVIRONMENT', result['failureOwner'])
        self.assertEqual('PASS', result['cleanup']['status'])
        failed = [r for r in result['commands'] if 'up' in r['command']]
        self.assertEqual(1, len(failed))
        self.assertEqual('FAIL', failed[0]['result']['status'])
        self.assertNotEqual(0, failed[0]['result']['exitCode'])
        self.assertIn('FileNotFoundError', failed[0]['result']['stderr'])
        self.assertEqual('CUSTOMER_CAUSALITY_UNPROVEN_WITH_UNAVAILABLE_INPUTS', result['startupAttribution']['state'])
        self.assertFalse(result['startupAttribution']['repairable'])
        findings = boundary.stage2_findings({'runtimeStartup': result}, self.root / 'receipt.json')
        self.assertEqual('ENVIRONMENT', findings[0]['failureOwner'])
        self.assertFalse(findings[0]['repairable'])

    def test_pending_input_startup_failure_consumes_no_customer_repair_round(self):
        from repair.bounded_repair import run_bounded_repair
        findings = boundary.stage2_findings({'runtimeStartup': self.stage2()}, self.root / 'receipt.json')
        provider = Mock()
        with tempfile.TemporaryDirectory() as scope:
            base = Path(scope)
            customer = base / 'customer'
            customer.mkdir()
            (customer / 'source.txt').write_text('unchanged fixture source')
            result = run_bounded_repair(customer, findings, base / 'repair',
                                        customer_root=base, provider=provider)
            self.assertEqual('BLOCKED', result['status'])
            self.assertEqual(0, result['roundsExecuted'])
            self.assertEqual(0, result['systemRepairRoundsUsed'])
            provider.repair.assert_not_called()
            self.assertEqual('unchanged fixture source', (customer / 'source.txt').read_text())

    def test_acceptance_runtime_has_the_same_pending_input_ownership(self):
        config = stage2_runtime.compose_bindings(self.config, self.root)
        runtime = OwnedAcceptanceRuntime(self.root, self.root / 'runtime', config, 3)
        with patch('acceptance_runtime.run_command', side_effect=self.command):
            with self.assertRaises(RuntimeFailure) as caught:
                runtime.start()
            self.assertEqual('ENVIRONMENT', caught.exception.owner)
            self.assertEqual('PASS', runtime.cleanup()['status'])
        self.assertEqual(1, sum('up' in call for call in self.calls))

    def test_available_inputs_do_not_hide_customer_process_failure(self):
        self.acquire()
        self.up_script = 'raise RuntimeError("independent application defect")'
        result = self.stage2()
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('CUSTOMER_CODE', result['failureOwner'])

    def test_deleted_completed_asset_is_not_environmental_pending_input(self):
        self.acquire()
        (self.root / asset_entry()['localPath']).unlink()
        result = self.stage2()
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('CUSTOMER_CODE', result['failureOwner'])

    def test_pending_input_does_not_suppress_successful_independent_runtime(self):
        self.up_script = 'print("application does not require the pending file to start")'
        result = self.stage2()
        self.assertEqual('PASS', result['status'])
        self.assertEqual('NOT_RUN', result['demoAssets']['status'])
        self.assertTrue(result['backendReachable'])
        self.assertTrue(result['frontendReachable'])

    def test_pending_input_does_not_override_runtime_boundary_failure(self):
        self.config['services']['backend']['privileged'] = True
        result = self.stage2()
        self.assertEqual('FRAMEWORK', result['failureOwner'])
        self.assertFalse(any('up' in call for call in self.calls))

    def test_missing_guessed_compose_does_not_establish_customer_ownership(self):
        (self.root / 'docker-compose.yml').unlink()
        runtime = OwnedAcceptanceRuntime(self.root, self.root / 'runtime', {}, 3)
        with patch('acceptance_runtime.run_command', side_effect=self.command):
            with self.assertRaises(RuntimeFailure) as caught:
                runtime.start()
        self.assertEqual('FRAMEWORK', caught.exception.owner)
        self.assertFalse(any('up' in call for call in self.calls))


if __name__ == '__main__':
    unittest.main()
