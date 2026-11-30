"""Ephemeral Playwright capture; every network resource goes through the host gate."""
import base64
import json
import os
import selectors
import signal
import subprocess
import time

from .product_media import FORMATS, MAX_BYTES, ROOT, MediaUnavailable, download, public_url


def capture_image(request, *, timeout=25, fetch=None):
    public_url(request['sourceUrl'])
    if request.get('pageUrl'):
        public_url(request['pageUrl'])
    if request.get('renderedSourceUrl'):
        public_url(request['renderedSourceUrl'])
    if request.get('selector') is not None and (not isinstance(request['selector'], str) or
                                               len(request['selector']) > 240):
        raise ValueError('Invalid image selector')
    deadline, resources, total = time.monotonic() + timeout, 0, 0
    worker = subprocess.Popen(['node', str(ROOT / 'tools/capture_product_media.mjs')], cwd=ROOT,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              start_new_session=True)
    poll = selectors.DefaultSelector()
    poll.register(worker.stdout, selectors.EVENT_READ)

    def send(value):
        worker.stdin.write((json.dumps(value) + '\n').encode())
        worker.stdin.flush()

    try:
        send(dict(request, timeoutMs=max(100, int(timeout * 1000)), maxBytes=MAX_BYTES))
        buffer = b''
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not poll.select(max(0, remaining)):
                raise MediaUnavailable('Browser capture deadline exceeded')
            chunk = os.read(worker.stdout.fileno(), 65536)
            if not chunk:
                raise MediaUnavailable('Browser capture worker exited without an image')
            buffer += chunk
            if len(buffer) > MAX_BYTES * 2:
                raise MediaUnavailable('Browser capture output exceeds limit')
            while b'\n' in buffer:
                line, buffer = buffer.split(b'\n', 1)
                message = json.loads(line)
                if message['type'] == 'result':
                    if message.get('error'):
                        raise MediaUnavailable(message['error'])
                    data = base64.b64decode(message['body'], validate=True)
                    if len(data) > MAX_BYTES or not data.startswith(b'\x89PNG\r\n\x1a\n'):
                        raise ValueError('Invalid browser PNG receipt')
                    worker.wait(timeout=3)
                    if worker.returncode:
                        raise MediaUnavailable('Browser capture cleanup failed')
                    return data
                if message['type'] != 'fetch':
                    raise MediaUnavailable('Unexpected browser capture message')
                resources += 1
                reply = {'id': message['id']}
                try:
                    if resources > 8:
                        raise ValueError('Browser resource limit exceeded')
                    url = message['url']
                    public_url(url)
                    page = request.get('pageUrl') or request['sourceUrl']
                    body, mime = (fetch(url, page) if fetch else
                                  download(url, referer=page, timeout=min(6, max(0.1, deadline - time.monotonic()))))
                    total += len(body)
                    kind = message['resourceType']
                    limit = MAX_BYTES if kind == 'image' or mime in FORMATS.values() else 1024 * 1024
                    if len(body) > limit or total > MAX_BYTES * 2:
                        raise ValueError('Browser resource byte limit exceeded')
                    if kind == 'image' or mime in FORMATS.values():
                        valid = ((mime == 'image/png' and body.startswith(b'\x89PNG\r\n\x1a\n')) or
                                 (mime == 'image/jpeg' and body.startswith(b'\xff\xd8\xff')) or
                                 (mime == 'image/webp' and body[:4] == b'RIFF' and body[8:12] == b'WEBP'))
                        if not valid:
                            raise ValueError('Browser image has unsupported bytes or MIME')
                    elif not ((kind == 'document' and mime == 'text/html') or
                              (kind == 'stylesheet' and mime == 'text/css')):
                        raise ValueError('Unsupported browser resource')
                    reply.update(body=base64.b64encode(body).decode(), mime=mime)
                except (OSError, ValueError) as exc:
                    reply['error'] = str(exc)
                send(reply)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        raise MediaUnavailable(f'Browser capture unavailable: {exc}') from exc
    finally:
        poll.close()
        if worker.poll() is None:
            os.killpg(worker.pid, signal.SIGTERM)
            try:
                worker.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(worker.pid, signal.SIGKILL)
                worker.wait()
        worker.stdin.close()
        worker.stdout.close()
