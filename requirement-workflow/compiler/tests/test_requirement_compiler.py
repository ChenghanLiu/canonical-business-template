import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
COMPILER_DIR = ROOT / "requirement-workflow" / "compiler"
import sys
for helper_name in ["models", "yaml_io", "policy_loader", "prompt_builder", "gates", "normalizer", "output_writer"]:
    sys.modules.pop(helper_name, None)
sys.path.insert(0, str(COMPILER_DIR))

spec = importlib.util.spec_from_file_location("requirement_compiler", str(COMPILER_DIR / "requirement_compiler.py"))
compiler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compiler)

from models import FakeModelClient, HeuristicModelClient
from yaml_io import read_structured


class RequirementCompilerTests(unittest.TestCase):
    def fixture_input(self, name):
        return COMPILER_DIR / "fixtures" / "inputs" / name

    def fixture_response(self, name):
        return COMPILER_DIR / "fixtures" / "model-responses" / name

    def compile_tmp(self, input_name, client=None, fixture=None, clarifications=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        client = client or (FakeModelClient.from_path(self.fixture_response(fixture)) if fixture else HeuristicModelClient())
        artifact, result = compiler.compile_requirements(
            self.fixture_input(input_name),
            Path(tmp.name),
            client=client,
            clarifications_path=clarifications,
            root=ROOT,
        )
        return artifact, result, Path(tmp.name)

    def test_01_valid_raw_requirements_compile_to_schema_valid_artifact(self):
        artifact, result, _ = self.compile_tmp("simple-valid.md", fixture="simple-valid.json")
        self.assertEqual("PASS", result["schemaValidation"])
        self.assertEqual("Community Inventory Service", artifact["system"]["name"])

    def test_02_roles_extracted(self):
        artifact, _, _ = self.compile_tmp("role-heavy.md")
        roles = {role["id"] for role in artifact["actors"]}
        self.assertIn("CUSTOMER", roles)
        self.assertIn("DELIVERY", roles)
        self.assertIn("ADMIN", roles)

    def test_03_capability_ownership_preserved(self):
        artifact, _, _ = self.compile_tmp("role-heavy.md")
        self.assertTrue(any(cap["actor"] == "DELIVERY" and cap.get("dataScope") == "ASSIGNED" for cap in artifact["capabilities"]))

    def test_04_negative_requirement_preserved(self):
        artifact, _, _ = self.compile_tmp("role-heavy.md")
        self.assertTrue(any(item["actor"] == "ADMIN" for item in artifact["negativeCapabilities"]))

    def test_05_workflow_extracted(self):
        artifact, _, _ = self.compile_tmp("workflow-heavy.md")
        self.assertTrue(any("technician completes task" in " ".join(flow.get("states", [])) for flow in artifact["workflows"]))

    def test_06_invariant_extracted(self):
        artifact, _, _ = self.compile_tmp("workflow-heavy.md")
        self.assertTrue(any("Completed task cannot be changed" in item["statement"] for item in artifact["businessInvariants"]))

    def test_07_nfr_extracted(self):
        artifact, _, _ = self.compile_tmp("workflow-heavy.md")
        self.assertTrue(any("2 seconds" in item["statement"] for item in artifact["nonFunctionalRequirements"]))

    def test_08_assumption_recorded(self):
        artifact, _, _ = self.compile_tmp("simple-valid.md", fixture="simple-valid.json")
        self.assertEqual([], artifact.get("assumptions", []))
        heuristic_artifact, _, _ = self.compile_tmp("simple-valid.md")
        self.assertIsInstance(heuristic_artifact.get("assumptions", []), list)

    def test_09_contradiction_triggers_manual_result(self):
        artifact, result, path = self.compile_tmp("conflicting.md")
        self.assertEqual("MANUAL_REVIEW_REQUIRED", result["status"])
        self.assertGreaterEqual(len(artifact["conflicts"]), 1)
        self.assertTrue((path / "p1" / "clarification-questions.md").exists())

    def test_10_unresolved_critical_item_blocks_p2(self):
        artifact, result, _ = self.compile_tmp("ambiguous.md")
        self.assertEqual("MANUAL_REVIEW_REQUIRED", result["status"])
        self.assertIsNone(result["nextPhaseAllowed"])
        self.assertGreaterEqual(len(artifact["unresolvedItems"]), 1)

    def test_11_p2_vocabulary_leakage_detected(self):
        _, result, _ = self.compile_tmp("implementation-leak.md", fixture="implementation-leak.json")
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(any(item["code"] == "IMPLEMENTATION_LEAK" for item in result["findings"]))

    def test_12_p3_vocabulary_leakage_detected(self):
        _, result, _ = self.compile_tmp("implementation-leak.md", fixture="implementation-leak.json")
        messages = " ".join(item["message"] for item in result["findings"])
        self.assertIn("WARM_MARKETPLACE", messages)

    def test_13_schema_invalid_model_output_triggers_repair(self):
        _, result, _ = self.compile_tmp("simple-valid.md", fixture="schema-repair.json")
        self.assertEqual(1, result["repairAttempts"])

    def test_14_repair_success_passes(self):
        _, result, _ = self.compile_tmp("simple-valid.md", fixture="schema-repair.json")
        self.assertEqual("PASS", result["status"])

    def test_15_repair_exhaustion_fails(self):
        _, result, _ = self.compile_tmp("simple-valid.md", fixture="schema-repair-exhausted.json")
        self.assertEqual("FAIL", result["status"])
        self.assertEqual(2, result["repairAttempts"])

    def test_16_fixture_offline_mode_works(self):
        artifact, result, _ = self.compile_tmp("simple-valid.md", fixture="simple-valid.json")
        self.assertEqual("PASS", result["status"])
        self.assertEqual("community-inventory-service", artifact["system"]["id"])

    def test_17_clarification_file_changes_result_appropriately(self):
        clarifications = COMPILER_DIR / "fixtures" / "clarifications" / "ambiguous-resolved.yaml"
        artifact, result, _ = self.compile_tmp("ambiguous.md", clarifications=clarifications)
        self.assertEqual("PASS", result["status"])
        self.assertTrue(any(role["id"] == "OPERATOR" for role in artifact["actors"]))

    def test_18_requirement_ids_stable_in_deterministic_mode(self):
        a1, _, _ = self.compile_tmp("role-heavy.md")
        a2, _, _ = self.compile_tmp("role-heavy.md")
        ids1 = [cap["requirementIds"] for cap in a1["capabilities"]]
        ids2 = [cap["requirementIds"] for cap in a2["capabilities"]]
        self.assertEqual(ids1, ids2)

    def test_19_compilation_metadata_created(self):
        _, _, path = self.compile_tmp("simple-valid.md", fixture="simple-valid.json")
        metadata = read_structured(path / "p1" / "metadata.yaml")
        self.assertEqual("1.2", metadata["compilerVersion"])

    def test_20_pass_enables_p2_only(self):
        _, result, _ = self.compile_tmp("simple-valid.md", fixture="simple-valid.json")
        self.assertEqual("P2", result["nextPhaseAllowed"])

    def test_21_chinese_owner_data_field_does_not_trigger_actor_clarification(self):
        artifact, result, _ = self.compile_tmp("chinese-data-field-owner.md")
        self.assertEqual("PASS", result["status"])
        self.assertEqual([], artifact["unresolvedItems"])

    def test_22_english_owner_data_field_does_not_trigger_actor_clarification(self):
        artifact, result, _ = self.compile_tmp("english-data-field-owner.md")
        self.assertEqual("PASS", result["status"])
        self.assertEqual([], artifact["unresolvedItems"])

    def test_23_true_missing_actor_critical_action_still_clarifies(self):
        artifact, result, _ = self.compile_tmp("missing-actor-critical-action.md")
        self.assertEqual("MANUAL_REVIEW_REQUIRED", result["status"])
        self.assertEqual(1, len(artifact["unresolvedItems"]))
        unresolved = artifact["unresolvedItems"][0]
        self.assertEqual("批准订单", unresolved["criticalAction"])
        self.assertEqual("HUMAN_ACTION", unresolved["semanticType"])
        self.assertEqual("UNRESOLVED", unresolved["actorResolutionStatus"])

    def test_24_chinese_section_actor_actions_keep_ownership(self):
        artifact, result, _ = self.compile_tmp("chinese-structured-actions.md")
        self.assertEqual("PASS", result["status"])
        caps = {(cap["action"], cap["actor"]) for cap in artifact["capabilities"]}
        self.assertIn(("提交租赁申请", "CUSTOMER"), caps)
        self.assertIn(("确认设备已归还", "OPERATOR"), caps)
        self.assertIn(("创建维修记录", "OPERATOR"), caps)
        self.assertIn(("管理系统公告", "ADMIN"), caps)

    def test_25_mixed_data_fields_do_not_hide_missing_actor_action(self):
        artifact, result, _ = self.compile_tmp("mixed-data-field-and-action.md")
        self.assertEqual("MANUAL_REVIEW_REQUIRED", result["status"])
        self.assertEqual(1, len(artifact["unresolvedItems"]))
        self.assertNotIn("负责人", artifact["unresolvedItems"][0]["sourceText"])
        self.assertEqual("可以确认维修完成", artifact["unresolvedItems"][0]["criticalAction"])


if __name__ == "__main__":
    unittest.main()
