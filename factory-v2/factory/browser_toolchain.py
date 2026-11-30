"""One Factory-owned Playwright, shared cache, and isolated copies of smoke files."""
import os
from pathlib import Path
import re
import shutil
import sys

from .process import command
from .recoverability import RecoveryStop

ROOT = Path(__file__).resolve().parents[1]
TOOLCHAIN = ROOT / 'starter/frontend'
CLI = TOOLCHAIN / 'node_modules/playwright/cli.js'


def environment():
    configured = os.environ.get('PLAYWRIGHT_BROWSERS_PATH')
    if configured:
        cache = Path(configured).expanduser()
        if not cache.is_absolute():
            raise RecoveryStop('Factory browser cache must be absolute (not 0 or customer-local)', 'ENVIRONMENT_FAILURE', 'UNSAFE')
    elif sys.platform == 'darwin':
        cache = Path.home() / 'Library/Caches/ms-playwright'
    elif sys.platform == 'win32':
        cache = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData/Local')) / 'ms-playwright'
    else:
        cache = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache')) / 'ms-playwright'
    return {'PLAYWRIGHT_BROWSERS_PATH': str(cache), 'NODE_PATH': '', 'NODE_OPTIONS': '',
            'PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD': '1'}


def ready(receipt, *, launch=False, config=None):
    args = ['node', ROOT / 'tools/check_browser_toolchain.mjs']
    if launch:
        args.append('--launch')
    if config is not None:
        args.append('--from=' + str(config))
    try:
        result = command(args, ROOT, receipt, timeout=12, env=environment())
    except OSError as exc:
        raise RecoveryStop(f'Factory browser infrastructure unavailable: {exc}', 'ENVIRONMENT_FAILURE', 'UNSAFE') from exc
    if not result['ok']:
        exc = RecoveryStop(f'Factory browser readiness failed; see {receipt}. Prepare the pinned starter dependencies and Chromium once; no automatic download.',
                           'ENVIRONMENT_FAILURE', 'UNSAFE')
        exc.evidence = str(receipt)
        raise exc
    return result


def stage(frontend, output):
    """Keep relative smoke imports together; no customer package ancestry or links."""
    source = Path(frontend) / 'smoke'
    target = Path(output).resolve() / '.runner'
    cache = Path(environment()['PLAYWRIGHT_BROWSERS_PATH']).resolve()
    for root in (Path(frontend).resolve().parent, Path(output).resolve()):
        if cache == root or root in cache.parents:
            raise RecoveryStop('Factory browser cache must be outside customer and invocation workspaces', 'ENVIRONMENT_FAILURE', 'UNSAFE')
    if source.is_symlink():
        raise RecoveryStop('Smoke directory must not be a symlink', 'INTEGRITY_FAILURE', 'UNSAFE')
    target.mkdir(parents=True, exist_ok=False)
    for p in source.rglob('*'):
        if p.is_symlink() or p.name in ('node_modules', 'package.json', 'package-lock.json'):
            raise RecoveryStop('Smoke files must not supply package resolution boundaries or symlinks', 'INTEGRITY_FAILURE', 'UNSAFE')
    shutil.copytree(source, target / 'smoke')
    shutil.copyfile(ROOT / 'tools/owned_playwright_config.mjs', target / 'playwright.config.mjs')
    # Node resolves config, test and helper imports through this one owned ancestry.
    (target / 'node_modules').symlink_to(TOOLCHAIN / 'node_modules', target_is_directory=True)
    return target


def check_configuration_errors(report, receipt):
    if any('FACTORY_BROWSER_CONFIGURATION:' in str(e) for e in report.get('errors', [])):
        exc = RecoveryStop(f'Browser configuration bypasses the Factory toolchain; see {receipt}', 'INTEGRITY_FAILURE', 'UNSAFE')
        exc.evidence = str(receipt)
        raise exc


def check_launch_errors(report, receipt):
    from .smoke import specs
    errors = [str(e.get('message', e)) for e in report.get('errors', [])]
    for spec in specs(report):
        errors += [str(e.get('message', e)) for test in spec.get('tests', [])
                   for result in test.get('results', []) for e in result.get('errors', [])]
    text = '\n'.join(errors)
    if re.search(r'browserType\.launch(?:PersistentContext)?:', text):
        known = re.search(r"Executable doesn't exist|Host system is missing dependencies|error while loading shared libraries|Failed to launch|spawn .*ENOENT", text, re.I)
        exc = RecoveryStop(f'Browser launch failed before page acceptance; see {receipt}',
                           'ENVIRONMENT_FAILURE' if known else 'UNKNOWN', 'UNSAFE' if known else 'INSUFFICIENT')
        exc.evidence = str(receipt)
        raise exc
