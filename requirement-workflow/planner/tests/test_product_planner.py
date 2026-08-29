import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
PLANNER_DIR = ROOT / "requirement-workflow" / "planner"
MAPPER_DIR = ROOT / "requirement-workflow" / "mapper"
sys.path.insert(0, str(MAPPER_DIR))
mapper_spec = importlib.util.spec_from_file_location("canonical_mapper", str(MAPPER_DIR / "canonical_mapper.py"))
mapper = importlib.util.module_from_spec(mapper_spec)
mapper_spec.loader.exec_module(mapper)
for helper_name in ["models", "yaml_io", "policy_loader", "prompt_builder", "mapping_validator", "canonical_mapper"]:
    sys.modules.pop(helper_name, None)
sys.path.insert(0, str(PLANNER_DIR))
planner_spec = importlib.util.spec_from_file_location("product_planner", str(PLANNER_DIR / "product_planner.py"))
planner = importlib.util.module_from_spec(planner_spec)
planner_spec.loader.exec_module(planner)

from models import FakePlanningModelClient, HeuristicPlanningModelClient, reconcile_artifacts, role_landings_for
from planning_validator import summarize, validate_schema_shape, validate_semantics
from yaml_io import read_structured


class ProductPlannerTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        for name in ["models", "yaml_io", "policy_loader", "prompt_builder", "planning_validator", "product_planner"]:
            sys.modules.pop(name, None)

    def input_path(self, name):
        if "/" in name:
            return (MAPPER_DIR / "fixtures" / "customer-requirements" / name).resolve()
        return MAPPER_DIR / "fixtures" / "customer-requirements" / name

    def fixture_response(self, name):
        return PLANNER_DIR / "fixtures" / "model-responses" / name

    def make_p2(self, input_name="grocery.yaml"):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p2 = Path(tmp.name) / "p2"
        p1_result = Path(tmp.name) / "p1-result.yaml"
        p1_result.write_text("schemaVersion: 1\nstatus: PASS\n", encoding="utf-8")
        _, result = mapper.run_mapper(self.input_path(input_name), p2, p1_result_path=p1_result, root=ROOT)
        self.assertEqual("PASS", result["status"])
        return p2

    def plan_tmp(self, input_name="grocery.yaml", fixture=None, client=None, validate_only=False):
        p2 = self.make_p2(input_name)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        client = client or (FakePlanningModelClient.from_path(self.fixture_response(fixture)) if fixture else HeuristicPlanningModelClient())
        artifacts, result = planner.run_planner(
            self.input_path(input_name),
            p2 / "canonical-mapping.yaml",
            p2 / "role-capability-matrix.yaml",
            p2 / "module-selection.yaml",
            p2 / "domain-extension-plan.yaml",
            Path(tmp.name),
            client=client,
            mapping_result_path=p2 / "mapping-result.yaml",
            escape_plan_path=p2 / "canonical-escape-plan.yaml",
            root=ROOT,
            validate_only=validate_only,
        )
        return artifacts, result, Path(tmp.name), p2

    def test_01_valid_grocery_passes(self):
        _, result, _, _ = self.plan_tmp("grocery.yaml")
        self.assertEqual("PASS", result["status"])

    def test_02_product_plan_written(self):
        _, _, path, _ = self.plan_tmp("grocery.yaml")
        self.assertTrue((path / "product-plan.yaml").exists())

    def test_03_customer_build_spec_written(self):
        _, _, path, _ = self.plan_tmp("grocery.yaml")
        self.assertTrue((path / "customer-build-spec.yaml").exists())

    def test_04_planning_result_p4_allowed(self):
        _, result, _, _ = self.plan_tmp("grocery.yaml")
        self.assertEqual("P4", result["nextPhaseAllowed"])

    def test_05_grocery_expected_ui(self):
        artifacts, _, _, _ = self.plan_tmp("grocery.yaml")
        ui = artifacts["productPlan"]["uiDna"]
        self.assertEqual("WARM_MARKETPLACE", ui["preset"])
        self.assertEqual("MARKETPLACE", ui["homepageArchetype"])
        self.assertEqual("VISUAL_GRID", ui["listingArchetype"])

    def test_06_zh_cn_locale_representable(self):
        artifacts, _, _, _ = self.plan_tmp("grocery.yaml")
        self.assertEqual("zh-CN", artifacts["productPlan"]["locale"]["primary"])
        self.assertIn("customerVisibleLanguages", artifacts["productPlan"]["locale"])

    def test_07_lab_fixture_scientific(self):
        artifacts, _, _, _ = self.plan_tmp("relabel.yaml")
        self.assertIn(artifacts["productPlan"]["uiDna"]["preset"], {"SCIENTIFIC_INSTITUTIONAL", "INDUSTRIAL_SERVICE"})

    def test_08_resort_fixture_premium(self):
        artifacts, _, _, _ = self.plan_tmp("../../../fixtures/valid-ski-v1/customer-requirements.yaml")
        self.assertIn(artifacts["productPlan"]["uiDna"]["preset"], {"OUTDOOR_PREMIUM", "SCIENTIFIC_INSTITUTIONAL"})

    def test_09_role_landings(self):
        artifacts, _, _, _ = self.plan_tmp("grocery.yaml")
        landings = {item["role"]: item["landingType"] for item in artifacts["productPlan"]["roleLandingPages"]}
        self.assertEqual("ACCOUNT_CENTER", landings["CUSTOMER"])
        self.assertEqual("PERSONAL_WORKSPACE", landings["DELIVERY"])
        self.assertEqual("EXECUTIVE", landings["ADMIN"])

    def test_10_disabled_modules_absent_from_navigation(self):
        artifacts, _, _, _ = self.plan_tmp("grocery.yaml")
        modules = {item["module"] for item in artifacts["productPlan"]["navigation"]}
        self.assertNotIn("FORUM", modules)
        self.assertNotIn("RESERVATION", modules)

    def test_11_media_generated_zero(self):
        artifacts, result, _, _ = self.plan_tmp("grocery.yaml")
        self.assertEqual(0, artifacts["productPlan"]["mediaPlan"]["generatedSyntheticImages"])
        self.assertEqual(0, result["generatedMediaPlannedCount"])

    def test_12_media_semantic_blueberries(self):
        artifacts, _, _, _ = self.plan_tmp("grocery.yaml")
        subjects = [item["semanticSubject"] for item in artifacts["productPlan"]["mediaPlan"]["opportunities"]]
        self.assertIn("blueberries", " ".join(subjects).lower())

    def test_13_split_media_auth_has_opportunity(self):
        artifacts, _, _, _ = self.plan_tmp("grocery.yaml")
        self.assertTrue(any(item["slot"] == "AUTH_LOGIN_HERO" for item in artifacts["productPlan"]["mediaPlan"]["opportunities"]))

    def test_14_executive_analytics_planned(self):
        artifacts, result, _, _ = self.plan_tmp("grocery.yaml")
        self.assertTrue(artifacts["productPlan"]["analyticsPlan"]["executiveDashboardRequired"])
        self.assertTrue(result["executiveAnalyticsSatisfied"])

    def test_15_no_fake_datasets(self):
        artifacts, _, _, _ = self.plan_tmp("grocery.yaml")
        self.assertTrue(artifacts["productPlan"]["analyticsPlan"]["noFakeDatasets"])

    def test_16_invalid_ui_dna_fails(self):
        _, result, _, _ = self.plan_tmp("grocery.yaml", fixture="invalid-ui.yaml", validate_only=True)
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(any(item["code"] == "UI_DNA_INVALID" for item in result["findings"]))

    def test_17_p4_leak_fails(self):
        _, result, _, _ = self.plan_tmp("grocery.yaml", fixture="p4-leak.yaml", validate_only=True)
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(any(item["code"] == "IMPLEMENTATION_LEAK" for item in result["findings"]))

    def test_18_media_insufficient_fails(self):
        _, result, _, _ = self.plan_tmp("grocery.yaml", fixture="media-insufficient.yaml", validate_only=True)
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(any(item["code"] in {"MEDIA_PLAN_INSUFFICIENT", "GENERATED_MEDIA_PLANNED"} for item in result["findings"]))

    def test_19_schema_repair(self):
        _, result, _, _ = self.plan_tmp("grocery.yaml", fixture="schema-repair.yaml")
        self.assertEqual(1, result["repairAttempts"])
        self.assertEqual("PASS", result["schemaValidation"])

    def test_20_workflow_validator_accepts_p3(self):
        _, result, path, p2 = self.plan_tmp("grocery.yaml")
        self.assertEqual("PASS", result["status"])
        cmd = ["python3", str(ROOT / "requirement-workflow" / "tools" / "validate_workflow_artifacts.py"), "--p3-dir", str(path), "--p2-modules", str(p2 / "module-selection.yaml"), "--p2-role-matrix", str(p2 / "role-capability-matrix.yaml")]
        completed = subprocess.run(cmd, cwd=str(ROOT), universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)

    def v11_inputs(self):
        return {
            "requirements": {
                "schemaVersion": 1,
                "system": {"name": "Generic Service Operations", "domain": "field service", "businessPurpose": "Manage customer appointments and assigned work."},
                "locale": {"primary": "en-US", "customerVisibleLanguages": ["en-US"]},
                "entities": [{"id": "Vehicle", "name": "Vehicle", "purpose": "Customer-owned vehicle profile with photos."}],
                "workflows": [{"id": "WF-APPT", "name": "Appointment Lifecycle", "actors": ["CUSTOMER", "SERVICE_ADVISOR"], "states": ["requested", "confirmed", "completed"], "requirementIds": ["REQ-APPT"]}],
                "capabilities": [{"id": "CAP-ANALYTICS", "actor": "ADMIN", "action": "appointment trend dashboard", "object": "appointments", "dataScope": "ALL", "requirementIds": ["REQ-ANALYTICS"]}],
                "negativeCapabilities": [{"id": "NEG-ADMIN-SELF", "actor": "ADMIN", "prohibition": "Admin cannot use customer self-service appointment booking.", "requirementIds": ["REQ-NEG"]}],
                "mediaNeeds": [{"id": "REQ-MEDIA", "ownerType": "Vehicle", "slots": ["COVER"]}],
                "reportingAnalytics": [{"id": "REQ-ANALYTICS", "statement": "appointment trend"}],
            },
            "mapping": {"schemaVersion": 1, "requirementMappings": [{"mappingId": "MAP-APPT", "requirementId": "REQ-APPT", "classification": "DIRECT_REUSE", "canonicalModule": "RESERVATION", "implementationOwner": "RESERVATION", "actions": ["RESERVATION_CREATE"], "dataScope": "OWN"}]},
            "roleMatrix": {
                "schemaVersion": 1,
                "invariant": "NO CAPABILITY -> NO SURFACE",
                "roles": [
                    {"id": "CUSTOMER", "persona": "customer", "dataScope": "OWN", "p1RoleId": "P1-CUSTOMER", "displayName": "Customer"},
                    {"id": "TECHNICIAN", "persona": "worker", "dataScope": "ASSIGNED", "p1RoleId": "P1-TECH", "displayName": "Technician"},
                    {"id": "SERVICE_ADVISOR", "persona": "operator", "dataScope": "SCOPED", "p1RoleId": "P1-ADVISOR", "displayName": "Service Advisor"},
                    {"id": "ADMIN", "persona": "admin", "dataScope": "ALL", "p1RoleId": "P1-ADMIN", "displayName": "Admin"},
                ],
                "capabilities": [
                    {"id": "CAP-CUSTOMER", "role": "CUSTOMER", "capability": "RESERVATION_CREATE_SELF", "polarity": "ALLOW", "dataScope": "OWN", "canonicalModule": "RESERVATION", "businessOperationIntent": "create own appointment and manage own profile", "surfaceIntent": ["Self Service"], "visibleSurfaces": ["Self Service"], "actions": ["RESERVATION_CREATE"]},
                    {"id": "CAP-TECH", "role": "TECHNICIAN", "capability": "TASK_EXECUTE_ASSIGNED", "polarity": "ALLOW", "dataScope": "ASSIGNED", "canonicalModule": "TASK", "businessOperationIntent": "execute assigned task read start complete assigned records", "surfaceIntent": ["Work Queue"], "visibleSurfaces": ["Work Queue"], "actions": ["TASK_EXECUTE_ASSIGNED"]},
                    {"id": "CAP-ADVISOR", "role": "SERVICE_ADVISOR", "capability": "RESERVATION_MANAGE", "polarity": "ALLOW", "dataScope": "SCOPED", "canonicalModule": "RESERVATION", "businessOperationIntent": "manage appointments assign tasks handle feedback confirm appointments", "surfaceIntent": ["Operations Queue"], "visibleSurfaces": ["Operations Queue"], "actions": ["RESERVATION_MANAGE"]},
                    {"id": "CAP-ADMIN", "role": "ADMIN", "capability": "ADMIN_MANAGE", "polarity": "ALLOW", "dataScope": "ALL", "canonicalModule": "DASHBOARD", "businessOperationIntent": "manage users audit all analytics system configuration", "surfaceIntent": ["Executive Dashboard"], "visibleSurfaces": ["Executive Dashboard"], "actions": ["DASHBOARD_VIEW"]},
                    {"id": "DENY-ADMIN", "role": "ADMIN", "capability": "ORDER_CREATE_SELF", "polarity": "DENY", "dataScope": "SCOPED", "canonicalModule": "RESERVATION", "businessOperationIntent": "Admin cannot use customer self-service appointment booking", "surfaceIntent": [], "visibleSurfaces": [], "actions": []},
                ],
            },
            "modules": {"schemaVersion": 1, "modules": [{"module": "RESERVATION", "status": "ENABLED"}, {"module": "TASK", "status": "ENABLED"}, {"module": "DASHBOARD", "status": "ENABLED"}, {"module": "MEDIA", "status": "ENABLED"}, {"module": "ORDER", "status": "DISABLED"}]},
            "extensions": {"schemaVersion": 1, "supportingEntities": [{"id": "SUP-VEHICLE", "entityConcept": "Vehicle", "referencedByCanonicalModule": "RESERVATION", "purpose": "Customer-owned vehicle profile", "ownershipScope": "OWN", "lifecycleOwnership": "CUSTOMER_DOMAIN"}], "extensions": [{"id": "EXT-DETAIL", "parentCanonicalModule": "RESERVATION", "parentCanonicalEntity": "Reservation", "extensionConcept": "ReservationDetail", "purpose": "Capture appointment-specific data", "fieldsOrConcepts": ["service notes"], "relationshipStyle": "ONE_TO_ONE_TYPED_EXTENSION", "lifecycleOwnership": "RESERVATION"}]},
            "escapePlan": {"schemaVersion": 1, "escapes": []},
        }

    def v11_artifacts(self, inputs=None):
        inputs = inputs or self.v11_inputs()
        output = HeuristicPlanningModelClient().plan({"inputs": inputs, "decisions": {}})
        artifacts = reconcile_artifacts(inputs, output)
        findings = validate_schema_shape(artifacts) + validate_semantics(inputs, artifacts)
        return inputs, artifacts, summarize(artifacts, findings, 0)

    def test_21_supporting_entity_preserved(self):
        _, artifacts, result = self.v11_artifacts()
        self.assertEqual("SUP-VEHICLE", artifacts["customerBuildSpec"]["supportingEntities"][0]["id"])
        self.assertEqual(1.0, result["supportingEntityPreservationCoverage"])

    def test_22_supporting_entity_missing_causes_fail(self):
        inputs, artifacts, _ = self.v11_artifacts()
        artifacts["customerBuildSpec"]["supportingEntities"] = []
        findings = validate_semantics(inputs, artifacts)
        self.assertTrue(any(item["code"] == "BUILD_SPEC_SEMANTIC_LOSS" for item in findings))

    def test_23_domain_extension_preserved(self):
        _, artifacts, result = self.v11_artifacts()
        self.assertEqual("EXT-DETAIL", artifacts["customerBuildSpec"]["domainExtensions"][0]["id"])
        self.assertEqual(1.0, result["domainExtensionPreservationCoverage"])

    def test_24_domain_extension_missing_causes_fail(self):
        inputs, artifacts, _ = self.v11_artifacts()
        artifacts["customerBuildSpec"]["domainExtensions"] = []
        self.assertTrue(any(item["code"] == "BUILD_SPEC_SEMANTIC_LOSS" for item in validate_semantics(inputs, artifacts)))

    def test_25_explicit_role_preservation(self):
        _, artifacts, result = self.v11_artifacts()
        self.assertEqual({"CUSTOMER", "TECHNICIAN", "SERVICE_ADVISOR", "ADMIN"}, {item["id"] for item in artifacts["customerBuildSpec"]["roles"]})
        self.assertEqual(1.0, result["explicitRolePreservationCoverage"])

    def test_26_worker_role_not_account_center(self):
        inputs = self.v11_inputs()
        landings = {item["role"]: item["landingType"] for item in role_landings_for(inputs["roleMatrix"])}
        self.assertEqual("PERSONAL_WORKSPACE", landings["TECHNICIAN"])

    def test_27_operator_role_not_account_center(self):
        inputs = self.v11_inputs()
        landings = {item["role"]: item["landingType"] for item in role_landings_for(inputs["roleMatrix"])}
        self.assertEqual("OPERATIONAL", landings["SERVICE_ADVISOR"])

    def test_28_customer_role_uses_account_center(self):
        inputs = self.v11_inputs()
        self.assertEqual("ACCOUNT_CENTER", {item["role"]: item["landingType"] for item in role_landings_for(inputs["roleMatrix"])}["CUSTOMER"])

    def test_29_admin_role_uses_executive(self):
        inputs = self.v11_inputs()
        self.assertEqual("EXECUTIVE", {item["role"]: item["landingType"] for item in role_landings_for(inputs["roleMatrix"])}["ADMIN"])

    def test_30_negative_role_surface_preserved(self):
        _, artifacts, _ = self.v11_artifacts()
        self.assertEqual(["DENY-ADMIN"], [item["id"] for item in artifacts["customerBuildSpec"]["rolePolicies"]["negativeCapabilities"]])

    def test_31_p3_obligations_preserve_p2_accounting_metadata(self):
        inputs = self.v11_inputs()
        inputs["requirements"]["requirementTraceability"] = [
            {"requirementId": "REQ-PARENT", "sourceText": "Service Module", "requirementType": "MODULE", "criticality": "REQUIRED", "state": "PRESERVED"},
            {"requirementId": "REQ-FIELD", "sourceText": "- Field One", "requirementType": "DATA_REQUIREMENT", "criticality": "REQUIRED", "state": "ACCOUNTED_BY_PARENT_MAPPING", "accountingState": "ACCOUNTED_BY_PARENT_MAPPING", "parentRequirementId": "REQ-PARENT", "mappingId": "MAP-PARENT"},
            {"requirementId": "REQ-LANG", "sourceText": "The final customer UI MUST be Chinese.", "requirementType": "PRODUCT_LANGUAGE", "criticality": "REQUIRED", "state": "CROSS_CUTTING_PASSTHROUGH", "accountingState": "CROSS_CUTTING_PASSTHROUGH", "passthroughType": "PRODUCT_LANGUAGE"},
        ]
        inputs["mapping"]["traceabilityContract"] = {"contractVersion": 2, "phase": "P2", "status": "PASS", "requirements": inputs["requirements"]["requirementTraceability"]}
        _, artifacts, result = self.v11_artifacts(inputs)
        self.assertEqual("PASS", result["status"])
        obligations = {item["requirementId"]: item for item in artifacts["customerBuildSpec"]["implementationObligations"]}
        self.assertEqual("REQ-PARENT", obligations["REQ-FIELD"]["parentRequirementId"])
        self.assertEqual("MAP-PARENT", obligations["REQ-FIELD"]["mappingId"])
        self.assertEqual("CROSS_CUTTING_PASSTHROUGH", obligations["REQ-LANG"]["accountingState"])

    def test_31_unrelated_terminology_detected(self):
        inputs, artifacts, _ = self.v11_artifacts()
        artifacts["productPlan"]["terminology"].append({"canonical": "BAD", "customerTerm": "酒店房间"})
        self.assertTrue(any(item["code"] == "TERMINOLOGY_DOMAIN_CONFLICT" for item in validate_semantics(inputs, artifacts)))

    def test_32_p1_explicit_terminology_preferred(self):
        _, artifacts, _ = self.v11_artifacts()
        terms = {item["customerTerm"] for item in artifacts["productPlan"]["terminology"]}
        self.assertIn("Vehicle", terms)

    def test_33_fixture_contamination_prevented(self):
        _, artifacts, _ = self.v11_artifacts()
        self.assertNotIn("商品", {item["customerTerm"] for item in artifacts["productPlan"]["terminology"]})

    def test_34_media_semantic_specificity(self):
        _, artifacts, result = self.v11_artifacts()
        subjects = " ".join(item["semanticSubject"] for item in artifacts["productPlan"]["mediaPlan"]["opportunities"])
        self.assertIn("Vehicle", subjects)
        self.assertEqual(0, result["mediaSemanticSpecificityIssueCount"])

    def test_35_generic_media_refined_from_entity(self):
        inputs, artifacts, _ = self.v11_artifacts()
        artifacts["productPlan"]["mediaPlan"]["opportunities"] = [{"entityType": "USER", "semanticEntityIdentity": "User", "slot": "COVER", "required": True, "semanticSubject": "User"}]
        repaired = reconcile_artifacts(inputs, artifacts)
        self.assertIn("Vehicle", repaired["productPlan"]["mediaPlan"]["opportunities"][0]["semanticSubject"])

    def test_36_analytics_source_traceability(self):
        _, artifacts, result = self.v11_artifacts()
        self.assertEqual("RESERVATION", artifacts["productPlan"]["analyticsPlan"]["charts"][0]["sourceModule"])
        self.assertEqual(0, result["analyticsDomainConflictCount"])

    def test_37_unrelated_analytics_default_rejected(self):
        inputs, artifacts, _ = self.v11_artifacts()
        artifacts["productPlan"]["analyticsPlan"]["charts"] = [{"id": "BAD", "sectionType": "TREND_CHART", "metric": "AMOUNT_OVER_TIME", "sourceModule": "ORDER", "semantic": "sales order trend"}]
        self.assertTrue(any(item["code"] == "ANALYTICS_DOMAIN_CONFLICT" for item in validate_semantics(inputs, artifacts)))

    def test_38_build_spec_lossiness_detected(self):
        inputs, artifacts, _ = self.v11_artifacts()
        artifacts["customerBuildSpec"]["roles"] = artifacts["customerBuildSpec"]["roles"][:1]
        self.assertTrue(any(item["code"] == "BUILD_SPEC_SEMANTIC_LOSS" for item in validate_semantics(inputs, artifacts)))

    def test_39_build_spec_no_loss_passes(self):
        _, _, result = self.v11_artifacts()
        self.assertEqual(0, result["buildSpecLossCount"])

    def test_40_p2_supporting_entities_carried_to_build_spec(self):
        _, artifacts, _ = self.v11_artifacts()
        self.assertEqual("Vehicle", artifacts["customerBuildSpec"]["supportingEntities"][0]["entityConcept"])

    def test_41_p2_extensions_carried_to_build_spec(self):
        _, artifacts, _ = self.v11_artifacts()
        self.assertEqual("ReservationDetail", artifacts["customerBuildSpec"]["domainExtensions"][0]["extensionConcept"])

    def test_42_role_runtime_intent_carried_to_build_spec(self):
        _, artifacts, _ = self.v11_artifacts()
        tech = next(item for item in artifacts["customerBuildSpec"]["roleRuntimeIntent"] if item["id"] == "TECHNICIAN")
        self.assertEqual("WORKER_ASSIGNED_EXECUTION", tech["semanticCategory"])

    def test_43_disabled_module_surface_still_rejected(self):
        inputs, artifacts, _ = self.v11_artifacts()
        artifacts["productPlan"]["navigation"].append({"role": "ADMIN", "module": "ORDER", "label": "Order", "intent": "Order", "routePolicy": "CAPABILITY_GUARDED"})
        self.assertTrue(any(item["code"] == "DISABLED_MODULE_SURFACE" for item in validate_semantics(inputs, artifacts)))

    def test_44_p4_implementation_leak_still_rejected(self):
        inputs, artifacts, _ = self.v11_artifacts()
        artifacts["productPlan"]["contentPlan"] = {"note": "FooController.java"}
        self.assertTrue(any(item["code"] == "IMPLEMENTATION_LEAK" for item in validate_semantics(inputs, artifacts)))

    def test_45_pet_clinic_regression_fixture_passes(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name)
        run = ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1"
        _, result = planner.run_planner(run / "p1/customer-requirements.yaml", run / "p2-v1.1/canonical-mapping.yaml", run / "p2-v1.1/role-capability-matrix.yaml", run / "p2-v1.1/module-selection.yaml", run / "p2-v1.1/domain-extension-plan.yaml", out, mapping_result_path=run / "p2-v1.1/mapping-result.yaml", escape_plan_path=run / "p2-v1.1/canonical-escape-plan.yaml", root=ROOT)
        self.assertEqual("PASS", result["status"])

    def test_46_pet_clinic_vet_landing_fixed(self):
        run = ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1"
        inputs = {"requirements": read_structured(run / "p1/customer-requirements.yaml"), "mapping": read_structured(run / "p2-v1.1/canonical-mapping.yaml"), "roleMatrix": read_structured(run / "p2-v1.1/role-capability-matrix.yaml"), "modules": read_structured(run / "p2-v1.1/module-selection.yaml"), "extensions": read_structured(run / "p2-v1.1/domain-extension-plan.yaml"), "escapePlan": read_structured(run / "p2-v1.1/canonical-escape-plan.yaml")}
        self.assertEqual("PERSONAL_WORKSPACE", {item["role"]: item["landingType"] for item in role_landings_for(inputs["roleMatrix"])}["VET"])

    def test_47_pet_clinic_reception_landing_fixed(self):
        run = ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1"
        role_matrix = read_structured(run / "p2-v1.1/role-capability-matrix.yaml")
        self.assertEqual("OPERATIONAL", {item["role"]: item["landingType"] for item in role_landings_for(role_matrix)}["RECEPTION"])

    def test_48_pet_clinic_terminology_fixed(self):
        run = ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1"
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name)
        artifacts, _ = planner.run_planner(run / "p1/customer-requirements.yaml", run / "p2-v1.1/canonical-mapping.yaml", run / "p2-v1.1/role-capability-matrix.yaml", run / "p2-v1.1/module-selection.yaml", run / "p2-v1.1/domain-extension-plan.yaml", out, mapping_result_path=run / "p2-v1.1/mapping-result.yaml", escape_plan_path=run / "p2-v1.1/canonical-escape-plan.yaml", root=ROOT)
        terms = {item["customerTerm"] for item in artifacts["productPlan"]["terminology"]}
        self.assertIn("宠物", terms)
        self.assertNotIn("商品", terms)
        self.assertNotIn("User", terms)

    def test_49_pet_clinic_media_plan_domain_specific(self):
        run = ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1"
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name)
        artifacts, _ = planner.run_planner(run / "p1/customer-requirements.yaml", run / "p2-v1.1/canonical-mapping.yaml", run / "p2-v1.1/role-capability-matrix.yaml", run / "p2-v1.1/module-selection.yaml", run / "p2-v1.1/domain-extension-plan.yaml", out, mapping_result_path=run / "p2-v1.1/mapping-result.yaml", escape_plan_path=run / "p2-v1.1/canonical-escape-plan.yaml", root=ROOT)
        subjects = " ".join(item["semanticSubject"] for item in artifacts["productPlan"]["mediaPlan"]["opportunities"])
        self.assertIn("宠物", subjects)

    def test_50_pet_clinic_build_spec_loss_count_zero(self):
        run = ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1"
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name)
        _, result = planner.run_planner(run / "p1/customer-requirements.yaml", run / "p2-v1.1/canonical-mapping.yaml", run / "p2-v1.1/role-capability-matrix.yaml", run / "p2-v1.1/module-selection.yaml", run / "p2-v1.1/domain-extension-plan.yaml", out, mapping_result_path=run / "p2-v1.1/mapping-result.yaml", escape_plan_path=run / "p2-v1.1/canonical-escape-plan.yaml", root=ROOT)
        self.assertEqual(0, result["buildSpecLossCount"])


if __name__ == "__main__":
    unittest.main()
