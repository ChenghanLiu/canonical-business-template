import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_behavior_first as behavior
import test_binding_runtime as binding
import test_stable_hooks as hooks
from case_receipt import judge
from visual_qa.visual_qa import evaluate_visual_evidence


class ActorProofTests(unittest.TestCase):
    setUp = behavior.BehaviorFirstTests.setUp
    manifest = binding.BindingRuntimeTests.manifest
    run_binding = binding.BindingRuntimeTests.run_binding
    scoped_server = behavior.BehaviorFirstTests.scoped_server

    def source(self, members=('operator', 'other'), denied=False, preserved=True):
        self.scoped_server()
        self.plan['acceptanceObligations'][0].update(
            actor={'quantifier': 'EACH', 'members': ['operator', 'other']},
            evidenceRequirements=['BACKEND_API', 'AUTHORIZATION'] + (['NEGATIVE_BEHAVIOR'] if denied else []),
            negativeCase=denied, negativeCaseType='UNAUTHORIZED_ACTION' if denied else '')
        roles = []
        for actor, path in [('operator', '/session'), ('other', '/wrong-role')]:
            roles.append(actor + ':async c=>{const r=await c.request({path:' + json.dumps(path) + '});'
                'await c.identify(r,{subjectPointer:"/body/subject",rolePointer:"/body/role",'
                'subject:"account-one",role:' + json.dumps(actor) + '});}')
        calls = []
        for actor in members:
            request = {'path': '/denied' if denied else '/allowed', 'actor': actor,
                       'method': 'POST' if denied else 'GET'}
            options = "{decision:'DENY',expect:r=>c.equal(r.status,403),noDisclosure:r=>c.equal(r.body,{error:'forbidden'})" if denied else "{decision:'ALLOW',expect:r=>c.equal(r.status,200)"
            if denied and preserved:
                options += ",unchanged:[{path:'/read'}]"
            calls.append('await c.authorize(' + json.dumps(request) + ',' + options + '});')
        return 'module.exports={roles:{' + ','.join(roles) + '},backend:{ONE:async c=>{' + ''.join(calls) + '}}};'

    def test_each_actor_needs_independent_real_authorization(self):
        row = self.run_binding(self.source())['results'][0]
        self.assertEqual('PASS', row['status'], row)
        principals = {o['principal']['actor'] for o in row['caseReceipt']['observations'] if o.get('principal')}
        self.assertEqual({'operator', 'other'}, principals)
        obligation = copy.deepcopy(self.plan['acceptanceObligations'][0])
        obligation['actor'] = {'quantifier': 'EACH', 'members': ['other', 'operator'], 'display': 'Ignored display'}
        again = judge(row, obligation, 'backend', row['caseReceipt']['identity'], row['caseReceipt']['contexts'])
        self.assertEqual('PASS', again['status'])

    def test_one_member_never_satisfies_each(self):
        row = self.run_binding(self.source(members=('operator',)))['results'][0]
        self.assertEqual('BLOCKED', row['status'])
        self.assertIn('authorization', row['actualResult'])

    def test_each_denial_requires_preservation_for_every_member(self):
        row = self.run_binding(self.source(denied=True))['results'][0]
        self.assertEqual('PASS', row['status'], row)
        claims = row['caseReceipt']['claims']
        second = [c for c in claims if c['kind'] == 'AUTHORIZATION'][1]
        self.assertTrue(second['pairs'])
        second['pairs'] = []
        judged = judge(row, self.plan['acceptanceObligations'][0], 'backend', row['caseReceipt']['identity'], row['caseReceipt']['contexts'])
        self.assertEqual('BLOCKED', judged['status'])

    def test_legacy_composite_is_not_split_or_aliased(self):
        source = self.source()
        self.plan['acceptanceObligations'][0]['actor'] = 'operator, other'
        self.assertEqual('BLOCKED', self.run_binding(source)['results'][0]['status'])

    def test_single_role_denial_does_not_cover_each(self):
        self.assertEqual('BLOCKED', self.run_binding(self.source(members=('operator',), denied=True))['results'][0]['status'])

    def test_each_persistence_cannot_borrow_another_actors_readback(self):
        source = self.source()
        self.plan['acceptanceObligations'][0]['evidenceRequirements'].append('PERSISTENCE')
        read = "await c.observe({path:'/allowed',actor:'operator'},r=>c.equal(r.status,200));"
        source = source.replace('}}};', read + '}}};')
        row = self.run_binding(source)['results'][0]
        self.assertEqual('BLOCKED', row['status'], row)

    def test_each_persistence_accepts_independently_scoped_readbacks(self):
        source = self.source()
        self.plan['acceptanceObligations'][0]['evidenceRequirements'].append('PERSISTENCE')
        reads = ''.join("await c.observe({path:'/allowed',actor:'%s'},r=>c.equal(r.status,200));" % actor
                        for actor in ('operator', 'other'))
        row = self.run_binding(source.replace('}}};', reads + '}}};'))['results'][0]
        self.assertEqual('PASS', row['status'], row)


