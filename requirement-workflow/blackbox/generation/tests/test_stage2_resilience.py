import hashlib
import http.server
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generation.provider import boundary
from generation import demo_assets, stage2_runtime
from generation.tests.demo_asset_fixture import write_manifest, png_bytes
from test_asset_resilience import write_plan


class Stage2ResilienceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.framework = self.root / 'framework'
        self.framework.mkdir()
        (self.framework / 'source.txt').write_text('immutable framework')
        self.prompt = self.root / 'prompt.md'
        self.prompt.write_text('deterministic fixture prompt')
        self.prompt_hash = hashlib.sha256(self.prompt.read_bytes()).hexdigest()
        self.manifest = self.root / 'prompt.json'
        self.manifest.write_text(json.dumps({'hashes': {'compiledGenerationPromptHash': self.prompt_hash}}))

    def execute(self, *, asset_failure=True, backend_status='PASS', dependencies=None,
                runtime_status='PASS', asset_present=True, plan_alternate=False):
        outer = self
        class FixtureProvider:
            def run(self, prompt, workspace, timeout):
                for folder in ['backend', 'frontend']:
                    (workspace / folder).mkdir()
                if asset_present:
                    write_manifest(workspace)
                    if dependencies or plan_alternate:
                        write_plan(workspace, dependencies, plan_alternate)
                (workspace / 'generation-result.json').write_text(json.dumps({
                    'schemaVersion': 1, 'status': 'GENERATED', 'customerWorkspace': str(workspace),
                    'compiledPromptHash': outer.prompt_hash, 'backendBuild': 'PASS', 'frontendBuild': 'PASS',
                    'customerTests': {'status': 'PASS', 'count': 1}, 'runtimeStartup': 'PASS',
                    'generatedFilesSummary': ['backend', 'frontend'], 'unresolvedGenerationIssues': [], 'notes': '',
                }))
                return {'status': 'PASS', 'durationSeconds': 0, 'exitCode': 0}
        frontend = {'verificationVersion': boundary.FRONTEND_VERIFICATION_VERSION,
                    'status': 'PASS', 'frontendExists': True, 'frontendRequired': True, 'frontendKind': 'NPM',
                    'buildStepApplicable': True, 'buildStatus': 'PASS'}
        error = demo_assets.AssetError('Controlled HTTP 429', 'ENVIRONMENT', 429, '0', True)
        def tests(workspace, blocked_checks=None):
            return {'status': 'NOT_RUN' if blocked_checks else 'PASS', 'count': 1, 'blockedChecks': blocked_checks}
        with patch.object(demo_assets, 'download', side_effect=error if asset_failure else None, return_value=(png_bytes(), 'image/png')), \
                patch.object(boundary, 'verify_backend_build', return_value={'status': backend_status, 'stderr': 'controlled Maven failure' if backend_status == 'FAIL' else ''}) as backend, \
                patch.object(boundary, 'verify_frontend_build', return_value=frontend) as front, \
                patch.object(boundary, 'run_customer_tests', side_effect=tests) as tested, \
                patch.object(boundary, 'verify_runtime_startup', return_value={
                    'status': runtime_status, 'backendReachable': runtime_status == 'PASS', 'frontendReachable': runtime_status == 'PASS',
                    'demoAssets': {'status': 'NOT_RUN' if asset_failure else 'PASS'}, 'cleanup': {'status': 'PASS'}}) as runtime:
            result = boundary.execute_stage2_generation(self.framework, self.prompt, self.manifest, [], 'fixture', FixtureProvider(), 3, self.root / 'customers')
        return result, backend, front, tested, runtime

    def test_http_429_independent_evidence(self):
        result, backend, front, tests, runtime = self.execute()
        self.assertEqual('COMPLETED_WITH_FINDINGS', result['status'])
        for key in ['backendBuild', 'frontendBuild', 'customerTests', 'runtimeStartup']:
            self.assertEqual('PASS', result[key]['status'])
        for check in [backend, front, tests, runtime]:
            check.assert_called_once()
        self.assertIsNone(result['firstBlocker'])
        self.assertEqual(3, len(result['demoAssets']['acquisition'][0]['attempts']))
        self.assertEqual(['ENVIRONMENT'], [f['failureOwner'] for f in result['findings']])
        self.assertFalse(result['findings'][0]['repairable'])

    def test_all_providers_fail_preserves_engineering(self):
        result, _, _, _, _ = self.execute(plan_alternate=True)
        self.assertEqual('PASS', result['backendBuild']['status'])
        self.assertEqual('COMPLETED_WITH_FINDINGS', result['status'])
        self.assertEqual(2, len({e['sourceProvider'] for e in result['demoAssets']['acquisition'][0]['attempts']}))

    def test_multiple_independent_failures_and_deterministic_first_blocker(self):
        result, _, front, _, runtime = self.execute(backend_status='FAIL')
        self.assertEqual('FAIL', result['backendBuild']['status'])
        self.assertEqual('PASS', result['frontendBuild']['status'])
        self.assertEqual('backendBuild', result['firstBlocker']['check'])
        self.assertEqual(['ENVIRONMENT', 'CUSTOMER_CODE'], [f['failureOwner'] for f in result['findings']])
        self.assertEqual([False, True], [f['repairable'] for f in result['findings']])
        front.assert_called_once()
        runtime.assert_not_called()

    def test_runtime_prerequisite_blocks_coupled_runtime_not_other_branches(self):
        result, _, front, _, runtime = self.execute(asset_failure=False, backend_status='FAIL')
        self.assertEqual('PASS', result['demoAssets']['status'])
        self.assertEqual('PASS', result['frontendBuild']['status'])
        self.assertEqual('NOT_RUN', result['runtimeStartup']['status'])
        self.assertEqual(['backendBuild'], result['runtimeStartup']['blockedBy'])
        self.assertEqual('backendBuild', result['firstBlocker']['check'])
        runtime.assert_not_called()
        front.assert_called_once()

    def test_declared_asset_build_dependency_blocks_only_consumers(self):
        result, backend, front, tests, runtime = self.execute(dependencies=['frontendBuild', 'frontendTests'])
        backend.assert_called_once()
        front.assert_called_once()
        self.assertEqual('PASS', result['frontendBuild']['status'])
        self.assertEqual({'frontendTests': ['demoAssets']}, tests.call_args.kwargs['blocked_checks'])
        self.assertEqual('NOT_RUN', result['customerTests']['status'])
        self.assertEqual('PASS', result['runtimeStartup']['status'])
        runtime.assert_called_once()
        self.assertEqual('COMPLETED_WITH_FINDINGS', result['status'])

    def test_all_required_branches_pass(self):
        result, _, _, _, _ = self.execute(asset_failure=False)
        self.assertEqual('PASS_TO_BLACK_BOX_VALIDATION', result['status'])
        self.assertIsNone(result['firstBlocker'])

    def test_runtime_not_run_is_not_pass_when_applicable(self):
        result, _, _, _, _ = self.execute(asset_failure=False, runtime_status='NOT_RUN')
        self.assertEqual('FAIL', result['status'])

    def test_first_blocker_uses_canonical_framework_owner(self):
        result, _, _, _, _ = self.execute(asset_failure=False, backend_status='UNSUPPORTED_BUILD_SYSTEM')
        self.assertEqual('FRAMEWORK', result['firstBlocker']['failureOwner'])

    def test_tests_continue_when_backend_command_cannot_launch(self):
        for folder in ['backend', 'frontend']:
            (self.root / folder).mkdir()
        (self.root / 'backend/pom.xml').write_text('<project/>')
        (self.root / 'frontend/package.json').write_text(json.dumps({'scripts': {'test': 'node tests.js'}}))
        with patch.object(boundary, 'run_command', side_effect=[FileNotFoundError('mvn missing'), {'status': 'PASS'}]) as command:
            result = boundary.run_customer_tests(self.root)
        self.assertEqual(2, command.call_count)
        self.assertEqual('ENVIRONMENT_BLOCKED', result['checks']['backendTests']['status'])
        self.assertEqual('ENVIRONMENT', result['failureOwner'])
        self.assertEqual('PASS', result['checks']['frontendTests']['status'])

    def test_absent_tests_remain_not_present_even_when_build_blocked(self):
        (self.root / 'backend').mkdir()
        (self.root / 'backend/package.json').write_text(json.dumps({'scripts': {'build': 'node --check server.js'}}))
        with patch.object(boundary, 'run_command') as command:
            result = boundary.run_customer_tests(self.root, {'backendTests': ['backendBuild']})
        self.assertEqual({'status': 'NOT_PRESENT', 'count': 0}, result)
        command.assert_not_called()


class RuntimeEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for layer in ['backend', 'frontend']:
            (self.root / layer).mkdir()
        (self.root / 'docker-compose.yml').write_text('services: {}')
        self.config = {'services': {layer: {'build': {'context': str(self.root / layer)},
                        'ports': [{'target': port}]} for layer, port in [('backend', 8080), ('frontend', 8081)]}}

    def command(self, args, cwd, timeout):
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
        if '-p' in args:
            self.identity = args[args.index('-p') + 1]
        self.calls.append(args)
        return {'status': 'PASS', 'stdout': output, 'exitCode': 0}

    def run_runtime(self, assets, probes=None, serving=None, cleanup_fail=False):
        self.calls = []
        def command(args, cwd, timeout):
            if cleanup_fail and 'down' in args:
                self.calls.append(args)
                return {'status': 'FAIL', 'exitCode': 1, 'stdout': ''}
            return self.command(args, cwd, timeout)
        with patch.object(stage2_runtime, 'probe_http', side_effect=probes or [{'status': 'PASS', 'httpStatus': 200}] * 2) as probe, \
                patch.object(stage2_runtime, 'verify_served_assets', return_value=serving or {'status': 'PASS'}) as served:
            result = stage2_runtime.verify_runtime(self.root, 'fixture', 1, assets, command)
        return result, probe, served

    def test_local_asset_serving_dependency(self):
        result, probe, served = self.run_runtime({'status': 'ENVIRONMENT_BLOCKED'})
        self.assertEqual('PASS', result['status'])
        self.assertEqual(2, probe.call_count)
        served.assert_not_called()
        self.assertEqual(['demoAssets'], result['demoAssets']['blockedBy'])
        result, _, served = self.run_runtime({'status': 'PASS'})
        served.assert_called_once()
        self.assertEqual('PASS', result['demoAssets']['status'])
        self.assertTrue(any('down' in c for c in self.calls))

    def test_compose_ps_success_does_not_prove_http(self):
        result, _, served = self.run_runtime({'status': 'PASS'}, probes=[{'status': 'FAIL'}, {'status': 'FAIL'}])
        self.assertEqual('FAIL', result['status'])
        self.assertFalse(result['backendReachable'])
        self.assertFalse(result['frontendReachable'])
        served.assert_not_called()
        self.assertEqual('PASS', result['cleanup']['status'])

    def test_backend_probe_failure_does_not_hide_frontend_or_asset_evidence(self):
        result, _, served = self.run_runtime({'status': 'PASS'}, probes=[{'status': 'FAIL'}, {'status': 'PASS'}])
        self.assertEqual('FAIL', result['status'])
        self.assertTrue(result['frontendReachable'])
        served.assert_called_once()

    def test_serving_failure_and_cleanup_failure_prevent_pass(self):
        result, _, _ = self.run_runtime({'status': 'PASS'}, serving={'status': 'FAIL', 'failureOwner': 'CUSTOMER_UI', 'reason': 'missing local image'})
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('CUSTOMER_UI', result['failureOwner'])
        result, _, _ = self.run_runtime({'status': 'PASS'}, cleanup_fail=True)
        self.assertEqual('ENVIRONMENT_BLOCKED', result['status'])
        self.assertEqual('ENVIRONMENT', result['failureOwner'])

    def test_unsafe_compose_never_starts(self):
        self.config['services']['backend']['privileged'] = True
        result, probe, _ = self.run_runtime({'status': 'NOT_PRESENT'})
        self.assertEqual('FRAMEWORK', result['failureOwner'])
        self.assertFalse(any('up' in c for c in self.calls))
        probe.assert_not_called()

    def test_real_http_probe_is_distinct_from_business_health(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(404)
                self.end_headers()
            def log_message(self, *args):
                pass
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = stage2_runtime.probe_http('http://127.0.0.1:%s' % server.server_port, 1)
            self.assertEqual('PASS', result['status'])
            self.assertEqual(404, result['httpStatus'])
            self.assertEqual('HTTP_REACHABILITY_ONLY', result['scope'])
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == '__main__':
    unittest.main()
