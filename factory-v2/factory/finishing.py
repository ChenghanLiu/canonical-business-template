"""Optional, single-call presentation stage after final functional acceptance."""
import base64
from copy import deepcopy
import hashlib
import os
from pathlib import Path
import shutil

from .checklist import check_test_integrity
from .process import write_json
from .operations import explicit_operations
from .ui_floor import check_ui_floor

ROOT = Path(__file__).resolve().parents[1]
GENERATED = {'.git', 'node_modules', 'dist', 'target', '__pycache__', 'test-results', '.tmp'}
HEROES = ('ProductHero', 'OperationalHero', 'ContextHero')


def require_functional_pass(result):
    if result.get('status') != 'PASS' or result.get('completeness', {}).get('ok') is not True:
        raise ValueError('Product Finisher requires FINAL FUNCTIONAL PASS')
    for layer in ('api', 'browser'):
        report = result.get(layer + 'Smoke') or {}
        if (report.get('ok') is not True or not report.get('tests') or
                any(t.get('status') != 'PASS' or t.get('executed') is not True for t in report['tests'])):
            raise ValueError('Product Finisher requires executed, passing API and browser acceptance')


def snapshot(root):
    rows = {}
    for folder, directories, files in os.walk(root):
        directories[:] = sorted(d for d in directories if d not in GENERATED)
        for name in directories + files:
            path = Path(folder) / name
            if path.is_symlink():
                raise ValueError('Finisher inputs/output must not contain source symlinks')
        for name in sorted(files):
            path = Path(folder) / name
            rows[path.relative_to(root).as_posix()] = {
                'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'mode': path.stat().st_mode & 0o777}
    return rows


def presentation_path(name):
    parts = Path(name).parts
    return bool(parts and (parts[0] == 'public' or parts[0] == 'src' and
                           (len(parts) < 2 or parts[1] not in {'api', 'stores', 'router', 'config'})))


def changed(before, after):
    return sorted(key for key in before.keys() | after.keys() if before.get(key) != after.get(key))


def screenshots_from(report, output):
    """Only screenshots attached by passing tests in the accepted final batch."""
    rows = []
    for test in report.get('tests', []):
        if test.get('status') != 'PASS' or test.get('executed') is not True:
            continue
        for attachment in test.get('attachments', []):
            if attachment.get('contentType') != 'image/png' or len(rows) >= 6:
                continue
            data = (Path(attachment['path']).read_bytes() if attachment.get('path') else
                    base64.b64decode(attachment.get('body', ''), validate=True))
            if not data.startswith(b'\x89PNG\r\n\x1a\n'):
                continue
            path = output / f'{len(rows) + 1:02d}.png'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            rows.append({'path': str(path.resolve()), 'test': test['title'],
                         'sha256': hashlib.sha256(data).hexdigest()})
    return rows


def finish_product(source, checklist, requirements, accepted, suites, endpoints, runtime, smoke,
                   engineering, finisher, evidence, media_requests=None, media_acquirer=None):
    require_functional_pass(accepted)
    evidence.mkdir(parents=True, exist_ok=False)
    result = {'status': 'FAIL', 'providerInvocations': 0, 'repairRounds': 0,
              'screenshots': [], 'media': {'assets': [], 'warnings': []}}
    inputs, workspace = evidence / 'inputs', evidence / 'workspace'
    inputs.mkdir()
    try:
        write_json(inputs / 'functional-pass.json', deepcopy(accepted))
        (inputs / 'requirements.md').write_text(requirements)
        write_json(inputs / 'checklist.json', checklist)
        write_json(inputs / 'operations.json', explicit_operations(checklist, requirements))
        write_json(inputs / 'endpoint-inventory.json', endpoints)
        write_json(inputs / 'test-inventory.json', suites)
        original = snapshot(source)
        for name in ('docs', 'smoke', 'frontend/smoke'):
            shutil.copytree(source / name, inputs / name, ignore=shutil.ignore_patterns(*GENERATED))
        shutil.copytree(ROOT / 'visual/product-references', inputs / 'docs/product-references',
                        ignore=shutil.ignore_patterns(*GENERATED))
        shutil.copytree(source / 'frontend', evidence / 'accepted-frontend',
                        ignore=shutil.ignore_patterns(*GENERATED))
        frontend = workspace / 'frontend'
        shutil.copytree(source / 'frontend', frontend,
                        ignore=shutil.ignore_patterns(*GENERATED, 'smoke'))
        for hero in HEROES:
            target = frontend / 'src/components/ui' / (hero + '.vue')
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / 'starter/frontend/src/components/ui' / (hero + '.vue'), target)
        # Supply optional presentation helpers to older accepted frontends too.
        for name in ('src/components/ui/EntityImage.vue', 'src/presentation/entity-media.ts',
                     'src/presentation/hero-media.ts', 'src/presentation/media-slots.json'):
            target = frontend / name
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / 'starter/frontend' / name, target)
        result['screenshots'] = screenshots_from(accepted['browserSmoke'], inputs / 'screenshots')
        if not result['screenshots']:
            result['screenshotLimitation'] = 'Accepted browser tests supplied no screenshots; no route/login guesses made'
        if media_requests:
            from .product_media import acquire_selected
            result['media'] = acquire_selected(media_requests, frontend, inputs / 'media', acquirer=media_acquirer)
        write_json(inputs / 'media.json', result['media'])
        frozen_inputs, baseline = snapshot(inputs), snapshot(frontend)
        write_json(evidence / 'freeze.json', {'source': original, 'inputs': frozen_inputs,
                   'protectedFrontend': {k: v for k, v in baseline.items() if not presentation_path(k)}})
        result['providerInvocations'] = 1
        finisher.finish(frontend, deepcopy(accepted), requirements, inputs, result['screenshots'], evidence / 'provider')
        after = snapshot(frontend)
        forbidden = [name for name in changed(baseline, after) if not presentation_path(name)]
        for asset in result['media']['assets']:
            if after.get(asset['localPath']) != baseline.get(asset['localPath']):
                forbidden.append(asset['localPath'])
        if snapshot(source) != original or snapshot(inputs) != frozen_inputs or forbidden:
            raise ValueError('Product Finisher modified frozen inputs/contracts: ' + ', '.join(forbidden))
        check_ui_floor(workspace)
        result['prePromotionFreezePreserved'] = True
        # Promote only presentation paths. Smoke, auth, routing, packages and backend
        # stay byte-identical; retain the accepted frontend separately for comparison.
        destination = source / 'frontend'
        for name in changed(baseline, after):
            if name not in after:
                (destination / name).unlink(missing_ok=True)
        for name in after:
            if presentation_path(name):
                target = destination / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(frontend / name, target)
        result['frontendBuild'] = engineering.build_frontend(source, evidence / 'build')
        runtime.rebuild_frontend()
        runtime.reset()
        fresh = smoke.discover(evidence / 'discovery')
        check_test_integrity(checklist, suites, fresh)
        smoke.product_sanity = True
        result['browserSmoke'] = smoke.run('browser', fresh['browser'], runtime.urls, evidence / 'browser')
        reports = {'api': deepcopy(accepted['apiSmoke']), 'browser': result['browserSmoke']}
        result['completeness'] = smoke.complete(checklist, requirements, endpoints, reports, runtime.urls, evidence / 'regression')
        final = snapshot(source)
        protected = [k for k in changed(original, final) if not k.startswith('frontend/') or
                     not presentation_path(k.removeprefix('frontend/'))]
        if protected or snapshot(inputs) != frozen_inputs:
            raise ValueError('Presentation validation changed frozen source/inputs: ' + ', '.join(protected))
        result['backendUnchanged'] = True
        result['freezePreserved'] = True
        result['apiEvidenceReused'] = True
        if not (result['frontendBuild'].get('ok') and result['browserSmoke']['ok'] and result['completeness']['ok']):
            raise RuntimeError('Presentation-stage build/browser/Functional Floor regression')
        result['status'] = 'PASS'
    except KeyboardInterrupt:
        result['interrupted'] = True
        result['error'] = 'Product Finisher interrupted; no retry/repair'
        raise
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    finally:
        write_json(evidence / 'result.json', result)
    return result
