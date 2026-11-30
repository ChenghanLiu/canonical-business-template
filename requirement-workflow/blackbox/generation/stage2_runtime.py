"""Stage-2 HTTP evidence using the existing owned Compose lifecycle."""

import http.client
import hashlib
import json
import re
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from generation.demo_assets import verify_served_assets, presentation_degraded


class RuntimeCoordinateError(ValueError):
    pass


def classify_probe(probe, logs, source_root):
    """Require a stack frame tied to customer source, not just an HTTP status."""
    if probe.get("status") == "PASS":
        return probe
    frames = []
    log_events = []
    for source in Path(source_root).rglob("*.java"):
        content = source.read_text(encoding="utf-8")
        package = re.search(r"\bpackage\s+([\w.]+)\s*;", content)
        if package:
            for name in set(re.findall(r'\b(?:class|record|enum)\s+(\w+)', content)):
                class_name = package.group(1) + "." + name
                frames.extend(line.strip() for line in logs.splitlines()
                              if "at " + class_name + "." in line or "at " + class_name + "$" in line)
                if re.search(r'getLogger\(\s*' + re.escape(name) + r'\.class\s*\)', content):
                    log_events.extend(line.strip() for line in logs.splitlines()
                                      if re.search(r'\bERROR\b', line) and
                                      re.search(r'(?<![\w.])' + re.escape(class_name) + r'(?![\w.])', line))
    customer = bool(frames or log_events) and bool(re.search(r"(?:Exception|Error)(?::|\b)", logs))
    return dict(probe, failureOwner="CUSTOMER_CODE" if customer else "FRAMEWORK",
                repairable=customer, ownershipEvidence={"customerStackFrames": frames[:10],
                "customerErrorLogEvents": log_events[:10],
                "basis": "Owned service exception tied to customer source" if customer else "Runtime ownership unproven; HTTP status alone is insufficient"})


def compose_bindings(config, workspace):
    workspace = Path(workspace).resolve()
    services = config.get('services', {})
    built = {name: service for name, service in services.items() if service.get('build')}
    shared = [name for name, service in built.items()
              if Path(service['build'].get('context', '/')).resolve() == workspace]
    combined = shared[0] if len(built) == len(shared) == 1 and all(
        (workspace / layer).is_dir() for layer in ['backend', 'frontend']) else None
    bindings = {}
    for layer in ['backend', 'frontend']:
        candidates = []
        for name, service in built.items():
            build = service.get('build') or {}
            context = Path(build.get('context', '/')).resolve()
            dockerfile = (context / build.get('dockerfile', 'Dockerfile')).resolve()
            folder = workspace / layer
            if context == folder or folder in context.parents or folder in dockerfile.parents:
                candidates.append(name)
        if not candidates and combined:
            candidates = [combined]
        if len(candidates) != 1:
            raise RuntimeCoordinateError('Cannot unambiguously discover the source-built %s Compose service.' % layer)
        name = candidates[0]
        service = services[name]
        build = service.get('build') or {}
        context = Path(build.get('context', '/')).resolve()
        dockerfile = (context / build.get('dockerfile', 'Dockerfile')).resolve()
        ports = {int(str(port['target'])) for port in service.get('ports', []) if port.get('protocol', 'tcp') == 'tcp'}
        ports.update(int(str(port).split('/')[0]) for port in service.get('expose', []) if str(port).split('/')[-1] != 'udp')
        if not ports:
            # Compose may intentionally keep an internal service un-published;
            # the owned runtime publishes the source-backed container port later.
            exposed = []
            for line in dockerfile.read_text(encoding='utf-8').splitlines() if dockerfile.is_file() else []:
                match = re.match(r"\s*EXPOSE\s+(.+?)\s*$", line, re.IGNORECASE)
                if match:
                    exposed.extend(item for item in match.group(1).split() if "/udp" not in item.lower())
            ports = {int(item.split('/')[0]) for item in exposed if item.split('/')[0].isdigit()}
        if len(ports) != 1 or not all(1 <= port <= 65535 for port in ports):
            raise RuntimeCoordinateError('Cannot discover one unambiguous TCP port for the %s service.' % layer)
        bindings[layer + 'Service'], bindings[layer + 'Port'] = name, ports.pop()
    return bindings


