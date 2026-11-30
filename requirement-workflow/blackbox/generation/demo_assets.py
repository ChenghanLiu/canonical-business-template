"""Bounded web-image acquisition and offline provenance checks; no business model."""

import base64
import datetime
import hashlib
import http.client
import io
import ipaddress
import json
import os
import re
import socket
import ssl
import subprocess
import sys
import tempfile
import time
from pathlib import Path, PurePosixPath
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit

MANIFEST = 'demo-assets-manifest.json'
MAX_BYTES = 3 * 1024 * 1024
MAX_ASSETS = 20
MAX_TOTAL_BYTES = 30 * 1024 * 1024
MAX_MANIFEST_BYTES = 64 * 1024
LICENSES = {'CC0-1.0', 'PUBLIC-DOMAIN', 'CC-BY-4.0', 'CC-BY-SA-4.0',
            'CC-BY-3.0', 'CC-BY-SA-3.0', 'CC-BY-2.0', 'CC-BY-SA-2.0'}
FORMATS = {'PNG': ('image/png', {'.png'}), 'JPEG': ('image/jpeg', {'.jpg', '.jpeg'}),
           'WEBP': ('image/webp', {'.webp'})}
REQUEST_FIELDS = {'localPath', 'publicPath', 'sourceUrl', 'sourceProvider', 'licenseId',
                  'licenseUrl', 'licenseNote', 'origin', 'required'}
RECEIPT_FIELDS = {'retrievedAt', 'contentHash', 'mimeType', 'width', 'height', 'byteLength'}
OPTIONAL_REQUEST_FIELDS = {'acquisitionRequirement', 'browserTarget'}
ACQUISITION_FIELDS = {'acquisitionMethod', 'browserAcquisition'}
ACQUISITION_PLAN = 'demo-asset-acquisition.json'
SOURCE_FIELDS = {'sourceUrl', 'sourceProvider', 'licenseId', 'licenseUrl', 'licenseNote'}
BUILD_CHECKS = {'backendBuild', 'frontendBuild', 'backendTests', 'frontendTests'}
RETRYABLE_STATUSES = {429, 502, 503, 504}
MAX_ACQUISITION_ATTEMPTS = 3
MAX_RETRY_WAIT = 15


class AssetError(ValueError):
    def __init__(self, message, owner='CUSTOMER_CODE', http_status=None, retry_after=None, retryable=False, presentation_unavailable=False, browser_eligible=False):
        super().__init__(message)
        self.owner = owner
        self.http_status = http_status
        self.retry_after = retry_after
        self.retryable = retryable
        self.presentation_unavailable = presentation_unavailable
        self.browser_eligible = browser_eligible


def transient_transport_error(exc):
    return isinstance(exc, (TimeoutError, ConnectionResetError, ConnectionAbortedError,
                            http.client.RemoteDisconnected)) and not isinstance(exc, ssl.SSLError)


