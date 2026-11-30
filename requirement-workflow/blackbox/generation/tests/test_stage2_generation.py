import importlib.util
import json
import shutil
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
import sys
if str(BLACKBOX) not in sys.path:
    sys.path.insert(0, str(BLACKBOX))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


stage1 = load_module("stage1_compiler", BLACKBOX / "compiler.py")
prompt_compiler = load_module("stage2_prompt_compiler", BLACKBOX / "generation" / "prompt_compiler.py")
ui_brief = load_module("stage2_ui_brief", BLACKBOX / "generation" / "ui_brief.py")
boundary = load_module("stage2_boundary", BLACKBOX / "generation" / "provider" / "boundary.py")
freeze = load_module("stage2_freeze", BLACKBOX / "freeze.py")
from generation.tests.contract_fixture import write_canonical, compose_config


class FakeProvider:
    def __init__(self, status="PASS", mutate=None, result=None):
        self.status = status
        self.mutate = mutate
        self.result = result or {}

    def run(self, prompt_path, customer_workspace, timeout_seconds):
        prompt_hash = extract_prompt_hash(prompt_path)
        write_canonical(customer_workspace)
        if self.mutate:
            self.mutate(prompt_path, customer_workspace)
        payload = {
            "schemaVersion": 1,
            "status": "GENERATED",
            "customerWorkspace": str(customer_workspace),
            "compiledPromptHash": prompt_hash,
            "backendBuild": "PASS",
            "frontendBuild": "PASS",
            "customerTests": {"status": "PASS", "count": 1},
            "runtimeStartup": "PASS",
            "generatedFilesSummary": ["README.md"],
            "unresolvedGenerationIssues": [],
            "notes": "",
        }
        payload.update(self.result)
        Path(customer_workspace, "generation-result.json").write_text(json.dumps(payload), encoding="utf-8")
        Path(customer_workspace, "README.md").write_text("generated\n", encoding="utf-8")
        return {"status": self.status, "exitCode": 0 if self.status == "PASS" else 1, "durationSeconds": 0.01}


class NoResultProvider:
    def run(self, prompt_path, customer_workspace, timeout_seconds):
        return {"status": "PASS", "exitCode": 0, "durationSeconds": 0.01, "stdout": "", "stderr": ""}


class WrongPathProvider:
    def run(self, prompt_path, customer_workspace, timeout_seconds):
        payload = valid_result(customer_workspace, extract_prompt_hash(prompt_path))
        Path(customer_workspace.parent, "generation-result.json").write_text(json.dumps(payload), encoding="utf-8")
        return {"status": "PASS", "exitCode": 0, "durationSeconds": 0.01, "stdout": "", "stderr": ""}


class DelayedResultProvider:
    def run(self, prompt_path, customer_workspace, timeout_seconds):
        prompt_hash = extract_prompt_hash(prompt_path)

        def write_later():
            time.sleep(0.2)
            write_canonical(customer_workspace)
            Path(customer_workspace, "generation-result.json").write_text(json.dumps(valid_result(customer_workspace, prompt_hash)), encoding="utf-8")

        threading.Thread(target=write_later).start()
        return {"status": "PASS", "exitCode": 0, "durationSeconds": 0.01, "stdout": "", "stderr": ""}


def extract_prompt_hash(prompt_path):
    for line in Path(prompt_path).read_text(encoding="utf-8").splitlines():
        if "`compiledGenerationPromptHash`" in line:
            return line.rsplit("`", 2)[1]
    raise AssertionError("compiled prompt hash line missing")


def valid_result(customer_workspace, prompt_hash):
    return {
        "schemaVersion": 1,
        "status": "GENERATED",
        "customerWorkspace": str(customer_workspace),
        "compiledPromptHash": prompt_hash,
        "backendBuild": "PASS",
        "frontendBuild": "PASS",
        "customerTests": {"status": "PASS", "count": 1},
        "runtimeStartup": "PASS",
        "generatedFilesSummary": ["README.md"],
        "unresolvedGenerationIssues": [],
        "notes": "",
    }


