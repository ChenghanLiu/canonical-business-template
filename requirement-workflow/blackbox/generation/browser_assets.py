"""Image-only Playwright acquisition, with host-owned bounded HTTPS transport."""
import base64
import datetime
import hashlib
import io
import json
import math
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlunsplit

from generation import demo_assets as assets

RUNNER = Path(__file__).with_suffix('.cjs')
MAX_BROWSER_SECONDS = 20
MAX_REQUESTS = 8
MAX_RESOURCE_BYTES = 8 * 1024 * 1024
MAX_PROTOCOL_BYTES = 8 * 1024 * 1024


def normalized_url(value):
    p = assets.source_url(value)
    return urlunsplit(('https', p.netloc.lower().removesuffix(':443'), p.path or '/', p.query, ''))


def validate_request(item):
    requirement = item.get('acquisitionRequirement', 'ORIGINAL_BYTES')
    if requirement not in {'VISIBLE_IMAGE', 'ORIGINAL_BYTES', 'ORIGINAL_RESOLUTION'}:
        raise assets.AssetError('Invalid acquisitionRequirement.')
    target = item.get('browserTarget')
    if target is not None:
        if not isinstance(target, dict) or not target or set(target) - {'imageUrl', 'selector'}:
            raise assets.AssetError('browserTarget requires an exact imageUrl or CSS img selector.')
        if 'imageUrl' in target:
            assets.source_url(target['imageUrl'])
        if 'selector' in target and (not isinstance(target['selector'], str) or
                not 1 <= len(target['selector']) <= 512 or any(ord(c) < 32 for c in target['selector'])):
            raise assets.AssetError('Invalid browser target selector.')


def request_hash(item):
    value = {key: item[key] for key in assets.REQUEST_FIELDS | assets.OPTIONAL_REQUEST_FIELDS if key in item}
    # Acquisition changes origin, never the requested asset identity.
    value['origin'] = 'WEB'
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def eligible(item, policy, error):
    return (item.get('acquisitionRequirement') == 'VISIBLE_IMAGE' and not policy.get('expectedContentHash')
            and error.owner == 'ENVIRONMENT' and
            (error.browser_eligible or error.retryable or error.http_status in {403, 429, 502, 503, 504}))


def validated_image(data, suffix):
    try:
        assets.image_facts(data, 'image/png', '.png')
        if suffix.lower() != '.png':
            from PIL import Image
            kind = next(kind for kind, (_, extensions) in assets.FORMATS.items() if suffix.lower() in extensions)
            with Image.open(io.BytesIO(data)) as image:
                output = io.BytesIO()
                image.convert('RGB').save(output, format=kind)
                data = output.getvalue()
        kind = next(kind for kind, (_, extensions) in assets.FORMATS.items() if suffix.lower() in extensions)
        return data, assets.image_facts(data, assets.FORMATS[kind][0], suffix)
    except (assets.AssetError, StopIteration, OSError, ValueError) as exc:
        raise assets.AssetError('Captured image failed validation: ' + str(exc), 'ENVIRONMENT') from exc


def validate_receipt(item, receipt, facts):
    try:
        if item.get('acquisitionRequirement') != 'VISIBLE_IMAGE' or not isinstance(receipt, dict):
            raise ValueError('Screenshot cannot satisfy original-byte/resolution or undeclared requirements.')
        if (receipt['status'] != 'PASS' or receipt['browserResult'] != 'CAPTURED'
                or receipt['captureType'] != 'ELEMENT_SCREENSHOT' or receipt['browser'] != 'chromium'
                or receipt['requestedUrl'] != item['sourceUrl']
                or normalized_url(receipt['finalUrl']) != normalized_url(item['sourceUrl'])
                or receipt['localPath'] != item['localPath'] or receipt['requestHash'] != request_hash(item)
                or receipt['image'] != facts):
            raise ValueError('Browser receipt is not bound to the requested and localized image.')
        datetime.datetime.strptime(receipt['capturedAt'], '%Y-%m-%dT%H:%M:%SZ')
        target, declared = receipt['target'], item.get('browserTarget', {})
        current = normalized_url(target['currentSrc'])
        method = receipt['selectionMethod']
        if target['tagName'] != 'IMG' or target['visible'] is not True or target['unobscured'] is not True:
            raise ValueError('Only a visibly rendered unobscured img can be acquired.')
        if method == 'DIRECT_IMAGE_DOCUMENT':
            if current != normalized_url(item['sourceUrl']):
                raise ValueError('Image document identity mismatch.')
        elif method == 'EXACT_IMAGE_URL':
            if current != normalized_url(declared['imageUrl']):
                raise ValueError('Exact target URL mismatch.')
        elif method == 'DECLARED_SELECTOR':
            if target['selector'] != declared['selector']:
                raise ValueError('Declared selector mismatch.')
        else:
            raise ValueError('Unproven target selection.')
        if declared.get('imageUrl') and current != normalized_url(declared['imageUrl']):
            raise ValueError('Declared target URL contradicts capture.')
        if declared.get('selector') and target.get('selector') != declared['selector']:
            raise ValueError('Declared target selector contradicts capture.')
        source = receipt['sourceImage']
        if (not isinstance(source['contentHash'], str) or len(source['contentHash']) != 64
                or any(c not in '0123456789abcdef' for c in source['contentHash'])
                or source['width'] != target['naturalWidth'] or source['height'] != target['naturalHeight']
                or not all(type(source[k]) is int and 16 <= source[k] <= 4096 for k in ('width', 'height'))
                or source['width'] * source['height'] > 16000000
                or not 0 < source['byteLength'] <= assets.MAX_BYTES
                or source['mimeType'] not in {value[0] for value in assets.FORMATS.values()}):
            raise ValueError('Missing bounded source-image decode evidence.')
        box = receipt['boundingBox']
        if (set(box) != {'x', 'y', 'width', 'height'} or any(type(n) not in (int, float) or not math.isfinite(n) for n in box.values())
                or box['x'] < 0 or box['y'] < 0 or not all(16 <= box[k] <= 4096 for k in ('width', 'height'))
                or box['width'] * box['height'] > 16000000
                or any(abs(box[k] - facts[k]) > 1 for k in ('width', 'height'))):
            raise ValueError('Capture bounds do not match the image bytes.')
        failures = receipt['directFailures']
        if (not isinstance(failures, list) or not 1 <= len(failures) <= assets.MAX_ACQUISITION_ATTEMPTS
                or any(row.get('status') != 'FAIL' or row.get('acquisitionMethod') != 'DIRECT_DOWNLOAD'
                       or row.get('sourceUrl') != item['sourceUrl'] or not row.get('reason') for row in failures)):
            raise ValueError('Missing direct-acquisition failure history.')
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise assets.AssetError('Invalid browser acquisition provenance: ' + str(exc)) from exc