def acquisition_plan(root, doc):
    """Optional acquisition-only metadata; the portable provenance format is unchanged."""
    path = local_path(root, ACQUISITION_PLAN)
    if not path.exists():
        return {}, None
    if path.stat().st_size > MAX_MANIFEST_BYTES:
        raise AssetError('Acquisition plan exceeds size limit.')
    data = path.read_bytes()
    plan = json.loads(data)
    if (not isinstance(plan, dict) or set(plan) != {'schemaVersion', 'manifestHash', 'assets'}
            or type(plan['schemaVersion']) is not int or plan['schemaVersion'] != 1
            or plan['manifestHash'] != hashlib.sha256(local_path(root, MANIFEST).read_bytes()).hexdigest()
            or not isinstance(plan['assets'], list) or len(plan['assets']) > MAX_ASSETS):
        raise AssetError('Acquisition plan must bind the exact pending manifest.')
    declared = {item['localPath']: item for item in doc['assets']}
    result = {}
    for item in plan['assets']:
        if (not isinstance(item, dict) or not {'localPath', 'buildDependencies'} <= set(item)
                or set(item) - {'localPath', 'buildDependencies', 'expectedContentHash', 'alternates'}):
            raise AssetError('Invalid acquisition plan entry.')
        name = item['localPath']
        if not isinstance(name, str) or name not in declared or name in result:
            raise AssetError('Acquisition plan paths must identify distinct declared assets.')
        deps = item['buildDependencies']
        if not isinstance(deps, list) or any(not isinstance(x, str) or x not in BUILD_CHECKS for x in deps) or len(deps) != len(set(deps)):
            raise AssetError('Invalid asset build dependency; only existing Stage-2 checks are allowed.')
        alternates = item.get('alternates', [])
        expected = item.get('expectedContentHash')
        if not isinstance(alternates, list) or len(alternates) > 2:
            raise AssetError('At most two explicit alternate sources are allowed.')
        if (alternates or expected is not None) and (not isinstance(expected, str) or not re.fullmatch('[0-9a-f]{64}', expected)):
            raise AssetError('Fallback requires an expected SHA-256 for the same exact asset bytes.')
        sources = {declared[name]['sourceUrl']}
        hosts = {source_url(declared[name]['sourceUrl']).hostname}
        for candidate in alternates:
            if not isinstance(candidate, dict) or set(candidate) != SOURCE_FIELDS:
                raise AssetError('Alternate source requires complete provenance.')
            host = source_url(candidate['sourceUrl']).hostname
            source_url(candidate['licenseUrl'], allow_fragment=True)
            if (candidate['licenseId'] not in LICENSES or any(not isinstance(candidate[k], str) or not candidate[k].strip()
                    for k in ['sourceProvider', 'licenseNote']) or candidate['sourceUrl'] in sources or host in hosts):
                raise AssetError('Alternate source license/credit or URL is invalid.')
            sources.add(candidate['sourceUrl'])
            hosts.add(host)
        result[name] = item
    return result, hashlib.sha256(data).hexdigest()


def retry_delay(value, attempt, now):
    if isinstance(value, str):
        try:
            if re.fullmatch('[0-9]+', value.strip()):
                return float(int(value.strip()))
            date = parsedate_to_datetime(value)
            if date.tzinfo is not None:
                return max(0, date.timestamp() - now)
        except (ValueError, TypeError, OverflowError):
            pass
    return min(2 ** (attempt - 1), MAX_RETRY_WAIT)


