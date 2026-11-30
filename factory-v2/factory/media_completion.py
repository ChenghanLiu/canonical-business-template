"""Explicit, provider-free post-PASS completion of shipped presentation slots."""
import argparse
from copy import deepcopy
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import sys
import time
from types import SimpleNamespace

from .finishing import GENERATED, changed, require_functional_pass, snapshot
from .media_search import intent_limits, search_commons
from .process import checked, write_json
from .product_media import (FORMATS, MAX_BYTES, MEDIA_BUDGET, ROOT, MediaAcquirer,
                            acquire_selected, public_url, validate_image)

MAP = 'frontend/src/presentation/media-slots.json'
ASSETS = 'frontend/public/assets/product/completion/'
OUTCOMES = ('COMPLETED', 'PARTIAL', 'NO_MEDIA', 'UNSUPPORTED', 'VALIDATION_FAILED')


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate media JSON key')
        result[key] = value
    return result


def load_json(path):
    return json.loads(Path(path).read_text(), object_pairs_hook=unique_keys)


def identity(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def slot_key(slot):
    if not isinstance(slot, dict):
        raise ValueError('Explicit slot object required')
    kind = slot.get('kind')
    if kind == 'hero' and set(slot) == {'kind', 'key'}:
        key = slot['key']
    elif kind == 'entity' and set(slot) == {'kind', 'type', 'id'}:
        value = slot['id']
        if type(value) not in (str, int) or not str(value).strip():
            raise ValueError('Stable existing entity ID/code/key required; not a display name')
        if not isinstance(slot['type'], str) or not slot['type'].strip():
            raise ValueError('Explicit entity type required')
        key = json.dumps([slot['type'], str(value)], ensure_ascii=False, separators=(',', ':'))
    else:
        raise ValueError('Only named Hero or typed stable entity slots supported')
    if not isinstance(key, str) or not key.strip() or len(key) > 240 or any(ord(c) < 32 for c in key):
        raise ValueError('Invalid slot key')
    return ('heroes' if kind == 'hero' else 'entities'), key


def approved(provenance):
    if not isinstance(provenance, dict) or provenance.get('aiGenerated') is not False:
        raise ValueError('Explicit non-AI real-photo provenance required')
    description = ' '.join(str(provenance.get(key, '')) for key in ('title', 'sourceDescription'))
    if re.search(r'ai[- _]generated|artificial intelligence|generative|computer[- _]generated|synthetic|midjourney|stable diffusion|dall-e', description, re.I):
        raise ValueError('Synthetic/AI source labeling contradicts real-photo approval')
    for field in ('sourceUrl', 'pageUrl', 'licenseUrl'):
        public_url(provenance.get(field))
    if not isinstance(provenance.get('creator'), str) or not provenance['creator'].strip():
        raise ValueError('Attribution creator required')
    from urllib.parse import urlsplit
    license_url = urlsplit(provenance['licenseUrl'])
    if (license_url.hostname != 'creativecommons.org' or license_url.query or
            not any(license_url.path.startswith(prefix) for prefix in
                    ('/licenses/by/', '/licenses/by-sa/', '/publicdomain/zero/', '/publicdomain/mark/')) or
            not isinstance(provenance.get('license'), str) or not provenance['license'].strip()):
        raise ValueError('Clearly reusable CC BY/BY-SA/CC0/public-domain license required')
    return provenance


def discover(source, evidence):
    result = checked(['node', ROOT / 'tools/discover_media_slots.mjs', source / 'frontend'],
                     ROOT, evidence / 'discovery.json', timeout=30)
    return json.loads(result['stdout'])


def local_asset(request, frontend, evidence, deadline):
    local = request['approvedLocal']
    provenance = approved(local['provenance'])
    origin = Path(local['path']).expanduser()
    if not origin.is_absolute() or origin.is_symlink() or not origin.is_file():
        raise ValueError('Approved local asset must be an ordinary absolute file')
    if any(parent.is_symlink() for parent in origin.parents) or origin.stat().st_size > MAX_BYTES:
        raise ValueError('Unsafe/oversized local media')
    data = origin.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != provenance.get('sha256'):
        raise ValueError('Approved local media hash mismatch')
    extension = origin.suffix.lower()
    target = frontend / ('public/assets/product/completion/' + digest + extension)
    manifest = frontend / 'public/assets/product/completion/provenance.json'
    if manifest.exists():
        for row in load_json(manifest)['assets']:
            if row.get('sha256') != digest:
                continue
            relative = Path(row['localPath'])
            if (relative.is_absolute() or '..' in relative.parts or
                    not relative.as_posix().startswith('public/assets/product/completion/') or
                    relative.suffix.lower() not in FORMATS):
                raise ValueError('Unsafe cached media path')
            target = frontend / relative
            break
    facts = validate_image(data, FORMATS.get(extension), target, evidence / (digest + '.json'),
                           timeout=max(.1, min(15, deadline - time.monotonic())))
    if facts['width'] < request.get('width', 320) or facts['height'] < request.get('height', 180):
        raise ValueError('Approved photo too small for intent')
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        if target.read_bytes() != data:
            raise ValueError('Existing local asset conflict')
    else:
        with target.open('xb') as stream:
            stream.write(data)
    return dict(provenance, **facts, localPath=target.relative_to(frontend).as_posix(),
                acquisitionMethod='existing-local-reuse', reusedFrom=str(origin))


def network_asset(request, frontend, evidence, deadline, acquirer=None, search=None):
    native = acquirer or MediaAcquirer()
    if 'sourceUrl' in request:
        provenance = approved(request.get('provenance'))
        if request['sourceUrl'] != provenance['sourceUrl']:
            raise ValueError('Selected source and approved provenance conflict')
    manifest = frontend / 'public/assets/product/completion/provenance.json'
    if request.get('sourceUrl') and manifest.exists():
        for row in load_json(manifest)['assets']:
            if row.get('sourceUrl') == request['sourceUrl']:
                relative = Path(row['localPath'])
                if (relative.is_absolute() or '..' in relative.parts or
                        not relative.as_posix().startswith('public/assets/product/completion/')):
                    raise ValueError('Unsafe cached media path')
                return local_asset(dict(request, approvedLocal={
                    'path': str(frontend / relative), 'provenance': row}), frontend, evidence, deadline)

    def localize(candidate, frontend, log, *, deadline):
        provenance = approved(candidate.get('provenance', candidate))
        row = native.localize(candidate, frontend, log, deadline=deadline)
        return dict(provenance, **row, aiGenerated=False)

    selected = dict(request, count=1)
    if 'sourceUrl' in selected:
        approved(selected.get('provenance'))
        if selected['sourceUrl'] != selected['provenance']['sourceUrl']:
            raise ValueError('Selected source and approved provenance conflict')
        extension = selected.get('extension', '.jpg')
        if extension not in FORMATS:
            raise ValueError('Unsupported image extension')
        selected['pageUrl'] = selected['provenance']['pageUrl']
        selected['localPath'] = ('public/assets/product/completion/real-' +
                                 hashlib.sha256(selected['sourceUrl'].encode()).hexdigest() + extension)
    selected['minWidth'], selected['minHeight'] = request.get('width', 320), request.get('height', 180)
    result = acquire_selected([selected], frontend, evidence, SimpleNamespace(localize=localize),
                              search=search or (lambda intent: search_commons(intent, reusable=True,
                                  timeout=max(.1, min(12, deadline - time.monotonic())))), deadline=deadline)
    if not result['assets']:
        raise ValueError('; '.join(row['error'] for row in result['warnings']))
    row = result['assets'][0]
    # The acquisition utility owns selection/download/fallback; completion owns only its destination.
    if not row['localPath'].startswith('public/assets/product/completion/'):
        origin = frontend / row['localPath']
        target = frontend / ('public/assets/product/completion/' + row['sha256'] + origin.suffix)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if target.read_bytes() != origin.read_bytes():
                raise ValueError('Localized asset conflict')
            origin.unlink()
        else:
            origin.rename(target)
        row['localPath'] = target.relative_to(frontend).as_posix()
    return row


def verify(source, evidence, smoke, bindings, assets, backend_url=None):
    checked(['npm', 'ci', '--no-audit', '--no-fund'], source / 'frontend', evidence / 'install.json')
    build = checked(['npm', 'run', 'build'], source / 'frontend', evidence / 'frontend-build.json')
    if not (source / 'frontend/dist/index.html').is_file():
        raise ValueError('Frontend build produced no dist/index.html')
    browser = checked(['node', ROOT / 'tools/verify_media_slots.mjs'], ROOT, evidence / 'desktop-command.json',
                      timeout=120, stdin=json.dumps({'frontend': str(source / 'frontend'),
                          'smoke': str(source / smoke), 'output': str(evidence / 'desktop'),
                          'bindings': bindings, 'assets': assets, 'backendUrl': backend_url}))
    return {'build': build, 'browser': json.loads(browser['stdout'])}


def complete_media(source, accepted, intents, output, smoke, *, enabled=False,
                   backend_url=None, acquirer=None, search=None, verifier=verify):
    result = {'status': 'NO_MEDIA', 'disabled': not enabled, 'functionalStatus': accepted.get('status'),
              'providerInvocations': 0, 'repairRounds': 0, 'assets': [], 'bindings': [],
              'preserved': [], 'warnings': [], 'promotedSource': None}
    if not enabled:
        return result
    source, output = Path(source).resolve(), Path(output).resolve()
    if source == output or source in output.parents or output in source.parents:
        raise ValueError('Fresh output must be disjoint from accepted source')
    output.mkdir(parents=True, exist_ok=False)
    original = snapshot(source)
    frozen = deepcopy((accepted, intents))
    result['sourceIdentity'] = identity(original)
    write_json(output / 'source-before.json', original)
    write_json(output / 'functional-pass.json', accepted)
    write_json(output / 'intents.json', intents)
    inputs = snapshot(output)
    phase = 'support'
    try:
        require_functional_pass(accepted)
        if accepted.get('output') and Path(accepted['output']).resolve() != source:
            raise ValueError('Functional PASS belongs to a different source')
        if (not isinstance(intents, dict) or set(intents) != {'version', 'requests'} or
                type(intents['version']) is not int or intents['version'] != 1):
            raise ValueError('Explicit version-1 media-intent declaration required')
        requests = intents['requests']
        if not isinstance(requests, list) or len(requests) > 6:
            raise ValueError('At most six explicit requests/assets; not a quota')
        slots = load_json(source / MAP)
        if (set(slots) != {'version', 'heroes', 'entities'} or slots['version'] != 1 or
                any(not isinstance(slots[k], dict) for k in ('heroes', 'entities'))):
            raise ValueError('Unsupported slot map')
        found = discover(source, output)
        seen = set()
        for request in requests:
            if not isinstance(request, dict):
                raise ValueError('Media request object required')
            bucket, key = slot_key(request.get('slot'))
            if (bucket, key) in seen:
                raise ValueError('Duplicate slot mapping')
            seen.add((bucket, key))
            candidates = [row for row in found[bucket] if
                          row.get('key') == key or bucket == 'entities' and row.get('type') == request['slot']['type']]
            if not candidates:
                raise ValueError('UNSUPPORTED: no explicit supported slot for ' + key)
            if key in slots[bucket] or all(row['occupied'] for row in candidates):
                result['preserved'].append(request['slot'])
        smoke = Path(smoke)
        if (smoke.is_absolute() or '..' in smoke.parts or smoke.parts[:2] != ('frontend', 'smoke') or
                smoke.suffix != '.mjs' or not (source / smoke).is_file()):
            raise ValueError('Explicit existing frontend/smoke/*.mjs desktop action check required')
        phase = 'completion'
        workspace = output / 'workspace'
        shutil.copytree(source, workspace, ignore=shutil.ignore_patterns(*GENERATED))
        if snapshot(workspace) != original:
            raise ValueError('Isolated source copy mismatch')
        frontend = workspace / 'frontend'
        deadline, reused = time.monotonic() + MEDIA_BUDGET, {}
        for index, request in enumerate(requests):
            if request['slot'] in result['preserved']:
                continue
            try:
                intent_limits(request)
                if request.get('purpose') not in ('representative', 'context'):
                    raise ValueError('Explicit representative/context purpose required')
                if request.get('count', 1) != 1:
                    raise ValueError('One asset per slot; share approved inputs for intentional reuse')
                if time.monotonic() >= deadline:
                    raise ValueError('Completion acquisition budget exhausted')
                if 'approvedLocal' in request:
                    approved(request['approvedLocal']['provenance'])
                elif 'sourceUrl' in request:
                    approved(request.get('provenance'))
                token = (request['approvedLocal']['provenance'].get('sha256') if 'approvedLocal' in request else
                         request.get('sourceUrl') or json.dumps({k: v for k, v in request.items()
                             if k not in ('slot', 'purpose')}, sort_keys=True))
                if token not in reused:
                    row = (local_asset(request, frontend, output / 'media', deadline) if 'approvedLocal' in request else
                           network_asset(request, frontend, output / 'media' / str(index), deadline, acquirer, search))
                    reused[token] = row
                    if not any(asset['localPath'] == row['localPath'] for asset in result['assets']):
                        result['assets'].append(row)
                row = reused[token]
                if row['width'] < request.get('width', 320) or row['height'] < request.get('height', 180):
                    raise ValueError('Shared image too small for this slot')
                bucket, key = slot_key(request['slot'])
                media = {'localPath': '/' + row['localPath'].removeprefix('public/'),
                         'purpose': request['purpose'], 'provenance': '/assets/product/completion/credits.html'}
                slots[bucket][key] = media
                result['bindings'].append(dict(request['slot'], media=media))
            except (ValueError, OSError, RuntimeError, KeyError, TypeError) as exc:
                result['warnings'].append({'slot': request['slot'], 'error': str(exc), 'fallback': 'existing no-image UI'})
        if not result['bindings']:
            result['status'] = 'COMPLETED' if requests and len(result['preserved']) == len(requests) else 'NO_MEDIA'
        else:
            write_json(workspace / MAP, slots)
            manifest = frontend / 'public/assets/product/completion/provenance.json'
            prior = load_json(manifest)['assets'] if manifest.exists() else []
            combined = {asset['localPath']: asset for asset in prior}
            for asset in result['assets']:
                if asset['localPath'] in combined and asset['sha256'] != combined[asset['localPath']]['sha256']:
                    raise ValueError('Existing provenance conflict')
                combined.setdefault(asset['localPath'], asset)
            write_json(manifest, {'assets': list(combined.values())})
            credits = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Image credits</title>',
                       '<h1>Representative image sources</h1><p>Not verified photographs of seeded entities.</p>']
            for asset in combined.values():
                approved(asset)
                credits.append('<p>' + html.escape(asset['creator']) + ' / <a href="' +
                    html.escape(asset['pageUrl'], quote=True) + '">Source</a> / <a href="' +
                    html.escape(asset['licenseUrl'], quote=True) + '">' + html.escape(asset['license']) + '</a></p>')
            (frontend / 'public/assets/product/completion/credits.html').write_text('\n'.join(credits) + '\n')
            before_validation = snapshot(workspace)
            modified = changed(original, before_validation)
            if any(name != MAP and not name.startswith(ASSETS) for name in modified):
                raise ValueError('Completion escaped presentation binding boundary')
            result['validation'] = verifier(workspace, output / 'validation', smoke,
                                             result['bindings'], result['assets'], backend_url)
            if (result['validation'].get('build', {}).get('ok') is not True or
                    result['validation'].get('browser', {}).get('ok') is not True):
                raise ValueError('Frontend build/desktop check failed')
            if snapshot(workspace) != before_validation:
                raise ValueError('Validation changed protected source or media')
            if snapshot(source) != original or (accepted, intents) != frozen:
                raise ValueError('Accepted source or frozen inputs changed')
            if any(snapshot(output).get(name) != value for name, value in inputs.items()):
                raise ValueError('Frozen evidence changed')
            workspace.rename(output / 'source')
            result.update(status='PARTIAL' if result['warnings'] else 'COMPLETED',
                          promotedSource=str(output / 'source'), changedFiles=modified,
                          enhancedSourceIdentity=identity(before_validation))
        result['originalPreserved'] = snapshot(source) == original
        result['protectedHashesPreserved'] = result['originalPreserved']
    except KeyboardInterrupt:
        result.update(status='VALIDATION_FAILED', interrupted=True, error='Media completion interrupted; no repair')
        raise
    except Exception as exc:
        result.update(status='UNSUPPORTED' if phase == 'support' else 'VALIDATION_FAILED',
                      error=f'{type(exc).__name__}: {exc}')
    finally:
        result['originalPreserved'] = snapshot(source) == original
        candidate = output / ('source' if result['promotedSource'] else 'workspace')
        result['protectedHashesPreserved'] = result['originalPreserved'] and (not candidate.exists() or
            not any(name != MAP and not name.startswith(ASSETS) for name in changed(original, snapshot(candidate))))
        write_json(output / 'result.json', result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--enable', action='store_true', help='Explicit opt-in; otherwise no work or writes')
    for name in ('source', 'functional-result', 'intents', 'output', 'desktop-smoke'):
        parser.add_argument('--' + name, type=Path)
    parser.add_argument('--backend-url')
    args = parser.parse_args()
    if not args.enable:
        print(json.dumps({'status': 'NO_MEDIA', 'disabled': True, 'providerInvocations': 0}))
        return 0
    if any(getattr(args, name.replace('-', '_')) is None for name in
           ('source', 'functional-result', 'intents', 'output', 'desktop-smoke')):
        parser.error('Enabled completion requires source, functional-result, intents, output and desktop-smoke')
    result = complete_media(args.source, load_json(args.functional_result), load_json(args.intents),
                            args.output, args.desktop_smoke, enabled=True, backend_url=args.backend_url)
    print(json.dumps(result))
    return int(result['status'] in ('UNSUPPORTED', 'VALIDATION_FAILED'))


if __name__ == '__main__':
    if sys.version_info < (3, 11):
        raise SystemExit('Python 3.11+ required')
    raise SystemExit(main())
