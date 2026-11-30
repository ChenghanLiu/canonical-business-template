"""Contract tests for Docker-authoritative restore coordinates, not live Docker proof."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from acceptance_runtime import OwnedAcceptanceRuntime
from delivery import portable_delivery as delivery


class RestoreIsolationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.workspace = Path(self.tmp.name)
        (self.workspace / 'docker-compose.yml').write_text('services: {}')
        self.config = {'services': {name: {'build': {'context': str(self.workspace / name)},
            'ports': [{'target': port, 'published': '8080'}]} for name, port in [('backend', 8080), ('frontend', 80)]}}
        self.identities = []
        self.published = []
        self.asset_urls = []
        self.probe_urls = []
        owner = self

        def command(runtime, args, check=True):
            output = ''
            if 'config' in args:
                output = json.dumps(owner.config)
            elif 'up' in args:
                owner.identities.append(runtime.identity)
                runtime.test_index = len(owner.identities)
                value = json.loads(runtime.compose.read_text())
                ports = [p for service in value['services'].values() for p in service['ports']]
                owner.published.extend(ports)
            elif 'inspect' in args:
                output = json.dumps([{'Config': {'Labels': {'blackbox.acceptance.identity': runtime.identity}}, 'State': {'Running': True}}])
            elif 'ps' in args:
                output = runtime.identity + '-' + args[-1]
            elif 'port' in args:
                output = '127.0.0.1:%d' % (20000 + runtime.test_index * 10 + (1 if args[-2] == 'backend' else 2))
            result = {'status': 'PASS', 'exitCode': 0, 'stdout': output, 'stderr': ''}
            runtime.evidence['commands'].append({'command': args, 'result': result})
            return result

        def probe(runtime, url, require_success=True):
            owner.probe_urls.append(url)
            return {'status': 'PASS', 'httpStatus': 200, 'url': url}

        def assets(workspace, url):
            owner.asset_urls.append(url)
            return {'status': 'NOT_PRESENT'}

        for mock in [patch.object(OwnedAcceptanceRuntime, 'command', command),
                     patch.object(OwnedAcceptanceRuntime, 'probe', probe),
                     patch.object(delivery, 'verify_served_assets', assets),
                     patch.object(delivery.shutil, 'which', return_value='/fixture/docker'),
                     patch.object(delivery, 'run_command', return_value={'status': 'PASS', 'stdout': json.dumps(self.config)})]:
            mock.start()
            self.addCleanup(mock.stop)

    def test_original_8080_binding_is_replaced_by_docker_allocation(self):
        result = delivery.verify_restored_runtime(self.workspace, 'same-id', 'http://localhost:8080', 'http://localhost:8081')
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual({'0'}, {p['published'] for p in self.published})
        self.assertEqual({'127.0.0.1'}, {p['host_ip'] for p in self.published})
        self.assertEqual('OWNED_DOCKER_COMPOSE_PORT', result['urlAuthority'])
        self.assertFalse(result['originalRuntimeUrlsUsed'])

    def test_resolved_urls_feed_probes_and_assets(self):
        result = delivery.verify_restored_runtime(self.workspace, 'urls')
        self.assertEqual([result['urls']['backend'] + '/', result['urls']['frontend'] + '/'], self.probe_urls)
        self.assertEqual([result['urls']['frontend']], self.asset_urls)
        self.assertEqual('PASS', result['cleanup']['status'])

    def test_same_run_id_has_distinct_owned_restore_coordinates(self):
        first = delivery.verify_restored_runtime(self.workspace, 'same')
        second = delivery.verify_restored_runtime(self.workspace, 'same')
        self.assertNotEqual(first['composeProject'], second['composeProject'])
        self.assertFalse(set(first['urls'].values()) & set(second['urls'].values()))

    def test_declared_probe_paths_use_new_owned_authority(self):
        result = delivery.verify_restored_runtime(self.workspace, 'paths',
            'http://localhost:8080/api/health?ready=1', 'http://localhost:8081/app/')
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual([result['urls']['backend'] + '/api/health?ready=1',
                          result['urls']['frontend'] + '/app/'], self.probe_urls)
        self.assertEqual([result['urls']['frontend']], self.asset_urls)

    def test_cleanup_failure_cannot_return_pass(self):
        from acceptance_runtime import RuntimeFailure
        with patch.object(OwnedAcceptanceRuntime, 'cleanup', side_effect=RuntimeFailure('cleanup failed', 'ENVIRONMENT')):
            result = delivery.verify_restored_runtime(self.workspace, 'cleanup')
        self.assertEqual('BLOCKED', result['status'])
        self.assertEqual('FAIL', result['cleanup']['status'])

    def test_restored_asset_failure_preserves_reachability_but_does_not_pass_delivery(self):
        for owner, status in [('ENVIRONMENT', 'BLOCKED'), ('CUSTOMER_CODE', 'FAIL')]:
            with self.subTest(owner=owner), patch.object(delivery, 'verify_served_assets',
                    return_value={'status': 'DEGRADED' if owner == 'ENVIRONMENT' else 'FAIL',
                                  'failureOwner': owner, 'reason': 'Fixture asset unavailable or invalid'}):
                result = delivery.verify_restored_runtime(self.workspace, owner)
            self.assertEqual(status, result['status'])
            self.assertEqual(owner, result['failureOwner'])
            self.assertTrue(result['backendReachable'])
            self.assertTrue(result['frontendReachable'])
            self.assertEqual('PASS', result['cleanup']['status'])

    def test_python_disk_exhaustion_retains_environment_evidence(self):
        from generation.provider import boundary
        failure = {'status': 'FAIL', 'exitCode': 1, 'stdout': '',
                   'stderr': 'ensurepip: [Errno 28] No space left on device'}
        with patch.object(boundary, 'run_command', return_value=failure) as command:
            result = boundary.verify_python_backend(self.workspace, 10)
        self.assertEqual('ENVIRONMENT_BLOCKED', result['status'])
        self.assertIn('No space left', result['commands'][0]['result']['stderr'])
        self.assertEqual('NOT_RUN', result['dependencyInstallStatus'])
        self.assertEqual(1, command.call_count)

    def test_optional_presentation_does_not_turn_reachable_restore_into_blocked(self):
        assets = {'status': 'DEGRADED', 'failureOwner': 'ENVIRONMENT', 'executionSafe': True,
                  'degradationClass': 'OPTIONAL_PRESENTATION_ASSET',
                  'unavailableAssets': [{'required': False}], 'served': [{'httpStatus': 200}]}
        with patch.object(delivery, 'verify_served_assets', return_value=assets):
            result = delivery.verify_restored_runtime(self.workspace, 'optional')
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual('DEGRADED', result['demoAssets']['status'])
        self.assertTrue(result['backendReachable'])
        self.assertTrue(result['frontendReachable'])
        self.assertEqual('PASS', result['cleanup']['status'])


if __name__ == '__main__':
    unittest.main()
