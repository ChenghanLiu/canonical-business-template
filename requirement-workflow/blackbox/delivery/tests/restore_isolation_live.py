"""Explicit real Docker fixture. No customer generation and no opt-in test skip."""
import concurrent.futures
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import urllib.request
from unittest.mock import patch
from port_unavailability_proof import observe, evaluate

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from delivery.portable_delivery import verify_restored_runtime
from acceptance_runtime import OwnedAcceptanceRuntime, RuntimeFailure


def run():
    try:
        info = subprocess.run(['docker', 'info', '--format', '{{.ServerVersion}}'], text=True, capture_output=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'status': 'BLOCKED', 'failureOwner': 'ENVIRONMENT', 'reason': str(exc), 'runtimeStarted': False}
    if info.returncode:
        return {'status': 'BLOCKED', 'failureOwner': 'ENVIRONMENT', 'reason': info.stderr, 'runtimeStarted': False}
    listener = socket.socket()
    try:
        try:
            listener.bind(('127.0.0.1', 8080))
            listener.listen()
            port_owner = 'FIXTURE'
        except OSError:
            port_owner = 'UNRELATED'
        before = observe(8080, port_owner == 'FIXTURE')
        if not before['listening'] or not before['occupants']:
            return {'status': 'BLOCKED', 'failureOwner': 'ENVIRONMENT', 'reason': 'Collision port occupancy cannot be verified.', 'occupancyBefore': before, 'runtimeStarted': False}
        during = []
        with tempfile.TemporaryDirectory(prefix='restore-isolation-fixture-') as folder:
            workspace = Path(folder)
            for layer in ['backend', 'frontend']:
                directory = workspace / layer
                directory.mkdir()
                (directory / 'index.html').write_text('<html><body>Isolated restore fixture</body></html>')
                (directory / 'Dockerfile').write_text('FROM nginx:alpine\nCOPY index.html /usr/share/nginx/html/index.html\n')
            (workspace / 'docker-compose.yml').write_text('services:\n  backend:\n    build: ./backend\n    ports: ["8080:80"]\n  frontend:\n    build: ./frontend\n    ports: ["8081:80"]\n')
            ready, released = threading.Barrier(2), threading.Event()
            lock, runtimes, peer_proof = threading.Lock(), [], []
            original_cleanup = OwnedAcceptanceRuntime.cleanup

            def coordinated_cleanup(runtime):
                if runtime.evidence.get('status') != 'PASS':
                    return original_cleanup(runtime)
                with lock:
                    index = len(runtimes)
                    runtimes.append(runtime)
                    during.append(observe(8080, port_owner == 'FIXTURE'))
                try:
                    ready.wait(timeout=150)
                except threading.BrokenBarrierError:
                    return original_cleanup(runtime)
                if index == 0:
                    try:
                        result = original_cleanup(runtime)
                        for url in runtimes[1].urls.values():
                            with urllib.request.urlopen(url, timeout=5) as response:
                                if response.status != 200:
                                    raise RuntimeFailure('Peer restore became unreachable after owned cleanup.', 'FRAMEWORK')
                                peer_proof.append({'url': url, 'httpStatus': response.status, 'afterCleanupOf': runtime.identity})
                        return result
                    finally:
                        released.set()
                released.wait(timeout=180)
                return original_cleanup(runtime)

            with patch.object(OwnedAcceptanceRuntime, 'cleanup', coordinated_cleanup):
                with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                    futures = [pool.submit(verify_restored_runtime, workspace, 'same-fixture-id', 'http://localhost:8080', 'http://localhost:8081', 120) for _ in range(2)]
                    results = [f.result() for f in futures]
            urls = [url for r in results for url in r.get('urls', {}).values()]
            after = observe(8080, port_owner == 'FIXTURE')
            invariant = evaluate(before, during, after, results)
            passed = invariant['status'] == 'PASS' and len(set(urls)) == 4 and len(peer_proof) == 2 and not any(url.endswith(':8080') or url.endswith(':8081') for url in urls)
            return {'status': 'PASS' if passed else 'FAIL', 'port8080Owner': port_owner, 'runtimeStarted': True, 'results': results, 'distinctResolvedUrls': urls, 'peerReachableAfterOtherCleanup': peer_proof,
                    'portInvariant': invariant, 'occupancyBefore': before, 'occupancyDuring': during, 'occupancyAfter': after}
    finally:
        listener.close()


if __name__ == '__main__':
    result = run()
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
    raise SystemExit(0 if result['status'] == 'PASS' else 1)
