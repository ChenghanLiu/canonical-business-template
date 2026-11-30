"""Deterministic functional-floor sets plus the unchanged repair lifecycle."""
import base64
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from factory.checklist import extract_checklist
from factory.completeness import assess
from factory.endpoints import inventory, match_endpoint
from factory.operations import explicit_operations
from factory.runner import ROOT, run
from factory.smoke import PlaywrightSmoke
from test_contracts import REQUIREMENTS
from test_runner import Builder, Engineering, Fixer, Runtime, Smoke

URLS = {'backend': 'http://127.0.0.1:1234', 'frontend': 'http://127.0.0.1:1235'}
EMPTY = {'coreWorkflows': [], 'roles': [], 'protectedFamilies': []}
ENDPOINTS = ['GET /api/items', 'POST /api/items', 'PUT /api/items/{id}', 'DELETE /api/items/{id}']


def attachment(name, data):
    return {'name': name, 'body': base64.b64encode(json.dumps(data).encode()).decode()}


def http(key, method='GET', path='/api/items', status=200, authenticated=False):
    return attachment('http', {'id': key, 'request': {'method': method, 'url': URLS['backend'] + path,
                      'authenticated': authenticated}, 'response': {'status': status}})


def event(kind, **kwargs):
    return attachment('functional', {'kind': kind, **kwargs})


def report(*attachments, status='PASS', executed=True):
    return {'tests': [{'title': '@REQ-001 @REQ-002 many tags', 'requirementIds': ['REQ-001', 'REQ-002'],
                       'status': status, 'executed': executed, 'attachments': list(attachments)}]}


def full_evidence():
    events = []
    for op, method in [('CREATE', 'POST'), ('READ', 'GET'), ('UPDATE', 'PUT'), ('DELETE', 'DELETE')]:
        path = '/api/items/17' if method in ('PUT', 'DELETE') else '/api/items'
        events.extend([http(op, method, path), event('operation', requirement='REQ-001', operation=op, httpId=op)])
    ui = [event('ui-action', requirement='REQ-001', operation=op, hook=op, visible=True, enabled=True, actionable=True)
          for op in ('CREATE', 'UPDATE', 'DELETE')]
    ui.append(event('ui-mutation', requirement='REQ-001', operation='CREATE', hook='CREATE',
                    request={'method': 'POST', 'url': URLS['frontend'] + '/api/items'}, response={'status': 200}))
    return {'api': report(*events), 'browser': report(*ui)}


class OperationTests(unittest.TestCase):
    def extract(self, text):
        return explicit_operations(extract_checklist(text), text)

    def test_literal_crud_and_read_only(self):
        self.assertEqual(self.extract('1. 新增、修改、删除和查询充电站')['REQ-001'], ['CREATE', 'READ', 'UPDATE', 'DELETE'])
        self.assertEqual(self.extract('1. 查看公告')['REQ-001'], ['READ'])

    def test_management_and_ambiguous_prose_invent_nothing(self):
        for value in ('公告管理', '预约管理', '审核管理', '适当的操作和相关功能', '业务流程应保持合理', '用户可以对异常记录进行管理'):
            self.assertEqual(self.extract('1. ' + value)['REQ-001'], [])

    def test_review_and_fill_are_bounded_action_update(self):
        self.assertEqual(self.extract('1. 审核订单并填写审核意见')['REQ-001'], ['UPDATE', 'ACTION'])

    def test_negation_noun_uses_and_scope_are_not_crud(self):
        self.assertEqual(self.extract('1. 不要求创建外部账号')['REQ-001'], [])
        self.assertEqual(self.extract('1. 查看系统发布的公告和设备维护通知')['REQ-001'], ['READ'])
        self.assertEqual(self.extract('1. 查看记录，并对异常记录、取消记录及过期记录进行管理')['REQ-001'], ['READ'])
        text = '1. 查询记录\n\n## 三、实现边界说明\n\n1. 通过正常业务操作创建模拟数据\n\n## 下一部分\n\n1. 删除记录'
        self.assertEqual(self.extract(text), {'REQ-001': ['READ'], 'REQ-002': [], 'REQ-003': ['DELETE']})

    def test_reservation_not_mandatory_and_checklist_unchanged(self):
        text = '1. 服务\n   用户可以对已预约或当前空闲的资源发起操作，并在操作完成后结束操作。'
        rows = extract_checklist(text)
        self.assertEqual(explicit_operations(rows, text), {'REQ-001': ['ACTION']})
        self.assertEqual(set(rows[0]), {'id', 'line', 'text'})

    def test_automatic_system_effect_does_not_require_a_phantom_ui_button(self):
        self.assertEqual(self.extract('1. 系统自动创建历史记录，用户可以查看记录。')['REQ-001'], ['READ'])

    def test_fenced_scope_example_does_not_hide_real_operations(self):
        text = '1. 查看记录\n\n```markdown\n## 实现边界说明\n```\n\n2. 删除记录'
        self.assertEqual(self.extract(text), {'REQ-001': ['READ'], 'REQ-002': ['DELETE']})


