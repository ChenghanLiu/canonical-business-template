import json
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
from revalidation_fixture import create_fixture, LocalRuntime, write_json, FIXTURES
from binding_fixture import migrate, freeze_bindings
from adapter_runtime import MODEL, RUNNER, ExecutionContext, execute_binding, validate_on_host
from artifact_compatibility import binding_dependencies
from acceptance_runtime import OwnedAcceptanceRuntime, RuntimeFailure
from freeze import file_hash, data_hash
import acceptance_revalidation as validation
from test_real_revalidation import FixtureRepair, fix
from repair import bounded_repair as repair
from visual_qa.visual_qa import evaluate_visual_evidence, run_visual_qa


class BindingHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.do_GET()

    def do_GET(self):
        marker = getattr(self.server, 'readiness_marker', None)
        if marker and marker.is_file() and time.time() < float(marker.read_text()):
            self.connection.close()
            return
        self.server.calls.append((self.command, self.path, self.headers.get('Cookie')))
        status, value, headers = 200, {'count': self.server.count}, {}
        if self.path == '/login':
            self.server.serial += 1
            token = 's%d' % self.server.serial
            self.server.valid.add(token)
            headers['Set-Cookie'] = 'session=' + token + '; Path=/'
            value = {'ok': True}
        elif self.path == '/logout':
            token = (self.headers.get('Cookie') or '').removeprefix('session=')
            self.server.valid.discard(token)
        elif self.path == '/private':
            token = (self.headers.get('Cookie') or '').removeprefix('session=')
            status = 200 if token in self.server.valid else 401
        elif self.path == '/next':
            self.server.count += 1
            value = {'count': self.server.count}
        elif self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(self.server.html.encode())
            return
        elif self.path not in {'/read', '/favicon.ico'}:
            status = 404
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        for key, val in headers.items():
            self.send_header(key, val)
        self.end_headers()
        self.wfile.write(json.dumps(value).encode())


class BindingRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.server = HTTPServer(('127.0.0.1', 0), BindingHandler)
        self.server.count, self.server.serial = 0, 0
        self.server.valid, self.server.calls = set(), []
        self.server.html = '<html><body><button id="right">Save</button></body></html>'
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        base = 'http://127.0.0.1:%d' % self.server.server_port
        self.context = ExecutionContext(self.root, 'fixture-owned', {'backend': base, 'frontend': base})
        self.module = self.root / 'bindings.cjs'
        self.output = self.root / 'evidence'
        self.plan = {'acceptanceObligations': [{'obligationId': 'ONE', 'criticality': 'REQUIRED', 'evidenceRequirements': ['BACKEND_API']}]}

    def own_server(self):
        """Real replaceable HTTP fixture, with request history outside business state."""
        test = self
        class ServerOwner:
            workspace = test.root
            identity = test.context.identity
            evidence_scope_id = uuid.uuid4().hex
            urls = dict(test.context.urls)
            output = test.output / 'runtime'

            def replace(owner):
                previous = test.server
                previous.shutdown()
                previous.server_close()
                current = HTTPServer(('127.0.0.1', 0), BindingHandler)
                current.html, current.calls = previous.html, previous.calls
                current.count, current.serial, current.valid = 0, 0, set()
                test.server = current
                threading.Thread(target=current.serve_forever, daemon=True).start()
                owner.identity, owner.evidence_scope_id = uuid.uuid4().hex, uuid.uuid4().hex
                owner._binding_evidence_state = {'scope': owner.evidence_scope_id, 'receipts': {}, 'started': False}
                base = 'http://127.0.0.1:%d' % current.server_port
                owner.urls = {'backend': base, 'frontend': base}
                owner.output = test.output / owner.identity
                return {'status': 'PASS', 'identity': owner.identity}

            def cleanup(owner):
                test.server.shutdown()
                test.server.server_close()
        owner = ServerOwner()
        self.addCleanup(owner.cleanup)
        self.context = ExecutionContext.from_runtime(owner)

    def manifest(self, source, covered=None, plan=None):
        self.module.write_text(source)
        return {'schemaVersion': 1, 'runtime': MODEL, 'bindingModule': self.module.name, 'bindingSha256': file_hash(self.module), 'coveredObligationIds': covered or ['ONE'],
                'dependencyContract': binding_dependencies(plan or self.plan, self.context.workspace, getattr(self.context.runtime, 'config', None))}

    def run_binding(self, source, mode='backend', plan=None):
        manifest = self.manifest(source, plan=plan)
        if mode in {'browser', 'visual'}:
            manifest['hostValidation'] = validate_on_host(manifest, self.root, plan or self.plan, self.output / 'host', self.context, 12)
        dest = self.output / 'result.json'
        execution = execute_binding(manifest, self.root, mode, plan or self.plan, dest, self.context, 12)
        self.assertEqual('PASS', execution['status'], execution)
        return json.loads(dest.read_text())

    def test_logout_uses_fresh_authorized_observer(self):
        result = self.run_binding('''module.exports={roles:{admin:async c=>{const r=await c.request({method:'POST',path:'/login'});c.equal(r.status,200);}},backend:{ONE:async c=>{
          await c.logout('admin',{method:'POST',path:'/logout'});
          c.equal((await c.afterLogout('admin',{path:'/private'})).status,401);
          await c.observe({path:'/private',actor:'admin'},r=>c.equal(r.status,200));
        }}};''')
        self.assertEqual('PASS', result['results'][0]['status'])
        self.assertEqual(2, self.server.serial)
        reads = [x for x in self.server.calls if x[1] == '/private']
        self.assertNotEqual(reads[0][2], reads[1][2])

    def test_case_isolation_has_no_shared_auth_state(self):
        self.own_server()
        source = '''module.exports={roles:{admin:async c=>{await c.request({path:'/login'});}},backend:{ONE:async c=>{await c.logout('admin',{path:'/logout'});c.equal((await c.afterLogout('admin',{path:'/private'})).status,401);},TWO:async c=>{c.equal((await c.http({path:'/private',actor:'admin'})).status,200);}}};'''
        self.plan['acceptanceObligations'].append(dict(self.plan['acceptanceObligations'][0], obligationId='TWO'))
        manifest = self.manifest(source, ['ONE', 'TWO'])
        dest = self.output / 'result.json'
        execute_binding(manifest, self.root, 'backend', self.plan, dest, self.context, 12)
        self.assertEqual(['PASS', 'PASS'], [r['status'] for r in json.loads(dest.read_text())['results']])
        self.assertEqual(2, len([call for call in self.server.calls if call[1] == '/login']))

    def test_context_is_authoritative_and_missing_context_is_framework(self):
        source = 'module.exports={backend:{ONE:async c=>{const r=await c.http({path:"/read"});c.equal(c.runtime.identity,"fixture-owned");c.equal(c.runtime.workspace,%s);c.equal(r.status,200);}}};' % json.dumps(str(self.root.resolve()))
        result = self.run_binding(source)
        self.assertEqual('PASS', result['results'][0]['status'])
        manifest = self.manifest(source)
        bad = ExecutionContext(Path('relative'), '', {})
        result = execute_binding(manifest, self.root, 'backend', self.plan, self.output / 'bad.json', bad, 12)
        self.assertEqual(('BLOCKED', 'FRAMEWORK'), (result['status'], result['failureOwner']))

    def test_side_effects_and_readback_are_automatically_serialized(self):
        self.plan['acceptanceObligations'][0].update(evidenceRequirements=['BACKEND_API','PERSISTENCE'], sideEffects=['saved state'])
        result = self.run_binding('''module.exports={backend:{ONE:async c=>{await c.action('next',{method:'POST',path:'/next'}, {readback:{request:{path:'/read'},expect:r=>c.equal(r.body.count,1)},sideEffects:[{request:{path:'/read'},expect:r=>c.equal(r.body.count,1)}]});}}};''')
        row = result['results'][0]
        self.assertEqual('PASS', row['status'])
        self.assertEqual(3, len(row['httpInteractions']))
        self.assertEqual(1, len(row['evidence']['sideEffects']))
        self.assertEqual(2, len(row['evidence']['readBack']))

    def test_missing_required_side_effect_cannot_pass(self):
        self.plan['acceptanceObligations'][0]['sideEffects'] = ['saved state']
        row = self.run_binding('module.exports={backend:{ONE:async c=>{c.equal((await c.http({path:"/read"})).status,200);}}};')['results'][0]
        self.assertEqual(('BLOCKED','ACCEPTANCE_ADAPTER'), (row['status'],row['failureOwner']))

    def test_read_only_needs_no_side_effect(self):
        row = self.run_binding('module.exports={backend:{ONE:async c=>{await c.observe({path:"/read"},r=>c.equal(r.body.count,0));}}};')['results'][0]
        self.assertEqual('PASS', row['status'])
        self.assertNotIn('sideEffects', row['evidence'])

    def test_delayed_served_control_waits_without_replaying_action(self):
        self.server.html = '''<html><body><div id="loading">Loading</div><script>
        setTimeout(()=>{document.body.innerHTML='<button id="save">Save</button>';document.querySelector('#save').onclick=e=>e.target.textContent='Saved';},400);
        </script></body></html>'''
        row = self.run_binding('''module.exports={backend:{ONE:async c=>{
          await c.observe({path:'/read'},r=>c.equal(r.status,200));
          await c.goto('/');await c.click({role:'button',name:'Save',control:{css:'#save'}});
          await c.expectText({css:'#save'},'Saved');
        }}};''')['results'][0]
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, len(row['actions']))

    def test_delayed_readback_is_not_a_binding_blocker(self):
        self.server.html = '<html><body><script>setTimeout(()=>{document.body.innerHTML="<label>Value<input value=ok></label><p id=ready>Ready</p>";},400)</script></body></html>'
        row = self.run_binding('''module.exports={backend:{ONE:async c=>{
          await c.observe({path:'/read'},r=>c.equal(r.status,200));
          await c.goto('/');await c.expectText({css:'#ready'},'Ready');
        }}};''')['results'][0]
        self.assertEqual('PASS', row['status'], row)

    def test_host_control_failure_is_framework_not_customer(self):
        class BrokenOwner:
            workspace = self.root
            identity = self.context.identity
            urls = dict(self.context.urls)
            def restart(owner, layer):
                raise RuntimeFailure('Injected owned-host failure', 'FRAMEWORK')
        self.context = ExecutionContext.from_runtime(BrokenOwner())
        row = self.run_binding('module.exports={backend:{ONE:async c=>{await c.restart("backend");}}};')['results'][0]
        self.assertEqual(('BLOCKED', 'FRAMEWORK'), (row['status'], row['failureOwner']))

    def test_missing_customer_api_after_valid_mapping_is_customer_failure(self):
        row = self.run_binding('module.exports={backend:{ONE:async c=>{await c.observe({path:"/missing-required-api"},r=>c.equal(r.status,200));}}};')['results'][0]
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))

    def test_nested_select_label_mismatch_stays_binding_owned(self):
        self.server.html = '<html><body><label>Category<select name="category"><option value="all">All</option></select></label></body></html>'
        row = self.run_binding('''module.exports={backend:{ONE:async c=>{
          await c.observe({path:'/read'},r=>c.equal(r.status,200));await c.goto('/');
          await c.select({label:'Category',control:{css:'select[name="category"]'}},'all');
        }}};''')['results'][0]
        self.assertEqual(('BLOCKED', 'ACCEPTANCE_ADAPTER'), (row['status'], row['failureOwner']))
        self.assertIn('exists', row['actualResult'])
        row = self.run_binding('''module.exports={backend:{ONE:async c=>{
          await c.observe({path:'/read'},r=>c.equal(r.status,200));await c.goto('/');
          await c.select({css:'select[name="category"]'},'all');
        }}};''')['results'][0]
        self.assertEqual('PASS', row['status'], row)

    def test_binding_block_does_not_cascade_to_independent_case(self):
        self.plan['acceptanceObligations'].append(dict(self.plan['acceptanceObligations'][0], obligationId='TWO'))
        source = '''module.exports={backend:{ONE:async c=>{throw new Error('ACCEPTANCE_BINDING: unsupported evidence capability');},TWO:async c=>{await c.observe({path:'/read'},r=>c.equal(r.status,200));}}};'''
        manifest = self.manifest(source, ['ONE', 'TWO'])
        dest = self.output / 'independent.json'
        execute_binding(manifest, self.root, 'backend', self.plan, dest, self.context, 12)
        rows = json.loads(dest.read_text())['results']
        self.assertEqual(['BLOCKED', 'PASS'], [r['status'] for r in rows])

    def test_customer_assertion_and_malformed_binding_have_distinct_owners(self):
        row = self.run_binding('module.exports={backend:{ONE:async c=>{c.equal((await c.http({path:"/read"})).body.count,99);}}};')['results'][0]
        self.assertEqual(('FAIL','CUSTOMER_CODE'), (row['status'],row['failureOwner']))
        row = self.run_binding('module.exports={backend:{ONE:async c=>{await c.http({path:"https://wrong.invalid"});}}};')['results'][0]
        self.assertEqual(('BLOCKED','ACCEPTANCE_ADAPTER'), (row['status'],row['failureOwner']))

    def test_state_advancement_executes_each_action_once(self):
        row = self.run_binding('''module.exports={backend:{ONE:async c=>{await c.action('A',{path:'/next'});await c.observe({path:'/read'},r=>c.equal(r.body.count,1));c.check(c.completed('A'));await c.action('B',{path:'/next'});await c.observe({path:'/read'},r=>c.equal(r.body.count,2));}}};''')['results'][0]
        self.assertEqual('PASS',row['status'])
        self.assertEqual(2, self.server.count)

    def test_duplicate_transition_is_blocked_before_replay(self):
        row = self.run_binding('module.exports={backend:{ONE:async c=>{await c.action("A",{path:"/next"});await c.action("A",{path:"/next"});}}};')['results'][0]
        self.assertEqual(('BLOCKED','ACCEPTANCE_ADAPTER'),(row['status'],row['failureOwner']))
        self.assertEqual(1,self.server.count)

    def test_restart_delegates_to_owned_context_and_refreshes_urls(self):
        class LiveOwner:
            workspace = self.root
            identity = self.context.identity
            urls = dict(self.context.urls)
            calls = []
            def restart(owner, layer):
                owner.calls.append(layer)
                owner.urls['backend'] = owner.urls['backend'].replace('127.0.0.1', 'localhost')
                return {'status':'PASS','urls':owner.urls}
        owner = LiveOwner()
        self.context = ExecutionContext.from_runtime(owner)
        row = self.run_binding('module.exports={backend:{ONE:async c=>{await c.restart("backend");c.equal((await c.http({path:"/read"})).status,200);c.check(c.runtime.urls.backend.includes("localhost"));}}};')['results'][0]
        self.assertEqual('PASS',row['status'])
        self.assertEqual(['backend'],owner.calls)

    def test_browser_missing_control_is_customer_failure(self):
        self.server.html = '<html><body>No save control</body></html>'
        self.plan['acceptanceObligations'][0]['evidenceRequirements']=['BROWSER']
        row = self.run_binding('''const b={css:'#right',control:{role:'button',name:'Save'}};module.exports={validate:{page:async c=>{await c.goto('/');await c.validateControl(b);}},browser:{ONE:async c=>{await c.goto('/');await c.click(b);}}};''', 'browser')['results'][0]
        self.assertEqual(('FAIL','CUSTOMER_CODE'),(row['status'],row['failureOwner']))
        self.assertTrue(Path(row['screenshotRefs'][0]).is_file())

    def test_browser_wrong_binding_is_adapter_blocked_on_host(self):
        manifest = self.manifest('''module.exports={validate:{page:async c=>{await c.goto('/');await c.validateControl({css:'#wrong',control:{role:'button',name:'Save'}});}}};''')
        result=validate_on_host(manifest,self.root,self.plan,self.output,self.context,12)
        self.assertEqual(('BLOCKED','BROWSER_ADAPTER'),(result['status'],result['failureOwner']))
        self.assertIn('exists',result['actualResult'])

    def test_native_freeze_retains_readiness_blocker_without_suppressing_independent_cases(self):
        self.own_server()
        customer = self.root / 'customer'
        customer.mkdir()
        self.context.runtime.workspace = customer
        self.context = ExecutionContext.from_runtime(self.context.runtime)
        self.module = self.root / 'bindings' / 'bindings.cjs'
        self.module.parent.mkdir()
        for oid in ['GOOD', 'BAD']:
            self.plan['acceptanceObligations'].append({'obligationId': oid, 'criticality': 'REQUIRED',
                'evidenceRequirements': ['BROWSER'], 'observableBehavior': {'behavior': 'PROPERTY'}})
        self.manifest('''const wrong={css:'#wrong',control:{role:'button',name:'Save'}};
          module.exports={backend:{ONE:async c=>{await c.observe({path:'/read'},r=>c.equal(r.body.count,0));}},
          browser:{GOOD:async c=>{await c.goto('/');c.equal(await c.text({css:'#right'}),'Save');},
            BAD:async c=>{await c.goto('/');await c.click(wrong);}},
          validate:{wrong:async c=>{await c.goto('/');await c.validateControl(wrong);}},
          visual:{page:async c=>{await c.goto('/');}},reset:async c=>{},cleanState:async c=>{}};''')
        receipt = freeze_bindings(self.module, self.plan, self.output, self.context, 12)
        self.assertEqual('PASS', receipt['status'])
        self.assertEqual('BLOCKED', receipt['readinessStatus'])
        self.assertEqual('BROWSER_ADAPTER', receipt['readinessFindings'][0]['failureOwner'])
        for mode, name in [('backend', 'api.json'), ('browser', 'browser.json'), ('visual', 'visual.json')]:
            manifest = json.loads((self.module.parent / name).read_text())
            path = self.output / mode / 'result.json'
            execution = execute_binding(manifest, self.module.parent, mode, self.plan, path, self.context, 12)
            self.assertEqual('PASS', execution['status'], execution)
            result = json.loads(path.read_text())
            if mode == 'backend':
                self.assertEqual('PASS', result['results'][0]['status'])
            elif mode == 'browser':
                rows = {r['obligationId']: r for r in result['results']}
                self.assertEqual('PASS', rows['GOOD']['status'])
                self.assertEqual(('BLOCKED', 'BROWSER_ADAPTER'), (rows['BAD']['status'], rows['BAD']['failureOwner']))
                self.assertTrue(rows['GOOD']['screenshotRefs'])
            else:
                self.assertEqual('PASS', evaluate_visual_evidence(result)['status'])
                self.assertEqual(3, len({page['viewport']['name'] for page in result['pages']}))

    def test_host_validation_does_not_require_generated_browser_harness(self):
        manifest = self.manifest('''module.exports={validate:{page:async c=>{await c.goto('/');await c.validateControl({role:'button',name:'Save'});}}};''')
        with patch.dict('os.environ', {'AUTHORING_BROWSER_UNAVAILABLE':'1','NODE_PATH':'/nonexistent/authoring-sandbox'}):
            result = validate_on_host(manifest,self.root,self.plan,self.output,self.context,12)
        self.assertEqual('PASS',result['status'])
        self.assertTrue(result['screenshotRefs'])
        self.assertEqual(file_hash(self.module),result['bindingSha256'])

    def test_frozen_binding_mutation_blocks_before_http(self):
        manifest=self.manifest('module.exports={};')
        self.module.write_text('module.exports={changed:true};')
        result=execute_binding(manifest,self.root,'backend',self.plan,self.output/'x.json',self.context,12)
        self.assertEqual(('BLOCKED','ACCEPTANCE_ADAPTER'),(result['status'],result['failureOwner']))
        self.assertFalse(self.server.calls)

    def test_no_generated_result_or_browser_process_capabilities(self):
        row=self.run_binding('module.exports={backend:{ONE:async c=>{await c.http({path:"/read"});c.equal(typeof require,"undefined");c.equal(typeof process,"undefined");c.equal(c.browser,undefined);c.equal(c.serialize,undefined);}}};')['results'][0]
        self.assertEqual('PASS',row['status'])

    def test_declared_readback_without_assertion_is_blocked(self):
        row=self.run_binding('module.exports={backend:{ONE:async c=>{await c.observe({path:"/read"},r=>{});}}};')['results'][0]
        self.assertEqual(('BLOCKED','ACCEPTANCE_ADAPTER'),(row['status'],row['failureOwner']))

    def test_missing_callback_does_not_suppress_an_available_api_callback(self):
        self.plan['acceptanceObligations'].append(dict(self.plan['acceptanceObligations'][0], obligationId='TWO'))
        manifest = self.manifest('module.exports={backend:{ONE:async c=>{await c.observe({path:"/read"},r=>c.equal(r.body.count,0));}}};', ['ONE', 'TWO'])
        path = self.output / 'result.json'
        execution = execute_binding(manifest, self.root, 'backend', self.plan, path, self.context, 12)
        self.assertEqual('PASS', execution['status'])
        rows = json.loads(path.read_text())['results']
        self.assertEqual(['PASS', 'BLOCKED'], [r['status'] for r in rows])
        self.assertEqual('ACCEPTANCE_ADAPTER', rows[1]['failureOwner'])

    def test_generated_module_globals_are_fresh_for_every_case(self):
        self.own_server()
        self.plan['acceptanceObligations'].append(dict(self.plan['acceptanceObligations'][0],obligationId='TWO'))
        manifest=self.manifest('let n=0;async function one(c){await c.http({path:"/read"});c.equal(n++,0);}module.exports={backend:{ONE:one,TWO:one}};', ['ONE','TWO'])
        dest=self.output/'result.json'
        execute_binding(manifest,self.root,'backend',self.plan,dest,self.context,12)
        self.assertEqual(['PASS','PASS'],[r['status'] for r in json.loads(dest.read_text())['results']])

    def test_malformed_selector_blocks_and_explicit_fallback_is_exact(self):
        manifest=self.manifest('module.exports={validate:{x:async c=>{await c.goto("/");await c.validateControl({css:"["});}}};')
        result=validate_on_host(manifest,self.root,self.plan,self.output,self.context,12)
        self.assertEqual(('BLOCKED','BROWSER_ADAPTER'),(result['status'],result['failureOwner']))
        manifest=self.manifest('module.exports={validate:{x:async c=>{await c.goto("/");await c.validateControl({css:"#missing",fallback:[{role:"button",name:"Save"}]});}}};')
        result=validate_on_host(manifest,self.root,self.plan,self.output,self.context,12)
        self.assertEqual('PASS',result['status'])

    def test_missing_host_validation_blocks_browser_before_execution(self):
        manifest=self.manifest('module.exports={browser:{ONE:async c=>{await c.goto("/");}}};')
        result=execute_binding(manifest,self.root,'browser',self.plan,self.output/'x.json',self.context,12)
        self.assertEqual(('BLOCKED','BROWSER_ADAPTER'),(result['status'],result['failureOwner']))
        self.assertFalse(self.server.calls)

    def test_browser_console_failure_is_customer_not_adapter(self):
        self.server.html='<html><body><button>Save</button><script>console.error("customer crash")</script></body></html>'
        self.plan['acceptanceObligations'][0]['evidenceRequirements']=['BROWSER']
        row=self.run_binding('module.exports={validate:{x:async c=>{await c.goto("/");}},browser:{ONE:async c=>{await c.goto("/");await c.click({role:"button",name:"Save"});c.equal(await c.text({role:"button",name:"Save"}),"Save");}}};','browser')['results'][0]
        self.assertEqual(('FAIL','CUSTOMER_CODE'),(row['status'],row['failureOwner']))

    def test_owned_restart_enforces_identity_and_probes_reacquired_urls(self):
        runtime=OwnedAcceptanceRuntime(self.root,self.output,{'backendService':'api','frontendService':'web','backendPort':8080,'frontendPort':8081},2)
        runtime.created=True
        runtime.urls=dict(self.context.urls)
        commands=[]
        def command(args):
            commands.append(args)
            if 'inspect' in args:
                labels = {'blackbox.acceptance.identity': runtime.identity}
                return {'stdout': json.dumps(labels if '--format' in args else [{'Config': {'Labels': labels}, 'State': {'Running': True}}])}
            if 'ps' in args: return {'stdout':'owned-id'}
            if 'port' in args: return {'stdout':'127.0.0.1:%s' % self.server.server_port}
            return {'stdout':'','status':'PASS'}
        with patch.object(runtime,'command',side_effect=command):
            receipt=runtime.restart('backend')
        self.assertEqual('PASS',receipt['status'])
        self.assertEqual(1,len([c for c in commands if 'restart' in c]))
        self.assertEqual(2,len(self.server.calls))
        self.assertTrue(all(c[:2]==['docker','compose'] or c[1]=='inspect' for c in commands))
        with patch.object(runtime,'command',return_value={'stdout':'bad-owner'}):
            with self.assertRaises(Exception): runtime.restart('backend')

    def native_reset_fixture(self, script=None):
        config = {'backendService': 'api', 'frontendService': 'web', 'backendPort': 8080,
                  'frontendPort': 8081, 'backendHealthPath': '/read', 'frontendHealthPath': '/'}
        runtime = OwnedAcceptanceRuntime(self.root, self.output, config, 2)
        runtime.created = True
        runtime.urls = dict(self.context.urls)
        (self.root / 'target').mkdir()
        self.server.readiness_marker = self.root / 'target/ready-at'
        (self.root / 'reset.py').write_text(script or '''from pathlib import Path
import time
p = Path('target/reset-count')
p.write_text(str(int(p.read_text()) + 1 if p.exists() else 1))
Path('target/ready-at').write_text(str(time.time() + 0.6))
''')
        commands = []
        def command(args):
            commands.append(args)
            if 'ps' in args:
                return {'status': 'PASS', 'stdout': 'owned-id'}
            if 'inspect' in args:
                labels = {'blackbox.acceptance.identity': runtime.identity}
                return {'status': 'PASS', 'stdout': json.dumps(labels if '--format' in args else [{'Config': {'Labels': labels}, 'State': {'Running': True}}])}
            if 'port' in args:
                return {'status': 'PASS', 'stdout': '127.0.0.1:%d' % self.server.server_port}
            raise AssertionError('Unexpected orchestration: ' + repr(args))
        mocked = patch.object(runtime, 'command', side_effect=command)
        mocked.start()
        self.addCleanup(mocked.stop)
        self.context = ExecutionContext.from_runtime(runtime)
        self.context.evidence_receipts['bootstrap'] = {'status': 'PASS'}
        source = ('module.exports={reset:async c=>{await c.resetCommand(' +
                  json.dumps([sys.executable, 'reset.py']) + ');},cleanState:async c=>{' +
                  'await c.observe({path:"/read"},r=>c.equal(r.body.count,0));}};')
        return runtime, commands, source

    def test_native_reset_waits_for_real_readiness_and_invalidates_prior_receipts(self):
        runtime, commands, source = self.native_reset_fixture()
        scope = runtime.evidence_scope_id
        result = self.run_binding(source, 'reset')
        self.assertEqual('PASS', result['status'], result)
        self.assertNotEqual(scope, runtime.evidence_scope_id)
        self.assertNotIn('bootstrap', self.context.evidence_receipts)
        self.assertEqual('1', (self.root / 'target/reset-count').read_text())
        self.assertEqual(2, len([c for c in commands if 'port' in c]))
        self.assertTrue(result['httpInteractions'])

    def test_native_reset_reacquires_changed_endpoint_before_clean_state(self):
        runtime, commands, source = self.native_reset_fixture('pass\n')
        runtime.urls = {'backend': 'http://127.0.0.1:1', 'frontend': 'http://127.0.0.1:1'}
        result = self.run_binding(source, 'reset')
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual('http://127.0.0.1:%d' % self.server.server_port, self.context.urls['backend'])

    def test_failed_native_reset_is_not_retried_or_ready(self):
        runtime, commands, source = self.native_reset_fixture('raise SystemExit(1)\n')
        scope = runtime.evidence_scope_id
        result = self.run_binding(source, 'reset')
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (result['status'], result['failureOwner']))
        self.assertNotEqual(scope, runtime.evidence_scope_id)
        self.assertFalse(commands)
        self.assertFalse(self.server.calls)

    def test_native_reset_rejects_foreign_container_without_readiness_or_acceptance(self):
        runtime, commands, source = self.native_reset_fixture('pass\n')
        def command(args):
            if 'ps' in args:
                return {'status': 'PASS', 'stdout': 'foreign-id'}
            return {'status': 'PASS', 'stdout': json.dumps({'blackbox.acceptance.identity': 'foreign'})}
        with patch.object(runtime, 'command', side_effect=command):
            result = self.run_binding(source, 'reset')
        self.assertEqual(('BLOCKED', 'FRAMEWORK'), (result['status'], result['failureOwner']))
        self.assertFalse(self.server.calls)

    def test_native_reset_unavailable_readiness_does_not_prove_customer_failure(self):
        runtime, commands, source = self.native_reset_fixture('pass\n')
        with patch.object(runtime, 'probe', side_effect=RuntimeFailure('Readiness unavailable')):
            result = self.run_binding(source, 'reset')
        self.assertEqual(('BLOCKED', 'ENVIRONMENT'), (result['status'], result['failureOwner']))
        self.assertFalse(self.server.calls)

    def test_bootstrap_uses_same_observer_and_native_serializer(self):
        result=self.run_binding('module.exports={bootstrap:async c=>{await c.observe({path:"/read"},r=>c.equal(r.body.count,0));}};','bootstrap')
        self.assertEqual('PASS',result['status'])
        self.assertEqual(1,len(result['httpInteractions']))
        self.assertTrue(result['evidence']['readBack'])

    def test_visual_scrolling_is_not_clipping_and_real_clipping_fails(self):
        self.own_server()
        source='module.exports={validate:{x:async c=>{await c.goto("/");}},visual:{x:async c=>{await c.goto("/");}}};'
        self.server.html='<html><body><div style="height:1200px">Scrollable content</div><button>Save</button></body></html>'
        result=self.run_binding(source,'visual')
        self.assertEqual('PASS',evaluate_visual_evidence(result)['status'])
        self.assertEqual(3,len({p['viewport']['name'] for p in result['pages']}))
        self.server.html='<html><body><div style="width:20px;overflow:hidden"><button style="width:200px">Save</button></div></body></html>'
        result=self.run_binding(source,'visual')
        evaluated=evaluate_visual_evidence(result)
        self.assertEqual('FAIL',evaluated['status'])
        self.assertIn('CRITICAL_ELEMENT_CLIPPED',{f['code'] for f in evaluated['findings']})

    def test_visual_real_broken_image_is_not_a_synthetic_pass(self):
        self.server.html='<html><body><img alt="Required illustration" src="/absent.png"></body></html>'
        result=self.run_binding('module.exports={validate:{x:async c=>{await c.goto("/");}},visual:{x:async c=>{await c.goto("/");}}};','visual')
        evaluated=evaluate_visual_evidence(result)
        self.assertEqual('FAIL',evaluated['status'])
        self.assertIn('REQUIRED_IMAGE_NOT_LOADED',{f['code'] for f in evaluated['findings']})

    def test_visual_native_modal_does_not_overlap_inert_background(self):
        self.own_server()
        self.server.html='''<html><body><button style="position:fixed;inset:0">Background action</button>
          <dialog><form><label>Name<input value="Sample"></label><button>Save</button></form></dialog>
          <script>document.querySelector('dialog').showModal()</script></body></html>'''
        result=self.run_binding('module.exports={validate:{x:async c=>{await c.goto("/");}},visual:{x:async c=>{await c.goto("/");}}};','visual')
        evaluated=evaluate_visual_evidence(result)
        self.assertEqual('PASS', evaluated['status'], evaluated['findings'])
        elements=[e for p in result['pages'] for e in p.get('elements', [])]
        self.assertTrue(any(e['name']=='Save' for e in elements))
        self.assertFalse(any(e['name']=='Background action' for e in elements))

    def test_visual_active_modal_controls_still_detect_real_overlap(self):
        self.own_server()
        self.server.html='''<html><body><dialog style="width:250px;height:160px">
          <button style="position:absolute;left:20px;top:20px;width:120px;height:50px">Save</button>
          <button style="position:absolute;left:30px;top:30px;width:120px;height:50px">Cancel</button>
          </dialog><script>document.querySelector('dialog').showModal()</script></body></html>'''
        result=self.run_binding('module.exports={validate:{x:async c=>{await c.goto("/");}},visual:{x:async c=>{await c.goto("/");}}};','visual')
        evaluated=evaluate_visual_evidence(result)
        self.assertEqual('FAIL', evaluated['status'])
        self.assertIn('CRITICAL_ELEMENT_OVERLAP', {f['code'] for f in evaluated['findings']})

    def test_visual_modal_stack_uses_browser_top_layer_not_dom_order(self):
        self.own_server()
        self.server.html='''<html><body><button style="position:fixed;inset:0">Background</button>
          <dialog id="first"><button>Active action</button></dialog>
          <dialog id="second"><button>Inactive action</button></dialog>
          <script>second.showModal();first.showModal()</script></body></html>'''
        result=self.run_binding('module.exports={validate:{x:async c=>{await c.goto("/");}},visual:{x:async c=>{await c.goto("/");}}};','visual')
        evaluated=evaluate_visual_evidence(result)
        self.assertEqual('PASS', evaluated['status'], evaluated['findings'])
        names={e['name'] for p in result['pages'] for e in p.get('elements', [])}
        self.assertEqual({'Active action'}, names)

    def test_visual_explicit_inert_region_is_not_an_active_overlap(self):
        self.own_server()
        self.server.html='''<html><body><div inert><button style="position:fixed;inset:0">Inactive action</button></div>
          <button style="position:fixed;top:40px;left:40px">Active action</button></body></html>'''
        result=self.run_binding('module.exports={validate:{x:async c=>{await c.goto("/");}},visual:{x:async c=>{await c.goto("/");}}};','visual')
        evaluated=evaluate_visual_evidence(result)
        self.assertEqual('PASS', evaluated['status'], evaluated['findings'])
        self.assertEqual({'Active action'}, {e['name'] for p in result['pages'] for e in p.get('elements', [])})

    def test_visual_native_modal_escapes_ancestor_inertness(self):
        self.own_server()
        self.server.html='''<html><body><div inert><button>Inactive background</button>
          <dialog><button>Active action</button><span inert><button>Inactive child</button></span></dialog>
          </div><script>document.querySelector('dialog').showModal()</script></body></html>'''
        result=self.run_binding('module.exports={validate:{x:async c=>{await c.goto("/");}},visual:{x:async c=>{await c.goto("/");}}};','visual')
        evaluated=evaluate_visual_evidence(result)
        self.assertEqual('PASS', evaluated['status'], evaluated['findings'])
        self.assertEqual({'Active action'}, {e['name'] for p in result['pages'] for e in p.get('elements', [])})

    def test_visual_subpixel_viewport_rounding_is_not_unusable_clipping(self):
        self.own_server()
        self.server.html='<html><body><button style="position:fixed;bottom:-0.25px;height:44px">Save</button></body></html>'
        result=self.run_binding('module.exports={validate:{x:async c=>{await c.goto("/");}},visual:{x:async c=>{await c.goto("/");}}};','visual')
        evaluated=evaluate_visual_evidence(result)
        self.assertEqual('PASS', evaluated['status'], evaluated['findings'])

    def test_returned_self_report_does_not_replace_native_evidence(self):
        row=self.run_binding('module.exports={backend:{ONE:async c=>{return {status:"PASS",httpInteractions:[{}]};}}};')['results'][0]
        self.assertEqual(('BLOCKED','ACCEPTANCE_ADAPTER'),(row['status'],row['failureOwner']))
        self.assertEqual([],row['httpInteractions'])

    def test_host_timeout_is_bounded_environment_blocker(self):
        manifest=self.manifest('module.exports={validate:{x:async c=>{await c.goto("/");await new Promise(()=>{});}}};')
        result=validate_on_host(manifest,self.root,self.plan,self.output,self.context,2)
        self.assertEqual(('BLOCKED','ENVIRONMENT'),(result['status'],result['failureOwner']))

    def test_recorded_request_cannot_be_rewritten_by_later_payload_mutation(self):
        row=self.run_binding('module.exports={backend:{ONE:async c=>{const body={name:"original"};const r=await c.http({method:"POST",path:"/next",body});body.name="later";c.equal(r.status,200);await c.observe({path:"/read"},r=>{c.equal(r.body.count,1);r.body.count=999;});}}};')['results'][0]
        self.assertEqual('PASS',row['status'])
        self.assertEqual('original',row['httpInteractions'][0]['requestBody']['name'])
        self.assertEqual(1,row['evidence']['readBack'][0]['response']['body']['count'])

    def test_missing_host_library_is_environment_and_pure_check_needs_no_browser(self):
        shim=self.root/'missing-playwright.cjs'
        shim.write_text("const Module=require('node:module');const load=Module._load;Module._load=function(id,...args){if(id==='playwright')throw Error('fixture host dependency absent');return load.call(this,id,...args);};")
        manifest=self.manifest('module.exports={backend:{ONE:async c=>{await c.http({path:"/read"});}},browser:{},reset:()=>{},cleanState:()=>{},visual:{x:()=>{}},validate:{x:()=>{}}};')
        for mode in ['inspect','backend']:
            request={'module':str(self.module),'mode':mode,'plan':self.plan,'covered':['ONE'],'output':str(self.output),'context':self.context.values(),'timeout':1000}
            # Direct harness acknowledges the host lifecycle message, as the real
            # ExecutionContext does; inspect remains a single-frame pure check.
            reply={'value':{'context':dict(self.context.values(),acceptanceStarted=True),'receipt':{'status':'PASS'}}}
            frames=json.dumps(request)+'\n'+(json.dumps(reply)+'\n' if mode=='backend' else '')
            result=subprocess.run(['node','--require',str(shim),str(RUNNER)],input=frames,text=True,capture_output=True,timeout=5)
            self.assertEqual(0,result.returncode,result.stderr)
            messages=[json.loads(line) for line in result.stdout.splitlines()]
            self.assertEqual(['control','result'] if mode=='backend' else ['result'],[m['type'] for m in messages])
            if mode=='backend':
                self.assertEqual('caseBoundary',messages[0]['operation'])
            payload=messages[-1]['value']
            if mode=='inspect':
                self.assertEqual('PASS',payload['status'])
                self.assertFalse(payload['browserLaunched'])
            else:
                self.assertEqual(('BLOCKED','ENVIRONMENT'),(payload['results'][0]['status'],payload['results'][0]['failureOwner']))

    def test_visual_customer_collection_failure_has_consistent_native_counts(self):
        manifest=self.manifest('module.exports={validate:{x:async c=>{await c.goto("/");}},visual:{x:async c=>{await c.goto("/");c.check(false,"Required visible state is wrong");}}};')
        manifest['hostValidation']=validate_on_host(manifest,self.root,self.plan,self.output/'host',self.context,12)
        write_json(self.root/'visual.json',manifest)
        write_json(self.root/'plan.json',self.plan)
        result=run_visual_qa(self.root/'visual.json',self.output/'visual',plan_path=self.root/'plan.json',runtime_context=self.context,timeout_seconds=12)
        self.assertEqual('FAIL',result['status'])
        self.assertGreater(result['summary']['criticalFindings'],0)


class BindingRevalidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.customer,self.context,self.framework=create_fixture(self.root)

    def test_real_repair_uses_same_binding_runtime_and_preserves_oracle(self):
        migrate(self.customer,self.context,self.root/'host')
        revalidator=validation.RealAcceptanceRevalidator(self.context,self.framework,LocalRuntime)
        frozen=dict(revalidator.protected)
        initial=revalidator(self.customer,self.root/'initial')
        self.assertEqual('FAIL',initial['status'],initial.get('failureOwner'))
        provider=FixtureRepair([fix])
        with patch.object(validation,'OwnedAcceptanceRuntime',LocalRuntime):
            result=repair.run_bounded_repair(self.customer,initial['findings'],self.root/'repair',customer_root=self.root,provider=provider,framework_root=self.framework,revalidation_context=self.context,initial_validation_result=initial)
        self.assertEqual('PASS',result['status'],result.get('finalRemainingFindings'))
        final=result['rounds'][0]['revalidation']
        for key in ['build','runtime','stage3','stage4','stage5','runtimeCleanup']:
            self.assertEqual('PASS',final[key]['status'],key)
        self.assertEqual(MODEL,initial['stage3']['adapterExecution']['runtime'])
        self.assertEqual(MODEL,final['stage3']['adapterExecution']['runtime'])
        self.assertEqual(frozen,validation.fingerprints(revalidator.protected_paths))
        self.assertEqual(1,len(provider.calls))

    def test_native_reset_failure_routes_to_real_repair_and_gates_browser_visual(self):
        fix(self.customer)
        (self.customer/'reset-native.sh').write_text('exit 1\n')
        source=(FIXTURES/'counter-bindings.cjs').read_text().replace("reset: async c => {", "reset: async c => { await c.resetCommand(['sh','reset-native.sh']);")
        migrate(self.customer,self.context,self.root/'host',source)
        revalidator=validation.RealAcceptanceRevalidator(self.context,self.framework,LocalRuntime)
        with patch.object(validation.browser,'execute_adapter',wraps=validation.browser.execute_adapter) as browser, patch.object(validation.visual,'run_visual_qa',wraps=validation.visual.run_visual_qa) as visual:
            initial=revalidator(self.customer,self.root/'initial')
        self.assertEqual('FAIL',initial['status'])
        self.assertEqual({'CUSTOMER_CODE'},{f['failureOwner'] for f in initial['findings']})
        browser.assert_not_called()
        visual.assert_called_once()
        self.assertEqual('PASS', initial['stage5']['status'])
        self.assertNotEqual(initial['runtime']['identity'], initial['visualRuntime']['identity'])
        def fix_reset(customer):
            (customer/'reset-native.sh').write_text('test "$CUSTOMER_WORKSPACE" = "$PWD" || exit 1\nexit 0\n')
        provider=FixtureRepair([fix_reset])
        with patch.object(validation,'OwnedAcceptanceRuntime',LocalRuntime):
            result=repair.run_bounded_repair(self.customer,initial['findings'],self.root/'repair',customer_root=self.root,provider=provider,framework_root=self.framework,revalidation_context=self.context,initial_validation_result=initial)
        self.assertEqual('PASS',result['status'],result.get('finalRemainingFindings'))
        self.assertEqual(1,len(provider.calls))


if __name__ == '__main__':
    unittest.main()
