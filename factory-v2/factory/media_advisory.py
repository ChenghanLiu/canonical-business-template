"""Bounded, read-only media observations. Never an acceptance or repair gate."""
import json
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import unquote, urlsplit

from .process import write_json
from .recoverability import read_only_file

TIMEOUT = 3
IMAGES = {'.png', '.jpg', '.jpeg', '.webp', '.svg', '.gif'}
TEXT = {'.vue', '.html', '.css', '.scss', '.sass', '.less', '.js', '.ts', '.jsx', '.tsx', '.json'}
EXCLUDED = {'.git', 'node_modules', 'target', 'dist', 'coverage', '__pycache__',
            'test-results', 'validation', 'runs', 'smoke', '.runner', 'references',
            'ui-references', 'screenshots'}
STATIC = re.compile(r'''(?<![:\w-])(?:src|href|poster)\s*=\s*["']([^"']+)["']|url\(\s*["']?([^"')]+)["']?\s*\)|\bimport\s+[\w*{},\s]+?\s+from\s*["']([^"']+)["']|\bimport\s*["']([^"']+)["']''')
DYNAMIC = re.compile(r'''(?:v-bind:|:)src\s*=|\bsrcset\s*=|\brequire\s*\(|\bimport\s*\(''')


def unavailable(reason):
    return {'status': 'NOT VERIFIED', 'nonBlocking': True, 'mediaFiles': [],
            'mediaFileCount': None, 'referencedAssets': [], 'unreferencedMediaCount': None,
            'missingReferences': [], 'brokenRuntimeImages': [], 'pageObservations': [],
            'runtime': {'status': 'NOT VERIFIED'}, 'limitations': [reason], 'evidencePaths': []}


def _reports(output, result):
    # Explicit owned lifecycle locations only, not a recursive historical search.
    for key, folder in (('screenshotGuidedUI', 'screenshot-guided-ui'), ('productFinisher', 'product-finisher')):
        if result.get(key):
            return [output / folder / 'browser/summary.json'] if result[key].get('status') == 'PASS' else []
    final = output / 'final-smoke/browser/summary.json'
    if final.is_file():
        return [final]
    number = result.get('repairRounds', 0)
    if number:
        return [output / f'repair-{number}' / part / 'browser/summary.json' for part in ('targeted', 'remaining')]
    return [output / 'smoke/browser/summary.json']


def advise(source, output, result):
    """A separate short-lived Python worker; all operational failures stay advisory."""
    output = Path(output)
    value = unavailable('Frontend unavailable; no media scan performed')
    try:
        if not Path(source).is_dir():
            return value
        args = [sys.executable, '-B', '-m', 'factory.media_advisory', str(source), str(output)]
        args += [str(p) for p in _reports(output, result) if p.is_file()]
        receipt = subprocess.run(args, cwd=Path(__file__).resolve().parents[1],
                                 capture_output=True, text=True, timeout=TIMEOUT)
        if receipt.returncode or len(receipt.stdout) > 1024 * 1024:
            raise ValueError('Media worker failed or exceeded its output budget')
        value = json.loads(receipt.stdout)
        if not isinstance(value, dict) or value.get('status') not in ('CLEAR', 'FINDINGS', 'NOT VERIFIED'):
            raise ValueError('Invalid media worker result')
        value['nonBlocking'] = True
    except Exception as exc:
        value = unavailable('Advisory unavailable: ' + type(exc).__name__)
    try:
        path = output / 'media-advisory.json'
        value['evidencePaths'].append(str(path))
        write_json(path, value)
    except Exception:
        value = unavailable('Advisory receipt could not be persisted')
    return value


