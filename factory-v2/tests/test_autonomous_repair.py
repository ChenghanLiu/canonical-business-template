"""Normal two-round orchestration with changing, current failure evidence."""
from copy import deepcopy
import base64
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.codex_agents import CodexFixer
from factory.checklist import extract_checklist
from factory.runner import copy_starter
from factory.runner import ROOT, run
from factory.runtime import SourceFailure
from factory.smoke import summarize
from test_contracts import REQUIREMENTS, suites
from test_runner import Builder, Engineering, Fixer, Runtime, Smoke


class RecordingFixer(Fixer):
    def __init__(self):
        super().__init__()
        self.inputs = []

    def fix(self, source, items, requirements, failures, evidence):
        self.inputs.append(deepcopy(failures))
        super().fix(source, items, requirements, failures, evidence)


class ChangingSmoke(Smoke):
    def __init__(self, fixer, second_layer='api', final_failure=False):
        super().__init__(None)
        self.fixer = fixer
        self.a = suites()['api'][0]['title']
        self.b = suites()[second_layer][-1]['title']
        self.c = suites()['browser'][0]['title']
        self.final_failure = final_failure
        self.skipped_after_repair = False

    def run(self, layer, expected, urls, output):
        self.calls.append((layer, [t['title'] for t in expected], output))
        failures = {self.a} if self.fixer.calls == 0 else {self.b} if self.fixer.calls == 1 else set()
        if self.final_failure and 'final-smoke' in output.parts:
            failures = {self.c}
        rows = []
        for test in expected:
            status = 'failed' if test['title'] in failures else 'passed'
            if self.skipped_after_repair and self.fixer.calls and test['title'] == self.a:
                status = 'skipped'
            rows.append({'title': test['title'], 'tests': [{'results': [{
                'status': status, 'errors': [{'message': f'CURRENT round {self.fixer.calls}: {test["title"]}'}]
                if status != 'passed' else []}]}]})
        return summarize({'suites': [{'specs': rows}]}, expected, {'ok': not any(t['title'] in failures for t in expected)})


class AutonomousRepairTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.requirements = self.folder / 'input.md'
        self.requirements.write_text(REQUIREMENTS)
        self.fixer = RecordingFixer()
        self.runtime, self.engineering = Runtime(None, None), Engineering()
        self.smoke = ChangingSmoke(self.fixer)

    def execute(self, **kwargs):
        with patch('factory.runner.preflight'):
            return run(self.requirements, self.folder / 'run', Builder(), fixer=self.fixer,
                       engineering=self.engineering, runtime_factory=lambda *a: self.runtime,
                       smoke_factory=lambda *a: self.smoke, **kwargs)

    def test_a_then_different_b_uses_round_two_with_current_evidence(self):
        result = self.execute()
        self.assertEqual((result['status'], result['repairRounds'], self.fixer.calls), ('PASS', 2, 2))
        self.assertEqual(self.fixer.inputs[0]['api']['failedTitles'], [self.smoke.a])
        self.assertEqual(self.fixer.inputs[1]['api']['failedTitles'], [self.smoke.b])
        self.assertIn('CURRENT round 1', self.fixer.inputs[1]['api']['tests'][0]['errors'][0])
        targets = [titles for _, titles, path in self.smoke.calls if 'targeted' in path.parts]
        self.assertEqual(targets, [[self.smoke.a], [self.smoke.b]])
        self.assertEqual(len([p for _, _, p in self.smoke.calls if 'final-smoke' in p.parts]), 2)
        self.assertEqual((self.engineering.builds, self.runtime.starts, self.runtime.rebuilds, self.runtime.stops), (3, 1, 2, 1))
        self.assertEqual(self.requirements.read_text(), REQUIREMENTS)

    def test_new_browser_failure_after_api_repair_is_not_hidden_until_final(self):
        self.smoke = ChangingSmoke(self.fixer, second_layer='browser')
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('PASS', 2))
        self.assertEqual(self.fixer.inputs[1]['browser']['failedTitles'], [self.smoke.b])
        self.assertNotIn(self.smoke.a, json.dumps(self.fixer.inputs[1]))

    def test_a_then_b_then_final_c_fails_without_round_three(self):
        self.smoke.final_failure = True
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('FAIL', 2, 2))
        self.assertEqual(result['browserSmoke']['failedTitles'], [self.smoke.c])
        self.assertFalse((self.folder / 'run/repair-3').exists())

    def test_final_failure_does_not_use_unused_repair_budget(self):
        self.smoke = Smoke(None)
        normal = self.smoke.run
        def fail_final(layer, expected, urls, output):
            self.smoke.api_failures = int('final-smoke' in output.parts)
            return normal(layer, expected, urls, output)
        self.smoke.run = fail_final
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('FAIL', 0, 0))

    def test_startup_then_browser_failure_already_uses_normal_two_round_budget(self):
        self.smoke = ChangingSmoke(self.fixer, second_layer='browser')
        def start():
            self.runtime.starts += 1
            raise SourceFailure('schema mismatch', {'startup': {'ok': False, 'error': 'schema mismatch',
                                                               'backendLog': 'concrete schema stack trace'}})
        self.runtime.start = start
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('PASS', 2))
        self.assertEqual(set(self.fixer.inputs[0]), {'startup'})
        self.assertEqual(self.fixer.inputs[1]['browser']['failedTitles'], [self.smoke.b])

    def test_tool_failure_has_no_fixer(self):
        self.runtime.start = lambda: (_ for _ in ()).throw(RuntimeError('Docker engine failure'))
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('FAIL', 0, 0))
        self.assertIn('Docker engine failure', result['error'])

    def test_remaining_smoke_tool_failure_does_not_become_round_two(self):
        normal = self.smoke.run
        def broken(layer, expected, urls, output):
            if 'remaining' in output.parts:
                raise RuntimeError('Factory test report unavailable')
            return normal(layer, expected, urls, output)
        self.smoke.run = broken
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('FAIL', 1))
        self.assertIn('Factory test report unavailable', result['error'])

    def test_deleted_test_fails_before_rebuild(self):
        self.smoke.discover = lambda output: suites() if not self.fixer.calls else {
            'api': suites()['api'][1:], 'browser': suites()['browser']}
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, self.runtime.rebuilds), ('FAIL', 1, 0))

    def test_skipped_required_test_cannot_yield_pass(self):
        self.smoke.skipped_after_repair = True
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('FAIL', 1))
        self.assertEqual(result['finalBlocker']['executionTrust'], 'INSUFFICIENT')
        self.assertFalse(result['apiSmoke']['ok'])
        self.assertFalse(any('final-smoke' in path.parts for _, _, path in self.smoke.calls))

    def test_failed_target_is_not_repeated_with_remaining_tests_or_third_round(self):
        self.smoke = Smoke(None)
        self.smoke.api_failures = 20
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls), ('FAIL', 2))
        self.assertFalse(any('remaining' in path.parts or 'final-smoke' in path.parts for _, _, path in self.smoke.calls))

    def test_runtime_log_tool_failure_prevents_fixer_and_budget_consumption(self):
        self.runtime.capture_logs = Mock(side_effect=RuntimeError('Docker daemon unavailable'))
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('FAIL', 0, 0))
        self.assertIn('Docker daemon unavailable', result['error'])

    def test_provider_retry_receipts_do_not_consume_extra_round(self):
        self.smoke = Smoke(None)
        self.smoke.api_failures = 1
        self.fixer.usage = [{'role': 'fixer', 'attempt': 1, 'status': 'FAIL', 'availabilityFailure': True},
                            {'role': 'fixer', 'attempt': 2, 'status': 'PASS'}]
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('PASS', 1, 1))
        self.assertEqual(len(result['provider']), 2)

    def test_current_fixer_evidence_keeps_diagnostics_and_files_not_binary_prompt(self):
        source = copy_starter(self.folder / 'source')
        evidence = self.folder / 'repair'
        evidence.mkdir()
        (evidence / 'runtime-logs.json').write_text('{"stdout":"current backend output"}')
        diagnostic = {'url': 'http://127.0.0.1:1234/login', 'consoleErrors': ['HTTP 401'],
                      'responseFailures': [{'url': 'http://127.0.0.1:1234/api/login', 'status': 401}]}
        screenshot = base64.b64encode(b'\x89PNG\r\n\x1a\n' + b'x' * 40000).decode()
        failures = {'api': {'ok': True, 'tests': [{'title': 'OLD PASS'}]},
                    'browser': {'ok': False, 'failedTitles': ['CURRENT B'], 'tests': [
                        {'status': 'PASS', 'title': 'OLD A'},
                        {'status': 'FAIL', 'title': 'CURRENT B', 'requirementIds': ['REQ-003'],
                         'errors': ['Expected 200; received 401'], 'attachments': [
                             {'name': 'browser-diagnostics', 'contentType': 'application/json',
                              'body': base64.b64encode(json.dumps(diagnostic).encode()).decode()},
                             {'name': 'failure-screenshot', 'contentType': 'image/png', 'body': screenshot},
                             {'name': 'trace', 'path': '/fixture/current-trace.zip'}]}]}}
        original = deepcopy(failures)
        provider = Mock()
        CodexFixer(provider).fix(source, extract_checklist(REQUIREMENTS), REQUIREMENTS, failures, evidence)
        self.assertEqual(failures, original)
        prompt = provider.invoke.call_args.args[1]
        data = json.loads(prompt.split('CURRENT concrete build/startup or failing test evidence:\n')[1].split('\nCurrent runtime logs:')[0])
        self.assertEqual(set(data), {'browser'})
        self.assertEqual(len(data['browser']['tests']), 1)
        attachments = data['browser']['tests'][0]['attachments']
        self.assertEqual(attachments[0]['details'], diagnostic)
        self.assertEqual(Path(attachments[1]['path']).read_bytes(), base64.b64decode(screenshot))
        self.assertNotIn(screenshot, prompt)
        self.assertIn('/fixture/current-trace.zip', prompt)
        self.assertIn(str(evidence / 'runtime-logs.json'), prompt)
        self.assertNotIn('OLD A', prompt)
        self.assertNotIn('OLD PASS', prompt)