def probe_http(base_url, timeout_seconds):
    """Transport reachability only; do not guess an application health/login route."""
    try:
        url = urlsplit(base_url)
        port = url.port
    except ValueError as exc:
        raise RuntimeCoordinateError('Invalid owned runtime URL.') from exc
    if url.scheme != 'http' or url.hostname != '127.0.0.1' or not port or url.path or url.query or url.fragment or url.username:
        raise RuntimeCoordinateError('HTTP evidence requires one owned loopback base URL.')
    deadline = time.monotonic() + timeout_seconds
    error = ''
    signature = None
    repeated = 0
    observations = []
    early = False
    while time.monotonic() < deadline:
        connection = http.client.HTTPConnection(url.hostname, url.port, timeout=min(2, max(.01, deadline - time.monotonic())))
        try:
            connection.request('GET', '/')
            response = connection.getresponse()
            # Auth and missing-root responses prove HTTP transport, not business
            # readiness. Stage 3/4 retain all functional/authorization assertions.
            if 200 <= response.status < 500:
                return {'status': 'PASS', 'url': base_url + '/', 'httpStatus': response.status, 'scope': 'HTTP_REACHABILITY_ONLY'}
            error = 'HTTP %s' % response.status
            body = response.read(4096)
            digest = hashlib.sha256(body).hexdigest()
            stable_body = body
            try:
                payload = json.loads(body)
                # Preserve raw evidence; only the repetition key ignores time.
                if isinstance(payload, dict):
                    payload.pop('timestamp', None)
                    stable_body = json.dumps(payload, sort_keys=True).encode('utf-8')
            except (ValueError, UnicodeDecodeError):
                pass
            current = (response.status, hashlib.sha256(stable_body).hexdigest())
            repeated = repeated + 1 if current == signature and response.status == 500 else 1
            signature = current
            observations.append({'method': 'GET', 'path': '/', 'httpStatus': response.status, 'bodyHash': digest,
                                 'bodyPreview': body.decode('utf-8', errors='replace')[:512]})
            observations = observations[-5:]
            if response.status == 500 and repeated >= 5:
                early = True
                break
        except (OSError, http.client.HTTPException) as exc:
            error = str(exc)
            signature, repeated = None, 0
        finally:
            connection.close()
        time.sleep(min(.25, max(0, deadline - time.monotonic())))
    return {'status': 'FAIL', 'url': base_url + '/', 'reason': error or 'HTTP probe deadline exceeded.',
            'failureOwner': 'FRAMEWORK', 'repairable': False, 'observations': observations,
            'stable500EarlyTermination': early}


