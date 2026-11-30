"""Real HTTP + Playwright; no provider, Docker, or generated customer app."""
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import threading
import unittest
from unittest.mock import patch
import uuid

from factory.runner import ROOT, run
from factory.smoke import PlaywrightSmoke


FIXTURES = ROOT / 'tests/fixtures'


class FixtureBuilder:
    def build(self, source, checklist, requirements, evidence):
        smoke = source / 'frontend/smoke'
        for path in smoke.glob('*.spec.mjs'):
            path.unlink()
        for path in FIXTURES.glob('counter.*.spec.mjs'):
            shutil.copyfile(path, smoke / path.name)


class FixtureEngineering:
    def dependencies(self, source, output):
        cached = ROOT / 'starter/frontend/node_modules'
        if not (cached / '.bin/playwright').is_file():
            raise RuntimeError('V2 Playwright dependency is required; install starter/frontend dependencies first')
        (source / 'frontend/node_modules').symlink_to(cached, target_is_directory=True)

    def build(self, source, output):
        # This fixture is static HTTP, not a claim about Maven/Vue compilation.
        return {'controlledStaticFixture': True}


class FixtureRuntime:
    def __init__(self, source, output):
        self.starts = self.stops = self.resets = 0
        self.value = 0
        self.server = None

    def start(self):
        owner = self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                if self.path == '/':
                    payload, mime, status = (FIXTURES / 'counter.html').read_bytes(), 'text/html', 200
                    if getattr(owner, 'broken_image', False):
                        payload += b'<img src="/missing-image" alt="Controlled missing asset">'
                elif self.path == '/api/counter':
                    payload, mime, status = json.dumps({'value': owner.value}).encode(), 'application/json', 200
                else:
                    payload, mime, status = b'controlled response failure', 'text/plain', 503
                self.send_response(status)
                self.send_header('Content-Type', mime)
                self.send_header('Content-Length', str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def do_POST(self):
                owner.value += 1
                self.do_GET()

            def do_DELETE(self):
                owner.value = 0
                self.do_GET()
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.starts += 1
        url = f'http://127.0.0.1:{self.server.server_port}'
        self.urls = {'backend': url, 'frontend': url}

    def reset(self):
        self.value = 0
        self.resets += 1

    def endpoints(self):
        return ['GET /api/counter', 'POST /api/counter', 'DELETE /api/counter']

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.thread.join(timeout=5)
        self.stops += 1


def attachment_bytes(item):
    return Path(item['path']).read_bytes() if item.get('path') else base64.b64decode(item['body'])


class RealPlaywrightTests(unittest.TestCase):
    def execute(self, failure):
        output = ROOT / 'validation' / ('http-smoke-' + uuid.uuid4().hex[:8])
        runtime = FixtureRuntime(None, None)
        with patch.dict(os.environ, {'FIXTURE_FAILURE': '1' if failure else ''}), patch('factory.runner.preflight'):
            result = run(FIXTURES / 'requirements.md', output, FixtureBuilder(),
                         engineering=FixtureEngineering(), runtime_factory=lambda *a: runtime)
        self.assertEqual((runtime.starts, runtime.stops), (1, 1), result)
        self.assertFalse(runtime.thread.is_alive())
        return result, output, runtime

    def test_real_execution_single_runtime_initial_and_final_smoke(self):
        result, output, runtime = self.execute(False)
        self.assertEqual(result['status'], 'PASS', result)
        self.assertEqual(runtime.resets, 2)
        self.assertTrue((output / 'final-smoke/browser/playwright.json').is_file())
        self.assertTrue(result['apiSmoke']['tests'][0]['executed'])
        self.assertTrue(result['browserSmoke']['tests'][0]['executed'])

    def test_real_failure_evidence_api_and_browser(self):
        result, output, runtime = self.execute(True)
        self.assertEqual(result['status'], 'FAIL', result)
        self.assertNotIn('error', result, 'Expected assertion failures, not tooling errors')
        api = result['apiSmoke']['tests'][0]
        self.assertEqual(api['status'], 'FAIL')
        http = json.loads(attachment_bytes(next(a for a in api['attachments'] if a['name'] == 'http')))
        self.assertEqual((http['request']['method'], http['response']['status']), ('GET', 200))
        self.assertTrue(api['errors'])
        browser = result['browserSmoke']['tests'][0]
        self.assertEqual(browser['status'], 'FAIL')
        attachments = {a['name']: a for a in browser['attachments']}
        diagnostic = json.loads(attachment_bytes(attachments['browser-diagnostics']))
        self.assertEqual(diagnostic['url'], runtime.urls['frontend'] + '/')
        self.assertTrue(diagnostic['consoleErrors'])
        self.assertTrue(diagnostic['failedRequests'])
        self.assertTrue(diagnostic['responseFailures'])
        self.assertTrue(attachment_bytes(attachments['failure-screenshot']).startswith(b'\x89PNG'))
        self.assertTrue(attachment_bytes(attachments['trace']).startswith(b'PK'))

    def test_starter_example_tests_still_discover_without_changing_starter(self):
        output = ROOT / 'validation' / ('starter-discovery-' + uuid.uuid4().hex[:8])
        tests = PlaywrightSmoke(ROOT / 'starter').discover(output)
        self.assertTrue(tests['api'])
        self.assertTrue(tests['browser'])
        self.assertTrue(any('@REQ-USERS-01' in t['title'] for t in tests['browser']))

    def test_opt_in_finishing_supplies_real_pass_screenshot_and_rechecks_served_browser(self):
        self.finishing_fixture(False)

    def test_opt_in_finishing_detects_real_broken_asset_without_customer_repair(self):
        self.finishing_fixture(True)

    def finishing_fixture(self, broken_image):
        from test_finishing import Finisher
        output = ROOT / 'validation' / ('product-http-' + uuid.uuid4().hex[:8])
        runtime, engineering = FixtureRuntime(None, None), FixtureEngineering()
        engineering.build_frontend = lambda *a: {'ok': True, 'controlledStaticFixture': True}
        runtime.rebuild_frontend = lambda: None
        finisher = Finisher(lambda *a: setattr(runtime, 'broken_image', broken_image))
        with patch.dict(os.environ, {'FIXTURE_FAILURE': ''}), patch('factory.runner.preflight'):
            result = run(FIXTURES / 'requirements.md', output, FixtureBuilder(), finisher=finisher,
                         engineering=engineering, runtime_factory=lambda *a: runtime)
        self.assertEqual(result['functionalStatus'], 'PASS', result)
        self.assertEqual(result['status'], 'FAIL' if broken_image else 'PASS', result.get('error'))
        self.assertEqual((runtime.starts, runtime.stops, runtime.resets), (1, 1, 3))
        self.assertEqual((len(finisher.calls), result['repairRounds']), (1, 0))
        stage = result['productFinisher']
        self.assertTrue(stage['screenshots'])
        self.assertTrue(Path(stage['screenshots'][0]['path']).read_bytes().startswith(b'\x89PNG'))
        self.assertTrue((output / 'product-finisher/browser/playwright.json').is_file())
        self.assertEqual(stage['browserSmoke']['ok'], not broken_image)
        self.assertFalse(runtime.thread.is_alive())


if __name__ == '__main__':
    unittest.main()
