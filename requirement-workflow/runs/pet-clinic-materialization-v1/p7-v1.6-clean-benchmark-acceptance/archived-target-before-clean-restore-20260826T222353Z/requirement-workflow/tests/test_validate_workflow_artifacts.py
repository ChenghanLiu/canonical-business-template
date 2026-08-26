import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "requirement-workflow" / "tools" / "validate_workflow_artifacts.py"
spec = importlib.util.spec_from_file_location("validate_workflow_artifacts", TOOL)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class WorkflowArtifactValidationTests(unittest.TestCase):
    def setUp(self):
        self.valid_fixture = ROOT / "requirement-workflow" / "fixtures" / "valid-ski-v1"
        self.invalid_fixture = ROOT / "requirement-workflow" / "fixtures" / "invalid"

    def codes(self, findings):
        return {item["code"] for item in findings}

    def test_valid_p1_artifact_passes(self):
        findings = validator.validate_artifact(ROOT, self.valid_fixture / "customer-requirements.yaml")
        self.assertEqual([], findings)

    def test_invalid_p1_artifact_fails_for_forbidden_implementation_value(self):
        findings = validator.validate_artifact(ROOT, self.invalid_fixture / "customer-requirements-invalid.yaml")
        self.assertIn("FORBIDDEN_PHASE_VALUE", self.codes(findings))

    def test_valid_mapping_cross_reference_passes(self):
        findings = validator.validate_cross_artifacts(self.valid_fixture)
        self.assertEqual([], findings)

    def test_role_reference_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for source in self.valid_fixture.glob("*.yaml"):
                (tmp_path / source.name).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
            (tmp_path / "role-capability-matrix.yaml").write_text(
                (self.invalid_fixture / "role-capability-matrix-invalid.yaml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            findings = validator.validate_cross_artifacts(tmp_path)
        self.assertIn("ROLE_REFERENCE_MISMATCH", self.codes(findings))

    def test_disabled_module_planned_ui_surface_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for source in self.valid_fixture.glob("*.yaml"):
                (tmp_path / source.name).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
            (tmp_path / "product-plan.yaml").write_text(
                (self.invalid_fixture / "product-plan-disabled-surface.yaml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            findings = validator.validate_cross_artifacts(tmp_path)
        self.assertIn("DISABLED_MODULE_SURFACE", self.codes(findings))

    def test_invalid_phase_transition_rejected(self):
        ok, message = validator.transition_allowed(ROOT, "P1", "P3")
        self.assertFalse(ok)
        self.assertIn("cannot transition", message)

    def test_repair_routing_returns_expected_owner_phase(self):
        self.assertEqual(["P2", "P4"], validator.repair_route(ROOT, "DEAD_SURFACE"))

    def test_complete_build_spec_passes(self):
        findings = validator.validate_artifact(ROOT, self.valid_fixture / "customer-build-spec.yaml")
        self.assertEqual([], findings)

    def test_unknown_status_and_severity_rejected(self):
        data = {
            "schemaVersion": 1,
            "phase": "P5",
            "status": "SORT_OF_OK",
            "checks": [{"id": "x", "status": "PASS", "severity": "URGENTISH", "summary": "bad"}],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "validation-static.yaml"
            path.write_text(
                "\n".join(
                    [
                        "schemaVersion: 1",
                        "phase: P5",
                        "status: SORT_OF_OK",
                        "checks:",
                        "  - id: x",
                        "    status: PASS",
                        "    severity: URGENTISH",
                        "    summary: bad",
                        "",
                    ]
                ),
                encoding="utf-8",
            )
            findings = validator.validate_artifact(ROOT, path)
        codes = self.codes(findings)
        self.assertIn("UNKNOWN_STATUS", codes)
        self.assertIn("UNKNOWN_SEVERITY", codes)

    def test_legacy_fixture_classification_remains_accessible(self):
        path = ROOT / "requirement-workflow" / "validation" / "ski-resort-operations" / "LEGACY_FIXTURE_CLASSIFICATION.md"
        text = path.read_text(encoding="utf-8")
        self.assertIn("legacy mixed-stage regression fixture", text)
        self.assertIn("P1 customer intent", text)
        self.assertIn("P2 Canonical mapping", text)
        self.assertIn("P3 product planning", text)

    def test_v14_runtime_controlled_statuses_are_accepted(self):
        data = {
            "schemaVersion": 1,
            "phase": "P4",
            "status": "FAIL",
            "entries": [
                {"operationId": "OP-1", "type": "BUILD_DOCKER", "status": "ENVIRONMENT_BLOCKED"},
                {"operationId": "OP-2", "type": "DATABASE_HEALTH_VERIFY", "status": "SKIPPED_DEPENDENCY"},
            ],
        }
        self.assertEqual([], validator.validate_controlled_values(data, Path("execution-journal.yaml")))

    def test_v14_nested_not_verified_status_is_rejected(self):
        data = {"schemaVersion": 1, "phase": "P4", "status": "PASS", "details": {"status": "NOT_VERIFIED"}}
        findings = validator.validate_controlled_values(data, Path("execution-journal.yaml"))
        self.assertIn("UNKNOWN_STATUS", self.codes(findings))


if __name__ == "__main__":
    unittest.main()