def acquire_image(item, policy, deadline, attempts, cache):
    from generation import browser_assets
    sources = [{key: item[key] for key in SOURCE_FIELDS}] + policy.get('alternates', [])
    used = 0
    last = None
    for index, candidate in enumerate(sources):
        # Reserve one attempt for each preapproved mirror; the cap is per asset,
        # not per provider. A fallback cannot multiply the network budget.
        limit = MAX_ACQUISITION_ATTEMPTS - (len(sources) - index - 1)
        while used < limit:
            if time.monotonic() >= deadline:
                raise AssetError('Asset acquisition deadline exceeded.', 'ENVIRONMENT')
            used += 1
            event = dict(candidate, attempt=used, delayUsedSeconds=0, status='FAIL', acquisitionMethod='DIRECT_DOWNLOAD')
            attempts.append(event)
            tick = time.monotonic()
            try:
                url = candidate['sourceUrl']
                event['source'] = 'IN_CALL_REUSE' if url in cache else 'NETWORK'
                if url not in cache:
                    cache[url] = download(url, min(deadline, time.monotonic() + 15))
                data, mime = cache[url]
                event['httpStatus'] = 200
                if mime in {'text/html', 'application/xhtml+xml'}:
                    raise AssetError('Direct source returned an HTML document, not image bytes.',
                                     'ENVIRONMENT', browser_eligible=True)
                try:
                    facts = image_facts(data, mime, Path(item['localPath']).suffix)
                except AssetError as exc:
                    exc.presentation_unavailable = True
                    if item['required'] is False:
                        exc.owner = 'ENVIRONMENT'
                    raise
                if policy.get('expectedContentHash') and facts['contentHash'] != policy['expectedContentHash']:
                    raise AssetError('Acquired asset differs from approved exact-byte fallback identity.')
                event.update(status='PASS', contentHash=facts['contentHash'])
                return data, facts, dict(candidate, acquisitionMethod='DIRECT_DOWNLOAD')
            except (AssetError, OSError, http.client.HTTPException) as exc:
                last = exc if isinstance(exc, AssetError) else AssetError(str(exc), 'ENVIRONMENT',
                    retryable=transient_transport_error(exc),
                    browser_eligible=isinstance(exc, OSError) and not isinstance(exc, ssl.SSLError))
                event.update(httpStatus=last.http_status or event.get('httpStatus'), reason=str(last),
                             failureOwner=last.owner, retryAfter=last.retry_after,
                             presentationUnavailable=last.presentation_unavailable)
                unavailable = last.retryable or last.http_status in {404, 410}
                if not unavailable:
                    if browser_assets.eligible(item, policy, last):
                        break
                    raise last
                if not last.retryable or used >= limit:
                    break
                delay = retry_delay(last.retry_after, used, time.time())
                event['requestedDelaySeconds'] = delay
                if delay > MAX_RETRY_WAIT or delay >= deadline - time.monotonic():
                    event['retrySuppressed'] = 'Retry-After/backoff exceeds bounded remaining wait.'
                    break
                event['delayUsedSeconds'] = delay
                time.sleep(delay)
            finally:
                event['durationSeconds'] = round(time.monotonic() - tick, 3)
    if last and browser_assets.eligible(item, policy, last):
        event = dict(attempt=len(attempts) + 1, acquisitionMethod='BROWSER_SCREENSHOT',
                     sourceUrl=item['sourceUrl'], status='BLOCKED', failureOwner='ENVIRONMENT')
        direct_failures = [dict(row) for row in attempts]
        attempts.append(event)
        tick = time.monotonic()
        try:
            if last.retry_after is not None:
                delay = retry_delay(last.retry_after, used, time.time())
                event['requestedDelaySeconds'] = delay
                if delay > MAX_RETRY_WAIT or delay >= deadline - time.monotonic():
                    raise AssetError('Browser fallback cannot bypass bounded Retry-After.', 'ENVIRONMENT')
                time.sleep(delay)
                event['delayUsedSeconds'] = delay
            data, capture = browser_assets.capture(item, deadline)
            # The screenshot has an independent decode/size gate before conversion
            # or publication; an injected or malformed browser result is not proof.
            data, facts = browser_assets.validated_image(data, Path(item['localPath']).suffix)
            capture.update(directFailures=direct_failures, localPath=item['localPath'], image=facts,
                           requestHash=browser_assets.request_hash(item))
            try:
                browser_assets.validate_receipt(item, capture, facts)
            except AssetError as exc:
                exc.owner = 'FRAMEWORK'
                raise
            event.update(status='PASS', failureOwner='', contentHash=facts['contentHash'], browserAcquisition=capture)
            return data, facts, dict(origin='PUBLIC_PAGE_SCREENSHOT_FALLBACK',
                                    acquisitionMethod='BROWSER_SCREENSHOT', browserAcquisition=capture)
        except AssetError as exc:
            event.update(reason=str(exc), failureOwner=exc.owner, browserResult=getattr(exc, 'browser_result', 'BLOCKED'))
            raise
        except (OSError, ValueError, TypeError) as exc:
            event.update(reason=str(exc), browserResult='BLOCKED')
            raise AssetError('Browser image acquisition failed: %s' % exc, 'ENVIRONMENT') from exc
        finally:
            event['durationSeconds'] = round(time.monotonic() - tick, 3)
    raise last or AssetError('No acquisition attempt available.', 'ENVIRONMENT')


def local_path(root, value):
    if not isinstance(value, str) or not value or '\\' in value or ':' in value:
        raise AssetError('Asset path must be a customer-relative POSIX path.')
    relative = PurePosixPath(value)
    if relative.is_absolute() or any(p in {'', '.', '..'} for p in value.split('/')):
        raise AssetError('Asset path contains traversal or is absolute.')
    path = Path(root).resolve()
    for part in relative.parts:
        path = path / part
        if path.is_symlink():
            raise AssetError('Asset paths may not traverse symlinks.')
    return path


def public_path(value):
    if not isinstance(value, str) or not value.startswith('/') or value.startswith('//'):
        raise AssetError('publicPath must be a local frontend-service URL path, not a hotlink.')
    if any(c in value for c in ['?', '#', '%', '\\']) or any(ord(c) < 33 or ord(c) > 126 for c in value):
        raise AssetError('publicPath must be a plain ASCII path without query or escaping.')
    if any(p in {'', '.', '..'} for p in value[1:].split('/')) or ':' in value:
        raise AssetError('publicPath contains traversal or an invalid path component.')
    return value


