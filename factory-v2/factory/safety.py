"""Bounded optional authorization/state receipts alongside the unchanged Floor."""
import json
from .evidence import attachment_json
from .endpoints import match_endpoint
from .completeness import METHODS, REJECTIONS
from urllib.parse import urlsplit

MUTATIONS = {name: methods for name, methods in METHODS.items() if name != 'READ'}


def declarations(path):
    if not path.exists():
        return None
    if path.is_symlink() or path.stat().st_size > 32768:
        raise ValueError('Bounded non-symlink safety-checks.json required')
    value = json.loads(path.read_text())
    if not isinstance(value, dict) or set(value) != {'checks'} or not isinstance(value['checks'], list) or len(value['checks']) > 12:
        raise ValueError('safety-checks.json requires at most 12 checks')
    seen = set()
    for row in value['checks']:
        if not isinstance(row, dict) or set(row) != {'id', 'requirement', 'kind', 'operation', 'role', 'decision', 'required', 'rule'}:
            raise ValueError('Invalid safety declaration fields')
        if any(not isinstance(row[k], str) or not 0 < len(row[k]) <= limit for k, limit in
               (('id', 80), ('requirement', 80), ('rule', 600))):
            raise ValueError('Bounded id/requirement/rule required')
        if row['id'] in seen or row['kind'] not in ('AUTHORIZATION', 'INVARIANT') or row['operation'] not in MUTATIONS:
            raise ValueError('Duplicate check or invalid kind/operation')
        if not isinstance(row['role'], str) or len(row['role']) > 80 or type(row['required']) is not bool:
            raise ValueError('Invalid role/required declaration')
        if row['decision'] not in ('ALLOW', 'DENY', 'UNSPECIFIED', 'NOT_APPLICABLE'):
            raise ValueError('Explicit allow/deny/unspecified/not-applicable decision required')
        if row['decision'] == 'NOT_APPLICABLE' and row['required']:
            raise ValueError('Required checks cannot be declared not applicable')
        seen.add(row['id'])
    return value


def preserve(before, after):
    if before is not None:
        current = {r['id']: r for r in (after or {}).get('checks', [])}
        if any(current.get(r['id']) != r for r in before['checks']):
            raise ValueError('Previously declared safety truth removed or changed')


