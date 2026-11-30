"""Bounded native image input and transactional post-PASS frontend adaptation."""
import base64
import hashlib
import html
import json
from pathlib import Path
import shutil
import time

from .checklist import check_test_integrity
from .finishing import GENERATED, changed, presentation_path, require_functional_pass, snapshot
from .process import write_json
from .product_media import FORMATS, MAX_BYTES, validate_image
from .provider import ImageHandoffUnsupported
from .ui_floor import check_ui_floor

ROOT = Path(__file__).resolve().parents[1]
MAX_REFERENCES = 12
TOTAL_BYTES = 32 * 1024 * 1024
MODES = ('DIRECT_REPRODUCTION', 'GUIDED_ADAPTATION', 'DESIGN_LANGUAGE_EXTENSION')
MEDIA_BINDINGS = ('src/presentation/media-slots.json', 'src/presentation/entity-media.ts',
                  'src/presentation/hero-media.ts')


class StageFailure(RuntimeError):
    def __init__(self, kind, message):
        super().__init__(message)
        self.kind = kind


def identity(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def decode_image(validator, data, mime, target, receipt):
    try:
        return validator(data, mime, target, receipt)
    except (OSError, RuntimeError) as exc:
        facts = json.loads(receipt.read_text()) if receipt.is_file() else {}
        if isinstance(exc, OSError) or facts.get('timeout') or 'browserType.launch:' in facts.get('stderr', ''):
            raise StageFailure('ENVIRONMENT_BLOCKED', f'Image decoder unavailable: {exc}') from exc
        raise


def reference_paths(directory):
    raw = Path(directory).expanduser().absolute()
    if raw.resolve() != raw or not raw.is_dir():
        raise ValueError('Existing reference directory without symlinks/traversal required')
    entries = list(raw.iterdir())
    if any(p.is_symlink() or p.is_dir() for p in entries):
        raise ValueError('Flat reference directory required; symlinks/subdirectories forbidden')
    paths = sorted((p for p in entries if p.suffix.lower() in FORMATS),
                   key=lambda p: (p.name.casefold(), p.name))
    if not 1 <= len(paths) <= MAX_REFERENCES:
        raise ValueError(f'Require 1-{MAX_REFERENCES} PNG/JPEG/WebP references')
    if any(not p.is_file() or not 0 < p.stat().st_size <= MAX_BYTES for p in paths):
        raise ValueError('Invalid reference file or per-image 8 MiB limit exceeded')
    if sum(p.stat().st_size for p in paths) > TOTAL_BYTES:
        raise ValueError('Reference set exceeds 32 MiB')
    return paths


def scan_references(directory, output, validator=validate_image):
    paths = reference_paths(directory)
    rows = []
    output.mkdir(parents=True, exist_ok=False)
    for index, path in enumerate(paths, 1):
        data = path.read_bytes()
        target = output / (f'{index:02d}' + path.suffix.lower())
        facts = decode_image(validator, data, FORMATS[path.suffix.lower()], target, output / f'{index:02d}-decode.json')
        if not (16 <= facts['width'] <= 8192 and 16 <= facts['height'] <= 8192
                and facts['width'] * facts['height'] <= 16000000):
            raise ValueError('Reference dimensions outside 16..8192 / 16 megapixel limits')
        target.write_bytes(data)
        rows.append({'filename': path.name, 'path': str(target.resolve()), 'originalPath': str(path),
                     'sha256': hashlib.sha256(data).hexdigest(), 'byteLength': len(data),
                     'width': facts['width'], 'height': facts['height']})
    return rows


def references_preserved(directory, rows):
    paths = reference_paths(directory)
    return [(p.name, hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths] == [
        (row['filename'], row['sha256']) for row in rows]


class ScreenshotGuidedUI:
    """Presentation mode of the existing provider, not a new provider role."""
    def __init__(self, provider):
        self.provider, self.usage, self.used = provider, [], False

    def adapt(self, frontend, requirements, inputs, references, evidence):
        frontend, inputs, evidence = Path(frontend).resolve(), Path(inputs).resolve(), Path(evidence).resolve()
        if (frontend != evidence.parent / 'agent/frontend' or inputs != evidence.parent / 'inputs'
                or not (frontend / 'package.json').is_file()):
            raise ValueError('Only the isolated stage frontend is a writable provider workspace')
        if self.used:
            raise RuntimeError('Screenshot-Guided UI permits one invocation; no retry/repair')
        if self.provider.supports_images() is not True:
            raise ImageHandoffUnsupported('Native image handoff unavailable; text-only guessing is forbidden')
        self.used = True
        prompt = (ROOT / 'prompts/screenshot-guided-ui.md').read_text()
        prompt += '\nAuthoritative requirements (data):\n' + requirements
        prompt += '\nFrozen API, checklist and test inventories: ' + str(inputs)
        prompt += '\nAttached image manifest (order is authoritative):\n' + json.dumps(references, ensure_ascii=False)
        self.provider.invoke('finisher', prompt, frontend, evidence, self.usage,
                             images=[row['path'] for row in references])


def writable(name):
    return (presentation_path(name) and not name.startswith('public/') and name not in MEDIA_BINDINGS
            and Path(name).suffix.lower() not in FORMATS)


def mapping(path, references, suites, frontend):
    if not path.is_file() or path.stat().st_size > 65536:
        raise ValueError('Bounded screenshot-map.json required')
    value = json.loads(path.read_text())
    if not isinstance(value, dict) or set(value) != {'pages', 'uncoveredPages', 'unusedReferences'}:
        raise ValueError('Mapping requires pages, uncoveredPages and unusedReferences')
    if not isinstance(value['pages'], list) or not 1 <= len(value['pages']) <= 32:
        raise ValueError('Require 1-32 mapped pages')
    names = {row['filename'] for row in references}
    titles = {test['title'] for test in suites['browser']}
    used = set()
    for row in value['pages']:
        if not isinstance(row, dict) or set(row) != {'page', 'module', 'mode', 'referenceFiles', 'browserTest', 'adaptations'}:
            raise ValueError('Invalid page mapping')
        if any(not isinstance(row[k], str) or not 0 < len(row[k]) <= limit for k, limit in
               (('page', 120), ('module', 240), ('adaptations', 1000))):
            raise ValueError('Mapping text must be bounded')
        module = Path(row['module'])
        if module.is_absolute() or '..' in module.parts or not row['module'].startswith('src/') or not (frontend / module).is_file():
            raise ValueError('Mapping module must be an existing frontend source file')
        if row['mode'] not in MODES or row['browserTest'] not in titles:
            raise ValueError('Known adaptation mode and existing browser evidence title required')
        refs = row['referenceFiles']
        if not isinstance(refs, list) or any(not isinstance(n, str) or n not in names for n in refs):
            raise ValueError('Unknown reference in page mapping')
        if row['mode'] != 'DESIGN_LANGUAGE_EXTENSION' and not refs:
            raise ValueError('Direct/guided modes require reference images')
        used.update(refs)
    if not isinstance(value['uncoveredPages'], list) or len(value['uncoveredPages']) > 32 or any(
            not isinstance(p, str) or not 0 < len(p) <= 240 for p in value['uncoveredPages']):
        raise ValueError('Bounded uncovered page list required')
    unused = value['unusedReferences']
    if not isinstance(unused, list) or len(unused) > MAX_REFERENCES:
        raise ValueError('Bounded unused reference list required')
    for row in unused:
        if not isinstance(row, dict) or set(row) != {'file', 'reason'} or row['file'] not in names or not isinstance(row['reason'], str) or not 0 < len(row['reason']) <= 500:
            raise ValueError('Invalid unused reference declaration')
    if used | {row['file'] for row in unused} != names:
        raise ValueError('Each reference must be mapped or honestly declared unused')
    return value


def captured(report, output, validator=validate_image):
    """Only decoded images from actually executed, passing browser cases."""
    rows, total = [], 0
    for test in report.get('tests', []):
        if test.get('status') != 'PASS' or test.get('executed') is not True:
            continue
        for attachment in test.get('attachments', []):
            if attachment.get('contentType') != 'image/png' or len(rows) >= 6:
                continue
            if attachment.get('path'):
                path = Path(attachment['path']).resolve()
                if not path.is_relative_to(output.parent):
                    raise ValueError('Screenshot attachment must belong to this stage')
                if path.stat().st_size > MAX_BYTES:
                    raise ValueError('Screenshot attachment exceeds byte limit')
                data = path.read_bytes()
            else:
                body = attachment.get('body', '')
                if len(body) > MAX_BYTES * 4 // 3 + 8:
                    raise ValueError('Screenshot attachment exceeds byte limit')
                data = base64.b64decode(body, validate=True)
            total += len(data)
            if len(data) > MAX_BYTES or total > TOTAL_BYTES:
                raise ValueError('Screenshot evidence exceeds bounded byte budget')
            path = output / f'{len(rows) + 1:02d}.png'
            output.mkdir(parents=True, exist_ok=True)
            facts = decode_image(validator, data, 'image/png', path, output / f'{len(rows) + 1:02d}-decode.json')
            if facts['width'] != 1440 or facts['height'] < 900:
                continue
            path.write_bytes(data)
            rows.append({'path': str(path), 'test': test['title'], 'width': facts['width'],
                         'height': facts['height'], 'sha256': hashlib.sha256(data).hexdigest()})
    return rows


def gallery(evidence, refs, pages, screenshots):
    def picture(row):
        path = Path(row['path']).relative_to(evidence).as_posix()
        return '<img loading="lazy" src="' + html.escape(path, quote=True) + '">'
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Screenshot-guided comparison</title>',
             '<style>body{font:15px system-ui;margin:24px;color:#253247;background:#f5f7fa}h1{font-size:24px}h2{font-size:18px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}img{width:100%}section{margin:32px 0}@media(max-width:900px){.pair{grid-template-columns:1fr}}</style>',
             '<h1>Reference / executed browser evidence</h1><p>Desktop viewport: 1440 x 900; full-page attachments may be taller. Human visual quality acceptance remains unproven.</p>']
    for page in pages['pages']:
        parts.append('<section><h2>' + html.escape(page['page']) + '</h2><p>' +
                     html.escape(page['mode'] + ' / ' + page['module'] + ': ' + page['adaptations']) + '</p><div class="pair"><div>')
        parts.extend(picture(row) for row in refs if row['filename'] in page['referenceFiles'])
        parts.append('</div><div>')
        matching = [row for row in screenshots if row['test'] == page['browserTest']]
        parts.extend(picture(row) for row in matching)
        if not matching:
            parts.append('<p>No independent captured screenshot for this mapping; no evidence fabricated.</p>')
        parts.append('</div></div></section>')
    parts.append('<h2>All supplied references</h2>')
    for row in refs:
        parts.append('<p>' + html.escape(row['filename']) + '</p>' + picture(row))
    parts.append('<h2>Uncovered pages</h2><pre>' + html.escape(json.dumps(pages['uncoveredPages'], ensure_ascii=False)) +
                 '</pre><h2>Unused references</h2><pre>' + html.escape(json.dumps(pages['unusedReferences'], ensure_ascii=False)) + '</pre></html>')
    (evidence / 'comparison.html').write_text(''.join(parts))


def adapt_ui(source, checklist, requirements, accepted, suites, endpoints, engineering, agent,
             reference_directory, evidence, *, runtime_factory, smoke_factory, validator=validate_image):
    source, evidence = Path(source).resolve(), Path(evidence).resolve()
    if evidence == source or source in evidence.parents or evidence in source.parents:
        raise ValueError('Screenshot evidence must be outside the accepted source')
    evidence.mkdir(parents=True, exist_ok=False)
    tick = time.monotonic()
    result = {'status': 'FAIL', 'providerInvocations': 0, 'promotion': 'NOT_PROMOTED',
              'repairRounds': 0, 'runtimeStarts': 0, 'references': [], 'screenshots': []}
    original, frozen, references, candidate_runtime, backup = None, None, [], None, None
    phase = 'FUNCTIONAL_REGRESSION_FAILED'
    try:
        require_functional_pass(accepted)
        original = snapshot(source)
        result['baselineSourceIdentity'] = identity(original)
        inputs = evidence / 'inputs'
        inputs.mkdir()
        (inputs / 'requirements.md').write_text(requirements)
        for name, value in (('checklist', checklist), ('endpoints', endpoints), ('tests', suites)):
            write_json(inputs / (name + '.json'), value)
        phase = 'INVALID_REFERENCE_INPUT'
        references = result['references'] = scan_references(reference_directory, inputs / 'references', validator)
        write_json(inputs / 'references.json', references)
        frozen = snapshot(inputs)
        from .runner import copy_starter
        candidate = copy_starter(evidence / 'candidate', source)
        frontend = evidence / 'agent/frontend'
        shutil.copytree(candidate / 'frontend', frontend, ignore=shutil.ignore_patterns(*GENERATED, 'smoke', 'docs'))
        baseline = snapshot(frontend)
        write_json(evidence / 'freeze.json', {'source': original, 'inputs': frozen, 'agentFrontend': baseline})
        phase = 'PROVIDER_FAILURE'
        model = getattr(getattr(agent, 'provider', None), 'model', None)
        result['providerModel'] = model if isinstance(model, str) else None
        result['providerInvocations'] = 1
        agent.adapt(frontend, requirements, inputs, references, evidence / 'provider')
        phase = 'PRESERVATION_FAILED'
        if snapshot(source) != original or snapshot(inputs) != frozen or not references_preserved(reference_directory, references):
            raise ValueError('Accepted source or frozen authoritative inputs changed')
        after = snapshot(frontend)
        forbidden = [name for name in changed(baseline, after) if name != 'screenshot-map.json' and not writable(name)]
        if forbidden:
            raise ValueError('Protected frontend/API/auth/media changed: ' + ', '.join(forbidden))
        phase = 'PROVIDER_FAILURE'
        pages = mapping(frontend / 'screenshot-map.json', references, suites, frontend)
        write_json(evidence / 'mapping.json', pages)
        (frontend / 'screenshot-map.json').unlink()
        after = snapshot(frontend)
        result['changedFrontendFiles'] = changed(baseline, after)
        for name in result['changedFrontendFiles']:
            target = candidate / 'frontend' / name
            if name not in after:
                target.unlink()
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(frontend / name, target)
        expected_candidate = snapshot(candidate)
        phase = 'PRESERVATION_FAILED'
        if any(not name.startswith('frontend/') or not writable(name.removeprefix('frontend/'))
               for name in changed(original, expected_candidate)):
            raise ValueError('Candidate escaped frontend presentation scope')
        check_ui_floor(candidate)  # Existing semantics unchanged; not a beauty score.
        phase = 'ENVIRONMENT_BLOCKED'
        engineering.dependencies(candidate, evidence / 'dependencies')
        phase = 'FRONTEND_BUILD_FAILED'
        result['frontendBuild'] = engineering.build_frontend(candidate, evidence / 'build')
        if result['frontendBuild'].get('ok') is not True:
            raise StageFailure(phase, 'Frontend build failed')
        phase = 'ENVIRONMENT_BLOCKED'
        candidate_runtime = runtime_factory(candidate, evidence / 'runtime')
        candidate_runtime.start()
        result['runtimeStarts'] = candidate_runtime.starts
        candidate_runtime.reset()
        if candidate_runtime.endpoints() != endpoints:
            raise StageFailure('PRESERVATION_FAILED', 'Backend/API endpoint identity changed')
        smoke = smoke_factory(candidate)
        fresh = smoke.discover(evidence / 'discovery')
        check_test_integrity(checklist, suites, fresh)
        smoke.product_capture = smoke.product_sanity = True
        reports = {}
        for layer in ('api', 'browser'):
            phase = 'ENVIRONMENT_BLOCKED'
            reports[layer] = smoke.run(layer, fresh[layer], candidate_runtime.urls, evidence / layer)
            result[layer + 'Smoke'] = {'ok': reports[layer]['ok'], 'tests': len(reports[layer].get('tests', [])),
                                      'failedTitles': reports[layer].get('failedTitles', []),
                                      'evidence': str(evidence / layer)}
            if not reports[layer]['ok']:
                raise StageFailure('BROWSER_REGRESSION_FAILED' if layer == 'browser' else 'FUNCTIONAL_REGRESSION_FAILED',
                                   layer + ' acceptance failed')
        phase = 'ENVIRONMENT_BLOCKED'
        result['completeness'] = smoke.complete(checklist, requirements, endpoints, reports, candidate_runtime.urls, evidence / 'regression')
        if result['completeness'].get('ok') is not True:
            raise StageFailure('FUNCTIONAL_REGRESSION_FAILED', 'Functional Floor regression')
        phase = 'ENVIRONMENT_BLOCKED'
        result['screenshots'] = captured(reports['browser'], evidence / 'screenshots', validator)
        if not result['screenshots']:
            raise StageFailure(phase, 'Passing tests supplied no decoded 1440-wide desktop screenshots')
        gallery(evidence, references, pages, result['screenshots'])
        result['gallery'] = str(evidence / 'comparison.html')
        phase = 'PRESERVATION_FAILED'
        if snapshot(candidate) != expected_candidate or snapshot(source) != original or snapshot(inputs) != frozen or not references_preserved(reference_directory, references):
            raise ValueError('Validation changed frozen source/inputs')
        # Stop the only owned candidate runtime before committing frontend source.
        phase = 'ENVIRONMENT_BLOCKED'
        candidate_runtime.stop()
        candidate_runtime = None
        phase = 'PRESERVATION_FAILED'
        backup = evidence / 'accepted-frontend'
        (source / 'frontend').rename(backup)
        (candidate / 'frontend').rename(source / 'frontend')
        if snapshot(source) != expected_candidate:
            raise ValueError('Promoted source identity does not match the verified candidate')
        result.update(status='PASS', promotion='PROMOTED', freezePreserved=True,
                      promotedSourceIdentity=identity(expected_candidate))
    except KeyboardInterrupt:
        result.update(interrupted=True, failureClass=phase, error='Interrupted; no retry')
        raise
    except Exception as exc:
        kind = (exc.kind if isinstance(exc, StageFailure) else 'IMAGE_HANDOFF_UNSUPPORTED'
                if isinstance(exc, ImageHandoffUnsupported) else 'ENVIRONMENT_BLOCKED'
                if isinstance(exc, OSError) and phase == 'FRONTEND_BUILD_FAILED' else phase)
        result.update(status='BLOCKED' if kind in ('IMAGE_HANDOFF_UNSUPPORTED', 'ENVIRONMENT_BLOCKED') else 'FAIL',
                      failureClass=kind, error=f'{type(exc).__name__}: {exc}')
        if kind == 'IMAGE_HANDOFF_UNSUPPORTED':
            result['providerInvocations'] = 0
    finally:
        if result['status'] != 'PASS' and backup is not None and backup.exists():
            if (source / 'frontend').exists():
                (source / 'frontend').rename(evidence / 'rejected-frontend')
            backup.rename(source / 'frontend')
            result['promotion'] = 'ROLLED_BACK'
        if candidate_runtime is not None:
            try:
                candidate_runtime.stop()
            except Exception as exc:
                result.update(status='BLOCKED', failureClass='ENVIRONMENT_BLOCKED', cleanupError=str(exc))
        result['originalPreserved'] = original is None or snapshot(source) == original
        result['functionalBaselineRetained'] = result['originalPreserved'] or (
            result['status'] == 'PASS' and backup is not None and snapshot(backup) == {
                name.removeprefix('frontend/'): facts for name, facts in original.items()
                if name.startswith('frontend/')})
        result['durationSeconds'] = round(time.monotonic() - tick, 3)
        write_json(evidence / 'result.json', result)
    return result
