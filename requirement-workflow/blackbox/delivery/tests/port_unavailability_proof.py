"""Test-only collision evidence; fixture ownership is not a product invariant."""
import json
import os
import socket
import subprocess
from urllib.parse import urlsplit


def listening(port):
    try:
        with socket.create_connection(('127.0.0.1', port), timeout=2):
            return True
    except OSError:
        return False


def observe(port, proof_owned=False):
    snapshot = {'port': port, 'listening': listening(port), 'ownership': 'PROOF_OWNED' if proof_owned else 'UNRELATED', 'occupants': []}
    if proof_owned:
        snapshot['occupants'] = [{'kind': 'process', 'id': str(os.getpid())}]
        return snapshot
    ids = subprocess.check_output(['docker', 'ps', '-q', '--filter', 'publish=' + str(port)], text=True, timeout=15).split()
    if ids:
        containers = json.loads(subprocess.check_output(['docker', 'inspect', *ids], text=True, timeout=15))
        for container in containers:
            bindings = container['NetworkSettings']['Ports']
            if not any(b['HostPort'] == str(port) for values in bindings.values() for b in values or []):
                continue
            snapshot['occupants'].append({'kind': 'container', 'id': container['Id'], 'name': container['Name'],
                'project': container['Config'].get('Labels', {}).get('com.docker.compose.project'),
                'running': container['State']['Running'], 'startedAt': container['State']['StartedAt'],
                'restartCount': container['RestartCount'], 'bindings': bindings,
                'config': container['Config'], 'mounts': container['Mounts']})
    else:
        process = subprocess.run(['lsof', '-nP', '-iTCP:' + str(port), '-sTCP:LISTEN', '-Fpc'], text=True, capture_output=True, timeout=15)
        if process.returncode == 0:
            snapshot['occupants'] = [{'kind': 'process', 'identity': sorted(process.stdout.splitlines())}]
    snapshot['occupants'].sort(key=lambda item: json.dumps(item, sort_keys=True))
    return snapshot


def evaluate(before, during, after, restores):
    snapshots = [before, *during, after]
    port = before['port']
    identified = before.get('ownership') in {'PROOF_OWNED', 'UNRELATED'} and bool(before.get('occupants'))
    stable = all(s.get('port') == port and s.get('listening') is True and
                 s.get('ownership') == before.get('ownership') and s.get('occupants') == before.get('occupants') for s in snapshots)
    projects = {r.get('composeProject') for r in restores}
    independent = all(o.get('project') not in projects for o in before.get('occupants', []) if o.get('project'))
    succeeded = bool(restores) and bool(during) and all(
        r.get('status') == 'PASS' and r.get('cleanup', {}).get('status') == 'PASS'
        and r.get('backendReachable') is True and r.get('frontendReachable') is True
        and r.get('urlAuthority') == 'OWNED_DOCKER_COMPOSE_PORT'
        and r.get('originalRuntimeUrlsUsed') is False
        and set(r.get('urls', {})) == {'backend', 'frontend'}
        and all(urlsplit(url).port not in {None, port} for url in r['urls'].values()) for r in restores)
    return {'status': 'PASS' if identified and stable and independent and succeeded else 'FAIL',
            'occupancyIdentified': identified, 'occupantUnchanged': stable,
            'occupantIndependent': independent, 'restoreSucceededIndependently': succeeded}