def public_address(value):
    address = ipaddress.ip_address(value)
    return address.is_global and not address.is_multicast and not address.is_reserved and not address.is_unspecified


def source_url(value, *, allow_fragment=False):
    if not isinstance(value, str) or len(value) > 2048 or any(ord(c) < 33 or ord(c) > 126 for c in value):
        raise AssetError('Source URL must be an explicit public HTTPS URL.')
    parts = urlsplit(value)
    if parts.scheme != 'https' or not parts.hostname or parts.username or parts.password or parts.port not in (None, 443):
        raise AssetError('Only unauthenticated HTTPS on port 443 is allowed.')
    if parts.fragment and not allow_fragment:
        raise AssetError('Download source URLs may not contain fragments.')
    if parts.hostname == 'localhost' or parts.hostname.endswith(('.localhost', '.local')):
        raise AssetError('Private acquisition source is forbidden.')
    try:
        literal = ipaddress.ip_address(parts.hostname)
    except ValueError:
        literal = None
    if literal is not None and not public_address(str(literal)):
        raise AssetError('Private acquisition source is forbidden.')
    return parts


def read_manifest(root):
    path = local_path(root, MANIFEST)
    if not path.exists():
        return None
    if path.stat().st_size > MAX_MANIFEST_BYTES:
        raise AssetError('Asset manifest exceeds size limit.')
    doc = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(doc, dict) or set(doc) != {'schemaVersion', 'assets'} or type(doc['schemaVersion']) is not int or doc['schemaVersion'] != 1:
        raise AssetError('Expected asset manifest schemaVersion 1 and assets.')
    if not isinstance(doc['assets'], list) or len(doc['assets']) > MAX_ASSETS:
        raise AssetError('Asset list exceeds the bounded manifest contract.')
    paths, urls = set(), set()
    for item in doc['assets']:
        if not isinstance(item, dict) or not REQUEST_FIELDS <= set(item) or set(item) - REQUEST_FIELDS - RECEIPT_FIELDS - OPTIONAL_REQUEST_FIELDS - ACQUISITION_FIELDS:
            raise AssetError('Unknown or missing asset provenance fields.')
        if item['origin'] not in {'WEB', 'PUBLIC_PAGE_SCREENSHOT_FALLBACK'}:
            raise AssetError('AI-generated/synthetic illustrative images are prohibited; origin must be WEB or PUBLIC_PAGE_SCREENSHOT_FALLBACK.')
        if type(item['required']) is not bool:
            raise AssetError('required must be a boolean.')
        if item['licenseId'] not in LICENSES:
            raise AssetError('Reuse status must be a declared supported public/permissive license.')
        for key in ['sourceProvider', 'licenseNote']:
            if not isinstance(item[key], str) or not item[key].strip():
                raise AssetError('Missing source/provider credit and license note.')
        source_url(item['sourceUrl'])
        source_url(item['licenseUrl'], allow_fragment=True)
        from generation.browser_assets import validate_request, validate_receipt
        validate_request(item)
        method = item.get('acquisitionMethod')
        if method not in {None, 'DIRECT_DOWNLOAD', 'BROWSER_SCREENSHOT'}:
            raise AssetError('Unknown asset acquisition method.')
        if method == 'BROWSER_SCREENSHOT' or item['origin'] == 'PUBLIC_PAGE_SCREENSHOT_FALLBACK':
            if method != 'BROWSER_SCREENSHOT' or item['origin'] != 'PUBLIC_PAGE_SCREENSHOT_FALLBACK' or not RECEIPT_FIELDS <= set(item):
                raise AssetError('Screenshot acquisition requires complete image and browser receipts.')
            validate_receipt(item, item.get('browserAcquisition'), {k: item[k] for k in RECEIPT_FIELDS - {'retrievedAt'}})
        elif 'browserAcquisition' in item:
            raise AssetError('Browser receipt contradicts acquisition method.')
        path = local_path(root, item['localPath'])
        public_path(item['publicPath'])
        if path.suffix.lower() not in {s for _, extensions in FORMATS.values() for s in extensions}:
            raise AssetError('Unsupported local image extension.')
        if item['localPath'] in paths or item['publicPath'] in urls:
            raise AssetError('Duplicate localPath/publicPath in manifest.')
        paths.add(item['localPath'])
        urls.add(item['publicPath'])
    return doc


