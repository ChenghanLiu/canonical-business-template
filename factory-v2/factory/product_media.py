"""Optional host-owned real media: bounded discovery, localization, or NO_MEDIA."""
import base64
from datetime import datetime, timezone
import hashlib
import http.client
import ipaddress
import json
from pathlib import Path
import socket
import ssl
import subprocess
import sys
import time
from urllib.parse import urljoin, urlsplit

from .process import checked, write_json

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 8 * 1024 * 1024
DOWNLOAD_TIMEOUT = 12
MEDIA_BUDGET = 90
FORMATS = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}


class MediaUnavailable(OSError):
    """A technical acquisition failure may use the explicit browser tool interface."""


def public_url(value):
    if not isinstance(value, str) or any(ord(char) < 32 for char in value):
        raise ValueError('Media source URL must be a string without control characters')
    parts = urlsplit(value)
    if (parts.scheme != 'https' or not parts.hostname or parts.username or parts.password or
            parts.fragment or parts.port not in (None, 443)):
        raise ValueError('Media requires a public HTTPS URL without credentials, fragments or nonstandard ports')
    return parts


def fetch_https(url, referer=None, redirects=2):
    if referer:
        public_url(referer)
    parts = public_url(url)
    addresses = socket.getaddrinfo(parts.hostname, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global or
                            ipaddress.ip_address(a[4][0]).is_multicast for a in addresses):
        raise ValueError('Private/loopback/reserved media destinations are forbidden')
    connection = http.client.HTTPSConnection(parts.hostname, timeout=8)
    raw = socket.create_connection((addresses[0][4][0], 443), timeout=8)
    response = None
    try:
        context = ssl.create_default_context()
        context.set_alpn_protocols(['http/1.1'])
        connection.sock = context.wrap_socket(raw, server_hostname=parts.hostname)
        connection.request('GET', (parts.path or '/') + ('?' + parts.query if parts.query else ''),
                           headers={'Accept': '*/*', 'User-Agent': 'FactoryV2ProductMedia/1.0',
                                    **({'Referer': referer} if referer else {})})
        response = connection.getresponse()
        if response.status in (301, 302, 303, 307, 308):
            target = urljoin(url, response.getheader('Location', ''))
            public_url(target)
            if not redirects or target == url:
                raise MediaUnavailable('Media redirect limit exceeded')
            # Every hop is revalidated and DNS-pinned; never forward credentials.
            response.close()
            connection.close()
            raw.close()
            return fetch_https(target, referer, redirects - 1)
        if response.status != 200:
            raise MediaUnavailable(f'HTTP {response.status}')
        length = response.getheader('Content-Length')
        if length and int(length) > MAX_BYTES:
            raise ValueError('Media exceeds byte limit')
        data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError('Media exceeds byte limit')
        return data, response.getheader('Content-Type', '').split(';')[0].lower()
    finally:
        if response is not None:
            response.close()
        connection.close()
        raw.close()


def download(url, *, referer=None, timeout=DOWNLOAD_TIMEOUT):
    public_url(url)
    if referer:
        public_url(referer)
    # Worker deadline bounds DNS, TLS and response reads without granting the agent network.
    try:
        worker = subprocess.run([sys.executable, '-B', '-m', 'factory.product_media', '--fetch',
                                 json.dumps({'url': url, 'referer': referer})],
                                cwd=ROOT, capture_output=True, text=True, timeout=max(0.1, timeout))
    except subprocess.TimeoutExpired as exc:
        raise MediaUnavailable('Media download deadline exceeded') from exc
    try:
        result = json.loads(worker.stdout)
    except ValueError as exc:
        raise MediaUnavailable('Media worker returned no valid receipt') from exc
    if worker.returncode:
        kind = MediaUnavailable if result.get('technicalFailure') else ValueError
        raise kind(result.get('error', 'Media download failed'))
    return base64.b64decode(result['body'], validate=True), result['mime']


