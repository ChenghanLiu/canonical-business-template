import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
AGENT = ROOT / "requirement-workflow" / "validator" / "validation_agent.py"
spec = importlib.util.spec_from_file_location("validation_agent", AGENT)
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)


class P5ValidationAgentTests(unittest.TestCase):
    def test_registry_declares_required_metadata(self):
        self.assertGreaterEqual(len(agent.CHECKS), 8)
        for check in agent.CHECKS:
            self.assertTrue(check.checkId.startswith("P5-"))
            self.assertIn(check.category, agent.CATEGORIES)
            self.assertTrue(check.requiredInputs)
            self.assertIn(check.executionMode, {"DETERMINISTIC", "BOUNDED_AI_ASSISTED"})
            self.assertIn(check.failureSeverity, agent.SEVERITIES)
            self.assertIn(check.repairScopeHint, agent.REPAIR_SCOPES)
            self.assertIn(check.repairClassHint, agent.REPAIR_CLASSES)

    def test_overall_status_pass_repair_blocked(self):
        class Dummy:
            findings = []

        ctx = Dummy()
        self.assertEqual("PASS", agent.overall_status(ctx))
        ctx.findings = [
            agent.Finding(
                findingId="P5-0001",
                checkId="P5-TEST",
                category="LOCALIZATION",
                severity="MEDIUM",
                title="x",
                description="x",
            )
        ]
        self.assertEqual("REPAIR_REQUIRED", agent.overall_status(ctx))
        ctx.findings = [
            agent.Finding(
                findingId="P5-0002",
                checkId="P5-TEST",
                category="RUNTIME",
                severity="BLOCKER",
                title="x",
                description="x",
            )
        ]
        self.assertEqual("BLOCKED", agent.overall_status(ctx))

    def test_finding_defaults_repair_scope_from_category(self):
        item = agent.Finding(
            findingId="P5-0001",
            checkId="P5-TEST",
            category="MEDIA_WIRING",
            severity="HIGH",
            title="Media issue",
            description="Media issue",
            evidence=[agent.evidence_item("SOURCE", location="frontend/src/components/ui/EntityMediaEditor.vue")],
        ).as_dict()
        self.assertEqual("CUSTOMER_CODE", item["repairScope"])
        self.assertEqual("MEDIA_REPAIR", item["suggestedRepairClass"])
        self.assertFalse(item["blocking"])
        self.assertEqual("P1", item["priority"])
        self.assertTrue(agent.validate_finding_schema(item)[0])

    def test_generated_demo_account_parser(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            policy = root / "frontend/src/config/generatedRolePolicy.ts"
            policy.parent.mkdir(parents=True)
            policy.write_text(
                """
export const generatedDemoAccounts = [
  { role: 'OWNER', username: 'owner1', password: 'user123', displayName: '宠物主人', enabled: true, landing: 'ACCOUNT_CENTER', route: '/account' },
]
""",
                encoding="utf-8",
            )
            accounts = agent.parse_generated_demo_accounts(root)
        self.assertEqual(1, len(accounts))
        self.assertEqual("OWNER", accounts[0]["role"])
        self.assertEqual("/account", accounts[0]["route"])

    def test_route_present_accepts_admin_child_routes(self):
        router = """
        { path: '/admin',
          children: [
            { path: 'bookings' },
            { path: 'media' }
          ]
        }
        """
        self.assertTrue(agent.route_present(router, "/admin/bookings"))
        self.assertTrue(agent.route_present(router, "/admin/media"))
        self.assertFalse(agent.route_present(router, "/admin/orders"))

    def test_clean_pass_handoff_has_no_repair_groups(self):
        result = {"project": {"path": "/tmp/x", "identity": {}}, "status": "PASS"}
        class Dummy:
            output = Path("/tmp/p5-clean")
        handoff = agent.build_repair_handoff(Dummy(), result, [])
        self.assertFalse(handoff["repairRequired"])
        self.assertEqual([], handoff["repairGroups"])
        self.assertEqual([], handoff["findings"])
        self.assertTrue(agent.validate_handoff_schema(handoff)[0])

    def test_priority_mapping(self):
        self.assertEqual("P0", agent.severity_priority("BLOCKER"))
        self.assertEqual("P1", agent.severity_priority("HIGH"))
        self.assertEqual("P2", agent.severity_priority("MEDIUM"))
        self.assertEqual("P3", agent.severity_priority("LOW"))

    def test_repair_grouping_keeps_related_findings_together(self):
        findings = []
        for index in [1, 2]:
            findings.append(agent.Finding(
                findingId=f"P5-ROLE-{index}",
                checkId="P5-ROLES",
                category="ROLE_IDENTITY",
                severity="HIGH",
                title=f"role issue {index}",
                description="x",
                repairScope="P4_FRAMEWORK",
                suggestedRepairClass="ROLE_POLICY_REPAIR",
                affectedFiles=["frontend/src/config/generatedRolePolicy.ts"],
                evidence=[agent.evidence_item("SOURCE", location="frontend/src/config/generatedRolePolicy.ts")],
            ).as_dict())
        groups = agent.build_repair_groups(findings)
        self.assertEqual(1, len(groups))
        self.assertEqual("P4_FRAMEWORK", groups[0]["repairScope"])
        self.assertEqual(2, len(groups[0]["findingIds"]))

    def test_unrelated_findings_are_not_overgrouped(self):
        findings = [
            agent.Finding("P5-LOC", "P5-LOCALIZATION", "LOCALIZATION", "MEDIUM", "loc", "x", repairScope="CUSTOMER_CODE", suggestedRepairClass="LOCALIZATION_REPAIR").as_dict(),
            agent.Finding("P5-AUTH", "P5-AUTHZ", "AUTHORIZATION", "HIGH", "auth", "x", repairScope="CUSTOMER_CODE", suggestedRepairClass="AUTHORIZATION_REPAIR", evidence=[agent.evidence_item("API", request="GET /x")]).as_dict(),
        ]
        self.assertEqual(2, len(agent.build_repair_groups(findings)))

    def test_deduplication_and_stable_ids(self):
        class Dummy:
            current_check_id = "P5-TEST"
            findings = []
            finding_fingerprints = set()
        ctx = Dummy()
        add = agent.Context.add_finding
        first = add(ctx, "DELIVERY", "LOW", "missing", "x", expected="a", actual="b", repairScope="UNKNOWN", suggestedRepairClass="DELIVERY_REPAIR")
        second = add(ctx, "DELIVERY", "LOW", "missing", "x", expected="a", actual="b", repairScope="UNKNOWN", suggestedRepairClass="DELIVERY_REPAIR")
        self.assertIsNotNone(first)
        self.assertIsNone(second)
        self.assertEqual(1, len(ctx.findings))
        self.assertEqual(first.findingId, ctx.findings[0].findingId)

    def test_environment_finding_routes_outside_code_repair(self):
        finding = agent.Finding(
            findingId="P5-ENV-1",
            checkId="P5-ENVIRONMENT",
            category="RUNTIME",
            severity="BLOCKER",
            title="disk",
            description="disk",
            repairScope="ENVIRONMENT",
            suggestedRepairClass="ENVIRONMENT_RECOVERY",
            status="BLOCKED_BY_ENVIRONMENT",
            evidence=[agent.evidence_item("RUNTIME", source="disk")],
        ).as_dict()
        handoff = agent.build_repair_handoff(type("D", (), {"output": Path("/tmp/p5-env")})(), {"project": {}, "status": "BLOCKED"}, [finding])
        self.assertEqual(1, len(handoff["environmentBlockers"]))
        self.assertEqual([], handoff["repairGroups"])

    def test_unknown_root_cause_stays_unknown(self):
        finding = agent.Finding(
            findingId="P5-UNK",
            checkId="P5-MODULES",
            category="MODULE_COMPLETENESS",
            severity="MEDIUM",
            title="unclear",
            description="unclear",
            repairScope="UNKNOWN",
            suggestedRepairClass="UI_WIRING_REPAIR",
            confidence="LOW",
        ).as_dict()
        self.assertEqual("UNKNOWN", finding["repairScope"])
        self.assertEqual("LOW", finding["confidence"])

    def test_mutation_delta_detects_customer_code_changes(self):
        self.assertEqual([], agent.mutation_delta({"a": "1"}, {"a": "1"}))
        self.assertEqual(["a"], agent.mutation_delta({"a": "1"}, {"a": "2"}))

    def _blueprint_ctx(self, root, blueprint, ir, source_text=""):
        project = root / "customer"
        project.mkdir()
        (project / "source.java").write_text(source_text, encoding="utf-8")
        expectations = agent.derive_validation_expectations(blueprint, root / "blueprint.json")
        ctx = type("Ctx", (), {})()
        ctx.validation_mode = agent.BLUEPRINT_MODE
        ctx.artifacts = {
            "semantic_blueprint": blueprint,
            "semantic_blueprint_path": str(root / "blueprint.json"),
            "blueprint_expectations": expectations,
            "p4_materialization_ir": ir,
            "p4_roles": {"roles": [{"p1RoleId": role["roleId"], "runtimeRoleId": agent.normalize_expected_role_id(role["roleId"])} for role in blueprint.get("roles", [])]},
            "paths": {"p4_materialization_ir": str(root / "materialization-ir.yaml"), "p4_roles": str(root / "roles.yaml")},
        }
        ctx.project = project
        ctx.metrics = {}
        ctx.findings = []
        ctx.finding_fingerprints = set()
        ctx.current_check_id = "P5-BLUEPRINT-CONTRACT"
        ctx.add_finding = agent.Context.add_finding.__get__(ctx, type(ctx))
        return ctx

    def _sample_blueprint(self, stateful=False, relationships=None):
        workflow = {"workflowId": "WF-1", "name": "Flow", "actors": ["ROLE-A"], "states": ["NEW", "DONE"] if stateful else ["NEW"], "transitions": ["complete"] if stateful else [], "effects": [], "relatedEntities": ["ENT-1"], "relatedCapabilities": ["CAP-1"]}
        return {
            "blueprintVersion": "1",
            "product": {"name": "Fixture", "language": "en-US"},
            "roles": [{"roleId": "ROLE-A", "name": "Operator", "capabilities": ["CAP-1"], "sourceRefs": {"sourceSections": ["SEC-A"]}, "capabilityAssignmentEvidence": [{"roleId": "ROLE-A", "sourceSections": ["SEC-1"]}]}],
            "entities": [{"entityId": "ENT-1", "name": "Thing", "fields": [{"name": "Name"}], "relationships": relationships or [], "sourceRefs": {"sourceSections": ["SEC-1"]}}],
            "workflows": [dict(workflow, sourceRefs={"sourceSections": ["SEC-1"]})],
            "capabilities": [{"capabilityId": "CAP-1", "name": "Thing management", "required": True, "entities": ["ENT-1"], "workflows": ["WF-1"], "roles": ["ROLE-A"], "includedAtomicDetails": [{"detailId": "D1", "sourceText": "Name"}], "sourceRefs": {"sourceSections": ["SEC-1"]}, "roleAssignmentEvidence": [{"roleId": "ROLE-A", "sourceSections": ["SEC-1"]}]}],
            "navigation": [],
        }

    def test_generic_complete_capability_p5_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blueprint = self._sample_blueprint(stateful=True)
            ir = {"supportingEntities": [{"id": "ENT-1", "technicalName": "Thing", "fields": [{"label": "Name"}], "roleActions": [{"name": "complete"}], "workflows": [{"workflowId": "WF-1"}]}]}
            ctx = self._blueprint_ctx(root, blueprint, ir, "CAP-1 Thing Name complete NEW DONE")
            status, _, _, metrics = agent.blueprint_contract_check(ctx)
        self.assertEqual("PASS", status)
        self.assertEqual(1, metrics["blueprintCapabilityPass"])

    def test_generic_missing_capability_p5_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = self._blueprint_ctx(root, self._sample_blueprint(), {"supportingEntities": []}, "")
            status, _, _, metrics = agent.blueprint_contract_check(ctx)
        self.assertEqual("FAIL", status)
        self.assertEqual(1, metrics["blueprintCapabilityFail"])
        self.assertEqual("UNSUPPORTED_SEMANTIC_CAPABILITY", ctx.findings[0].repairScope)

    def test_generic_partial_workflow_p5_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blueprint = self._sample_blueprint(stateful=True)
            ir = {"supportingEntities": [{"id": "ENT-1", "technicalName": "Thing", "fields": [{"label": "Name"}], "workflows": []}]}
            ctx = self._blueprint_ctx(root, blueprint, ir, "CAP-1 Thing Name")
            status, _, _, metrics = agent.blueprint_contract_check(ctx)
        self.assertEqual("FAIL", status)
        self.assertEqual(1, metrics["blueprintCapabilityPartial"])
        self.assertEqual("CRUD_WITH_STATUS_ONLY", metrics["blueprintCapabilityResults"][0]["status"])

    def test_generic_relationship_p5_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blueprint = self._sample_blueprint(relationships=[{"targetEntityId": "ENT-2"}])
            ir = {"supportingEntities": [{"id": "ENT-1", "technicalName": "Thing", "fields": [{"label": "Name"}]}]}
            ctx = self._blueprint_ctx(root, blueprint, ir, "CAP-1 Thing Name")
            _, _, _, metrics = agent.blueprint_contract_check(ctx)
        self.assertEqual(1, metrics["blueprintRelationshipChecks"])

    def test_generic_role_fidelity_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blueprint = self._sample_blueprint()
            ctx = self._blueprint_ctx(root, blueprint, {"supportingEntities": [{"id": "ENT-1", "technicalName": "Thing", "fields": [{"label": "Name"}]}]}, "CAP-1 Thing Name")
            ctx.artifacts["p4_roles"] = {"roles": []}
            status, _, _, metrics = agent.blueprint_contract_check(ctx)
        self.assertEqual("FAIL", status)
        self.assertEqual(1, metrics["blueprintMissingRoleCount"])

    def test_p5_role_fidelity_accepts_string_capability_evidence_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blueprint = self._sample_blueprint()
            ir = {"supportingEntities": [{"id": "ENT-1", "technicalName": "Thing", "fields": [{"label": "Name"}]}]}
            ctx = self._blueprint_ctx(root, blueprint, ir, "CAP-1 Thing Name")
            ctx.artifacts["p4_roles"] = {"roles": [
                {"p1RoleId": "ROLE-A", "runtimeRoleId": "ROLE_A", "landingRoute": "/operator", "capabilities": ["CAP-1"]},
            ]}
            status, _, _, metrics = agent.blueprint_contract_check(ctx)
        self.assertEqual("PASS", status)
        self.assertEqual([], metrics["roleFidelityFindings"])

    def test_p5_role_fidelity_accepts_object_capability_evidence_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blueprint = self._sample_blueprint()
            ir = {"supportingEntities": [{"id": "ENT-1", "technicalName": "Thing", "fields": [{"label": "Name"}]}]}
            ctx = self._blueprint_ctx(root, blueprint, ir, "CAP-1 Thing Name")
            ctx.artifacts["p4_roles"] = {"roles": [
                {"p1RoleId": "ROLE-A", "runtimeRoleId": "ROLE_A", "landingRoute": "/operator", "capabilities": [{"capability": "CAP-1", "allowed": True, "scope": "ALL"}]},
            ]}
            status, _, _, metrics = agent.blueprint_contract_check(ctx)
        self.assertEqual("PASS", status)
        self.assertEqual([], metrics["roleFidelityFindings"])

    def test_p5_role_fidelity_fails_closed_on_malformed_capability_evidence_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blueprint = self._sample_blueprint()
            ir = {"supportingEntities": [{"id": "ENT-1", "technicalName": "Thing", "fields": [{"label": "Name"}]}]}
            ctx = self._blueprint_ctx(root, blueprint, ir, "CAP-1 Thing Name")
            ctx.artifacts["p4_roles"] = {"roles": [
                {"p1RoleId": "ROLE-A", "runtimeRoleId": "ROLE_A", "landingRoute": "/operator", "capabilities": [{"allowed": True}, 42]},
            ]}
            status, _, _, metrics = agent.blueprint_contract_check(ctx)
        self.assertEqual("FAIL", status)
        self.assertIn("MALFORMED_ROLE_CAPABILITY_EVIDENCE", metrics["roleFidelityFindings"])
        self.assertEqual("BLOCKER", ctx.findings[0].severity)
        self.assertEqual("P4_FRAMEWORK", ctx.findings[0].repairScope)

    def test_p5_rejects_role_capability_collapse_false_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            blueprint = self._sample_blueprint()
            blueprint["roles"].append({"roleId": "ROLE-B", "name": "Reviewer", "capabilities": ["CAP-1"], "sourceRefs": {"sourceSections": ["SEC-B"]}})
            blueprint["capabilities"].append({"capabilityId": "CAP-2", "name": "Review", "required": True, "entities": ["ENT-1"], "workflows": [], "roles": ["ROLE-A", "ROLE-B"], "includedAtomicDetails": [{"detailId": "D2", "sourceText": "Review"}], "sourceRefs": {"sourceSections": ["SEC-2"]}})
            for role in blueprint["roles"]:
                role["capabilities"] = ["CAP-1", "CAP-2"]
                role.pop("capabilityAssignmentEvidence", None)
            blueprint["capabilities"][0]["roles"] = ["ROLE-A", "ROLE-B"]
            blueprint["capabilities"][0].pop("roleAssignmentEvidence", None)
            ir = {"supportingEntities": [{"id": "ENT-1", "technicalName": "Thing", "fields": [{"label": "Name"}]}]}
            ctx = self._blueprint_ctx(root, blueprint, ir, "CAP-1 CAP-2 Thing Name Review")
            ctx.artifacts["p4_roles"] = {"roles": [
                {"p1RoleId": "ROLE-A", "runtimeRoleId": "ROLE_A", "landingRoute": "/admin", "capabilityIds": ["CAP-1", "CAP-2"]},
                {"p1RoleId": "ROLE-B", "runtimeRoleId": "ROLE_B", "landingRoute": "/admin", "capabilityIds": ["CAP-1", "CAP-2"]},
            ]}
            status, _, _, metrics = agent.blueprint_contract_check(ctx)
        self.assertEqual("FAIL", status)
        self.assertIn("ROLE_CAPABILITY_SEPARATION_COLLAPSE", metrics["roleFidelityFindings"])

    def test_generic_p7_boundary_classification_fixture(self):
        self.assertEqual("UNSUPPORTED_SEMANTIC_CAPABILITY", agent.classify_repair_scope_for_capability({"status": "MISSING_CAPABILITY"}))
        self.assertEqual("CUSTOMER_CODE", agent.classify_repair_scope_for_capability({"status": "CRUD_WITH_STATUS_ONLY"}))


if __name__ == "__main__":
    unittest.main()