def image_facts(data, mime, suffix):
    if not data or len(data) > MAX_BYTES:
        raise AssetError('Empty or oversized image payload.')
    try:
        from PIL import Image
    except ImportError as exc:
        raise AssetError('Pillow is required when external demo images are declared.', 'ENVIRONMENT') from exc
    try:
        with Image.open(io.BytesIO(data)) as image:
            kind, dimensions = image.format, image.size
            if kind not in FORMATS or mime != FORMATS[kind][0] or suffix.lower() not in FORMATS[kind][1]:
                raise AssetError('Image bytes, MIME and filename extension disagree.')
            if not all(16 <= n <= 4096 for n in dimensions) or dimensions[0] * dimensions[1] > 16000000 or getattr(image, 'n_frames', 1) != 1:
                raise AssetError('Image dimensions/animation exceed demo limits.')
            image.verify()
        with Image.open(io.BytesIO(data)) as image:
            image.load()
    except AssetError:
        raise
    except Exception as exc:
        raise AssetError('Invalid image payload (not a decodable supported image): %s' % type(exc).__name__) from exc
    return {'contentHash': hashlib.sha256(data).hexdigest(), 'mimeType': mime,
            'width': dimensions[0], 'height': dimensions[1], 'byteLength': len(data)}


def _read_response(response, connection, deadline):
    chunks, size = [], 0
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise AssetError('Asset transfer deadline exceeded.', 'ENVIRONMENT')
        if connection.sock:
            connection.sock.settimeout(min(5, remaining))
        chunk = response.read1(min(65536, MAX_BYTES + 1 - size))
        if not chunk:
            break
        chunks.append(chunk)
        size += len(chunk)
        if size > MAX_BYTES:
            raise AssetError('Asset transfer exceeds byte limit.')
    return b''.join(chunks)


def _download_https(source, deadline, headers=None):
    parts = source_url(source)
    # Pin a validated public address while retaining TLS hostname verification.
    addresses = socket.getaddrinfo(parts.hostname, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not public_address(a[4][0]) for a in addresses):
        raise AssetError('Private, loopback, link-local or reserved acquisition destinations are forbidden.')
    timeout = min(10, deadline - time.monotonic())
    if timeout <= 0:
        raise AssetError('Asset acquisition deadline exceeded.', 'ENVIRONMENT')
    connection = http.client.HTTPSConnection(parts.hostname, timeout=timeout)
    raw = socket.create_connection((addresses[0][4][0], 443), timeout=timeout)
    try:
        context = ssl.create_default_context()
        # Pinning the socket bypasses HTTPSConnection's normal ALPN setup.
        context.set_alpn_protocols(['http/1.1'])
        connection.sock = context.wrap_socket(raw, server_hostname=parts.hostname)
        target = parts.path or '/'
        if parts.query:
            target += '?' + parts.query
        connection.request('GET', target, headers=headers or {'Accept': 'image/png,image/jpeg,image/webp', 'User-Agent': 'CanonicalDemoAssets/1.0'})
        response = connection.getresponse()
        if response.status != 200:
            raise AssetError('Asset source returned HTTP %s; redirects are not followed.' % response.status, 'ENVIRONMENT',
                             response.status, response.getheader('Retry-After'), response.status in RETRYABLE_STATUSES)
        return _read_response(response, connection, deadline), response.getheader('Content-Type', '').split(';')[0].lower()
    finally:
        connection.close()
        raw.close()


def download(source, deadline):
    # The worker deadline also bounds DNS lookup, TLS and slow response headers.
    source_url(source)
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise AssetError('Asset acquisition deadline exceeded.', 'ENVIRONMENT')
    try:
        process = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--fetch', source],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=remaining)
    except subprocess.TimeoutExpired as exc:
        raise AssetError('Asset acquisition worker timed out.', 'ENVIRONMENT', retryable=True, browser_eligible=True) from exc
    try:
        receipt = json.loads(process.stdout.decode('utf-8'))
        if process.returncode:
            owner = receipt['failureOwner']
            if owner not in {'CUSTOMER_CODE', 'ENVIRONMENT'}:
                raise ValueError('Invalid worker failure owner')
            status = receipt.get('httpStatus')
            transient = receipt.get('transientTransportFailure') is True or status in RETRYABLE_STATUSES
            raise AssetError(receipt['reason'], owner, status, receipt.get('retryAfter'), transient,
                             browser_eligible=receipt.get('browserEligible') is True)
        return base64.b64decode(receipt['body'], validate=True), receipt['mimeType']
    except AssetError:
        raise
    except (ValueError, TypeError, KeyError) as exc:
        raise AssetError('Asset acquisition worker returned an invalid receipt.', 'ENVIRONMENT') from exc


