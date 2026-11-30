"""One public Commons catalog query, five results, deterministic size/aspect selection."""
import json
import math
import re
from html.parser import HTMLParser
from urllib.parse import urlencode

from .product_media import DOWNLOAD_TIMEOUT, FORMATS, MAX_BYTES, download, public_url

API = 'https://commons.wikimedia.org/w/api.php'
CANDIDATE_LIMIT = 5


def intent_limits(request):
    if not isinstance(request, dict):
        raise ValueError('Media intent must be an object')
    query = request.get('query')
    if not isinstance(query, str) or not query.strip() or len(query) > 240 or any(ord(c) < 32 for c in query):
        raise ValueError('Media query must be 1-240 plain characters')
    count = request.get('count', 1)
    width, height = request.get('width', 320), request.get('height', 180)
    if type(count) is not int or not 1 <= count <= 3:
        raise ValueError('Media count must be 1-3')
    if any(type(v) is not int or not 16 <= v <= 4096 for v in (width, height)):
        raise ValueError('Media dimensions must be 16-4096 pixels')
    aspect = request.get('aspect', 'landscape')
    if aspect not in ('landscape', 'portrait', 'square') and not (
            type(aspect) in (int, float) and math.isfinite(aspect) and 0.25 <= aspect <= 4):
        raise ValueError('Media aspect must be landscape, portrait, square or a bounded ratio')
    return count, width, height


def rank_candidates(candidates, request):
    if not isinstance(candidates, list):
        raise ValueError('Media candidates must be a small array')
    _, minimum_width, minimum_height = intent_limits(request)
    aspect = request.get('aspect', 'landscape')
    ratio = {'landscape': 16 / 9, 'portrait': 3 / 4, 'square': 1}.get(aspect, aspect)
    selected, seen = [], set()
    for item in candidates[:CANDIDATE_LIMIT]:
        if not isinstance(item, dict):
            continue
        try:
            url, page = item['sourceUrl'], item['pageUrl']
            public_url(url)
            public_url(page)
            width, height = item['width'], item['height']
            if (item['mime'] not in FORMATS.values() or type(width) is not int or type(height) is not int or
                    width < minimum_width or height < minimum_height or width > 8192 or height > 8192 or
                    width * height > 16000000 or item.get('byteLength', 0) > MAX_BYTES or url in seen or
                    re.search(r'\b(?:icon|logo|watermark|preview|ai[- ]generated|midjourney|stable diffusion|dall-e)\b',
                              item.get('title', ''), re.I)):
                continue
            if ((aspect == 'landscape' and width <= height) or (aspect == 'portrait' and height <= width) or
                    (aspect == 'square' and not 0.8 <= width / height <= 1.25)):
                continue
            selected.append(dict(item, minWidth=minimum_width, minHeight=minimum_height))
            seen.add(url)
        except (ValueError, KeyError, TypeError):
            continue
    return sorted(selected, key=lambda item: (abs(math.log(item['width'] / item['height'] / ratio)),
                                              -item['width'] * item['height'], item['sourceUrl']))


def search_commons(request, *, fetch=None, timeout=DOWNLOAD_TIMEOUT, reusable=False):
    intent_limits(request)
    params = {'action': 'query', 'format': 'json', 'formatversion': 2, 'generator': 'search',
              'gsrsearch': request['query'], 'gsrnamespace': 6, 'gsrlimit': CANDIDATE_LIMIT,
              'prop': 'imageinfo', 'iiprop': 'url|size|mime' + ('|extmetadata' if reusable else ''), 'iilimit': 1}
    url = API + '?' + urlencode(params)
    body, mime = fetch(url) if fetch else download(url, timeout=timeout)
    if mime != 'application/json' or len(body) > 1024 * 1024:
        raise ValueError('Invalid or oversized image search response')
    response = json.loads(body)
    if not isinstance(response, dict) or not isinstance(response.get('query', {}), dict):
        raise ValueError('Malformed image search response')
    if 'error' in response:
        raise ValueError('Commons search rejected the request')
    candidates = []
    pages = response.get('query', {}).get('pages', [])
    if not isinstance(pages, list):
        raise ValueError('Malformed image search pages')
    for page in pages[:CANDIDATE_LIMIT]:
        if not isinstance(page, dict):
            continue
        infos = page.get('imageinfo')
        if not isinstance(infos, list) or not infos or not isinstance(infos[0], dict):
            continue
        info = infos[0]
        candidate = {'sourceUrl': info.get('url'), 'pageUrl': info.get('descriptionurl'),
                           'title': page.get('title', ''), 'width': info.get('width'),
                           'height': info.get('height'), 'mime': info.get('mime'), 'byteLength': info.get('size', 0)}
        if reusable:
            class Text(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.parts = []

                def handle_data(self, data):
                    self.parts.append(data)

            def plain(key):
                value = info.get('extmetadata', {}).get(key, {}).get('value', '')
                parser = Text()
                parser.feed(value)
                return ''.join(parser.parts).strip()

            categories = plain('Categories').lower()
            description = plain('ImageDescription')
            if (not re.search(r'photograph(?:s|y)', categories) or
                    re.search(r'ai[- _]generated|artificial intelligence|generative|computer[- _]generated|synthetic|midjourney|stable diffusion|dall-e',
                              categories + description, re.I)):
                continue
            candidate.update(creator=plain('Artist'), license=plain('LicenseShortName'),
                             licenseUrl=plain('LicenseUrl'), aiGenerated=False,
                             sourceDescription=description)
        candidates.append(candidate)
    return rank_candidates(candidates, request)
