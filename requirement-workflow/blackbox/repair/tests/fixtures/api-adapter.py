import json
import os
import urllib.request

base = os.environ['BACKEND_BASE_URL']
interactions = []
def request(method, path):
    with urllib.request.urlopen(urllib.request.Request(base + path, method=method), timeout=5) as response:
        value = json.loads(response.read().decode())
        interactions.append({'id': str(len(interactions) + 1), 'method': method, 'path': path, 'status': response.status, 'responseBody': value})
        return value

before = request('GET', '/counter')
posted = request('POST', '/counter')
after = request('GET', '/counter')
passed = before['count'] == 0 and posted['count'] == 1 and after['count'] == 1
item = {'obligationId': 'ACC-API', 'status': 'PASS' if passed else 'FAIL', 'failureOwner': '' if passed else 'CUSTOMER_CODE', 'actualResult': 'Before=%s; post=%s; read-back=%s' % (before, posted, after), 'httpInteractions': interactions, 'evidence': {'readBack': after}}
with open(os.environ['BACKEND_ACCEPTANCE_EVIDENCE_PATH'], 'w') as output:
    json.dump({'schemaVersion': 1, 'results': [item]}, output)
