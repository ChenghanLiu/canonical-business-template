import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revalidation_fixture import create_fixture, LocalRuntime
from test_real_revalidation import FixtureRepair, fix
import acceptance_revalidation as validation
from repair import bounded_repair as repair
from resume_provenance import CompletionJournal
from artifact_compatibility import PROOF_FILES, contract_hash
from findings import make_finding


class ProcessDeath(BaseException):
    pass


class NativeAcceptanceResumeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.customer, self.context, self.framework = create_fixture(self.root)
        LocalRuntime.instances = []

    def real(self):
        return validation.RealAcceptanceRevalidator(self.context, self.framework, LocalRuntime)

    def test_fixture_a_stage3_commit_process_restart_stage4_fresh_reset(self):
        fix(self.customer)
        with patch.object(validation.browser, 'run_browser_acceptance', side_effect=ProcessDeath):
            with self.assertRaises(ProcessDeath):
                self.real()(self.customer, self.root / 'interrupted')
        old = self.root / 'interrupted/revalidation'
        receipt = old / 'checkpoints/stage3/commit.json'
        before = receipt.read_bytes()
        with patch.object(validation.api, 'run_backend_acceptance', side_effect=AssertionError('must reuse Stage 3')):
            result = self.real()(self.customer, self.root / 'resumed', resume_from=old)
        self.assertEqual('PASS', result['stage3']['status'])
        self.assertEqual('PASS', result['stage4']['status'], result.get('findings'))
        self.assertEqual('PASS', result['stage4']['stateIsolation']['status'])
        self.assertEqual(before, receipt.read_bytes())
        self.assertNotEqual(LocalRuntime.instances[0].identity, LocalRuntime.instances[-1].identity)
        self.assertTrue(all(p.poll() is not None for r in LocalRuntime.instances for p in r.processes))

    def test_fixture_c_committed_mutation_resumes_validation_without_provider(self):
        findings = [make_finding('stage3:ACC-API', 'STAGE_3_BACKEND_API', 'CUSTOMER_CODE',
                    'Counter increments once.', 'Counter increments twice.', evidence={'count': 2})]
        baseline = dict(sourceHash=repair.tree_hash(self.customer), sourceHashVerified=True, findings=findings)
        provider = FixtureRepair([fix])
        revalidator = self.real()
        with patch.object(validation.RealAcceptanceRevalidator, '__call__', side_effect=ProcessDeath):
            with self.assertRaises(ProcessDeath):
                repair.run_bounded_repair(self.customer, findings, self.root / 'repair', customer_root=self.root,
                    provider=provider, revalidator=revalidator, framework_root=self.framework, initial_validation_result=baseline)
        self.assertEqual(1, len(provider.calls))
        self.assertEqual(1, repair.reserve_round(self.customer, 2))
        operations = list((self.root / 'repair').glob('operation-*'))
        self.assertEqual(1, len(operations))
        after = repair.tree_hash(self.customer)
        self.assertNotEqual(baseline['sourceHash'], after)
        from artifact_compatibility import repair_authority_error
        self.assertIsNotNone(repair_authority_error(baseline, findings, after))
        from artifact_contract import ContractError
        mixed = dict(sourceHash=after, sourceHashVerified=True, status='PASS',
                     **{key: {'status': 'PASS'} for key in ('build', 'runtime', 'stage3', 'stage4', 'stage5')})
        mixed['stage3']['customerSourceHash'] = baseline['sourceHash']
        with patch.object(validation.RealAcceptanceRevalidator, '__call__', return_value=mixed):
            with self.assertRaises(ContractError):
                repair.resume_committed_revalidation(self.customer, operations[0], self.root / 'mixed-evidence', self.real())
        self.assertEqual(1, repair.reserve_round(self.customer, 2))
        result = repair.resume_committed_revalidation(self.customer, operations[0], self.root / 'resumed', self.real())
        self.assertEqual('PASS', result['status'], result.get('findings'))
        self.assertEqual(after, result['sourceHash'])
        self.assertEqual(1, repair.reserve_round(self.customer, 2))
        self.assertEqual(1, len(provider.calls))

    def test_persisted_context_rejects_new_binding_bytes(self):
        from resume_provenance import identity
        context = json.loads(self.context.read_text())
        path = self.context.parent / context['backendAdapter']
        context['persistedDependencyIdentity'] = identity([path])
        self.context.write_text(json.dumps(context))
        path.write_text('{}')
        with self.assertRaises(validation.RevalidationError):
            self.real()

    def test_old_acceptance_identity_cannot_authorize_current_source_repair(self):
        revalidator = self.real()
        finding = make_finding('stage3:ACC-API', 'STAGE_3_BACKEND_API', 'CUSTOMER_CODE', 'one', 'two', evidence={'count': 2})
        baseline = dict(revalidatorType='REAL_ACCEPTANCE_REVALIDATION', sourceHash=repair.tree_hash(self.customer),
            sourceHashVerified=True, findings=[finding], protectedArtifactHashes=revalidator.protected,
            acceptancePlanHash='old-plan', proofContractHash=contract_hash(PROOF_FILES))
        provider = FixtureRepair([fix])
        result = repair.run_bounded_repair(self.customer, [finding], self.root / 'repair', customer_root=self.root,
            provider=provider, revalidator=revalidator, framework_root=self.framework, initial_validation_result=baseline)
        self.assertEqual('BLOCKED', result['status'])
        self.assertEqual([], provider.calls)
        self.assertEqual(0, repair.reserve_round(self.customer, 2))
