"""Honest local placeholders for explicitly non-critical presentation images."""
import hashlib
import io
import json

MANIFEST = 'demo-asset-fallbacks.json'
ORIGIN = 'DETERMINISTIC_PRESENTATION_PLACEHOLDER'


def request_hash(item):
    from generation.demo_assets import REQUEST_FIELDS
    return hashlib.sha256(json.dumps({k: item[k] for k in sorted(REQUEST_FIELDS)},
                                    sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def read(root, doc):
    from generation.demo_assets import AssetError, MAX_MANIFEST_BYTES, RECEIPT_FIELDS, local_path
    path = local_path(root, MANIFEST)
    if not path.exists():
        return {}
    if path.stat().st_size > MAX_MANIFEST_BYTES:
        raise AssetError('Presentation fallback manifest exceeds size limit.')
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or set(data) != {'schemaVersion', 'assets'} or type(data['schemaVersion']) is not int or data['schemaVersion'] != 1 or not isinstance(data['assets'], list):
        raise AssetError('Invalid presentation fallback manifest.')
    declared = {item['localPath']: item for item in doc['assets']}
    result = {}
    fields = (RECEIPT_FIELDS - {'retrievedAt'}) | {'localPath', 'publicPath', 'requestHash', 'origin', 'reason', 'failureOwner'}
    for item in data['assets']:
        if not isinstance(item, dict) or set(item) != fields:
            raise AssetError('Invalid presentation fallback receipt.')
        name = item['localPath']
        if not isinstance(name, str):
            raise AssetError('Invalid presentation fallback localPath.')
        original = declared.get(name)
        if (not original or name in result or original['required'] is not False
                or RECEIPT_FIELDS.intersection(original) or item['requestHash'] != request_hash(original)
                or item['publicPath'] != original['publicPath'] or item['origin'] != ORIGIN
                or item['failureOwner'] != 'ENVIRONMENT' or not isinstance(item['reason'], str) or not item['reason']):
            raise AssetError('Fallback cannot replace a required, changed or completed asset.')
        result[name] = item
    return result


def create(item, reason):
    from generation.demo_assets import AssetError, FORMATS, image_facts
    try:
        from PIL import Image
    except ImportError as exc:
        raise AssetError('Pillow is required for presentation placeholders.', 'ENVIRONMENT') from exc
    from pathlib import Path
    suffix = Path(item['localPath']).suffix.lower()
    kind, (mime, _) = next((kind, info) for kind, info in FORMATS.items() if suffix in info[1])
    # A neutral panel is neither a web photograph nor generated illustrative artwork.
    image = Image.new('RGB', (256, 160), '#e4e8eb')
    output = io.BytesIO()
    image.save(output, format=kind)
    body = output.getvalue()
    receipt = dict(image_facts(body, mime, suffix), localPath=item['localPath'], publicPath=item['publicPath'],
        requestHash=request_hash(item), origin=ORIGIN, reason=reason, failureOwner='ENVIRONMENT')
    return body, receipt


def verified_bytes(root, receipt):
    from generation.demo_assets import AssetError, MAX_BYTES, local_path, image_facts
    path = local_path(root, receipt['localPath'])
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise AssetError('Presentation placeholder is missing or oversized.')
    body = path.read_bytes()
    facts = image_facts(body, receipt['mimeType'], path.suffix)
    if any(receipt[k] != v for k, v in facts.items()):
        raise AssetError('Presentation placeholder bytes do not match their receipt.')
    return body
