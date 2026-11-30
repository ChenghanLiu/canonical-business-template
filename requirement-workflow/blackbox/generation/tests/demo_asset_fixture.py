"""Deterministic test-only pixels and mock public-source provenance, not demo imagery."""
import io
import json
from pathlib import Path
from PIL import Image

def png_bytes(size=(24, 24)):
    stream = io.BytesIO()
    Image.new('RGB', size, (25, 100, 180)).save(stream, format='PNG')
    return stream.getvalue()

def asset_entry(**changes):
    entry = {'origin': 'WEB', 'required': True, 'localPath': 'frontend/public/demo-assets/sample.png',
             'publicPath': '/demo-assets/sample.png', 'sourceUrl': 'https://assets.example.org/sample.png',
             'sourceProvider': 'Controlled unit-test transport', 'licenseId': 'CC0-1.0',
             'licenseUrl': 'https://creativecommons.org/publicdomain/zero/1.0/',
             'licenseNote': 'Test-only binary; mock acquisition, not live-web provenance.'}
    entry.update(changes)
    return entry

def write_manifest(root, entries=None):
    path = Path(root) / 'demo-assets-manifest.json'
    path.write_text(json.dumps({'schemaVersion': 1, 'assets': entries if entries is not None else [asset_entry()]}))
    return path
