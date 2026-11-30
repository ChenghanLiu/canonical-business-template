import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


BLACKBOX = Path(__file__).resolve().parents[2]
if str(BLACKBOX) not in sys.path:
    sys.path.insert(0, str(BLACKBOX))

from generation.provider import boundary
from repair.bounded_repair import CodexRepairProvider


class ProviderModelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.home = self.root / "codex-home"
        self.home.mkdir()
        self.environment = patch.dict(os.environ, {"CODEX_HOME": str(self.home)})
        self.environment.start()
        os.environ.pop("CODEX_MODEL", None)
        self.catalog = self.home / "models_cache.json"
        self.catalog.write_text(json.dumps({"models": [
            {"slug": "gpt-5.6-terra", "visibility": "list"},
            {"slug": "gpt-6-astra", "visibility": "list"},
            {"slug": "gpt-5.5", "visibility": "list"},
            {"slug": "gpt-5.3-codex-spark", "visibility": "list"},
            {"slug": "codex-auto-review", "visibility": "hide"},
        ]}))
        self.customer = self.root / "customer"
        self.adapters = self.root / "acceptance-adapters"
        self.customer.mkdir()
        self.adapters.mkdir()
        self.prompt = self.root / "prompt.md"
        self.prompt.write_text("Fixture prompt; no live provider invocation.")

    def tearDown(self):
        self.environment.stop()
        self.temp.cleanup()

    def assert_model(self, command, model):
        self.assertEqual(1, command.count("--model"))
        self.assertEqual(model, command[command.index("--model") + 1])
        self.assertNotIn("gpt-5.3-codex-spark", command)
        self.assertIn("workspace-write", command)
        self.assertNotIn("--add-dir", command)
        self.assertEqual("-", command[-1])

    def test_default_overrides_user_spark_configuration(self):
        (self.home / "config.toml").write_text('model = "gpt-5.3-codex-spark"\n')
        self.assertEqual("gpt-5.6-terra", boundary.configured_codex_model())
        self.assert_model(boundary.confined_codex_command(self.customer), "gpt-5.6-terra")

    def test_configured_model_propagates_to_generation_invocation(self):
        os.environ["CODEX_MODEL"] = "gpt-5.5"
        with patch.object(boundary.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "ok", "")) as run:
            result = boundary.CodexCliProvider(customer_root=self.root).run(self.prompt, self.customer, 30)
        self.assertEqual("PASS", result["status"])
        self.assert_model(run.call_args[0][0], "gpt-5.5")
        self.assertEqual(str(self.customer.resolve()), run.call_args[1]["cwd"])

    def test_configured_model_propagates_to_adapter_generation_invocation(self):
        os.environ["CODEX_MODEL"] = "gpt-5.5"
        with patch.object(boundary.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "ok", "")) as run:
            result = boundary.CodexCliProvider(customer_root=self.root).run(self.prompt, self.adapters, 30)
        self.assertEqual("PASS", result["status"])
        self.assert_model(run.call_args[0][0], "gpt-5.5")
        self.assertEqual(str(self.adapters.resolve()), run.call_args[1]["cwd"])

    def test_timeout_receipt_normalizes_partial_subprocess_bytes(self):
        error = subprocess.TimeoutExpired([], 30, output=b'partial output\xff', stderr=b'stream disconnected')
        with patch.object(boundary.subprocess, "run", side_effect=error) as run:
            result = boundary.CodexCliProvider(customer_root=self.root).run(self.prompt, self.customer, 30)
        self.assertEqual("TIMEOUT", result["status"])
        self.assertEqual("partial output\ufffd", result["stdout"])
        self.assertEqual("stream disconnected", result["stderr"])
        self.assertEqual(result, json.loads(json.dumps(result)))
        self.assertEqual(2, run.call_count)
        self.assertEqual(30, run.call_args.kwargs["timeout"])

    def test_configured_model_propagates_to_repair_invocation(self):
        os.environ["CODEX_MODEL"] = "gpt-5.5"
        with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "ok", "")) as run:
            result = CodexRepairProvider(customer_root=self.root).repair(self.prompt, self.customer, self.customer / "repair-result.json", 30)
        self.assertEqual("PASS", result["status"])
        self.assert_model(run.call_args[0][0], "gpt-5.5")
        self.assertEqual(str(self.customer.resolve()), run.call_args[1]["cwd"])

    def test_all_default_paths_share_the_same_general_model(self):
        commands = [boundary.CodexCliProvider().command(self.customer), boundary.CodexCliProvider().command(self.adapters), CodexRepairProvider().command(self.customer)]
        for command in commands:
            self.assert_model(command, "gpt-5.6-terra")

    def assert_receipt_model(self, result, model):
        self.assertEqual(model, result['model'])
        for attempt in result['attempts']:
            self.assert_model(attempt['command'], model)
            self.assertEqual(model, attempt['model'])
            saved = json.loads(Path(attempt['evidenceRef']).read_text())
            self.assertEqual(model, saved['model'])
        saved = json.loads((Path(result['availabilityEvidence']) / 'provider-availability-result.json').read_text())
        self.assertEqual(model, saved['model'])

    def test_default_and_override_reach_whole_app_stage2_and_its_receipt(self):
        framework = self.root / 'framework'
        framework.mkdir()
        manifest = self.root / 'prompt-manifest.json'
        manifest.write_text(json.dumps({'hashes': {'compiledGenerationPromptHash': 'fixture'}}))
        for index, model in enumerate(('gpt-5.6-terra', 'gpt-6-astra')):
            if index:
                os.environ['CODEX_MODEL'] = model
            with patch.object(subprocess, 'run', return_value=subprocess.CompletedProcess([], 1, '', 'Model unavailable')) as run, \
                    patch.object(boundary, 'wait_for_result_path', return_value={'found': False}):
                result = boundary.execute_stage2_generation(framework, self.prompt, manifest, [],
                    'fixture-%s' % index, provider=boundary.CodexCliProvider(self.root), customer_root=self.root)
            self.assertEqual(1, run.call_count)
            self.assert_model(run.call_args.args[0], model)
            self.assert_receipt_model(result['invocation'], model)
            persisted = json.loads((Path(result['customerWorkspace']).parent / 'stage2-generation-result.json').read_text())
            self.assertEqual(model, persisted['invocation']['model'])

    def test_native_binding_author_preserves_configured_model_in_receipt(self):
        from canonical_services import NativeServices
        framework = self.root / 'framework'
        framework.mkdir()
        for index, model in enumerate(('gpt-5.6-terra', 'gpt-6-astra')):
            if index:
                os.environ['CODEX_MODEL'] = model
            output = self.root / ('author-%s' % index)
            def write(relative, value):
                (output / relative).write_text(json.dumps(value))
            runner = SimpleNamespace(output=output, framework=framework, config={}, protected={}, write=write)
            def invoke(command, **kwargs):
                (Path(kwargs['cwd']) / 'bindings.cjs').write_text('module.exports = {};\n')
                return subprocess.CompletedProcess(command, 0, 'fixture only', '')
            with patch.object(subprocess, 'run', side_effect=invoke) as run:
                result = NativeServices().author(runner, {'path': str(self.prompt)},
                    {'path': str(self.customer), 'sha256': boundary.tree_hash(self.customer)})
            self.assertTrue(Path(result['path']).is_file())
            self.assertEqual(1, run.call_count)
            self.assert_receipt_model(json.loads((output / 'bindings/author-invocation.json').read_text()), model)

    def test_stage1_receipts_use_invoked_model_not_later_environment(self):
        from requirement_resolution import CodexResolutionProvider, RequirementResolutionProviderError
        from semantic_compiler import CodexSemanticProvider, SemanticProviderError
        sources = [{'requirementId': 'REQ-001', 'text': 'Staff can view records.', 'classification': 'REQUIRED'}]
        for kind in ('resolution', 'semantic'):
            for index, model in enumerate(('gpt-5.6-terra', 'gpt-6-astra')):
                os.environ.pop('CODEX_MODEL', None)
                if index:
                    os.environ['CODEX_MODEL'] = model
                output = self.root / ('%s-%s' % (kind, index))
                def invoke(command, **kwargs):
                    os.environ['CODEX_MODEL'] = 'gpt-5.5'
                    return subprocess.CompletedProcess(command, 1, '', 'Selected model unavailable')
                with patch.object(subprocess, 'run', side_effect=invoke) as run, \
                        patch.object(boundary, 'tree_hash', return_value='unchanged'):
                    with self.assertRaises((RequirementResolutionProviderError, SemanticProviderError)) as raised:
                        if kind == 'resolution':
                            CodexResolutionProvider().resolve(sources, 'fixture', output)
                        else:
                            CodexSemanticProvider().compile(sources, 'fixture', output)
                self.assertEqual('PROVIDER', raised.exception.owner)
                self.assertEqual(1, run.call_count)
                name = 'requirements-resolution' if kind == 'resolution' else 'semantic-compilation'
                self.assert_receipt_model(json.loads((output / (name + '-invocation.json')).read_text()), model)
                self.assertFalse((output / 'coverage-recovery').exists())

    def test_semantic_coverage_correction_keeps_operator_model(self):
        from semantic_compiler import CodexSemanticProvider
        sys.path.insert(0, str(BLACKBOX / 'tests'))
        from test_semantic_recovery import SemanticRecoveryTests
        fixture = SemanticRecoveryTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        responses = iter((fixture.original, fixture.corrected))
        os.environ['CODEX_MODEL'] = 'gpt-6-astra'
        def invoke(command, **kwargs):
            (Path(kwargs['cwd']) / 'semantic-compilation.json').write_text(json.dumps(next(responses)))
            return subprocess.CompletedProcess(command, 0, '', '')
        with patch.object(subprocess, 'run', side_effect=invoke) as run, \
                patch.object(boundary, 'tree_hash', return_value='unchanged'):
            result = CodexSemanticProvider().compile(fixture.sources, 'fixture', fixture.root)
        self.assertEqual(fixture.corrected, result)
        self.assertEqual(2, run.call_count)
        for folder in (fixture.root, fixture.root / 'coverage-recovery'):
            self.assert_receipt_model(json.loads((folder / 'semantic-compilation-invocation.json').read_text()), 'gpt-6-astra')

    def test_transport_retry_keeps_model_despite_environment_change(self):
        os.environ['CODEX_MODEL'] = 'gpt-6-astra'
        calls = []
        def invoke(command, **kwargs):
            calls.append(list(command))
            os.environ['CODEX_MODEL'] = 'gpt-5.6-terra'
            if len(calls) == 1:
                raise subprocess.TimeoutExpired(command, 30)
            return subprocess.CompletedProcess(command, 0, 'fixture only', '')
        with patch.object(subprocess, 'run', side_effect=invoke):
            result = boundary.CodexCliProvider(self.root).run(self.prompt, self.customer, 30)
        self.assertEqual(2, len(calls))
        self.assertEqual(calls[0], calls[1])
        self.assert_receipt_model(result, 'gpt-6-astra')

    def test_repair_receipt_and_retry_use_same_model_without_budget_change(self):
        from repair.bounded_repair import MAX_REPAIR_ROUNDS, reserve_round
        reserve_round(self.customer, MAX_REPAIR_ROUNDS, reserve=True, operation='fixture')
        reserve_round(self.customer, MAX_REPAIR_ROUNDS, operation='fixture', complete=True)
        budget = self.customer.parent / '.customer-stage6-budget.json'
        before = budget.read_bytes()
        for index, model in enumerate(('gpt-5.6-terra', 'gpt-6-astra')):
            if index:
                os.environ['CODEX_MODEL'] = model
            with patch.object(subprocess, 'run', side_effect=[
                    subprocess.CompletedProcess([], 1, '', 'stream disconnected'),
                    subprocess.CompletedProcess([], 0, '', '')]):
                result = CodexRepairProvider(self.root).repair(self.prompt, self.customer, self.customer / 'repair-result.json', 30)
            self.assert_receipt_model(result, model)
            self.assertEqual(2, result['attemptsExecuted'])
            self.assertEqual(before, budget.read_bytes())
            self.assertEqual(1, reserve_round(self.customer, MAX_REPAIR_ROUNDS))
        self.assertEqual(2, MAX_REPAIR_ROUNDS)

    def test_model_selection_does_not_change_frozen_acceptance_or_prompt(self):
        sys.path.insert(0, str(BLACKBOX / 'tests'))
        from semantic_fixture import use_recorded_semantics
        from compiler import write_outputs
        from generation.prompt_compiler import compile_generation_prompt
        use_recorded_semantics(self)
        raw = self.root / 'requirements.md'
        raw.write_text('# Approval Desk\n- Employee can submit a request.\n'
                       '- Manager can approve submitted request and inventory quantity decreases.\n'
                       '- Unauthorized user cannot approve submitted request.\n')
        _, _, _, plan, _ = write_outputs(raw, self.root / 'stage1')
        frozen = boundary.snapshot_files([raw] + list((self.root / 'stage1').rglob('*.json')))
        prompts = []
        for index, model in enumerate(('gpt-5.6-terra', 'gpt-6-astra')):
            if index:
                os.environ['CODEX_MODEL'] = model
            self.assert_model(boundary.confined_codex_command(self.customer), model)
            compiled = compile_generation_prompt(raw, plan, self.root / 'stage1/requirement-coverage-matrix.json',
                self.root / ('prompt-%s' % index))
            prompts.append(compiled['manifest']['hashes']['compiledGenerationPromptHash'])
            boundary.verify_snapshot(frozen, 'Frozen acceptance truth')
        self.assertEqual(prompts[0], prompts[1])

    def test_no_astra_literal_remains_in_production_python(self):
        for path in BLACKBOX.rglob('*.py'):
            if 'tests' not in path.relative_to(BLACKBOX).parts:
                self.assertNotIn('gpt-6-astra', path.read_text(), str(path))

    def test_missing_default_in_catalog_fails_without_selecting_astra(self):
        self.catalog.write_text(json.dumps({'models': [{'slug': 'gpt-6-astra', 'visibility': 'list'}]}))
        with patch.object(subprocess, 'run') as run, self.assertRaisesRegex(boundary.BoundaryError, 'Unsupported CODEX_MODEL'):
            boundary.CodexCliProvider(self.root).run(self.prompt, self.customer, 30)
        run.assert_not_called()

    def test_missing_catalog_and_live_rejection_never_switches_selected_model(self):
        self.catalog.unlink()
        os.environ['CODEX_MODEL'] = 'operator-selected-unavailable-model'
        with patch.object(subprocess, 'run', return_value=subprocess.CompletedProcess([], 1, '', 'Selected model is unavailable')) as run:
            result = boundary.CodexCliProvider(self.root).run(self.prompt, self.customer, 30)
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('PROVIDER', result['failureOwner'])
        self.assertEqual(1, run.call_count)
        self.assert_receipt_model(result, 'operator-selected-unavailable-model')

    def test_explicit_spark_is_rejected_without_invocation(self):
        os.environ["CODEX_MODEL"] = "gpt-5.3-codex-spark"
        with patch.object(subprocess, "run") as run, self.assertRaisesRegex(boundary.BoundaryError, "general model"):
            boundary.CodexCliProvider(customer_root=self.root).run(self.prompt, self.customer, 30)
        run.assert_not_called()

    def test_malformed_model_identifiers_fail_closed(self):
        for model in ["", " ", "gpt-5.5 --sandbox danger-full-access", "../gpt-5.5", "gpt-5.5\n", "--model", "x" * 129]:
            with self.subTest(model=model), patch.dict(os.environ, {"CODEX_MODEL": model}), self.assertRaisesRegex(boundary.BoundaryError, "Invalid CODEX_MODEL"):
                boundary.confined_codex_command(self.customer)

    def test_unsupported_explicit_model_fails_without_fallback(self):
        os.environ["CODEX_MODEL"] = "not-an-installed-model"
        with patch.object(subprocess, "run") as run, self.assertRaisesRegex(boundary.BoundaryError, "Unsupported CODEX_MODEL"):
            boundary.CodexCliProvider(customer_root=self.root).run(self.prompt, self.customer, 30)
        run.assert_not_called()

    def test_hidden_noninteractive_catalog_model_is_not_a_workflow_default(self):
        os.environ["CODEX_MODEL"] = "codex-auto-review"
        with self.assertRaisesRegex(boundary.BoundaryError, "Unsupported CODEX_MODEL"):
            boundary.configured_codex_model()

    def test_missing_catalog_defers_availability_to_cli_without_changing_model(self):
        self.catalog.unlink()
        os.environ["CODEX_MODEL"] = "gpt-5.5"
        self.assert_model(boundary.confined_codex_command(self.customer), "gpt-5.5")

    def test_malformed_catalog_fails_clearly(self):
        for payload in ["not json", "{}", '{"models": null}', '{"models": []}', '{"models": [null]}']:
            with self.subTest(payload=payload):
                self.catalog.write_text(payload)
                with self.assertRaisesRegex(boundary.BoundaryError, "Cannot validate CODEX_MODEL"):
                    boundary.configured_codex_model()

    def test_provider_rejection_is_preserved_without_model_cascade(self):
        os.environ["CODEX_MODEL"] = "gpt-5.5"
        with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "Selected model is not supported for this account.")) as run:
            result = boundary.CodexCliProvider(customer_root=self.root).run(self.prompt, self.customer, 30)
        self.assertEqual("FAIL", result["status"])
        self.assertIn("not supported", result["stderr"])
        self.assertEqual(1, run.call_count)
        self.assert_model(run.call_args[0][0], "gpt-5.5")

    def test_managed_auth_and_confinement_options_are_unchanged(self):
        command = boundary.confined_codex_command(self.customer)
        self.assertEqual(["codex", "--ask-for-approval", "never", "--sandbox", "workspace-write", "exec"], command[:6])
        self.assertNotIn("--oss", command)
        self.assertNotIn("--ignore-user-config", command)
        self.assertNotIn("--api-key", command)
        result = boundary.validate_codex_confinement(command, self.customer, self.customer, customer_root=self.root, result_path=self.customer / "generation-result.json")
        self.assertEqual("PASS", result["status"])

    def test_preflight_reports_the_configured_model(self):
        os.environ["CODEX_MODEL"] = "gpt-5.5"
        self.assertEqual("gpt-5.5", boundary.provider_preflight()["configuredModel"])

    def test_structured_stdout_materializes_only_after_validation(self):
        target = self.root / "structured.json"
        result = boundary.materialize_structured_stdout({"stdout": '{"request":"current"}'}, target,
                                                        lambda item: self.assertEqual({"request": "current"}, item))
        self.assertTrue(result["materialized"])
        self.assertEqual({"request": "current"}, json.loads(target.read_text()))

    def test_invalid_or_conflicting_structured_stdout_fails_closed(self):
        target = self.root / "structured.json"
        with self.assertRaises(boundary.StructuredOutputMaterializationError):
            boundary.materialize_structured_stdout({"stdout": "not json"}, target, lambda item: item)
        self.assertFalse(target.exists())
        target.write_text('{"request":"old"}')
        with self.assertRaises(boundary.StructuredOutputMaterializationError):
            boundary.materialize_structured_stdout({"stdout": '{"request":"current"}'}, target, lambda item: item)

    def test_file_only_accepts_valid_canonical_artifact(self):
        target = self.root / "structured.json"
        target.write_text('{"request":"current"}')
        result = boundary.materialize_structured_stdout({"stdout": ""}, target,
                                                        lambda item: self.assertEqual({"request": "current"}, item))
        self.assertEqual("FILE", result["source"])

    def test_file_and_semantically_identical_stdout_is_redundant_but_valid(self):
        target = self.root / "structured.json"
        target.write_text('{"request": "current", "items": [1, 2]}')
        result = boundary.materialize_structured_stdout(
            {"stdout": '{\n  "items": [1, 2], "request": "current"\n}'}, target, lambda item: None)
        self.assertEqual("FILE_AND_IDENTICAL_STDOUT", result["source"])

    def test_file_plus_cli_narration_treats_stdout_as_logs(self):
        target = self.root / "structured.json"
        target.write_text('{"request":"current"}')
        result = boundary.materialize_structured_stdout(
            {"stdout": "Completed semantic review. Wrote requirements-resolution.json."}, target,
            lambda item: self.assertEqual({"request": "current"}, item))
        self.assertTrue(result["stdoutTreatedAsLogs"])

    def test_malformed_or_multiple_stdout_without_file_fails_closed(self):
        for stdout in ["not json", '{"request":"a"}\n{"request":"b"}']:
            with self.subTest(stdout=stdout):
                target = self.root / "structured.json"
                with self.assertRaises(boundary.StructuredOutputMaterializationError):
                    boundary.materialize_structured_stdout({"stdout": stdout}, target, lambda item: None)

    def test_existing_invalid_canonical_artifact_fails_closed(self):
        target = self.root / "structured.json"
        target.write_text('{"request":"old"}')
        with self.assertRaises(boundary.StructuredOutputMaterializationError):
            boundary.materialize_structured_stdout({"stdout": ""}, target,
                                                    lambda item: self.assertEqual({"request": "current"}, item))


if __name__ == "__main__":
    unittest.main()
