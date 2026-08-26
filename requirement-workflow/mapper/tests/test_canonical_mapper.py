import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MAPPER_DIR = ROOT / "requirement-workflow" / "mapper"
for helper_name in ["models", "yaml_io", "policy_loader", "prompt_builder", "mapping_validator", "planning_validator", "product_planner"]:
    sys.modules.pop(helper_name, None)
sys.path.insert(0, str(MAPPER_DIR))

spec = importlib.util.spec_from_file_location("canonical_mapper", str(MAPPER_DIR / "canonical_mapper.py"))
canonical_mapper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(canonical_mapper)

from models import FakeMappingModelClient, HeuristicMappingModelClient
from yaml_io import read_structured, write_yaml


class CanonicalMapperTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        for name in ["models", "yaml_io", "policy_loader", "prompt_builder", "mapping_validator", "canonical_mapper"]:
            sys.modules.pop(name, None)

    def fixture_input(self, name):
        return MAPPER_DIR / "fixtures" / "customer-requirements" / name

    def fixture_response(self, name):
        return MAPPER_DIR / "fixtures" / "model-responses" / name

    def fixture_decision(self, name):
        return MAPPER_DIR / "fixtures" / "decisions" / name

    def map_tmp(self, input_name="grocery.yaml", client=None, fixture=None, decisions=None, validate_only=False):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        client = client or (FakeMappingModelClient.from_path(self.fixture_response(fixture)) if fixture else HeuristicMappingModelClient())
        artifacts, result = canonical_mapper.run_mapper(
            self.fixture_input(input_name),
            Path(tmp.name),
            client=client,
            decisions_path=self.fixture_decision(decisions) if decisions else None,
            root=ROOT,
            validate_only=validate_only,
        )
        return artifacts, result, Path(tmp.name)

    def map_inline(self, data, client=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        input_path = root / "customer-requirements.yaml"
        write_yaml(input_path, data)
        artifacts, result = canonical_mapper.run_mapper(input_path, root / "p2", client=client or HeuristicMappingModelClient(), root=ROOT)
        return artifacts, result, root / "p2"

    def base_req(self):
        return {
            "schemaVersion": 1,
            "system": {"name": "Fixture"},
            "actors": [
                {"id": "CUSTOMER", "name": "Customer"},
                {"id": "TECHNICIAN", "name": "Technician"},
                {"id": "RECEPTION", "name": "Reception"},
                {"id": "ADMIN", "name": "Admin"},
            ],
            "capabilities": [
                {"id": "CAP-1", "actor": "CUSTOMER", "action": "Customer can create reservation for own vehicle", "object": "Vehicle reservation", "dataScope": "OWN", "requirementIds": ["REQ-1"]},
                {"id": "CAP-2", "actor": "TECHNICIAN", "action": "Technician views assigned task", "object": "Assigned work", "dataScope": "ASSIGNED", "requirementIds": ["REQ-2"]},
            ],
            "negativeCapabilities": [
                {"id": "NEG-1", "actor": "ADMIN", "prohibition": "Admin cannot place personal customer orders", "capability": "ORDER_CREATE_SELF", "requirementIds": ["REQ-NEG-1"]}
            ],
            "workflows": [],
            "businessInvariants": [],
        }

    def test_01_valid_p1_input_accepted(self):
        _, result, _ = self.map_tmp("grocery.yaml")
        self.assertIn(result["status"], {"PASS", "MANUAL_REVIEW_REQUIRED"})
        self.assertNotEqual("FAIL", result["schemaValidation"])

    def test_02_p1_non_pass_rejected(self):
        _, result, path = self.map_tmp("non-pass.yaml")
        self.assertEqual("FAIL", result["status"])
        self.assertTrue((path / "mapping-review-questions.md").exists())

    def test_03_all_required_requirements_mapped(self):
        _, result, _ = self.map_tmp("grocery.yaml")
        self.assertEqual(result["coverage"]["requiredCount"], result["coverage"]["mappedCount"])

    def test_04_direct_reuse_mapping(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        self.assertTrue(any(item["classification"] == "DIRECT_REUSE" for item in artifacts["canonicalMapping"]["requirementMappings"]))

    def test_05_relabel_mapping(self):
        artifacts, result, _ = self.map_tmp("relabel.yaml")
        self.assertEqual("PASS", result["status"])
        self.assertTrue(any(item["classification"] == "CONFIGURATION_RELABEL" for item in artifacts["canonicalMapping"]["requirementMappings"]))

    def test_06_domain_extension_mapping(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        self.assertTrue(any(item["classification"] == "DOMAIN_EXTENSION" for item in artifacts["canonicalMapping"]["requirementMappings"]))

    def test_07_escape_mapping(self):
        artifacts, _, _ = self.map_tmp("escape.yaml")
        self.assertTrue(any(item["classification"] == "CANONICAL_ESCAPE_REQUIRED" for item in artifacts["canonicalMapping"]["requirementMappings"]))

    def test_08_blocking_escape_triggers_manual_review(self):
        _, result, path = self.map_tmp("escape.yaml")
        self.assertEqual("MANUAL_REVIEW_REQUIRED", result["status"])
        self.assertIsNone(result["nextPhaseAllowed"])
        self.assertTrue((path / "mapping-review-questions.md").exists())

    def test_09_module_disable_explicit(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        selected = {item["module"]: item["status"] for item in artifacts["moduleSelection"]["modules"]}
        self.assertEqual("NOT_APPLICABLE", selected["FORUM"])
        self.assertEqual("NOT_APPLICABLE", selected["RESERVATION"])

    def test_10_disabled_module_usage_rejected(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        artifacts["canonicalMapping"]["requirementMappings"][0]["canonicalModule"] = "FORUM"
        for item in artifacts["moduleSelection"]["modules"]:
            if item["module"] == "FORUM":
                item["status"] = "DISABLED"
        findings = canonical_mapper.validate_semantics(read_structured(self.fixture_input("grocery.yaml")), artifacts, root=ROOT)
        self.assertTrue(any(item["code"] == "MAPPED_REQUIREMENT_USES_DISABLED_MODULE" for item in findings))

    def test_11_role_capability_mapping(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        roles = {item["role"] for item in artifacts["roleCapabilityMatrix"]["capabilities"]}
        self.assertIn("CUSTOMER", roles)
        self.assertIn("DELIVERY", roles)

    def test_12_negative_capability_preserved(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        self.assertTrue(any(item.get("polarity") == "DENY" for item in artifacts["roleCapabilityMatrix"]["capabilities"]))

    def test_13_admin_not_universal_persona(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        admin_allows = [item for item in artifacts["roleCapabilityMatrix"]["capabilities"] if item["role"] == "ADMIN" and item.get("polarity") == "ALLOW"]
        self.assertFalse(any("ORDER_CREATE_SELF" in item.get("actions", []) for item in admin_allows))

    def test_14_own_scope_mapping(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        self.assertTrue(any(item["dataScope"] == "OWN" for item in artifacts["roleCapabilityMatrix"]["capabilities"]))

    def test_15_assigned_scope_mapping(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        self.assertTrue(any(item["dataScope"] == "ASSIGNED" for item in artifacts["roleCapabilityMatrix"]["capabilities"]))

    def test_16_workflow_action_mapping(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        self.assertTrue(artifacts["canonicalMapping"].get("workflowMappings"))

    def test_17_status_mapping(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        statuses = artifacts["canonicalMapping"].get("statusMappings", [])
        self.assertTrue(any(item["canonicalStatus"] == "COMPLETED" for item in statuses))

    def test_18_unmapped_requirement_fails(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        artifacts["canonicalMapping"]["requirementMappings"] = artifacts["canonicalMapping"]["requirementMappings"][:1]
        findings = canonical_mapper.validate_semantics(read_structured(self.fixture_input("grocery.yaml")), artifacts, root=ROOT)
        self.assertTrue(any(item["code"] == "UNMAPPED_REQUIREMENT" for item in findings))

    def test_19_duplicate_contradictory_mapping_fails(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        item = dict(artifacts["canonicalMapping"]["requirementMappings"][0])
        item["canonicalModule"] = "TASK"
        artifacts["canonicalMapping"]["requirementMappings"].append(item)
        findings = canonical_mapper.validate_semantics(read_structured(self.fixture_input("grocery.yaml")), artifacts, root=ROOT)
        self.assertTrue(any(item["code"] == "MODULE_MAPPING_CONFLICT" for item in findings))

    def test_20_p3_vocabulary_leak_detected(self):
        _, result, _ = self.map_tmp("grocery.yaml", fixture="p3-leak.yaml", validate_only=True)
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(any(item["code"] == "PRODUCT_PLANNING_LEAK" for item in result["findings"]))

    def test_21_p4_vocabulary_leak_detected(self):
        _, result, _ = self.map_tmp("grocery.yaml", fixture="p4-leak.yaml", validate_only=True)
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(any(item["code"] == "IMPLEMENTATION_LEAK" for item in result["findings"]))

    def test_22_schema_repair_works(self):
        _, result, _ = self.map_tmp("grocery.yaml", fixture="schema-repair.yaml")
        self.assertEqual(1, result["repairAttempts"])
        self.assertEqual("PASS", result["schemaValidation"])

    def test_23_repair_exhaustion_fails(self):
        _, result, _ = self.map_tmp("grocery.yaml", fixture="schema-repair-exhausted.yaml")
        self.assertEqual("FAIL", result["status"])
        self.assertEqual(2, result["repairAttempts"])

    def test_24_offline_fixture_mode_works(self):
        artifacts, result, _ = self.map_tmp("grocery.yaml", fixture="schema-repair.yaml")
        self.assertEqual("PASS", result["schemaValidation"])
        self.assertIn("canonicalMapping", artifacts)

    def test_25_mapping_decisions_rerun_works(self):
        artifacts, result, _ = self.map_tmp("grocery.yaml", decisions="force-escape.yaml")
        self.assertEqual("MANUAL_REVIEW_REQUIRED", result["status"])
        self.assertTrue(any(item["classification"] == "CANONICAL_ESCAPE_REQUIRED" for item in artifacts["canonicalMapping"]["requirementMappings"]))

    def test_26_mapping_ids_stable(self):
        a1, _, _ = self.map_tmp("grocery.yaml")
        a2, _, _ = self.map_tmp("grocery.yaml")
        ids1 = [item["mappingId"] for item in a1["canonicalMapping"]["requirementMappings"]]
        ids2 = [item["mappingId"] for item in a2["canonicalMapping"]["requirementMappings"]]
        self.assertEqual(ids1, ids2)

    def test_27_fit_calculation(self):
        _, result, _ = self.map_tmp("grocery.yaml")
        self.assertIn(result["fit"], {"HIGH_FIT", "MEDIUM_FIT", "LOW_FIT"})

    def test_28_reuse_metrics_generated(self):
        _, result, _ = self.map_tmp("grocery.yaml")
        total = result["directReuseCount"] + result["configurationRelabelCount"] + result["domainExtensionCount"] + result["escapeCount"]
        self.assertGreater(total, 0)

    def test_29_mapping_result_next_phase_allowed_correct(self):
        _, result, _ = self.map_tmp("grocery.yaml")
        self.assertEqual("P3", result["nextPhaseAllowed"])
        _, escape_result, _ = self.map_tmp("escape.yaml")
        self.assertIsNone(escape_result["nextPhaseAllowed"])

    def test_30_workflow_validator_accepts_valid_p2_outputs(self):
        _, result, path = self.map_tmp("grocery.yaml")
        self.assertEqual("PASS", result["status"])
        command = [
            "python3",
            str(ROOT / "requirement-workflow" / "tools" / "validate_workflow_artifacts.py"),
            "--p2-dir",
            str(path),
            "--p1",
            str(self.fixture_input("grocery.yaml")),
        ]
        completed = subprocess.run(command, cwd=str(ROOT), universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)

    def test_31_mapped_module_cannot_remain_disabled_at_pass(self):
        artifacts, _, _ = self.map_tmp("grocery.yaml")
        for item in artifacts["moduleSelection"]["modules"]:
            if item["module"] == "CATALOG":
                item["status"] = "DISABLED"
        findings = canonical_mapper.validate_semantics(read_structured(self.fixture_input("grocery.yaml")), artifacts, root=ROOT)
        self.assertTrue(any(item["code"] == "MAPPED_REQUIREMENT_USES_DISABLED_MODULE" for item in findings))

    def test_32_safe_module_reconciliation_enables_required_module(self):
        req = self.base_req()
        req["capabilities"] = req["capabilities"][:1]
        response = {
            "canonicalMapping": {"schemaVersion": 1, "requirementSource": {"artifact": "customer-requirements.yaml"}, "modules": [], "requirementMappings": [{"mappingId": "MAP-1", "requirementId": "REQ-1", "classification": "DIRECT_REUSE", "canonicalModule": "MEDIA", "implementationOwner": "MEDIA", "actions": ["MEDIA_MANAGE"], "dataScope": "OWN"}], "roleMatrixRef": "role-capability-matrix.yaml"},
            "roleCapabilityMatrix": {"schemaVersion": 1, "roles": [{"id": "CUSTOMER", "persona": "customer", "dataScope": "OWN", "p1RoleId": "CUSTOMER", "displayName": "Customer"}], "capabilities": []},
            "moduleSelection": {"schemaVersion": 1, "modules": [{"module": "MEDIA", "status": "DISABLED"}]},
            "domainExtensionPlan": {"schemaVersion": 1, "extensions": []},
            "canonicalEscapePlan": {"schemaVersion": 1, "escapes": []},
        }
        artifacts, result, _ = self.map_inline(req, client=FakeMappingModelClient([response]))
        selected = {item["module"]: item["status"] for item in artifacts["moduleSelection"]["modules"]}
        self.assertEqual("PASS", result["status"])
        self.assertEqual("ENABLED", selected["MEDIA"])

    def test_33_explicit_exclusion_conflict_requires_human_review(self):
        req = self.base_req()
        req["explicitExclusions"] = [{"id": "EXC-1", "statement": "No image upload or media feature."}]
        req["mediaNeeds"] = [{"id": "REQ-MEDIA-1", "statement": "Each profile has photo."}]
        _, result, _ = self.map_inline(req)
        self.assertEqual("MANUAL_REVIEW_REQUIRED", result["status"])
        self.assertTrue(any(item["code"] == "EXPLICIT_EXCLUSION_CONFLICT" for item in result["findings"]))

    def test_34_explicit_p1_roles_preserved(self):
        req = self.base_req()
        req["capabilities"].insert(0, {"id": "CAP-ROLES", "actor": "ADMIN", "action": "Roles: CUSTOMER, TECHNICIAN, RECEPTION, ADMIN", "object": "roles", "requirementIds": ["REQ-ROLES"]})
        artifacts, result, _ = self.map_inline(req)
        roles = {item["id"] for item in artifacts["roleCapabilityMatrix"]["roles"]}
        self.assertEqual("PASS", result["status"])
        self.assertTrue({"CUSTOMER", "TECHNICIAN", "RECEPTION", "ADMIN"}.issubset(roles))

    def test_35_role_coverage_metric_is_100_percent(self):
        _, result, _ = self.map_inline(self.base_req())
        self.assertEqual(1.0, result["explicitRoleCoverage"])

    def test_36_role_merge_without_decision_rejected(self):
        req = self.base_req()
        artifacts, _, _ = self.map_inline(req)
        artifacts["roleCapabilityMatrix"]["roles"] = artifacts["roleCapabilityMatrix"]["roles"][:1]
        findings = canonical_mapper.validate_semantics(req, artifacts, root=ROOT)
        self.assertTrue(any(item["code"] == "ROLE_COVERAGE_INCOMPLETE" for item in findings))

    def test_37_negative_capability_preserved_v11(self):
        artifacts, _, _ = self.map_inline(self.base_req())
        self.assertTrue(any(item["role"] == "ADMIN" and item["polarity"] == "DENY" for item in artifacts["roleCapabilityMatrix"]["capabilities"]))

    def test_38_admin_management_not_self_service(self):
        artifacts, _, _ = self.map_inline(self.base_req())
        admin_allows = [item for item in artifacts["roleCapabilityMatrix"]["capabilities"] if item["role"] == "ADMIN" and item["polarity"] == "ALLOW"]
        self.assertFalse(any("ORDER_CREATE_SELF" in item.get("actions", []) for item in admin_allows))

    def test_39_assigned_scope_preserved_v11(self):
        artifacts, _, _ = self.map_inline(self.base_req())
        self.assertTrue(any(item["role"] == "TECHNICIAN" and item["dataScope"] == "ASSIGNED" for item in artifacts["roleCapabilityMatrix"]["capabilities"]))

    def test_40_supporting_entity_classification(self):
        artifacts, result, _ = self.map_inline(self.base_req())
        self.assertEqual("PASS", result["status"])
        self.assertGreaterEqual(result["supportingEntityCount"], 1)
        self.assertTrue(artifacts["domainExtensionPlan"].get("supportingEntities"))

    def test_41_extension_before_escape(self):
        req = self.base_req()
        req["businessInvariants"] = [{"id": "REQ-INV-EXT", "statement": "Reservation needs domain-specific reason and contact fields."}]
        artifacts, result, _ = self.map_inline(req)
        self.assertEqual("PASS", result["status"])
        self.assertTrue(any(item["classification"] == "DOMAIN_EXTENSION" for item in artifacts["canonicalMapping"]["requirementMappings"]))

    def test_42_supporting_entity_before_escape(self):
        req = self.base_req()
        req["capabilities"] = [{"id": "CAP-V", "actor": "CUSTOMER", "action": "Customer owns Vehicles. Reservation references Vehicle.", "object": "Vehicle", "dataScope": "OWN", "requirementIds": ["REQ-V"]}]
        artifacts, result, _ = self.map_inline(req)
        self.assertEqual("PASS", result["status"])
        self.assertTrue(any(item["classification"] == "CUSTOMER_SUPPORTING_ENTITY" for item in artifacts["canonicalMapping"]["requirementMappings"]))

    def test_43_genuine_escape_remains_escape(self):
        req = self.base_req()
        req["capabilities"] = [{"id": "CAP-X", "actor": "ADMIN", "action": "Require production payment gateway with distributed transaction microservice", "object": "payment", "dataScope": "ALL", "requirementIds": ["REQ-X"]}]
        artifacts, result, _ = self.map_inline(req)
        self.assertEqual("MANUAL_REVIEW_REQUIRED", result["status"])
        self.assertTrue(any(item["classification"] == "CANONICAL_ESCAPE_REQUIRED" for item in artifacts["canonicalMapping"]["requirementMappings"]))

    def test_44_escape_rationale_quality(self):
        req = self.base_req()
        req["capabilities"] = [{"id": "CAP-X", "actor": "ADMIN", "action": "Require production payment gateway with distributed transaction microservice", "object": "payment", "requirementIds": ["REQ-X"]}]
        artifacts, _, _ = self.map_inline(req)
        escape = artifacts["canonicalEscapePlan"]["escapes"][0]
        self.assertIn("extensionInsufficientReason", escape)
        self.assertIn("supportingEntityInsufficientReason", escape)

    def test_45_module_dependency_closure(self):
        artifacts, _, _ = self.map_inline(self.base_req())
        selected = {item["module"]: item["status"] for item in artifacts["moduleSelection"]["modules"]}
        self.assertEqual("ENABLED", selected["RESERVATION"])
        self.assertEqual("ENABLED", selected["IDENTITY"])

    def test_46_mapping_ir_artifact_split_consistency(self):
        artifacts, result, _ = self.map_inline(self.base_req())
        enabled = {item["module"] for item in artifacts["moduleSelection"]["modules"] if item["status"] == "ENABLED"}
        mapped = {item["canonicalModule"] for item in artifacts["canonicalMapping"]["requirementMappings"] if item.get("canonicalModule")}
        self.assertEqual(0, result["moduleMappingConflictCount"])
        self.assertTrue(mapped.issubset(enabled))

    def test_47_cross_artifact_module_conflict_validation(self):
        artifacts, _, _ = self.map_inline(self.base_req())
        for item in artifacts["moduleSelection"]["modules"]:
            if item["module"] == "RESERVATION":
                item["status"] = "DISABLED"
        findings = canonical_mapper.validate_semantics(self.base_req(), artifacts, root=ROOT)
        self.assertTrue(any(item["code"] == "MAPPED_REQUIREMENT_USES_DISABLED_MODULE" for item in findings))

    def test_48_customer_supporting_entity_schema_validation(self):
        artifacts, _, path = self.map_inline(self.base_req())
        command = ["python3", str(ROOT / "requirement-workflow" / "tools" / "validate_workflow_artifacts.py"), "--artifact", str(path / "domain-extension-plan.yaml")]
        completed = subprocess.run(command, cwd=str(ROOT), universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)

    def test_49_p3_compatibility_with_supporting_entity(self):
        artifacts, result, path = self.map_inline(self.base_req())
        self.assertEqual("PASS", result["status"])
        self.assertTrue((path / "domain-extension-plan.yaml").exists())
        self.assertTrue(artifacts["domainExtensionPlan"].get("supportingEntities"))

    def test_50_pet_clinic_regression_fixture(self):
        p1 = ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1" / "p1" / "customer-requirements.yaml"
        artifacts, result = canonical_mapper.run_mapper(
            p1,
            Path(tempfile.mkdtemp()),
            p1_result_path=ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1" / "p1" / "compilation-result.yaml",
            root=ROOT,
        )
        self.assertEqual("PASS", result["status"])
        self.assertEqual(1.0, result["explicitRoleCoverage"])
        self.assertEqual(0, result["moduleMappingConflictCount"])
        self.assertEqual(0, result["blockingEscapeCount"])
        self.assertEqual("ENABLED", {item["module"]: item["status"] for item in artifacts["moduleSelection"]["modules"]}["MEDIA"])

    def test_51_pet_clinic_explicit_roles_preserved(self):
        p1 = read_structured(ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1" / "p1" / "customer-requirements.yaml")
        artifacts, _, _ = self.map_inline(p1)
        self.assertEqual({"OWNER", "VET", "RECEPTION", "ADMIN"}, {item["id"] for item in artifacts["roleCapabilityMatrix"]["roles"]})

    def test_52_pet_clinic_blocking_escapes_reduced(self):
        p1 = read_structured(ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1" / "p1" / "customer-requirements.yaml")
        _, result, _ = self.map_inline(p1)
        self.assertEqual(0, result["blockingEscapeCount"])
        self.assertGreater(result["supportingEntityCount"], 0)

    def test_53_disabled_module_real_conflict_still_blocks(self):
        req = self.base_req()
        req["explicitExclusions"] = [{"id": "EXC-FORUM", "statement": "No forum feature."}]
        req["capabilities"] = [{"id": "CAP-FORUM", "actor": "CUSTOMER", "action": "Customer can create forum post", "object": "forum", "requirementIds": ["REQ-FORUM"]}]
        _, result, _ = self.map_inline(req)
        self.assertEqual("MANUAL_REVIEW_REQUIRED", result["status"])

    def test_54_p3_leakage_still_caught_v11(self):
        _, result, _ = self.map_tmp("grocery.yaml", fixture="p3-leak.yaml", validate_only=True)
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(any(item["code"] == "PRODUCT_PLANNING_LEAK" for item in result["findings"]))

    def test_55_p4_leakage_still_caught_v11(self):
        _, result, _ = self.map_tmp("grocery.yaml", fixture="p4-leak.yaml", validate_only=True)
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(any(item["code"] == "IMPLEMENTATION_LEAK" for item in result["findings"]))

    def test_56_mapping_result_contains_v11_metrics(self):
        _, result, _ = self.map_inline(self.base_req())
        for key in ["explicitRoleCoverage", "moduleMappingConflictCount", "supportingEntityCount", "escapeRecheckedCount"]:
            self.assertIn(key, result)


if __name__ == "__main__":
    unittest.main()