def verify_runtime(workspace, run_id, timeout_seconds, assets, command):
    # Lazy import avoids the existing acceptance_runtime -> boundary dependency.
    from acceptance_runtime import OwnedAcceptanceRuntime, RuntimeFailure

    class Stage2Runtime(OwnedAcceptanceRuntime):
        def command(self, args, check=True):
            try:
                result = command(args, self.workspace, self.timeout)
            except OSError as exc:
                raise RuntimeFailure(str(exc), 'ENVIRONMENT') from exc
            self.evidence['commands'].append({'command': args, 'result': result})
            if check and result['status'] != 'PASS':
                raise RuntimeFailure('Runtime command failed: %s' % args,
                                     'ENVIRONMENT' if result['status'] in {'TIMEOUT', 'ENVIRONMENT_BLOCKED'} else 'CUSTOMER_CODE')
            return result

    started = time.monotonic()
    workspace = Path(workspace).resolve()
    with tempfile.TemporaryDirectory(prefix='bb-stage2-runtime-', dir=str(workspace.parent)) as output:
        runtime = Stage2Runtime(workspace, output, {}, timeout_seconds)
        result = runtime.evidence
        result.update(status='FAIL', applicable=True, backendReachable=False, frontendReachable=False,
                      backendProbe={'status': 'NOT_RUN', 'blockedBy': ['runtimeStartup']},
                      frontendProbe={'status': 'NOT_RUN', 'blockedBy': ['runtimeStartup']},
                      demoAssets={'status': 'NOT_RUN', 'blockedBy': ['runtimeStartup']})
        try:
            runtime.daemon()
            normalized = runtime.command(['docker', 'compose', '-p', runtime.identity, '-f', str(workspace / 'docker-compose.yml'), 'config', '--format', 'json'])
            runtime.config = compose_bindings(json.loads(normalized['stdout']), workspace)
            runtime.prepare()
            result['ownedCompose'] = json.loads(runtime.compose.read_text())
            runtime.created = True
            runtime.command(runtime.args('up', '-d', '--build', '--force-recreate', '--renew-anon-volumes'))
            for layer in ['backend', 'frontend']:
                service = runtime.config[layer + 'Service']
                ids = runtime.command(runtime.args('ps', '-q', service))['stdout'].split()
                if len(ids) != 1:
                    raise RuntimeFailure('Expected exactly one owned service container.', 'FRAMEWORK')
                inspected = json.loads(runtime.command(['docker', 'inspect', ids[0]])['stdout'])[0]
                if inspected['Config']['Labels'].get('blackbox.acceptance.identity') != runtime.identity:
                    raise RuntimeFailure('Runtime identity mismatch.', 'FRAMEWORK')
                address = runtime.command(runtime.args('port', service, str(runtime.config[layer + 'Port'])))['stdout'].strip()
                if not address.startswith('127.0.0.1:') or '\n' in address:
                    raise RuntimeFailure('Runtime endpoint is not owned loopback.', 'FRAMEWORK')
                runtime.urls[layer] = 'http://' + address
                result[layer + 'Probe'] = probe_http(runtime.urls[layer], timeout_seconds)
                if result[layer + 'Probe']['status'] != 'PASS':
                    logs = runtime.command(runtime.args('logs', '--no-color', '--tail', '200', service), check=False)
                    result[layer + 'Logs'] = logs
                    result[layer + 'Probe'] = classify_probe(result[layer + 'Probe'],
                        logs.get('stdout', '') + logs.get('stderr', ''), workspace / layer)
                result[layer + 'Reachable'] = result[layer + 'Probe']['status'] == 'PASS'
            if assets.get('status') not in {'PASS', 'NOT_PRESENT'} and not presentation_degraded(assets):
                result['demoAssets'] = {'status': 'NOT_RUN', 'blockedBy': ['demoAssets'], 'reason': 'Acquisition/validation prerequisite failed.'}
            elif assets.get('status') == 'NOT_PRESENT':
                result['demoAssets'] = {'status': 'NOT_PRESENT'}
            elif not result['frontendReachable']:
                result['demoAssets'] = {'status': 'NOT_RUN', 'blockedBy': ['frontendProbe']}
            else:
                result['demoAssets'] = verify_served_assets(workspace, runtime.urls['frontend'])
            failures = [result[k] for k in ['backendProbe', 'frontendProbe', 'demoAssets'] if result[k]['status'] not in {'PASS', 'NOT_PRESENT', 'NOT_RUN'} and not presentation_degraded(result[k])]
            result.update(status='FAIL' if failures else 'PASS', urls=dict(runtime.urls))
            if failures:
                result.update(failureOwner=failures[0].get('failureOwner', 'CUSTOMER_CODE'),
                              repairable=failures[0].get('repairable', True), reason=failures[0].get('reason', 'Runtime verification failed.'))
        except RuntimeCoordinateError as exc:
            result.update(status='FAIL', failureOwner='FRAMEWORK', repairable=False, reason=str(exc))
        except RuntimeFailure as exc:
            result.update(status='ENVIRONMENT_BLOCKED' if exc.owner == 'ENVIRONMENT' else 'FAIL', failureOwner=exc.owner, reason=str(exc))
        except (ValueError, KeyError, TypeError) as exc:
            result.update(status='FAIL', failureOwner='CUSTOMER_CODE', reason='Invalid runtime configuration: %s' % exc)
        finally:
            if result.get('status') == 'FAIL':
                failure = RuntimeFailure(result.get('reason', 'Runtime startup failed.'), result.get('failureOwner', 'FRAMEWORK'))
                attributed = runtime.attribute_startup_failure(failure, assets)
                if attributed is not failure:
                    result.update(status='ENVIRONMENT_BLOCKED', failureOwner=attributed.owner,
                                  repairable=False, reason=str(attributed))
            try:
                result['cleanup'] = runtime.cleanup()
            except RuntimeFailure as exc:
                result['cleanup'] = {'status': 'ENVIRONMENT_BLOCKED', 'failureOwner': exc.owner, 'reason': str(exc)}
            if result['cleanup']['status'] != 'PASS':
                result.update(status='ENVIRONMENT_BLOCKED', failureOwner='ENVIRONMENT', reason='Owned runtime cleanup failed.')
            result['durationSeconds'] = round(time.monotonic() - started, 3)
        return result
