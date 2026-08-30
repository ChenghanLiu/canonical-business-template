import tempfile
import unittest
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
SEMANTIC_DIR = ROOT / "requirement-workflow" / "semantic-blueprint"
if str(SEMANTIC_DIR) not in sys.path:
    sys.path.insert(0, str(SEMANTIC_DIR))

from catalog import build_catalog
from adapter import P4_OPERATIONAL_UI_DNA, p4_snake_case_from_technical, p4_technical_name, preflight_p4_contract
from semantic_blueprint_agent import run_semantic_blueprint
from validator import validate_blueprint


class SemanticBlueprintTests(unittest.TestCase):
    def run_text(self, text, extra_catalog_entries=None):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            input_path = tmp_path / "requirements.md"
            output_dir = tmp_path / "out"
            input_path.write_text(text, encoding="utf-8")
            blueprint, validation, adapter = run_semantic_blueprint(
                input_path,
                output_dir,
                root=ROOT,
                extra_catalog_entries=extra_catalog_entries,
            )
            self.assertTrue((output_dir / "business-blueprint.yaml").exists())
            self.assertTrue((output_dir / "blueprint-validation-result.yaml").exists())
            self.assertTrue((output_dir / "template-catalog-snapshot.yaml").exists())
            self.assertTrue((output_dir / "adapter-result.yaml").exists())
            return blueprint, validation, adapter

    def test_01_simple_generic_system_passes(self):
        text = """# Inventory Operations

## Warehouse Clerk
- view item list
- search by name
- submit stock adjustment

## Operations Manager
- approve stock adjustment
- view dashboard metrics

## Stock Adjustment Flow
- draft
- submitted
- approved
- rejected
- clerk submits adjustment -> manager approves adjustment

Demo only. Primary language: en-US.
"""
        blueprint, validation, adapter = self.run_text(text)
        self.assertEqual("PASS", validation["status"])
        self.assertGreaterEqual(len(blueprint["roles"]), 2)
        self.assertGreaterEqual(len(blueprint["capabilities"]), 2)
        self.assertIn("customerBuildSpec", adapter)

    def test_02_atomic_detail_compression_preserves_details(self):
        fields = "\n".join("- field %02d" % i for i in range(1, 21))
        text = """# Generic Record System

## Record Management
%s
- pending
- active
- completed
- create record
- update record
- complete record
""" % fields
        blueprint, validation, _ = self.run_text(text)
        self.assertEqual("PASS", validation["status"])
        self.assertLess(len(blueprint["capabilities"]), 10)
        self.assertGreaterEqual(validation["coverage"]["atomicDetailsAccounted"], 23)

    def test_03_multi_module_not_giant_capability(self):
        text = """# Service Desk

## Request Intake
- create request
- search requests
- filter by status

## Approval Flow
- submitted
- approved
- rejected
- reviewer approves request

## Reporting
- view dashboard
- monthly trend report

## Notifications
- notify owner when status changes
"""
        blueprint, validation, _ = self.run_text(text)
        self.assertEqual("PASS", validation["status"])
        self.assertGreaterEqual(len(blueprint["capabilities"]), 4)
        self.assertFalse([f for f in validation["findings"] if f["code"] == "GIANT_CAPABILITY"])

    def test_04_language_is_cross_cutting_without_business_module(self):
        text = """# Internal Review Tool

Primary language: fr-FR.

## Reviewer
- view case list
- approve case

## Case Workflow
- pending
- approved
"""
        blueprint, validation, _ = self.run_text(text)
        self.assertEqual("PASS", validation["status"])
        self.assertEqual("fr-FR", blueprint["crossCutting"]["productLanguage"])
        self.assertFalse([cap for cap in blueprint["capabilities"] if cap["name"] == "fr-FR"])

    def test_05_open_world_roles_preserved(self):
        text = """# Review Board

## Intake Specialist
- create case
- edit case

## Quality Reviewer
- review case
- approve case
"""
        blueprint, validation, _ = self.run_text(text)
        self.assertEqual("PASS", validation["status"])
        role_names = {role["name"] for role in blueprint["roles"]}
        self.assertIn("Intake Specialist", role_names)
        self.assertIn("Quality Reviewer", role_names)
        capability_sets = {role["name"]: set(role["capabilities"]) for role in blueprint["roles"]}
        self.assertNotEqual(capability_sets["Intake Specialist"], capability_sets["Quality Reviewer"])

    def test_06_workflow_states_transitions_actors_represented(self):
        text = """# Approval Console

## Processor
- submit application

## Review Workflow
- draft
- submitted
- approved
- rejected
- draft -> submitted -> approved
"""
        blueprint, validation, _ = self.run_text(text)
        self.assertEqual("PASS", validation["status"])
        self.assertTrue(blueprint["workflows"])
        self.assertTrue(blueprint["workflows"][0]["states"])
        self.assertTrue(blueprint["workflows"][0]["transitions"])

    def test_07_unknown_template_fails_closed(self):
        blueprint, validation, _ = self.run_text("""# Tool

## Worker
- create item
""")
        blueprint["capabilities"][0]["templateHints"]["templateFamilyIds"] = ["UNKNOWN_TEMPLATE"]
        result = validate_blueprint(blueprint, build_catalog(root=ROOT))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("UNKNOWN_TEMPLATE_SELECTION", {item["code"] for item in result["findings"]})

    def test_08_catalog_extension_discoverable_without_parser_change(self):
        extra = [{
            "moduleId": "TIMELINE_VIEW",
            "templateFamilyId": "TIMELINE_VIEW",
            "moduleType": "UI",
            "capabilitiesProvided": ["TIMELINE"],
            "supportedPagePatterns": ["DETAIL_PAGE"],
            "supportedEntityPatterns": [],
            "supportedWorkflowPatterns": ["STATUS_WORKFLOW"],
            "supportedUiPatterns": ["TIMELINE"],
            "requiredInputs": ["workflow"],
            "optionalInputs": [],
            "dependencies": [],
            "conflicts": [],
            "extensionPoints": [],
            "validationHooks": ["P6_ROUTE_RENDER"],
        }]
        catalog = build_catalog(root=ROOT, extra_entries=extra)
        self.assertIn("TIMELINE_VIEW", {entry["moduleId"] for entry in catalog["entries"]})

    def test_09_legacy_mode_is_not_default_changed(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "requirements.md"
            input_path.write_text("# Tool\n\n## User\n- view items\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                run_semantic_blueprint(input_path, Path(tmp) / "out", root=ROOT, mode="LEGACY_FRONTEND")

    def test_10_adapter_emits_p4_supported_ui_dna(self):
        _, _, adapter = self.run_text("""# Field Service Desk

## Dispatcher
- view work queue
- assign service job
""")
        self.assertEqual("PASS", adapter["adapterResult"]["status"])
        self.assertEqual(P4_OPERATIONAL_UI_DNA, adapter["customerBuildSpec"]["uiDna"])
        self.assertEqual(P4_OPERATIONAL_UI_DNA, adapter["productPlan"]["uiDna"])
        self.assertNotIn("OPERATIONAL", adapter["customerBuildSpec"]["uiDna"].values())
        self.assertFalse(adapter["adapterResult"]["unsupportedOperationalLiteralReachesP4"])

    def test_11_adapter_preserves_multi_role_identity_for_p4(self):
        _, _, adapter = self.run_text("""# Multi Role Console

## Intake Specialist
- create case
- update case

## Quality Reviewer
- review case
- approve case
""")
        roles = adapter["customerBuildSpec"]["roles"]
        role_ids = [role["id"] for role in roles]
        self.assertEqual(len(role_ids), len(set(role_ids)))
        self.assertTrue(all("-" not in role_id for role_id in role_ids))
        self.assertTrue(all(role["runtimeRoleId"] == role["id"] for role in roles))
        self.assertTrue(all(role.get("blueprintRoleId") for role in roles))
        self.assertTrue(adapter["adapterResult"]["roleIdentityPreservedThroughAdapter"])

    def test_12_adapter_emits_top_level_role_capability_matrix(self):
        _, _, adapter = self.run_text("""# Operations Console

## Operator
- view equipment
- update equipment status

## Supervisor
- approve equipment request
""")
        rows = adapter["roleCapabilityMatrix"]["capabilities"]
        roles = {role["id"] for role in adapter["roleCapabilityMatrix"]["roles"]}
        self.assertTrue(rows)
        self.assertTrue({row["role"] for row in rows}.issubset(roles))
        self.assertTrue(all(row["polarity"] == "ALLOW" for row in rows))

    def test_13_adapter_loss_accounting_has_no_silent_required_drop(self):
        _, _, adapter = self.run_text("""# Workflow Console

Primary language: zh-CN.

## Operator
- create request
- track request

## Request Workflow
- draft
- submitted
- completed
- draft -> submitted -> completed
""")
        loss = adapter["adapterResult"]["lossAccounting"]
        self.assertEqual(0, loss["requiredUnsupported"])
        self.assertEqual(0, loss["requiredDropped"])
        self.assertEqual(0, loss["silentlyDropped"])
        self.assertEqual(0, loss["atomicDetailIndependentMappings"])

    def test_14_adapter_preflight_rejects_unsupported_ui_dna(self):
        build_spec = {
            "uiDna": {"preset": "OPERATIONAL"},
            "modules": [{"id": "IDENTITY", "status": "ENABLED"}],
            "roles": [{"id": "USER", "runtimeRoleId": "USER"}],
        }
        product_plan = {"uiDna": {"preset": "OPERATIONAL"}}
        module_selection = {"modules": [{"module": "IDENTITY", "status": "ENABLED"}]}
        role_matrix = {"roles": [{"id": "USER"}], "capabilities": [{"role": "USER", "capability": "CAP", "polarity": "ALLOW"}]}
        extension_plan = {"extensions": []}
        loss = {"requiredUnsupported": 0, "requiredDropped": 0, "silentlyDropped": 0}
        preflight = preflight_p4_contract(build_spec, product_plan, module_selection, role_matrix, extension_plan, loss)
        self.assertEqual("FAIL", preflight["status"])
        self.assertTrue(preflight["unsupportedOperationalLiteralReachesP4"])

    def test_15_adapter_emits_p4_map_shaped_analytics_plan(self):
        _, _, adapter = self.run_text("""# Reporting Console

## Analyst
- view dashboard metrics
- export monthly report
""")
        analytics = adapter["productPlan"]["analyticsPlan"]
        self.assertIsInstance(analytics, dict)
        self.assertIn("metrics", analytics)

    def test_16_adapter_emits_real_media_opportunity_when_media_required(self):
        _, _, adapter = self.run_text("""# Service Portal

## Operator
- view service requests
""")
        media = adapter["productPlan"]["mediaPlan"]
        self.assertTrue(media["runtimeLocalAssetsRequired"])
        self.assertTrue(media["opportunities"])
        self.assertEqual("PRODUCT_HOME", media["opportunities"][0]["ownerType"])

    def test_17_adapter_normalizes_p4_java_unsafe_entity_and_field_names(self):
        _, _, adapter = self.run_text("""# Numbered Console

## Operator
- 7. UI / UX requirements
- 10. demo data
- 3
- 设备
""")
        spec = adapter["customerBuildSpec"]
        self.assertEqual("PASS", adapter["adapterResult"]["adapterPreflight"]["status"])
        for entity in spec["supportingEntities"]:
            concept = entity["entityConcept"]
            if entity.get("blueprintName", "").startswith(("7_", "10_")):
                self.assertTrue(concept.startswith("BlueprintEntity_"))
            table_name = p4_snake_case_from_technical(p4_technical_name(concept, entity["id"]))
            self.assertLessEqual(len("idx_%s_owner" % table_name), 64)
            for field in entity["fields"]:
                self.assertFalse(field["name"][0].isdigit())
                field["name"].encode("ascii")

    def test_18_generic_distinct_roles_fixture(self):
        blueprint, validation, _ = self.run_text("""# Generic Workflow Desk

## Alpha Handler
- create intake
- update intake

## Beta Reviewer
- view intake
- approve intake

## Gamma Observer
- view audit summary
""")
        self.assertEqual("PASS", validation["status"])
        names = {role["name"] for role in blueprint["roles"]}
        self.assertEqual({"Alpha Handler", "Beta Reviewer", "Gamma Observer"}, names)
        self.assertEqual(3, len({tuple(role["capabilities"]) for role in blueprint["roles"]}))

    def test_19_generic_shared_capabilities_allowed_with_evidence(self):
        blueprint = {
            "blueprintVersion": "1",
            "product": {"name": "Shared Desk", "description": "Shared work", "primaryLanguage": "en-US", "productMode": "DEMO", "demoPolicy": "demo"},
            "roles": [
                {"roleId": "ROLE-A", "name": "Alpha Handler", "description": "actor", "capabilities": ["CAP-1"], "authExpectation": {"loginRequired": True}, "sourceRefs": {"sourceSections": ["SEC-A"]}, "capabilityAssignmentEvidence": [{"roleId": "ROLE-A", "sourceSections": ["SEC-1"]}]},
                {"roleId": "ROLE-B", "name": "Beta Handler", "description": "actor", "capabilities": ["CAP-1"], "authExpectation": {"loginRequired": True}, "sourceRefs": {"sourceSections": ["SEC-B"]}, "capabilityAssignmentEvidence": [{"roleId": "ROLE-B", "sourceSections": ["SEC-1"]}]},
            ],
            "capabilities": [{"capabilityId": "CAP-1", "name": "Shared queue", "type": "CRUD", "description": "shared", "required": True, "roles": ["ROLE-A", "ROLE-B"], "entities": ["ENT-1"], "actions": ["view queue"], "workflows": [], "pages": ["PAGE-1"], "filters": [], "navigation": ["NAV-1"], "validationExpectations": [], "templateHints": {"templateFamilyIds": ["DATA_TABLE"]}, "sourceRefs": {"sourceSections": ["SEC-1"]}, "includedAtomicDetails": [{"detailId": "D1"}], "roleAssignmentEvidence": [{"roleId": "ROLE-A"}, {"roleId": "ROLE-B"}]}],
            "entities": [{"entityId": "ENT-1", "name": "Queue", "fields": [], "relationships": [], "lifecycle": {}, "sourceRefs": {"sourceSections": ["SEC-1"]}}],
            "workflows": [],
            "navigation": [{"roleId": "ROLE-A", "entries": [{"navId": "NAV-1", "targetPage": "PAGE-1", "routeExpectation": "/queue"}]}],
            "ui": {}, "demoData": {}, "crossCutting": {"productLanguage": "en-US"}, "traceability": {"majorSourceSections": [{"sectionId": "SEC-1"}], "atomicDetailRefs": [{"detailId": "D1", "parentConstructId": "CAP-1", "sourceSectionId": "SEC-1"}]},
        }
        result = validate_blueprint(blueprint, build_catalog(root=ROOT))
        self.assertEqual("PASS", result["status"])

    def test_20_generic_role_capability_collapse_fixture(self):
        blueprint, _, _ = self.run_text("""# Role Collapse Source

## Alpha Handler
- create item

## Beta Reviewer
- approve item

## Gamma Observer
- view report
""")
        all_caps = [cap["capabilityId"] for cap in blueprint["capabilities"]]
        for role in blueprint["roles"]:
            role["capabilities"] = all_caps[:]
            role.pop("capabilityAssignmentEvidence", None)
        for cap in blueprint["capabilities"]:
            cap["roles"] = [role["roleId"] for role in blueprint["roles"]]
            cap.pop("roleAssignmentEvidence", None)
        result = validate_blueprint(blueprint, build_catalog(root=ROOT))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("ROLE_CAPABILITY_COLLAPSE", {item["code"] for item in result["findings"]})

    def test_21_generic_false_actor_fragments_are_not_roles(self):
        blueprint, validation, _ = self.run_text("""# Assignment Desk

## Requester
- submit request

## Reviewer
- approve request

## Request Fields
- Owner
- Assignee
- Created By
- Approver Name
- Contact Person
""")
        self.assertEqual("PASS", validation["status"])
        role_names = {role["name"] for role in blueprint["roles"]}
        self.assertEqual({"Requester", "Reviewer"}, role_names)

    def test_22_generic_open_world_role_names_fixture(self):
        blueprint, validation, _ = self.run_text("""# Unusual Actor Desk

## Nebula Curator
- create sample

## Quartz Arbiter
- review sample
""")
        self.assertEqual("PASS", validation["status"])
        self.assertEqual({"Nebula Curator", "Quartz Arbiter"}, {role["name"] for role in blueprint["roles"]})


if __name__ == "__main__":
    unittest.main()
