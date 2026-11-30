"""Offline CLI transport and schema/validator compatibility, never a live model."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator

BB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BB))
from generation.provider import boundary
from generation.provider.structured import SchemaConstrainedCodexProvider
from requirement_resolution import (CONFIDENCE, RESOLUTION_FIELDS, RESOLUTION_MODES,
    OUTPUT_SCHEMA_VERSION, CodexResolutionProvider, RequirementResolutionError,
    RequirementResolutionProviderError, resolution_output_schema, validate_resolution_result)


class ResolutionOutputSchemaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sources = [dict(requirementId='REQ-001', text='Staff can view records.', classification='REQUIRED')]
        self.item = dict(resolutionId='RES-001', sourceRequirementId='REQ-001', originalText=self.sources[0]['text'],
            ambiguity='Whose records?', chosenInterpretation='Own records.', rationale='Least privilege.',
            confidence='HIGH', resolutionMode='AUTONOMOUS', resolvedRequirementText='Staff can view their own records.',
            supportingSourceRequirementIds=['REQ-001'])
        self.value = dict(schemaVersion=1, rawRequirementsHash='fixture', resolutions=[self.item])
        self.schema = resolution_output_schema(self.sources)
        self.validator = Draft202012Validator(self.schema)
        self.framework = self.root / 'framework'
        self.framework.mkdir()
        self.calls = []

    def resolve(self, invoke):
        with patch('generation.provider.availability.subprocess.run', side_effect=invoke), \
                patch.object(boundary, 'tree_hash', return_value='unchanged'), \
                patch.object(boundary, 'configured_codex_model', return_value='gpt-5.6-terra'):
            return CodexResolutionProvider().resolve(self.sources, 'fixture', self.root / 'output')

    def responder(self, value=None):
        def invoke(command, **kwargs):
            self.calls.append(command)
            path = Path(command[command.index('--output-last-message') + 1])
            path.write_text(json.dumps(self.value if value is None else value))
            return subprocess.CompletedProcess(command, 0, 'ordinary CLI logs', '')
        return invoke

    def test_generated_schema_is_valid_strict_subset(self):
        Draft202012Validator.check_schema(self.schema)
        def check(node):
            if isinstance(node, dict):
                if node.get('type') == 'object':
                    self.assertIs(False, node['additionalProperties'])
                    self.assertEqual(set(node['required']), set(node['properties']))
                for value in node.values():
                    check(value)
            elif isinstance(node, list):
                for value in node:
                    check(value)
        check(self.schema)

    def test_schema_uses_authoritative_fields_and_enums(self):
        fields = self.schema['properties']['resolutions']['items']
        self.assertEqual(RESOLUTION_FIELDS, set(fields['properties']))
        self.assertEqual(CONFIDENCE, set(fields['properties']['confidence']['enum']))
        self.assertEqual(RESOLUTION_MODES, set(fields['properties']['resolutionMode']['enum']))

    def test_canonical_valid_empty_and_material_resolutions_match(self):
        for records in ([], [self.item]):
            value = dict(self.value, resolutions=records)
            self.validator.validate(value)
            self.assertEqual(value, validate_resolution_result(value, self.sources, 'fixture'))

    def test_extra_fields_rejected_at_root_and_nested_record(self):
        for nested in (False, True):
            value = copy.deepcopy(self.value)
            (value['resolutions'][0] if nested else value)['unexpected'] = 'alias'
            self.assertFalse(self.validator.is_valid(value))
            with self.assertRaises(RequirementResolutionError):
                validate_resolution_result(value, self.sources, 'fixture')

    def test_every_required_field_is_required_by_both_contracts(self):
        for field in self.value:
            value = dict(self.value)
            del value[field]
            self.assertFalse(self.validator.is_valid(value))
            with self.assertRaises(RequirementResolutionError):
                validate_resolution_result(value, self.sources, 'fixture')
        for field in RESOLUTION_FIELDS:
            value = copy.deepcopy(self.value)
            del value['resolutions'][0][field]
            self.assertFalse(self.validator.is_valid(value))
            with self.assertRaises(RequirementResolutionError):
                validate_resolution_result(value, self.sources, 'fixture')

    def test_invalid_enums_scalar_and_nested_support_types_rejected(self):
        for field, bad in [('confidence', 'CERTAIN'), ('resolutionMode', 'GUESS'),
                           ('ambiguity', []), ('supportingSourceRequirementIds', 'REQ-001'),
                           ('supportingSourceRequirementIds', [{'actor': 'Staff'}])]:
            value = copy.deepcopy(self.value)
            value['resolutions'][0][field] = bad
            self.assertFalse(self.validator.is_valid(value))
            with self.assertRaises(RequirementResolutionError):
                validate_resolution_result(value, self.sources, 'fixture')

    def test_collection_bounds_and_wrong_empty_container_match_validator(self):
        for records in ([self.item, self.item], {}, '', None):
            value = dict(self.value, resolutions=records)
            self.assertFalse(self.validator.is_valid(value))
            with self.assertRaises(RequirementResolutionError):
                validate_resolution_result(value, self.sources, 'fixture')

    def test_schema_valid_wrong_source_truth_is_rejected_by_canonical_validator(self):
        for field, value in [('originalText', 'Invented source'), ('sourceRequirementId', 'REQ-999'),
                             ('supportingSourceRequirementIds', ['REQ-999'])]:
            candidate = copy.deepcopy(self.value)
            candidate['resolutions'][0][field] = value
            self.validator.validate(candidate)
            with self.assertRaises(RequirementResolutionError):
                validate_resolution_result(candidate, self.sources, 'fixture')

    def test_schema_success_does_not_bypass_host_validation_or_retry_semantics(self):
        invalid = dict(self.value, rawRequirementsHash='another input')
        self.validator.validate(invalid)
        with self.assertRaisesRegex(RequirementResolutionError, 'raw hash mismatch'):
            self.resolve(self.responder(invalid))
        self.assertEqual(1, len(self.calls))
        self.assertFalse((self.root / 'output/requirement-resolution/requirements-resolution.json').exists())

    def test_actual_command_and_receipt_bind_schema_and_terra(self):
        result = self.resolve(self.responder())
        self.assertEqual(self.value, result)
        receipt = json.loads((self.root / 'output/requirements-resolution-invocation.json').read_text())
        self.assertEqual(OUTPUT_SCHEMA_VERSION, receipt['outputSchemaVersion'])
        self.assertEqual(boundary.file_hash(receipt['outputSchemaPath']), receipt['outputSchemaSha256'])
        self.assertEqual('gpt-5.6-terra', receipt['model'])
        self.assertEqual(receipt['outputSchemaSha256'], receipt['structuredOutput']['schemaSha256'])
        self.assertEqual(1, receipt['attemptsExecuted'])
        self.assertTrue(receipt['schemaUnchanged'])
        command = self.calls[0]
        self.assertIn('--output-schema', command)
        self.assertIn('--output-last-message', command)
        self.assertIn('workspace-write', command)
        self.assertEqual('-', command[-1])
        canonical = self.root / 'output/requirement-resolution/requirements-resolution.json'
        self.assertEqual(result, json.loads(canonical.read_text()))

    def test_retry_preserves_schema_model_prompt_and_cleans_partial_response(self):
        hashes, prompts, commands = [], [], []
        def invoke(command, **kwargs):
            path = Path(command[command.index('--output-last-message')+1])
            self.assertFalse(path.exists())
            hashes.append(boundary.file_hash(command[command.index('--output-schema')+1]))
            commands.append(list(command))
            prompts.append(kwargs['input'])
            if len(commands) == 1:
                path.write_text('partial invalid response')
                os.environ['CODEX_MODEL'] = 'gpt-5.5'
                return subprocess.CompletedProcess(command, 1, 'partial', 'stream disconnected')
            path.write_text(json.dumps(self.value))
            return subprocess.CompletedProcess(command, 0, '', '')
        with patch.dict(os.environ):
            self.assertEqual(self.value, self.resolve(invoke))
        self.assertEqual(2, len(commands))
        self.assertEqual(commands[0], commands[1])
        self.assertEqual(hashes[0], hashes[1])
        self.assertEqual(prompts[0], prompts[1])
        receipt = json.loads((self.root / 'output/requirements-resolution-invocation.json').read_text())
        self.assertEqual(2, receipt['attemptsExecuted'])
        self.assertEqual('partial invalid response', (Path(receipt['attempts'][0]['failedSourceRef']) / 'provider-final-response.json').read_text())

    def test_exhausted_transport_is_bounded_without_fallback(self):
        def invoke(command, **kwargs):
            self.calls.append(command)
            return subprocess.CompletedProcess(command, 1, '', 'stream disconnected')
        with self.assertRaises(RequirementResolutionProviderError):
            self.resolve(invoke)
        self.assertEqual(2, len(self.calls))
        self.assertEqual(self.calls[0], self.calls[1])

    def test_unsupported_cli_schema_and_provider_refusal_are_not_retried(self):
        def invoke(command, **kwargs):
            self.calls.append(command)
            return subprocess.CompletedProcess(command, 1, '', 'unexpected argument --output-schema')
        with self.assertRaises(RequirementResolutionProviderError):
            self.resolve(invoke)
        self.assertEqual(1, len(self.calls))

    def test_canonical_file_and_stdout_cannot_bypass_missing_final_response(self):
        def invoke(command, **kwargs):
            (Path(kwargs['cwd']) / 'requirements-resolution.json').write_text(json.dumps(self.value))
            return subprocess.CompletedProcess(command, 0, json.dumps(self.value), '')
        with self.assertRaisesRegex(RequirementResolutionError, 'no file/stdout fallback'):
            self.resolve(invoke)

    def test_conflicting_file_is_preserved_and_rejected(self):
        def invoke(command, **kwargs):
            (Path(kwargs['cwd']) / 'requirements-resolution.json').write_text(json.dumps(dict(self.value, resolutions=[])))
            return self.responder()(command, **kwargs)
        with self.assertRaisesRegex(RequirementResolutionError, 'conflict'):
            self.resolve(invoke)
        self.assertEqual([], json.loads((self.root / 'output/requirement-resolution/requirements-resolution.json').read_text())['resolutions'])

    def test_malformed_response_and_duplicate_keys_fail_without_materialization(self):
        def invoke(command, **kwargs):
            Path(command[command.index('--output-last-message')+1]).write_text('{"schemaVersion":1,"schemaVersion":1}')
            return subprocess.CompletedProcess(command, 0, '', '')
        with self.assertRaisesRegex(RequirementResolutionError, 'Duplicate JSON key'):
            self.resolve(invoke)
        self.assertFalse((self.root / 'output/requirement-resolution/requirements-resolution.json').exists())

    def test_schema_mutation_blocks_retry_and_retains_owner(self):
        def invoke(command, **kwargs):
            self.calls.append(command)
            Path(command[command.index('--output-schema')+1]).write_text('{}')
            return subprocess.CompletedProcess(command, 1, '', 'stream disconnected')
        with self.assertRaisesRegex(boundary.BoundaryError, 'protected inputs'):
            self.resolve(invoke)
        self.assertEqual(1, len(self.calls))
        receipt = next((self.root / 'output').glob('provider-attempts-*/attempt-1.json'))
        self.assertEqual('FRAMEWORK', json.loads(receipt.read_text())['failureOwner'])

    def test_stale_response_and_writable_schema_are_rejected_before_process(self):
        workspace = self.root / 'customer'
        workspace.mkdir()
        schema = self.root / 'schema.json'
        schema.write_text('{}')
        response = workspace / 'response.json'
        response.write_text('{}')
        provider = SchemaConstrainedCodexProvider(schema, response, customer_root=self.root)
        with self.assertRaisesRegex(boundary.BoundaryError, 'fresh'):
            provider.command(workspace)
        provider = SchemaConstrainedCodexProvider(response, workspace / 'new.json', customer_root=self.root)
        with self.assertRaisesRegex(boundary.BoundaryError, 'protected file'):
            provider.command(workspace)

    def test_other_provider_commands_and_binding_contract_do_not_gain_schema(self):
        from artifact_compatibility import PROOF_FILES, binding_dependencies
        self.assertNotIn('--output-schema', boundary.CodexCliProvider().command(self.root))
        self.assertNotIn('requirement_resolution.py', PROOF_FILES)
        self.assertNotIn('generation/provider/structured.py', PROOF_FILES)
        customer = self.root / 'existing-customer'
        customer.mkdir()
        (customer / 'app.js').write_text('existing source')
        plan = {'acceptanceObligations': []}
        before = binding_dependencies(plan, customer)
        source_hash = boundary.tree_hash(customer)
        # Recompiling a transport schema is not a binding/source migration.
        resolution_output_schema(self.sources + [dict(self.sources[0], requirementId='REQ-002')])
        self.assertEqual(before, binding_dependencies(plan, customer))
        self.assertEqual(source_hash, boundary.tree_hash(customer))

    def test_identical_redundant_canonical_file_is_validated_and_not_rewritten(self):
        raw = json.dumps(self.value, separators=(',', ':'))
        def invoke(command, **kwargs):
            (Path(kwargs['cwd']) / 'requirements-resolution.json').write_text(raw)
            return self.responder()(command, **kwargs)
        self.assertEqual(self.value, self.resolve(invoke))
        self.assertEqual(raw, (self.root / 'output/requirement-resolution/requirements-resolution.json').read_text())

    def test_invalid_schema_error_never_downgrades_to_prompt_only(self):
        def invoke(command, **kwargs):
            self.calls.append(command)
            return subprocess.CompletedProcess(command, 1, '', 'HTTP 400 invalid_json_schema')
        with self.assertRaises(RequirementResolutionProviderError):
            self.resolve(invoke)
        self.assertEqual(1, len(self.calls))
        self.assertIn('--output-schema', self.calls[0])

    def test_scalar_types_and_whitespace_are_not_schema_only_checks(self):
        for key in ('ambiguity', 'chosenInterpretation', 'rationale', 'resolvedRequirementText'):
            for bad in (None, False, '   ', 4, {}):
                value = copy.deepcopy(self.value)
                value['resolutions'][0][key] = bad
                self.assertFalse(self.validator.is_valid(value))
                with self.assertRaises(RequirementResolutionError):
                    validate_resolution_result(value, self.sources, 'fixture')

    def test_stage1_producer_identity_includes_transport_schema_implementation(self):
        import inspect
        from canonical_provenance import artifact_contract
        source = inspect.getsource(artifact_contract)
        self.assertIn('requirement_resolution.py', source)
        self.assertIn('generation/provider/structured.py', source)
        self.assertIn('generation/provider/availability.py', source)

    def test_semantic_observation_actor_and_sparse_provenance_are_not_rewritten(self):
        from semantic_compiler import CodexSemanticProvider
        source = __import__('inspect').getsource(CodexSemanticProvider.invoke)
        self.assertNotIn('SchemaConstrainedCodexProvider', source)
        from observability import actor_errors
        observation = dict(kind='BACKEND_API', behavior='ACTION', persistence=False,
            authorization=True, negativeCaseType='NONE', trigger='Read', predicate='Saved view')
        self.assertTrue(actor_errors({'quantifier': 'ANY', 'members': ['Staff']}, observation, []))


if __name__ == '__main__':
    unittest.main()
