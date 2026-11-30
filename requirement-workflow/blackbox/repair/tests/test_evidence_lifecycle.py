"""Instance freshness contracts plus real HTTP deployment replacement observations."""
import json
import subprocess
import threading
import unittest
from http.server import HTTPServer
from unittest.mock import patch

import test_binding_runtime as fixture
from acceptance_runtime import OwnedAcceptanceRuntime, RuntimeFailure
from adapter_runtime import ExecutionContext, RUNNER


class ResolverLifecycleTests(unittest.TestCase):
    def run_js(self, body):
        script = '''const assert=require('node:assert/strict');
        const {EvidenceResolver}=require(process.argv[1]);
        let scope='A',calls=0,available=true,producerScope;
        const failures=new Map();
        const contract={capabilities:{c:{producer:'OBSERVE',semantic:'state'}},consumers:{one:{need:{semantic:'state',anyOf:['c']}}}};
        const create=()=>new EvidenceResolver({contract,consumer:'one',identity:()=>scope,scope:()=>scope,completed:()=>true,failures,
          producers:{OBSERVE:async()=>{calls++;return {available,value:{instance:scope,nested:{value:42}},evidenceScopeId:producerScope||scope,provenance:{observed:scope}};}}});
        (async()=>{''' + body + '''})().catch(e=>{console.error(e);process.exitCode=1;});'''
        result = subprocess.run(['node', '-e', script, str(RUNNER.with_name('evidence_resolver.cjs'))], capture_output=True, text=True, timeout=10)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_replacement_rejects_retained_nested_handle_and_rematerializes(self):
        self.run_js("""const r=create(),a=await r.require('need'),nested=a.value.nested;
        scope='B';assert.throws(()=>a.value,/Stale runtime/);assert.throws(()=>nested.value,/Stale runtime/);
        const b=await r.require('need');assert.equal(b.value.instance,'B');assert.equal(calls,2);
        assert.equal(r.receipts[0].evidenceScopeId,'A');assert.equal(r.receipts[1].evidenceScopeId,'B');""")

    def test_same_runtime_handle_reuse_does_not_reproduce(self):
        self.run_js("const h=await create().require('need');assert.equal(h.value.instance,'A');assert.equal(h.value.instance,'A');assert.equal(calls,1);assert.ok(Object.isFrozen(h));")

    def test_instance_mismatch_is_blocked(self):
        self.run_js("scope='B';producerScope='A';await assert.rejects(create().require('need'),e=>e.evidenceFailure.classification==='PRIMARY');")

    def test_current_producer_absence_never_falls_back_to_old_handle(self):
        self.run_js("const r=create(),old=await r.require('need');scope='B';available=false;await assert.rejects(r.require('need'),/unavailable/);assert.throws(()=>old.value,/Stale runtime/);")

    def test_shared_current_instance_absence_is_primary_then_cascade(self):
        self.run_js("""available=false;for(const expected of ['PRIMARY','CASCADE'])await assert.rejects(create().require('need'),e=>e.evidenceFailure.classification===expected);
        assert.equal(failures.size,1);scope='B';await assert.rejects(create().require('need'),e=>e.evidenceFailure.classification==='PRIMARY');assert.equal(failures.size,2);""")

    def test_scope_change_during_production_is_not_relabelled(self):
        self.run_js("const r=create();r.producers.OBSERVE=async()=>{scope='B';return {available:true,value:1,evidenceScopeId:'A',provenance:{}}};await assert.rejects(r.require('need'),/unavailable/);")


class LocalDeployment(OwnedAcceptanceRuntime):
    """Real independent HTTP servers; Docker ownership separately needs live proof."""
    def start(self):
        self.invalidate_evidence(initial=True)
        self.server = HTTPServer(('127.0.0.1', 0), fixture.BindingHandler)
        self.server.count, self.server.serial = 0, 0
        self.server.valid, self.server.calls = set(), []
        self.server.html = '<html><body>Replacement fixture</body></html>'
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        url = 'http://127.0.0.1:%d' % self.server.server_port
        self.urls = {'backend': url, 'frontend': url}
        self.created = True
        self.evidence.update(status='PASS', urls=dict(self.urls))
        return self.evidence

    def cleanup(self):
        self.invalidate_evidence()
        if self.created:
            self.server.shutdown()
            self.thread.join(timeout=3)
            self.server.server_close()
            self.created = False
        return {'status': 'PASS', 'identity': self.identity}


