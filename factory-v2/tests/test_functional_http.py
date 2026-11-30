"""Real controlled HTTP/Chromium evidence; no customer, provider or Docker run."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from factory.endpoints import inventory
from factory.runner import ROOT, run
from test_playwright import FixtureEngineering, FIXTURES


class Builder:
    def build(self, source, checklist, requirements, evidence):
        folder = source / 'frontend/smoke'
        for p in folder.glob('*.spec.mjs'):
            p.unlink()
        for p in FIXTURES.glob('functional.*.spec.mjs'):
            shutil.copyfile(p, folder / p.name)
        (folder / 'expectations.json').write_text(json.dumps({
            'coreWorkflows': ['editing'], 'roles': ['USER', 'ADMIN'], 'protectedFamilies': ['admin']}))
        config = folder / 'playwright.config.mjs'
        config.write_text(config.read_text().replace('testDir:', 'expect: { timeout: 1000 }, testDir:'))


class Runtime:
    def __init__(self):
        self.starts = self.stops = self.resets = self.inventory_reads = 0
        self.items = {}
        self.sequence = 0

    def start(self):
        owner = self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def respond(self, data, status=200, html=False):
                raw = data if html else json.dumps(data).encode()
                self.send_response(status)
                self.send_header('Content-Type', 'text/html' if html else 'application/json')
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                if urlsplit(self.path).path == '/':
                    self.respond((FIXTURES / 'functional.html').read_bytes(), html=True)
                else:
                    self.respond(list(owner.items.values()))

            def do_POST(self):
                data = json.loads(self.rfile.read(int(self.headers.get('Content-Length', '0'))) or b'{}')
                if self.path == '/api/admin/process':
                    return self.respond({}, 200 if self.headers.get('Authorization') == 'Bearer ADMIN' else 403)
                if any(item['name'] == data['name'] for item in owner.items.values()):
                    return self.respond({'error': 'duplicate'}, 409)
                owner.sequence += 1
                item = {'id': owner.sequence, 'name': data['name']}
                owner.items[item['id']] = item
                self.respond(item, 201)

            def do_PUT(self):
                data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                item = owner.items[int(self.path.rsplit('/', 1)[1])]
                item.update(data)
                self.respond(item)

            def do_DELETE(self):
                owner.items.pop(int(self.path.rsplit('/', 1)[1]))
                self.respond({})

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.starts += 1
        url = f'http://127.0.0.1:{self.server.server_port}'
        self.urls = {'backend': url, 'frontend': url}

    def endpoints(self):
        self.inventory_reads += 1
        # Controlled fixture equivalent of the Spring snapshot, not an AI manifest.
        return inventory([{'method': method, 'path': path} for method, path in (
            ('GET', '/api/items'), ('POST', '/api/items'), ('PUT', '/api/items/{id}'),
            ('DELETE', '/api/items/{id}'), ('POST', '/api/admin/process'))])

    def reset(self):
        self.items.clear()
        self.resets += 1

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.stops += 1


class FunctionalHttpTests(unittest.TestCase):
    def execute(self, mode=''):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            root = Path(folder)
            req = root / 'requirements.md'
            req.write_text('1. 新增、查看、修改和删除条目。')
            runtime = Runtime()
            with patch('factory.runner.preflight'), patch.dict(os.environ, {'FUNCTIONAL_FAILURE': mode}):
                result = run(req, root / 'run', Builder(), engineering=FixtureEngineering(), runtime_factory=lambda *a: runtime)
            self.assertEqual((runtime.starts, runtime.stops, runtime.inventory_reads), (1, 1, 1))
            self.assertFalse(runtime.thread.is_alive())
            return result

    def test_real_crud_rejections_role_denial_role_nav_and_ui_controls_pass(self):
        result = self.execute()
        self.assertEqual(result['status'], 'PASS', result)
        self.assertTrue(result['completeness']['ok'])
        self.assertEqual(result['completeness']['executedEndpoints'], 5)

    def test_happy_only_really_executed_still_fails_without_required_rejection(self):
        result = self.execute('no-negative')
        self.assertTrue(result['apiSmoke']['ok'], result)
        self.assertFalse(result['completeness']['ok'])
        self.assertEqual(result['completeness']['missing']['rejectedPaths'], ['editing'])

    def test_real_heading_or_read_only_ui_cannot_satisfy_mutation_actions(self):
        for mode in ('heading', 'readonly'):
            with self.subTest(mode=mode):
                result = self.execute(mode)
                self.assertEqual(result['status'], 'FAIL')
                self.assertFalse(result['browserSmoke']['ok'])
                self.assertTrue(result['completeness']['missing']['uiActions'])

    def test_real_wrong_role_menu_is_rejected(self):
        result = self.execute('role-leak')
        self.assertFalse(result['browserSmoke']['ok'])
        self.assertEqual(result['completeness']['missing']['roleNavigation'], ['ADMIN'])