def fetch_resource(url, resource_type, source, deadline):
    assets.source_url(url)
    assets.source_url(source)
    if resource_type not in {'document', 'image', 'stylesheet'}:
        raise assets.AssetError('Browser resource type is not allowed.')
    if resource_type == 'document' and normalized_url(url) != normalized_url(source):
        raise assets.AssetError('Browser redirects/other documents are not allowed.')
    remaining = min(15, deadline - time.monotonic())
    if remaining <= 0:
        raise assets.AssetError('Browser resource deadline exceeded.', 'ENVIRONMENT')
    try:
        result = subprocess.run([sys.executable, str(Path(assets.__file__).resolve()), '--browser-fetch',
                                 url, resource_type, source], capture_output=True, timeout=remaining)
        value = json.loads(result.stdout)
        if result.returncode:
            raise assets.AssetError(value.get('reason', 'Browser resource unavailable.'), 'ENVIRONMENT')
        return value
    except (subprocess.TimeoutExpired, OSError, ValueError) as exc:
        raise assets.AssetError('Browser resource acquisition failed: ' + str(exc), 'ENVIRONMENT') from exc


def capture(item, deadline):
    validate_request(item)
    assets.source_url(item['sourceUrl'])
    deadline = min(deadline, time.monotonic() + MAX_BROWSER_SECONDS)
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise assets.AssetError('No browser acquisition time remains.', 'ENVIRONMENT')
    request = dict(sourceUrl=item['sourceUrl'], target=item.get('browserTarget', {}),
                   timeoutMs=max(1, int(remaining * 1000)), maxBytes=assets.MAX_BYTES)
    env = dict(os.environ, NODE_PATH=str(RUNNER.parents[3] / 'frontend/node_modules'))
    process = None
    with tempfile.TemporaryFile() as errors, selectors.DefaultSelector() as selector:
        try:
            process = subprocess.Popen(['node', str(RUNNER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       stderr=errors, env=env, start_new_session=True)
            process.stdin.write((json.dumps(request) + '\n').encode())
            process.stdin.flush()
            selector.register(process.stdout, selectors.EVENT_READ)
            pending, count, total = b'', 0, 0
            while time.monotonic() < deadline:
                if not selector.select(max(0, deadline - time.monotonic())):
                    break
                chunk = os.read(process.stdout.fileno(), 65536)
                if not chunk:
                    break
                pending += chunk
                if len(pending) > MAX_PROTOCOL_BYTES:
                    raise assets.AssetError('Browser acquisition protocol exceeds limit.', 'ENVIRONMENT')
                while b'\n' in pending:
                    line, pending = pending.split(b'\n', 1)
                    message = json.loads(line)
                    if message.get('type') == 'fetch':
                        count += 1
                        try:
                            if count > MAX_REQUESTS:
                                raise assets.AssetError('Browser resource request budget exceeded.')
                            payload = fetch_resource(message['url'], message['resourceType'], item['sourceUrl'], deadline)
                            body = base64.b64decode(payload['body'], validate=True)
                            total += len(body)
                            if len(body) > assets.MAX_BYTES or total > MAX_RESOURCE_BYTES:
                                raise assets.AssetError('Browser resource byte budget exceeded.')
                            reply = dict(id=message['id'], value=payload)
                        except (assets.AssetError, ValueError, OSError) as exc:
                            reply = dict(id=message['id'], error=str(exc)[:512])
                        process.stdin.write((json.dumps(reply) + '\n').encode())
                        process.stdin.flush()
                    elif message.get('type') == 'result':
                        if message.get('status') != 'PASS':
                            error = assets.AssetError(message.get('reason', 'Browser acquisition blocked.'), 'ENVIRONMENT')
                            error.browser_result = message.get('browserResult', 'BLOCKED')
                            raise error
                        body = base64.b64decode(message['body'], validate=True)
                        receipt = message['receipt']
                        receipt['resourceRequests'] = count
                        receipt['resourceBytes'] = total
                        return body, receipt
                    else:
                        raise assets.AssetError('Unexpected browser acquisition message.', 'FRAMEWORK')
            raise assets.AssetError('Browser acquisition timed out or stopped without a capture.', 'ENVIRONMENT')
        except (OSError, ValueError, KeyError, TypeError) as exc:
            if isinstance(exc, assets.AssetError):
                raise
            raise assets.AssetError('Browser acquisition unavailable: ' + str(exc), 'ENVIRONMENT') from exc
        finally:
            if process:
                try:
                    process.stdin.close()
                except BrokenPipeError:
                    pass
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(process.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                    try:
                        process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        pass
                # Own process group only, including any failed browser/fetch child.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
                process.stdout.close()
