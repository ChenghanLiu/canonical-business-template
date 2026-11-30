"""Provider-free acquisition: real Chromium, local HTTP transport, offline Vite proof."""
import base64
from contextlib import contextmanager
import copy
import functools
import hashlib
import http.client
import http.server
import json
import os
from pathlib import Path
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'requirement-workflow/blackbox'))
from generation import browser_assets as browser, demo_assets as assets
from generation.provider import boundary
from generation.tests.demo_asset_fixture import asset_entry, png_bytes, write_manifest


def request(**changes):
    return asset_entry(acquisitionRequirement='VISIBLE_IMAGE', **changes)


def restricted(status=429, retry_after=None):
    return assets.AssetError('Controlled HTTP %s' % status, 'ENVIRONMENT', status,
                             retry_after, status in assets.RETRYABLE_STATUSES)


def capture_result(item, body=None):
    body = png_bytes() if body is None else body
    return body, dict(status='PASS', browserResult='CAPTURED', browser='chromium',
        captureType='ELEMENT_SCREENSHOT', requestedUrl=item['sourceUrl'], finalUrl=item['sourceUrl'],
        capturedAt='2026-09-27T00:00:00Z', selectionMethod='DIRECT_IMAGE_DOCUMENT',
        target=dict(tagName='IMG', currentSrc=item['sourceUrl'], visible=True, unobscured=True,
                    naturalWidth=24, naturalHeight=24),
        sourceImage=assets.image_facts(png_bytes(), 'image/png', '.png'),
        boundingBox=dict(x=0, y=0, width=24, height=24))


def save_evidence(name, value):
    target = os.environ.get('BROWSER_ASSET_TEST_EVIDENCE')
    if target:
        path = Path(target)
        path.mkdir(parents=True, exist_ok=True)
        (path / (name + '.json')).write_text(json.dumps(value, indent=2) + '\n')


class BrowserAssetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.item = request()
        write_manifest(self.root, [self.item])

    def acquire(self, direct=None, capture=None):
        with patch.object(assets, 'download', side_effect=direct or restricted()) as fetch, \
                patch.object(assets.time, 'sleep'), \
                patch.object(browser, 'capture', return_value=capture or capture_result(self.item)) as shot:
            result = assets.check_assets(self.root, True)
        return result, fetch, shot

    def test_direct_success_never_launches_browser(self):
        result, fetch, shot = self.acquire([(png_bytes(), 'image/png')])
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual('DIRECT_DOWNLOAD', result['assets'][0]['acquisitionMethod'])
        shot.assert_not_called()
        fetch.assert_called_once()
        self.assertEqual(result, json.loads(json.dumps({'demoAssets': result}))['demoAssets'])

    def test_429_capture_preserves_all_failures_and_portable_provenance(self):
        result, fetch, shot = self.acquire()
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(3, fetch.call_count)
        shot.assert_called_once()
        item = result['assets'][0]
        self.assertEqual('BROWSER_SCREENSHOT', item['acquisitionMethod'])
        receipt = item['browserAcquisition']
        self.assertEqual(result, json.loads(json.dumps({'demoAssets': result}))['demoAssets'])
        self.assertEqual([429] * 3, [r['httpStatus'] for r in receipt['directFailures']])
        self.assertEqual(['FAIL'] * 3, [r['status'] for r in receipt['directFailures']])
        self.assertEqual(item['sourceUrl'], receipt['requestedUrl'])
        self.assertEqual(item['sourceUrl'], receipt['finalUrl'])
        self.assertEqual(item['contentHash'], receipt['image']['contentHash'])
        self.assertEqual(hashlib.sha256((self.root / item['localPath']).read_bytes()).hexdigest(), item['contentHash'])
        self.assertEqual([], list(self.root.rglob('.asset-*')))
        with patch.object(browser, 'capture', side_effect=AssertionError('offline')), \
                patch.object(assets, 'download', side_effect=AssertionError('offline')):
            self.assertEqual('PASS', assets.check_assets(self.root)['status'])
            self.assertEqual('PASS', assets.check_assets(self.root, True)['status'])

    def test_403_does_not_repeat_direct_request_before_browser(self):
        result, fetch, shot = self.acquire(restricted(403))
        self.assertEqual('PASS', result['status'], result)
        fetch.assert_called_once()
        shot.assert_called_once()

    def test_typed_html_can_use_browser(self):
        result, fetch, shot = self.acquire([(b'<html>fixture</html>', 'text/html')])
        self.assertEqual('PASS', result['status'], result)
        self.assertIn('HTML', result['assets'][0]['browserAcquisition']['directFailures'][0]['reason'])
        shot.assert_called_once()

    def test_transport_failure_can_use_browser(self):
        result, _, shot = self.acquire(ConnectionResetError('reset'))
        self.assertEqual('PASS', result['status'], result)
        shot.assert_called_once()

    def test_original_bytes_resolution_and_legacy_requirements_disable_capture(self):
        for requirement in ['ORIGINAL_BYTES', 'ORIGINAL_RESOLUTION', None]:
            with self.subTest(requirement=requirement):
                item = dict(self.item, acquisitionRequirement=requirement)
                if requirement is None:
                    del item['acquisitionRequirement']
                write_manifest(self.root, [item])
                result, _, shot = self.acquire()
                self.assertEqual('DEGRADED', result['status'])
                self.assertEqual([], result['assets'])
                shot.assert_not_called()

    def test_expected_original_hash_disables_browser_even_for_visible_image(self):
        plan = dict(schemaVersion=1, manifestHash=hashlib.sha256((self.root / assets.MANIFEST).read_bytes()).hexdigest(),
                    assets=[dict(localPath=self.item['localPath'], buildDependencies=[], expectedContentHash='0' * 64)])
        (self.root / assets.ACQUISITION_PLAN).write_text(json.dumps(plan))
        result, _, shot = self.acquire()
        self.assertEqual('DEGRADED', result['status'])
        shot.assert_not_called()
        result, _, shot = self.acquire([(png_bytes(), 'image/png')])
        self.assertEqual('FAIL', result['status'])
        shot.assert_not_called()

    def test_ineligible_integrity_tls_redirect_auth_and_size_failures(self):
        errors = [ssl.SSLCertVerificationError('bad TLS'), restricted(301), restricted(401), restricted(404),
                  assets.AssetError('transfer exceeds byte limit'), assets.AssetError('unsafe resolved IP'),
                  [(b'not an image', 'image/png')], [(b'x' * (assets.MAX_BYTES + 1), 'image/png')]]
        for error in errors:
            with self.subTest(error=str(error)[:60]):
                result, _, shot = self.acquire(error)
                self.assertNotEqual('PASS', result['status'])
                shot.assert_not_called()
                self.assertFalse((self.root / self.item['localPath']).exists())

    def test_unsafe_source_and_target_urls_fail_before_acquisition(self):
        for changed in [dict(sourceUrl='https://127.0.0.1/x'), dict(sourceUrl='file:///secret'),
                        dict(browserTarget={'imageUrl': 'https://169.254.169.254/x'})]:
            write_manifest(self.root, [dict(self.item, **changed)])
            result, fetch, shot = self.acquire()
            self.assertEqual('FAIL', result['status'])
            fetch.assert_not_called()
            shot.assert_not_called()

    def test_retry_after_cannot_be_bypassed_by_browser(self):
        result, fetch, shot = self.acquire(restricted(429, '3600'))
        self.assertEqual('DEGRADED', result['status'])
        fetch.assert_called_once()
        shot.assert_not_called()
        self.assertIn('Retry-After', result['unavailableAssets'][0]['reason'])

    def test_invalid_oversized_and_excess_dimension_capture_never_published(self):
        for data in [b'bad png', b'x' * (assets.MAX_BYTES + 1), png_bytes((4097, 16)), png_bytes((4096, 4096))]:
            with self.subTest(size=len(data)):
                result, _, _ = self.acquire(capture=capture_result(self.item, data))
                self.assertEqual('DEGRADED', result['status'], result)
                self.assertEqual('ENVIRONMENT', result['failureOwner'])
                self.assertFalse((self.root / self.item['localPath']).exists())

    def test_capture_normalizes_supported_local_formats(self):
        for suffix, mime in [('.jpg', 'image/jpeg'), ('.webp', 'image/webp')]:
            with self.subTest(suffix=suffix):
                self.item = request(localPath='frontend/public/demo-assets/sample' + suffix, publicPath='/demo-assets/sample' + suffix)
                write_manifest(self.root, [self.item])
                result, _, _ = self.acquire()
                self.assertEqual('PASS', result['status'], result)
                self.assertEqual(mime, result['assets'][0]['mimeType'])
                self.assertEqual('PASS', assets.check_assets(self.root)['status'])

    def test_unproven_fullpage_or_mismatched_receipt_is_framework_failure(self):
        for update in [dict(captureType='FULL_PAGE'), dict(selectionMethod='VISUAL_GUESS'),
                       dict(finalUrl='https://other.example.org/x'), dict(boundingBox=dict(x=0,y=0,width=500,height=500))]:
            data, receipt = capture_result(self.item)
            receipt.update(update)
            result, _, _ = self.acquire(capture=(data, receipt))
            self.assertEqual('FAIL', result['status'], result)
            self.assertEqual('FRAMEWORK', result['failureOwner'])
            self.assertFalse((self.root / self.item['localPath']).exists())

    def test_persisted_receipt_tampering_is_customer_integrity_failure(self):
        self.assertEqual('PASS', self.acquire()[0]['status'])
        original = json.loads((self.root / assets.MANIFEST).read_text())
        for key, value in [('acquisitionRequirement', 'ORIGINAL_BYTES'), ('contentHash', '0' * 64),
                           ('sourceUrl', 'https://other.example.org/x')]:
            doc = copy.deepcopy(original)
            doc['assets'][0][key] = value
            (self.root / assets.MANIFEST).write_text(json.dumps(doc))
            result = assets.check_assets(self.root)
            self.assertEqual('FAIL', result['status'], result)
            self.assertEqual('CUSTOMER_CODE', result['failureOwner'])

    def test_missing_previously_acquired_file_is_not_external_failure(self):
        self.assertEqual('PASS', self.acquire()[0]['status'])
        (self.root / self.item['localPath']).unlink()
        result = assets.check_assets(self.root)
        self.assertEqual('CUSTOMER_CODE', result['failureOwner'])

    def test_failed_browser_blocks_required_asset_without_customer_repair(self):
        with patch.object(assets, 'download', side_effect=restricted()), patch.object(assets.time, 'sleep'), \
                patch.object(browser, 'capture', side_effect=assets.AssetError('Browser timeout', 'ENVIRONMENT')):
            result = assets.check_assets(self.root, True)
        self.assertEqual('DEGRADED', result['status'], result)
        self.assertEqual('REQUIRED_DEMO_ASSET', result['degradationClass'])
        findings = boundary.stage2_findings({'demoAssets': result}, self.root / 'result.json')
        self.assertTrue(findings, findings)
        for finding in findings:
            self.assertEqual('ENVIRONMENT', finding['failureOwner'])
            self.assertFalse(finding['repairable'])
        from findings import is_repairable
        self.assertEqual([], [f for f in findings if is_repairable(f)])
        checks = {k: {'status': 'PASS'} for k in ('acceptanceHooks', 'backendBuild', 'customerTests', 'runtimeStartup')}
        checks.update(demoAssets=result, frontendBuild=dict(status='PASS', frontendExists=True,
            frontendKind='NPM', buildStepApplicable=True, buildStatus='PASS',
            verificationVersion=boundary.FRONTEND_VERIFICATION_VERSION))
        self.assertEqual('COMPLETED_WITH_FINDINGS', boundary.engineering_status(checks))
        self.assertEqual([], result['assets'])
        self.assertFalse(assets.presentation_degraded(result))

    def test_browser_relay_rejects_private_network_and_other_documents(self):
        for url, kind in [('https://127.0.0.1/x', 'image'), ('https://other.example.org/x', 'document'),
                          ('https://assets.example.org/x', 'script')]:
            with patch.object(browser.subprocess, 'run') as worker, self.assertRaises(assets.AssetError):
                browser.fetch_resource(url, kind, self.item['sourceUrl'], time.monotonic() + 2)
            worker.assert_not_called()

    def test_browser_relay_worker_is_time_bounded_and_provider_free(self):
        with patch.object(browser.subprocess, 'run', side_effect=subprocess.TimeoutExpired('fetch', 1)) as worker:
            with self.assertRaises(assets.AssetError) as caught:
                browser.fetch_resource(self.item['sourceUrl'], 'document', self.item['sourceUrl'], time.monotonic() + 1)
        self.assertEqual('ENVIRONMENT', caught.exception.owner)
        args = worker.call_args
        self.assertEqual(sys.executable, args.args[0][0])
        self.assertIn('--browser-fetch', args.args[0])
        self.assertLessEqual(args.kwargs['timeout'], 1)