class EndpointTests(unittest.TestCase):
    def test_deterministic_filter_all_business_namespaces_and_auth(self):
        rows = [{'method': method, 'path': path} for method, path in (
            ('GET', '/api/items'), ('POST', '/api/auth/login'), ('PUT', '/business/{key}'),
            ('GET', '/actuator/health'), ('GET', '/v3/api-docs'), ('GET', '/v3/api-docs.yaml'),
            ('GET', '/swagger-ui/index.html'), ('GET', '/error'), ('OPTIONS', '/api/items'))]
        expected = ['GET /api/items', 'POST /api/auth/login', 'PUT /business/{key}']
        self.assertEqual(inventory(rows), expected)
        self.assertEqual(inventory(list(reversed(rows)) + rows), expected)

    def test_concrete_id_query_and_literal_precedence(self):
        endpoints = ['GET /api/items/{id}', 'GET /api/items/roles']
        self.assertEqual(match_endpoint(endpoints, 'GET', URLS['backend'] + '/api/items/17?q=x'), endpoints[0])
        self.assertEqual(match_endpoint(endpoints, 'GET', URLS['backend'] + '/api/items/roles'), endpoints[1])
        self.assertIsNone(match_endpoint(endpoints, 'POST', URLS['backend'] + '/api/items/17'))

    def test_missing_malformed_unsupported_inventory_fails_visibly(self):
        for rows in ([], {}, [{'method': 'GET', 'path': '/api/*'}], [{'method': 'GET'}]):
            with self.assertRaises(RuntimeError):
                inventory(rows)
        with self.assertRaises(RuntimeError):
            match_endpoint(['GET /api/{id}', 'GET /api/{name}'], 'GET', '/api/17')

    def test_38_generated_17_executed_missing_21_not_strings(self):
        endpoints = ['GET /api/item-' + str(i) for i in range(38)]
        reports = {'api': report(*(http(str(i), path='/api/item-' + str(i)) for i in range(17)))}
        result = assess({}, endpoints, EMPTY, reports, URLS)
        self.assertFalse(result['ok'])
        self.assertEqual((result['businessEndpoints'], result['executedEndpoints'], len(result['missing']['endpoints'])), (38, 17, 21))
        reports['api']['tests'][0]['title'] += ' GET /api/item-18'
        self.assertEqual(len(assess({}, endpoints, EMPTY, reports, URLS)['missing']['endpoints']), 21)
        reports = {'api': report(*(http(str(i), path='/api/item-' + str(i)) for i in range(38)))}
        self.assertTrue(assess({}, endpoints, EMPTY, reports, URLS)['ok'])


