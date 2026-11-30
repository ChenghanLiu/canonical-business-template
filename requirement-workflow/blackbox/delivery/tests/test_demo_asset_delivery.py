import json
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
import zipfile
from pathlib import Path
from unittest.mock import patch

BLACKBOX = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BLACKBOX))
from generation import demo_assets as assets
from generation.provider import boundary
from generation.tests.demo_asset_fixture import asset_entry, png_bytes, write_manifest
from delivery import portable_delivery as delivery

class DemoAssetDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='demo-asset-fixture-', dir=str(delivery.CUSTOMER_ROOT))
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.customer = self.base / 'customer'
        shutil.copytree(BLACKBOX / 'generation/tests/fixtures/demo-content', self.customer)
        entry = asset_entry(localPath='backend/src/main/resources/static/demo-assets/sample.png')
        write_manifest(self.customer, [entry])
        with patch.object(assets, 'download', return_value=(png_bytes(), 'image/png')):
            result = assets.check_assets(self.customer, True)
        self.assertEqual('PASS', result['status'], result)
        self.acceptance = {name: {'status': 'PASS'} for name in ['stage3', 'stage4', 'stage5']}

    def deliver(self, verifier):
        return delivery.create_portable_delivery(self.customer, delivery.functional_source_hash(self.customer),
            self.acceptance, self.base / 'delivery', self.base / 'restore', restore_verifier=verifier, run_id='asset-fixture')

    def test_native_java_seed_bootstrap_and_local_asset_survive_fresh_restore(self):
        self.native_restore(False)

    def test_optional_placeholder_real_build_browser_and_findings_delivery_restore(self):
        self.native_restore(True)

    def native_restore(self, optional):
        expected_assets = 'DEGRADED' if optional else 'PASS'
        if optional:
            entry = asset_entry(required=False, localPath='backend/src/main/resources/static/demo-assets/sample.png')
            (self.customer / entry['localPath']).unlink()
            write_manifest(self.customer, [entry])
            with patch.object(assets, 'download', side_effect=assets.AssetError('HTTP 429 fixture', 'ENVIRONMENT', 429, '60', True)):
                result = assets.check_assets(self.customer, True)
            self.assertTrue(assets.presentation_degraded(result), result)
            frontend = self.customer / 'frontend'
            (frontend / 'package.json').write_text(json.dumps({'name': 'optional-asset-fixture', 'version': '1.0.0',
                'scripts': {'build': 'node build.cjs'}}))
            (frontend / 'build.cjs').write_text("const fs=require('node:fs');fs.mkdirSync('dist',{recursive:true});fs.copyFileSync('../backend/src/main/resources/static/demo-assets/sample.png','dist/sample.png');")

        def verify(restored, run_id, runtime):
            self.assertNotEqual(self.customer, restored)
            for relative in [assets.MANIFEST, 'backend/src/main/resources/static/demo-assets/sample.png']:
                self.assertEqual(0o644, stat.S_IMODE((restored / relative).stat().st_mode))
            backend = boundary.verify_backend_build(restored)
            self.assertEqual('PASS', backend['status'], backend.get('stdout', '') + backend.get('stderr', ''))
            summaries = [line for line in backend['stdout'].splitlines() if 'Tests run:' in line]
            self.assertTrue(any('Tests run: 3, Failures: 0, Errors: 0' in line for line in summaries), summaries)
            print('JAVA_DEMO_BOOTSTRAP_TESTS ' + json.dumps(summaries), flush=True)
            frontend = boundary.verify_frontend_build(restored)
            with socket.socket() as candidate:
                candidate.bind(('127.0.0.1', 0))
                port = candidate.getsockname()[1]
            url = 'http://127.0.0.1:%s' % port
            command = ['java', '-jar', str(restored / 'backend/target/demo-content-1.0.0.jar'),
                       '--server.address=127.0.0.1', '--server.port=' + str(port),
                       '--spring.datasource.url=jdbc:h2:file:' + str(self.base / 'fresh-runtime/demo'),
                       '--logging.level.root=ERROR', '--spring.main.banner-mode=off']
            process = subprocess.Popen(command, cwd=str(restored), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                probe = delivery.probe_url(url + '/state', 30)
                self.assertEqual('PASS', probe['status'], probe)
                with urllib.request.urlopen(url + '/state', timeout=5) as response:
                    state = json.load(response)
                self.assertEqual({'actors': 3, 'items': 2, 'relationships': 2, 'states': ['APPROVED', 'PENDING']}, state)
                serving = assets.verify_served_assets(restored, url)
                self.assertEqual(expected_assets, serving['status'], serving)
                script = """const {chromium}=require(process.env.PLAYWRIGHT_MODULE);(async()=>{const b=await chromium.launch({headless:true});try{const p=await b.newPage();const requests=[];p.on('request',r=>requests.push(r.url()));await p.goto(process.argv[1]);await p.waitForFunction(()=>document.querySelector('img').naturalWidth===24&&document.querySelector('#state').textContent.includes('APPROVED'));if(requests.some(u=>!u.startsWith(process.argv[1])))throw Error('remote display dependency');if(process.env.DEMO_CAPABILITY_EVIDENCE)await p.screenshot({path:process.env.DEMO_CAPABILITY_EVIDENCE+'/fresh-restore-fixture.png'});console.log(JSON.stringify({status:'PASS',naturalWidth:await p.locator('img').evaluate(e=>e.naturalWidth),localRequests:requests.length}));}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)})"""
                playwright = BLACKBOX.parents[1] / 'frontend/node_modules/playwright'
                if optional:
                    script = script.replace('naturalWidth===24', 'naturalWidth===256')
                with patch.dict(os.environ, {'PLAYWRIGHT_MODULE': str(playwright)}, clear=False):
                    browser = boundary.run_command(['node', '-e', script, url], restored, 30)
                self.assertEqual('PASS', browser['status'], browser)
                print('FRESH_RESTORE_BROWSER ' + browser['stdout'].strip(), flush=True)
                return {'backendBuild': backend, 'frontendBuild': frontend,
                        'runtime': {'status': 'PASS', 'backendReachable': True, 'frontendReachable': True, 'demoAssets': serving}}
            finally:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
        with patch.object(assets, 'download', side_effect=AssertionError('Original web source is offline')):
            if optional:
                from canonical_services import package_with_findings
                result = package_with_findings(self.customer, self.base / 'delivery', self.base / 'restore',
                    'optional-asset-fixture', {'sourceHash': boundary.tree_hash(self.customer),
                    'functionalSourceHash': delivery.functional_source_hash(self.customer)},
                    {'acceptance': {'status': 'BLOCKED', 'reason': 'Explicit fixture presentation finding'}}, verify)
                self.assertEqual('COMPLETED_WITH_FINDINGS', result['status'], result)
                self.assertTrue(result['deliveryProduced'])
                self.assertTrue(result['restoreEngineeringPassed'], result)
                self.assertIsNone(result['acceptedSourceHash'])
                self.assertFalse(result['deliveryFullyVerified'])
                self.assertEqual(result['packagedSourceHash'], result['restoredSourceHash'])
                self.assertEqual('DEGRADED', result['restoredDemoAssets']['status'])
            else:
                result = self.deliver(verify)
                self.assertEqual('PASS', result['status'], result)
                self.assertEqual(result['acceptedSourceHash'], result['restoredSourceHash'])
        archive_path = result['archive'] if optional else result['evidenceRefs']['archive']
        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            if optional:
                self.assertIn('demo-asset-fallbacks.json', names)
            self.assertIn('demo-assets-manifest.json', names)
            self.assertIn('backend/src/main/resources/static/demo-assets/sample.png', names)
            self.assertIn('backend/src/main/java/fixture/DemoApplication.java', names)
            for relative in [assets.MANIFEST, 'backend/src/main/resources/static/demo-assets/sample.png']:
                self.assertEqual(0o644, stat.S_IMODE(archive.getinfo(relative).external_attr >> 16))
        print('FRESH_RESTORE_DEMO_ASSETS ' + json.dumps({'status': result['status'], 'sourceOffline': True,
            'assetStatus': expected_assets, 'acceptedEqualsRestored': result['acceptedSourceHash'] == result['restoredSourceHash']}), flush=True)

    def test_missing_required_local_asset_blocks_delivery_before_verifier(self):
        (self.customer / 'backend/src/main/resources/static/demo-assets/sample.png').unlink()
        called = []
        result = self.deliver(lambda *args: called.append(True))
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('CUSTOMER_DELIVERY', result['failureOwner'])
        self.assertFalse(called)
        self.assertFalse(result['archiveHash'])

    def test_restore_callback_cannot_omit_asset_serving_proof(self):
        def fake(restored, *args):
            return {'backendBuild': {'status': 'PASS'}, 'frontendBuild': boundary.verify_frontend_build(restored),
                    'runtime': {'status': 'PASS', 'backendReachable': True, 'frontendReachable': True}}
        result = self.deliver(fake)
        self.assertEqual('FAIL', result['status'])

    def test_required_asset_in_excluded_cache_is_not_silently_dropped(self):
        doc = json.loads((self.customer / assets.MANIFEST).read_text())
        old = self.customer / doc['assets'][0]['localPath']
        new = self.customer / 'frontend/dist/sample.png'
        new.parent.mkdir(parents=True)
        old.rename(new)
        doc['assets'][0]['localPath'] = 'frontend/dist/sample.png'
        (self.customer / assets.MANIFEST).write_text(json.dumps(doc))
        result = self.deliver(lambda *args: self.fail('Verifier must not run'))
        self.assertEqual('FAIL', result['status'])
        self.assertFalse(result['archiveHash'])

if __name__ == '__main__':
    unittest.main()
