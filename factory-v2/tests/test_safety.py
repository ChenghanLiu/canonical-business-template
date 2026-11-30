"""Generic scoped receipt accounting and compatibility, without provider calls."""
import base64
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.safety import declarations, preserve, assess_safety
from factory.completeness import assess
from factory.smoke import PlaywrightSmoke
from factory.runner import ROOT, copy_starter, run
from factory.codex_agents import Agent
from test_contracts import REQUIREMENTS, checklist
from test_runner import Builder, Runtime, Smoke, Engineering

URLS = {'backend': 'http://127.0.0.1:32100', 'frontend': 'http://127.0.0.1:32101'}
ENDPOINTS = ['GET /state', 'GET /identity', 'POST /mutate', 'POST /trigger']


def declaration(**values):
    return dict(id='separation', requirement='REQ-001', kind='AUTHORIZATION', operation='ACTION',
                role='REVIEWER', decision='DENY', required=True,
                rule='Personal mutation is reserved for the requester identity', **values)


def attach(name, value):
    return {'name': name, 'body': base64.b64encode(json.dumps(value).encode()).decode()}


def proof(status=403, mutated=False):
    before = {'owner': 'other', 'count': 0, 'enabled': True}
    after = dict(before, count=1) if mutated else before
    rows = []
    for key, seq, method, path, code, data in (
        ('identity', 1, 'GET', '/identity', 200, {'id': 'reader', 'roles': ['REVIEWER']}),
        ('before', 2, 'GET', '/state', 200, before),
        ('attempt', 3, 'POST', '/mutate', status, {}),
        ('after', 4, 'GET', '/state', 200, after)):
        rows.append({'id': key, 'sequence': seq, 'completedSequence': seq, 'request': {'method': method, 'url': URLS['backend'] + path,
                     'authenticated': True, 'authContext': 'same-session'},
                     'response': {'status': code, 'body': json.dumps(data)}})
    event = {'kind': 'safety', 'check': 'separation', 'identity': 'identity', 'before': 'before',
             'attempt': 'attempt', 'after': 'after', 'rolesKey': 'roles', 'stateKeys': ['owner', 'count', 'enabled'],
             'expectedStatus': 403}
    return {'api': {'tests': [{'title': '@REQ-001 separate identities', 'requirementIds': ['REQ-001'],
             'status': 'PASS', 'executed': True,
             'attachments': [attach('http', r) for r in rows] + [attach('safety', event)]}]}}


def unpack(report):
    return [json.loads(base64.b64decode(a['body'])) for a in report['api']['tests'][0]['attachments']]


def repack(report, rows):
    report['api']['tests'][0]['attachments'] = [attach('http', r) for r in rows[:-1]] + [attach('safety', rows[-1])]


