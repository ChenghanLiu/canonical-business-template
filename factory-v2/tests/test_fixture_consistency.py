"""Real HTTP/Chromium fixture behavior, not customer E2E or model execution."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch

from factory.runner import ROOT, copy_starter
from factory.smoke import PlaywrightSmoke


class FixtureConsistencyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.source = copy_starter(self.folder / 'source')
        (self.source / 'frontend/node_modules').symlink_to(ROOT / 'starter/frontend/node_modules', target_is_directory=True)
        self.users = {
            'admin': dict(id=1, username='admin', password='admin123', email='admin@example.test', enabled=True),
            'user': dict(id=2, username='user', password='user123', email='user@example.test', enabled=True)}
        self.tokens, self.next_id, self.calls = {}, 3, []
        self.cleanup_fault = None
        self.admin_denied = False
        self.password_min, self.password_max = 8, 72
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def respond(self, data, status=200):
                raw = json.dumps({'success': status == 200, 'data': data}).encode()
                self.send_response(status)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def actor(self):
                name = owner.tokens.get(self.headers.get('Authorization', '').removeprefix('Bearer '))
                u = owner.users.get(name)
                return u if u and u['enabled'] else None

            def data(self):
                return json.loads(self.rfile.read(int(self.headers.get('Content-Length', '0'))) or b'{}')

            def do_GET(self):
                if not self.path.startswith('/api/'):
                    raw = (ROOT / 'tests/fixtures/identity-policy.html').read_bytes()
                    self.send_response(200)
                    self.send_header('Content-Type', 'text/html; charset=utf-8')
                    self.send_header('Content-Length', str(len(raw)))
                    self.end_headers()
                    return self.wfile.write(raw)
                actor = self.actor()
                if not actor:
                    return self.respond(None, 401)
                if self.path == '/api/auth/me':
                    return self.respond({k:v for k,v in actor.items() if k != 'password'})
                if self.path == '/api/admin/users' and actor['username'] == 'admin':
                    return self.respond({'content': [{'email':u['email']} for u in owner.users.values()]})
                self.respond(None, 403)

            def do_POST(self):
                data = self.data()
                owner.calls.append((self.path, data))
                if self.path == '/api/auth/login':
                    u = owner.users.get(data.get('username'))
                    if not u or not u['enabled'] or data.get('password') != u['password'] or (owner.admin_denied and u['username'] == 'admin'):
                        return self.respond(None, 401)
                    token = 'controlled-' + u['username']
                    owner.tokens[token] = u['username']
                    return self.respond({'token':token})
                if self.path == '/api/auth/register':
                    if not owner.password_min <= len(data.get('password','')) <= owner.password_max or data['username'] in owner.users:
                        return self.respond(None, 400)
                    u = dict(data, id=owner.next_id, enabled=True)
                    owner.next_id += 1
                    owner.users[u['username']] = u
                    return self.respond({k:v for k,v in u.items() if k != 'password'})
                self.respond(None, 404)

            def do_PUT(self):
                data, actor = self.data(), self.actor()
                owner.calls.append((self.path, data))
                if not actor:
                    return self.respond(None, 401)
                if self.path == '/api/auth/password':
                    if data.get('oldPassword') != actor['password'] or not owner.password_min <= len(data.get('newPassword','')) <= owner.password_max:
                        return self.respond(None, 400)
                    actor['password'] = data['newPassword']
                    return self.respond(None)
                if self.path.startswith('/api/admin/users/') and actor['username'] == 'admin':
                    if owner.cleanup_fault == 'http':
                        return self.respond(None, 503)
                    user = next(u for u in owner.users.values() if u['id'] == int(self.path.rsplit('/',1)[1]))
                    if owner.cleanup_fault != 'false-success':
                        user['enabled'] = False
                    return self.respond({'enabled': False})
                self.respond(None, 403)

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop)
        self.url = f'http://127.0.0.1:{self.server.server_port}'
        self.smoke = PlaywrightSmoke(self.source)
        self.suites = self.smoke.discover(self.folder / 'discovery')

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def browser(self, name):
        return self.smoke.run('browser', self.suites['browser'],
                              {'backend':self.url,'frontend':self.url}, self.folder / name)

    def helper(self, mode='ok', policy=None):
        path = self.source / 'frontend/check-fixture.mjs'
        path.write_text('''import {request} from 'playwright';
import {api,expect} from './smoke/support.mjs';
import {withDisposableIdentity} from './smoke/identity-fixture.mjs';
const r=await request.newContext(),mode=process.argv[2];
const info={testId:'controlled-fixture',attach:async()=>{}};
let failure=null;
try { await withDisposableIdentity(r,info,async user=>{
 if(mode==='exercise'||mode==='both')throw new Error('Original exercise failure');
 const login=async password=>api(r,info,'POST','/api/auth/login',{data:{username:user.username,password}});
 const token=(await (await login(user.password)).json()).data.token;
 const headers={Authorization:'Bearer '+token};
 expect((await api(r,info,'PUT','/api/auth/password',{data:{oldPassword:user.password,newPassword:user.nextPassword}})).status()).toBe(401);
 expect((await api(r,info,'PUT','/api/auth/password',{headers,data:{oldPassword:'wrong-old-password',newPassword:user.nextPassword}})).status()).toBe(400);
 expect((await login(user.password)).status()).toBe(200);
 const bad=await api(r,info,'PUT','/api/auth/password',{headers,data:{oldPassword:user.password,newPassword:'short'}});
 expect(bad.status()).toBe(400);expect((await login(user.password)).status()).toBe(200);
 expect((await api(r,info,'PUT','/api/auth/password',{headers,data:{oldPassword:user.password,newPassword:user.nextPassword}})).status()).toBe(200);
 expect((await login(user.password)).status()).toBe(401);expect((await login(user.nextPassword)).status()).toBe(200);
},process.env.FIXTURE_POLICY ? {passwordPolicy:JSON.parse(process.env.FIXTURE_POLICY)} : {}); }catch(error){failure={message:error.message,errors:error.errors?.map(e=>e.message)};}
finally{await r.dispose();}
console.log(JSON.stringify({failure}));
''')
        execution = subprocess.run(['node', str(path), mode], cwd=self.source/'frontend',
                                   env=dict(os.environ, BACKEND_URL=self.url, FIXTURE_POLICY=json.dumps(policy) if policy else ''), capture_output=True, text=True, timeout=20)
        self.assertEqual(execution.returncode, 0, execution.stderr)
        return json.loads(execution.stdout)['failure']

    def test_real_browser_examples_keep_seed_login_and_change_only_disposable_password(self):
        result = self.browser('browser')
        self.assertTrue(result['ok'], result)
        self.assertEqual(len(result['tests']), 3)
        self.assertEqual(self.users['user']['password'], 'user123')
        added = [u for u in self.users.values() if u['id'] > 2]
        self.assertEqual(len(added), 1)
        self.assertFalse(added[0]['enabled'])
        self.assertTrue(all(len(d['newPassword']) >= 8 for p,d in self.calls if p == '/api/auth/password'))

    def test_two_consecutive_browser_runs_are_repeatable_without_resetting_shared_state(self):
        self.assertTrue(self.browser('first')['ok'])
        self.assertTrue(self.browser('second')['ok'])
        self.assertEqual(self.users['user']['password'], 'user123')
        self.assertEqual(len(self.users), 4)
        self.assertTrue(all(not u['enabled'] for u in self.users.values() if u['id'] > 2))

    def test_rejected_short_change_does_not_mutate_and_valid_change_authenticates(self):
        self.assertIsNone(self.helper())
        self.assertEqual(self.users['user']['password'], 'user123')

    def test_explicit_customer_policy_is_observed_without_overwriting_backend(self):
        self.password_min, self.password_max = 12, 24
        self.assertIsNone(self.helper(policy={'minLength': 12, 'maxLength': 24}))
        self.assertEqual(self.users['user']['password'], 'user123')
        user = next(u for u in self.users.values() if u['id'] > 2)
        self.assertEqual(len(user['password']), 24)
        self.assertFalse(user['enabled'])

    def test_policy_conflict_is_explicit_before_any_account_creation(self):
        failure = self.helper(policy={'minLength': 7, 'maxLength': 72})
        self.assertIn('baseline', failure['message'])
        self.assertEqual(self.calls, [])

    def test_original_assertion_failure_still_retires_new_account(self):
        failure = self.helper('exercise')
        self.assertEqual(failure['message'], 'Original exercise failure')
        self.assertFalse(next(u for u in self.users.values() if u['id'] > 2)['enabled'])

    def test_cleanup_http_failure_is_explicit_not_pass(self):
        self.cleanup_fault = 'http'
        failure = self.helper()
        self.assertIn('cleanup failed', failure['message'])
        self.assertIn('503', str(failure['errors']))
        self.assertEqual(self.users['user']['password'], 'user123')

    def test_false_cleanup_success_is_detected_by_credential_rejection(self):
        self.cleanup_fault = 'false-success'
        failure = self.helper()
        self.assertIn('cleanup failed', failure['message'])
        self.assertIn('Cleaned-up fixture credentials', str(failure['errors']))

    def test_cleanup_failure_preserves_original_failure_too(self):
        self.cleanup_fault = 'http'
        failure = self.helper('both')
        self.assertIn('Original exercise failure', str(failure['errors']))
        self.assertIn('503', str(failure['errors']))

    def test_admin_authentication_failure_is_explicit_and_creates_no_account(self):
        self.admin_denied = True
        failure = self.helper()
        self.assertIn('401', failure['message'])
        self.assertEqual(len(self.users), 2)

    def test_real_browser_auth_failure_is_reported_fail_not_silently_skipped(self):
        self.admin_denied = True
        result = self.browser('auth-failure')
        self.assertFalse(result['ok'])
        self.assertTrue(any(t['status'] == 'FAIL' for t in result['tests']))
        self.assertEqual(len(self.users), 2)
