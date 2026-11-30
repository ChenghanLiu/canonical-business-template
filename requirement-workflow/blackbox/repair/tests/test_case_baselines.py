"""Independent acceptance callbacks must not inherit another case's mutations."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from revalidation_fixture import LocalRuntime, create_fixture, FIXTURES
from adapter_runtime import ExecutionContext, execute_binding, validate_on_host, MODEL
from artifact_compatibility import binding_dependencies
from acceptance_runtime import RuntimeFailure
from freeze import file_hash
from generation.provider.boundary import tree_hash


class CaseBaselineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.customer, _, _ = create_fixture(self.root, good=True)
        shutil.copyfile(FIXTURES / 'case-state-backend.cjs', self.customer / 'backend/server.cjs')
        self.runtime = LocalRuntime(self.customer, self.root / 'runtime', {}, 10)
        self.addCleanup(self.runtime.cleanup)
        self.runtime.start()
        self.context = ExecutionContext.from_runtime(self.runtime)

    def execute(self, callbacks, timeout=15, mode='backend', extras=''):
        module = self.root / 'bindings.cjs'
        groups = mode + ':{' + ','.join(name + ':async c=>{' + body + '}'
                                      for name, body in callbacks.items()) + '}'
        if mode in {'browser', 'visual'}:
            groups += ",validate:{page:async c=>{await c.goto('/');await c.validateControl({role:'button',name:'Increase'});}}"
        module.write_text('module.exports={' + groups + (',' + extras if extras else '') + '};')
        plan = {'acceptanceObligations': [dict(obligationId=name, criticality='REQUIRED',
            evidenceRequirements=['BACKEND_API' if mode == 'backend' else 'BROWSER'], expectedResult='Observe the independent case baseline.')
            for name in callbacks]}
        manifest = dict(runtime=MODEL, bindingModule=module.name, bindingSha256=file_hash(module),
                        dependencyContract=binding_dependencies(plan, self.customer, getattr(self.context.runtime, 'config', None)),
                        coveredObligationIds=list(callbacks))
        output = self.root / 'result.json'
        before = tree_hash(self.customer)
        if mode in {'browser', 'visual'}:
            manifest['hostValidation'] = validate_on_host(manifest, self.root, plan, self.root / 'host', self.context, timeout)
        execution = execute_binding(manifest, self.root, mode, plan, output, self.context, timeout)
        self.assertEqual('PASS', execution['status'], execution)
        self.assertEqual(before, tree_hash(self.customer))
        result = json.loads(output.read_text())
        return result['results'] if mode in {'backend', 'browser'} else result['checks']

    def test_disabled_account_and_deleted_record_do_not_poison_later_cases(self):
        rows = self.execute({
            'DISABLE': "c.equal((await c.http({path:'/session'})).status,200);await c.http({path:'/disable',method:'POST'});c.equal((await c.http({path:'/session'})).status,401);",
            'DELETE': "await c.http({path:'/unlock',method:'POST'});c.equal((await c.http({path:'/record',method:'DELETE'})).status,200);c.equal((await c.http({path:'/record'})).status,404);",
            'BASELINE': "c.equal((await c.http({path:'/session'})).status,200);c.equal((await c.http({path:'/record'})).body.state,'LOCKED');c.equal((await c.http({path:'/record',method:'DELETE'})).status,409);",
        })
        self.assertEqual(['PASS'] * 3, [r['status'] for r in rows])
        identities = [r['caseReceipt']['contexts'][0]['runtimeIdentity'] for r in rows]
        self.assertEqual(3, len(set(identities)))
        self.assertEqual(self.root / 'runtime', self.runtime.output.parent)

    def test_failed_baseline_does_not_execute_or_blame_remaining_customer_cases(self):
        calls = []
        def unavailable():
            calls.append(True)
            raise RuntimeFailure('Owned replacement unavailable', 'ENVIRONMENT')
        self.runtime.replace = unavailable
        rows = self.execute({
            'FIRST': "c.equal((await c.http({path:'/disable',method:'POST'})).status,200);",
            'SECOND': "c.equal((await c.http({path:'/session'})).status,200);",
            'THIRD': "c.equal((await c.http({path:'/session'})).status,200);",
        })
        self.assertEqual(['PASS', 'BLOCKED', 'BLOCKED'], [r['status'] for r in rows])
        self.assertEqual(1, len(calls))
        for row in rows[1:]:
            self.assertEqual('ENVIRONMENT', row['failureOwner'])
            self.assertEqual([], row['httpInteractions'])

    def test_case_time_budgets_do_not_mistake_sequential_isolation_for_timeout(self):
        rows = self.execute({name: "c.equal((await c.http({path:'/slow'})).status,200);"
                             for name in ['ONE', 'TWO', 'THREE']}, timeout=1.5)
        self.assertEqual(['PASS'] * 3, [r['status'] for r in rows])

    def test_no_runtime_access_does_not_invent_a_replacement_dependency(self):
        self.context = ExecutionContext(self.customer, self.runtime.identity, self.runtime.urls)
        rows = self.execute({
            'MISSING': "throw new Error('ACCEPTANCE_BINDING: unavailable source evidence');",
            'INDEPENDENT': "c.equal((await c.http({path:'/session'})).status,200);",
        })
        self.assertEqual(['BLOCKED', 'PASS'], [r['status'] for r in rows])
        self.assertTrue(all(not r['caseBaseline']['replaced'] for r in rows))

    def test_mutation_then_disconnect_still_requires_a_new_business_baseline(self):
        rows = self.execute({
            'DISCONNECT': "await c.http({path:'/disconnect-disable',method:'POST'});",
            'LOGIN': "c.equal((await c.http({path:'/session'})).status,200);",
        })
        self.assertEqual(['BLOCKED', 'PASS'], [r['status'] for r in rows])
        self.assertEqual('ENVIRONMENT', rows[0]['failureOwner'])
        self.assertIsNone(rows[0]['caseReceipt']['customerFailure'])
        self.assertEqual([], rows[0]['httpInteractions'])
        failures = [o for o in rows[0]['caseReceipt']['observations'] if o['kind'] == 'HTTP_TRANSPORT_FAILURE']
        self.assertEqual(['/disconnect-disable'], [o['path'] for o in failures])
        self.assertTrue(rows[1]['caseBaseline']['replaced'])
        self.assertNotEqual(rows[0]['caseBaseline']['runtimeIdentity'], rows[1]['caseBaseline']['runtimeIdentity'])

    def test_unexpected_replacement_error_preserves_completed_case_receipts(self):
        with patch.object(self.runtime, 'replace', side_effect=OSError('Fixture disk unavailable')) as replacement:
            rows = self.execute({name: "c.equal((await c.http({path:'/session'})).status,200);"
                                 for name in ['ONE', 'TWO', 'THREE']})
        self.assertEqual(['PASS', 'BLOCKED', 'BLOCKED'], [r['status'] for r in rows])
        self.assertEqual(['ENVIRONMENT'] * 2, [r['failureOwner'] for r in rows[1:]])
        self.assertEqual(1, replacement.call_count)

    def initial_evidence_after(self, first):
        return self.execute({'ONE': first, 'TWO': "await c.evidence.require('seed');"}, extras="""
            evidence:{capabilities:{seed:{producer:'LIFECYCLE',operation:'bootstrap',semantic:'initial'}},
                consumers:{TWO:{seed:{semantic:'initial',anyOf:['seed']}}}},
            bootstrap:async c=>{await c.observe({path:'/counter'},r=>c.equal(r.body.count,0));}
        """)

    def test_invalid_mapping_does_not_suppress_independent_initial_evidence(self):
        rows = self.initial_evidence_after("await c.http({path:'https://wrong.invalid'});")
        self.assertEqual(['BLOCKED', 'PASS'], [r['status'] for r in rows])
        self.assertEqual([], rows[0]['httpInteractions'])
        self.assertEqual('ACCEPTANCE_ADAPTER', rows[0]['failureOwner'])
        self.assertFalse(rows[1]['caseBaseline']['replaced'])
        self.assertEqual(1, len(rows[1]['httpInteractions']))
        self.assertEqual('/counter', rows[1]['httpInteractions'][0]['path'])

    def test_missing_browser_does_not_suppress_independent_initial_api_evidence(self):
        shim = self.root / 'missing-browser.cjs'
        shim.write_text("""const Module=require('node:module');const load=Module._load;
            Module._load=function(id,...args){const value=load.call(this,id,...args);
                if(id!=='playwright')return value;
                return {...value,chromium:{launch:async()=>{throw Error('Fixture browser unavailable');}}};};
        """)
        with patch.dict('os.environ', {'NODE_OPTIONS': '--require ' + str(shim)}):
            rows = self.initial_evidence_after("await c.goto('/');")
        self.assertEqual(['BLOCKED', 'PASS'], [r['status'] for r in rows])
        self.assertEqual('ENVIRONMENT', rows[0]['failureOwner'])
        self.assertEqual([], rows[0]['httpInteractions'])
        self.assertFalse(rows[1]['caseBaseline']['replaced'])
        self.assertEqual(1, len(rows[1]['httpInteractions']))

    def test_malformed_host_access_marker_cannot_change_bootstrap_eligibility(self):
        with self.assertRaises(RuntimeFailure) as caught:
            self.context.control({'operation': 'caseTouched', 'acceptance': 'false'})
        self.assertEqual('FRAMEWORK', caught.exception.owner)
        self.assertFalse(self.context.acceptance_started)
        self.assertFalse(self.context._evidence_state.get('caseStarted'))

    def test_claimed_replacement_cannot_reuse_the_same_runtime_identity(self):
        self.runtime.replace = lambda: {'status': 'PASS'}
        rows = self.execute({
            'FIRST': "c.equal((await c.http({path:'/disable',method:'POST'})).status,200);",
            'SECOND': "c.equal((await c.http({path:'/session'})).status,200);",
        })
        self.assertEqual(['PASS', 'BLOCKED'], [r['status'] for r in rows])
        self.assertEqual('FRAMEWORK', rows[1]['failureOwner'])
        self.assertEqual([], rows[1]['httpInteractions'])

    def test_without_owned_replacement_a_valid_later_login_is_falsely_blamed(self):
        # Counterfactual: callback-local JS with caller-supplied shared state.
        with patch.object(self.context, 'case_boundary', side_effect=lambda case_id: {
                'context': self.context.values(), 'receipt': {'status': 'CALLER_SUPPLIED'}}):
            rows = self.execute({
                'DISABLE': "c.equal((await c.http({path:'/disable',method:'POST'})).status,200);",
                'LOGIN': "c.equal((await c.http({path:'/session'})).status,200);",
            })
        self.assertEqual(['PASS', 'FAIL'], [r['status'] for r in rows])
        self.assertIn('observed 401', rows[1]['actualResult'])

    def test_browser_callbacks_keep_real_mutations_and_fresh_baselines(self):
        body = "await c.goto('/');await c.expectText({css:'#count'},'0');await c.click({role:'button',name:'Increase'});await c.expectText({css:'#count'},'1');await c.reload();await c.expectText({css:'#count'},'1');"
        rows = self.execute({'ONE': body, 'TWO': body}, mode='browser')
        self.assertEqual(['PASS', 'PASS'], [r['status'] for r in rows])
        for row in rows:
            self.assertTrue(row['screenshotRefs'])
            self.assertTrue(any(e.get('method') == 'POST' and e.get('status') == 200 for e in row['networkEvents']))

    def test_visual_viewports_do_not_inherit_prior_viewport_mutations(self):
        body = "await c.goto('/');await c.expectText({css:'#count'},'0');await c.click({role:'button',name:'Increase'});await c.expectText({css:'#count'},'1');"
        rows = self.execute({'page': body}, mode='visual')
        self.assertEqual(['PASS'] * 3, [r['status'] for r in rows])
        self.assertEqual(3, len({r['caseBaseline']['runtimeIdentity'] for r in rows}))


if __name__ == '__main__':
    unittest.main()