class HostLifecycleTests(unittest.TestCase):
    setUp = fixture.BindingRuntimeTests.setUp
    manifest = fixture.BindingRuntimeTests.manifest
    run_binding = fixture.BindingRuntimeTests.run_binding

    def owned(self):
        runtime = LocalDeployment(self.root, self.output, {})
        runtime.start()
        self.addCleanup(runtime.cleanup)
        self.context = ExecutionContext.from_runtime(runtime)
        return runtime

    def source(self, body):
        return '''module.exports={evidence:{capabilities:{seed:{producer:'LIFECYCLE',operation:'bootstrap',semantic:'initial'},deployment:{producer:'LIFECYCLE',operation:'replaceRuntime',semantic:'deployment'}},
        consumers:{ONE:{seed:{semantic:'initial',anyOf:['seed']},deployment:{semantic:'deployment',anyOf:['deployment']}}}},
        bootstrap:async c=>{await c.observe({path:'/read'},r=>c.equal(r.body.count,0));},
        backend:{ONE:async c=>{''' + body + '}}};'

    def test_real_http_a_then_b_bootstrap_reads_new_deployment_and_reuses_b_receipt(self):
        runtime = self.owned()
        first_server, first_identity = runtime.server, runtime.identity
        source = self.source('''const a=await c.evidence.require('seed');const initial=a.evidenceScopeId;
        await c.action('mutate',{method:'POST',path:'/next'});
        await c.replaceRuntime();
        let stale=false;try{a.value;}catch(e){stale=true;}c.check(stale);
        const deployment=await c.evidence.require('deployment');c.equal(deployment.value.status,'PASS');
        const b=await c.evidence.require('seed');c.check(b.evidenceScopeId!==initial);
        c.equal(b.value.httpInteractions[0].responseBody.count,0);
        const again=await c.evidence.require('seed');c.equal(again.value,b.value);
        await c.observe({path:'/read'},r=>c.equal(r.body.count,0));''')
        data = self.run_binding(source)
        self.assertEqual('PASS', data['results'][0]['status'], data)
        self.assertNotEqual(first_identity, runtime.identity)
        self.assertEqual(1, first_server.count)
        self.assertEqual(0, runtime.server.count)
        self.assertEqual(2, len([c for c in runtime.server.calls if c[1] == '/read']))

    def test_lifecycle_receipt_from_other_scope_is_rejected(self):
        runtime = self.owned()
        self.context.binding_identity = {'binding': 'frozen'}
        self.context.evidence_receipts['bootstrap'] = dict(status='PASS', runtimeIdentity=runtime.identity,
            bindingIdentity=self.context.binding_identity, evidenceScopeId='old')
        receipt = self.context.evidence({'producer': 'LIFECYCLE', 'operation': 'bootstrap'})
        self.assertFalse(receipt['available'])
        self.assertIn('stale runtime', receipt['reason'])

    def test_business_access_after_replacement_closes_its_bootstrap_window(self):
        runtime = self.owned()
        source = self.source("await c.replaceRuntime();await c.action('change',{method:'POST',path:'/next'});await c.evidence.require('seed');")
        row = self.run_binding(source)['results'][0]
        self.assertEqual('BLOCKED', row['status'], row)
        self.assertEqual('ACCEPTANCE_ADAPTER', row['failureOwner'])
        self.assertEqual(1, runtime.server.count)
        self.assertFalse(any(call[1] == '/read' for call in runtime.server.calls))

    def test_restart_rotates_scope_even_if_command_fails_and_does_not_reopen_bootstrap(self):
        runtime = self.owned()
        scope = runtime.evidence_scope_id
        runtime.config = {'backendService': 'backend'}
        def command(args, **kwargs):
            if args[:2] == ['docker', 'inspect']:
                return {'stdout': json.dumps({'blackbox.acceptance.identity': runtime.identity})}
            if 'restart' in args:
                raise RuntimeFailure('restart transport unavailable', 'ENVIRONMENT')
            return {'stdout': 'owned-id'}
        with patch.object(runtime, 'command', side_effect=command):
            with self.assertRaises(RuntimeFailure):
                runtime.restart('backend')
        self.context.values()
        self.assertNotEqual(scope, self.context.evidence_scope_id)
        self.assertTrue(self.context.acceptance_started)
        self.assertFalse(self.context.evidence_receipts)

    def test_new_context_cannot_reuse_previous_instance_receipt(self):
        runtime = self.owned()
        self.context.evidence_receipts['bootstrap'] = {'status': 'PASS'}
        runtime.replace()
        current = ExecutionContext.from_runtime(runtime)
        self.assertFalse(current.evidence_receipts)
        self.assertFalse(current.acceptance_started)

    def test_failed_replacement_cannot_leave_prior_handle_usable(self):
        runtime = self.owned()
        def fail():
            runtime.invalidate_evidence()
            raise RuntimeFailure('new runtime unavailable', 'ENVIRONMENT')
        source = self.source("const old=await c.evidence.require('seed');try{await c.replaceRuntime();}catch(e){}let stale=false;try{old.value;}catch(e){stale=true;}c.check(stale);await c.evidence.require('seed');")
        with patch.object(runtime, 'replace', side_effect=fail):
            data = self.run_binding(source)
        row = data['results'][0]
        self.assertEqual('BLOCKED', row['status'], row)
        self.assertIn('unavailable', row['actualResult'])

    def test_cleanup_failure_prevents_successor_start(self):
        runtime = self.owned()
        with patch.object(runtime, 'cleanup', side_effect=RuntimeFailure('cleanup unavailable', 'ENVIRONMENT')), patch.object(runtime, 'start') as start:
            with self.assertRaises(RuntimeFailure):
                runtime.replace()
            start.assert_not_called()

    def test_repeat_start_cannot_claim_fresh_initialization_of_existing_volumes(self):
        runtime = self.owned()
        scope = runtime.evidence_scope_id
        with self.assertRaisesRegex(RuntimeFailure, 'existing deployment'):
            OwnedAcceptanceRuntime.start(runtime)
        self.assertEqual(scope, runtime.evidence_scope_id)

    def test_replacement_preserves_cleanup_receipt_when_new_startup_fails(self):
        runtime = self.owned()
        old = runtime.identity
        with patch.object(runtime, 'start', side_effect=RuntimeFailure('new deployment failed', 'ENVIRONMENT')):
            with self.assertRaises(RuntimeFailure):
                runtime.replace()
        self.assertNotEqual(old, runtime.identity)
        self.assertEqual(old, runtime.evidence['replacement']['previous']['identity'])
        self.assertEqual('PASS', runtime.evidence['replacement']['cleanup']['status'])

    def test_replacement_invalidates_action_response_dependencies(self):
        self.owned()
        source = '''module.exports={evidence:{capabilities:{action:{producer:'ACTION_RESPONSE',semantic:'state',action:'change',after:['change'],pointer:'/body/count'}},consumers:{ONE:{value:{semantic:'state',anyOf:['action']}}}},backend:{ONE:async c=>{
        await c.action('change',{method:'POST',path:'/next'});c.equal((await c.evidence.require('value')).value,1);
        await c.replaceRuntime();await c.evidence.require('value');}}};'''
        row = self.run_binding(source)['results'][0]
        self.assertEqual('BLOCKED', row['status'], row)
        self.assertEqual(['change'], row['evidenceFailure']['missing'][0]['pendingActions'])

    def test_read_only_bootstrap_producer_is_independent_of_browser_consumer(self):
        self.owned()
        source = '''module.exports={evidence:{capabilities:{seed:{producer:'LIFECYCLE',operation:'bootstrap',semantic:'initial'}},consumers:{page:{seed:{semantic:'initial',anyOf:['seed']}}}},
        bootstrap:async c=>{await c.observe({path:'/read'},r=>c.equal(r.body.count,0));},
        validate:{page:async c=>{await c.goto('/');}},
        visual:{page:async c=>{await c.replaceRuntime();const h=await c.evidence.require('seed');c.equal(h.value.httpInteractions[0].responseBody.count,0);await c.goto('/');}}};'''
        result = self.run_binding(source, mode='visual')
        self.assertEqual('PASS', result['status'], result)
        self.assertGreaterEqual(len(result['pages']), 3)
