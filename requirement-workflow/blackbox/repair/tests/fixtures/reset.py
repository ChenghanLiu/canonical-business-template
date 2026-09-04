import json
import os
import sys
import urllib.request

base = os.environ['BACKEND_BASE_URL']
if sys.argv[1] == 'reset':
    urllib.request.urlopen(urllib.request.Request(base + '/reset', method='POST'), timeout=5).close()
else:
    with urllib.request.urlopen(base + '/counter', timeout=5) as response:
        value = json.loads(response.read().decode())
    assert value['count'] == 0, value
    print('Clean state verified for ' + os.environ['RUNTIME_IDENTITY'])