class CompletenessTests(unittest.TestCase):
    operations = {'REQ-001': ['CREATE', 'READ', 'UPDATE', 'DELETE']}

    def test_read_only_and_many_ids_fail_missing_operations(self):
        reports = {'api': report(http('r'), event('operation', requirement='REQ-001', operation='READ', httpId='r'))}
        result = assess(self.operations, ENDPOINTS, EMPTY, reports, URLS)
        self.assertEqual(result['missing']['operations'], [['REQ-001', op] for op in ('CREATE', 'DELETE', 'UPDATE')])
        self.assertFalse(result['ok'])

    def test_all_operations_http_and_ui_proven(self):
        self.assertTrue(assess(self.operations, ENDPOINTS, EMPTY, full_evidence(), URLS)['ok'])

    def test_false_create_no_mutation_cross_origin_failed_or_missing_http(self):
        for evidence in (http('x'), http('x', 'POST', status=403), http('other', 'POST')):
            reports = {'api': report(evidence, event('operation', requirement='REQ-001', operation='CREATE', httpId='x'))}
            result = assess({'REQ-001': ['CREATE']}, ENDPOINTS, EMPTY, reports, URLS)
            self.assertTrue(result['invalidEvidence'])
        external = json.loads(base64.b64decode(http('x', 'POST')['body']))
        external['request']['url'] = 'https://external.invalid/api/items'
        result = assess({'REQ-001': ['CREATE']}, ENDPOINTS, EMPTY,
                        {'api': report(attachment('http', external), event('operation', requirement='REQ-001', operation='CREATE', httpId='x'))}, URLS)
        self.assertTrue(result['invalidEvidence'])

    def test_heading_only_ui_and_hidden_disabled_controls_cannot_satisfy_mutations(self):
        for ui in (report(), report(event('ui-action', requirement='REQ-001', operation='CREATE', hook='heading',
                                          visible=True, enabled=True, actionable=False)),
                   report(event('ui-action', requirement='REQ-001', operation='CREATE', hook='button',
                                visible=False, enabled=False, actionable=True))):
            reports = full_evidence()
            reports['browser'] = ui
            result = assess(self.operations, ENDPOINTS, EMPTY, reports, URLS)
            self.assertFalse(result['ok'])
            self.assertEqual(len(result['missing']['uiActions']), 3)

    def test_happy_only_missing_rejection_and_real_expected_rejection(self):
        expected = {**EMPTY, 'coreWorkflows': ['processing']}
        reports = {'api': report(http('r'), http('c', 'POST'), event('happy', workflow='processing', httpIds=['r', 'c']))}
        self.assertEqual(assess({}, ENDPOINTS[:2], expected, reports, URLS)['missing']['rejectedPaths'], ['processing'])
        reports['api']['tests'][0]['attachments'] += [http('bad', 'POST', status=409),
            event('rejection', workflow='processing', httpId='bad', expectedStatus=409)]
        self.assertTrue(assess({}, ENDPOINTS[:2], expected, reports, URLS)['ok'])
        for status, executed in [('FAIL', True), ('PASS', False), ('skipped', True)]:
            altered = deepcopy(reports)
            altered['api']['tests'][0].update(status=status, executed=executed)
            self.assertFalse(assess({}, ENDPOINTS[:2], expected, altered, URLS)['ok'])

    def test_server_error_or_wrong_status_is_not_business_rejection(self):
        for status, expected in ((500, 500), (200, 409), (403, 409), (429, 429)):
            result = assess({}, ['POST /api/items'], {**EMPTY, 'coreWorkflows': ['x']}, {'api': report(
                http('bad', 'POST', status=status), event('rejection', workflow='x', httpId='bad', expectedStatus=expected))}, URLS)
            self.assertTrue(result['invalidEvidence'])

    def test_authenticated_role_denial_and_role_navigation_sets(self):
        expected = {**EMPTY, 'roles': ['USER', 'ADMIN'], 'protectedFamilies': ['admin']}
        reports = {'api': report(http('ok', 'POST'), http('no', 'POST', status=403, authenticated=True),
                                event('denial', family='admin', role='USER', httpId='no')),
                   'browser': report(event('ui-role', role='USER', visible=['user-menu'], hidden=['admin-menu']),
                                     event('ui-role', role='ADMIN', visible=['admin-menu'], hidden=['user-menu']))}
        self.assertTrue(assess({}, ['POST /api/items'], expected, reports, URLS)['ok'])
        reports['api'] = report(http('ok', 'POST'), http('no', 'POST', status=401), event('denial', family='admin', role='USER', httpId='no'))
        self.assertFalse(assess({}, ['POST /api/items'], expected, reports, URLS)['ok'])

    def test_declared_expectations_cannot_disappear(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            source = Path(folder)
            (source / 'frontend/smoke').mkdir(parents=True)
            path = source / 'frontend/smoke/expectations.json'
            path.write_text(json.dumps({**EMPTY, 'coreWorkflows': ['process']}))
            smoke = PlaywrightSmoke(source)
            smoke.complete([], '', ['GET /api/items'], {'api': report(http('a'))}, URLS, source / 'first')
            path.write_text(json.dumps(EMPTY))
            result = smoke.complete([], '', ['GET /api/items'], {'api': report(http('a'))}, URLS, source / 'second')
            self.assertFalse(result['ok'])
            self.assertIn('removed', result['error'])


class CompletenessRepairTests(unittest.TestCase):
    def test_concrete_missing_sets_use_same_fixer_and_one_owned_runtime(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            root = Path(folder)
            req = root / 'input.md'
            req.write_text(REQUIREMENTS)
            fixer, runtime, smoke = Fixer(), Runtime(None, None), Smoke(None)
            def complete(*args):
                return {'ok': fixer.calls > 0, 'missing': {'endpoints': [] if fixer.calls else ['DELETE /api/items/{id}']}}
            smoke.complete = complete
            with patch('factory.runner.preflight'):
                result = run(req, root / 'run', Builder(), fixer=fixer, engineering=Engineering(),
                             runtime_factory=lambda *a: runtime, smoke_factory=lambda *a: smoke)
            self.assertEqual((result['status'], fixer.calls, runtime.starts, runtime.rebuilds), ('PASS', 1, 1, 1))
            evidence = json.loads((root / 'run/repair-1/failures.json').read_text())
            self.assertEqual(evidence['completeness']['missing']['endpoints'], ['DELETE /api/items/{id}'])

    def test_inventory_tool_failure_never_consumes_customer_budget(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            root = Path(folder)
            req = root / 'input.md'
            req.write_text(REQUIREMENTS)
            fixer, runtime = Fixer(), Runtime(None, None)
            runtime.endpoints = lambda: (_ for _ in ()).throw(RuntimeError('Docker exec failed'))
            with patch('factory.runner.preflight'):
                result = run(req, root / 'run', Builder(), fixer=fixer, engineering=Engineering(),
                             runtime_factory=lambda *a: runtime, smoke_factory=lambda *a: Smoke(None))
            self.assertEqual((result['status'], fixer.calls, runtime.stops), ('FAIL', 0, 1))

    def test_new_layer_has_no_agents_graphs_or_runtime_per_endpoint(self):
        for name in ('operations.py', 'endpoints.py', 'completeness.py'):
            text = (ROOT / 'factory' / name).read_text()
            for forbidden in ('BindingAuthor', 'CodexPlanner', 'WorkflowState', 'state_graph', 'provider.invoke', 'runtime.start'):
                self.assertNotIn(forbidden, text)
        provider = (ROOT / 'factory/provider.py').read_text()
        self.assertNotIn("'planner'", provider)
        self.assertIn('repair_limit=2', (ROOT / 'factory/runner.py').read_text())
