"""Runs ordinary Playwright Test API/browser suites and checks real results."""
import json
from pathlib import Path
import re
from .process import command, write_json
from .operations import explicit_operations
from .completeness import read_expectations, assess
from .safety import declarations, preserve, assess_safety
from .browser_toolchain import CLI, environment, ready, stage, check_launch_errors, check_configuration_errors
from .evidence import normalize


def specs(report):
    def walk(suite):
        yield from suite.get('specs', [])
        for child in suite.get('suites', []):
            yield from walk(child)
    for suite in report.get('suites', []):
        yield from walk(suite)


def summarize(report, expected, execution, evidence_root=None):
    rows = []
    for spec in specs(report):
        runs = [r for t in spec.get('tests', []) for r in t.get('results', [])]
        passed = bool(runs) and all(r.get('status') == 'passed' for r in runs)
        rows.append({'title': spec['title'], 'file': spec.get('file'),
                     'requirementIds': re.findall(r'(?<!\S)@(REQ-[A-Z0-9-]+)(?=\s|$)', spec['title']),
                     'status': 'PASS' if passed else 'FAIL', 'executed': bool(runs) and any(r.get('status') != 'skipped' for r in runs),
                     'errors': [e.get('message', str(e)) for r in runs for e in r.get('errors', [])],
                     'errorPreviews': [e.get('message', str(e))[:1600] for r in runs for e in r.get('errors', [])],
                     'attachments': [normalize(a, evidence_root) for r in runs for a in r.get('attachments', [])]})
    wanted = {x['title'] for x in expected}
    observed = {x['title'] for x in rows}
    missing = sorted(wanted - observed)
    unexpected = sorted(observed - wanted)
    ok = bool(wanted) and execution['ok'] and not report.get('errors') and not missing and not unexpected
    ok = ok and len(rows) == len(observed) and all(row['status'] == 'PASS' for row in rows)
    return {'ok': ok, 'tests': rows, 'missing': missing, 'unexpected': unexpected,
            'errors': report.get('errors', []), 'failedTitles': [r['title'] for r in rows if r['status'] != 'PASS'] + missing}


class PlaywrightSmoke:
    def __init__(self, source):
        self.cwd = Path(source) / 'frontend'
        self.cli = CLI
        try:
            self.expectations = read_expectations(self.cwd / 'smoke/expectations.json')
        except (OSError, ValueError):
            self.expectations = None  # Concrete file error reported through the normal Fixer input.
        try:
            self.safety_baseline = declarations(self.cwd / 'smoke/safety-checks.json')
        except (OSError, ValueError):
            self.safety_baseline = None

    def complete(self, checklist, requirements, endpoints, reports, urls, output):
        try:
            expected = read_expectations(self.cwd / 'smoke/expectations.json')
            if self.expectations is not None and any(set(old) - set(expected[key]) for key, old in self.expectations.items()):
                raise ValueError('Previously declared workflow/role expectations removed')
            self.expectations = expected
            result = assess(explicit_operations(checklist, requirements), endpoints, expected, reports, urls)
        except (OSError, ValueError) as exc:
            result = {'ok': False, 'error': str(exc), 'file': str(self.cwd / 'smoke/expectations.json')}
        try:
            current = declarations(self.cwd / 'smoke/safety-checks.json')
            preserve(self.safety_baseline, current)
            self.safety_baseline = current
            result['safety'] = assess_safety(current, checklist, endpoints, reports, urls)
        except (OSError, ValueError) as exc:
            result['safety'] = {'ok': False, 'status': 'FAIL', 'error': str(exc)}
        result['ok'] = result['ok'] and result['safety']['ok']
        write_json(output / 'completeness.json', result)
        return result

    def args(self, layer):
        return ['node', self.cli, 'test', '--config=playwright.config.mjs', '--project=' + layer]

    def discover(self, output):
        output = Path(output).resolve()
        staged = stage(self.cwd, output)
        ready(output / 'browser-toolchain.json', config=staged / 'smoke/playwright.config.mjs')
        result = {}
        for layer in ('api', 'browser'):
            execution = command(self.args(layer) + ['--list', '--reporter=json'], staged, output / (layer + '-list-command.json'), env=environment())
            try:
                report = json.loads(execution['stdout'])
            except ValueError:
                if 'FACTORY_BROWSER_CONFIGURATION:' in execution['stderr']:
                    from .recoverability import RecoveryStop
                    raise RecoveryStop('Smoke configuration must use the Factory browser; see ' + str(output), 'INTEGRITY_FAILURE', 'UNSAFE')
                raise RuntimeError('Smoke discovery failed: ' + str(output))
            check_configuration_errors(report, output / (layer + '-list-command.json'))
            if not execution['ok']:
                raise RuntimeError('Smoke discovery failed: ' + str(output))
            if report.get('errors'):
                raise RuntimeError('Smoke discovery errors: ' + str(report['errors']))
            result[layer] = [{'title': s['title'], 'file': s.get('file')} for s in specs(report)]
        return result

    def run(self, layer, expected, urls, output):
        output = Path(output).resolve()
        output.mkdir(parents=True, exist_ok=False)
        staged = stage(self.cwd, output)
        ready(output / 'browser-toolchain.json', launch=layer == 'browser', config=staged / 'smoke/playwright.config.mjs')
        report_path = output / 'playwright.json'
        grep = '|'.join(re.escape(x['title']) + '$' for x in expected)
        if not expected:
            raise RuntimeError('Refusing an empty smoke selection')
        execution = command(self.args(layer) + ['--grep', grep], staged, output / 'command.json', timeout=300,
                            env={**environment(), 'BACKEND_URL': urls['backend'], 'FRONTEND_URL': urls['frontend'],
                                 'SMOKE_REPORT': str(report_path), 'SMOKE_OUTPUT': str(output / 'artifacts'),
                                 'PRODUCT_SCREENSHOTS': '1' if layer == 'browser' and getattr(self, 'product_capture', False) else '',
                                 'PRODUCT_SANITY': '1' if layer == 'browser' and getattr(self, 'product_sanity', False) else ''})
        if not report_path.is_file():
            raise RuntimeError('Test runner produced no JSON report: ' + str(output))
        report = json.loads(report_path.read_text())
        check_configuration_errors(report, report_path)
        check_launch_errors(report, report_path)
        if report.get('errors') or execution['timeout']:
            raise RuntimeError('Smoke tooling error/timeout: ' + str(output))
        try:
            result = summarize(report, expected, execution, output)
        except Exception as exc:
            if hasattr(exc, 'evidence') or hasattr(exc, 'category'):
                exc.evidence = str(report_path)
            raise
        write_json(output / 'summary.json', result)
        return result