def assess_safety(declared, checklist, endpoints, reports, urls):
    if declared is None or not declared['checks']:
        return {'ok': True, 'status': 'NOT VERIFIED', 'checks': [],
                'limitation': 'No declarations; authorization/invariant completeness is not verified'}
    origins = {urlsplit(u)._replace(path='', query='', fragment='').geturl() for u in urls.values()}
    ids = {r['id'] for r in checklist}
    evidence, failed, errors = {}, {}, []

    def http(rows, key, read=False):
        r = rows[key]
        req, resp = r['request'], r['response']
        if (type(r.get('sequence')) is not int or type(r.get('completedSequence')) is not int
                or not 0 < r['sequence'] <= r['completedSequence']):
            raise ValueError('Actual ordered request/completion receipts required')
        u = urlsplit(req['url'])
        if u._replace(path='', query='', fragment='').geturl() not in origins or not match_endpoint(endpoints, req['method'], req['url']):
            raise ValueError('Not an inventoried owned-runtime request')
        if read and (req['method'] != 'GET' or not 200 <= resp['status'] < 300):
            raise ValueError('Successful real GET readback required')
        return r

    def body(row):
        if row['response'].get('bodyFormat', 'json') != 'json':
            raise ValueError('Safety readback response is not valid JSON')
        return json.loads(row['response']['body'])

    def wrapped(value, path):
        if not isinstance(path, list) or len(path) > 4 or any(not isinstance(k, str) or not 0 < len(k) <= 80 for k in path):
            raise ValueError('Bounded DTO wrapper keys required')
        for key in path:
            value = value[key]
        return value

    def select(row, keys, path):
        value = body(row)
        value = wrapped(value, path)
        if not isinstance(keys, list) or not 1 <= len(keys) <= 16 or any(not isinstance(k, str) for k in keys):
            raise ValueError('Select 1-16 actual readback DTO keys')
        return {k: value[k] for k in keys}

    for layer, report in reports.items():
        for test in report.get('tests', []):
            if layer != 'api' or test.get('executed') is not True:
                continue
            rows, events = {}, []
            try:
                for a in test.get('attachments', []):
                    if a.get('name') not in ('http', 'safety'):
                        continue
                    row = attachment_json(a)
                    if a['name'] == 'http':
                        if row['id'] in rows:
                            raise ValueError('Duplicate HTTP receipt')
                        rows[row['id']] = row
                    elif row.get('kind') == 'safety':
                        events.append(row)
                for event in events:
                    key = event['check']
                    if key in evidence:
                        raise ValueError('Duplicate safety proof')
                    evidence[key] = (event, rows, test)
                if test.get('status') != 'PASS':
                    for req in test.get('requirementIds', []):
                        failed.setdefault(req, []).append(test['title'])
            except (KeyError, TypeError, ValueError) as exc:
                errors.append({'test': test['title'], 'reason': str(exc)})
    results = []
    for check in declared['checks']:
        result = dict(check, status='NOT VERIFIED', failureClass='MISSING_EVIDENCE')
        try:
            if check['requirement'] not in ids:
                raise ValueError('Unknown requirement')
            if check['decision'] == 'NOT_APPLICABLE':
                result.update(status='NOT APPLICABLE', failureClass=None)
            elif check['decision'] == 'UNSPECIFIED':
                result['failureClass'] = 'UNSPECIFIED_PERMISSION'
            elif check['id'] not in evidence:
                if check['requirement'] in failed:
                    result.update(status='FAIL', failureClass='EXECUTED_ASSERTION_FAILURE',
                                  tests=failed[check['requirement']])
            else:
                event, rows, test = evidence[check['id']]
                if check['requirement'] not in test.get('requirementIds', []):
                    raise ValueError('Tagged test required')
                before, attempt, after = [http(rows, event[k], k != 'attempt') for k in ('before', 'attempt', 'after')]
                if not before['completedSequence'] < attempt['sequence'] or not attempt['completedSequence'] < after['sequence']:
                    raise ValueError('Readback must bracket the mutation')
                if before['request']['url'] != after['request']['url'] or before['request'].get('authContext') != after['request'].get('authContext'):
                    raise ValueError('Readbacks must observe the same resource/session')
                if attempt['request']['method'] not in MUTATIONS[check['operation']]:
                    raise ValueError('Mutation method incompatible with declared operation')
                if check['role']:
                    principal = http(rows, event['identity'], True)
                    if (principal['request'].get('authenticated') is not True or attempt['request'].get('authenticated') is not True
                            or not principal['request'].get('authContext') or principal['request']['authContext'] != attempt['request'].get('authContext') or principal['completedSequence'] >= attempt['sequence']):
                        raise ValueError('Identity and mutation must share actual credentials')
                    identity = wrapped(body(principal), event.get('identityPath', []))
                    actual_roles = identity[event['rolesKey']]
                    if not isinstance(actual_roles, list) or any(not isinstance(r, str) for r in actual_roles) or check['role'] not in actual_roles:
                        raise ValueError('Declared role absent from actual server identity')
                elif attempt['request'].get('authenticated') or attempt['request'].get('authContext'):
                    raise ValueError('Unauthenticated case sent credentials')
                path = event.get('statePath', [])
                b, a = select(before, event['stateKeys'], path), select(after, event['stateKeys'], path)
                status = attempt['response']['status']
                result.update(test=test['title'], actualStatus=status, stateBefore=b, stateAfter=a,
                              request=attempt['request'], expected=check['decision'])
                if check['decision'] == 'DENY':
                    if status not in REJECTIONS or status != event['expectedStatus']:
                        raise ValueError('Expected actual business/auth rejection missing')
                    if check['kind'] == 'AUTHORIZATION' and status not in ((403, 404) if check['role'] else (401, 403)):
                        raise ValueError('Authorization requires role/unauthenticated denial, not a generic validation error')
                    if json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True):
                        raise ValueError('Denied mutation changed observable business state')
                elif not 200 <= status < 300 or status != event['expectedStatus']:
                    raise ValueError('Explicit allow not observed')
                if check['kind'] == 'INVARIANT':
                    initial, trigger = http(rows, event['initial'], True), http(rows, event['trigger'])
                    if initial['request']['url'] != before['request']['url'] or initial['request'].get('authContext') != before['request'].get('authContext'):
                        raise ValueError('Initial and downstream readbacks must observe the same resource/session')
                    if (not initial['completedSequence'] < trigger['sequence'] or not trigger['completedSequence'] < before['sequence']
                            or trigger['request']['method'] not in MUTATIONS['ACTION'] or not 200 <= trigger['response']['status'] < 300):
                        raise ValueError('Successful state-changing trigger before affected operation required')
                    if json.dumps(select(initial, event['stateKeys'], path), sort_keys=True) == json.dumps(b, sort_keys=True):
                        raise ValueError('Trigger has no observable downstream state effect')
                if test['status'] != 'PASS':
                    raise ValueError('Executed customer assertion failed')
                result.update(status='PASS', failureClass=None)
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            result.update(status='FAIL', failureClass='INVALID_OR_FAILED_SAFETY_PROOF', error=str(exc))
        results.append(result)
    blocking = [r for r in results if r['required'] and r['status'] not in ('PASS', 'NOT APPLICABLE')]
    status = ('FAIL' if errors or any(r['status'] == 'FAIL' for r in results) else 'NOT VERIFIED'
              if any(r['status'] == 'NOT VERIFIED' for r in results) else 'NOT APPLICABLE'
              if all(r['status'] == 'NOT APPLICABLE' for r in results) else 'PASS')
    return {'ok': not errors and not blocking and not any(r['status'] == 'FAIL' for r in results),
            'status': status, 'checks': results, 'invalidEvidence': errors,
            'verified': sum(r['status'] == 'PASS' for r in results), 'declared': len(results),
            'limitation': 'Customer-declared representative scope; no inferred permission completeness or concurrency proof'}
