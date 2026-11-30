"""One local owned Compose project per run, never a runtime per test."""
import json
from pathlib import Path
import time
import uuid
from urllib.request import urlopen
from .process import checked, command, write_json
from .endpoints import inventory


class SourceFailure(RuntimeError):
    """Host execution evidence for the existing bounded diagnosis/repair loop."""
    def __init__(self, message, failures):
        super().__init__(message)
        self.failures = failures


class ComposeRuntime:
    def __init__(self, source, output):
        self.source, self.output = source, output
        self.name = 'fv2_' + uuid.uuid4().hex[:12]
        self.started = False
        self.starts = 0
        self.count = 0
        self.urls = {}
        self.compose = output / 'compose.json'

    def call(self, *args, check=True, stdin=None):
        self.count += 1
        fn = checked if check else command
        config = self.source / 'docker-compose.yml' if args[0] == 'config' else self.compose
        return fn(['docker', 'compose', '-p', self.name, '-f', str(config), *args],
                  self.source, self.output / f'{self.count:03d}.json', timeout=300, stdin=stdin)

    def validate(self):
        # Fixed starter topology; reject shared resources before any mutation.
        config = json.loads(self.call('config', '--format', 'json')['stdout'])
        if set(config['services']) != {'mysql', 'backend', 'frontend'}:
            raise RuntimeError('Skeleton supports only its three-service starter topology')
        for key, service in config['services'].items():
            if any(service.get(k) for k in ('container_name', 'privileged', 'network_mode', 'pid', 'devices')):
                raise RuntimeError('Shared/privileged runtime configuration is unsupported')
            if any(v.get('type') == 'bind' for v in service.get('volumes', [])):
                raise RuntimeError('Host bind mounts are unsupported in this skeleton')
            for port in service.get('ports', []):
                if port.get('host_ip') != '127.0.0.1' or port.get('published') not in (None, '', '0', 0):
                    raise RuntimeError('Use ephemeral loopback ports for the demo runtime')
            if key != 'mysql':
                if Path(service.get('build', {}).get('context', '')).resolve() != (self.source / key).resolve():
                    raise RuntimeError('Application build context must be customer-local')
                if service.get('image'):
                    raise RuntimeError('Use Compose-owned application image names')
        for kind in ('volumes', 'networks'):
            for name, item in config.get(kind, {}).items():
                if item.get('external') or item.get('driver_opts') or item.get('name', self.name + '_' + name) != self.name + '_' + name:
                    raise RuntimeError('Only project-owned volumes/networks are supported')
        config['services']['backend'].setdefault('environment', {})['FACTORY_ENDPOINT_INVENTORY'] = '/tmp/factory-v2-endpoints.json'
        # Cleanup must still use known owned resources if a repair breaks the input.
        write_json(self.compose, config)

    def start(self):
        self.validate()
        self.started = True
        self.starts += 1
        self.call('up', '-d', '--build')
        self.ready()

    def ready(self):
        for layer, port, path in (('backend', 8080, '/actuator/health'), ('frontend', 80, '/')):
            receipt = self.call('port', layer, str(port), check=False)
            address = receipt['stdout'].strip()
            if not receipt['ok'] or not address:
                self.startup_failure(layer, [], self.states())
            if not address.startswith('127.0.0.1:') or '\n' in address:
                raise RuntimeError('Expected one loopback-published endpoint')
            self.urls[layer] = 'http://' + address
            deadline = time.monotonic() + 90
            next_status = 0
            probes = []
            while True:
                try:
                    with urlopen(self.urls[layer] + path, timeout=2) as response:
                        probes.append({'status': response.status})
                        if response.status == 200:
                            write_json(self.output / f'readiness-{self.count:03d}-{layer}.json',
                                       {'url': self.urls[layer] + path, 'timeoutSeconds': 90, 'probes': probes})
                            break
                except OSError as exc:
                    probes.append({'error': str(exc)})
                if time.monotonic() >= next_status:
                    states = self.states()
                    if states.get(layer, {}).get('State') in ('exited', 'dead'):
                        self.startup_failure(layer, probes, states)
                    next_status = time.monotonic() + 2
                if time.monotonic() >= deadline:
                    self.startup_failure(layer, probes, states)
                time.sleep(.25)

    def states(self):
        raw = self.call('ps', '--all', '--format', 'json')['stdout'].strip()
        rows = json.loads(raw) if raw.startswith('[') else [json.loads(line) for line in raw.splitlines()]
        return {row['Service']: row for row in rows}

    def startup_failure(self, layer, probes, states):
        logs = {service: self.call('logs', '--no-color', '--no-log-prefix', '--tail', '200', service, check=False)
                for service in ('backend', 'mysql', 'frontend')}
        evidence = {'url': self.urls[layer] + ('/actuator/health' if layer == 'backend' else '/') if layer in self.urls else None,
                    'timeoutSeconds': 90, 'probes': probes, 'containers': states, 'logs': logs}
        path = self.output / f'startup-failure-{self.count:03d}.json'
        write_json(path, evidence)
        backend = states.get('backend', {})
        text = logs['backend']['stdout']
        # A stopped process alone is not proof of a source defect (OOM, DB or Docker).
        schema_error = any(marker in text for marker in (
            'Schema-validation: wrong column type encountered',
            'Schema-validation: missing column', 'Schema-validation: missing table'))
        if (layer == 'backend' and backend.get('State') == 'exited' and backend.get('ExitCode') == 1
                and states.get('mysql', {}).get('Health') == 'healthy' and logs['backend']['ok']
                and 'Application run failed' in text and schema_error):
            message = f'Backend schema validation failed; see {path}'
            raise SourceFailure(message, {'startup': {'ok': False, 'error': message,
                                'evidence': str(path), 'backendLog': text[-16000:]}})
        raise RuntimeError(f'Runtime readiness failed: {layer}; see {path}')

    def reset(self):
        sql = (self.source / 'smoke/reset.sql').read_text(encoding='utf-8')
        self.call('exec', '-T', 'mysql', 'sh', '-c',
                  'exec mysql --default-character-set=utf8mb4 --user="$MYSQL_USER" --password="$MYSQL_PASSWORD" "$MYSQL_DATABASE"', stdin=sql)

    def endpoints(self):
        receipt = self.call('exec', '-T', 'backend', 'cat', '/tmp/factory-v2-endpoints.json')
        try:
            rows = inventory(json.loads(receipt['stdout']))
        except (ValueError, TypeError) as exc:
            raise RuntimeError('Invalid Spring endpoint snapshot') from exc
        write_json(self.output / 'business-endpoints.json', rows)
        return rows

    def rebuild(self):
        self.validate()
        self.call('up', '-d', '--build')
        self.ready()

    def rebuild_frontend(self):
        self.call('up', '-d', '--build', '--no-deps', 'frontend')
        self.ready()

    def capture_logs(self, path):
        write_json(path, self.call('logs', '--no-color', '--tail', '120'))

    def stop(self):
        if not self.started:
            return
        try:
            self.call('logs', '--no-color', check=False)
        finally:
            self.call('down', '-v', '--remove-orphans')
            self.started = False