def validate_image(data, mime, destination, evidence, *, timeout=15):
    expected = FORMATS.get(destination.suffix.lower())
    signatures = {'image/png': data.startswith(b'\x89PNG\r\n\x1a\n'),
                  'image/jpeg': data.startswith(b'\xff\xd8\xff'),
                  'image/webp': data[:4] == b'RIFF' and data[8:12] == b'WEBP'}
    if not data or len(data) > MAX_BYTES or mime != expected or not signatures.get(mime):
        raise ValueError('Invalid image bytes, MIME, extension or byte length')
    result = checked(['node', ROOT / 'tools/validate_product_image.mjs'], ROOT, evidence,
                     timeout=timeout, stdin=json.dumps({'body': base64.b64encode(data).decode(), 'mime': mime}))
    facts = json.loads(result['stdout'])
    return dict(facts, sha256=hashlib.sha256(data).hexdigest(), byteLength=len(data))


class MediaAcquirer:
    def __init__(self, downloader=download, screenshot=None, validator=validate_image):
        self.downloader, self.screenshot, self.validator = downloader, screenshot, validator

    def localize(self, request, frontend, evidence, *, deadline=None):
        def remaining(cap):
            value = min(cap, deadline - time.monotonic()) if deadline else cap
            if value <= 0:
                raise MediaUnavailable('Media acquisition budget exhausted')
            return value

        url = request['sourceUrl']
        public_url(url)
        minimum_width, minimum_height = request.get('minWidth', 128), request.get('minHeight', 128)
        if any(type(v) is not int or not 16 <= v <= 4096 for v in (minimum_width, minimum_height)):
            raise ValueError('Invalid minimum media dimensions')
        if request.get('pageUrl'):
            public_url(request['pageUrl'])
        if request.get('renderedSourceUrl'):
            public_url(request['renderedSourceUrl'])
        relative = Path(request['localPath'])
        if (relative.is_absolute() or '..' in relative.parts or len(relative.parts) < 3 or
                relative.parts[:2] != ('public', 'assets') or relative.suffix.lower() not in FORMATS):
            raise ValueError('Media destination must be frontend-local public/assets/*.png|jpg|webp')
        destination = frontend / relative
        if (any((frontend / Path(*relative.parts[:n])).is_symlink() for n in range(1, len(relative.parts) + 1)) or
                not destination.resolve().is_relative_to(frontend.resolve()) or destination.exists()):
            raise ValueError('Media cannot escape frontend or overwrite an existing local asset')
        method, technical_failure = 'download', None
        try:
            data, mime = (download(url, timeout=remaining(DOWNLOAD_TIMEOUT)) if self.downloader is download
                          else self.downloader(url))
        except (MediaUnavailable, TimeoutError, ConnectionError) as exc:
            technical_failure = str(exc)
            target = {'sourceUrl': url, 'pageUrl': request.get('pageUrl'), 'selector': request.get('selector')}
            if request.get('renderedSourceUrl'):
                target['renderedSourceUrl'] = request['renderedSourceUrl']
            try:
                if self.screenshot is None:
                    from .browser_media import capture_image
                    data = capture_image(target, timeout=remaining(25))
                else:
                    data = self.screenshot(target)
            except (OSError, ValueError, RuntimeError) as fallback:
                raise MediaUnavailable(f'Direct acquisition failed ({technical_failure}); '
                                       f'selected-image fallback failed ({fallback})') from fallback
            mime, method = 'image/png', 'screenshot'
            relative = relative.with_suffix('.png')
            destination = frontend / relative
            if (destination.is_symlink() or not destination.resolve().is_relative_to(frontend.resolve()) or
                    destination.exists()):
                raise ValueError('Screenshot fallback cannot overwrite an existing asset')
        facts = (validate_image(data, mime, destination, evidence, timeout=remaining(15))
                 if self.validator is validate_image else self.validator(data, mime, destination, evidence))
        if facts['width'] < minimum_width or facts['height'] < minimum_height:
            raise ValueError('Image is too small for requested media intent')
        destination.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive creation protects unrelated assets even if another request races us.
        with destination.open('xb') as stream:
            stream.write(data)
        return {'localPath': relative.as_posix(), 'sourceUrl': url, 'acquisitionMethod': method,
                'pageUrl': request.get('pageUrl'), 'query': request.get('query'),
                'renderedSourceUrl': request.get('renderedSourceUrl'), 'selector': request.get('selector'),
                'acquiredAt': datetime.now(timezone.utc).isoformat(), 'purpose': request.get('purpose'),
                'directFailure': technical_failure, **facts}


