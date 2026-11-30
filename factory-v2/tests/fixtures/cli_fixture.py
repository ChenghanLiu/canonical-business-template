"""Test-only substitutions around the actual module CLI; never inference/Docker."""
import json
import os
from pathlib import Path
import runpy
import signal
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from factory.codex_agents import CodexBuilder, CodexFixer
from factory.provider import CodexProvider

MODE = os.environ['V2_CLI_TEST_CASE']
SUITES = {
    'api': [{'title': '@REQ-001 @REQ-002 identity'}, {'title': '@REQ-003 users'}],
    'browser': [{'title': '@REQ-002 account UI'}, {'title': '@REQ-003 users UI'}],
}


def record(root, event, **details):
    path = root / 'cli-fixture.json'
    events = json.loads(path.read_text()) if path.exists() else []
    events.append({'event': event, 'controlledFixture': True, **details})
    path.write_text(json.dumps(events, indent=2))


def agent(self, role, requirements, evidence):
    record(evidence.parent, role, implementation=type(self).__name__, model=self.provider.model,
           requirements=requirements)
    self.usage.append({'role': role, 'model': self.provider.model, 'attempt': 1, 'fixture': True,
                       'tokens': {'input_tokens': 12, 'output_tokens': 4}, 'status': 'PASS'})


def builder(self, source, checklist, requirements, evidence):
    assert source != ROOT / 'starter'
    assert (source / 'backend/pom.xml').is_file()
    agent(self, 'builder', requirements, evidence)
    (source / 'controlled-customer.txt').write_text('Only the fresh fixture copy was edited')


def fixer(self, source, checklist, requirements, failures, evidence):
    assert (evidence / 'failures.json').is_file()
    agent(self, 'fixer', requirements, evidence)


def checked(argv, cwd, log, **kwargs):
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(json.dumps({'controlledFixture': True, 'command': [str(a) for a in argv]}))
    if MODE == 'docker-unavailable' and argv[:2] == ['docker', 'info']:
        raise RuntimeError('controlled daemon failure')
    if argv[:3] == ['npm', 'run', 'build']:
        (cwd / 'dist').mkdir(exist_ok=True)
        (cwd / 'dist/index.html').write_text('Controlled CLI fixture, not a built customer app')
    return {'ok': True}


class Runtime:
    def __init__(self, source, output):
        self.root = output.parent
        self.starts = 0
        self.urls = {'backend': 'controlled-fixture', 'frontend': 'controlled-fixture'}

    def start(self):
        self.starts += 1
        record(self.root, 'runtime-start')
        if MODE == 'start-interrupt':
            signal.raise_signal(signal.SIGINT)
        if MODE == 'start-error':
            raise RuntimeError('controlled startup failure')

    def reset(self):
        record(self.root, 'reset')

    def endpoints(self):
        return ['GET /fixture']

    def rebuild(self):
        record(self.root, 'rebuild')

    def capture_logs(self, path):
        path.write_text('{"controlledFixture": true, "stdout": "current runtime logs"}')

    def stop(self):
        record(self.root, 'runtime-stop')
        if MODE == 'cleanup-error':
            raise RuntimeError('controlled cleanup failure')


class Smoke:
    def __init__(self, source):
        self.root = source.parent
        self.calls = 0

    def discover(self, output):
        record(self.root, 'discover', path=str(output))
        return SUITES

    def complete(self, *args):
        return {'ok': True, 'controlledFixture': True}

    def run(self, layer, expected, urls, output):
        self.calls += 1
        record(self.root, layer, path=str(output), titles=[t['title'] for t in expected])
        if MODE == 'smoke-interrupt':
            signal.raise_signal(signal.SIGINT)
        if MODE == 'smoke-error':
            raise RuntimeError('controlled smoke tooling failure')
        failing = layer == 'api' and (MODE == 'failure' or (MODE == 'repair' and self.calls == 1))
        return {'ok': not failing, 'failedTitles': [expected[0]['title']] if failing else [],
                'tests': [{**test, 'status': 'FAIL' if failing and test == expected[0] else 'PASS',
                           'executed': True} for test in expected]}


with patch.object(CodexProvider, 'invoke', side_effect=AssertionError('Real provider forbidden in CLI fixture')), \
     patch('shutil.which', return_value='/controlled/executable'), \
     patch.object(CodexBuilder, 'build', builder), \
     patch.object(CodexFixer, 'fix', fixer), patch('factory.process.checked', checked), \
     patch('factory.process.command', checked), \
     patch('factory.runtime.ComposeRuntime', Runtime), patch('factory.smoke.PlaywrightSmoke', Smoke), \
     patch('subprocess.Popen', side_effect=AssertionError('External commands forbidden in CLI fixture')):
    sys.argv[0] = 'factory.runner'
    runpy.run_module('factory.runner', run_name='__main__')
