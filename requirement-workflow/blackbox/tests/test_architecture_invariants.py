"""Cross-artifact negative tests; no provider, customer generation or Docker use."""
import copy
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

BB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BB))
from artifact_compatibility import binding_dependencies, require_compatible, validate_acceptance_identity, contract_hash, PROOF_FILES
from artifact_contract import Artifact, ArtifactGraph, ArtifactStore, Capability, ContractError, ArtifactUnavailable
from adapter_runtime import ExecutionContext, execute_binding, freeze_bindings, MODEL
from acceptance_runtime import RuntimeFailure
from acceptance_findings import collect_findings
from canonical_runner import interface_value, validation_value
from canonical_services import NativeServices
from case_receipt import read_judgment
from findings import make_finding
from freeze import data_hash, file_hash
from generation.provider.boundary import tree_hash
from repair.bounded_repair import run_bounded_repair, revalidation_status_findings


class ArchitectureInvariantTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.customer = self.root / 'customer'
        self.customer.mkdir()
        (self.customer / 'app.txt').write_text('original')
        self.module = self.root / 'bindings.cjs'
        self.module.write_text('module.exports={backend:{},browser:{},visual:{},validate:{}};')
        self.plan = {'acceptanceObligations': []}
        self.context = ExecutionContext(self.customer, 'owned-fixture',
                                        {'backend': 'http://127.0.0.1:1', 'frontend': 'http://127.0.0.1:2'})
        self.manifest = dict(runtime=MODEL, bindingModule=self.module.name, bindingSha256=file_hash(self.module),
                             dependencyContract=binding_dependencies(self.plan, self.customer))

    def assert_rejected_before_execution(self, manifest=None, mode='backend', plan=None):
        before = data_hash(self.plan)
        with patch('adapter_runtime.subprocess.Popen') as process:
            result = execute_binding(manifest or self.manifest, self.root, mode, self.plan if plan is None else plan,
                                     self.root / 'evidence/result.json', self.context)
        self.assertEqual('BLOCKED', result['status'], result)
        self.assertEqual('ACCEPTANCE_BINDING', result['failureOwner'], result)
        process.assert_not_called()
        self.assertEqual(before, data_hash(self.plan))
        return result

    def test_01_old_adapter_new_proof_contract_rejected(self):
        self.manifest['dependencyContract']['proofContractHash'] = 'old-proof'
        self.assertIn('proofContractHash', self.assert_rejected_before_execution()['actualResult'])

    def test_02_acceptance_mismatch_cannot_execute_backend(self):
        self.assertIn('acceptancePlanHash', self.assert_rejected_before_execution(plan={'acceptanceObligations': [], 'changed': True})['actualResult'])

    def test_03_hook_contract_mismatch_cannot_execute_browser(self):
        self.manifest['dependencyContract']['hookContractHash'] = 'old-hooks'
        self.assertIn('hookContractHash', self.assert_rejected_before_execution(mode='browser')['actualResult'])

    def test_04_source_interface_mismatch_invalidates_dependent_bindings(self):
        (self.customer / 'compose.yml').write_text('services: {}')
        self.assertIn('interfaceInputs', self.assert_rejected_before_execution()['actualResult'])

    def test_04_source_change_invalidates_interface_extraction(self):
        runtime = dict(backendService='api', backendPort=80, frontendService='web', frontendPort=81)
        source = self.customer / 'app.txt'
        manifest = dict(runtime=runtime, customerWorkspace=str(self.customer), sourceHash=tree_hash(self.customer),
                        sourceEvidence=[dict(path='app.txt', sha256=file_hash(source))])
        (self.customer / 'new-route.txt').write_text('additional input')
        with self.assertRaisesRegex(ContractError, 'stale source identity'):
            interface_value(manifest, verify_source=True)

    def test_04_runtime_coordinates_mismatch_invalidates_bindings(self):
        old = binding_dependencies(self.plan, self.customer, {'backendPort': 80})
        with self.assertRaisesRegex(ContractError, 'runtimeCoordinates'):
            require_compatible(old, binding_dependencies(self.plan, self.customer, {'backendPort': 81}))

    def test_05_unowned_framework_failure_is_not_customer_authority(self):
        self.assertEqual('FRAMEWORK', RuntimeFailure('operational assumption failed').owner)
        findings = revalidation_status_findings({'runtime': {'status': 'BLOCKED'}})
        self.assertEqual('FRAMEWORK', findings[0]['failureOwner'])
        rows = collect_findings(stage3_result={'obligationResults': [dict(obligationId='ONE', status='BLOCKED',
            expectedResult='observed behavior', actualResult='missing producer', evidenceRefs=['receipt.json'])]})
        self.assertEqual('ACCEPTANCE_ADAPTER', rows[0]['failureOwner'])

    def test_06_dependency_cascade_retains_root_owner_and_cause_on_reuse(self):
        def fail(_):
            raise ArtifactUnavailable('A', 'provider stream disconnected', 'PROVIDER')
        graph = ArtifactGraph([Artifact(k, lambda x: None) for k in ('A', 'B', 'C')], [
            Capability('root', (), ('A',), fail), Capability('middle', ('A',), ('B',), Mock()),
            Capability('last', ('B',), ('C',), Mock())], ('C',))
        store = ArtifactStore(graph, {}, self.root / 'trace.json')
        for _ in range(2):
            with self.assertRaises(ArtifactUnavailable) as caught:
                store.require('C')
            self.assertEqual({'artifact': 'A', 'owner': 'PROVIDER', 'reason': 'provider stream disconnected'}, caught.exception.root_cause)
        self.assertEqual('PROVIDER', store.states['C']['owner'])
        self.assertEqual(1, len(store.invocations))

    def repair_attempt(self, owner='CUSTOMER_CODE', baseline=None, finding=None):
        finding = finding or make_finding('case', 'STAGE_3_BACKEND_API', owner, 'one', 'two', evidence={'count': 2})
        provider = Mock()
        result = run_bounded_repair(self.customer, [finding], self.root / ('repair-' + owner),
            customer_root=self.root, provider=provider, revalidator=Mock(), initial_validation_result=baseline)
        provider.repair.assert_not_called()
        self.assertEqual(0, result['roundsExecuted'])
        self.assertFalse((self.root / '.customer-stage6-budget.json').exists())
        return result

    def test_07_noncustomer_findings_cannot_authorize_repair(self):
        for owner in ('ACCEPTANCE_ADAPTER', 'ACCEPTANCE_BINDING', 'BROWSER_ADAPTER', 'FRAMEWORK', 'ENVIRONMENT', 'PROVIDER'):
            with self.subTest(owner=owner):
                self.assertEqual('BLOCKED', self.repair_attempt(owner)['status'])

    def test_08_old_source_evidence_cannot_authorize_new_source_repair(self):
        finding = make_finding('case', 'STAGE_3_BACKEND_API', 'CUSTOMER_CODE', 'one', 'two', evidence={'count': 2})
        initial = dict(sourceHash=tree_hash(self.customer), sourceHashVerified=True, findings=[finding])
        (self.customer / 'app.txt').write_text('different candidate')
        self.assertEqual('BLOCKED', self.repair_attempt(baseline=initial, finding=finding)['status'])

    def test_08_missing_identity_is_unknown_not_repairable(self):
        self.assertEqual('BLOCKED', self.repair_attempt()['status'])

    def test_09_final_acceptance_rejects_mixed_source_identities(self):
        result = dict(status='PASS', sourceHash='a' * 64, sourceHashVerified=True, acceptanceImmutabilityVerified=True,
            findings=[], **{key: {'status': 'PASS'} for key in ('build', 'runtime', 'stage3', 'stage4', 'stage5')})
        result['stage4']['customerSourceHash'] = 'b' * 64
        with self.assertRaisesRegex(ContractError, 'Incompatible acceptance source'):
            validation_value(result)

    def test_09_case_receipt_source_mismatch_is_rejected_even_if_stage_summary_matches(self):
        result = dict(sourceHash='a' * 64, stage3={'customerSourceHash': 'a' * 64,
            'obligationResults': [{'caseReceipt': {'identity': {'sourceHash': 'b' * 64}}}]})
        with self.assertRaisesRegex(ContractError, 'Incompatible case receipt'):
            validate_acceptance_identity(result)

    def test_10_delivery_rejects_source_not_identified_by_final_validation(self):
        runner = SimpleNamespace(output=self.root / 'delivery', destination={'customerRoot': str(self.root)}, config={'runId': 'fixture'})
        context = dict(customerWorkspace=str(self.customer), acceptance={'sourceHash': 'old-source'})
        snapshot = dict(sourceHash=tree_hash(self.customer), accepted=True)
        with patch('delivery.portable_delivery.create_portable_delivery') as package, self.assertRaisesRegex(ContractError, 'identities differ'):
            NativeServices().deliver(runner, context, snapshot)
        package.assert_not_called()

    def test_11_unchanged_binding_executes_without_implicit_upgrade(self):
        before = copy.deepcopy(self.manifest)
        result = execute_binding(self.manifest, self.root, 'inspect', self.plan, self.root / 'evidence/result.json', self.context)
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(before, self.manifest)

    def test_11_internal_implementation_change_does_not_change_binding_contract(self):
        before = binding_dependencies(self.plan, self.customer)
        (self.customer / 'app.txt').write_text('bug repaired; fresh runtime evidence still required')
        require_compatible(before, binding_dependencies(self.plan, self.customer))

    def test_12_stale_detection_never_mutates_truth_or_manifest(self):
        self.manifest['dependencyContract']['actorSemanticsHash'] = 'old-actor-contract'
        before = copy.deepcopy(self.manifest)
        self.assert_rejected_before_execution()
        self.assertEqual(before, self.manifest)

    def test_missing_legacy_contract_is_rejected_not_restamped(self):
        self.manifest.pop('dependencyContract')
        self.assertIn('no implicit upgrade', self.assert_rejected_before_execution()['actualResult'])

    def test_old_judgment_contract_is_rejected_even_when_result_hash_matches(self):
        obligation = {'obligationId': 'ONE', 'expectedResult': 'one'}
        result = {'status': 'PASS'}
        result['judgmentSeal'] = dict(obligationHash=data_hash(obligation), resultHash=data_hash(result),
                                     proofContractHash='old-proof')
        self.assertEqual('FRAMEWORK', read_judgment(result, obligation)['failureOwner'])

    def test_actor_semantic_change_invalidates_an_otherwise_matching_judgment(self):
        obligation = {'obligationId': 'ONE', 'expectedResult': 'one'}
        result = {'status': 'PASS'}
        result['judgmentSeal'] = dict(obligationHash=data_hash(obligation), resultHash=data_hash(result),
                                     proofContractHash=contract_hash(PROOF_FILES))
        self.assertEqual('PASS', read_judgment(result, obligation)['status'])
        def changed(path):
            return 'new-actor-semantics' if path.name == 'actor_contract.py' else file_hash(path)
        with patch('artifact_compatibility.file_hash', side_effect=changed):
            self.assertEqual('BLOCKED', read_judgment(result, obligation)['status'])

    def test_native_freeze_rejects_stale_dependencies_before_runtime(self):
        old = copy.deepcopy(self.manifest['dependencyContract'])
        old['actorSemanticsHash'] = 'old'
        inputs = dict(ENGINEERED_SOURCE={'path': str(self.customer)}, ACCEPTANCE={'plan': self.plan},
            RUNTIME_CONFIGURATION={}, AUTHORED_BINDINGS={'path': str(self.module),
                'authoredSourceHash': tree_hash(self.customer), 'dependencyContract': old})
        with patch('acceptance_runtime.OwnedAcceptanceRuntime') as runtime, self.assertRaisesRegex(ContractError, 'STALE'):
            NativeServices().freeze(SimpleNamespace(), inputs)
        runtime.assert_not_called()

    def test_freeze_rejects_authored_against_old_contract_before_host_invocation(self):
        folder = self.root / 'authored'
        folder.mkdir()
        module = folder / self.module.name
        module.write_bytes(self.module.read_bytes())
        old = copy.deepcopy(self.manifest['dependencyContract'])
        old['proofContractHash'] = 'old'
        with patch('adapter_runtime.execute_binding') as execute, self.assertRaisesRegex(ContractError, 'STALE'):
            freeze_bindings(module, self.plan, self.root / 'freeze', self.context, authored_against=old)
        execute.assert_not_called()
        self.assertFalse((self.root / 'api.json').exists())


if __name__ == '__main__':
    unittest.main()