@contextmanager
def controlled_source(mode='unique', status=429):
    pixels, requests = png_bytes((80, 60)), []
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            is_browser = self.headers.get('User-Agent') == 'CanonicalDemoAssetsBrowser/1.0'
            requests.append(dict(path=self.path, browser=is_browser))
            if not is_browser and status != 200:
                code, mime, body = status, 'text/plain', b'direct fetch restricted'
            elif self.path == '/photo.png' and mode != 'broken':
                code, mime, body = 200, 'image/png', pixels
            elif self.path != '/source':
                code, mime, body = 404, 'text/plain', b'missing'
            else:
                image = '<img id="photo" src="/photo.png" width="80" height="60">'
                if mode == 'ambiguous':
                    image += '<img src="/photo.png" width="80" height="60">'
                if mode == 'overlay':
                    image += '<div style="position:absolute;left:8px;top:8px;width:80px;height:60px">Banner</div>'
                if mode == 'clipped':
                    image = '<div style="overflow:hidden;width:40px;height:40px">' + image + '</div>'
                code, mime, body = 200, 'text/html', ('<!doctype html><html><body>' + image + '</body></html>').encode()
            self.send_response(code)
            self.send_header('Content-Type', mime)
            self.send_header('Retry-After', '0')
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, *args):
            pass
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    def fetch(url, browser_request):
        connection = http.client.HTTPConnection(*server.server_address, timeout=3)
        response = None
        try:
            connection.request('GET', urlsplit(url).path, headers={'User-Agent': 'CanonicalDemoAssetsBrowser/1.0' if browser_request else 'CanonicalDemoAssets/1.0'})
            response = connection.getresponse()
            data = response.read(assets.MAX_BYTES + 1)
            if response.status != 200:
                raise restricted(response.status, response.getheader('Retry-After'))
            return data, response.getheader('Content-Type')
        finally:
            if response:
                response.close()
            connection.close()
    def relay(url, kind, source, deadline):
        # Only this fixture transport maps a safe public URL to controlled local HTTP.
        # Production still pins public DNS and validates TLS in its fetch worker.
        assets.source_url(url)
        data, mime = fetch(url, True)
        result = dict(body=base64.b64encode(data).decode(), mimeType=mime)
        if mime == 'image/png':
            result['image'] = assets.image_facts(data, mime, '.png')
        return result
    try:
        with patch.object(assets, 'download', side_effect=lambda url, deadline: fetch(url, False)), \
                patch.object(browser, 'fetch_resource', side_effect=relay):
            yield requests
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class RealBrowserAssetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.item = request(sourceUrl='https://assets.example.org/source', browserTarget={'selector': 'img#photo'})
        write_manifest(self.root, [self.item])

    def test_real_429_capture_build_packaging_and_offline_browser_display(self):
        with controlled_source() as requests:
            result = assets.check_assets(self.root, True)
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(3, len([r for r in requests if not r['browser']]))
        item = result['assets'][0]
        self.assertEqual('ELEMENT_SCREENSHOT', item['browserAcquisition']['captureType'])
        self.assertEqual(80, item['width'])
        self.assertEqual(60, item['height'])
        frontend = self.root / 'frontend'
        (frontend / 'index.html').write_text('<!doctype html><html><body><img id="local" src="/demo-assets/sample.png"></body></html>')
        (frontend / 'package.json').write_text(json.dumps({'private': True, 'scripts': {'build': 'node "%s" build' % (ROOT / 'frontend/node_modules/vite/bin/vite.js')}}))
        # The source server is already stopped. The normal build uses only local bytes.
        built = boundary.verify_frontend_build(self.root)
        self.assertTrue(boundary.frontend_verification_passed(built), built)
        self.assertEqual(item['contentHash'], hashlib.sha256((frontend / 'dist/demo-assets/sample.png').read_bytes()).hexdigest())
        archive = shutil.make_archive(str(self.root / 'portable'), 'zip', frontend / 'dist')
        restored = self.root / 'restored'
        shutil.unpack_archive(archive, restored)
        self.assertEqual(item['contentHash'], hashlib.sha256((restored / 'demo-assets/sample.png').read_bytes()).hexdigest())
        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(restored)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = 'http://127.0.0.1:%s' % server.server_port
            served = assets.verify_served_assets(self.root, url)
            self.assertEqual('PASS', served['status'], served)
            script = """
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({headless:true});try{
 const p=await b.newPage();const requests=[];
 await p.route('**/*',async r=>{requests.push(r.request().url());
 if(new URL(r.request().url()).origin!==process.argv[1])return r.abort();await r.continue();});
 await p.goto(process.argv[1]);const size=await p.locator('#local').evaluate(i=>[i.naturalWidth,i.naturalHeight]);
 if(size[0]!==80||size[1]!==60||requests.some(u=>new URL(u).origin!==process.argv[1]))throw Error('offline proof failed');
 console.log(JSON.stringify({status:'PASS',size,requests}));
 }finally{await b.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
"""
            runtime = subprocess.run(['node', '-e', script, url], env=dict(os.environ, NODE_PATH=str(ROOT / 'frontend/node_modules')), capture_output=True, text=True, timeout=30)
            self.assertEqual(0, runtime.returncode, runtime.stderr)
            observation = json.loads(runtime.stdout)
            save_evidence('controlled-429-build-offline', dict(acquisition=result, requests=requests, build=built,
                served=served, restoredBrowser=observation, packageHash=hashlib.sha256(Path(archive).read_bytes()).hexdigest(),
                externalSourceStoppedBeforeBuild=True, realProviderInvoked=False))
            evidence = os.environ.get('BROWSER_ASSET_TEST_EVIDENCE')
            if evidence:
                shutil.copyfile(self.root / item['localPath'], Path(evidence) / 'captured-target.png')
                shutil.copyfile(self.root / assets.MANIFEST, Path(evidence) / assets.MANIFEST)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_real_403_capture(self):
        with controlled_source(status=403):
            result = assets.check_assets(self.root, True)
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(403, result['acquisition'][0]['attempts'][0]['httpStatus'])

    def test_real_html_exact_url_capture(self):
        self.item['browserTarget'] = {'imageUrl': 'https://assets.example.org/photo.png'}
        write_manifest(self.root, [self.item])
        with controlled_source(status=200):
            result = assets.check_assets(self.root, True)
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual('EXACT_IMAGE_URL', result['assets'][0]['browserAcquisition']['selectionMethod'])

    def test_real_ambiguous_target_blocks(self):
        self.item['browserTarget'] = {'selector': 'img'}
        write_manifest(self.root, [self.item])
        with controlled_source('ambiguous', 403):
            result = assets.check_assets(self.root, True)
        self.assertEqual('DEGRADED', result['status'], result)
        self.assertEqual('AMBIGUOUS_TARGET', result['acquisition'][0]['attempts'][-1]['browserResult'])
        self.assertFalse((self.root / self.item['localPath']).exists())
        save_evidence('controlled-ambiguous', result)

    def test_real_page_without_declared_target_never_accepted(self):
        del self.item['browserTarget']
        write_manifest(self.root, [self.item])
        with controlled_source(status=403):
            result = assets.check_assets(self.root, True)
        self.assertEqual('DEGRADED', result['status'], result)
        self.assertEqual('TARGET_IDENTITY_MISSING', result['acquisition'][0]['attempts'][-1]['browserResult'])

    def test_real_image_document_proves_its_own_identity(self):
        self.item['sourceUrl'] = 'https://assets.example.org/photo.png'
        del self.item['browserTarget']
        write_manifest(self.root, [self.item])
        with controlled_source(status=403):
            result = assets.check_assets(self.root, True)
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual('DIRECT_IMAGE_DOCUMENT', result['assets'][0]['browserAcquisition']['selectionMethod'])

    def test_real_unrendered_target_blocks(self):
        with controlled_source('broken', 403):
            result = assets.check_assets(self.root, True)
        self.assertEqual('DEGRADED', result['status'], result)
        self.assertEqual('ENVIRONMENT', result['failureOwner'])
        self.assertEqual([], result['assets'])

    def test_real_overlaid_and_clipped_target_blocks(self):
        for mode in ['overlay', 'clipped']:
            with self.subTest(mode=mode), controlled_source(mode, 403):
                result = assets.check_assets(self.root, True)
            self.assertEqual('DEGRADED', result['status'], result)
            self.assertEqual('TARGET_NOT_CLEANLY_VISIBLE', result['acquisition'][0]['attempts'][-1]['browserResult'])

    def test_real_browser_deadline_is_bounded_and_owned_process_exits(self):
        processes = []
        popen = subprocess.Popen
        def launch(*args, **kwargs):
            process = popen(*args, **kwargs)
            processes.append(process)
            return process
        with patch.object(browser.subprocess, 'Popen', side_effect=launch), \
                patch.object(browser, 'MAX_BROWSER_SECONDS', .1):
            with self.assertRaises(assets.AssetError) as caught:
                browser.capture(self.item, time.monotonic() + 10)
        self.assertEqual('ENVIRONMENT', caught.exception.owner)
        self.assertEqual(1, len(processes))
        self.assertIsNotNone(processes[0].poll())
        with self.assertRaises(ProcessLookupError):
            os.killpg(processes[0].pid, 0)

    def test_real_navigation_stall_is_environment_blocked(self):
        calls = []
        def stalled(url, kind, source, deadline):
            calls.append(kind)
            time.sleep(max(0, deadline - time.monotonic()) + .1)
            raise assets.AssetError('Controlled stalled document', 'ENVIRONMENT')
        started = time.monotonic()
        with patch.object(browser, 'fetch_resource', side_effect=stalled), \
                patch.object(browser, 'MAX_BROWSER_SECONDS', 2):
            with self.assertRaises(assets.AssetError) as caught:
                browser.capture(self.item, time.monotonic() + 5)
        self.assertEqual(['document'], calls)
        self.assertEqual('ENVIRONMENT', caught.exception.owner)
        self.assertLess(time.monotonic() - started, 7)


if __name__ == '__main__':
    unittest.main()
