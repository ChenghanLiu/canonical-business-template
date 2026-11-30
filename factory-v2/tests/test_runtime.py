import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock

from factory.process import command
from factory.runner import ROOT
from factory.runtime import ComposeRuntime


class RuntimeTests(unittest.TestCase):
    def test_nginx_preserves_browser_host_and_ephemeral_port(self):
        config = (ROOT / 'starter/frontend/nginx/default.conf').read_text()
        self.assertIn('proxy_set_header Host $http_host;', config)
        self.assertIn('proxy_pass http://backend:8080;', config)

    def setUp(self):
        (ROOT / 'validation').mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.runtime = ComposeRuntime(ROOT / 'starter', Path(self.temp.name))
        self.config = {'services': {
            'mysql': {'volumes': [{'type': 'volume', 'source': 'database'}]},
            'backend': {'build': {'context': str(ROOT / 'starter/backend')}, 'ports': [{'host_ip': '127.0.0.1', 'target': 8080}]},
            'frontend': {'build': {'context': str(ROOT / 'starter/frontend')}, 'ports': [{'host_ip': '127.0.0.1', 'target': 80}]},
        }, 'volumes': {'database': {'name': self.runtime.name + '_database'}},
            'networks': {'default': {'name': self.runtime.name + '_default'}}}
        self.calls = []
        def call(*args, **kwargs):
            self.calls.append(args)
            return {'stdout': json.dumps(self.config), 'ok': True}
        self.runtime.call = call
        self.runtime.ready = lambda: None

    def test_owned_runtime_one_start_rebuild_cleanup(self):
        self.runtime.start()
        self.runtime.rebuild()
        self.runtime.stop()
        self.assertEqual(self.runtime.starts, 1)
        self.assertIn(('down', '-v', '--remove-orphans'), self.calls)
        self.assertEqual(self.calls.count(('config', '--format', 'json')), 2)

    def test_private_inventory_enabled_only_in_owned_compose_and_read_once(self):
        self.runtime.validate()
        config = json.loads(self.runtime.compose.read_text())
        self.assertEqual(config['services']['backend']['environment']['FACTORY_ENDPOINT_INVENTORY'], '/tmp/factory-v2-endpoints.json')
        self.assertNotIn('environment', self.config['services']['backend'])
        def exported(*args, **kwargs):
            self.calls.append(args)
            return {'ok': True, 'stdout': json.dumps([{'method': 'PUT', 'path': '/api/items/{id}'},
                                                     {'method': 'GET', 'path': '/actuator/health'}])}
        self.runtime.call = exported
        self.assertEqual(self.runtime.endpoints(), ['PUT /api/items/{id}'])
        self.assertEqual(self.calls.count(('exec', '-T', 'backend', 'cat', '/tmp/factory-v2-endpoints.json')), 1)
        self.assertEqual(self.runtime.starts, 0)

    def test_empty_inventory_is_tooling_failure_not_empty_coverage_success(self):
        self.runtime.call = lambda *args, **kwargs: {'ok': True, 'stdout': '[]'}
        with self.assertRaisesRegex(RuntimeError, 'inventory missing/empty'):
            self.runtime.endpoints()

    def test_reset_passes_utf8_unchanged_with_explicit_client_charset(self):
        self.runtime.source = Path(self.temp.name)
        (self.runtime.source / 'smoke').mkdir()
        sql = "select '\u6ee8\u6c5f\u5145\u7535\u4e2d\u5fc3', 'ASCII 123';\n"
        (self.runtime.source / 'smoke/reset.sql').write_bytes(sql.encode('utf-8'))
        self.runtime.call = Mock()
        self.runtime.reset()
        self.runtime.reset()
        self.assertEqual(self.runtime.call.call_count, 2)
        for call in self.runtime.call.call_args_list:
            self.assertEqual(call.args[:5], ('exec', '-T', 'mysql', 'sh', '-c'))
            self.assertIn('--default-character-set=utf8mb4', call.args[5])
            self.assertEqual(call.kwargs['stdin'], sql)
        self.assertEqual(self.runtime.starts, 0)

    def test_reset_rejects_non_utf8_input_without_lossy_replacement(self):
        self.runtime.source = Path(self.temp.name)
        (self.runtime.source / 'smoke').mkdir()
        (self.runtime.source / 'smoke/reset.sql').write_bytes(b"select '\xff';")
        self.runtime.call = Mock()
        with self.assertRaises(UnicodeDecodeError):
            self.runtime.reset()
        self.runtime.call.assert_not_called()

    def test_shared_resources_rejected_before_start(self):
        bad = []
        for field, value in [('container_name', 'shared'), ('privileged', True), ('network_mode', 'host'),
                             ('volumes', [{'type': 'bind'}]), ('ports', [{'host_ip': '0.0.0.0'}]),
                             ('build', {'context': '/tmp'}), ('image', 'unowned-image')]:
            config = copy.deepcopy(self.config)
            config['services']['backend'][field] = value
            bad.append(config)
        config = copy.deepcopy(self.config)
        config['volumes']['database']['external'] = True
        bad.append(config)
        for config in bad:
            self.config = config
            with self.assertRaises(RuntimeError):
                self.runtime.start()
            self.assertFalse(self.runtime.started)
        self.assertFalse(any(c[0] == 'up' for c in self.calls))

    def test_process_timeout_has_receipt(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            log = Path(folder) / 'timeout.json'
            result = command([sys.executable, '-c', 'import time; time.sleep(10)'], ROOT, log, timeout=.05)
            self.assertTrue(result['timeout'])
            self.assertFalse(result['ok'])
            self.assertTrue(log.is_file())

    def test_finishing_rebuilds_only_owned_frontend_without_backend_or_database(self):
        self.runtime.call = Mock()
        self.runtime.ready = Mock()
        self.runtime.rebuild_frontend()
        self.runtime.call.assert_called_once_with('up', '-d', '--build', '--no-deps', 'frontend')
        self.runtime.ready.assert_called_once_with()

    def test_invalid_repair_cannot_replace_cleanup_configuration(self):
        self.runtime.start()
        before = self.runtime.compose.read_bytes()
        self.config['volumes']['database']['name'] = 'unowned'
        with self.assertRaises(RuntimeError):
            self.runtime.rebuild()
        self.assertEqual(before, self.runtime.compose.read_bytes())
        self.runtime.stop()
        self.assertEqual(self.calls[-1], ('down', '-v', '--remove-orphans'))


if __name__ == '__main__':
    unittest.main()
