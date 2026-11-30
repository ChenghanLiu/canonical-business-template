"""Procedural runner. Durable files are outputs, never a workflow state engine."""
import argparse
import hashlib
from copy import deepcopy
import json
from pathlib import Path
import shutil
import sys
import time

if sys.version_info < (3, 11):
    raise SystemExit('FAIL: Factory V2 requires Python 3.11+. Run this command with python3.11, not an older system python3.')

from .agents import DisconnectedAgent
from .checklist import extract_checklist, check_coverage, check_test_integrity
from .process import checked, command, write_json
from .runtime import ComposeRuntime, SourceFailure
from .smoke import PlaywrightSmoke
from .operations import explicit_operations
from .architecture import inspect_architecture
from .ui_floor import check_ui_floor
from .reporting import finding, persist_finding, finalize
from .recoverability import RecoveryStop, command_failure, decision

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = ('.git', 'node_modules', 'target', 'dist', '__pycache__', 'test-results')


def copy_starter(destination, starter=ROOT / 'starter'):
    """Copy starter or explicit customer source without dependencies/build output."""
    destination = Path(destination).resolve()
    starter = Path(starter).resolve()
    if not starter.is_dir():
        raise ValueError(f'Source directory does not exist: {starter}')
    if destination == starter or starter in destination.parents:
        raise ValueError('Destination must be outside input source')
    if any(p.is_symlink() for p in starter.rglob('*') if not any(part in EXCLUDED for part in p.relative_to(starter).parts)):
        raise ValueError('Input source must not contain source symlinks')
    shutil.copytree(starter, destination, ignore=shutil.ignore_patterns(*EXCLUDED))
    return destination


def preflight(output):
    """Cheap mandatory local checks; never starts a runtime or calls a model."""
    executables = {name: shutil.which(name) for name in ('docker', 'node', 'npm', 'java', 'mvn')}
    write_json(output / 'executables.json', executables)
    if not executables['docker']:
        raise RuntimeError('Docker daemon unavailable: docker executable not found')
    missing = [name for name, path in executables.items() if not path]
    if missing:
        raise RuntimeError('Missing required local executable: ' + ', '.join(missing))
    try:
        checked(['docker', 'info', '--format', '{{.ServerVersion}}'], ROOT, output / 'docker-info.json', timeout=10)
    except (OSError, RuntimeError) as exc:
        raise RuntimeError(f'Docker daemon unavailable; start Docker Desktop. See {output / "docker-info.json"}: {exc}') from exc
    try:
        checked(['docker', 'compose', 'version'], ROOT, output / 'docker-compose.json', timeout=10)
    except (OSError, RuntimeError) as exc:
        raise RuntimeError(f'Docker Compose unavailable; see {output / "docker-compose.json"}: {exc}') from exc
    from .browser_toolchain import ready
    ready(output / 'browser-toolchain.json', launch=True)


class LocalEngineering:
    def dependencies(self, source, output, *, resolve_lockfile=False):
        from .dependencies import prepare
        return prepare(source, output, resolve_lockfile=resolve_lockfile)

    def build(self, source, output):
        backend = self.compile(['mvn', '-B', 'clean', 'package'], source / 'backend', output / 'maven.json', 'backend')
        shutil.rmtree(source / 'frontend/dist', ignore_errors=True)
        frontend = self.compile(['npm', 'run', 'build'], source / 'frontend', output / 'frontend.json', 'frontend')
        if not (source / 'frontend/dist/index.html').is_file():
            raise RuntimeError('Frontend build produced no dist/index.html')
        return {'backend': backend['ok'], 'frontend': frontend['ok']}

    def build_frontend(self, source, output):
        shutil.rmtree(source / 'frontend/dist', ignore_errors=True)
        receipt = self.compile(['npm', 'run', 'build'], source / 'frontend', output / 'frontend.json', 'frontend')
        if not (source / 'frontend/dist/index.html').is_file():
            raise RuntimeError('Frontend build produced no dist/index.html')
        return receipt

    def compile(self, argv, cwd, log, layer):
        started = time.time_ns()
        try:
            receipt = command(argv, cwd, log)
        except OSError as exc:
            raise RecoveryStop(f'Required build tool unavailable: {exc}', 'ENVIRONMENT_FAILURE', 'UNSAFE') from exc
        if not receipt['ok']:
            message = f'{layer} build failed; see {log}'
            value = command_failure(argv, cwd, log, receipt, started=started)
            value['error'] = message
            raise SourceFailure(message, {'build': value})
        return receipt


