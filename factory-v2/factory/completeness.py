"""Compare small required/executed sets; never infer business semantics."""
import json
import re
from urllib.parse import urlsplit
from .endpoints import match_endpoint
from .evidence import attachment_json

METHODS = {'CREATE': {'POST'}, 'READ': {'GET'}, 'UPDATE': {'PUT', 'PATCH'},
           'DELETE': {'DELETE'}, 'ACTION': {'POST', 'PUT', 'PATCH', 'DELETE'}}
EXPECTATIONS = ('coreWorkflows', 'roles', 'protectedFamilies')
REJECTIONS = {400, 401, 403, 404, 409, 422, 423}


def read_expectations(path):
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or set(data) != set(EXPECTATIONS):
        raise ValueError('expectations.json needs exactly coreWorkflows, roles, protectedFamilies arrays')
    for key, values in data.items():
        if (not isinstance(values, list) or any(not isinstance(v, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', v) for v in values)
                or len(values) != len(set(values))):
            raise ValueError('Invalid expectations list: ' + key)
    return data


def assess(operations, endpoints, expectations, reports, urls):
    required = {(req, op) for req, ops in operations.items() for op in ops}
    mutations = {pair for pair in required if pair[1] != 'READ'}
    called, covered, controls, ui_mutations, happy, rejected, roles, denied = (set() for _ in range(8))
    invalid = []
    origins = {urlsplit(url)._replace(path='', query='', fragment='').geturl() for url in urls.values()}

    def local_http(row):
        request = row.get('request', {})
        url = urlsplit(request.get('url', ''))
        if url._replace(path='', query='', fragment='').geturl() not in origins:
            return None
        return match_endpoint(endpoints, request.get('method'), url.geturl())

    for layer, report in reports.items():
        for test in report.get('tests', []):
            if test.get('status') != 'PASS' or not test.get('executed'):
                continue
            events, requests = [], {}
            try:
                for attachment in test.get('attachments', []):
                    if attachment.get('name') not in ('http', 'functional'):
                        continue
                    row = attachment_json(attachment)
                    if attachment['name'] == 'http':
                        if 'id' in row:
                            if row['id'] in requests:
                                raise ValueError('Duplicate request receipt ID')
                            requests[row['id']] = row
                        endpoint = local_http(row)
                        if layer == 'api' and endpoint and 200 <= row.get('response', {}).get('status', 0) < 300:
                            called.add(endpoint)
                    else:
                        events.append(row)
                for event in events:
                    kind = event['kind']
                    if kind in ('operation', 'rejection', 'denial', 'happy') and layer != 'api':
                        raise ValueError('API evidence used in browser suite')
                    if kind.startswith('ui-') and layer != 'browser':
                        raise ValueError('UI evidence used in API suite')
                    if kind in ('operation', 'rejection', 'denial'):
                        request = requests[event['httpId']]
                        if not local_http(request):
                            raise ValueError('Evidence is not an inventoried owned-runtime HTTP request')
                        status = request['response']['status']
                        method = request['request']['method']
                    if kind in ('operation', 'ui-action', 'ui-mutation'):
                        pair = (event['requirement'], event['operation'])
                        if pair not in required or pair[0] not in test.get('requirementIds', []):
                            raise ValueError('Unknown/untagged explicit operation: ' + str(pair))
                    if kind == 'operation':
                        if method not in METHODS[pair[1]] or not 200 <= status < 300:
                            raise ValueError('Operation lacks compatible successful HTTP request: ' + str(pair))
                        covered.add(pair)
                    elif kind == 'happy':
                        sequence = [requests[key] for key in event['httpIds']]
                        if len(set(event['httpIds'])) < 2 or not all(local_http(r) and 200 <= r['response']['status'] < 300 for r in sequence):
                            raise ValueError('Happy path needs a successful real HTTP sequence')
                        happy.add(event['workflow'])
                    elif kind == 'rejection':
                        if status not in REJECTIONS or status != event['expectedStatus']:
                            raise ValueError('Critical rejection lacks asserted expected client-error status')
                        rejected.add(event['workflow'])
                    elif kind == 'denial':
                        if status != 403 or not request['request'].get('authenticated') or event['role'] not in expectations['roles']:
                            raise ValueError('Role denial needs authenticated role and actual 403')
                        denied.add(event['family'])
                    elif kind == 'ui-action':
                        if not event.get('hook') or event.get('actionable') is not True or event.get('visible') is not True or event.get('enabled') is not True:
                            raise ValueError('Missing visible enabled actionable UI hook')
                        controls.add(pair)
                    elif kind == 'ui-mutation':
                        if not event.get('hook') or not local_http(event) or event['request']['method'] not in METHODS[pair[1]] or not 200 <= event['response']['status'] < 300:
                            raise ValueError('UI mutation lacks successful compatible backend response')
                        ui_mutations.add(pair)
                    elif kind == 'ui-role':
                        if not event.get('visible') or not isinstance(event.get('hidden'), list):
                            raise ValueError('Role navigation needs visible/hidden hook assertions')
                        roles.add(event['role'])
                    else:
                        raise ValueError('Unknown functional evidence kind')
            except (KeyError, TypeError, ValueError, AttributeError) as exc:
                invalid.append({'test': test['title'], 'reason': str(exc)})
    missing = {
        'operations': [list(pair) for pair in sorted(required - covered)],
        'endpoints': sorted(set(endpoints) - called),
        'uiActions': [list(pair) for pair in sorted(mutations - controls)],
        'happyPaths': sorted(set(expectations['coreWorkflows']) - happy),
        'rejectedPaths': sorted(set(expectations['coreWorkflows']) - rejected),
        'roleNavigation': sorted(set(expectations['roles']) - roles),
        'roleDenials': sorted(set(expectations['protectedFamilies']) - denied),
        'representativeUiMutation': bool(mutations and not (ui_mutations & controls & mutations)),
    }
    return {'ok': not invalid and not any(missing.values()), 'missing': missing, 'invalidEvidence': invalid,
            'requiredOperations': len(required), 'executedOperations': len(required & covered),
            'businessEndpoints': len(endpoints), 'executedEndpoints': len(called),
            'expected': expectations}
