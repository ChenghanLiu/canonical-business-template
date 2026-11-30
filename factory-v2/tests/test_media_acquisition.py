"""Real local HTTP and Chromium fixtures; no Internet, inference or product artwork."""
import base64
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import socket
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

from factory.browser_media import capture_image
from factory.media_search import rank_candidates, search_commons
from factory.product_media import (MAX_BYTES, MediaAcquirer, MediaUnavailable, acquire_selected,
                                   download, fetch_https, validate_image)
from factory.runner import ROOT
from test_product_media import png_bytes


class MediaAcquisitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Browser canvas creates controlled format fixtures, never supplied customer imagery.
        script = """
import {chromium} from './starter/frontend/node_modules/playwright/index.mjs';
const browser = await chromium.launch();
try {
 const page = await browser.newPage();
 console.log(JSON.stringify(await page.evaluate(() => {
   const c = document.createElement('canvas'); c.width = 640; c.height = 360;
   const ctx = c.getContext('2d'); ctx.fillStyle = '#188775'; ctx.fillRect(0,0,640,360);
   return ['image/jpeg','image/webp'].map(mime => ({mime, body:c.toDataURL(mime).split(',')[1]}));
 })));
} finally { await browser.close(); }
"""
        output = subprocess.run(['node', '--input-type=module', '-e', script], cwd=ROOT,
                                capture_output=True, text=True, timeout=20, check=True)
        cls.images = {'/image.png': (png_bytes(640, 360), 'image/png')}
        for item, extension in zip(json.loads(output.stdout), ('jpg', 'webp')):
            cls.images[f'/image.{extension}'] = (base64.b64decode(item['body']), item['mime'])
        cls.records = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                path = urlsplit(self.path).path
                cls.records.append((self.path, self.headers.get('Referer')))
                if path == '/redirect':
                    self.send_response(302)
                    self.send_header('Location', 'https://media.test/image.png')
                    self.end_headers()
                    return
                if path in ('/private', '/loop', '/insecure'):
                    self.send_response(302)
                    target = {'/private': 'https://127.0.0.1/image.png', '/loop': '/loop',
                              '/insecure': 'http://media.test/image.png'}[path]
                    self.send_header('Location', target)
                    self.end_headers()
                    return
                if path == '/large':
                    self.send_response(200)
                    self.send_header('Content-Length', str(MAX_BYTES + 1))
                    self.end_headers()
                    return
                if path == '/blocked.png' and not self.headers.get('Referer'):
                    self.send_response(403)
                    self.end_headers()
                    return
                if path == '/api.php':
                    pages = []
                    for index in range(8):
                        pages.append({'title': f'File:Photograph {index}.png', 'imageinfo': [{
                            'url': f'https://media.test/image.png?i={index}', 'descriptionurl': 'https://media.test/page',
                            'width': 640, 'height': 360, 'size': 5000, 'mime': 'image/png'}]})
                    body, mime = json.dumps({'query': {'pages': pages}}).encode(), 'application/json'
                elif path in ('/page', '/overlay', '/ambiguous', '/scripted', '/decorated', '/unrelated', '/preview', '/lazy'):
                    image = '<img id="chosen" src="https://media.test/blocked.png" width="640" height="360">'
                    if path == '/overlay':
                        image += '<div style="position:absolute;left:20px;top:60px">Cookie banner</div>'
                    elif path == '/ambiguous':
                        image += image.replace('id="chosen"', '')
                    elif path == '/scripted':
                        image = '<script>document.write(' + json.dumps(image) + ')</script>'
                    elif path == '/decorated':
                        image = image.replace('width="640"', 'style="border:10px solid red" width="640"')
                    elif path == '/unrelated':
                        image = image.replace('blocked.png', 'image.png')
                    elif path == '/preview':
                        image = image.replace('blocked.png', 'image.png')
                    elif path == '/lazy':
                        image = '<div style="height:1200px"></div>' + image.replace('<img', '<img loading="lazy"')
                    body = ('<html><head></head><body><nav>NOT PRODUCT ART</nav>' + image + '</body></html>').encode()
                    mime = 'text/html'
                elif path == '/blocked.png':
                    body, mime = cls.images['/image.png']
                elif path == '/html.png':
                    body, mime = b'<html>not an image</html>', 'image/png'
                elif path == '/corrupt.png':
                    body, mime = b'\x89PNG\r\n\x1a\ninvalid', 'image/png'
                elif path == '/tiny.png':
                    body, mime = png_bytes(16, 16), 'image/png'
                elif path in cls.images:
                    body, mime = cls.images[path]
                else:
                    self.send_response(404)
                    self.end_headers()
                    return
                self.send_response(200)
                self.send_header('Content-Type', mime)
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.frontend = self.folder / 'frontend'
        self.frontend.mkdir()
        self.intent = {'query': 'real landscape photograph', 'purpose': 'user landing', 'aspect': 'landscape'}

    def fetch(self, url, referer=None):
        # Only injected test transport maps the public logical URL to the local fixture.
        parts = urlsplit(url)
        connection = http.client.HTTPConnection(*self.server.server_address, timeout=1)
        response = None
        try:
            connection.request('GET', parts.path + ('?' + parts.query if parts.query else ''),
                               headers={'Referer': referer} if referer else {})
            response = connection.getresponse()
            if response.status != 200:
                raise MediaUnavailable(f'HTTP {response.status}')
            return response.read(MAX_BYTES + 1), response.getheader('Content-Type')
        finally:
            if response is not None:
                response.close()
            connection.close()

    def selected(self, path='/image.png', extension='png', **kwargs):
        return {'sourceUrl': 'https://media.test' + path, 'pageUrl': 'https://media.test/page',
                'localPath': f'public/assets/selected.{extension}', **kwargs}

    def candidate(self, path='/image.png', **kwargs):
        return {'sourceUrl': 'https://media.test' + path, 'pageUrl': 'https://media.test/page',
                'width': 640, 'height': 360, 'mime': 'image/png', 'title': 'Photograph', **kwargs}

    def acquisition(self, candidates, screenshot=None):
        return acquire_selected([self.intent], self.frontend, self.folder / 'media',
                                MediaAcquirer(downloader=self.fetch, screenshot=screenshot),
                                search=lambda _: candidates)

    def capture(self, page='/page', **kwargs):
        return capture_image({'sourceUrl': 'https://media.test/blocked.png',
                              'pageUrl': 'https://media.test' + page, 'selector': None, **kwargs},
                             fetch=self.fetch, timeout=8)

    def test_catalog_query_bounded_and_preserves_page_and_direct_urls(self):
        with patch('factory.media_search.API', 'https://media.test/api.php'):
            result = search_commons(self.intent, fetch=self.fetch)
        self.assertEqual(len(result), 5)
        self.assertEqual(result[0]['pageUrl'], 'https://media.test/page')
        self.assertTrue(result[0]['sourceUrl'].startswith('https://media.test/image.png'))
        query = parse_qs(urlsplit(self.records[-1][0]).query)
        self.assertEqual(query['gsrlimit'], ['5'])
        self.assertEqual(query['gsrsearch'], [self.intent['query']])
        self.assertEqual(query['gsrnamespace'], ['6'])

    def test_catalog_filters_tiny_icon_watermark_data_urls_and_unsupported_formats(self):
        changes = [{'width': 32}, {'title': 'Station icon.png'}, {'title': 'watermark preview.jpg'},
                   {'title': 'AI-generated photograph.jpg'},
                   {'sourceUrl': 'data:image/png;base64,abc'}, {'mime': 'image/svg+xml'},
                   {'width': 10000}, {'byteLength': MAX_BYTES + 1}]
        for change in changes:
            with self.subTest(change=change):
                self.assertEqual(rank_candidates([self.candidate(**change)], self.intent), [])

    def test_ranking_aspect_resolution_and_stable_order_without_aesthetic_score(self):
        candidates = [self.candidate('/square.png', width=400, height=400),
                      self.candidate('/wide.png', width=700, height=300),
                      self.candidate('/large.png', width=1280, height=720), self.candidate()]
        ranked = rank_candidates(candidates, self.intent)
        self.assertEqual([item['sourceUrl'] for item in ranked],
                         ['https://media.test/large.png', 'https://media.test/image.png', 'https://media.test/wide.png'])

    def test_portrait_square_and_numeric_aspect_supported(self):
        for aspect, width, height in [('portrait', 600, 800), ('square', 600, 600), (1.5, 600, 400)]:
            with self.subTest(aspect=aspect):
                self.assertEqual(len(rank_candidates([self.candidate(width=width, height=height)],
                                                     dict(self.intent, aspect=aspect))), 1)

    def test_png_jpeg_webp_downloads_really_decode_and_localize(self):
        for extension, mime in [('png', 'image/png'), ('jpg', 'image/jpeg'), ('webp', 'image/webp')]:
            with self.subTest(extension=extension):
                asset = MediaAcquirer(downloader=self.fetch).localize(
                    self.selected(f'/image.{extension}', extension), self.frontend, self.folder / f'{extension}.json')
                self.assertEqual(asset['acquisitionMethod'], 'download')
                self.assertEqual((asset['width'], asset['height']), (640, 360))
                self.assertEqual((self.frontend / asset['localPath']).read_bytes(), self.images[f'/image.{extension}'][0])
                self.assertEqual(asset['pageUrl'], 'https://media.test/page')

    def test_html_corrupt_tiny_and_mime_mismatch_do_not_trigger_screenshot(self):
        callback = Mock()
        for path in ('/html.png', '/corrupt.png', '/tiny.png', '/image.jpg'):
            with self.subTest(path=path), self.assertRaises((ValueError, RuntimeError)):
                MediaAcquirer(downloader=self.fetch, screenshot=callback).localize(
                    self.selected(path, minWidth=320, minHeight=180), self.frontend, self.folder / 'invalid.json')
        callback.assert_not_called()
        self.assertFalse((self.frontend / 'public/assets/selected.png').exists())

    def test_oversized_body_rejected_before_decode(self):
        with self.assertRaises(ValueError):
            validate_image(b'\x89PNG\r\n\x1a\n' + b'x' * MAX_BYTES, 'image/png',
                           Path('test.png'), self.folder / 'large.json')

    def test_default_selected_request_rejects_tiny_unusable_image(self):
        with self.assertRaisesRegex(ValueError, 'too small'):
            MediaAcquirer(downloader=self.fetch).localize(self.selected('/tiny.png'), self.frontend,
                                                       self.folder / 'tiny.json')

    def test_malformed_catalog_and_request_shapes_are_advisory(self):
        for payload in ([], {'query': None}, {'query': {'pages': None}}, {'error': {'code': 'busy'}}):
            with self.subTest(payload=payload):
                result = acquire_selected([self.intent], self.frontend, self.folder / 'media',
                                          search=lambda request: search_commons(request, fetch=lambda url:
                                              (json.dumps(payload).encode(), 'application/json')))
                self.assertEqual(result['status'], 'NO_MEDIA')
        for request in (None, 3, 'malformed'):
            self.assertEqual(acquire_selected([request], self.frontend, self.folder / 'media')['status'], 'NO_MEDIA')

    def test_empty_candidate_set_is_no_media_without_capture_or_download(self):
        download_mock, capture_mock = Mock(), Mock()
        result = acquire_selected([self.intent], self.frontend, self.folder / 'media',
                                  MediaAcquirer(downloader=download_mock, screenshot=capture_mock), search=lambda _: [])
        self.assertEqual(result['status'], 'NO_MEDIA')
        download_mock.assert_not_called()
        capture_mock.assert_not_called()

    def test_acquisition_deadline_stops_without_new_network_work(self):
        search = Mock()
        with patch('factory.product_media.MEDIA_BUDGET', 0):
            result = acquire_selected([self.intent], self.frontend, self.folder / 'media', search=search)
        search.assert_not_called()
        self.assertEqual(result['status'], 'NO_MEDIA')

    def test_search_count_one_stops_after_first_success(self):
        download_mock = Mock(side_effect=self.fetch)
        result = acquire_selected([self.intent], self.frontend, self.folder / 'media',
                                  MediaAcquirer(downloader=download_mock),
                                  search=lambda _: [self.candidate(f'/image.png?{i}') for i in range(5)])
        self.assertEqual(len(result['assets']), 1)
        self.assertEqual(download_mock.call_count, 1)

    def test_search_deduplicates_identical_direct_urls(self):
        self.assertEqual(len(rank_candidates([self.candidate(), self.candidate()], self.intent)), 1)

    def test_download_deadline_worker_and_transport_classification(self):
        with patch('factory.product_media.subprocess.run', side_effect=subprocess.TimeoutExpired('worker', 12)) as run:
            with self.assertRaisesRegex(MediaUnavailable, 'deadline'):
                download('https://media.test/image.png')
            self.assertEqual(run.call_args.kwargs['timeout'], 12)

    def public_fixture_transport(self):
        addresses = [(2, 1, 6, '', ('8.8.8.8', 443))]
        def create_local(*args, **kwargs):
            raw = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            raw.settimeout(1)
            raw.connect(self.server.server_address)
            return raw
        context = Mock()
        context.wrap_socket.side_effect = lambda raw, **_: raw
        return (patch('factory.product_media.socket.getaddrinfo', return_value=addresses),
                patch('factory.product_media.socket.create_connection', side_effect=create_local),
                patch('factory.product_media.ssl.create_default_context', return_value=context))

    def test_safe_redirect_download_revalidates_each_public_hop(self):
        a, b, c = self.public_fixture_transport()
        with a as dns, b, c:
            body, mime = fetch_https('https://media.test/redirect')
        self.assertEqual(body, self.images['/image.png'][0])
        self.assertEqual(mime, 'image/png')
        self.assertEqual(dns.call_count, 2)

    def test_redirect_to_private_target_and_loop_fail_closed(self):
        for path in ('/private', '/loop', '/insecure'):
            a, b, c = self.public_fixture_transport()
            with self.subTest(path=path), a as dns, b, c:
                if path == '/private':
                    dns.side_effect = [[(2, 1, 6, '', ('8.8.8.8', 443))], [(2, 1, 6, '', ('127.0.0.1', 443))]]
                with self.assertRaises((ValueError, MediaUnavailable)):
                    fetch_https('https://media.test' + path)

    def test_oversized_content_length_rejected_without_read(self):
        a, b, c = self.public_fixture_transport()
        with a, b, c, self.assertRaisesRegex(ValueError, 'byte limit'):
            fetch_https('https://media.test/large')

    def test_collision_safe_search_names_and_receipt_fields(self):
        first = self.acquisition([self.candidate()])
        old = self.frontend / first['assets'][0]['localPath']
        before = old.read_bytes()
        second = self.acquisition([self.candidate()])
        self.assertNotEqual(first['assets'][0]['localPath'], second['assets'][0]['localPath'])
        self.assertEqual(old.read_bytes(), before)
        asset = second['assets'][0]
        for key in ('pageUrl', 'sourceUrl', 'query', 'purpose', 'acquiredAt', 'sha256', 'byteLength'):
            self.assertIn(key, asset)
        self.assertEqual(asset['query'], self.intent['query'])
        self.assertEqual(asset['acquisitionMethod'], 'download')
        self.assertEqual(json.loads((self.folder / 'media/manifest.json').read_text()), second)

    def test_traversal_absolute_and_symlink_destination_rejected_before_network(self):
        fetch = Mock()
        for path in ('../backend/image.png', '/tmp/image.png', 'src/image.png', 'public/assets/../../src/a.png'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                MediaAcquirer(downloader=fetch).localize(self.selected(localPath=path), self.frontend,
                                                       self.folder / 'bad.json')
        (self.frontend / 'public').mkdir()
        (self.frontend / 'src').mkdir()
        (self.frontend / 'public/assets').symlink_to(self.frontend / 'src', target_is_directory=True)
        with self.assertRaises(ValueError):
            MediaAcquirer(downloader=fetch).localize(self.selected(), self.frontend, self.folder / 'bad.json')
        fetch.assert_not_called()

    def test_real_browser_captures_selected_img_not_navigation(self):
        data = self.capture()
        facts = validate_image(data, 'image/png', Path('capture.png'), self.folder / 'capture.json')
        self.assertEqual((facts['width'], facts['height']), (640, 360))
        self.assertTrue(any(path == '/blocked.png' and referer for path, referer in self.records))

    def test_default_capture_is_invoked_and_localized_after_technical_download_failure(self):
        with patch('factory.browser_media.download', side_effect=lambda url, **kw: self.fetch(url, kw.get('referer'))):
            asset = MediaAcquirer(downloader=self.fetch).localize(self.selected('/blocked.png'), self.frontend,
                                                                 self.folder / 'capture.json')
        self.assertEqual(asset['acquisitionMethod'], 'screenshot')
        self.assertEqual(asset['sourceUrl'], 'https://media.test/blocked.png')
        self.assertEqual(asset['pageUrl'], 'https://media.test/page')
        self.assertIn('403', asset['directFailure'])
        self.assertEqual((asset['width'], asset['height']), (640, 360))

    def test_overlay_ambiguous_decorated_script_only_and_unrelated_images_rejected(self):
        for page in ('/overlay', '/ambiguous', '/decorated', '/scripted', '/unrelated'):
            with self.subTest(page=page), self.assertRaises(MediaUnavailable):
                self.capture(page)

    def test_explicit_selector_still_requires_exact_image_identity(self):
        self.assertTrue(self.capture(selector='#chosen').startswith(b'\x89PNG'))
        with self.assertRaises(MediaUnavailable):
            self.capture(selector='nav')

    def test_explicit_rendered_preview_identity_preserves_original_and_exact_capture(self):
        with self.assertRaisesRegex(MediaUnavailable, 'exactly one img'):
            self.capture('/preview')
        data = self.capture('/preview', selector='#chosen', renderedSourceUrl='https://media.test/image.png')
        facts = validate_image(data, 'image/png', Path('preview.png'), self.folder / 'preview.json')
        self.assertEqual((facts['width'], facts['height']), (640, 360))
        request = self.selected('/blocked.png', pageUrl='https://media.test/preview', selector='#chosen',
                                renderedSourceUrl='https://media.test/image.png')
        with patch('factory.browser_media.download', side_effect=lambda url, **kw: self.fetch(url, kw.get('referer'))):
            asset = MediaAcquirer(downloader=self.fetch).localize(request, self.frontend, self.folder / 'selected.json')
        self.assertEqual(asset['sourceUrl'], 'https://media.test/blocked.png')
        self.assertEqual(asset['renderedSourceUrl'], 'https://media.test/image.png')
        self.assertEqual(asset['acquisitionMethod'], 'screenshot')
        self.assertIn('403', asset['directFailure'])
        with self.assertRaises(MediaUnavailable):
            self.capture('/preview', selector='#chosen', renderedSourceUrl='https://media.test/unrelated.png')

    def test_lazy_selected_image_is_decoded_after_scroll_before_capture(self):
        data = self.capture('/lazy', selector='#chosen')
        facts = validate_image(data, 'image/png', Path('lazy.png'), self.folder / 'lazy.json')
        self.assertEqual((facts['width'], facts['height']), (640, 360))

    def test_failed_fallback_retains_both_technical_and_selection_errors(self):
        with self.assertRaisesRegex(MediaUnavailable, r'Direct acquisition failed \(HTTP 403\).*exactly one img'):
            with patch('factory.browser_media.download', side_effect=lambda url, **kw: self.fetch(url, kw.get('referer'))):
                MediaAcquirer(downloader=self.fetch).localize(
                    self.selected('/blocked.png', pageUrl='https://media.test/unrelated'),
                    self.frontend, self.folder / 'failed.json')

    def test_insecure_rendered_image_identity_is_rejected_before_network(self):
        fetch = Mock()
        with self.assertRaises(ValueError):
            MediaAcquirer(downloader=fetch).localize(self.selected(renderedSourceUrl='http://media.test/image.png'),
                                                   self.frontend, self.folder / 'insecure.json')
        fetch.assert_not_called()

    def test_capture_timeout_closes_owned_browser_process(self):
        started = time.monotonic()
        with self.assertRaises(MediaUnavailable):
            capture_image({'sourceUrl': 'https://media.test/blocked.png', 'pageUrl': 'https://media.test/page'},
                          fetch=self.fetch, timeout=0.01)
        self.assertLess(time.monotonic() - started, 4)

    def test_bad_screenshot_independently_rejected_and_next_candidate_tried(self):
        callback = Mock(return_value=b'\x89PNG\r\n\x1a\ncorrupt')
        result = self.acquisition([self.candidate('/blocked.png'), self.candidate('/image.png')], callback)
        self.assertEqual(result['status'], 'ACQUIRED')
        self.assertEqual(result['assets'][0]['sourceUrl'], 'https://media.test/image.png')
        callback.assert_called_once()

    def test_screenshot_failure_tries_next_candidate_with_three_attempt_limit(self):
        callback = Mock(side_effect=MediaUnavailable('No clean image'))
        result = self.acquisition([self.candidate(f'/missing-{index}.png') for index in range(5)], callback)
        self.assertEqual(callback.call_count, 3)
        self.assertEqual(result['status'], 'NO_MEDIA')
        self.assertEqual(result['assets'], [])
        self.assertEqual(len(result['warnings']), 3)

    def test_all_search_failure_is_no_media_not_customer_failure(self):
        result = acquire_selected([self.intent], self.frontend, self.folder / 'media',
                                  search=Mock(side_effect=MediaUnavailable('offline')))
        self.assertEqual(result['status'], 'NO_MEDIA')
        self.assertEqual(result['warnings'][0]['fallback'], 'no-image Hero')

    def test_total_asset_budget_and_no_backend_or_requirements_writes(self):
        backend, requirements = self.folder / 'backend.txt', self.folder / 'requirements.md'
        backend.write_text('backend is frozen')
        requirements.write_text('requirements are frozen')
        requests = [dict(self.intent, count=3)] * 4
        result = acquire_selected(requests, self.frontend, self.folder / 'media',
                                  MediaAcquirer(downloader=self.fetch),
                                  search=lambda _: [self.candidate(f'/image.png?{i}') for i in range(5)])
        self.assertEqual(len(result['assets']), 6)
        self.assertEqual(backend.read_text(), 'backend is frozen')
        self.assertEqual(requirements.read_text(), 'requirements are frozen')

    def test_invalid_intents_fail_advisory_before_search(self):
        for change in ({'query': ''}, {'count': 20}, {'width': -1}, {'aspect': 'aesthetic'}, {'query': 'x' * 241}):
            search = Mock()
            result = acquire_selected([dict(self.intent, **change)], self.frontend, self.folder / 'media', search=search)
            self.assertEqual(result['status'], 'NO_MEDIA')
            search.assert_not_called()

    def test_six_selections_allowed_but_seven_rejected_before_acquisition(self):
        acquirer = Mock()
        acquirer.localize.side_effect = lambda request, *args, **kwargs: {'localPath':request['localPath']}
        requests = [dict(self.selected(), localPath=f'public/assets/entity-{index}.png') for index in range(6)]
        result = acquire_selected(requests, self.frontend, self.folder / 'six', acquirer=acquirer)
        self.assertEqual(len(result['assets']), 6)
        self.assertEqual(acquirer.localize.call_count, 6)
        with self.assertRaisesRegex(ValueError, 'at most six'):
            acquire_selected(requests + requests[:1], self.frontend, self.folder / 'seven', acquirer=acquirer)
        self.assertEqual(acquirer.localize.call_count, 6)

    def test_zero_or_one_image_is_valid_not_a_minimum_quota(self):
        search, capture = Mock(), Mock()
        result = acquire_selected([], self.frontend, self.folder / 'none',
                                  acquirer=MediaAcquirer(screenshot=capture), search=search)
        self.assertEqual((result['status'], result['assets'], result['warnings']), ('NO_MEDIA', [], []))
        search.assert_not_called()
        capture.assert_not_called()
        result = self.acquisition([self.candidate()])
        self.assertEqual((result['status'], len(result['assets'])), ('ACQUIRED', 1))


if __name__ == '__main__':
    unittest.main()
