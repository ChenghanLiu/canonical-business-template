"""Static evidence continuation at the native runner, without inference or Docker."""
import json
from unittest.mock import Mock, patch
import unittest

from factory.architecture import inspect_architecture
from factory.runner import ROOT
from factory.runtime import SourceFailure
from test_architecture import fixture, DOCUMENT_JAVA
import test_runner as fixtures


def gaps(*names):
    return {'ok': True, 'status': 'NOT VERIFIED', 'checks': [
        {'check': name, 'status': 'NOT VERIFIED', 'evidence': 'Bounded static evidence unavailable'}
        for name in names or ('relational.domain-storage', 'relational.relationships')]}


class RelationalContinuationTests(unittest.TestCase):
    setUp = fixtures.RunnerTests.setUp
    execute = fixtures.RunnerTests.execute

    def test_real_static_checker_retains_unverified_relational_verdicts(self):
        source = fixture(self.folder / 'relational', java='class CustomPersistence {}')
        report = inspect_architecture(source, 'Use MySQL and relational entities.')
        for name in ('relational.domain-storage', 'relational.relationships'):
            self.assertEqual(next(c for c in report['checks'] if c['check'] == name)['status'], 'NOT VERIFIED')
        self.assertEqual(report['status'], 'NOT VERIFIED')

    def test_real_checker_confirmed_document_storage_remains_fail(self):
        sql = 'create table everything(id bigint primary key, kind varchar(80), payload json);'
        source = fixture(self.folder / 'document', java=DOCUMENT_JAVA, sql=sql)
        report = inspect_architecture(source, 'Use MyBatis-Plus, MySQL and relational entities.')
        self.assertEqual(next(c for c in report['checks'] if c['check'] == 'relational.domain-storage')['status'], 'FAIL')
        self.assertEqual(report['status'], 'FAIL')

    def test_each_gap_and_both_together_continue_without_fixer(self):
        for names in (('relational.domain-storage',), ('relational.relationships',),
                      ('relational.domain-storage', 'relational.relationships')):
            with self.subTest(names=names):
                self.setUp_for_subcase(names)

    def setUp_for_subcase(self, names):
        # A fresh output is required for each independent native run.
        from factory.runner import run
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=gaps(*names)):
            result = run(self.requirements, self.folder / ('run-' + str(len(names)) + '-' + names[0].split('.')[-1]),
                         existing_source=ROOT / 'starter', fixer=fixer, engineering=self.engineering,
                         runtime_factory=lambda *a: self.runtime, smoke_factory=lambda *a: self.smoke)
        self.assertEqual((result['status'], result['functionalStatus'], result['architectureStatus']),
                         ('PARTIAL', 'PASS', 'NOT VERIFIED'))
        self.assertEqual((result['executionStatus'], fixer.calls, result['repairRounds']), ('COMPLETED', 0, 0))
        self.assertTrue(result['apiSmoke']['ok'] and result['browserSmoke']['ok'])
        self.assertIsNone(result['firstFailure'])
        self.assertIsNone(result['finalBlocker'])
        row = result['findings'][0]
        self.assertEqual(row['category'], 'INSUFFICIENT_EVIDENCE')
        self.assertFalse(row['blocking'] or row['fixerEligible'] or row['fixerInvoked'])
        self.assertTrue(row['executionContinued'])
        saved = json.loads((self.folder / ('run-' + str(len(names)) + '-' + names[0].split('.')[-1]) / 'result.json').read_text())
        self.assertEqual(saved['architectureStatus'], 'NOT VERIFIED')
        self.assertEqual(saved['status'], 'PARTIAL')

    def test_explicit_blocking_flags_and_other_gaps_still_stop(self):
        from factory.runner import run
        reports = [gaps(), gaps(), gaps('mysql.runtime-config'), gaps('mybatis-plus.usage')]
        reports[0]['blocking'] = True
        reports[1]['checks'][0]['blocking'] = True
        for n, report in enumerate(reports):
            with self.subTest(report=report), patch('factory.runner.inspect_architecture', return_value=report):
                fixer = fixtures.Fixer()
                result = run(self.requirements, self.folder / str(n), fixtures.Builder(), fixer=fixer,
                             engineering=self.engineering, runtime_factory=lambda *a: self.runtime,
                             smoke_factory=lambda *a: self.smoke)
            self.assertEqual((result['status'], fixer.calls, self.runtime.starts), ('FAIL', 0, 0))

    def test_confirmed_relational_fail_uses_same_two_round_budget(self):
        report = gaps()
        report.update(ok=False, status='FAIL')
        report['checks'][0]['status'] = 'FAIL'
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=report):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, result['repairRounds']), ('FAIL', 2, 2))
        self.assertEqual(result['firstFailure']['category'], 'CUSTOMER_CODE_DEFECT')
        self.assertEqual(result['finalBlocker']['stage'], 'architecture')
        self.assertEqual(self.runtime.starts, 0)

    def test_later_build_defect_repaired_then_partial(self):
        self.engineering.build = Mock(side_effect=[SourceFailure('compiler failed', {'build': {
            'ok': False, 'error': 'compiler failed', 'compilerLog': 'real source diagnostic'}}),
            {'backend': True, 'frontend': True}])
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=gaps()):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, result['repairRounds']), ('PARTIAL', 1, 1))
        self.assertEqual(result['firstFailure']['stage'], 'build')
        self.assertIsNone(result['finalBlocker'])
        self.assertEqual(result['architectureStatus'], 'NOT VERIFIED')
        self.assertTrue(result['apiSmoke']['ok'] and result['browserSmoke']['ok'])

    def test_required_persistence_operation_failure_cannot_be_partial(self):
        self.smoke.complete = Mock(return_value={'ok': False, 'missing': {'operations': ['CREATE durable record']}})
        with patch('factory.runner.inspect_architecture', return_value=gaps()):
            result = self.execute()
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['finalBlocker']['stage'], 'completeness')
        self.assertEqual(result['firstFailure']['stage'], 'completeness')
        self.assertEqual(result['architectureStatus'], 'NOT VERIFIED')

    def test_required_security_gap_remains_fatal_without_fixer(self):
        self.smoke.complete = Mock(return_value={'ok': False, 'safety': {
            'ok': False, 'status': 'NOT VERIFIED', 'checks': [{'required': True, 'status': 'NOT VERIFIED'}]}})
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=gaps()):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, result['securityStatus']), ('FAIL', 0, 'NOT VERIFIED'))
        self.assertEqual(result['finalBlocker']['stage'], 'security')
        self.assertEqual(result['architectureStatus'], 'NOT VERIFIED')

    def test_environment_failure_remains_fatal(self):
        self.runtime.start = Mock(side_effect=RuntimeError('Docker global OOM/containerd I/O error'))
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=gaps()):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls), ('FAIL', 0))
        self.assertEqual(result['finalBlocker']['category'], 'ENVIRONMENT_FAILURE')

    def test_integrity_failure_after_functional_repair_remains_fatal(self):
        self.smoke.api_failures = 1
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=gaps()), \
             patch('factory.runner.check_test_integrity', side_effect=ValueError('Test removed')):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls), ('FAIL', 1))
        self.assertEqual(result['firstFailure']['stage'], 'api')
        self.assertEqual(result['finalBlocker']['category'], 'INTEGRITY_FAILURE')

    def test_repeated_later_build_failure_still_caps_at_two_rounds(self):
        self.engineering.build = Mock(side_effect=SourceFailure('compiler failed', {'build': {
            'ok': False, 'error': 'compiler failed', 'compilerLog': 'current compiler diagnostic'}}))
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=gaps()):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, result['repairRounds']), ('FAIL', 2, 2))
        self.assertEqual(result['firstFailure']['stage'], 'build')
        self.assertEqual(result['finalBlocker']['stage'], 'build')
        self.assertEqual(result['architectureStatus'], 'NOT VERIFIED')

    def test_mixed_relational_and_unknown_mandatory_gap_blocks(self):
        fixer = fixtures.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=gaps(
                'relational.domain-storage', 'relational.relationships', 'spring-boot.bootstrap')):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, self.runtime.starts), ('FAIL', 0, 0))
        self.assertEqual(result['finalBlocker']['category'], 'INSUFFICIENT_EVIDENCE')

    def test_real_inspector_can_feed_relational_gaps_to_runner(self):
        source = fixture(self.folder / 'custom', java='class CustomPersistence {}')
        report = inspect_architecture(source, 'Use MySQL and relational entities.')
        with patch('factory.runner.inspect_architecture', return_value=report):
            result = self.execute()
        self.assertEqual((result['status'], result['architectureStatus']), ('PARTIAL', 'NOT VERIFIED'))
        self.assertEqual(self.runtime.starts, 1)
        self.assertEqual(len(self.smoke.calls), 4)
