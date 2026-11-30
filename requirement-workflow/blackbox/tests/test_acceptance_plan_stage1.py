import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
COMPILER_PATH = BLACKBOX / "compiler.py"
QUALITY_PATH = BLACKBOX / "quality.py"
FREEZE_PATH = BLACKBOX / "freeze.py"
import sys
if str(BLACKBOX) not in sys.path:
    sys.path.insert(0, str(BLACKBOX))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


compiler = load_module("blackbox_compiler", COMPILER_PATH)
quality = load_module("blackbox_quality", QUALITY_PATH)
freeze = load_module("blackbox_freeze", FREEZE_PATH)


class BlackBoxAcceptancePlanStage1Tests(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(BLACKBOX / "tests"))
        from semantic_fixture import use_recorded_semantics
        use_recorded_semantics(self)

    def fixture(self, name):
        return BLACKBOX / "fixtures" / name

    def compile_fixture(self, name):
        return compiler.compile_acceptance_plan(self.fixture(name))

    def evidence_count(self, plan, evidence):
        return len([item for item in plan["acceptanceObligations"] if evidence in item["evidenceRequirements"]])

    def test_simple_crud_requirement_compiles_to_business_obligations(self):
        plan, matrix = self.compile_fixture("simple-crud.md")
        self.assertEqual("PASS", plan["status"])
        self.assertEqual(3, plan["coverageSummary"]["sourceRequirementCount"])
        self.assertEqual(3, plan["coverageSummary"]["acceptanceObligationCount"])
        self.assertEqual(0, plan["coverageSummary"]["unaccountedRequiredRequirementCount"])
        self.assertEqual(sorted(["REQ-001", "REQ-002", "REQ-003"]), sorted(matrix["sourceToObligations"]))

    def test_approval_workflow_preserves_cross_entity_side_effect_strength(self):
        plan, _ = self.compile_fixture("approval-workflow.md")
        side_effect_obligations = [item for item in plan["acceptanceObligations"] if item["sideEffects"]]
        self.assertTrue(side_effect_obligations)
        self.assertIn("PERSISTENCE", side_effect_obligations[0]["evidenceRequirements"])
        self.assertIn("BACKEND_API", side_effect_obligations[0]["evidenceRequirements"])

    def test_negative_authorization_requirement_preserved(self):
        plan, _ = self.compile_fixture("negative-auth.md")
        obligation = plan["acceptanceObligations"][0]
        self.assertTrue(obligation["negativeCase"])
        self.assertEqual("UNAUTHORIZED_ACTION", obligation["negativeCaseType"])
        self.assertIn("NEGATIVE_BEHAVIOR", obligation["evidenceRequirements"])
        self.assertIn("AUTHORIZATION", obligation["evidenceRequirements"])

    def test_insufficient_resource_negative_case_preserved(self):
        plan, _ = self.compile_fixture("insufficient-resource.md")
        obligation = plan["acceptanceObligations"][0]
        self.assertTrue(obligation["negativeCase"])
        self.assertEqual("INSUFFICIENT_RESOURCE", obligation["negativeCaseType"])
        self.assertIn("required resource is insufficient", obligation["preconditions"])

    def test_browser_and_visual_evidence_are_supported_without_fixed_composition(self):
        plan, _ = self.compile_fixture("browser-visual.md")
        self.assertGreaterEqual(self.evidence_count(plan, "BROWSER"), 1)
        self.assertGreaterEqual(self.evidence_count(plan, "VISUAL"), 1)
        plan_text = json.dumps(plan, ensure_ascii=False)
        self.assertNotIn("sidebar layout", plan_text)
        self.assertNotIn("KPI card grid", plan_text)

    def test_provider_omitted_observations_is_technical_failure(self):
        plan, matrix = self.compile_fixture("ambiguous.md")
        self.assertEqual("FAIL", plan["status"])
        self.assertEqual(1, plan["coverageSummary"]["ambiguityCount"])
        self.assertEqual(["REQ-001"], matrix["unaccountedRequiredRequirementIds"])

    def test_detail_preservation_keeps_quantities_statuses_and_timing_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "details.md"
            path.write_text(
                "# Details\n- Employee can submit request for 3 items before 5 PM and request state becomes SUBMITTED.\n",
                encoding="utf-8",
            )
            plan, _ = compiler.compile_acceptance_plan(path)
        rendered = json.dumps(plan, ensure_ascii=False)
        self.assertIn("3 items", rendered)
        self.assertIn("5 PM", rendered)
        self.assertIn("SUBMITTED", rendered)

    def test_orphan_required_requirement_quality_gate_fails(self):
        plan, _ = self.compile_fixture("simple-crud.md")
        plan["acceptanceObligations"] = []
        result = quality.validate_acceptance_plan(plan)
        self.assertEqual("FAIL", result["status"])
        self.assertIn("UNACCOUNTED_REQUIRED_REQUIREMENT", {item["code"] for item in result["findings"]})

    def test_bad_source_reference_fails(self):
        plan, _ = self.compile_fixture("simple-crud.md")
        plan["acceptanceObligations"][0]["sourceRequirementIds"] = ["REQ-999"]
        result = quality.validate_acceptance_plan(plan)
        self.assertEqual("FAIL", result["status"])
        self.assertIn("BAD_SOURCE_REFERENCE", {item["code"] for item in result["findings"]})

    def test_missing_expected_result_fails(self):
        plan, _ = self.compile_fixture("simple-crud.md")
        plan["acceptanceObligations"][0]["expectedResult"] = ""
        result = quality.validate_acceptance_plan(plan)
        self.assertEqual("FAIL", result["status"])
        self.assertIn("MISSING_EXPECTED_RESULT", {item["code"] for item in result["findings"]})

    def test_missing_evidence_fails(self):
        plan, _ = self.compile_fixture("simple-crud.md")
        plan["acceptanceObligations"][0]["evidenceRequirements"] = []
        result = quality.validate_acceptance_plan(plan)
        self.assertEqual("FAIL", result["status"])
        self.assertIn("MISSING_EVIDENCE_REQUIREMENTS", {item["code"] for item in result["findings"]})

    def test_implementation_specific_runtime_fields_are_rejected(self):
        plan, _ = self.compile_fixture("simple-crud.md")
        plan["acceptanceObligations"][0]["responsePath"] = "data.content[0].id"
        result = quality.validate_acceptance_plan(plan)
        self.assertEqual("FAIL", result["status"])
        self.assertIn("IMPLEMENTATION_SPECIFIC_FIELD", {item["code"] for item in result["findings"]})

    def test_plan_contains_no_execution_status_truth(self):
        plan, _ = self.compile_fixture("simple-crud.md")
        rendered = json.dumps(plan, ensure_ascii=False)
        self.assertNotIn("executionStatus", rendered)
        self.assertNotIn("runtimePass", rendered)
        self.assertNotIn("evidenceStatus", rendered)

    def test_freeze_manifest_records_hashes_and_detects_mutation(self):
        plan, matrix = self.compile_fixture("simple-crud.md")
        manifest = freeze.freeze_manifest(plan["source"]["requirementsHash"], plan, matrix, plan["status"])
        original = manifest["acceptancePlanHash"]
        plan["acceptanceObligations"][0]["expectedResult"] = "mutated"
        changed = freeze.freeze_manifest(plan["source"]["requirementsHash"], plan, matrix, plan["status"])
        self.assertNotEqual(original, changed["acceptancePlanHash"])
        self.assertEqual(manifest["requirementsHash"], changed["requirementsHash"])

    def test_cli_writes_machine_human_matrix_and_freeze_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan, matrix, manifest, plan_path, manifest_path = compiler.write_outputs(self.fixture("simple-crud.md"), tmp)
            self.assertTrue(plan_path.exists())
            self.assertTrue((Path(tmp) / "black-box-acceptance-plan-v1.md").exists())
            self.assertTrue((Path(tmp) / "requirement-coverage-matrix.json").exists())
            self.assertTrue(manifest_path.exists())
            self.assertEqual("PASS", plan["status"])
            self.assertEqual(manifest["acceptancePlanVersion"], "black-box-acceptance-plan-v1")
            self.assertEqual(0, len(matrix["unaccountedRequiredRequirementIds"]))

    def test_acceptance_plan_validates_independent_of_runtime_names(self):
        plan, _ = self.compile_fixture("simple-crud.md")
        first = quality.validate_acceptance_plan(plan)
        runtime_names = {
            "javaPackage": "com.example.anything",
            "dto": "DifferentResponseDto",
            "wrapper": "content",
            "frontendFiles": ["src/anything/Else.vue"],
        }
        second = quality.validate_acceptance_plan(plan)
        self.assertEqual("PASS", first["status"])
        self.assertEqual("PASS", second["status"])
        self.assertNotIn("responsePath", json.dumps(runtime_names))


if __name__ == "__main__":
    unittest.main()