def scan(source, output, reports=()):
    frontend = Path(source).absolute() / 'frontend'
    if Path(source).is_symlink() or frontend.is_symlink() or not frontend.is_dir():
        return unavailable('No ordinary customer frontend directory')
    deadline = time.monotonic() + 2
    value = unavailable('Static inspection only; dynamic paths, aliases and data-driven use are not fully covered')
    value['evidencePaths'] = [str(frontend)]
    value['limitations'] += ['Raster files are photo candidates, not verified photographs; SVG is not photographic evidence.',
                             'UI reference screenshots are design inputs, not application media requirements.',
                             'Unreferenced means not observed in supported static syntax, not proof of unused media.']
    reference_hashes = {}
    for name in ('builder/references.json', 'screenshot-guided-ui/inputs/references.json'):
        manifest = Path(output) / name
        if manifest.is_file():
            with read_only_file(output, manifest) as handle:
                raw = handle.read(256 * 1024 + 1)
            if len(raw) > 256 * 1024:
                raise ValueError('Reference metadata budget exceeded')
            for row in json.loads(raw):
                if isinstance(row, dict) and re.fullmatch(r'[a-f0-9]{64}', str(row.get('sha256'))) and type(row.get('byteLength')) is int:
                    reference_hashes[row['sha256']] = row['byteLength']
            value['evidencePaths'].append(str(manifest))
    reference_files = set()
    value['referenceScreenshots'] = []
    files, texts, stack, skipped = set(), {}, [frontend], set()
    total = count = newest = compared = 0

    def budget():
        if time.monotonic() > deadline:
            raise TimeoutError('Media scan time budget exceeded')

    while stack:
        budget()
        with os.scandir(stack.pop()) as entries:
            for entry in entries:
                budget()
                count += 1
                if count > 4000:
                    raise ValueError('Media scan entry budget exceeded')
                path = Path(entry.path)
                relative = path.relative_to(frontend).as_posix()
                if entry.is_symlink():
                    skipped.add(relative)
                    continue
                if entry.is_dir(follow_symlinks=False):
                    if entry.name not in EXCLUDED:
                        stack.append(path)
                    continue
                if not entry.is_file(follow_symlinks=False):
                    skipped.add(relative)
                    continue
                ext = path.suffix.lower()
                if ext not in IMAGES | TEXT:
                    continue
                files.add(relative)
                newest = max(newest, entry.stat(follow_symlinks=False).st_mtime_ns)
                if ext in IMAGES:
                    size = entry.stat(follow_symlinks=False).st_size
                    if size in reference_hashes.values() and size <= 8 * 1024 * 1024:
                        with read_only_file(frontend, path) as handle:
                            data = handle.read(8 * 1024 * 1024 + 1)
                        compared += len(data)
                        if compared > 32 * 1024 * 1024:
                            raise ValueError('Reference comparison byte budget exceeded')
                        if hashlib.sha256(data).hexdigest() in reference_hashes:
                            reference_files.add(relative)
                            value['referenceScreenshots'].append({'file': relative, 'evidence': str(path),
                                'observation': 'Matches frozen UI-reference bytes; excluded from application media count',
                                'confidence': 'SHA-256 identity'})
                            continue
                    kind = ('likely-icon' if re.search(r'(?:^|[/_.-])(?:icons?|favicon|logo|sprite)(?:[/_.-]|$)', relative, re.I)
                            else 'vector/unknown' if ext == '.svg' else 'raster-candidate')
                    value['mediaFiles'].append({'file': relative, 'kind': kind, 'evidence': str(path),
                                                'confidence': 'filename/format only'})
                else:
                    with read_only_file(frontend, path) as handle:
                        raw = handle.read(512 * 1024 + 1)
                    total += len(raw)
                    if len(raw) > 512 * 1024 or total > 8 * 1024 * 1024:
                        raise ValueError('Media source-byte budget exceeded')
                    texts[relative] = raw.decode('utf-8', errors='replace')

    references, dynamic, by_file = set(), [], {}
    for name, text in texts.items():
        budget()
        if Path(name).suffix.lower() == '.json':
            continue
        if DYNAMIC.search(text):
            dynamic.append(name)
        for match in STATIC.finditer(text):
            raw = next(v for v in match.groups() if v is not None).strip()
            if len(raw) > 2048:
                dynamic.append(name)
                continue
            url = urlsplit(raw)
            if url.scheme or url.netloc or raw.startswith(('#', 'data:', 'blob:')):
                continue
            path = unquote(url.path)
            if Path(path).suffix.lower() not in IMAGES:
                continue
            item = {'file': name, 'line': text.count('\n', 0, match.start()) + 1,
                    'reference': path, 'evidence': str(frontend / name), 'confidence': 'static literal'}
            if path.startswith(('/api/', '/uploads/')) or '${' in path or '{{' in path:
                dynamic.append(name)
                continue
            candidate = (frontend / 'src' / path[2:] if path.startswith('@/') else
                         frontend / path.lstrip('/') if path.startswith('/src/') else
                         frontend / 'public' / path.lstrip('/') if path.startswith('/') else
                         frontend / Path(name).parent / path if path.startswith('.') else None)
            if candidate is None:
                dynamic.append(name)
                continue
            candidate = Path(os.path.abspath(candidate))
            if not candidate.is_relative_to(frontend):
                dynamic.append(name)
                continue
            target = candidate.relative_to(frontend).as_posix()
            if any(p in EXCLUDED for p in Path(target).parts) or any(target == p or target.startswith(p + '/') for p in skipped):
                dynamic.append(name)
                continue
            item['target'] = target
            by_file.setdefault(name, set()).add(target)
            if target in reference_files:
                continue
            if target in files:
                references.add(target)
            else:
                item['observation'] = 'Statically referenced local image file not found'
                value['missingReferences'].append(item)

    value['mediaFileCount'] = len(value['mediaFiles'])
    value['photoCandidateCount'] = sum(row['kind'] == 'raster-candidate' for row in value['mediaFiles'])
    value['referencedAssets'] = sorted(references)
    value['referencedLocalMediaCount'] = len(references)
    value['unreferencedMedia'] = [row['file'] for row in value['mediaFiles'] if row['file'] not in references]
    value['unreferencedMediaCount'] = None if dynamic or skipped else len(value['unreferencedMedia'])
    value['unresolvedSourceFiles'] = sorted(set(dynamic))
    if skipped:
        value['limitations'].append('Symlinks/special files skipped; no external targets read')
    mapping = texts.get('screenshot-map.json')
    if mapping:
        for page in json.loads(mapping).get('pages', []):
            module = page.get('module')
            if module in texts:
                value['pageObservations'].append({'page': page.get('page'), 'file': module,
                    'observation': 'Static image references observed' if by_file.get(module) else
                        'No static image reference observed; media expectation/dynamic content NOT VERIFIED',
                    'evidence': str(frontend / 'screenshot-map.json'), 'confidence': 'mapping/static syntax only'})
    _runtime(value, Path(output), reports, newest, budget)
    concrete = bool(value['missingReferences'] or value['brokenRuntimeImages'] or value['referenceScreenshots'])
    value['status'] = ('FINDINGS' if concrete else 'NOT VERIFIED' if dynamic or skipped or
                       not (references or value['runtime']['status'] == 'CLEAR') else 'CLEAR')
    return value


