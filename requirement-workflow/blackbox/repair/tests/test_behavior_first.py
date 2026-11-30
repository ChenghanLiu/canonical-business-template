"""Real host observations through receipt judgment, findings and continuation."""
import copy
import json
import os
import socket
import sys
import threading
import unittest
from http.server import HTTPServer
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_binding_runtime as fixture
from adapter_runtime import ExecutionContext, validate_on_host
from backend_acceptance.backend_acceptance import aggregate_results
from browser_acceptance.browser_acceptance import aggregate_results as browser_aggregate
from acceptance_findings import collect_findings
from case_receipt import judge, read_judgment
from revalidation_fixture import LocalRuntime, create_fixture, write_json, FIXTURES
from test_real_revalidation import FixtureRepair, fix
import acceptance_revalidation as validation
from repair.bounded_repair import run_bounded_repair
from findings import is_repairable, make_finding
from binding_fixture import migrate
from freeze import freeze_manifest


class BehaviorFirstTests(unittest.TestCase):
    def setUp(self):
        fixture.BindingRuntimeTests.setUp(self)
        self.plan['acceptanceObligations'][0]['expectedResult'] = 'Frozen observed behavior holds.'
    manifest = fixture.BindingRuntimeTests.manifest
    run_binding = fixture.BindingRuntimeTests.run_binding

    def scoped_server(self):
        original = fixture.BindingHandler.do_GET

        def handler(h):
            values = {'/session': (200, {'subject': 'account-one', 'role': 'operator'}),
                      '/wrong-role': (200, {'subject': 'account-one', 'role': 'other'}),
                      '/allowed': (200, {'items': [{'owner': 'account-one', 'value': 'one'}]}),
                      '/denied': (403, {'error': 'forbidden'}), '/unrelated': (401, {'error': 'login'}),
                      '/concealed': (404, {'error': 'not available'}),
                      '/available-resource': (200, {'id': 'item-one'}),
                      '/validation': (getattr(h.server, 'validation_status', 400), {'error': 'A value is required'}),
                      '/broken': (500, {'error': 'broken'}), '/restricted': (200, {'value': 'protected'})}
            if h.path not in values:
                return original(h)
            status, value = values[h.path]
            token = (h.headers.get('Cookie') or '').removeprefix('session=')
            if h.path in {'/allowed', '/restricted', '/available-resource'} and token not in h.server.valid:
                status, value = 401, {'error': 'unauthenticated'}
            if h.path in {'/denied', '/validation'} and getattr(h.server, 'denied_changes_state', False):
                h.server.count += 1
            h.server.calls.append((h.command, h.path, h.headers.get('Cookie')))
            h.send_response(status)
            h.send_header('Content-Type', 'application/json')
            if h.path in {'/session', '/wrong-role'}:
                h.server.serial += 1
                token = 'session-' + str(h.server.serial)
                h.server.valid.add(token)
                h.send_header('Set-Cookie', 'session=' + token + '; Path=/')
            h.end_headers()
            h.wfile.write(json.dumps(value).encode())
        self.enterContext(patch.object(fixture.BindingHandler, 'do_GET', handler))

    def authorized(self, body, login='/session', identify=True):
        self.scoped_server()
        self.plan['acceptanceObligations'][0].update(actor='operator', expectedResult='Frozen scoped behavior',
            evidenceRequirements=['BACKEND_API', 'AUTHORIZATION'])
        proof = "await c.identify(r,{subjectPointer:'/body/subject',rolePointer:'/body/role',subject:'account-one',role:'operator'});" if identify else ''
        return "module.exports={roles:{operator:async c=>{const r=await c.request({path:" + json.dumps(login) + "});" + proof + "}},backend:{ONE:async c=>{" + body + "}}};"

    def assert_judged(self, row, status):
        obligation = self.plan['acceptanceObligations'][0]
        self.assertEqual(status, row['status'], row)
        self.assertEqual(row, read_judgment(row, obligation))
        browser_case = 'BROWSER' in obligation['evidenceRequirements']
        aggregate = browser_aggregate if browser_case else aggregate_results
        top, counts, rows = aggregate([obligation], {'results': [row]})
        self.assertEqual(status, top)
        findings = collect_findings(**{'stage4_result' if browser_case else 'stage3_result': {'obligationResults': rows}})
        self.assertEqual(0 if status == 'PASS' else 1, len(findings))
        return findings

    def interrupted_transport(self, partial=False, mutate=False):
        original = fixture.BindingHandler.do_GET

        def handler(h):
            if h.path != '/interrupted':
                return original(h)
            h.server.calls.append((h.command, h.path, h.headers.get('Cookie')))
            if mutate:
                h.server.count += 1
            if partial:
                h.send_response(200)
                h.send_header('Content-Type', 'application/json')
                h.send_header('Content-Length', '1000')
                h.end_headers()
                h.wfile.write(b'{"count":')
                h.wfile.flush()
            h.connection.shutdown(socket.SHUT_RDWR)
            h.connection.close()
        self.enterContext(patch.object(fixture.BindingHandler, 'do_GET', handler))

    def test_interrupted_login_is_unverified_not_customer_repair(self):
        self.interrupted_transport()
        row = self.run_binding("""module.exports={roles:{operator:async c=>{
          await c.request({method:'POST',path:'/interrupted'});
        }},backend:{ONE:async c=>{await c.action('save',
          {method:'POST',path:'/next',actor:'operator'},
          {expect:r=>c.equal(r.body.count,1)});}}};""")['results'][0]
        findings = self.assert_judged(row, 'BLOCKED')
        self.assertEqual('ENVIRONMENT', row['failureOwner'])
        self.assertFalse(is_repairable(findings[0]))
        self.assertEqual('BLOCKED_DEPENDENCY', row['executionState'])
        self.assertFalse(row['caseReceipt']['customerFailure'])
        self.assertEqual([], row['httpInteractions'])
        self.assertEqual([('POST', '/interrupted')], [c[:2] for c in self.server.calls])
        self.assertEqual(0, self.server.count)
        failure = row['caseReceipt']['observations'][-1]
        self.assertEqual('HTTP_TRANSPORT_FAILURE', failure['kind'])
        self.assertTrue(failure['authentication'])

    def test_partial_target_response_is_not_pass_or_automatic_retry(self):
        self.interrupted_transport(partial=True, mutate=True)
        row = self.run_binding("""module.exports={backend:{ONE:async c=>{
          await c.action('save',{method:'POST',path:'/interrupted'},
            {expect:r=>c.equal(r.body.count,1)});
        }}};""")['results'][0]
        findings = self.assert_judged(row, 'BLOCKED')
        self.assertEqual('ENVIRONMENT', row['failureOwner'])
        self.assertFalse(is_repairable(findings[0]))
        self.assertEqual(1, self.server.count, 'An uncertain mutation is never replayed')
        self.assertEqual([('POST', '/interrupted')], [c[:2] for c in self.server.calls])
        self.assertEqual([], row['httpInteractions'])
        self.assertFalse(row['caseReceipt']['customerFailure'])

    def test_transport_interruption_does_not_suppress_independent_case(self):
        fixture.BindingRuntimeTests.own_server(self)
        self.interrupted_transport()
        self.plan['acceptanceObligations'].append(dict(self.plan['acceptanceObligations'][0], obligationId='TWO'))
        source = """module.exports={backend:{
          ONE:async c=>{await c.observe({path:'/interrupted'},r=>c.equal(r.status,200));},
          TWO:async c=>{await c.observe({path:'/read'},r=>c.equal(r.body.count,0));}
        }};"""
        manifest = self.manifest(source, ['ONE', 'TWO'])
        dest = self.output / 'transport-results.json'
        execution = fixture.execute_binding(manifest, self.root, 'backend', self.plan, dest, self.context, 12)
        self.assertEqual('PASS', execution['status'])
        rows = json.loads(dest.read_text())['results']
        self.assertEqual(['BLOCKED', 'PASS'], [r['status'] for r in rows])
        self.assertEqual('ENVIRONMENT', rows[0]['failureOwner'])
        self.assertEqual([('GET', '/interrupted'), ('GET', '/read')], [c[:2] for c in self.server.calls])

    def test_transport_failure_cannot_erase_an_observed_counterexample(self):
        self.interrupted_transport()
        row = self.run_binding("""module.exports={backend:{ONE:async c=>{
          try { await c.observe({path:'/read'},r=>c.equal(r.body.count,9)); } catch (_) {}
          await c.observe({path:'/interrupted'},r=>c.equal(r.status,200));
        }}};""")['results'][0]
        findings = self.assert_judged(row, 'FAIL')
        self.assertEqual('CUSTOMER_CODE', row['failureOwner'])
        self.assertTrue(is_repairable(findings[0]))
        self.assertTrue(any(a['passed'] is False for a in row['caseReceipt']['assertions']))
        self.assertEqual('EXECUTED', row['executionState'])
        self.assertIn('expected 9, observed 0', row['actualResult'])

    def test_positive_authorization_and_scoped_read(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.equal(r.body.items,[{owner:'account-one',value:'one'}])});")
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'PASS')
        receipt = row['caseReceipt']
        self.assertEqual('EXECUTED', row['executionState'])
        target = next(o for o in receipt['observations'] if o.get('path') == '/allowed')
        self.assertEqual('account-one', target['principal']['subject'])
        self.assertEqual(target['sessionId'], target['principal']['sessionId'])

    def negative_property(self, authorization=False, negative_type='NEGATIVE_BEHAVIOR'):
        self.plan['acceptanceObligations'][0].update(negativeCase=True, negativeCaseType=negative_type,
            evidenceRequirements=['BACKEND_API', 'NEGATIVE_BEHAVIOR'] + (['AUTHORIZATION'] if authorization else []),
            observableBehavior=dict(kind='BACKEND_API', behavior='PROPERTY', trigger='Read the permitted record',
                predicate='Private notes are absent from the returned record.', persistence=False,
                authorization=authorization, negativeCaseType=negative_type))

    def test_negative_property_uses_asserted_successful_readback(self):
        self.negative_property()
        row = self.run_binding("module.exports={backend:{ONE:async c=>{await c.observe({path:'/read'},r=>{c.equal(r.status,200);c.check(!('privateNote' in r.body));});}}};")['results'][0]
        self.assert_judged(row, 'PASS')
        self.assertEqual([('GET', '/read')], [c[:2] for c in self.server.calls])

    def test_negative_property_retains_correlated_authorized_response(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>{c.equal(r.body.items.length,1);for(const item of r.body.items)c.check(!('privateNote' in item));}});")
        self.negative_property(authorization=True)
        self.assert_judged(self.run_binding(source)['results'][0], 'PASS')
        self.assertEqual(0, self.server.count)

    def test_negative_property_counterexample_remains_customer_failure(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.check(!('value' in r.body.items[0]),'Forbidden field disclosed')});")
        self.negative_property(authorization=True)
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'FAIL')
        self.assertEqual('CUSTOMER_CODE', row['failureOwner'])

    def test_negative_property_does_not_replace_authorization_identity(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.check(!('privateNote' in r.body))});", identify=False)
        self.negative_property(authorization=True)
        self.assert_judged(self.run_binding(source)['results'][0], 'BLOCKED')

    def test_negative_property_without_predicate_assertion_is_unverified(self):
        self.negative_property()
        row = self.run_binding("module.exports={backend:{ONE:async c=>{await c.observe({path:'/read'},()=>{});}}};")['results'][0]
        self.assert_judged(row, 'BLOCKED')

    def test_negative_property_error_response_is_not_absence_proof(self):
        self.scoped_server()
        self.negative_property()
        row = self.run_binding("module.exports={backend:{ONE:async c=>{await c.observe({path:'/broken'},r=>c.check(!('privateNote' in r.body)));}}};")['results'][0]
        self.assert_judged(row, 'BLOCKED')

    def test_successful_read_does_not_prove_forbidden_action_denied(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.check(!('privateNote' in r.body))});")
        self.negative_property(authorization=True, negative_type='UNAUTHORIZED_ACTION')
        self.assert_judged(self.run_binding(source)['results'][0], 'BLOCKED')

    def test_successful_read_does_not_prove_invalid_action_rejected(self):
        self.negative_property(negative_type='INVALID_INPUT_OR_TRANSITION')
        self.plan['acceptanceObligations'][0]['observableBehavior']['behavior'] = 'ACTION'
        row = self.run_binding("module.exports={backend:{ONE:async c=>{await c.observe({path:'/read'},r=>c.check(!('privateNote' in r.body)));}}};")['results'][0]
        self.assert_judged(row, 'BLOCKED')

    def test_technical_role_maps_explicitly_to_frozen_semantic_actor(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.equal(r.body.items.length,1)});")
        source = source.replace("subjectPointer:", "actor:'Catalog readers',subjectPointer:")
        self.plan['acceptanceObligations'][0]['actor'] = 'Catalog readers'
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'PASS')
        principal = next(o['principal'] for o in row['caseReceipt']['observations'] if o.get('principal'))
        self.assertEqual('operator', principal['bindingActor'])
        self.assertEqual('Catalog readers', principal['actor'])

    def test_browser_authorization_binds_authenticated_session_and_real_ui(self):
        self.server.html = "<html><body><button id=right>Read</button><p id=result></p><script>document.querySelector('button').onclick=async()=>{const r=await fetch('/allowed');document.querySelector('#result').textContent=(await r.json()).items[0].owner;};</script></body></html>"
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.equal(r.body.items[0].owner,'account-one'),ui:async()=>{await c.goto('/');await c.click({css:'#right'});await c.expectText({css:'#result'},'account-one');}});")
        source = source.replace('backend:{ONE:', 'validate:{home:async c=>{await c.goto(\'/\');await c.validateControl({css:\'#right\'});}},browser:{ONE:')
        self.plan['acceptanceObligations'][0]['evidenceRequirements'] = ['BROWSER', 'AUTHORIZATION']
        row = self.run_binding(source, mode='browser')['results'][0]
        self.assertEqual('PASS', row['status'], row)
        self.assertTrue(row['screenshotRefs'])
        self.assertEqual('PASS', read_judgment(row, self.plan['acceptanceObligations'][0])['status'])
        self.assertTrue(any(e['url'].endswith('/allowed') and e['status'] == 200 for e in row['networkEvents']))

    def test_denied_mutation_requires_no_disclosure_and_unchanged_state(self):
        source = self.authorized("await c.authorize({method:'POST',path:'/denied',actor:'operator'},{decision:'DENY',expect:r=>c.equal(r.status,403),noDisclosure:r=>c.equal(r.body,{error:'forbidden'}),unchanged:[{path:'/read'}]});")
        self.plan['acceptanceObligations'][0]['negativeCase'] = True
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'PASS')
        self.assertEqual(0, self.server.count)
        claim = row['caseReceipt']['claims'][-1]
        self.assertEqual(1, len(claim['pairs']))
        self.assertEqual(2, len([c for c in self.server.calls if c[1] == '/read']))

    def test_denied_mutation_without_state_or_disclosure_is_unverified(self):
        source = self.authorized("await c.authorize({method:'POST',path:'/denied',actor:'operator'},{decision:'DENY',expect:r=>c.equal(r.status,403)});")
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'BLOCKED')
        self.assertEqual('UNVERIFIED', row['judgmentState'])
        self.assertEqual('EXECUTED', row['executionState'])

    def test_concealed_target_denial_requires_correlated_existence_witness(self):
        source = self.authorized("""await c.authorize({method:'POST',path:'/concealed',actor:'operator'},
          {decision:'DENY',expect:r=>c.equal(r.status,404),noDisclosure:r=>c.equal(r.body,{error:'not available'}),
           unchanged:[{path:'/read'}],targetWitness:{request:{path:'/available-resource',actor:'operator'},
             expect:(exists,denied)=>{c.equal(exists.body.id,'item-one');c.equal(denied.body,{error:'not available'});}}});""")
        self.plan['acceptanceObligations'][0].update(negativeCase=True, negativeCaseType='UNAUTHORIZED_ACTION')
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'PASS')
        claim = next(c for c in row['caseReceipt']['claims'] if c['kind'] == 'AUTHORIZATION')
        self.assertTrue(claim['targetWitness']['assertions'])
        self.assertEqual(1, len([c for c in self.server.calls if c[:2] == ('POST', '/concealed')]))
        broken = copy.deepcopy(row)
        next(c for c in broken['caseReceipt']['claims'] if c['kind'] == 'AUTHORIZATION')['targetWitness']['observation'] = 'absent'
        judged = judge(broken, self.plan['acceptanceObligations'][0], 'backend', row['caseReceipt']['identity'], row['caseReceipt']['contexts'])
        self.assertEqual('BLOCKED', judged['status'])

    def test_bare_404_is_unverified_not_customer_failure(self):
        source = self.authorized("await c.authorize({path:'/concealed',actor:'operator'},{decision:'DENY',expect:r=>c.equal(r.status,404),noDisclosure:r=>c.equal(r.body,{error:'not available'})});")
        row = self.run_binding(source)['results'][0]
        findings = self.assert_judged(row, 'BLOCKED')
        self.assertEqual('ACCEPTANCE_ADAPTER', findings[0]['failureOwner'])

    def test_nonpermission_client_rejection_is_unverified_not_failed_denial(self):
        source = self.authorized("await c.authorize({method:'POST',path:'/validation',actor:'operator'},{decision:'DENY',expect:r=>c.check([401,403,404].includes(r.status)),noDisclosure:r=>c.equal(r.body,{error:'A value is required'}),unchanged:[{path:'/read'}]});")
        self.plan['acceptanceObligations'][0].update(negativeCase=True, negativeCaseType='UNAUTHORIZED_ACTION')
        for status in (400, 405, 409, 422, 429):
            with self.subTest(status=status):
                self.server.validation_status = status
                row = self.run_binding(source)['results'][0]
                findings = self.assert_judged(row, 'BLOCKED')
                self.assertEqual('ACCEPTANCE_ADAPTER', findings[0]['failureOwner'])
                self.assertFalse(is_repairable(findings[0]))
                target = next(r for r in row['httpInteractions'] if r['path'] == '/validation')
                self.assertEqual(status, target['status'])
                self.assertEqual(0, self.server.count)

    def test_ambiguous_rejection_with_proven_side_effect_is_still_customer_failure(self):
        self.server.validation_status = 409
        self.server.denied_changes_state = True
        source = self.authorized("await c.authorize({method:'POST',path:'/validation',actor:'operator'},{decision:'DENY',expect:r=>c.equal(r.status,403),unchanged:[{path:'/read'}]});")
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'FAIL')
        self.assertEqual('CUSTOMER_CODE', row['failureOwner'])
        self.assertEqual(1, self.server.count)
        self.assertIn('unchanged', row['actualResult'])

    def test_source_mapped_validation_rejection_preserves_real_state(self):
        self.scoped_server()
        self.plan['acceptanceObligations'][0].update(negativeCase=True,
            negativeCaseType='INVALID_INPUT_OR_TRANSITION',
            evidenceRequirements=['BACKEND_API', 'NEGATIVE_BEHAVIOR'])
        for status in (400, 409, 422):
            with self.subTest(status=status):
                self.server.validation_status = status
                source = "module.exports={backend:{ONE:async c=>{await c.preserve([{path:'/read'}],()=>c.action('invalid',{path:'/validation'}, {rejection:true,expect:r=>{c.equal(r.status," + str(status) + ");c.equal(r.body,{error:'A value is required'});}}));}}};"
                row = self.run_binding(source)['results'][0]
                self.assert_judged(row, 'PASS')
                self.assertTrue(any(c['kind'] == 'REJECTION' for c in row['caseReceipt']['claims']))
                self.assertEqual(0, self.server.count)

    def test_validation_response_with_changed_state_still_fails(self):
        self.scoped_server()
        self.server.validation_status = 422
        self.server.denied_changes_state = True
        self.plan['acceptanceObligations'][0].update(negativeCase=True,
            negativeCaseType='INVALID_INPUT_OR_TRANSITION',
            evidenceRequirements=['BACKEND_API', 'NEGATIVE_BEHAVIOR'])
        row = self.run_binding("module.exports={backend:{ONE:async c=>{await c.preserve([{path:'/read'}],()=>c.action('invalid',{path:'/validation'}, {rejection:true,expect:r=>{c.equal(r.status,422);c.equal(r.body,{error:'A value is required'});}}));}}};")['results'][0]
        self.assert_judged(row, 'FAIL')
        self.assertEqual('CUSTOMER_CODE', row['failureOwner'])
        self.assertIn('unchanged', row['actualResult'])

    def test_success_or_server_failure_never_becomes_a_permission_denial(self):
        for path in ('/allowed', '/broken'):
            with self.subTest(path=path):
                source = self.authorized("await c.authorize({path:" + json.dumps(path) + ",actor:'operator'},{decision:'DENY',expect:r=>c.check(true)});")
                row = self.run_binding(source)['results'][0]
                self.assert_judged(row, 'FAIL')
                self.assertEqual('CUSTOMER_CODE', row['failureOwner'])

    def test_missing_or_mutating_target_witness_never_proves_denial(self):
        for request in ["{path:'/concealed',actor:'operator'}", "{path:'/available-resource',actor:'operator',method:'POST'}"]:
            with self.subTest(request=request):
                source = self.authorized("await c.authorize({path:'/concealed',actor:'operator'},{decision:'DENY',expect:r=>c.equal(r.status,404),noDisclosure:r=>c.equal(r.body,{error:'not available'}),targetWitness:{request:" + request + ",expect:()=>c.check(true)}});")
                self.assert_judged(self.run_binding(source)['results'][0], 'BLOCKED')

    def test_explicit_credential_free_denial_uses_fresh_anonymous_session(self):
        source = self.authorized("""await c.http({path:'/allowed',actor:'operator'});
          await c.authorize({path:'/restricted'},{decision:'DENY',unauthenticated:true,
            expect:r=>c.equal(r.status,401),noDisclosure:r=>c.equal(r.body,{error:'unauthenticated'})});""")
        self.plan['acceptanceObligations'][0].update(actor='Unauthenticated users', negativeCase=True, negativeCaseType='UNAUTHORIZED_ACTION')
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'PASS')
        target = next(o for o in row['httpInteractions'] if o['path'] == '/restricted')
        self.assertTrue(target['credentialFree'])
        self.assertEqual('ANONYMOUS', target['principal']['kind'])
        self.assertIsNone(next(c[2] for c in self.server.calls if c[1] == '/restricted'))
        tampered = copy.deepcopy(row)
        next(o for o in tampered['caseReceipt']['observations'] if o.get('path') == '/restricted')['credentialFree'] = False
        verdict = judge(tampered, self.plan['acceptanceObligations'][0], 'backend', row['caseReceipt']['identity'], row['caseReceipt']['contexts'])
        self.assertEqual('BLOCKED', verdict['status'])

    def test_anonymous_allow_or_supplied_credentials_are_binding_errors(self):
        for request, options in [("{path:'/allowed'}", "decision:'ALLOW'"),
                                 ("{path:'/restricted',actor:'operator'}", "decision:'DENY'"),
                                 ("{path:'/restricted',headers:{Authorization:'Bearer supplied'}}", "decision:'DENY'")]:
            with self.subTest(request=request, options=options):
                source = self.authorized("await c.authorize(" + request + ",{unauthenticated:true," + options + ",expect:r=>c.check(true),noDisclosure:r=>c.check(true)});")
                self.assert_judged(self.run_binding(source)['results'][0], 'BLOCKED')

    def test_browser_credential_probe_diagnostic_does_not_override_success(self):
        self.scoped_server()
        self.server.html = "<html><body><p id=result>Loading</p><script>fetch('/restricted').then(r=>{document.querySelector('#result').textContent=r.status===401?'Sign in required':'Unexpected';});</script></body></html>"
        self.plan['acceptanceObligations'][0]['evidenceRequirements'] = ['BROWSER']
        source = "module.exports={validate:{page:async c=>{await c.goto('/');await c.expectText({css:'#result'},'Sign in required');}},browser:{ONE:async c=>{await c.goto('/');await c.expectText({css:'#result'},'Sign in required');}}};"
        row = self.run_binding(source, mode='browser')['results'][0]
        self.assert_judged(row, 'PASS')
        self.assertTrue(any(r['status'] == 401 for r in row['networkEvents']))
        self.assertTrue(row['consoleEvents'])

    def test_handled_http_client_errors_do_not_override_browser_assertions(self):
        self.scoped_server()
        self.server.html = "<html><body><p id=result>Loading</p><script>fetch('/validation').then(r=>r.json()).then(r=>document.querySelector('#result').textContent=r.error);</script></body></html>"
        self.plan['acceptanceObligations'][0]['evidenceRequirements'] = ['BROWSER']
        source = "module.exports={validate:{page:async c=>{await c.goto('/');await c.expectText({css:'#result'},'A value is required');}},browser:{ONE:async c=>{await c.goto('/');await c.expectText({css:'#result'},'A value is required');}}};"
        for status in (400, 404, 409, 422, 429):
            with self.subTest(status=status):
                self.server.validation_status = status
                row = self.run_binding(source, mode='browser')['results'][0]
                self.assert_judged(row, 'PASS')
                self.assertTrue(any(r['status'] == status and r.get('resourceType') == 'fetch' for r in row['networkEvents']))
                self.assertTrue(row['consoleEvents'])
                self.assertTrue(row['screenshotRefs'])

    def test_denied_mutation_with_real_side_effect_is_customer_failure(self):
        self.server.denied_changes_state = True
        source = self.authorized("await c.authorize({method:'POST',path:'/denied',actor:'operator'},{decision:'DENY',expect:r=>c.equal(r.status,403),noDisclosure:r=>c.equal(r.body,{error:'forbidden'}),unchanged:[{path:'/read'}]});")
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'FAIL')
        self.assertEqual('CUSTOMER_CODE', row['failureOwner'])
        self.assertEqual(1, self.server.count)

    def test_logout_denial_uses_revoked_intended_session_without_relogin(self):
        source = self.authorized("await c.logout('operator',{method:'POST',path:'/logout'});await c.authorize({path:'/restricted',actor:'operator'},{decision:'DENY',afterLogout:true,expect:r=>c.equal(r.status,401),noDisclosure:r=>c.equal(r.body,{error:'unauthenticated'})});")
        self.assert_judged(self.run_binding(source)['results'][0], 'PASS')
        self.assertEqual(1, self.server.serial)

    def test_unauthorized_action_cannot_borrow_allowed_or_preservation_proof(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.equal(r.status,200)});await c.preserve([{path:'/read'}],()=>c.http({path:'/read'}));")
        self.plan['acceptanceObligations'][0].update(negativeCase=True, negativeCaseType='UNAUTHORIZED_ACTION')
        self.assert_judged(self.run_binding(source)['results'][0], 'BLOCKED')

    def test_readback_assertion_must_correlate_to_that_read(self):
        self.plan['acceptanceObligations'][0]['evidenceRequirements'].append('PERSISTENCE')
        row = self.run_binding("module.exports={backend:{ONE:async c=>{await c.observe({path:'/read'},async r=>c.equal((await c.http({path:'/private'})).status,401));}}};")['results'][0]
        self.assert_judged(row, 'BLOCKED')

    def test_wrong_role_login_is_observed_failure_not_authorization_pass(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.equal(r.status,200)});", login='/wrong-role')
        row = self.run_binding(source)['results'][0]
        findings = self.assert_judged(row, 'FAIL')
        self.assertEqual('CUSTOMER_CODE', findings[0]['failureOwner'])
        self.assertFalse(any(c[1] == '/allowed' for c in self.server.calls))

    def test_unverified_principal_cannot_use_arbitrary_success(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:r=>c.equal(r.status,200)});", identify=False)
        self.assert_judged(self.run_binding(source)['results'][0], 'BLOCKED')

    def test_unrelated_401_and_500_do_not_prove_authorization(self):
        source = self.authorized("c.equal((await c.http({path:'/unrelated'})).status,401);c.equal((await c.http({path:'/broken'})).status,500);c.equal((await c.http({path:'/allowed',actor:'operator'})).status,200);")
        self.assert_judged(self.run_binding(source)['results'][0], 'BLOCKED')

    def test_unrelated_assertion_in_target_callback_does_not_prove_target(self):
        source = self.authorized("await c.authorize({path:'/allowed',actor:'operator'},{decision:'ALLOW',expect:async r=>c.equal((await c.http({path:'/unrelated'})).status,401)});")
        # The host decision check alone is not the frozen business predicate.
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'BLOCKED')

    def test_nested_bootstrap_http_is_composed_once_without_duplicate_fetch(self):
        self.context = ExecutionContext.from_runtime(SimpleNamespace(workspace=self.root, identity='owned', urls=self.context.urls))
        source = '''module.exports={evidence:{capabilities:{seed:{producer:'LIFECYCLE',operation:'bootstrap',semantic:'initial-state'}},consumers:{ONE:{seed:{semantic:'initial-state',anyOf:['seed']}}}},
        bootstrap:async c=>{await c.observe({path:'/read'},r=>c.equal(r.body.count,0));},
        backend:{ONE:async c=>{const seed=await c.evidence.require('seed');c.equal(seed.value.httpInteractions[0].responseBody.count,0);await c.evidence.require('seed');}}};'''
        self.plan['acceptanceObligations'][0]['evidenceRequirements'].append('PERSISTENCE')
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'PASS')
        self.assertEqual(1, len(row['httpInteractions']))
        self.assertEqual(1, len(self.server.calls))

    def test_cross_binding_source_and_runtime_receipts_are_rejected(self):
        row = self.run_binding("module.exports={backend:{ONE:async c=>{await c.observe({path:'/read'},r=>c.equal(r.body.count,0));}}};")['results'][0]
        self.assert_judged(row, 'PASS')
        for key in ('bindingSha256', 'sourceHash', 'acceptancePlanHash'):
            bad = copy.deepcopy(row)
            bad['caseReceipt']['identity'][key] = 'foreign'
            verdict = judge(bad, self.plan['acceptanceObligations'][0], 'backend', row['caseReceipt']['identity'], row['caseReceipt']['contexts'])
            self.assertEqual('UNVERIFIED', verdict['judgmentState'])
            self.assertEqual('FRAMEWORK', verdict['failureOwner'])
        for key in ('runtimeIdentity', 'scopeId'):
            bad = copy.deepcopy(row)
            bad['caseReceipt']['contexts'][0][key] = 'stale'
            verdict = judge(bad, self.plan['acceptanceObligations'][0], 'backend', row['caseReceipt']['identity'], row['caseReceipt']['contexts'])
            self.assertEqual('UNVERIFIED', verdict['judgmentState'])
        bad = copy.deepcopy(row)
        bad['caseReceipt']['observations'][0]['status'] = 500
        self.assertEqual('UNVERIFIED', read_judgment(bad, self.plan['acceptanceObligations'][0])['judgmentState'])

    def test_real_restart_preserves_edit_without_duplicate_seed(self):
        server = self.server
        context = self.context
        replacements = []
        def restart(layer):
            server.shutdown()
            server.server_close()
            next_server = HTTPServer(('127.0.0.1', 0), fixture.BindingHandler)
            for attr in ('count', 'serial', 'valid', 'calls', 'html'):
                setattr(next_server, attr, getattr(server, attr))
            threading.Thread(target=next_server.serve_forever, daemon=True).start()
            self.addCleanup(next_server.server_close)
            self.addCleanup(next_server.shutdown)
            runtime.urls = {k: 'http://127.0.0.1:%s' % next_server.server_port for k in context.urls}
            runtime.evidence_scope_id = 'after-real-restart'
            replacements.append(next_server.server_port)
            return {'status': 'PASS', 'layer': layer}
        runtime = SimpleNamespace(workspace=self.root, identity='restart-owned', urls=context.urls, restart=restart)
        self.context = ExecutionContext.from_runtime(runtime)
        self.plan['acceptanceObligations'][0].update(negativeCase=True, evidenceRequirements=['BACKEND_API', 'PERSISTENCE'])
        source = "module.exports={backend:{ONE:async c=>{await c.action('edit',{path:'/next'},{expect:r=>c.equal(r.body.count,1)});await c.preserve([{path:'/read'}],()=>c.restart('backend'));}}};"
        row = self.run_binding(source)['results'][0]
        self.assert_judged(row, 'PASS')
        self.assertEqual(1, len(replacements))
        self.assertNotEqual(server.server_port, replacements[0])
        self.assertEqual(2, len(row['caseReceipt']['contexts']))
        self.assertFalse(any(i['status'] >= 400 for i in row['httpInteractions']))

    def test_customer_failure_survives_real_browser_secondary_capture_fault(self):
        self.plan['acceptanceObligations'][0]['evidenceRequirements'] = ['BROWSER']
        preload = self.capture_fault()
        with patch.dict(os.environ, NODE_OPTIONS='--require=' + str(preload)):
            row = self.run_binding("module.exports={validate:{control:async c=>{await c.goto('/');await c.validateControl({css:'#right'});}},browser:{ONE:async c=>{await c.goto('/');await c.expectText({css:'#right'},'Wrong required label');}}};", mode='browser')['results'][0]
        self.assert_judged(row, 'FAIL')
        self.assertIn('controlled capture fault', row['caseReceipt']['diagnostics'][0]['actualResult'])
        self.assertEqual('CUSTOMER_CODE', row['failureOwner'])

    def capture_fault(self):
        preload = self.root / 'capture-fault.cjs'
        preload.write_text('''const p=require('playwright');const launch=p.chromium.launch.bind(p.chromium);
        p.chromium.launch=async options=>{const b=await launch(options);const nc=b.newContext.bind(b);b.newContext=async options=>{const c=await nc(options);const np=c.newPage.bind(c);c.newPage=async()=>{const p=await np();p.screenshot=async()=>{throw Error('controlled capture fault');};return p;};return c;};return b;};''')
        return preload

    def test_executed_browser_without_secondary_capture_is_unverified_not_unexecuted(self):
        self.plan['acceptanceObligations'][0]['evidenceRequirements'] = ['BROWSER']
        source = "const view=async c=>{await c.goto('/');await c.expectText({css:'#right'},'Save');};module.exports={validate:{home:view},browser:{ONE:view}};"
        with patch.dict(os.environ, NODE_OPTIONS='--require=' + str(self.capture_fault())):
            row = self.run_binding(source, mode='browser')['results'][0]
        self.assertEqual(('EXECUTED', 'UNVERIFIED'), (row['executionState'], row['judgmentState']))
        self.assertTrue(row['pageLoads'])
        self.assertFalse(row['screenshotRefs'])

    def test_one_unavailable_producer_cause_retains_all_obligation_accounting(self):
        self.plan['acceptanceObligations'].append(dict(self.plan['acceptanceObligations'][0], obligationId='TWO'))
        source = "const read=async c=>{await c.evidence.require('doc');};const need={doc:{semantic:'document',anyOf:['doc']}};module.exports={evidence:{capabilities:{doc:{producer:'DOCUMENT',semantic:'document',path:'absent.md'}},consumers:{ONE:need,TWO:need}},backend:{ONE:read,TWO:read}};"
        manifest = self.manifest(source, ['ONE', 'TWO'])
        dest = self.output / 'result.json'
        execution = fixture.execute_binding(manifest, self.root, 'backend', self.plan, dest, self.context, 12)
        self.assertEqual('PASS', execution['status'])
        top, summary, rows = aggregate_results(self.plan['acceptanceObligations'], json.loads(dest.read_text()))
        findings = collect_findings(stage3_result={'obligationResults': rows})
        self.assertEqual('BLOCKED', top)
        self.assertEqual(2, summary['requiredBackendObligationsBlocked'])
        self.assertEqual(1, len(findings))
        self.assertEqual(['ONE', 'TWO'], findings[0]['evidence']['affectedObligationIds'])

    def test_host_customer_observation_enters_canonical_findings(self):
        manifest = self.manifest("module.exports={validate:{control:async c=>{await c.goto('/');await c.expectText({css:'#right'},'Wrong');}}};")
        receipt = validate_on_host(manifest, self.root, self.plan, self.output, self.context, 12)
        self.assertEqual('PASS', receipt['status'])
        self.assertEqual(1, len(receipt['findings']))
        self.assertEqual('HOST_READINESS', receipt['findings'][0]['stage'])
        self.assertEqual('CUSTOMER_CODE', receipt['findings'][0]['failureOwner'])


class ContinuationTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.customer, self.context, self.framework = create_fixture(self.root, good=True)

    def test_local_api_adapter_exception_does_not_gate_real_browser_or_visual(self):
        write_json(self.context.parent / 'api.json', {'schemaVersion': 1, 'coveredObligationIds': [], 'command': ['false']})
        result = validation.RealAcceptanceRevalidator(self.context, self.framework, LocalRuntime)(self.customer, self.root / 'initial')
        self.assertEqual('BLOCKED', result['stage3']['status'])
        self.assertEqual('PASS', result['stage4']['status'])
        self.assertEqual('PASS', result['stage5']['status'])
        self.assertTrue(result['stage4']['screenshotRefs'] if 'screenshotRefs' in result['stage4'] else result['stage4']['obligationResults'][0]['screenshotRefs'])
        self.assertEqual('PASS', result['runtimeCleanup']['status'])

    def test_local_framework_exception_accounts_for_cases_and_continues(self):
        with patch.object(validation.api, 'run_backend_acceptance', side_effect=RuntimeError('Local validator defect')):
            result = validation.RealAcceptanceRevalidator(self.context, self.framework, LocalRuntime)(self.customer, self.root / 'initial')
        self.assertEqual('FRAMEWORK_ERROR', result['stage3']['executionState'])
        self.assertEqual(1, result['stage3']['summary']['requiredBackendObligationsBlocked'])
        self.assertEqual('PASS', result['stage4']['status'])
        self.assertEqual('PASS', result['stage5']['status'])

    def test_native_receipt_uncertainty_flows_to_finding_and_independent_continuation(self):
        folder = self.context.parent
        plan = json.loads((folder / 'plan.json').read_text())
        plan['acceptanceObligations'][0]['evidenceRequirements'].append('AUTHORIZATION')
        matrix = json.loads((folder / 'matrix.json').read_text())
        write_json(folder / 'plan.json', plan)
        write_json(folder / 'freeze.json', freeze_manifest('controlled-fixture', plan, matrix, 'PASS'))
        migrate(self.customer, self.context, self.root / 'host')
        result = validation.RealAcceptanceRevalidator(self.context, self.framework, LocalRuntime)(self.customer, self.root / 'initial')
        row = result['stage3']['obligationResults'][0]
        self.assertEqual(('EXECUTED', 'UNVERIFIED'), (row['executionState'], row['judgmentState']))
        self.assertTrue(row['caseReceipt']['observations'])
        self.assertEqual('ACCEPTANCE_ADAPTER', result['findings'][0]['failureOwner'])
        self.assertEqual('PASS', result['stage4']['status'])
        self.assertEqual('PASS', result['stage5']['status'], json.dumps({
            'stage5': result['stage5'], 'findings': result['findings'], 'timings': result['timings']}, indent=2))

    def test_mixed_owner_customer_repair_runs_real_rebuild_and_independent_stages(self):
        path = self.customer / 'backend/server.cjs'
        path.write_text(path.read_text().replace('state.count += 1;', 'state.count += 2;'))
        migrate(self.customer, self.context, self.root / 'host')
        write_json(self.context.parent / 'visual.json', {'command': ['false']})
        initial = validation.RealAcceptanceRevalidator(self.context, self.framework, LocalRuntime)(self.customer, self.root / 'initial')
        self.assertIn('CUSTOMER_CODE', {f['failureOwner'] for f in initial['findings']})
        self.assertGreater(len({f['failureOwner'] for f in initial['findings']}), 1)
        provider = FixtureRepair([fix])
        with patch.object(validation, 'OwnedAcceptanceRuntime', LocalRuntime):
            result = run_bounded_repair(self.customer, initial['findings'], self.root / 'repair', customer_root=self.root,
                provider=provider, framework_root=self.framework, revalidation_context=self.context, initial_validation_result=initial)
        self.assertEqual(1, result['roundsExecuted'])
        self.assertEqual('BLOCKED', result['status'])
        final = result['rounds'][0]['revalidation']
        self.assertEqual('PASS', final['build']['status'])
        self.assertEqual('PASS', final['stage3']['status'])
        self.assertEqual('PASS', final['stage4']['status'])
        self.assertTrue(final['sourceHashVerified'])
        self.assertNotIn('CUSTOMER_CODE', {f['failureOwner'] for f in result['finalRemainingFindings']})

    def test_host_finding_resolves_only_after_same_callback_real_revalidation(self):
        page = self.customer / 'frontend/index.html'
        page.write_text(page.read_text().replace('</body>', '<p id="readiness">Broken</p></body>'))
        source = (FIXTURES / 'counter-bindings.cjs').read_text().replace('await c.validateControl(increase);',
            "await c.validateControl(increase); await c.expectText({css:'#readiness'},'Ready');")
        migrate(self.customer, self.context, self.root / 'host', source)
        initial = validation.RealAcceptanceRevalidator(self.context, self.framework, LocalRuntime)(self.customer, self.root / 'initial')
        self.assertEqual('PASS', initial['stage5']['status'])
        self.assertEqual('OPEN', initial['hostFindingLifecycle'][0]['state'])
        self.assertEqual('HOST_READINESS', initial['findings'][0]['stage'])
        def repair_control(customer):
            path = customer / 'frontend/index.html'
            path.write_text(path.read_text().replace('>Broken<', '>Ready<'))
        provider = FixtureRepair([repair_control])
        with patch.object(validation, 'OwnedAcceptanceRuntime', LocalRuntime):
            result = run_bounded_repair(self.customer, initial['findings'], self.root / 'repair', customer_root=self.root,
                provider=provider, framework_root=self.framework, revalidation_context=self.context, initial_validation_result=initial)
        self.assertEqual('PASS', result['status'], result.get('finalRemainingFindings'))
        self.assertEqual('RESOLVED', result['rounds'][0]['revalidation']['hostFindingLifecycle'][0]['state'])


if __name__ == '__main__':
    unittest.main()