def acquire_selected(requests, frontend, evidence, acquirer=None, search=None, *, deadline=None):
    if not isinstance(requests, list) or len(requests) > 6:
        raise ValueError('Product media input is a small JSON array, at most six selected resources')
    from .media_search import search_commons
    search = search or search_commons
    result = {'assets': [], 'warnings': [], 'searchAvailable': False, 'searches': [], 'status': 'NO_MEDIA'}
    acquirer = acquirer or MediaAcquirer()
    deadline = min(deadline, time.monotonic() + MEDIA_BUDGET) if deadline is not None else time.monotonic() + MEDIA_BUDGET
    for index, request in enumerate(requests):
        try:
            if len(result['assets']) >= 6:
                break
            if not isinstance(request, dict):
                raise ValueError('Media request must be an object')
            if 'sourceUrl' in request:
                candidates, count = [request], 1
            else:
                from .media_search import intent_limits, rank_candidates
                count, _, _ = intent_limits(request)
                if time.monotonic() >= deadline:
                    raise MediaUnavailable('Media acquisition budget exhausted')
                candidates = (search_commons(request, timeout=min(DOWNLOAD_TIMEOUT, deadline - time.monotonic()))
                              if search is search_commons else search(request))
                candidates = rank_candidates(candidates[:5], request)
                result['searchAvailable'] = True
                result['searches'].append({'query': request['query'], 'candidates': candidates})
            acquired = 0
            for attempt, candidate in enumerate(candidates[:3]):
                try:
                    if 'sourceUrl' not in request:
                        candidate = dict(candidate, query=request['query'], purpose=request.get('purpose'))
                        extension = next(s for s, m in FORMATS.items() if m == candidate['mime'])
                        stem = hashlib.sha256(candidate['sourceUrl'].encode()).hexdigest()[:16]
                        folder = frontend / 'public/assets/product'
                        name, suffix = f'real-{stem}', 0
                        while any((folder / f'{name}{ext}').exists() for ext in FORMATS):
                            suffix += 1
                            if suffix > 100:
                                raise ValueError('Media collision budget exhausted')
                            name = f'real-{stem}-{suffix}'
                        candidate['localPath'] = f'public/assets/product/{name}{extension}'
                    asset = acquirer.localize(candidate, frontend, evidence / f'{index + 1:02d}-{attempt + 1}.json',
                                             deadline=deadline)
                    result['assets'].append(asset)
                    acquired += 1
                    if acquired >= count or len(result['assets']) >= 6:
                        break
                except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
                    result['warnings'].append({'request': index + 1, 'candidate': attempt + 1,
                                               'error': str(exc), 'fallback': 'no-image Hero'})
            if not candidates:
                raise MediaUnavailable('No suitable real media candidates')
        except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
            result['warnings'].append({'request': index + 1, 'error': str(exc), 'fallback': 'no-image Hero'})
    result['status'] = 'ACQUIRED' if result['assets'] else 'NO_MEDIA'
    write_json(evidence / 'manifest.json', result)
    return result


if __name__ == '__main__':
    try:
        if len(sys.argv) != 3 or sys.argv[1] != '--fetch':
            raise ValueError('Only the host-owned --fetch worker is supported')
        request = json.loads(sys.argv[2])
        data, mime = fetch_https(request['url'], request.get('referer'))
        print(json.dumps({'body': base64.b64encode(data).decode(), 'mime': mime}))
    except Exception as exc:
        print(json.dumps({'error': str(exc), 'technicalFailure': isinstance(exc, OSError)}))
        raise SystemExit(1)