class Stage2GenerationTests(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(BLACKBOX / "tests"))
        from semantic_fixture import use_recorded_semantics
        use_recorded_semantics(self)
        compose = patch.object(boundary, "run_command", side_effect=compose_config)
        compose.start()
        self.addCleanup(compose.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.requirements = self.tmp_path / "requirements.md"
        self.requirements.write_text(
            "# Approval Desk\n- Employee can submit a request.\n- Manager can approve submitted request and inventory quantity decreases.\n- Unauthorized user cannot approve submitted request.\n",
            encoding="utf-8",
        )
        self.stage1_dir = self.tmp_path / "stage1"
        self.plan, self.matrix, self.manifest, self.plan_path, self.freeze_path = stage1.write_outputs(self.requirements, self.stage1_dir)
        self.matrix_path = self.stage1_dir / "requirement-coverage-matrix.json"

    def tearDown(self):
        self.tmp.cleanup()

    def compile_prompt(self):
        return prompt_compiler.compile_generation_prompt(self.requirements, self.plan_path, self.matrix_path, self.tmp_path / "generation")

    def test_compiler_writes_self_contained_prompt_and_manifest(self):
        result = self.compile_prompt()
        text = result["promptPath"].read_text(encoding="utf-8")
        self.assertIn("## Raw Requirements", text)
        self.assertIn("## Frozen Acceptance Obligations", text)
        self.assertIn("## Requirement Coverage Matrix", text)
        self.assertIn("## Engineering Standards", text)
        self.assertIn("## Generation Discipline", text)
        self.assertIn("## Canonical UI Quality Contract", text)
        self.assertIn("## Project UI Design Brief", text)
        self.assertIn("## Completion Checklist", text)
        self.assertEqual("PASS", prompt_compiler.validate_compiled_prompt(text)["status"])
        self.assertIn(result["manifest"]["hashes"]["compiledGenerationPromptHash"], text)
        self.assertEqual(boundary.file_hash(result["promptPath"]), result["manifest"]["hashes"]["compiledGenerationPromptFileHash"])

    def test_compiler_injects_canonical_generation_result_path(self):
        customer_root = self.tmp_path / "customers"
        workspace = boundary.planned_customer_workspace("run-path", customer_root)
        result_path = boundary.canonical_result_path_for_run("run-path", customer_root)
        compiled = prompt_compiler.compile_generation_prompt(
            self.requirements,
            self.plan_path,
            self.matrix_path,
            self.tmp_path / "generation-path",
            workspace_constraints={
                "approvedCustomerRoot": str(customer_root),
                "customerWorkspace": str(workspace),
                "canonicalGenerationResultPath": str(result_path),
                "forbiddenPaths": ["/Users/liuchenghan/Desktop/canonical-business-template"],
                "frameworkMutationAllowed": False,
                "frozenInputMutationAllowed": False,
            },
        )
        text = compiled["promptText"]
        self.assertIn(str(result_path), text)
        self.assertIn("valid JSON only", text)

    def test_prompt_records_all_versions_and_hash_inputs(self):
        result = self.compile_prompt()
        manifest = result["manifest"]
        self.assertEqual(prompt_compiler.MASTER_PROMPT_VERSION, manifest["versions"]["MasterPromptVersion"])
        self.assertEqual(prompt_compiler.PROMPT_COMPILER_VERSION, manifest["versions"]["PromptCompilerVersion"])
        for key in ["requirementsHash", "acceptancePlanHash", "coverageMatrixHash", "uiDesignBriefHash", "masterPromptSourceHash", "compiledGenerationPromptHash"]:
            self.assertIn(key, manifest["hashes"])

    def test_same_inputs_produce_same_compiled_hash(self):
        first = self.compile_prompt()["manifest"]["hashes"]["compiledGenerationPromptHash"]
        shutil.rmtree(self.tmp_path / "generation")
        second = self.compile_prompt()["manifest"]["hashes"]["compiledGenerationPromptHash"]
        self.assertEqual(first, second)

    def test_material_requirement_change_changes_hash(self):
        first = self.compile_prompt()["manifest"]["hashes"]["compiledGenerationPromptHash"]
        self.requirements.write_text(self.requirements.read_text(encoding="utf-8") + "- Admin can delete invalid requests.\n", encoding="utf-8")
        self.plan, self.matrix, self.manifest, self.plan_path, self.freeze_path = stage1.write_outputs(self.requirements, self.stage1_dir)
        shutil.rmtree(self.tmp_path / "generation")
        second = self.compile_prompt()["manifest"]["hashes"]["compiledGenerationPromptHash"]
        self.assertNotEqual(first, second)

    def test_missing_acceptance_plan_fails_closed(self):
        with self.assertRaises(ValueError):
            prompt_compiler.compile_generation_prompt(self.requirements, self.tmp_path / "missing.json", self.matrix_path, self.tmp_path / "out")

    def test_omitted_engineering_module_fails_closed(self):
        modules = [module for module in prompt_compiler.load_prompt_modules() if module["title"] != "Engineering Standards"]
        with self.assertRaises(ValueError):
            prompt_compiler.validate_required_inputs("raw", self.plan, self.matrix, modules)

    def test_ui_brief_differs_by_domain_with_same_quality_contract(self):
        clinic = "# Clinic\n- Patient can book appointment.\n"
        inventory = "# Warehouse\n- Staff can update inventory quantity.\n"
        clinic_plan, _ = stage1.compile_acceptance_plan(self.write_temp_req("clinic.md", clinic))
        inventory_plan, _ = stage1.compile_acceptance_plan(self.write_temp_req("inventory.md", inventory))
        clinic_brief = ui_brief.generate_ui_design_brief(clinic, clinic_plan)
        inventory_brief = ui_brief.generate_ui_design_brief(inventory, inventory_plan)
        self.assertNotEqual(clinic_brief["primaryWorkspacePattern"], inventory_brief["primaryWorkspacePattern"])
        self.assertEqual(prompt_compiler.UI_QUALITY_CONTRACT_VERSION, "ui-quality-contract-v1")

    def test_template_clone_guidance_is_injected(self):
        text = self.compile_prompt()["promptText"]
        self.assertIn("do not mechanically reproduce", text.lower())
        self.assertIn("composition remains project-specific", text.lower())

    def test_prompt_compiler_does_not_introduce_heavy_runtime_contract_terms(self):
        text = self.compile_prompt()["promptText"]
        for term in ["customerInterfaceHandoff", "runtimeRole mappings", "collectionPath", "valuePath", "controller shape metadata"]:
            self.assertNotIn(term, text)

    def test_customer_workspace_under_approved_root_is_accepted(self):
        safe = boundary.assert_safe_customer_workspace(self.tmp_path / "customers" / "run-1" / "customer", self.tmp_path / "customers")
        self.assertTrue(str(safe).endswith("run-1/customer"))

    def test_codex_cli_command_places_global_options_before_exec(self):
        command = boundary.CodexCliProvider().command(self.tmp_path)
        self.assertEqual(["codex", "--ask-for-approval", "never", "--sandbox", "workspace-write", "exec"], command[:6])
        self.assertIn("--cd", command)
        self.assertNotIn("--add-dir", command)
        self.assertNotIn("danger-full-access", command)
        self.assertEqual("-", command[-1])

    def test_customer_workspace_rejects_traversal(self):
        with self.assertRaises(boundary.BoundaryError):
            boundary.assert_safe_customer_workspace(self.tmp_path / "customers" / ".." / "escape", self.tmp_path / "customers")

    def test_customer_workspace_rejects_framework_root(self):
        with self.assertRaises(boundary.BoundaryError):
            boundary.assert_safe_customer_workspace(ROOT, self.tmp_path / "customers")

    def test_customer_workspace_rejects_symlink_escape(self):
        root = self.tmp_path / "customers"
        root.mkdir()
        outside = self.tmp_path / "outside"
        outside.mkdir()
        link = root / "run" / "customer"
        link.parent.mkdir()
        link.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(boundary.BoundaryError):
            boundary.assert_safe_customer_workspace(link, root)

    def test_structured_result_rejects_missing_file(self):
        with self.assertRaises(boundary.ResultCaptureError):
            boundary.load_generation_result(self.tmp_path)

    def test_structured_result_rejects_malformed_json(self):
        (self.tmp_path / "generation-result.json").write_text("{", encoding="utf-8")
        with self.assertRaises(boundary.ResultCaptureError):
            boundary.load_generation_result(self.tmp_path / "generation-result.json")

    def test_structured_result_rejects_empty_file(self):
        (self.tmp_path / "generation-result.json").write_text("", encoding="utf-8")
        with self.assertRaises(boundary.ResultCaptureError):
            boundary.load_generation_result(self.tmp_path / "generation-result.json")

    def test_structured_result_rejects_self_grading(self):
        payload = valid_result(self.tmp_path, "a" * 64)
        payload["requirementsPassed"] = True
        (self.tmp_path / "generation-result.json").write_text(json.dumps(payload), encoding="utf-8")
        with self.assertRaises(boundary.ResultCaptureError):
            boundary.load_generation_result(self.tmp_path / "generation-result.json")

    def test_structured_result_rejects_schema_invalid_result(self):
        payload = valid_result(self.tmp_path, "a" * 64)
        payload["backendBuild"] = "YES"
        (self.tmp_path / "generation-result.json").write_text(json.dumps(payload), encoding="utf-8")
        with self.assertRaises(boundary.ResultCaptureError):
            boundary.load_generation_result(self.tmp_path / "generation-result.json")

    def test_structured_result_rejects_wrong_workspace_identity(self):
        payload = valid_result(self.tmp_path / "wrong", "a" * 64)
        (self.tmp_path / "generation-result.json").write_text(json.dumps(payload), encoding="utf-8")
        with self.assertRaises(boundary.ResultCaptureError):
            boundary.load_generation_result(self.tmp_path / "generation-result.json", self.tmp_path, "a" * 64)

    def test_result_path_escape_rejected(self):
        with self.assertRaises(boundary.BoundaryError):
            boundary.canonical_result_path_for_workspace(self.tmp_path / "outside", self.tmp_path / "customers")

    def test_missing_structured_result_is_recorded_as_stage2_failure(self):
        compiled = self.compile_prompt()
        self.patch_verifiers("PASS", "PASS", "PASS")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-no-result", NoResultProvider(), 3, self.tmp_path / "customers")
        self.assertEqual("FAIL", result["status"])
        self.assertIn("Structured generation result is missing", result["structuredGenerationResultError"])
        self.assertEqual("NOT_RUN", result["backendBuild"]["status"])

    def test_wrong_path_result_is_not_accepted(self):
        compiled = self.compile_prompt()
        self.patch_verifiers("PASS", "PASS", "PASS")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-wrong-path", WrongPathProvider(), 3, self.tmp_path / "customers")
        self.assertEqual("FAIL", result["status"])
        self.assertIn("Structured generation result is missing", result["structuredGenerationResultError"])
        self.assertTrue(result["wrongPathResultEvidence"])

    def test_early_provider_exit_allows_short_result_settle(self):
        compiled = self.compile_prompt()
        self.patch_verifiers("PASS", "PASS", "PASS")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-delayed", DelayedResultProvider(), 3, self.tmp_path / "customers")
        self.assertEqual("PASS_TO_BLACK_BOX_VALIDATION", result["status"])
        self.assertTrue(result["resultSettle"]["found"])

    def test_successful_generation_boundary_returns_pass_to_black_box_validation(self):
        compiled = self.compile_prompt()
        customer_root = self.tmp_path / "customers"
        self.patch_verifiers("PASS", "PASS", "PASS")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-success", FakeProvider(), 3, customer_root)
        self.assertEqual("PASS_TO_BLACK_BOX_VALIDATION", result["status"])
        self.assertFalse(result["businessAcceptanceExecuted"])
        self.assertEqual(0, result["frameworkChangesDuringGeneration"])

    def test_nonzero_provider_does_not_pass(self):
        compiled = self.compile_prompt()
        self.patch_verifiers("PASS", "PASS", "PASS")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-provider-fail", FakeProvider(status="FAIL"), 3, self.tmp_path / "customers")
        self.assertEqual("FAIL", result["status"])

    def test_demo_content_and_asset_contract_is_compiled_without_seed_dsl(self):
        text = self.compile_prompt()["promptText"]
        for term in ['coherent fictional demo content', 'multiple meaningful valid workflow states', 'idempotent', 'demo-only', 'clean reset', 'AI-generated', 'demo-assets-manifest.json', 'contentHash', 'localPath']:
            self.assertIn(term, text)
        self.assertNotIn('if library:', text)
        self.assertNotIn('demo-content-manifest.json', text)
        self.assertIn('never substitute for dynamically tested CRUD', text)

    def test_stage2_localizes_pending_assets_before_independent_build(self):
        from unittest.mock import patch
        from generation import demo_assets
        from generation.tests.demo_asset_fixture import write_manifest, png_bytes
        compiled = self.compile_prompt()
        self.patch_verifiers('PASS', 'PASS', 'PASS')
        def build(workspace):
            self.assertEqual('PASS', demo_assets.check_assets(workspace)['status'])
            return {'status': 'PASS'}
        with patch.object(demo_assets, 'download', return_value=(png_bytes(), 'image/png')), patch.object(boundary, 'verify_backend_build', side_effect=build) as built:
            result = boundary.execute_stage2_generation(ROOT, compiled['promptPath'], compiled['manifestPath'], [self.requirements, self.plan_path, self.matrix_path], 'asset-source', FakeProvider(mutate=lambda prompt, workspace: write_manifest(workspace)), 3, self.tmp_path / 'customers')
        self.assertEqual('PASS_TO_BLACK_BOX_VALIDATION', result['status'])
        self.assertEqual(1, result['demoAssets']['acquiredCount'])
        built.assert_called_once()

    def test_invalid_asset_blocks_build_and_uses_canonical_customer_finding(self):
        from unittest.mock import patch
        from generation.tests.demo_asset_fixture import write_manifest, asset_entry
        compiled = self.compile_prompt()
        with patch.object(boundary, 'verify_backend_build') as built:
            result = boundary.execute_stage2_generation(ROOT, compiled['promptPath'], compiled['manifestPath'], [self.requirements, self.plan_path, self.matrix_path], 'invalid-asset', FakeProvider(mutate=lambda prompt, workspace: write_manifest(workspace, [asset_entry(origin='AI_GENERATED')])), 3, self.tmp_path / 'customers')
        self.assertEqual('FAIL', result['status'])
        built.assert_not_called()
        self.assertEqual('stage2:demoAssets', result['findings'][0]['findingId'])
        self.assertEqual('CUSTOMER_CODE', result['findings'][0]['failureOwner'])

    def test_timeout_provider_does_not_pass(self):
        compiled = self.compile_prompt()
        self.patch_verifiers("PASS", "PASS", "PASS")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-timeout", FakeProvider(status="TIMEOUT"), 3, self.tmp_path / "customers")
        self.assertEqual("FAIL", result["status"])

    def test_interrupt_provider_does_not_pass(self):
        compiled = self.compile_prompt()
        self.patch_verifiers("PASS", "PASS", "PASS")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-interrupt", FakeProvider(status="INTERRUPTED"), 3, self.tmp_path / "customers")
        self.assertEqual("FAIL", result["status"])

    def test_frozen_input_mutation_is_detected(self):
        compiled = self.compile_prompt()

        def mutate(prompt_path, customer_workspace):
            self.plan_path.write_text("{}", encoding="utf-8")

        with self.assertRaises(boundary.BoundaryError):
            boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-mutate-input", FakeProvider(mutate=mutate), 3, self.tmp_path / "customers")

    def test_compiled_prompt_mutation_is_detected(self):
        compiled = self.compile_prompt()

        def mutate(prompt_path, customer_workspace):
            Path(prompt_path).write_text("mutated", encoding="utf-8")

        with self.assertRaises(boundary.BoundaryError):
            boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-mutate-prompt", FakeProvider(mutate=mutate), 3, self.tmp_path / "customers")

    def test_framework_mutation_is_detected(self):
        compiled = self.compile_prompt()
        framework = self.tmp_path / "framework"
        framework.mkdir()
        (framework / "tracked.txt").write_text("before", encoding="utf-8")

        def mutate(prompt_path, customer_workspace):
            (framework / "tracked.txt").write_text("after", encoding="utf-8")

        with self.assertRaises(boundary.BoundaryError):
            boundary.execute_stage2_generation(framework, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-mutate-framework", FakeProvider(mutate=mutate), 3, self.tmp_path / "customers")

    def test_backend_build_failure_blocks_pass(self):
        compiled = self.compile_prompt()
        self.patch_verifiers("FAIL", "PASS", "PASS")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-backend-fail", FakeProvider(), 3, self.tmp_path / "customers")
        self.assertEqual("FAIL", result["status"])

    def test_frontend_build_failure_blocks_pass(self):
        compiled = self.compile_prompt()
        self.patch_verifiers("PASS", "FAIL", "PASS")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-frontend-fail", FakeProvider(), 3, self.tmp_path / "customers")
        self.assertEqual("FAIL", result["status"])

    def test_runtime_startup_failure_blocks_pass(self):
        compiled = self.compile_prompt()
        self.patch_verifiers("PASS", "PASS", "FAIL")
        result = boundary.execute_stage2_generation(ROOT, compiled["promptPath"], compiled["manifestPath"], [self.requirements, self.plan_path, self.matrix_path], "run-runtime-fail", FakeProvider(), 3, self.tmp_path / "customers")
        self.assertEqual("FAIL", result["status"])

    def write_temp_req(self, name, text):
        path = self.tmp_path / name
        path.write_text(text, encoding="utf-8")
        return path

    def patch_verifiers(self, backend_status, frontend_status, runtime_status):
        boundary.verify_backend_build = lambda customer_workspace: {"status": backend_status, "durationSeconds": 0}
        boundary.verify_frontend_build = lambda customer_workspace, required=True, **kwargs: {
            "verificationVersion": boundary.FRONTEND_VERIFICATION_VERSION,
            "frontendExists": True, "frontendRequired": required, "frontendKind": "NPM",
            "buildStepApplicable": True, "buildStatus": frontend_status,
            "status": frontend_status, "durationSeconds": 0,
        }
        boundary.run_customer_tests = lambda customer_workspace, **kwargs: {"status": "PASS", "count": 1}
        boundary.verify_runtime_startup = lambda customer_workspace, run_id, timeout_seconds=180, **kwargs: {
            "status": runtime_status,
            "demoAssets": {"status": runtime_status},
            "backendReachable": runtime_status == "PASS",
            "frontendReachable": runtime_status == "PASS",
            "durationSeconds": 0,
        }


if __name__ == "__main__":
    unittest.main()
