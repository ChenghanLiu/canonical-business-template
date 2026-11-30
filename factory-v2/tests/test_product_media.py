"""Host media tests use controlled bytes, never external search or a provider."""
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import Mock, patch
import zlib

from factory.product_media import MediaAcquirer, MediaUnavailable, acquire_selected, fetch_https, validate_image
from factory.runner import ROOT


def png_bytes(width=32, height=32):
    def chunk(name, data):
        return struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress((b'\0' + b'\x18\x87\x75' * width) * height)) + chunk(b'IEND', b''))


class ProductMediaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.frontend = self.folder / 'frontend'
        self.frontend.mkdir()
        self.request = {'sourceUrl': 'https://example.test/image.png', 'localPath': 'public/assets/anchor.png',
                        'purpose': 'landing', 'minWidth': 32, 'minHeight': 32}

    def acquire(self, acquirer, request=None):
        return acquirer.localize(request or self.request, self.frontend, self.folder / 'decode.json')

    def test_controlled_download_really_decodes_and_localizes(self):
        image = png_bytes()
        result = self.acquire(MediaAcquirer(downloader=lambda _: (image, 'image/png')))
        self.assertEqual(result['acquisitionMethod'], 'download')
        self.assertEqual((result['width'], result['height']), (32, 32))
        self.assertEqual((self.frontend / result['localPath']).read_bytes(), image)
        self.assertEqual(result['sourceUrl'], self.request['sourceUrl'])

    def test_invalid_and_corrupt_images_rejected_without_screenshot_fallback(self):
        fallback = Mock(return_value=png_bytes())
        for data in (b'<html>denied</html>', b'\x89PNG\r\n\x1a\ncorrupt'):
            with self.subTest(data=data), self.assertRaises((ValueError, RuntimeError)):
                self.acquire(MediaAcquirer(downloader=lambda _: (data, 'image/png'), screenshot=fallback))
        fallback.assert_not_called()
        self.assertFalse((self.frontend / self.request['localPath']).exists())

    def test_technical_failure_uses_explicit_screenshot_tool_and_records_original_source(self):
        callback = Mock(return_value=png_bytes())
        download = Mock(side_effect=MediaUnavailable('HTTP 403 anti-hotlinking'))
        result = self.acquire(MediaAcquirer(downloader=download, screenshot=callback))
        callback.assert_called_once_with({'sourceUrl': self.request['sourceUrl'], 'pageUrl': None, 'selector': None})
        self.assertEqual(result['acquisitionMethod'], 'screenshot')
        self.assertEqual(result['sourceUrl'], self.request['sourceUrl'])
        self.assertIn('403', result['directFailure'])
        self.assertTrue((self.frontend / result['localPath']).is_file())

    def test_missing_media_is_advisory_without_fake_search_or_generated_fallback(self):
        result = acquire_selected([self.request], self.frontend, self.folder / 'media',
                                  MediaAcquirer(downloader=Mock(side_effect=MediaUnavailable('offline')),
                                                screenshot=Mock(side_effect=MediaUnavailable('offline'))))
        self.assertEqual(result['assets'], [])
        self.assertFalse(result['searchAvailable'])
        self.assertEqual(result['warnings'][0]['fallback'], 'no-image Hero')
        self.assertEqual(json.loads((self.folder / 'media/manifest.json').read_text()), result)

    def test_media_cannot_escape_overwrite_or_use_nonpublic_transport(self):
        download = Mock(return_value=(png_bytes(), 'image/png'))
        acquirer = MediaAcquirer(downloader=download)
        for field, value in (('localPath', '../backend/source.png'), ('localPath', '/tmp/anchor.png'),
                             ('sourceUrl', 'http://example.test/a.png'), ('sourceUrl', 'file:///tmp/a.png'),
                             ('sourceUrl', 'https://user:secret@example.test/a.png')):
            request = dict(self.request, **{field: value})
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.acquire(acquirer, request)
        download.assert_not_called()
        target = self.frontend / self.request['localPath']
        target.parent.mkdir(parents=True)
        target.write_bytes(b'preserve existing asset')
        with self.assertRaises(ValueError):
            self.acquire(acquirer)
        self.assertEqual(target.read_bytes(), b'preserve existing asset')

    def test_private_destination_rejected_before_connect(self):
        for address in ('127.0.0.1', '10.0.0.1', '224.0.0.1'):
            with self.subTest(address=address), \
                 patch('factory.product_media.socket.getaddrinfo', return_value=[(2, 1, 6, '', (address, 443))]), \
                 patch('factory.product_media.socket.create_connection') as connect:
                with self.assertRaises(ValueError):
                    fetch_https('https://example.test/a.png')
                connect.assert_not_called()

    def test_malformed_selected_url_is_advisory_without_network(self):
        result = acquire_selected([dict(self.request, sourceUrl={})], self.frontend, self.folder / 'malformed')
        self.assertEqual(result['assets'], [])
        self.assertIn('must be a string', result['warnings'][0]['error'])


if __name__ == '__main__':
    unittest.main()
