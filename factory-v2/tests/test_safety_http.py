"""Real sessions/endpoints/state readback, isolated localhost and no Docker/provider."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import tempfile
import threading
import unittest
import uuid

from factory.runner import ROOT, copy_starter
from factory.smoke import PlaywrightSmoke
from factory.safety import assess_safety
from test_contracts import checklist
from test_safety import declaration


class Fixture:
    def __init__(self, inheritance=False, denied_write=False, padding=0):
        self.inheritance, self.denied_write = inheritance, denied_write
        self.padding = padding
        self.tokens, self.lock = {}, threading.Lock()
        self.reset()

    def reset(self):
        self.state = {'owner': 'requester', 'count': 0, 'enabled': True, 'closed': False, 'allocations': 0}
        if self.padding:
            self.state['nested'] = {'items': [{'text': 'x' * self.padding}], 'password': 'never-record-this'}

    def start(self):
        owner = self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def respond(self, value, status=200):
                raw = json.dumps(value).encode()
                self.send_response(status)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def principal(self):
                return owner.tokens.get(self.headers.get('Authorization', '').removeprefix('Bearer '))

            def do_GET(self):
                if self.path == '/api/me':
                    p = self.principal()
                    return self.respond({'data': p or {}}, 200 if p else 401)
                if self.path == '/api/state':
                    with owner.lock:
                        return self.respond({'data': dict(owner.state)})
                self.respond({}, 404)

            def do_POST(self):
                data = json.loads(self.rfile.read(int(self.headers.get('Content-Length', '0'))) or b'{}')
                if self.path == '/api/session':
                    user = data.get('username')
                    if data.get('password') != 'fixture' or user not in ('requester', 'reviewer', 'another', 'restricted'):
                        return self.respond({}, 401)
                    token = uuid.uuid4().hex
                    owner.tokens[token] = {'id': user, 'roles': ['REVIEWER' if user == 'reviewer' else 'REQUESTER'],
                                           'enabled': user != 'restricted'}
                    return self.respond({'token': token})
                with owner.lock:
                    if self.path == '/api/reset':
                        owner.reset()
                        return self.respond({})
                    p = self.principal()
                    if not p:
                        return self.respond({}, 401)
                    if not p['enabled']:
                        return self.respond({}, 403)
                    if self.path == '/api/personal':
                        if p['roles'] == ['REVIEWER']:
                            if owner.denied_write:
                                owner.state['count'] += 1
                            if not owner.inheritance:
                                return self.respond({}, 403)
                        elif p['id'] != owner.state['owner']:
                            return self.respond({}, 403)
                    elif self.path in ('/api/manage', '/api/disable') and p['roles'] != ['REVIEWER']:
                        return self.respond({}, 403)
                    elif self.path == '/api/use' and not owner.state['enabled']:
                        return self.respond({}, 409)
                    elif self.path == '/api/finalize' and owner.state['closed']:
                        return self.respond({}, 409)
                    elif self.path == '/api/allocate' and owner.state['allocations']:
                        return self.respond({}, 409)
                    if self.path == '/api/disable':
                        owner.state['enabled'] = False
                    elif self.path == '/api/finalize':
                        owner.state['closed'] = True
                    elif self.path == '/api/allocate':
                        owner.state['allocations'] += 1
                    owner.state['count'] += 1
                    self.respond(dict(owner.state))
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f'http://127.0.0.1:{self.server.server_port}'

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)


class RealSafetyTests(unittest.TestCase):
    def execute(self, **failures):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        folder = Path(self.temp.name)
        source = copy_starter(folder / 'source')
        smoke_dir = source / 'frontend/smoke'
        for path in smoke_dir.glob('*.api.spec.mjs'):
            path.unlink()
        shutil.copyfile(ROOT / 'tests/fixtures/safety.api.spec.mjs', smoke_dir / 'safety.api.spec.mjs')
        (source / 'frontend/node_modules').symlink_to(ROOT / 'starter/frontend/node_modules')
        fixture = Fixture(**failures)
        fixture.start()
        self.addCleanup(fixture.stop)
        endpoints = ['GET /api/me', 'GET /api/state'] + [
            'POST /api/' + name for name in ('session', 'reset', 'personal', 'manage', 'disable', 'use', 'finalize', 'allocate')]
        smoke = PlaywrightSmoke(source)
        selected = smoke.discover(folder / 'discovery')['api']
        report = smoke.run('api', selected, {'backend': fixture.url, 'frontend': fixture.url}, folder / 'api')
        declared = {'checks': []}
        for name, role in (('separation', 'REVIEWER'), ('management', 'REQUESTER'), ('ownership', 'REQUESTER'),
                           ('restricted', 'REQUESTER'), ('anonymous', ''), ('allowed', 'REVIEWER'),
                           ('dependency', 'REQUESTER'), ('repeat', 'REQUESTER'), ('conflict', 'REQUESTER')):
            row = declaration()
            row.update(id=name, role=role, rule='Explicit generic fixture rule: ' + name)
            if name == 'allowed':
                row['decision'] = 'ALLOW'
            if name in ('dependency', 'repeat', 'conflict'):
                row['kind'] = 'INVARIANT'
            declared['checks'].append(row)
        result = assess_safety(declared, checklist(), endpoints, {'api': report},
                               {'backend': fixture.url, 'frontend': fixture.url})
        self.reassess = lambda: assess_safety(declared, checklist(), endpoints, {'api': report},
                                             {'backend': fixture.url, 'frontend': fixture.url})
        return report, result

    def test_real_sessions_role_ownership_disabled_state_repeat_conflict_and_contention_pass(self):
        report, result = self.execute()
        self.assertTrue(report['ok'], report.get('failedTitles'))
        self.assertEqual(len(report['tests']), 10)
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['verified'], 9)

    def test_original_style_blanket_inheritance_hole_really_fails(self):
        report, result = self.execute(inheritance=True)
        self.assertFalse(report['ok'])
        self.assertFalse(result['ok'])
        row = next(r for r in result['checks'] if r['id'] == 'separation')
        self.assertEqual(row['status'], 'FAIL')
        self.assertEqual(row['actualStatus'], 200)
        self.assertNotEqual(row['stateBefore'], row['stateAfter'])

    def test_large_nested_readback_is_complete_redacted_and_security_still_executes(self):
        report, result = self.execute(padding=20000)
        self.assertTrue(report['ok'], report)
        self.assertTrue(result['ok'], result)
        import base64
        rows = [a for t in report['tests'] for a in t['attachments'] if a['name'] == 'http']
        bodies = [json.loads(base64.b64decode(a['body'])) for a in rows]
        large = [r['response'] for r in bodies if r.get('response', {}).get('previewTruncated')]
        self.assertTrue(large)
        self.assertTrue(any(a.get('path') for a in rows))
        for response in large:
            self.assertEqual(len(response['bodyPreview']), 3000)
            self.assertNotIn('never-record-this', response['body'])
            body = json.loads(response['body'])
            self.assertEqual(len(body.get('data', body)['nested']['items'][0]['text']), 20000)
        for a in rows:
            r = json.loads(base64.b64decode(a['body']))
            if 'response' in r:
                r['response']['bodyPreview'] = 'invalid preview is not machine evidence'
            a['body'] = base64.b64encode(json.dumps(r).encode()).decode()
        self.assertTrue(self.reassess()['ok'])
        self.assertEqual(self.reassess()['verified'], 9)

    def test_large_readback_does_not_hide_denied_write(self):
        report, result = self.execute(padding=20000, denied_write=True)
        self.assertFalse(result['ok'])
        self.assertEqual(next(r for r in result['checks'] if r['id'] == 'separation')['status'], 'FAIL')

    def test_status_only_denial_with_state_mutation_really_fails(self):
        report, result = self.execute(denied_write=True)
        self.assertFalse(report['ok'])
        row = next(r for r in result['checks'] if r['id'] == 'separation')
        self.assertEqual(row['actualStatus'], 403)
        self.assertIn('changed', row['error'])
        self.assertNotEqual(row['stateBefore'], row['stateAfter'])


if __name__ == '__main__':
    unittest.main()
