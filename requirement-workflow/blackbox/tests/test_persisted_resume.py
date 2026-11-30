import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artifact_contract import ContractError, write_native_summary
from canonical_runner import CanonicalRunner, production_graph
from freeze import data_hash, file_hash
from resume_provenance import CompletionJournal, identity, file_witnesses, legacy_binding_compatibility, plan_resume, verdict
from artifact_compatibility import binding_dependencies
from repair.bounded_repair import reserve_round, BoundaryViolation


class PersistedResumeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.journal = CompletionJournal(self.root / 'journal', 'lineage-one')
        self.dependencies = {'sourceHash': 'a', 'acceptancePlanHash': 'p', 'bindingHash': 'b'}
        self.contracts = {'proof': 'v1'}
        self.file = self.root / 'evidence.json'
        self.file.write_text('{"status":"PASS"}')

    def commit(self):
        self.journal.begin('stage3', self.dependencies, self.contracts)
        self.journal.commit('stage3', {'status': 'PASS'}, witnesses=identity([self.file]))

    def inspect(self, **kwargs):
        return self.journal.inspect('stage3', kwargs.get('dependencies', self.dependencies),
                                    kwargs.get('contracts', self.contracts))['classification']

    def test_restart_reuses_only_committed_matching_evidence(self):
        self.commit()
        restarted = CompletionJournal(self.root / 'journal', 'lineage-one')
        self.assertEqual({'status': 'PASS'}, restarted.require('stage3', self.dependencies, self.contracts))

    def test_proof_change_incompatible(self):
        self.commit()
        self.assertEqual('INCOMPATIBLE', self.inspect(contracts={'proof': 'v2'}))

    def test_acceptance_change_stale(self):
        self.commit()
        self.assertEqual('STALE', self.inspect(dependencies=dict(self.dependencies, acceptancePlanHash='q')))

    def test_source_change_stale(self):
        self.commit()
        self.assertEqual('STALE', self.inspect(dependencies=dict(self.dependencies, sourceHash='new')))

    def test_binding_change_stale(self):
        self.commit()
        self.assertEqual('STALE', self.inspect(dependencies=dict(self.dependencies, bindingHash='new')))

    def test_partial_outputs_without_commit_incomplete(self):
        self.journal.begin('stage3', self.dependencies, self.contracts)
        write_native_summary(self.journal.folder('stage3') / 'outputs.json', {'status': 'PASS'})
        self.assertEqual('INCOMPLETE', self.inspect())

    def test_filename_does_not_create_authority(self):
        self.assertEqual('UNKNOWN', self.inspect())
        with self.assertRaises(ContractError):
            self.journal.require('stage3', self.dependencies, self.contracts)

    def test_cross_lineage_rejected(self):
        self.commit()
        other = CompletionJournal(self.root / 'journal', 'another-lineage')
        self.assertEqual('INCOMPATIBLE', other.inspect('stage3', self.dependencies, self.contracts)['classification'])

    def test_committed_file_mutation_rejected(self):
        self.commit()
        self.file.write_text('different')
        self.assertEqual('STALE', self.inspect())

    def test_output_mutation_rejected(self):
        self.commit()
        (self.journal.folder('stage3') / 'outputs.json').write_text('{"status":"FAIL"}')
        self.assertEqual('STALE', self.inspect())

    def test_unsupported_completion_schema_rejected(self):
        self.commit()
        path = self.journal.folder('stage3') / 'commit.json'
        receipt = json.loads(path.read_text())
        receipt['version'] = 'unknown'
        path.write_text(json.dumps(receipt))
        self.assertEqual('INCOMPATIBLE', self.inspect())

    def test_crash_during_completion_publication_leaves_incomplete(self):
        self.journal.begin('stage3', self.dependencies, self.contracts)
        import resume_provenance
        original = resume_provenance.write_native_summary
        def crash(path, value):
            if Path(path).name == 'commit.json':
                raise InterruptedError('process died')
            original(path, value)
        with patch.object(resume_provenance, 'write_native_summary', side_effect=crash):
            with self.assertRaises(InterruptedError):
                self.journal.commit('stage3', {'status': 'PASS'})
        self.assertEqual('INCOMPLETE', self.inspect())

    def test_existing_attempt_cannot_be_overwritten(self):
        self.commit()
        with self.assertRaises(FileExistsError):
            self.journal.begin('stage3', self.dependencies, self.contracts)

    def test_symlink_witness_rejected(self):
        alias = self.root / 'alias'
        alias.symlink_to(self.file)
        with self.assertRaises(ContractError):
            identity([alias])

    def test_legacy_native_freeze_can_reconstruct_without_mutation(self):
        from adapter_runtime import MODEL
        module = self.root / 'bindings.cjs'
        module.write_text('module.exports = {};')
        customer = self.root / 'customer'
        customer.mkdir()
        (customer / 'app.txt').write_text('source')
        plan = {'acceptanceObligations': []}
        deps = binding_dependencies(plan, customer, {})
        host = {'bindingSha256': file_hash(module), 'acceptancePlanHash': data_hash(plan), 'status': 'PASS'}
        manifest = {'schemaVersion': 1, 'runtime': MODEL, 'bindingModule': module.name,
                    'bindingSha256': file_hash(module), 'dependencyContract': deps, 'hostValidation': host}
        path = self.root / 'api.json'
        path.write_text(json.dumps(manifest))
        receipt = dict(host, runtime=MODEL, dependencyContract=deps, manifests={'api.json': file_hash(path)})
        before = file_hash(path)
        result = legacy_binding_compatibility(manifest, module, plan, customer, {}, completion=receipt, manifest_path=path)
        self.assertEqual('REUSABLE', result['classification'])
        self.assertEqual(before, file_hash(path))
        manifest['bindingSha256'] = 'wrong-top-level-module'
        self.assertEqual('UNKNOWN', legacy_binding_compatibility(manifest, module, plan, customer, {},
            completion=receipt, manifest_path=path)['classification'])

    def test_command_and_prose_paths_are_not_artifact_witnesses(self):
        executable = self.root / 'python3'
        executable.symlink_to(self.file)
        value = {'command': [str(executable)], 'stdout': str(executable), 'description': str(executable),
                 'evidenceRefs': {'receipt': str(self.file)}}
        self.assertEqual(identity([self.file]), file_witnesses(value))

    def test_explicit_symlinked_artifact_reference_still_fails_closed(self):
        alias = self.root / 'aliased-receipt'
        alias.symlink_to(self.file)
        with self.assertRaises(ContractError):
            file_witnesses({'path': str(alias)})

    def test_finished_repair_output_cannot_be_overwritten_on_restart(self):
        from repair.bounded_repair import run_bounded_repair
        from unittest.mock import Mock
        customer = self.root / 'customer'
        customer.mkdir()
        (customer / 'app.txt').write_text('source')
        output = self.root / 'repair-output'
        provider = Mock()
        run_bounded_repair(customer, [], output, customer_root=self.root, provider=provider)
        receipt = output / 'bounded-repair-result.json'
        before = receipt.read_bytes()
        with self.assertRaises(FileExistsError):
            run_bounded_repair(customer, [], output, customer_root=self.root, provider=provider)
        self.assertEqual(before, receipt.read_bytes())
        provider.repair.assert_not_called()

    def test_legacy_command_adapter_unproven(self):
        result = legacy_binding_compatibility({}, self.file, {'acceptanceObligations': []}, self.root, {}, completion={'status': 'PASS'})
        self.assertEqual('UNKNOWN', result['classification'])

    def plan(self, changes):
        graph = production_graph(CanonicalRunner.__new__(CanonicalRunner))
        states = {a.id: verdict('REUSABLE', 'fixture committed') for a in graph.artifacts}
        states.update({k: verdict(v, 'fixture interruption/contract change') for k, v in changes.items()})
        return plan_resume(graph, states)

    def test_minimum_recompute_binding_author_not_generation(self):
        result = self.plan({'AUTHORED_BINDINGS': 'INCOMPATIBLE'})
        self.assertEqual('BindingAuthor', result['earliestRequiredStage'])
        self.assertTrue(result['providerMayBeRequired'])
        self.assertFalse(result['customerGenerationRequired'])
        self.assertFalse(result['repairAuthorityProven'])
        self.assertIn('CUSTOMER_SOURCE', result['reusable'])

    def test_fixture_b_old_proof_rejected_before_execution_then_authoring_planned(self):
        from adapter_runtime import MODEL, ExecutionContext, execute_binding
        module = self.root / 'bindings.cjs'
        module.write_text('module.exports={backend:{}};')
        plan = {'acceptanceObligations': []}
        old = binding_dependencies(plan, self.root)
        old['proofContractHash'] = 'historical-proof-v1'
        manifest = dict(runtime=MODEL, bindingModule=module.name, bindingSha256=file_hash(module), dependencyContract=old)
        path = self.root / 'old-api.json'
        path.write_text(json.dumps(manifest))
        context = ExecutionContext(self.root, 'fixture-owned', {'backend': 'http://127.0.0.1:1', 'frontend': 'http://127.0.0.1:2'})
        with patch('adapter_runtime.subprocess.Popen') as process:
            result = execute_binding(json.loads(path.read_text()), self.root, 'backend', plan,
                self.root / 'evidence/result.json', context)
        process.assert_not_called()
        self.assertEqual('BLOCKED', result['status'])
        self.assertIn('proofContractHash', result['actualResult'])
        self.assertEqual('BindingAuthor', self.plan({'AUTHORED_BINDINGS': 'INCOMPATIBLE'})['earliestRequiredStage'])

    def test_engineering_rerun_does_not_regenerate_valid_source(self):
        result = self.plan({'ENGINEERING_RESULT': 'INCOMPATIBLE'})
        self.assertEqual('IndependentEngineeringVerification', result['earliestRequiredStage'])
        self.assertFalse(result['customerGenerationRequired'])

    def test_report_reconstruction_requires_no_provider(self):
        self.commit()
        result = self.plan({'FINAL_RESULT': 'INCOMPLETE'})
        self.assertEqual(['FinalReportMaterializer'], result['requiredStages'])
        self.assertFalse(result['providerMayBeRequired'])
        # Native evidence, not an interrupted human report, remains authoritative.
        self.assertEqual('PASS', self.journal.require('stage3', self.dependencies, self.contracts)['status'])

    def test_repair_reservation_idempotent_after_restart(self):
        customer = self.root / 'customer'
        customer.mkdir()
        self.assertEqual(1, reserve_round(customer, 2, reserve=True, operation='round-a'))
        self.assertEqual(1, reserve_round(customer, 2, reserve=True, operation='round-a'))
        self.assertEqual(1, reserve_round(customer, 2))

    def test_interrupted_repair_blocks_another_provider_round(self):
        customer = self.root / 'customer'
        customer.mkdir()
        reserve_round(customer, 2, reserve=True, operation='round-a')
        with self.assertRaises(BoundaryViolation):
            reserve_round(customer, 2, reserve=True, operation='round-b')

    def test_completed_repair_keeps_budget_and_allows_next_round(self):
        customer = self.root / 'customer'
        customer.mkdir()
        reserve_round(customer, 2, reserve=True, operation='round-a')
        reserve_round(customer, 2, operation='round-a', complete=True)
        self.assertEqual(2, reserve_round(customer, 2, reserve=True, operation='round-b'))

    def test_stale_repair_context_loses_authority(self):
        result = self.plan({'ENGINEERED_SOURCE': 'STALE'})
        self.assertFalse(result['repairAuthorityProven'])
        self.assertEqual('STALE', result['artifacts']['REPAIR_CONTEXT']['classification'])
