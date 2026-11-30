"""Bounded npm evidence classification and post-Fixer lock preparation."""
import json
from pathlib import Path
import re
import tempfile

from .process import command
from .runtime import SourceFailure
from .recoverability import command_failure


class DependencyFailure(RuntimeError):
    def __init__(self, message, category):
        super().__init__(message)
        self.category = category


def manifest_and_defect(frontend):
    def read(path):
        if path.is_symlink():
            raise DependencyFailure(f'Unsafe dependency symlink: {path}', 'INTEGRITY_FAILURE')
        return json.loads(path.read_text())

    try:
        manifest = read(frontend / 'package.json')
        if not isinstance(manifest, dict) or any(
                not isinstance(manifest.get(key, {}), dict) or
                any(not isinstance(k, str) or not re.fullmatch(r'(?:@[a-z0-9_.-]+/)?[a-z0-9_.-]+', k) or
                    not isinstance(v, str) or not v.strip() for k, v in manifest.get(key, {}).items())
                for key in ('dependencies', 'devDependencies', 'optionalDependencies', 'peerDependencies')):
            return None, 'Invalid package.json dependency declarations'
    except (FileNotFoundError, ValueError):
        return None, 'Missing or invalid package.json'
    lock = frontend / 'npm-shrinkwrap.json'
    if not lock.exists() and not lock.is_symlink():
        lock = frontend / 'package-lock.json'
    try:
        data = read(lock)
    except FileNotFoundError:
        return manifest, 'Missing npm lockfile'
    except ValueError:
        return manifest, 'Invalid npm lockfile JSON'
    if not isinstance(data, dict) or type(data.get('lockfileVersion')) is not int or data['lockfileVersion'] not in (1, 2, 3):
        return manifest, 'Invalid or unsupported npm lockfile version'
    if data['lockfileVersion'] >= 2:
        packages = data.get('packages')
        root = packages.get('') if isinstance(packages, dict) else None
        if not isinstance(root, dict):
            return manifest, 'Invalid npm lockfile root package'
        if any(root.get(k, {}) != manifest.get(k, {}) for k in ('dependencies', 'devDependencies', 'optionalDependencies')):
            return manifest, 'package.json/lockfile dependency mismatch'
    return manifest, None


def environment_failure(receipt):
    text = receipt['stdout'] + '\n' + receipt['stderr']
    return receipt['timeout'] or receipt['exitCode'] not in (0, 1) or bool(re.search(
        r'\b(?:EACCES|EPERM|ENOSPC|EIO|ECONN\w*|ETIMEDOUT|ENOTFOUND|EAI_AGAIN|ENET\w*|EHOST\w*|E401|E403|E429|E5\d\d|ENOTCACHED)\b|'
        r'no space left|input/output error|out of memory|oom-kill|containerd.*(?:error|failed)|permission denied', text, re.I))


def prepare(source, output, *, resolve_lockfile=False):
    frontend, output = Path(source) / 'frontend', Path(output)
    manifest, defect = manifest_and_defect(frontend)
    resolution_note = 'Host may resolve registry-only locks after this Functional Fixer round'
    if resolve_lockfile and manifest is None:
        resolution_note = 'Manifest must be corrected before controlled host lock resolution'
    if resolve_lockfile and manifest is not None and defect:
        # Registry-only manifests; never expose customer npmrc, scripts or local paths.
        sections = ('dependencies', 'devDependencies', 'optionalDependencies', 'peerDependencies')
        safe = not any(manifest.get(k) for k in ('workspaces', 'overrides', 'resolutions', 'packageManager')) and all(
            isinstance(manifest.get(k, {}), dict) and all(
                isinstance(name, str) and re.fullmatch(r'(?:@[a-z0-9_.-]+/)?[a-z0-9_.-]+', name) and
                isinstance(spec, str) and re.fullmatch(r'[0-9a-zA-Z.*~^<>=|+ -]+', spec)
                for name, spec in manifest.get(k, {}).items()) for k in sections)
        if safe:
            with tempfile.TemporaryDirectory(prefix='factory-npm-lock-') as temp:
                workspace = Path(temp)
                package = {k: manifest[k] for k in ('name', 'version', *sections) if k in manifest}
                (workspace / 'package.json').write_text(json.dumps(package))
                for name in ('user.npmrc', 'global.npmrc'):
                    (workspace / name).write_text('')
                resolved = command(['npm', 'install', '--package-lock-only', '--ignore-scripts',
                                    '--no-audit', '--no-fund', '--workspaces=false',
                                    '--registry=https://registry.npmjs.org',
                                    '--userconfig=' + str(workspace / 'user.npmrc'),
                                    '--globalconfig=' + str(workspace / 'global.npmrc')],
                                   workspace, output / 'npm-lock-resolution.json', timeout=120)
                if not resolved['ok']:
                    if environment_failure(resolved):
                        raise DependencyFailure('Controlled npm lock resolution environment failure; see ' + str(output / 'npm-lock-resolution.json'), 'ENVIRONMENT_FAILURE')
                    value = command_failure(resolved['command'], workspace, output / 'npm-lock-resolution.json', resolved)
                    raise SourceFailure(value['error'], {'dependencies': value})
                _, remaining = manifest_and_defect(workspace)
                if remaining:
                    raise DependencyFailure('npm produced no valid matching lockfile: ' + str(remaining), 'UNKNOWN')
                if json.loads((frontend / 'package.json').read_text()) != manifest:
                    raise DependencyFailure('Manifest changed during lock resolution', 'INTEGRITY_FAILURE')
                target = frontend / ('npm-shrinkwrap.json' if (frontend / 'npm-shrinkwrap.json').exists() else 'package-lock.json')
                target.write_bytes((workspace / 'package-lock.json').read_bytes())
        else:
            resolution_note = 'Controlled lock resolution unavailable for workspaces, overrides, custom package managers or non-registry dependencies'
    log = output / 'npm-ci.json'
    receipt = command(['npm', 'ci', '--no-audit', '--no-fund'], frontend, log)
    if receipt['ok']:
        return receipt
    _, defect = manifest_and_defect(frontend)
    text = receipt['stdout'] + '\n' + receipt['stderr']
    customer = defect and re.search(r'\b(?:EUSAGE|EJSONPARSE|EINVALIDPACKAGENAME|EINVALIDTAGNAME)\b', text)
    if not environment_failure(receipt) and customer:
        message = f'{defect}; npm ci failed; see {log}'
        if resolve_lockfile:
            message += '; ' + resolution_note
        raise SourceFailure(message, {'dependencies': {'ok': False, 'error': message,
                            'command': receipt['command'], 'cwd': str(frontend), 'evidence': str(log),
                            'diagnostics': text, 'lockfileResolution': resolution_note}})
    if environment_failure(receipt):
        raise DependencyFailure(f'npm ci failed; see {log}', 'ENVIRONMENT_FAILURE')
    value = command_failure(receipt['command'], frontend, log, receipt)
    raise SourceFailure(value['error'], {'dependencies': value})