class BrowserProofTests(unittest.TestCase):
    setUp = hooks.StableHookTests.setUp
    html = hooks.StableHookTests.html
    source = hooks.StableHookTests.source
    manifest = hooks.StableHookTests.manifest
    run_browser = hooks.StableHookTests.run_browser

    def test_hooked_loading_settles_without_replaying_action(self):
        # Delay belongs to the served fixture, never the acceptance callback.
        self.server.html = self.html().replace(".then(r=>document.querySelector('output').textContent=r.count)",
            ".then(r=>{document.querySelector('output').textContent='Loading';setTimeout(()=>document.querySelector('output').textContent='Saved '+r.count,300)})")
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.observeUI('readBack',async()=>{await c.expectText(c.hook('ACC-001','observable','count'),'Saved 1',{match:'contains',timeoutMs:1500});});")
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.mutations)
        self.assertFalse(any(a['passed'] is False for a in row['caseReceipt']['assertions']))

    def test_hooked_loading_that_never_settles_fails(self):
        self.server.html = self.html().replace('.textContent=r.count', ".textContent='Loading'")
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'Saved',{match:'contains',timeoutMs:150});")
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))
        self.assertEqual(1, self.server.mutations)

    def test_witnessed_nonhook_login_setup_does_not_relax_business_hooks(self):
        login = '<label for="login">Account</label><input id="login"><button id="enter" onclick="this.textContent=\'Entered\'">Enter</button>'
        self.server.html = login + self.html()
        source = self.source("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        source = source.replace("await c.goto('/page');", "await c.goto('/page');await c.fill({label:'Account',control:{css:'#login'}},'staff');await c.click({role:'button',name:'Enter',control:{css:'#enter'}});")
        manifest = self.manifest(source)
        manifest['hostValidation'] = hooks.validate_on_host(manifest, self.root, self.plan, self.output / 'host', self.context, 15)
        dest = self.output / 'browser.json'
        hooks.execute_binding(manifest, self.root, 'browser', self.plan, dest, self.context, 15)
        self.assertEqual('PASS', json.loads(dest.read_text())['results'][0]['status'])

    def test_hook_bypass_inside_setup_is_still_blocked(self):
        raw = "await c.click({text:'Submit',control:{role:'button',name:'Submit'}});"
        source = self.source('c.check(true);').replace("await c.goto('/page');", "await c.goto('/page');" + raw)
        manifest = self.manifest(source)
        manifest['hostValidation'] = hooks.validate_on_host(manifest, self.root, self.plan, self.output / 'host', self.context, 15)
        dest = self.output / 'browser.json'
        hooks.execute_binding(manifest, self.root, 'browser', self.plan, dest, self.context, 15)
        row = json.loads(dest.read_text())['results'][0]
        self.assertEqual(('BLOCKED', 'ACCEPTANCE_BINDING'), (row['status'], row['failureOwner']))

    def test_context_precondition_failure_is_not_customer_counterexample(self):
        source = self.source('c.check(true);').replace(
            "c.equal(await c.text(c.hook('ACC-001','observable','actor')),'Staff');",
            "c.equal(await c.text(c.hook('ACC-001','observable','actor')),'Extra unsupported role label');")
        manifest = self.manifest(source)
        manifest['hostValidation'] = hooks.validate_on_host(manifest, self.root, self.plan, self.output / 'host', self.context, 15)
        dest = self.output / 'browser.json'
        hooks.execute_binding(manifest, self.root, 'browser', self.plan, dest, self.context, 15)
        row = json.loads(dest.read_text())['results'][0]
        self.assertEqual(('BLOCKED', 'BROWSER_ADAPTER'), (row['status'], row['failureOwner']))
        self.assertFalse(row['caseReceipt']['customerFailure'])


class CollectorProofTests(unittest.TestCase):
    setUp = behavior.BehaviorFirstTests.setUp
    manifest = binding.BindingRuntimeTests.manifest
    run_binding = binding.BindingRuntimeTests.run_binding
    scoped_server = behavior.BehaviorFirstTests.scoped_server
    authorized = behavior.BehaviorFirstTests.authorized

    def test_preconditions_do_not_substitute_for_business_proof(self):
        row = self.run_binding("module.exports={backend:{ONE:async c=>{await c.precondition(async()=>{await c.observe({path:'/read'},r=>c.equal(r.status,200));});}}};")['results'][0]
        self.assertEqual('BLOCKED', row['status'])

    def test_prior_business_failure_survives_later_precondition(self):
        row = self.run_binding("module.exports={backend:{ONE:async c=>{try{await c.observe({path:'/read'},r=>c.equal(r.body.count,999));}catch(e){}await c.precondition(async()=>{await c.observe({path:'/read'},r=>c.equal(r.body.count,888));});}}};")['results'][0]
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))

    def test_caught_precondition_failure_cannot_become_pass(self):
        row = self.run_binding("module.exports={backend:{ONE:async c=>{try{await c.precondition(async()=>{await c.observe({path:'/read'},r=>c.equal(r.body.count,888));});}catch(e){}await c.observe({path:'/read'},r=>c.equal(r.body.count,0));}}};")['results'][0]
        self.assertEqual(('BLOCKED', 'ACCEPTANCE_ADAPTER'), (row['status'], row['failureOwner']))

    def test_visual_collection_correlates_session_without_visible_role_label(self):
        binding.BindingRuntimeTests.own_server(self)
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.equal(r.status,200),ui:async()=>{await c.goto('/');await c.expectText({css:'#subject'},'account-one');}});")
        self.server.html = '<html><body><p id="subject">account-one</p><small style="display:none">operator</small></body></html>'
        source = source.replace('backend:{ONE:', 'visual:{view:')
        raw = self.run_binding(source, mode='visual')
        self.assertEqual('PASS', raw['status'], raw)
        self.assertEqual(3, len(raw['checks']))
        for check in raw['checks']:
            self.assertEqual('PASS', check['status'])
            claim = next(c for c in check['caseReceipt']['claims'] if c['kind'] == 'AUTHORIZATION')
            self.assertTrue(claim['uiObservations'])
            self.assertTrue(claim['uiAssertions'])
        self.assertEqual('PASS', evaluate_visual_evidence(raw)['status'])

    def test_frozen_visible_requirement_is_still_customer_failure(self):
        binding.BindingRuntimeTests.own_server(self)
        self.plan['acceptanceObligations'][0].update(evidenceRequirements=['BROWSER', 'VISUAL'],
            expectedResult='The required status text reads Complete.')
        source = "module.exports={visual:{view:async c=>{await c.goto('/');await c.expectText({css:'#status'},'Complete',{timeoutMs:150});}}};"
        self.server.html = '<html><body><p id="status">Incomplete</p></body></html>'
        manifest = self.manifest(source)
        manifest['hostValidation'] = binding.validate_on_host(manifest, self.root, self.plan, self.output / 'host', self.context, 12)
        binding.write_json(self.root / 'visual.json', manifest)
        binding.write_json(self.root / 'plan.json', self.plan)
        result = binding.run_visual_qa(self.root / 'visual.json', self.output / 'visual',
            plan_path=self.root / 'plan.json', runtime_context=self.context, timeout_seconds=12)
        self.assertEqual('FAIL', result['status'])
        findings = [f for f in result['blockingFindings'] if f['code'] == 'REQUIRED_VIEW_COLLECTION_FAILED']
        self.assertEqual(3, len(findings))
        self.assertTrue(all(f['failureOwner'] == 'CUSTOMER_CODE' for f in findings))