def _runtime(value, output, reports, newest, budget):
    observed = 0
    for report in reports:
        budget()
        report = Path(report)
        if report.stat().st_mtime_ns < newest:
            value['limitations'].append('Browser media evidence predates current source; not reused')
            continue
        with read_only_file(output, report) as handle:
            raw = handle.read(8 * 1024 * 1024 + 1)
        if len(raw) > 8 * 1024 * 1024:
            raise ValueError('Media runtime evidence budget exceeded')
        data = json.loads(raw)
        for test in data.get('tests', []):
            if not test.get('executed'):
                continue
            for attachment in test.get('attachments', []):
                budget()
                if attachment.get('name') not in ('browser-diagnostics', 'product-diagnostics'):
                    continue
                from .evidence import attachment_bytes
                row = json.loads(attachment_bytes(attachment, output))
                for image in row.get('images', []):
                    if type(image.get('loaded')) is bool:
                        observed += 1
                        if not image['loaded']:
                            value['brokenRuntimeImages'].append({'page': row.get('url'), 'image': image.get('src'),
                                'observation': 'Executed browser reported image not loaded', 'evidence': str(report),
                                'confidence': 'observed loading failure, cause not inferred'})
                for failure in row.get('responseFailures', []) + row.get('failedRequests', []):
                    url = urlsplit(failure.get('url', ''))
                    if Path(url.path).suffix.lower() in IMAGES:
                        observed += 1
                        value['brokenRuntimeImages'].append({'page': row.get('url'), 'image': url._replace(query='', fragment='').geturl(),
                            'status': failure.get('status'), 'observation': failure.get('error') or 'Observed image HTTP failure',
                            'evidence': str(report), 'confidence': 'browser network observation'})
        value['evidencePaths'].append(str(report))
    value['runtime'] = {'status': 'FINDINGS' if value['brokenRuntimeImages'] else 'CLEAR' if observed else 'NOT VERIFIED',
                        'observations': observed}
    if not observed:
        value['limitations'].append('No current image-loading observations; no browser or network request was launched')


if __name__ == '__main__':
    try:
        result = scan(Path(sys.argv[1]), Path(sys.argv[2]), [Path(p) for p in sys.argv[3:]])
    except Exception as error:
        result = unavailable(f'Bounded media scan unavailable: {type(error).__name__}: {str(error)[:200]}')
    encoded = json.dumps(result, ensure_ascii=False)
    if len(encoded) > 1024 * 1024:
        encoded = json.dumps(unavailable('Media advisory output budget exceeded'))
    print(encoded)