def _atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.asset-', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            # These published images and provenance are public, not private temp files.
            os.fchmod(stream.fileno(), 0o644)
        os.replace(temporary, str(path))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def check_assets(root, acquire=False):
    """Only Stage 2 may acquire pending entries; all later calls are offline/read-only."""
    from generation import presentation_fallback
    acquisition, receipts, pending, cache, unavailable = [], [], [], {}, []
    fallbacks, fallback_receipts, fallback_pending = {}, [], []
    execution_safe, publishing = False, False
    dependencies, plan_hash = {}, None
    try:
        doc = read_manifest(root)
        if doc is None:
            return {'status': 'NOT_PRESENT', 'assets': [], 'reason': 'No external demo assets declared.'}
        fallbacks = presentation_fallback.read(root, doc)
        if acquire and any(not RECEIPT_FIELDS.intersection(item) for item in doc['assets']):
            dependencies, plan_hash = acquisition_plan(root, doc)
        execution_safe = True
        total = 0
        deadline = time.monotonic() + 60
        for item in doc['assets']:
            path = local_path(root, item['localPath'])
            missing = dict(localPath=item['localPath'], publicPath=item['publicPath'], required=item['required'], state='PENDING_ACQUISITION')
            if item['localPath'] in fallbacks:
                fallback = fallbacks[item['localPath']]
                data = presentation_fallback.verified_bytes(root, fallback)
                total += len(data)
                if total > MAX_TOTAL_BYTES:
                    raise AssetError('Total localized image size exceeds limit.')
                fallback_receipts.append(fallback)
                unavailable.append(dict(missing, state='LOCAL_PRESENTATION_FALLBACK', reason=fallback['reason']))
                continue
            if not acquire and not RECEIPT_FIELDS.intersection(item) and not path.exists():
                unavailable.append(dict(missing, reason='Declared asset acquisition has not completed.'))
                continue
            if acquire and not any(key in item for key in RECEIPT_FIELDS):
                if path.exists():
                    raise AssetError('Pending acquisition must not overwrite an existing customer file.')
                record = {'localPath': item['localPath'], 'attempts': []}
                acquisition.append(record)
                try:
                    data, facts, provider = acquire_image(item, dependencies.get(item['localPath'], {}), deadline, record['attempts'], cache)
                except AssetError as exc:
                    if item['required'] is False and (exc.owner == 'ENVIRONMENT' or exc.presentation_unavailable):
                        body, fallback = presentation_fallback.create(item, str(exc))
                        fallbacks[item['localPath']] = fallback
                        fallback_receipts.append(fallback)
                        fallback_pending.append((path, body))
                        total += len(body)
                        if total > MAX_TOTAL_BYTES:
                            raise AssetError('Total localized image size exceeds limit.')
                        unavailable.append(dict(missing, state='LOCAL_PRESENTATION_FALLBACK', reason=str(exc)))
                        continue
                    if exc.owner != 'ENVIRONMENT':
                        raise
                    unavailable.append(dict(missing, reason=str(exc)))
                    continue
                item.update(provider, **facts, retrievedAt=datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'))
                pending.append((path, data))
            else:
                if not RECEIPT_FIELDS <= set(item) or not path.is_file():
                    raise AssetError('Missing local asset or acquisition receipt: %s' % item['localPath'])
                if path.stat().st_size > MAX_BYTES:
                    raise AssetError('Local image exceeds byte limit.')
                data = path.read_bytes()
                facts = image_facts(data, item['mimeType'], path.suffix)
                datetime.datetime.strptime(item['retrievedAt'], '%Y-%m-%dT%H:%M:%SZ')
                if any(item[k] != v for k, v in facts.items()):
                    raise AssetError('Local asset hash/dimensions do not match provenance receipt.')
            total += len(data)
            if total > MAX_TOTAL_BYTES:
                raise AssetError('Total localized image size exceeds limit.')
            receipts.append(dict(item))
        encoded = (json.dumps(doc, indent=2, sort_keys=True) + '\n').encode('utf-8')
        if len(encoded) > MAX_MANIFEST_BYTES:
            raise AssetError('Completed asset manifest exceeds size limit.')
        publishing = True
        for path, data in pending + fallback_pending:
            _atomic_write(path, data)
        if fallback_pending:
            fallback_doc = (json.dumps({'schemaVersion': 1, 'assets': list(fallbacks.values())}, indent=2, sort_keys=True) + '\n').encode()
            if len(fallback_doc) > MAX_MANIFEST_BYTES:
                raise AssetError('Presentation fallback manifest exceeds size limit.')
            _atomic_write(local_path(root, presentation_fallback.MANIFEST), fallback_doc)
            if local_path(root, presentation_fallback.MANIFEST).read_bytes() != fallback_doc:
                raise AssetError('Presentation fallback evidence publication failed.', 'FRAMEWORK')
        if pending:
            _atomic_write(local_path(root, MANIFEST), encoded)
            if local_path(root, MANIFEST).read_bytes() != encoded:
                raise AssetError('Framework localized provenance was lost or changed.', 'FRAMEWORK')
            if unavailable and plan_hash:
                plan_path = local_path(root, ACQUISITION_PLAN)
                plan = json.loads(plan_path.read_bytes())
                plan['manifestHash'] = hashlib.sha256(encoded).hexdigest()
                plan_bytes = (json.dumps(plan, indent=2, sort_keys=True) + '\n').encode()
                _atomic_write(plan_path, plan_bytes)
                if plan_path.read_bytes() != plan_bytes:
                    raise AssetError('Framework acquisition-plan binding was lost or changed.', 'FRAMEWORK')
        for path, data in pending + fallback_pending:
            if not path.is_file() or path.read_bytes() != data:
                raise AssetError('Framework localized asset bytes were lost or changed.', 'FRAMEWORK')
        if unavailable:
            return {'status': 'DEGRADED', 'failureOwner': 'ENVIRONMENT', 'assets': receipts,
                    'reason': 'Declared asset acquisition has not completed; local-image evidence is incomplete.',
                    'unavailableAssets': unavailable, 'executionSafe': True, 'degraded': True,
                    'degradationClass': 'REQUIRED_DEMO_ASSET' if any(item['required'] for item in unavailable) else 'OPTIONAL_PRESENTATION_ASSET', 'acquisition': acquisition,
                    'fallbackAssets': fallback_receipts, 'placeholderCount': len(fallback_pending),
                    'acquiredCount': len(pending), 'downloadCount': len(cache), 'totalBytes': total,
                    'acquisitionPlanHash': plan_hash, 'partialValidation': receipts,
                    'blockedChecks': sorted({key for item in unavailable if item['required'] for key in
                        dependencies.get(item['localPath'], {}).get('buildDependencies', [])})}
        return {'status': 'PASS', 'assets': receipts, 'acquiredCount': len(pending), 'downloadCount': len(cache),
                'totalBytes': total, 'acquisition': acquisition, 'acquisitionPlanHash': plan_hash, 'executionSafe': True}
    except (AssetError, ValueError, TypeError, KeyError, OSError, http.client.HTTPException) as exc:
        owner = 'FRAMEWORK' if publishing else getattr(exc, 'owner', 'ENVIRONMENT' if isinstance(exc, (OSError, http.client.HTTPException)) else 'CUSTOMER_CODE')
        blocked = sorted({key for policy in dependencies.values() for key in policy['buildDependencies']})
        degradable = owner == 'ENVIRONMENT' and execution_safe and not publishing
        return {'status': 'DEGRADED' if degradable else ('ENVIRONMENT_BLOCKED' if owner == 'ENVIRONMENT' else 'FAIL'), 'failureOwner': owner,
                'reason': str(exc), 'assets': [], 'acquisition': acquisition, 'partialValidation': receipts,
                'unavailableAssets': unavailable,
                'acquisitionPlanHash': plan_hash, 'executionSafe': execution_safe and not publishing,
                'blockedChecks': blocked, 'degraded': degradable,
                'degradationClass': 'REQUIRED_DEMO_ASSET' if degradable else ''}


def presentation_degraded(result):
    return (result.get('status') == 'DEGRADED' and result.get('executionSafe') is True
            and result.get('degradationClass') == 'OPTIONAL_PRESENTATION_ASSET'
            and bool(result.get('unavailableAssets'))
            and all(item.get('required') is False for item in result['unavailableAssets']))


def verify_served_assets(root, frontend_url):
    result = check_assets(root)
    if result['status'] != 'PASS' and not presentation_degraded(result):
        return result
    supplied = result['assets'] + result.get('fallbackAssets', [])
    if not supplied:
        return result
    observations = []
    try:
        base = urlsplit(frontend_url or '')
        if base.scheme != 'http' or base.hostname != '127.0.0.1' or not base.port or base.username or base.path not in ('', '/') or base.query or base.fragment:
            raise AssetError('Local asset verification requires the owned loopback frontend base URL.', 'FRAMEWORK')
        for item in supplied:
            connection = http.client.HTTPConnection(base.hostname, base.port, timeout=5)
            try:
                connection.request('GET', item['publicPath'])
                response = connection.getresponse()
                data = _read_response(response, connection, time.monotonic() + 10)
                facts = image_facts(data, response.getheader('Content-Type', '').split(';')[0].lower(), Path(item['localPath']).suffix)
                if response.status != 200 or facts['contentHash'] != item['contentHash']:
                    raise AssetError('Served asset does not match packaged bytes: %s' % item['publicPath'], 'CUSTOMER_UI')
                observations.append({'publicPath': item['publicPath'], 'httpStatus': response.status, 'contentHash': facts['contentHash'], 'origin': item['origin']})
            finally:
                connection.close()
        return dict(result, served=observations, frontendBaseUrl=frontend_url)
    except (AssetError, ValueError, OSError, http.client.HTTPException) as exc:
        return {'status': 'FAIL', 'failureOwner': getattr(exc, 'owner', 'CUSTOMER_UI'), 'reason': str(exc), 'assets': result['assets'], 'served': observations}


if __name__ == '__main__':
    browser_fetch = len(sys.argv) == 5 and sys.argv[1] == '--browser-fetch'
    if not browser_fetch and (len(sys.argv) != 3 or sys.argv[1] != '--fetch'):
        raise SystemExit('Internal bounded fetch worker; use Stage-2 generation for acquisition.')
    try:
        headers = None
        if browser_fetch:
            source_url(sys.argv[4])
            if sys.argv[3] not in {'document', 'image', 'stylesheet'}:
                raise AssetError('Unsupported browser resource.')
            headers = {'Accept': 'text/html,application/xhtml+xml,image/png,image/jpeg,image/webp,text/css',
                       'User-Agent': 'CanonicalDemoAssetsBrowser/1.0', 'Referer': sys.argv[4]}
        body, mime = _download_https(sys.argv[2], time.monotonic() + 15, headers)
        value = {'body': base64.b64encode(body).decode('ascii'), 'mimeType': mime}
        if browser_fetch:
            kind = next((kind for kind, (content_type, _) in FORMATS.items() if content_type == mime), None)
            if kind:
                value['image'] = image_facts(body, mime, sorted(FORMATS[kind][1])[0])
            elif not ((sys.argv[3] == 'document' and mime in {'text/html', 'application/xhtml+xml'}) or
                      (sys.argv[3] == 'stylesheet' and mime == 'text/css')):
                raise AssetError('Unsupported browser resource content.')
        print(json.dumps(value))
    except Exception as exc:
        print(json.dumps({'reason': str(exc), 'failureOwner': getattr(exc, 'owner', 'ENVIRONMENT'),
                          'httpStatus': getattr(exc, 'http_status', None), 'retryAfter': getattr(exc, 'retry_after', None),
                          'transientTransportFailure': transient_transport_error(exc) or getattr(exc, 'retryable', False),
                          'browserEligible': getattr(exc, 'browser_eligible', False) or
                          (isinstance(exc, OSError) and not isinstance(exc, ssl.SSLError))}))
        sys.exit(1)