def run(requirements_path, output, builder=None, *, existing_source=None, fixer=None, repair_limit=2,
        engineering=None, runtime_factory=ComposeRuntime, smoke_factory=PlaywrightSmoke,
        finisher=None, media_requests=None, screenshot_guided_ui=None, reference_directory=None):
    if getattr(builder, 'reference_directory', None) is not None and (screenshot_guided_ui is not None or finisher is not None):
        raise ValueError('Visual-First Builder cannot also run a presentation provider stage')
    if screenshot_guided_ui is not None and finisher is not None:
        raise ValueError('Screenshot-Guided UI and Product Finisher are mutually exclusive')
    if (screenshot_guided_ui is None) != (reference_directory is None):
        raise ValueError('Screenshot-Guided UI requires an explicit reference directory and agent')
    if screenshot_guided_ui is not None and existing_source is None:
        raise ValueError('Screenshot-Guided UI is existing-source maintenance only')
    if repair_limit not in (0, 1, 2):
        raise ValueError('Repair budget must be between zero and two')
    if existing_source is None and builder is None:
        raise ValueError('Supply a Builder or an explicit existing_source directory')
    output = Path(output).resolve()
    original = Path(existing_source).expanduser().resolve() if existing_source is not None else ROOT / 'starter'
    if not original.is_dir():
        raise ValueError(f'Source directory does not exist: {original}')
    if output == original or original in output.parents:
        raise ValueError('Run output must be outside input source')
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    timings = {name + 'Seconds': 0.0 for name in ('checklist', 'builder', 'build', 'runtimeStartup', 'apiSmoke', 'browserSmoke', 'repair', 'finalSmoke')}
    result = {'status': 'FAIL', 'provider': [], 'build': {}, 'apiSmoke': None, 'browserSmoke': None,
              'repairRounds': 0, 'output': str(output / 'source'), 'timing': timings, 'runtimeStarts': 0}
    runtime = None
    active_repair = []
    stage, category, completed, pending = 'requirements', 'UNKNOWN', False, []
    engineering = engineering or LocalEngineering()

    def architecture(folder, config=None):
        nonlocal stage, category
        stage, category = 'architecture', 'INSUFFICIENT_EVIDENCE'
        value = result['architecture'] = inspect_architecture(source, requirements, config)
        path = folder / 'architecture.json'
        write_json(path, value)
        failures = value['status'] == 'FAIL' or any(c['status'] == 'FAIL' for c in value['checks'])
        gaps = [c for c in value['checks'] if c['status'] == 'NOT VERIFIED']
        # These static evidence gaps do not replace runtime persistence acceptance.
        relational_gaps = {'relational.domain-storage', 'relational.relationships'}
        nonblocking_gaps = relational_gaps | {'unsupported-or-ambiguous-assertion'}
        relational_unknown = any(c['check'] in relational_gaps for c in gaps)
        blocked = not value['ok'] or value.get('blocking') is True or (value['status'] == 'NOT VERIFIED' and (
            not gaps or any(c['check'] not in nonblocking_gaps or c.get('blocking') is True for c in gaps)))
        if not failures and (gaps or blocked):
            row = finding(result, output, stage, value['status'],
                          'CUSTOMER_CODE_DEFECT' if failures else ('INSUFFICIENT_EVIDENCE' if blocked or relational_unknown else 'UNSUPPORTED_ASSERTION'),
                          'Architecture fidelity failed' if failures else ('Mandatory architecture evidence is incomplete' if blocked else
                              'Relational architecture evidence remains NOT VERIFIED; safe functional verification continues' if relational_unknown else
                              'Unsupported architecture assertions remain NOT VERIFIED'),
                          blocking=failures or blocked, continued=not failures and not blocked,
                          fixer_eligible=failures, source_evidence=path, details=failures and value['checks'] or gaps)
            if blocked and not failures:
                pending.append(row)
                raise RuntimeError(row['reason'] + '; see ' + str(path))
        if failures:
            message = 'Architecture fidelity failed; see ' + str(path)
            raise SourceFailure(message, {'architecture': dict(value, error=message, evidence=str(path))})

    def observe(values, folder):
        nonlocal pending, stage, category
        pending = []
        for layer, value in values.items():
            if value['ok']:
                continue
            known_source = layer in ('architecture', 'uiFloor', 'startup', 'dependencies')
            stage, category = layer, value.get('failureCategory', 'CUSTOMER_CODE_DEFECT' if known_source else 'UNKNOWN')
            path = value.get('evidence')
            gate = decision(source, output, layer, value, repair_limit - result['repairRounds'])
            row = finding(result, output, layer, value.get('status', 'FAIL'),
                          value.get('failureCategory', 'CUSTOMER_CODE_DEFECT' if known_source else 'UNKNOWN'),
                          value.get('error') or f'{layer} {"smoke" if layer in ("api", "browser") else "acceptance"} failed; assertion ownership not independently established',
                          blocking=True, fixer_eligible=gate['fixerEligible'],
                          source_evidence=Path(path) if path else (folder / 'completeness.json' if layer == 'completeness'
                                                                 else folder / layer / 'summary.json'),
                          details={**{k: value[k] for k in ('failedTitles', 'errors', 'missing', 'diagnostics') if k in value},
                                   'testFailures': [{k: t[k] for k in ('title', 'errors', 'executed') if k in t}
                                                    for t in value.get('tests', []) if t.get('status') == 'FAIL']})
            row.update(executionTrust=gate['executionTrust'], repairMode=gate['repairMode'])
            persist_finding(row)
            pending.append(row)
        return values

    def timed(key, fn):
        tick = time.monotonic()
        try:
            return fn()
        finally:
            timings[key] += round(time.monotonic() - tick, 3)

    try:
        requirements = Path(requirements_path).read_text()
        if not requirements.strip():
            raise ValueError('Requirements are empty')
        (output / 'requirements.md').write_text(requirements)
        checklist = timed('checklistSeconds', lambda: extract_checklist(requirements))
        write_json(output / 'checklist.json', checklist)
        write_json(output / 'operations.json', explicit_operations(checklist, requirements))
        stage, category = 'preflight', 'ENVIRONMENT_FAILURE'
        preflight(output / 'preflight')
        stage, category = 'source-import', 'INTEGRITY_FAILURE'
        source = copy_starter(output / 'source', original)
        if existing_source is None:
            (output / 'builder').mkdir()
            stage, category = 'builder', 'PROVIDER_FAILURE'
            timed('builderSeconds', lambda: builder.build(source, deepcopy(checklist), requirements, output / 'builder'))
        else:
            from .codex_agents import customer_workspace
            customer_workspace(source)
        smoke, suites = None, {}
        def oracle_identity():
            return {str(p.relative_to(source)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for root in (source / 'frontend/smoke', source / 'smoke')
                    for p in root.rglob('*') if p.is_file() and not any(part in EXCLUDED for part in p.relative_to(root).parts)}
        undiscovered_oracles = oracle_identity()
        batch, endpoints = {}, []
        def build_and_ready(folder, *, prepare_dependencies=False, resolve_lockfile=False):
            nonlocal runtime, batch, endpoints, stage, category, smoke, suites
            batch = {}
            try:
                result['build'] = {}
                if prepare_dependencies:
                    stage, category = 'dependencies', 'ENVIRONMENT_FAILURE'
                    options = {'resolve_lockfile': True} if resolve_lockfile else {}
                    timed('buildSeconds', lambda: engineering.dependencies(source, folder / 'build', **options))
                if smoke is None:
                    stage, category = 'test-integrity', 'INTEGRITY_FAILURE'
                    if oracle_identity() != undiscovered_oracles:
                        raise ValueError('Undiscovered acceptance sources changed during dependency repair')
                    stage, category = 'test-discovery', 'UNKNOWN'
                    smoke = smoke_factory(source)
                    suites = smoke.discover(folder / 'smoke-discovery')
                    result['coverage'] = check_coverage(checklist, suites)
                    if existing_source is None and getattr(builder, 'references', None):
                        builder.validate_mapping(source, suites, output / 'builder')
                elif prepare_dependencies:
                    stage, category = 'test-integrity', 'INTEGRITY_FAILURE'
                    fresh = smoke.discover(folder / 'smoke-discovery')
                    result['coverage'] = check_test_integrity(checklist, suites, fresh)
                    suites = fresh
                    if existing_source is None and getattr(builder, 'references', None):
                        builder.validate_mapping(source, suites, folder)
                architecture(folder)
                stage, category = 'uiFloor', 'UNKNOWN'
                try:
                    check_ui_floor(source)
                except ValueError as exc:
                    # Only known customer UI diagnostics enter the existing repair loop.
                    # Malformed inputs/tooling errors still fail closed.
                    if not str(exc).startswith('UI floor regression:\n'):
                        raise
                    value = {'ok': False, 'error': str(exc), 'evidence': str(folder / 'ui-floor.json')}
                    write_json(folder / 'ui-floor.json', value)
                    raise SourceFailure(str(exc), {'uiFloor': value}) from exc
                stage, category = 'build', 'UNKNOWN'
                result['build'] = timed('buildSeconds', lambda: engineering.build(source, folder / 'build'))
                stage, category = 'runtime', 'ENVIRONMENT_FAILURE'
                if runtime is None:
                    runtime = runtime_factory(source, output / 'runtime')
                    timed('runtimeStartupSeconds', runtime.start)
                else:
                    timed('runtimeStartupSeconds', runtime.rebuild)
                if getattr(runtime, 'compose', None) is not None:
                    architecture(folder, json.loads(runtime.compose.read_text()))
                stage, category = 'runtime-reset', 'ENVIRONMENT_FAILURE'
                runtime.reset()
                endpoints = runtime.endpoints()
            except SourceFailure as exc:
                return exc.failures
            return None

        def suite_pass(folder, selected):
            nonlocal stage, category
            values = {}
            for layer, tests in selected.items():
                if tests:
                    stage, category = layer, 'UNKNOWN'
                    values[layer] = timed(layer + 'SmokeSeconds', lambda: smoke.run(layer, tests, runtime.urls, folder / layer))
                    result[layer + 'Smoke'] = values[layer]
                    by_title = batch.setdefault(layer, {})
                    by_title.update({test['title']: test for test in values[layer].get('tests', [])})
            # Whole-batch checks are deferred until targeted + remaining smoke finishes.
            if all({t['title'] for t in suites[layer]} <= set(batch.get(layer, {})) for layer in suites):
                reports = {layer: {'tests': list(batch[layer].values())} for layer in suites}
                stage, category = 'completeness', 'UNKNOWN'
                values['completeness'] = result['completeness'] = smoke.complete(
                    checklist, requirements, endpoints, reports, runtime.urls, folder)
                safety = values['completeness'].get('safety', {})
                if safety.get('status') == 'NOT VERIFIED':
                    missing = any(c.get('required') and c.get('status') == 'NOT VERIFIED' for c in safety.get('checks', []))
                    row = finding(result, output, 'security', 'NOT VERIFIED', 'INSUFFICIENT_EVIDENCE',
                                  safety.get('limitation', 'Security evidence incomplete'), blocking=missing, continued=not missing,
                                  source_evidence=folder / 'completeness.json', details=safety.get('checks', []))
                    if missing or safety.get('ok') is False:
                        pending.append(row)
                        stage, category = 'security', 'INSUFFICIENT_EVIDENCE'
                        raise RuntimeError('Mandatory security evidence incomplete; not eligible for customer repair')
            return values

        observed = observe(build_and_ready(output, prepare_dependencies=True) or suite_pass(output / 'smoke', suites), output / 'smoke')
        for number in range(1, repair_limit + 1):
            if all(v['ok'] for v in observed.values()) or fixer is None or any(not r['fixerEligible'] for r in pending):
                break
            dependency_failed = 'dependencies' in observed
            source_failed = dependency_failed or any(layer in observed for layer in ('build', 'startup', 'architecture', 'uiFloor'))
            selected = suites if source_failed or 'completeness' in observed and not observed['completeness']['ok'] else {
                layer: [t for t in suites[layer] if t['title'] in value['failedTitles']]
                for layer, value in observed.items() if layer in suites and not value['ok']}
            if not dependency_failed and not any(selected.values()):
                raise RuntimeError('Failure has no runnable failed tests; inspect test tooling')
            folder = output / f'repair-{number}'
            folder.mkdir()
            write_json(folder / 'failures.json', observed)
            if runtime is not None and not source_failed:
                runtime.capture_logs(folder / 'runtime-logs.json')
            result['repairRounds'] = number
            active_repair = list(pending)
            fixer_input = deepcopy(observed)
            for value in fixer_input.values():
                if not value['ok']:
                    value['recoveryContext'] = {'mode': 'repair', 'round': number,
                        'remainingRoundsAfterInvocation': repair_limit - number,
                        'previousAttempts': [{'round': r.get('fixerRound'), 'stage': r['stage'],
                                              'result': r.get('revalidationResult')} for r in result.get('findings', [])
                                             if r.get('fixerInvoked')]}
            for row in pending:
                row.update(fixerInvoked=True, executionContinued=True, fixerRound=number,
                           repairResult='IN_PROGRESS', continuationReason=f'Existing Functional Fixer round {number}; rebuild/revalidation required')
                persist_finding(row)
            stage, category = 'fixer', 'PROVIDER_FAILURE'
            timed('repairSeconds', lambda: fixer.fix(source, deepcopy(checklist), requirements, fixer_input, folder))
            for row in active_repair:
                row['repairResult'] = 'COMPLETED'
                persist_finding(row)
            stage, category = 'test-integrity', 'INTEGRITY_FAILURE'
            if smoke is None and oracle_identity() != undiscovered_oracles:
                raise ValueError('Undiscovered acceptance sources changed during dependency repair')
            selected = suites if source_failed or 'completeness' in observed and not observed['completeness']['ok'] else {
                layer: [t for t in suites[layer] if t['title'] in value['failedTitles']]
                for layer, value in observed.items() if layer in suites and not value['ok']}
            failures = build_and_ready(folder, prepare_dependencies=True, resolve_lockfile=dependency_failed)
            if source_failed:
                selected = suites
            observed = observe(failures or suite_pass(folder / 'targeted', selected), folder / 'targeted')
            if all(v['ok'] for v in observed.values()):
                # Confirm the repair first, then expose other failures while budget remains.
                remaining = {layer: [t for t in tests if t['title'] not in
                                     {s['title'] for s in selected.get(layer, [])}]
                             for layer, tests in suites.items()}
                if any(remaining.values()):
                    observed = observe(suite_pass(folder / 'remaining', remaining), folder / 'remaining')
            for row in active_repair:
                row['revalidationResult'] = 'PASS' if all(v['ok'] for v in observed.values()) else 'FAIL'
                persist_finding(row)
            active_repair = []
        if all(v['ok'] for v in observed.values()):
            tick = time.monotonic()
            stage, category = 'test-integrity', 'INTEGRITY_FAILURE'
            fresh = smoke.discover(output / 'final-discovery')
            result['coverage'] = check_test_integrity(checklist, suites, fresh)
            suites = fresh
            if existing_source is None and getattr(builder, 'references', None):
                builder.validate_mapping(source, suites, output / 'final-discovery')
            stage, category = 'runtime-reset', 'ENVIRONMENT_FAILURE'
            runtime.reset()
            batch = {}
            if finisher is not None:
                smoke.product_capture = True
            observed = observe(suite_pass(output / 'final-smoke', suites), output / 'final-smoke')
            timings['finalSmokeSeconds'] = round(time.monotonic() - tick, 3)
        if set(observed) == {'api', 'browser', 'completeness'} and all(v['ok'] for v in observed.values()):
            result['status'] = 'PASS'
        if observed.get('completeness', {}).get('ok') is False and all(observed.get(layer, {}).get('ok') for layer in suites):
            result['error'] = 'Functional completeness failed; see completeness.json and result.completeness'
        for layer in ('build', 'startup', 'architecture', 'uiFloor', 'dependencies'):
            if layer in observed:
                result['error'] = observed[layer]['error']
        if finisher is not None and result['status'] == 'PASS':
            stage, category = 'productFinisher', 'UNKNOWN'
            from .finishing import finish_product
            result['functionalStatus'] = 'PASS'
            result['provider'] = [item for agent in (builder if existing_source is None else None, fixer)
                                  if agent is not None for item in getattr(agent, 'usage', [])]
            timings['productFinisherSeconds'] = 0.0
            result['productFinisher'] = timed('productFinisherSeconds', lambda: finish_product(
                source, checklist, requirements, deepcopy(result), suites, endpoints, runtime, smoke,
                engineering, finisher, output / 'product-finisher', media_requests=media_requests))
            if result['productFinisher']['status'] != 'PASS':
                result['status'] = 'FAIL'
                result['error'] = result['productFinisher'].get('error', 'Product Finisher failed')
        if screenshot_guided_ui is not None and result['status'] == 'PASS':
            stage, category = 'screenshotGuidedUI', 'UNKNOWN'
            from .screenshot_guided import adapt_ui
            result['functionalStatus'] = 'PASS'
            result['runtimeStarts'] = runtime.starts
            runtime.stop()
            runtime = None
            timings['screenshotGuidedUISeconds'] = 0.0
            result['screenshotGuidedUI'] = timed('screenshotGuidedUISeconds', lambda: adapt_ui(
                source, checklist, requirements, deepcopy(result), suites, endpoints, engineering,
                screenshot_guided_ui, reference_directory, output / 'screenshot-guided-ui',
                runtime_factory=runtime_factory, smoke_factory=smoke_factory))
            presentation = result['screenshotGuidedUI']
            result['runtimeStarts'] += presentation['runtimeStarts']
            if presentation['status'] != 'PASS':
                result['status'] = 'FAIL'
                result['error'] = presentation.get('error', 'Screenshot-Guided UI failed')
        if result['status'] == 'FAIL' and not pending and result.get('error'):
            pending.append(finding(result, output, stage, 'FAIL', category, result['error'], blocking=True))
        result.setdefault('functionalStatus', 'PASS' if result['status'] == 'PASS' else
                          ('FAIL' if result.get('apiSmoke') or result.get('browserSmoke') else 'NOT VERIFIED'))
        completed = True
    except KeyboardInterrupt:
        result['status'] = 'FAIL'
        result['interrupted'] = True
        result['error'] = 'Interrupted by operator (Ctrl-C)'
        pending.append(finding(result, output, str(stage), 'FAIL', 'UNKNOWN', result['error'], blocking=True))
    except Exception as exc:
        result['status'] = 'FAIL'
        result['error'] = f'{type(exc).__name__}: {exc}'
        row = finding(result, output, str(stage), 'FAIL', getattr(exc, 'category', category), result['error'], blocking=True,
                      source_evidence=Path(exc.evidence) if getattr(exc, 'evidence', None) else None)
        trust = getattr(exc, 'executionTrust', 'UNSAFE' if row['category'] in ('ENVIRONMENT_FAILURE', 'INTEGRITY_FAILURE', 'PROVIDER_FAILURE') else 'INSUFFICIENT')
        row.update(executionTrust=trust,
                   repairMode='diagnostic-unavailable' if trust != 'UNSAFE' and str(stage) in ('build', 'dependencies', 'api', 'browser', 'completeness') else 'stop')
        persist_finding(row)
        pending.append(row)
    finally:
        for row in active_repair:
            if row.get('repairResult') == 'IN_PROGRESS':
                row['repairResult'] = 'FAILED'
            else:
                row['revalidationResult'] = 'STOPPED'
            persist_finding(row)
        if runtime is not None:
            result['runtimeStarts'] = runtime.starts
            try:
                runtime.stop()
            except Exception as exc:
                result['status'] = 'FAIL'
                result['cleanupError'] = str(exc)
                completed = False
                pending.append(finding(result, output, 'cleanup', 'FAIL', 'ENVIRONMENT_FAILURE', str(exc), blocking=True))
        agents = (builder if existing_source is None else None, fixer, finisher, screenshot_guided_ui)
        result['provider'] = [item for agent in agents if agent is not None for item in getattr(agent, 'usage', [])]
        result['durationSeconds'] = timings['totalSeconds'] = round(time.monotonic() - started, 3)
        for row in pending:
            if not row['fixerInvoked']:
                row['continuationReason'] = 'Stopped: ' + ('repair budget exhausted' if row.get('repairMode') == 'repair' and result['repairRounds'] >= repair_limit else 'no eligible/configured repair; evidence preserved')
                persist_finding(row)
        finalize(result, output, completed=completed, pending=pending)
        write_json(output / 'result.json', result)
    return result


def print_summary(result, output):
    print(result['status'])
    print(f'Run: {output}')
    print(f'Customer workspace: {output / "source"}')
    result_path = output / 'result.json'
    print(f'Result: {result_path}' + ('' if result_path.is_file() else ' (not written; run did not finalize)'))
    print(f'Duration: {result["durationSeconds"]:.3f}s | Repair rounds: {result.get("repairRounds", 0)}')
    if 'executionStatus' in result:
        print(' | '.join(f'{key}: {result[key]}' for key in ('executionStatus', 'functionalStatus', 'architectureStatus', 'securityStatus')))
    receipts = result.get('provider', [])
    models = ', '.join(sorted({row['model'] for row in receipts if row.get('model')})) or 'none'
    usage = [row['tokens'] for row in receipts if isinstance(row.get('tokens'), dict)]
    counts = []
    for field in ('input_tokens', 'output_tokens', 'cached_input_tokens'):
        reported = [value[field] for value in usage if type(value.get(field)) is int]
        counts.append(f'{field}={sum(reported) if reported else "unavailable"}')
    print(f'Provider: {len(receipts)} attempt(s), model(s): {models}; ' + ', '.join(counts))
    if len(usage) < len(receipts):
        print(f'Usage not reported for {len(receipts) - len(usage)} attempt(s); totals above are partial.')
    if result['status'] != 'PASS':
        failed = [name for name in ('api', 'browser') if result.get(name + 'Smoke') and not result[name + 'Smoke']['ok']]
        reason = result.get('finalReason') or result.get('error') or (', '.join(failed) + ' smoke failed' if failed else 'Pipeline did not complete')
        print('Reason: ' + ' '.join(reason.split())[:600])
    if result.get('cleanupError'):
        print('Cleanup error: ' + ' '.join(result['cleanupError'].split())[:600])


def main(argv=None):
    parser = argparse.ArgumentParser(description='Factory V2; --provider codex runs real Builder and Fixer')
    parser.add_argument('requirements', type=Path, help='Requirements file; relative paths use the current directory')
    parser.add_argument('--output', required=True, type=Path, help='Fresh run directory, e.g. runs/my-demo (must not exist)')
    parser.add_argument('--existing-source', type=Path,
                        help='Copy this explicit customer source and validate/repair it without Builder')
    parser.add_argument('--provider', choices=('disconnected', 'codex'), default='disconnected',
                        help='Use codex for the real pipeline; disconnected is a provider-free failure check')
    parser.add_argument('--codex-transport', choices=('auto', 'https'), default='auto',
                        help='Codex transport for all stages in this run (default: auto); https disables WebSockets')
    parser.add_argument('--finish-product', action='store_true',
                        help='Opt in to one frontend-only Product Finisher after FINAL FUNCTIONAL PASS')
    parser.add_argument('--product-media', type=Path,
                        help='Optional JSON array of explicitly selected real media URLs; no automatic search')
    parser.add_argument('--screenshot-guided-ui', action='store_true',
                        help='Existing-source maintenance only: one frontend adaptation after FINAL Functional PASS')
    parser.add_argument('--ui-references', type=Path,
                        help='Flat PNG/JPEG/WebP reference directory for initial Builder; maintenance requires --existing-source --screenshot-guided-ui')
    args = parser.parse_args(argv)
    if args.screenshot_guided_ui and args.finish_product:
        parser.error('--screenshot-guided-ui and --finish-product are mutually exclusive')
    if args.screenshot_guided_ui and args.ui_references is None:
        parser.error('--screenshot-guided-ui requires --ui-references')
    if args.screenshot_guided_ui and args.existing_source is None:
        parser.error('--screenshot-guided-ui is maintenance-only and requires --existing-source')
    if args.ui_references is not None and args.existing_source is not None and not args.screenshot_guided_ui:
        parser.error('Existing-source references require the explicit maintenance --screenshot-guided-ui stage')
    if args.ui_references is not None and args.provider != 'codex':
        parser.error('--ui-references requires --provider codex')
    if args.ui_references is not None and args.finish_product:
        parser.error('Reference-guided generation/maintenance cannot also run Product Finisher')
    if args.screenshot_guided_ui and args.provider != 'codex':
        parser.error('--screenshot-guided-ui requires --provider codex')
    if args.ui_references is not None:
        from .screenshot_guided import reference_paths
        try:
            reference_paths(args.ui_references)
        except (OSError, ValueError) as exc:
            parser.error(f'INVALID_REFERENCE_INPUT: {exc}')
    if args.finish_product and args.provider != 'codex':
        parser.error('--finish-product requires --provider codex')
    if args.product_media is not None and not args.finish_product:
        parser.error('--product-media requires --finish-product')
    try:
        requirements, output = args.requirements.expanduser().resolve(), args.output.expanduser().resolve()
        existing_source = args.existing_source.expanduser().resolve() if args.existing_source is not None else None
    except (OSError, RuntimeError) as exc:
        parser.error(f'FAIL: Cannot resolve input/output path: {exc}')
    if not requirements.is_file():
        parser.error(f'FAIL: Requirements file does not exist or is not a file: {requirements}')
    starter = (ROOT / 'starter').resolve()
    if output == starter or starter in output.parents:
        parser.error('FAIL: Run output must be outside factory-v2/starter')
    if output.exists():
        parser.error(f'FAIL: Run output already exists; choose a fresh directory: {output}')
    if existing_source is not None:
        if not existing_source.is_dir():
            parser.error(f'FAIL: Existing source directory does not exist: {existing_source}')
        if existing_source in output.parents:
            parser.error('FAIL: Run output must be outside input source')
    print(f'Factory V2 run: {output}', flush=True)
    started = time.monotonic()
    try:
        if args.provider == 'codex':
            from .codex_agents import CodexBuilder, CodexFixer
            from .provider import CodexProvider, resolve_executable
            provider = CodexProvider(transport=args.codex_transport)
            resolve_executable(provider.executable)
            builder = CodexBuilder(provider, reference_directory=args.ui_references) if existing_source is None else None
            finishing = {}
            if args.screenshot_guided_ui:
                from .screenshot_guided import ScreenshotGuidedUI
                finishing = {'screenshot_guided_ui': ScreenshotGuidedUI(provider),
                             'reference_directory': args.ui_references.expanduser().absolute()}
            if args.finish_product:
                from .codex_agents import CodexProductFinisher
                import json
                finishing = {'finisher': CodexProductFinisher(provider)}
                if args.product_media is not None:
                    finishing['media_requests'] = json.loads(args.product_media.expanduser().read_text())
            result = run(requirements, output, builder, existing_source=existing_source,
                         fixer=CodexFixer(provider), **finishing)
        else:
            result = run(requirements, output, DisconnectedAgent() if existing_source is None else None,
                         existing_source=existing_source)
    except (Exception, KeyboardInterrupt) as exc:
        # Errors before run creation or during finalization must not print a stale PASS.
        result = {'status': 'FAIL', 'durationSeconds': time.monotonic() - started,
                  'interrupted': isinstance(exc, KeyboardInterrupt),
                  'error': ('Interrupted outside the pipeline body; cleanup may be incomplete' if isinstance(exc, KeyboardInterrupt)
                            else f'{type(exc).__name__}: {exc}')}
    print_summary(result, output)
    return 130 if result.get('interrupted') else (0 if result['status'] == 'PASS' or
            result['status'] == 'PARTIAL' and result.get('executionStatus') == 'COMPLETED' else 1)


if __name__ == '__main__':
    raise SystemExit(main())
