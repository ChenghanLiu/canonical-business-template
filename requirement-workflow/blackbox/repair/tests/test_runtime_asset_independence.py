"""Native runtime startup must reach independent frozen evidence consumers."""
import functools
import http.server
import json
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

BB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BB))
from acceptance_runtime import OwnedAcceptanceRuntime
from adapter_runtime import ExecutionContext, execute_binding
from binding_fixture import freeze_bindings
from generation import demo_assets
from generation.provider.boundary import tree_hash
from generation.tests.demo_asset_fixture import write_manifest

FIXTURE = BB / 'generation/tests/fixtures/combined-runtime'
PLAN = {'acceptanceObligations': [
    dict(obligationId=oid, criticality='REQUIRED', evidenceRequirements=[kind],
         observableBehavior={'behavior': 'PROPERTY'})
    for oid, kind in [('PHOTO', 'BACKEND_API'), ('API', 'BACKEND_API'), ('UI', 'BROWSER')]]}
BINDING = '''module.exports={
  evidence:{capabilities:{photos:{producer:'ASSETS',semantic:'photos'}},
    consumers:{PHOTO:{photos:{semantic:'photos',anyOf:['photos']}}}},
  backend:{PHOTO:async c=>{const receipt=await c.evidence.require('photos');c.equal(receipt.status,'PASS');},
    API:async c=>{await c.observe({path:'/'},r=>c.equal(r.status,200));}},
  browser:{UI:async c=>{await c.goto('/');c.equal(await c.text({css:'h1'}),'Combined Runtime Fixture');}},
  validate:{page:async c=>{await c.goto('/');}},visual:{page:async c=>{await c.goto('/');}},
  reset:async c=>{},cleanState:async c=>{}
};'''


def exercise(runtime, output):
    """Shared by isolated HTTP regression and separate real Docker composition proof."""
    output = Path(output)
    module = output / 'bindings/bindings.cjs'
    module.parent.mkdir(parents=True)
    module.write_text(BINDING)
    before = tree_hash(runtime.workspace)
    context = ExecutionContext.from_runtime(runtime)
    receipt = freeze_bindings(module, PLAN, output / 'freeze', context, 20)
    assert receipt['status'] == 'PASS', receipt
    results = {'freeze': receipt}
    for mode, manifest in [('backend', 'api.json'), ('browser', 'browser.json'), ('visual', 'visual.json')]:
        target = output / mode / 'result.json'
        config = json.loads((module.parent / manifest).read_text())
        invocation = execute_binding(config, module.parent, mode, PLAN, target, context, 30)
        assert invocation['status'] == 'PASS', invocation
        results[mode] = json.loads(target.read_text())
    assert tree_hash(runtime.workspace) == before, 'Frozen source changed'
    rows = {row['obligationId']: row for row in results['backend']['results']}
    assert rows['API']['status'] == 'PASS', rows
    assert results['browser']['results'][0]['status'] == 'PASS', results['browser']
    assert results['browser']['results'][0]['screenshotRefs']
    assert len({page['viewport']['name'] for page in results['visual']['pages']}) == 3
    results['sourceUnchanged'] = True
    return results


class RuntimeAssetIndependenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.customer = self.root / 'customer'
        shutil.copytree(FIXTURE, self.customer)
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(self.customer / 'frontend'))
        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
        worker = threading.Thread(target=self.server.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.runtime = OwnedAcceptanceRuntime(self.customer, self.root / 'runtime',
            dict(backendService='combined', frontendService='combined', backendPort=80, frontendPort=80), 5)

    def command(self, args, check=True):
        stdout = 'fixture-owned-container'
        if 'inspect' in args:
            stdout = json.dumps([{'Config': {'Labels': {'blackbox.acceptance.identity': self.runtime.identity}}, 'State': {'Running': True}}])
        elif 'port' in args:
            stdout = '127.0.0.1:%s' % self.server.server_port
        return {'status': 'PASS', 'stdout': stdout}

    def verify_state(self, invalid):
        manifest = write_manifest(self.customer)
        if invalid:
            data = json.loads(manifest.read_text())
            data['assets'][0]['unsupported'] = 'invalid fixture metadata'
            manifest.write_text(json.dumps(data))
        with patch.object(self.runtime, 'prepare'), patch.object(self.runtime, 'command', side_effect=self.command):
            try:
                with patch.object(demo_assets, 'verify_served_assets', side_effect=AssertionError('Asset checks do not own startup')):
                    startup = self.runtime.start()
                self.assertEqual('PASS', startup['status'])
                self.assertEqual('PASS', startup['backendProbe']['status'])
                self.assertEqual('PASS', startup['frontendProbe']['status'])
                result = exercise(self.runtime, self.root / 'proof')
            finally:
                self.assertEqual('PASS', self.runtime.cleanup()['status'])
        photo = next(row for row in result['backend']['results'] if row['obligationId'] == 'PHOTO')
        self.assertEqual(('FAIL', 'CUSTOMER_CODE') if invalid else ('BLOCKED', 'ENVIRONMENT'),
                         (photo['status'], photo['failureOwner']), photo)

    def test_pending_asset_does_not_suppress_native_freeze_api_browser_visual(self):
        self.verify_state(False)

    def test_invalid_asset_remains_customer_failure_without_suppressing_independent_cases(self):
        self.verify_state(True)


if __name__ == '__main__':
    unittest.main()
