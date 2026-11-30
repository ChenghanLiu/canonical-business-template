import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from acceptance_runtime import OwnedAcceptanceRuntime
from generation.stage2_runtime import compose_bindings, RuntimeCoordinateError, verify_runtime


class ComposeLayoutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        for name in ['backend', 'frontend']:
            (self.root / name).mkdir()
        (self.root / 'docker-compose.yml').write_text('services: {}\n')
        self.config = {'services': {'app': {'build': {'context': str(self.root)},
                       'ports': [{'target': 8080, 'published': '0', 'protocol': 'tcp'}]}}}

    def test_unique_root_context_binds_both_layers_without_naming_rules(self):
        for name in ['app', 'web', 'arbitrary-generated-service']:
            config = copy.deepcopy(self.config)
            config['services'][name] = config['services'].pop('app')
            bindings = compose_bindings(config, self.root)
            self.assertEqual({'backendService': name, 'frontendService': name,
                'backendPort': 8080, 'frontendPort': 8080}, bindings)

    def test_image_only_database_does_not_make_combined_source_ambiguous(self):
        self.config['services']['db'] = {'image': 'postgres:17-alpine', 'expose': ['5432']}
        self.assertEqual('app', compose_bindings(self.config, self.root)['backendService'])

    def test_root_context_with_backend_dockerfile_still_shares_frontend(self):
        self.config['services']['app']['build']['dockerfile'] = 'backend/Dockerfile'
        self.assertEqual('app', compose_bindings(self.config, self.root)['frontendService'])

    def test_separate_source_services_remain_separate(self):
        self.config['services'] = {name: {'build': {'context': str(self.root / name)}, 'expose': [port]}
            for name, port in [('backend', '8080'), ('frontend', '80/tcp')]}
        self.assertEqual({'backendService': 'backend', 'backendPort': 8080,
            'frontendService': 'frontend', 'frontendPort': 80}, compose_bindings(self.config, self.root))

    def test_shared_service_port_is_published_only_once(self):
        runtime = OwnedAcceptanceRuntime(self.root, self.root / 'evidence', compose_bindings(self.config, self.root), 2)
        with patch.object(runtime, 'daemon'), patch.object(runtime, 'command', return_value={
                'status': 'PASS', 'stdout': json.dumps(self.config)}):
            runtime.prepare()
        config = json.loads(runtime.compose.read_text())
        ports = config['services']['app']['ports']
        self.assertEqual(1, len(ports))
        self.assertEqual(8080, ports[0]['target'])
        self.assertEqual('127.0.0.1', ports[0]['host_ip'])
        self.assertGreater(int(ports[0]['published']), 0)
        self.assertEqual(runtime.identity, config['services']['app']['labels']['blackbox.acceptance.identity'])

    def test_distinct_configured_targets_on_one_service_are_not_merged(self):
        bindings = compose_bindings(self.config, self.root)
        bindings['frontendPort'] = 8081
        runtime = OwnedAcceptanceRuntime(self.root, self.root / 'evidence', bindings, 2)
        with patch.object(runtime, 'daemon'), patch.object(runtime, 'command', return_value={
                'status': 'PASS', 'stdout': json.dumps(self.config)}):
            runtime.prepare()
        ports = json.loads(runtime.compose.read_text())['services']['app']['ports']
        self.assertEqual({8080, 8081}, {p['target'] for p in ports})
        self.assertEqual(2, len({p['published'] for p in ports}))

    def test_ambiguous_root_services_or_ports_are_not_guessed(self):
        for mutation in ['services', 'ports', 'missing-port', 'source-outside']:
            with self.subTest(mutation=mutation):
                config = copy.deepcopy(self.config)
                if mutation == 'services':
                    config['services']['second'] = copy.deepcopy(config['services']['app'])
                elif mutation == 'ports':
                    config['services']['app']['expose'] = ['9000']
                elif mutation == 'missing-port':
                    config['services']['app']['ports'] = []
                else:
                    config['services']['app']['build']['context'] = str(self.root.parent)
                with self.assertRaises(RuntimeCoordinateError):
                    compose_bindings(config, self.root)

    def test_internal_service_port_can_come_from_source_dockerfile_expose(self):
        self.config['services']['app']['ports'] = []
        self.config['services']['app']['build']['dockerfile'] = 'backend/Dockerfile'
        (self.root / 'backend' / 'Dockerfile').write_text('FROM eclipse-temurin:21\nEXPOSE 8080\n')
        bindings = compose_bindings(self.config, self.root)
        self.assertEqual(8080, bindings['backendPort'])
        self.assertEqual(8080, bindings['frontendPort'])

    def test_multiple_dockerfile_expose_ports_remain_ambiguous(self):
        self.config['services']['app']['ports'] = []
        self.config['services']['app']['build']['dockerfile'] = 'backend/Dockerfile'
        (self.root / 'backend' / 'Dockerfile').write_text('FROM eclipse-temurin:21\nEXPOSE 8080 9090\n')
        with self.assertRaises(RuntimeCoordinateError):
            compose_bindings(self.config, self.root)

    def test_discovery_limit_is_not_customer_repair_and_does_not_start_containers(self):
        self.config['services']['second'] = copy.deepcopy(self.config['services']['app'])
        commands = []
        def command(args, cwd, timeout):
            commands.append(args)
            return {'status': 'PASS', 'stdout': json.dumps(self.config) if 'config' in args else '28.0', 'stderr': ''}
        result = verify_runtime(self.root, 'layout-fixture', 2, {'status': 'NOT_PRESENT'}, command)
        self.assertEqual('FRAMEWORK', result['failureOwner'])
        self.assertFalse(result['repairable'])
        self.assertFalse(any('up' in args for args in commands))
        self.assertEqual('PASS', result['cleanup']['status'])


if __name__ == '__main__':
    unittest.main()