class SafetyTests(unittest.TestCase):
    def assess(self, report=None, row=None):
        return assess_safety({'checks': [row or declaration()]}, checklist(), ENDPOINTS,
                            report if report is not None else proof(), URLS)

    def test_independent_roles_no_automatic_management_superset(self):
        self.assertTrue(self.assess()['ok'])
        result = self.assess(proof(200, True))
        self.assertFalse(result['ok'])
        self.assertEqual(result['checks'][0]['actualStatus'], 200)

    def test_explicit_allow_requires_real_success(self):
        row = declaration()
        row['decision'] = 'ALLOW'
        report = proof(200, True)
        rows = unpack(report)
        rows[-1]['expectedStatus'] = 200
        repack(report, rows)
        self.assertTrue(self.assess(report, row)['ok'])
        self.assertFalse(self.assess(proof(), row)['ok'])

    def test_explicit_deny_and_unchanged_state(self):
        self.assertEqual(self.assess()['checks'][0]['status'], 'PASS')
        result = self.assess(proof(mutated=True))
        self.assertEqual(result['status'], 'FAIL')
        self.assertIn('changed', result['checks'][0]['error'])
        self.assertNotEqual(result['checks'][0]['stateBefore'], result['checks'][0]['stateAfter'])

    def test_unspecified_not_verified_never_inferred_from_missing_role(self):
        row = declaration()
        row.update(decision='UNSPECIFIED', required=False, rule='Role inheritance is not specified')
        result = self.assess({}, row)
        self.assertTrue(result['ok'])
        self.assertEqual((result['status'], result['verified']), ('NOT VERIFIED', 0))
        row['required'] = True
        self.assertFalse(self.assess({}, row)['ok'])

    def test_not_applicable_explicit_reason_no_executed_claim(self):
        row = declaration()
        row.update(decision='NOT_APPLICABLE', required=False, rule='No personal records in the cited scope')
        result = self.assess({}, row)
        self.assertEqual((result['checks'][0]['status'], result['verified']), ('NOT APPLICABLE', 0))
        self.assertEqual(result['status'], 'NOT APPLICABLE')

    def test_missing_skipped_or_browser_evidence_is_not_verified_and_blocks(self):
        for variant in ('missing', 'unexecuted', 'browser'):
            report = proof()
            if variant == 'missing':
                report = {}
            elif variant == 'unexecuted':
                report['api']['tests'][0]['executed'] = False
            else:
                report['browser'] = report.pop('api')
            result = self.assess(report)
            self.assertEqual(result['checks'][0]['status'], 'NOT VERIFIED')
            self.assertFalse(result['ok'])

    def test_executed_assertion_failure_retains_mutation_details(self):
        report = proof(mutated=True)
        report['api']['tests'][0]['status'] = 'FAIL'
        result = self.assess(report)
        self.assertFalse(result['ok'])
        self.assertEqual(result['checks'][0]['stateAfter']['count'], 1)

    def test_failed_test_without_helper_event_is_not_silent_pass(self):
        report = proof()
        report['api']['tests'][0]['status'] = 'FAIL'
        report['api']['tests'][0]['attachments'].pop()
        self.assertEqual(self.assess(report)['checks'][0]['failureClass'], 'EXECUTED_ASSERTION_FAILURE')

    def test_identity_must_have_exact_role_array_and_same_credentials(self):
        for mutation in ('role', 'string', 'credential', 'late'):
            report = proof()
            rows = unpack(report)
            if mutation == 'role':
                rows[0]['response']['body'] = json.dumps({'roles': ['REQUESTER']})
            elif mutation == 'string':
                rows[0]['response']['body'] = json.dumps({'roles': 'REVIEWER'})
            elif mutation == 'credential':
                rows[0]['request']['authContext'] = 'different-session'
            else:
                rows[0]['completedSequence'] = 10
            repack(report, rows)
            self.assertFalse(self.assess(report)['ok'], mutation)

    def test_unauthenticated_actual_denial(self):
        row, report = declaration(), proof(401)
        row['role'] = ''
        rows = unpack(report)
        rows[2]['request'].update(authenticated=False, authContext=None)
        rows[-1]['expectedStatus'] = 401
        repack(report, rows)
        self.assertTrue(self.assess(report, row)['ok'])
        rows[2]['request']['authenticated'] = True
        repack(report, rows)
        self.assertFalse(self.assess(report, row)['ok'])

    def test_generic_validation_error_is_not_role_denial(self):
        report = proof(400)
        rows = unpack(report)
        rows[-1]['expectedStatus'] = 400
        repack(report, rows)
        self.assertFalse(self.assess(report)['ok'])

    def test_foreign_origin_unknown_endpoint_method_or_order_rejected(self):
        for name in ('origin', 'endpoint', 'method', 'sequence', 'resource', 'read-session'):
            report, rows = proof(), unpack(proof())
            if name == 'origin':
                rows[2]['request']['url'] = 'https://outside.example/mutate'
            elif name == 'endpoint':
                rows[2]['request']['url'] = URLS['backend'] + '/unsupported'
            elif name == 'method':
                rows[2]['request']['method'] = 'GET'
            elif name == 'sequence':
                rows[3]['sequence'] = 1
            elif name == 'resource':
                rows[3]['request']['url'] = URLS['backend'] + '/identity'
            else:
                rows[3]['request']['authContext'] = 'other-reader'
            repack(report, rows)
            self.assertFalse(self.assess(report)['ok'], name)

    def test_requirement_traceability(self):
        row = declaration()
        row['requirement'] = 'REQ-UNKNOWN'
        self.assertFalse(self.assess(row=row)['ok'])
        report = proof()
        report['api']['tests'][0]['requirementIds'] = []
        self.assertFalse(self.assess(report)['ok'])

    def test_readback_that_overlaps_mutation_is_not_state_proof(self):
        report, rows = proof(), unpack(proof())
        rows[1]['completedSequence'] = 4
        repack(report, rows)
        self.assertFalse(self.assess(report)['ok'])

    def test_duplicate_or_corrupt_receipts_fail_closed(self):
        for corrupt in (False, True):
            report = proof()
            attachments = report['api']['tests'][0]['attachments']
            attachments.append({'name': 'http', 'body': 'not base64'} if corrupt else deepcopy(attachments[0]))
            self.assertFalse(self.assess(report)['ok'])

    def test_declared_safety_cannot_be_downgraded_between_smoke_batches(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            source = copy_starter(Path(folder) / 'source')
            path = source / 'frontend/smoke/safety-checks.json'
            path.write_text(json.dumps({'checks': [declaration()]}))
            smoke = PlaywrightSmoke(source)
            path.write_text('{"checks": []}')
            with patch('factory.smoke.assess', return_value={'ok': True}):
                result = smoke.complete(checklist(), REQUIREMENTS, ENDPOINTS, {}, URLS, Path(folder) / 'out')
            self.assertEqual(result['safety']['status'], 'FAIL')
            self.assertFalse(result['ok'])

    def test_state_keys_must_exist_in_real_json_readback(self):
        report = proof()
        rows = unpack(report)
        rows[-1]['stateKeys'] = ['invented']
        repack(report, rows)
        self.assertFalse(self.assess(report)['ok'])

    def test_wrapped_dtos_select_real_identity_and_durable_state(self):
        report, rows = proof(), unpack(proof())
        for r in (rows[0], rows[1], rows[3]):
            r['response']['body'] = json.dumps({'data': json.loads(r['response']['body'])})
        rows[-1].update(identityPath=['data'], statePath=['data'])
        repack(report, rows)
        self.assertTrue(self.assess(report)['ok'])
        rows[-1]['statePath'] = ['data'] * 5
        repack(report, rows)
        self.assertFalse(self.assess(report)['ok'])

    def test_cross_workflow_trigger_and_observable_dependency(self):
        row, report = declaration(), proof(409)
        row['kind'] = 'INVARIANT'
        row['rule'] = 'Disabling an allocated resource blocks future use'
        rows = unpack(report)
        for r, seq in zip(rows[1:4], (5, 6, 7)):
            r['sequence'] = r['completedSequence'] = seq
        for r in (rows[1], rows[3]):
            r['response']['body'] = json.dumps({'enabled': False})
        initial = deepcopy(rows[1])
        initial.update(id='initial', sequence=2, completedSequence=2)
        initial['response']['body'] = json.dumps({'enabled': True})
        trigger = deepcopy(rows[2])
        trigger.update(id='trigger', sequence=3, completedSequence=3)
        trigger['request']['url'] = URLS['backend'] + '/trigger'
        trigger['response']['status'] = 200
        rows[-1].update(initial='initial', trigger='trigger', expectedStatus=409, stateKeys=['enabled'])
        rows = rows[:-1] + [initial, trigger, rows[-1]]
        repack(report, rows)
        self.assertTrue(self.assess(report, row)['ok'])
        initial['response']['body'] = json.dumps({'enabled': False})
        repack(report, rows)
        self.assertFalse(self.assess(report, row)['ok'])

    def test_legacy_absence_has_no_new_pass_claim_or_gate(self):
        self.assertEqual(assess_safety(None, [], [], {}, {})['status'], 'NOT VERIFIED')
        self.assertTrue(assess_safety(None, [], [], {}, {})['ok'])

    def test_declaration_limits_validation_and_immutable_truth(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            path = Path(folder) / 'safety-checks.json'
            self.assertIsNone(declarations(path))
            baseline = {'checks': [declaration()]}
            path.write_text(json.dumps(baseline))
            self.assertEqual(declarations(path), baseline)
            for field, value in (('decision', 'ALLOW'), ('required', False), ('role', 'REQUESTER')):
                current = deepcopy(baseline)
                current['checks'][0][field] = value
                with self.assertRaises(ValueError):
                    preserve(baseline, current)
            with self.assertRaises(ValueError):
                preserve(baseline, None)
            for invalid in ({'checks': [declaration()] * 13}, {'checks': [declaration()] * 2},
                            {'checks': [dict(declaration(), decision='NOT_APPLICABLE')]}, {'checks': [{}]}):
                path.write_text(json.dumps(invalid))
                with self.assertRaises(ValueError):
                    declarations(path)

    def test_existing_floor_cannot_be_weakened_by_safety_pass(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            source = copy_starter(Path(folder) / 'source')
            smoke = PlaywrightSmoke(source)
            with patch('factory.smoke.assess', return_value={'ok': False, 'missing': {'operations': ['proof']}}):
                result = smoke.complete(checklist(), REQUIREMENTS, ENDPOINTS, proof(), URLS, Path(folder) / 'out')
            self.assertFalse(result['ok'])
            self.assertEqual(result['missing'], {'operations': ['proof']})

    def test_missing_required_safety_blocks_existing_floor_pass(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            source = copy_starter(Path(folder) / 'source')
            (source / 'frontend/smoke/safety-checks.json').write_text(json.dumps({'checks': [declaration()]}))
            smoke = PlaywrightSmoke(source)
            with patch('factory.smoke.assess', return_value={'ok': True}):
                result = smoke.complete(checklist(), REQUIREMENTS, ENDPOINTS, {}, URLS, Path(folder) / 'out')
            self.assertFalse(result['ok'])
            self.assertEqual(result['safety']['status'], 'NOT VERIFIED')

    def test_safety_attachment_does_not_poison_legacy_functional_parser(self):
        result = assess({}, ENDPOINTS, {'roles': [], 'coreWorkflows': [], 'protectedFamilies': []}, proof(), URLS)
        self.assertEqual(result['invalidEvidence'], [])
        self.assertFalse(result['ok'])  # Missing positive endpoints remain missing.
        self.assertIn('POST /mutate', result['missing']['endpoints'])

    def test_fixer_receives_actionable_state_evidence_without_extra_rounds(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            path = Path(folder)
            req = path / 'requirements.md'
            req.write_text(REQUIREMENTS)
            smoke = Smoke(None)
            finding = self.assess(proof(mutated=True))
            smoke.complete = Mock(side_effect=[{'ok': False, 'safety': finding}, {'ok': True}, {'ok': True}])
            fixer = Mock()
            fixer.usage = []
            with patch('factory.runner.preflight'):
                result = run(req, path / 'run', Builder(), fixer=fixer, engineering=Engineering(),
                             runtime_factory=lambda *a: Runtime(None, None), smoke_factory=lambda *a: smoke)
            self.assertEqual(result['status'], 'PASS', result.get('error'))
            self.assertEqual(result['repairRounds'], 1)
            failures = fixer.fix.call_args.args[3]
            row = failures['completeness']['safety']['checks'][0]
            self.assertEqual(row['requirement'], 'REQ-001')
            self.assertEqual(row['stateBefore']['count'], 0)
            self.assertEqual(row['stateAfter']['count'], 1)
            self.assertEqual(result['provider'], [])

    def test_two_round_budget_still_bounds_safety_findings(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            path = Path(folder)
            req = path / 'requirements.md'
            req.write_text(REQUIREMENTS)
            smoke, fixer = Smoke(None), Mock()
            fixer.usage = []
            smoke.complete = Mock(return_value={'ok': False, 'safety': self.assess(proof(mutated=True))})
            runtime = Runtime(None, None)
            with patch('factory.runner.preflight'):
                result = run(req, path / 'run', Builder(), fixer=fixer, engineering=Engineering(),
                             runtime_factory=lambda *a: runtime, smoke_factory=lambda *a: smoke)
            self.assertEqual((result['status'], result['repairRounds'], fixer.fix.call_count), ('FAIL', 2, 2))

    def test_effective_prompt_priority_and_no_new_model_role(self):
        text = Agent(Mock()).prompt('builder', REQUIREMENTS, checklist())
        self.assertLess(text.index('ADMIN IS NOT AUTOMATICALLY'), text.index('Architecture:'))
        self.assertIn('UNSPECIFIED', text)
        self.assertIn('safetyCheck', text)
        self.assertIn('trusted server identity', text)


if __name__ == '__main__':
    unittest.main()
