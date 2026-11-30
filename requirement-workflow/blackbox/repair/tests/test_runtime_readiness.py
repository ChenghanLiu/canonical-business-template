"""Readiness proves an owned transport/health contract, not business acceptance."""

import json
import socket
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

BB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BB))
from acceptance_runtime import OwnedAcceptanceRuntime, RuntimeFailure
from adapter_runtime import ExecutionContext
from binding_fixture import freeze_bindings
from backend_acceptance.backend_acceptance import run_backend_acceptance


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.server.paths.append(self.path)
        time.sleep(self.server.delay)
        self.send_response(self.server.statuses.get(self.path, 404))
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        try:
            self.wfile.write(b'{"count":0}')
        except (BrokenPipeError, ConnectionResetError):
            pass


class RuntimeReadinessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.customer = self.root / 'customer'
        self.customer.mkdir()
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.server.statuses = {'/': 404, '/health': 200, '/api/count': 200}
        self.server.paths, self.server.delay = [], 0
        worker = threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': .01}, daemon=True)
        worker.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.runtime = OwnedAcceptanceRuntime(self.customer, self.root / 'runtime',
            dict(backendService='api', frontendService='web', backendPort=8080, frontendPort=80), .15)
        self.base = 'http://127.0.0.1:%s' % self.server.server_port
        self.runtime.urls = {'backend': self.base, 'frontend': self.base}
        self.state = {'Running': True}

    def command(self, args, check=True):
        labels = {'blackbox.acceptance.identity': self.runtime.identity}
        if 'inspect' in args:
            value = labels if '--format' in args else [{'Config': {'Labels': labels}, 'State': self.state}]
            output = json.dumps(value)
        elif 'port' in args:
            output = self.base.removeprefix('http://')
        else:
            output = 'owned-id'
        return {'status': 'PASS', 'stdout': output}

    def start(self):
        with patch.object(self.runtime, 'prepare'), patch.object(self.runtime, 'command', side_effect=self.command):
            return self.runtime.start()

    def assert_failure(self, owner, action=None):
        with self.assertRaises(RuntimeFailure) as raised:
            (action or self.start)()
        self.assertEqual(owner, raised.exception.owner)
        self.assertNotEqual('PASS', self.runtime.evidence['status'])
        return raised.exception

    def test_api_only_root_404_is_transport_ready_without_business_pass(self):
        receipt = self.start()
        self.assertEqual('PASS', receipt['status'])
        self.assertEqual(404, receipt['backendProbe']['httpStatus'])
        self.assertEqual('HTTP_REACHABILITY_ONLY', receipt['backendProbe']['scope'])
        self.assertNotIn('stage3', receipt)
        self.assertNotIn('acceptance', receipt)

    def test_declared_health_200_passes_while_root_is_absent(self):
        self.runtime.config['backendHealthPath'] = '/health'
        receipt = self.start()
        self.assertEqual('DECLARED_HEALTH_ENDPOINT', receipt['backendProbe']['scope'])
        self.assertEqual(200, receipt['backendProbe']['httpStatus'])

    def test_validator_health_404_without_source_authority_is_not_customer_failure(self):
        self.runtime.config['backendHealthPath'] = '/health'
        self.server.statuses['/health'] = 404
        self.assert_failure('FRAMEWORK')

    def test_validator_health_500_without_source_authority_is_not_customer_failure(self):
        self.runtime.config['backendHealthPath'] = '/health'
        self.server.statuses['/health'] = 500
        self.assert_failure('FRAMEWORK')

    def test_connection_refused_never_passes(self):
        with socket.socket() as held:
            held.bind(('127.0.0.1', 0))
            self.base = 'http://127.0.0.1:%s' % held.getsockname()[1]
            self.assert_failure('FRAMEWORK')

    def test_http_timeout_never_passes(self):
        self.server.delay = .35
        self.assert_failure('FRAMEWORK')

    def test_exited_container_fails_even_if_endpoint_still_answers(self):
        self.state = {'Running': False, 'ExitCode': 1}
        self.assert_failure('CUSTOMER_CODE')
        self.assertFalse(self.server.paths)

    def test_container_exit_during_probe_cannot_pass(self):
        probe = self.runtime.probe
        def exiting(*args, **kwargs):
            result = probe(*args, **kwargs)
            self.state['Running'] = False
            return result
        with patch.object(self.runtime, 'probe', side_effect=exiting):
            self.assert_failure('CUSTOMER_CODE')

    def test_missing_container_state_fails_closed(self):
        self.state = {}
        self.assert_failure('FRAMEWORK')

    def test_declared_container_health_cannot_be_bypassed_by_root_404(self):
        for health in ['unhealthy', 'starting']:
            with self.subTest(health=health):
                self.runtime.created = False
                self.state = {'Running': True, 'Health': {'Status': health}}
                self.assert_failure('CUSTOMER_CODE')
        self.assertFalse(self.server.paths)

    def test_healthy_container_and_missing_root_pass_transport_only(self):
        self.state['Health'] = {'Status': 'healthy'}
        result = self.start()
        self.assertEqual('healthy', result['backendContainer']['health'])
        self.assertEqual('HTTP_REACHABILITY_ONLY', result['backendProbe']['scope'])

    def test_undeclared_500_blocks_without_inventing_customer_fault(self):
        self.server.statuses['/'] = 500
        self.assert_failure('FRAMEWORK')
        self.assertEqual(500, self.runtime.evidence['httpProbes'][0]['observations'][0]['httpStatus'])

    def test_validator_frontend_root_stays_strict_without_inventing_customer_authority(self):
        self.runtime.config['frontendHealthPath'] = '/'
        self.server.statuses['/'] = 200
        receipt = self.start()
        self.assertEqual('DECLARED_HEALTH_ENDPOINT', receipt['frontendProbe']['scope'])
        self.runtime = OwnedAcceptanceRuntime(self.customer, self.root / 'missing-frontend',
                                               dict(self.runtime.config), .15)
        self.server.statuses['/'] = 404
        self.assert_failure('FRAMEWORK')

    def test_invalid_explicit_path_is_framework_error(self):
        self.runtime.config['backendHealthPath'] = '//foreign.invalid'
        self.assert_failure('FRAMEWORK')

    def test_restart_and_reset_use_the_same_transport_semantics(self):
        self.start()
        with patch.object(self.runtime, 'command', side_effect=self.command):
            self.assertEqual('PASS', self.runtime.restart('backend')['status'])
            receipt = self.runtime.reconcile_native_reset()
        self.assertEqual(404, receipt['probes']['backend']['httpStatus'])

    def test_daemon_unavailable_is_environment_owned(self):
        with patch.object(self.runtime, 'command', return_value={'status': 'FAIL'}):
            self.assert_failure('ENVIRONMENT', self.runtime.daemon)

    def test_readiness_then_real_stage3_assertion_failure_is_not_false_pass(self):
        self.start()
        module = self.root / 'bindings/bindings.cjs'
        module.parent.mkdir()
        module.write_text('module.exports={backend:{ONE:async c=>{'
            'await c.observe({path:"/api/count"},r=>c.equal(r.body.count,99));}}};')
        plan = {'acceptanceObligations': [{'obligationId': 'ONE', 'criticality': 'REQUIRED',
            'evidenceRequirements': ['BACKEND_API'], 'observableBehavior': {'behavior': 'PROPERTY'}}]}
        context = ExecutionContext.from_runtime(self.runtime)
        frozen = freeze_bindings(module, plan, self.root / 'freeze', context, 10)
        self.assertEqual('PASS', frozen['status'])
        for name, value in [('plan', plan), ('matrix', {}), ('freeze', {})]:
            (self.root / (name + '.json')).write_text(json.dumps(value))
        result = run_backend_acceptance(self.root / 'plan.json', self.root / 'matrix.json',
            self.root / 'freeze.json', self.customer, module.parent / 'api.json',
            self.root / 'stage3', self.base, runtime_context=context)
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('CUSTOMER_CODE', result['obligationResults'][0]['failureOwner'])
        self.assertEqual('PASS', self.runtime.evidence['status'])
        self.assertIn('/api/count', self.server.paths)


if __name__ == '__main__':
    unittest.main()
