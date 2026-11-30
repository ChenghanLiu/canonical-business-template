"""Provider representation diversity must not change canonical acceptance meaning."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

BB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BB))
import compiler
from actor_contract import actor_members
from artifact_contract import Artifact, ArtifactGraph, ArtifactStore, ArtifactUnavailable, Capability
from freeze import data_hash, freeze_manifest
from observability import observation_errors
from quality import validate_acceptance_plan
from semantic_compiler import (CodexSemanticProvider, PROMPT, SemanticCompilationError,
    SemanticCoverageError, normalize_provider_observations, unique_keys, validate_semantic_result)


def atom(index=1, text='Staff can read saved records.', behavior='PROPERTY', **observation):
    return dict(obligationId='ACC-%03d' % index, semanticKey='SEM-fact-%03d' % index,
        factKind='BUSINESS_OBSERVABLE', sourceRequirementIds=['REQ-001'], sourceQuotes={'REQ-001': text},
        actor='Staff', preconditions=[], sideEffects=[], observation=dict(kind='BACKEND_API',
        behavior=behavior, trigger='Inspect the saved view.', predicate=text,
        persistence=False, authorization=False, negativeCaseType='NONE', **observation))


class ObservationBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sources = [dict(requirementId='REQ-001', text='Staff can read saved records.', classification='REQUIRED')]
        self.raw = dict(schemaVersion=1, requirementsHash='fixture', obligations=[atom()], ambiguities=[])
        self.raw['obligations'][0]['observation']['layer'] = 'BACKEND_API'

    def run_provider(self, raw=None, sources=None, folder='candidate'):
        candidate = self.raw if raw is None else raw
        with patch.object(CodexSemanticProvider, 'invoke', return_value=candidate) as invoke:
            result = CodexSemanticProvider().compile(sources or self.sources, candidate['requirementsHash'], self.root / folder)
        self.assertEqual(1, invoke.call_count)
        return result

    def compile_atoms(self, text, atoms, folder='compile'):
        path = self.root / 'requirements.md'
        path.write_text('# Requirements\n' + text + '\n', encoding='utf-8')
        def resolve(sources, digest, output):
            return dict(schemaVersion=1, rawRequirementsHash=digest, resolutions=[])
        def invoke(sources, digest, output):
            return dict(schemaVersion=1, requirementsHash=digest, obligations=copy.deepcopy(atoms), ambiguities=[])
        with patch('requirement_resolution.CodexResolutionProvider.resolve', side_effect=resolve), \
                patch.object(CodexSemanticProvider, 'invoke', side_effect=invoke):
            return compiler.compile_acceptance_plan(path, output_dir=self.root / folder)

    def test_exact_recorded_charging_atom_crosses_boundary_without_semantic_changes(self):
        fixture = json.loads((BB / 'tests/fixtures/recorded-observation-layer.json').read_text())
        raw = fixture['result']
        with self.assertRaisesRegex(SemanticCompilationError, 'OBSERVATION_FIELDS_UNKNOWN: layer'):
            validate_semantic_result(raw, fixture['sources'], raw['requirementsHash'], require_behavior=True)
        result = self.run_provider(raw, fixture['sources'])
        expected = copy.deepcopy(raw)
        del expected['obligations'][0]['observation']['layer']
        self.assertEqual(expected, result)
        self.assertIn('layer', raw['obligations'][0]['observation'])
        self.assertEqual(('普通用户', '系统管理员'), actor_members(result['obligations'][0]['actor']))

    def test_simple_single_observation_is_unchanged_without_receipt(self):
        del self.raw['obligations'][0]['observation']['layer']
        self.assertEqual(self.raw, self.run_provider())
        self.assertFalse((self.root / 'candidate/semantic-observation-normalization.json').exists())

    def test_normalization_receipt_binds_both_hashes_and_does_not_claim_semantic_pass(self):
        original = copy.deepcopy(self.raw)
        result = self.run_provider()
        receipt = json.loads((self.root / 'candidate/semantic-observation-normalization.json').read_text())
        self.assertEqual(original, self.raw)
        self.assertEqual(data_hash(original), receipt['rawSemanticHash'])
        self.assertEqual(data_hash(result), receipt['canonicalSemanticHash'])
        self.assertEqual('NOT_PERFORMED', receipt['semanticValidation'])
        self.assertEqual('/obligations/0/observation/layer', receipt['changes'][0]['pointer'])

    def test_canonicalization_is_deterministic_and_idempotent(self):
        result, changes = normalize_provider_observations(self.raw)
        self.assertEqual((result, changes), normalize_provider_observations(self.raw))
        self.assertEqual((result, []), normalize_provider_observations(result))

    def test_prompt_names_only_kind_as_routing_field(self):
        self.assertIn('do not emit a separate layer key', PROMPT)
        self.assertIn('never an array of observations', PROMPT)
        self.assertNotIn('trigger, predicate and layer', PROMPT)

    def assert_invalid(self, value, code):
        raw = copy.deepcopy(self.raw)
        raw['obligations'][0]['observation'] = value
        with patch.object(CodexSemanticProvider, 'invoke', return_value=raw) as invoke:
            with self.assertRaisesRegex(SemanticCompilationError, code) as caught:
                CodexSemanticProvider().compile(self.sources, 'fixture', self.root / 'invalid')
        self.assertEqual(1, invoke.call_count)
        self.assertIn('ACC-001', str(caught.exception))
        self.assertIn('REQ-001', str(caught.exception))
        self.assertIn('/obligations/0/observation', str(caught.exception))

    def test_zero_observations(self):
        for value in (None, []):
            self.assert_invalid(value, 'OBSERVATION_MISSING')

    def test_missing_observation_key_has_contextual_diagnostic(self):
        raw = copy.deepcopy(self.raw)
        del raw['obligations'][0]['observation']
        with self.assertRaisesRegex(SemanticCompilationError, 'ACC-001.*OBSERVATION_MISSING'):
            self.run_provider(raw)

    def test_singleton_array_is_not_silently_unwrapped(self):
        self.assert_invalid([self.raw['obligations'][0]['observation']], 'OBSERVATION_CONTAINER')

    def test_multiple_or_duplicate_observations_are_not_merged_or_dropped(self):
        value = self.raw['obligations'][0]['observation']
        for observations in ([value, value], [value, dict(value, predicate='Different outcome')]):
            self.assert_invalid(observations, 'OBSERVATION_CARDINALITY: received 2')

    def test_malformed_container(self):
        for value in ('BACKEND_API', 4, False):
            self.assert_invalid(value, 'OBSERVATION_TYPE')

    def test_missing_fields_never_inferred_from_layer(self):
        for key in ('kind', 'trigger', 'predicate', 'persistence', 'authorization', 'negativeCaseType'):
            value = copy.deepcopy(self.raw['obligations'][0]['observation'])
            del value[key]
            self.assert_invalid(value, 'OBSERVATION_FIELDS_MISSING: ' + key)

    def test_unsupported_kind_even_if_alias_matches(self):
        value = dict(self.raw['obligations'][0]['observation'], kind='UNKNOWN', layer='UNKNOWN')
        self.assert_invalid(value, 'OBSERVATION_KIND')

    def test_conflicting_or_malformed_alias_is_not_a_second_routing_authority(self):
        for layer in ('BROWSER', 'backend_api', None, [], {}, True):
            value = dict(self.raw['obligations'][0]['observation'], layer=layer)
            self.assert_invalid(value, 'OBSERVATION_LAYER_CONFLICT')

    def test_unknown_fields_are_not_removed_by_normalization(self):
        value = dict(self.raw['obligations'][0]['observation'], outcome='invented')
        self.assert_invalid(value, 'OBSERVATION_FIELDS_UNKNOWN: outcome')

    def test_malformed_scalars_and_boolean_remain_errors(self):
        for key, value, code in [('predicate', [], 'OBSERVATION_SCALAR'), ('trigger', '', 'OBSERVATION_SCALAR'),
                                 ('persistence', 'true', 'OBSERVATION_BOOLEAN'), ('behavior', 'OTHER', 'OBSERVATION_BEHAVIOR')]:
            observation = dict(self.raw['obligations'][0]['observation'])
            observation[key] = value
            self.assert_invalid(observation, code)

    def test_cross_layer_semantic_conflict_remains_invalid(self):
        value = dict(self.raw['obligations'][0]['observation'], kind='VISUAL', layer='VISUAL', persistence=True)
        self.assert_invalid(value, 'OBSERVATION_SEMANTIC_CARDINALITY')

    def test_compound_requirement_keeps_separate_independent_behaviors(self):
        text = 'Members submit requests. Staff approve requests.'
        atoms = [atom(1, text, 'ACTION'), atom(2, text, 'ACTION')]
        for value, role, action in zip(atoms, ['Member', 'Staff'], ['Submit request.', 'Approve request.']):
            value['actor'] = role
            value['observation'].update(trigger=action, predicate=action, persistence=True, layer='BACKEND_API')
        plan, matrix = self.compile_atoms(text, atoms)
        self.assertEqual('PASS', plan['status'])
        self.assertEqual(2, len(plan['acceptanceObligations']))
        self.assertEqual([], matrix['unaccountedRequiredRequirementIds'])

    def test_crud_retains_four_independently_testable_behaviors(self):
        text = 'Staff create, read, update and delete records.'
        atoms = []
        for index, operation in enumerate(('create', 'read', 'update', 'delete'), 1):
            value = atom(index, text, 'ACTION')
            value['observation'].update(trigger=operation, predicate='Staff can ' + operation + ' records.',
                                        persistence=operation != 'read', layer='BACKEND_API')
            atoms.append(value)
        plan, _ = self.compile_atoms(text, atoms)
        self.assertEqual('PASS', plan['status'])
        self.assertEqual(['create', 'read', 'update', 'delete'], [a['action'] for a in plan['acceptanceObligations']])

    def test_multiple_metrics_remain_complete_coherent_read_model(self):
        text = 'Staff dashboard shows completed count, total duration and total cost from saved records.'
        value = atom(text=text)
        value['observation'].update(persistence=True, layer='BACKEND_API')
        plan, _ = self.compile_atoms(text, [value])
        self.assertEqual('PASS', plan['status'])
        self.assertEqual(1, len(plan['acceptanceObligations']))
        self.assertEqual(text, plan['acceptanceObligations'][0]['expectedResult'])

    def test_state_transition_retains_preconditions_effects_and_strengths(self):
        text = 'Staff can finish an active session and persist its duration and cost.'
        value = atom(text=text, behavior='ACTION')
        value['preconditions'] = ['Session is active.']
        value['sideEffects'] = ['Duration and cost persist.']
        value['observation'].update(persistence=True, authorization=True, layer='BACKEND_API')
        plan, _ = self.compile_atoms(text, [value])
        self.assertEqual('PASS', plan['status'])
        result = plan['acceptanceObligations'][0]
        self.assertEqual(value['preconditions'], result['preconditions'])
        self.assertEqual(value['sideEffects'], result['sideEffects'])
        self.assertEqual({'BACKEND_API', 'PERSISTENCE', 'AUTHORIZATION'}, set(result['evidenceRequirements']))

    def test_chinese_composite_actor_semantics_are_preserved(self):
        text = '普通用户和管理员均可查看自己的个人资料。'
        value = atom(text=text)
        value['actor'] = {'quantifier': 'EACH', 'members': ['普通用户', '管理员']}
        value['observation'].update(trigger='查看本人的个人资料', predicate=text, authorization=True, layer='BACKEND_API')
        plan, _ = self.compile_atoms(text, [value])
        self.assertEqual('PASS', plan['status'])
        self.assertEqual(value['actor'], plan['acceptanceObligations'][0]['actor'])
        self.assertEqual(text, plan['acceptanceObligations'][0]['expectedResult'])

    def test_multi_source_provenance_and_accounting_are_unchanged(self):
        sources = self.sources + [dict(requirementId='REQ-002', text='Saved records include their owner.', classification='REQUIRED')]
        raw = copy.deepcopy(self.raw)
        value = raw['obligations'][0]
        value['sourceRequirementIds'].append('REQ-002')
        value['sourceQuotes']['REQ-002'] = sources[1]['text']
        raw['sourceAccounting'] = {s['requirementId']: dict(classification='BUSINESS_OBSERVABLE',
            obligationIds=['ACC-001'], ambiguityIds=[]) for s in sources}
        result = self.run_provider(raw, sources)
        self.assertEqual(raw['sourceAccounting'], result['sourceAccounting'])
        self.assertEqual(value['sourceQuotes'], result['obligations'][0]['sourceQuotes'])
        self.assertEqual(value['sourceRequirementIds'], result['obligations'][0]['sourceRequirementIds'])

    def test_required_source_omission_still_fails_closed(self):
        result, _ = normalize_provider_observations(self.raw)
        sources = self.sources + [dict(requirementId='REQ-002', text='Another required behavior.', classification='REQUIRED')]
        with self.assertRaises(SemanticCoverageError):
            validate_semantic_result(result, sources, 'fixture', require_behavior=True)

    def test_duplicate_business_identity_and_json_keys_still_fail(self):
        raw = copy.deepcopy(self.raw)
        second = copy.deepcopy(raw['obligations'][0])
        second['obligationId'] = 'ACC-002'
        raw['obligations'].append(second)
        with self.assertRaisesRegex(SemanticCompilationError, 'duplicate semantic identity'):
            self.run_provider(raw)
        with self.assertRaisesRegex(SemanticCompilationError, 'Duplicate JSON key: kind'):
            json.loads('{"kind":"BACKEND_API","kind":"BROWSER"}', object_pairs_hook=unique_keys)

    def test_frozen_plan_identity_matches_canonical_candidate(self):
        text = self.sources[0]['text']
        plan, matrix = self.compile_atoms(text, self.raw['obligations'])
        canonical, _ = normalize_provider_observations(self.raw)
        other, other_matrix = self.compile_atoms(text, canonical['obligations'], 'canonical')
        self.assertEqual(plan, other)
        self.assertEqual(freeze_manifest(plan['source']['requirementsHash'], plan, matrix, 'PASS'),
                         freeze_manifest(other['source']['requirementsHash'], other, other_matrix, 'PASS'))
        plan['acceptanceObligations'][0]['observableBehavior']['layer'] = 'BACKEND_API'
        self.assertEqual('FAIL', validate_acceptance_plan(plan)['status'])

    def test_actor_error_is_not_repaired_by_alias_normalization(self):
        raw = copy.deepcopy(self.raw)
        raw['obligations'][0]['actor'] = None
        raw['obligations'][0]['observation'].update(behavior='ACTION')
        with self.assertRaisesRegex(SemanticCompilationError, 'participant actor'):
            self.run_provider(raw)

    def test_file_producer_retains_exact_raw_output(self):
        raw_bytes = json.dumps(self.raw).encode()
        def respond(prompt, workspace, timeout):
            (workspace / 'semantic-compilation.json').write_bytes(raw_bytes)
            return {'status': 'PASS'}
        with patch('generation.provider.boundary.CodexCliProvider.run', side_effect=respond):
            result = CodexSemanticProvider().compile(self.sources, 'fixture', self.root / 'file')
        self.assertNotIn('layer', result['obligations'][0]['observation'])
        self.assertEqual(raw_bytes, (self.root / 'file/semantic-compilation/semantic-compilation.json').read_bytes())

    def test_coverage_recovery_uses_same_canonicalization_without_semantic_drift(self):
        sources = [dict(self.sources[0], text='Context: ' + self.sources[0]['text'])]
        corrected = copy.deepcopy(self.raw)
        corrected['obligations'][0]['sourceQuotes']['REQ-001'] = sources[0]['text']
        with patch.object(CodexSemanticProvider, 'invoke', side_effect=[self.raw, corrected]) as invoke:
            result = CodexSemanticProvider().compile(sources, 'fixture', self.root / 'recovery')
        self.assertEqual(2, invoke.call_count)
        self.assertEqual(corrected['obligations'][0]['sourceQuotes'], result['obligations'][0]['sourceQuotes'])
        self.assertNotIn('layer', result['obligations'][0]['observation'])

    def test_root_cause_propagation_retains_owner_pointer_and_single_producer(self):
        raw = copy.deepcopy(self.raw)
        raw['obligations'][0]['observation']['layer'] = 'BROWSER'
        def compile_bad(_):
            self.run_provider(raw)
        def downstream(_):
            self.fail('Downstream capability must not execute')
        graph = ArtifactGraph([Artifact('ACCEPTANCE', lambda _: None), Artifact('DOWNSTREAM', lambda _: None)],
            [Capability('AcceptanceCompiler', (), ('ACCEPTANCE',), compile_bad),
             Capability('Dependent', ('ACCEPTANCE',), ('DOWNSTREAM',), downstream)], ['DOWNSTREAM'])
        store = ArtifactStore(graph, {}, self.root / 'trace.json')
        with self.assertRaises(ArtifactUnavailable):
            store.require('DOWNSTREAM')
        root = store.states['DOWNSTREAM']['rootCause']
        self.assertEqual('AcceptanceCompiler', root['producer'])
        self.assertEqual('FRAMEWORK', root['owner'])
        self.assertIn('OBSERVATION_LAYER_CONFLICT', root['reason'])
        self.assertIn('ACC-001', root['reason'])


if __name__ == '__main__':
    unittest.main()
