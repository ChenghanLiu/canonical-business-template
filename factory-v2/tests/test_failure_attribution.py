"""Provider-free procedural runner tests; no customer builds or Docker."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from factory.runner import ROOT, main, print_summary
from factory.runtime import SourceFailure
from factory.evidence import normalize
from factory.recoverability import RecoveryStop
import test_runner as fixtures


def unsupported(blocking=False):
    return {'ok': True, 'status': 'NOT VERIFIED', 'constraints': {}, 'checks': [
        {'check': 'unsupported-or-ambiguous-assertion', 'status': 'NOT VERIFIED',
         'evidence': 'Selected architecture assertion', 'blocking': blocking}]}


class AttributionTests(unittest.TestCase):
    setUp = fixtures.RunnerTests.setUp
    execute = fixtures.RunnerTests.execute

    def test_invalid_complete_attachment_is_evidence_blocker_not_customer_repair(self):
        try:
            normalize({'name': 'http', 'body': 'not-valid-base64'})
        except RecoveryStop as error:
            self.smoke.run = Mock(side_effect=error)
        fixer = fixtures.Fixer()
        result = self.execute(fixer=fixer, existing_source=ROOT / 'starter')
        self.assertEqual((result['status'], result['repairRounds'], fixer.calls), ('FAIL', 0, 0))
        for key in ('firstFailure', 'finalBlocker'):
            self.assertEqual(result[key]['category'], 'INSUFFICIENT_EVIDENCE')
            self.assertFalse(result[key]['fixerEligible'])
        self.assertEqual(self.runtime.stops, 1)

    def test_known_unsupported_continues_full_acceptance_without_repair_and_reports_partial(self):
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=unsupported()):
            result = self.execute(fixer=fixer, existing_source=ROOT / 'starter')
        self.assertEqual((result['status'], result['functionalStatus'], result['architectureStatus']), ('PARTIAL', 'PASS', 'NOT VERIFIED'))
        self.assertEqual((result['executionStatus'], fixer.calls, result['repairRounds']), ('COMPLETED', 0, 0))
        self.assertEqual(len(self.smoke.calls), 4)
        self.assertIsNone(result['firstFailure'])
        self.assertIsNone(result['finalBlocker'])
        row = result['findings'][0]
        self.assertEqual(row['category'], 'UNSUPPORTED_ASSERTION')
        self.assertTrue(row['executionContinued'])
        self.assertFalse(row['fixerEligible'] or row['fixerInvoked'])
        self.assertTrue(Path(row['evidence']).is_file())
        self.assertTrue(Path(row['sourceEvidence']).is_file())
        saved = json.loads((self.folder / 'run/result.json').read_text())
        self.assertEqual(saved, result)
        report = (self.folder / 'run/REPORT.md').read_text()
        for text in ('Overall: PARTIAL', 'Functional: PASS', 'Architecture: NOT VERIFIED'):
            self.assertIn(text, report)
        output = StringIO()
        with redirect_stdout(output):
            print_summary(result, self.folder / 'run')
        self.assertIn('PARTIAL', output.getvalue())
        self.assertNotIn('Pipeline did not complete', output.getvalue())

    def test_explicit_blocking_unsupported_assertion_stops_without_fixer(self):
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=unsupported(True)):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, self.runtime.starts), ('FAIL', 0, 0))
        self.assertEqual(result['architectureStatus'], 'NOT VERIFIED')
        self.assertEqual(result['finalBlocker']['category'], 'INSUFFICIENT_EVIDENCE')
        self.assertEqual(result['functionalStatus'], 'NOT VERIFIED')

    def test_unknown_missing_architecture_evidence_is_not_treated_as_unsupported(self):
        value = unsupported()
        value['checks'][0]['check'] = 'mybatis-plus.usage'
        with patch('factory.runner.inspect_architecture', return_value=value):
            result = self.execute(fixer=fixtures.Fixer())
        self.assertEqual((result['status'], result['repairRounds'], self.runtime.starts), ('FAIL', 0, 0))

    def test_ok_false_not_verified_preserves_mandatory_policy(self):
        value = dict(unsupported(), ok=False)
        with patch('factory.runner.inspect_architecture', return_value=value):
            result = self.execute(fixer=fixtures.Fixer())
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['repairRounds'], 0)

    def test_confirmed_architecture_contradiction_stays_fail_and_uses_only_existing_budget(self):
        value = {'ok': False, 'status': 'FAIL', 'constraints': {}, 'checks': []}
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=value):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, result['repairRounds']), ('FAIL', 2, 2))
        self.assertEqual(result['firstFailure']['category'], 'CUSTOMER_CODE_DEFECT')
        self.assertTrue(result['firstFailure']['fixerInvoked'])
        self.assertIn('budget exhausted', result['finalBlocker']['continuationReason'])

    def test_critical_security_missing_proof_stops_without_customer_repair(self):
        self.smoke.complete = Mock(return_value={'ok': False, 'safety': {
            'ok': False, 'status': 'NOT VERIFIED', 'checks': [
                {'required': True, 'status': 'NOT VERIFIED', 'id': 'permission'}]}})
        fixer = fixtures.Fixer()
        result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], result['securityStatus'], fixer.calls), ('FAIL', 'NOT VERIFIED', 0))
        self.assertEqual(result['finalBlocker']['category'], 'INSUFFICIENT_EVIDENCE')
        self.assertEqual(self.runtime.stops, 1)

    def test_recoverable_compilation_diagnostics_keep_existing_fixer_and_rebuild(self):
        self.engineering.build = Mock(side_effect=[SourceFailure('compiler failed', {'build': {
            'ok': False, 'error': 'compiler failed', 'compilerLog': 'source compile diagnostic'}}),
            {'backend': True, 'frontend': True}])
        fixer = fixtures.Fixer()
        result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, self.engineering.build.call_count), ('PASS', 1, 2))
        self.assertTrue(result['firstFailure']['fixerInvoked'])
        self.assertIsNone(result['finalBlocker'])

    def test_first_ui_failure_and_later_browser_blocker_remain_separate(self):
        original = self.smoke.run
        def fail_browser(layer, tests, urls, output):
            value = original(layer, tests, urls, output)
            if layer == 'browser':
                value.update(ok=False, failedTitles=[tests[0]['title']])
                value['tests'][0].update(status='FAIL', errors=['Fixture-or-customer assertion conflict; ownership unknown'])
            return value
        self.smoke.run = fail_browser
        with patch('factory.runner.check_ui_floor', side_effect=[ValueError('UI floor regression:\nunstyled control'), None, None]):
            result = self.execute(fixer=fixtures.Fixer())
        self.assertEqual((result['status'], result['repairRounds']), ('FAIL', 2))
        self.assertEqual(result['firstFailure']['stage'], 'uiFloor')
        self.assertEqual(result['finalBlocker']['stage'], 'browser')
        self.assertEqual(result['finalBlocker']['category'], 'UNKNOWN')
        self.assertIn('ownership not independently established', result['finalBlocker']['reason'])
        self.assertIsNone(result['finalBlocker']['sourceEvidence'])
        receipt = json.loads(Path(result['finalBlocker']['evidence']).read_text())
        self.assertIn('Fixture-or-customer', receipt['details']['testFailures'][0]['errors'][0])

    def test_provider_failure_does_not_enter_fixer(self):
        builder = Mock()
        builder.reference_directory = None
        builder.usage = []
        builder.build.side_effect = RuntimeError('Untrustworthy receipt')
        fixer = fixtures.Fixer()
        result = self.execute(builder=builder, fixer=fixer)
        self.assertEqual((result['status'], fixer.calls), ('FAIL', 0))
        self.assertEqual(result['finalBlocker']['category'], 'PROVIDER_FAILURE')

    def test_environment_failure_remains_fatal(self):
        self.runtime.start = Mock(side_effect=RuntimeError('Docker global OOM'))
        fixer = fixtures.Fixer()
        result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, self.runtime.stops), ('FAIL', 0, 1))
        self.assertEqual(result['finalBlocker']['category'], 'ENVIRONMENT_FAILURE')

    def test_integrity_failure_after_repair_stops_without_second_fixer(self):
        self.smoke.api_failures = 1
        fixer = fixtures.Fixer()
        with patch('factory.runner.check_test_integrity', side_effect=ValueError('Test removed')):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls), ('FAIL', 1))
        self.assertEqual(result['finalBlocker']['category'], 'INTEGRITY_FAILURE')

    def test_clean_pass_keeps_pass_and_no_manufactured_failure(self):
        result = self.execute()
        self.assertEqual((result['status'], result['functionalStatus']), ('PASS', 'PASS'))
        self.assertIsNone(result['firstFailure'])
        self.assertEqual(result.get('findings', []), [])
        schema = json.loads((ROOT / 'schemas/result.schema.json').read_text())
        self.assertIn('PARTIAL', schema['properties']['status']['enum'])

    def test_completeness_failure_links_the_actual_floor_artifact(self):
        def complete(*args):
            folder = args[-1]
            folder.mkdir(parents=True, exist_ok=True)
            value = {'ok': False, 'missing': {'operations': ['UPDATE']}}
            (folder / 'completeness.json').write_text(json.dumps(value))
            return value
        self.smoke.complete = complete
        result = self.execute()
        self.assertEqual(result['status'], 'FAIL')
        row = result['finalBlocker']
        self.assertEqual(row['stage'], 'completeness')
        self.assertTrue(Path(row['sourceEvidence']).is_file())
        self.assertEqual(Path(row['sourceEvidence']).name, 'completeness.json')

    def test_partial_cli_means_completed_execution_not_architecture_pass(self):
        with patch('factory.runner.inspect_architecture', return_value=unsupported()):
            result = self.execute()
        with patch('factory.runner.run', return_value=result), redirect_stdout(StringIO()):
            code = main([str(self.requirements), '--existing-source', str(ROOT / 'starter'),
                         '--output', str(self.folder / 'unused-output')])
        self.assertEqual(code, 0)
        self.assertEqual(result['status'], 'PARTIAL')


if __name__ == '__main__':
    unittest.main()
