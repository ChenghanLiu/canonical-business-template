import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "requirement-workflow" / "tools" / "prepare_customer_delivery.py"
spec = importlib.util.spec_from_file_location("prepare_customer_delivery", str(TOOL))
delivery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(delivery)


class PrepareCustomerDeliveryTests(unittest.TestCase):
    def fixture(self, name):
        return ROOT / "requirement-workflow" / "fixtures" / "delivery" / name

    def copy_fixture(self, name):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        dst = Path(tmp.name) / name
        shutil.copytree(str(self.fixture(name)), str(dst))
        return dst

    def test_01_valid_manifest_passes(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertEqual("PASS", report["status"])

    def test_02_internal_artifact_excluded(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn("CANONICAL_MAPPING.md", report["excluded"])

    def test_03_delivery_readme_retained(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn("README.md", report["included"])

    def test_04_runtime_required_yaml_retained(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn("config/app.yaml", report["included"])

    def test_05_env_flagged_excluded(self):
        project = self.copy_fixture("env-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn(".env", report["excluded"])
        self.assertTrue(any(f["code"] == "DELIVERY_SECRET_FILE_PRESENT" for f in report["findings"]))

    def test_06_env_example_retained(self):
        project = self.copy_fixture("env-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn(".env.example", report["included"])

    def test_07_canonical_terminology_leak_detected(self):
        project = self.copy_fixture("leak-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertTrue(any(f["code"] == "DELIVERY_CANONICAL_TERMINOLOGY_LEAK" for f in report["findings"]))

    def test_08_source_project_unchanged_after_sanitization(self):
        project = self.copy_fixture("valid-project")
        before = sorted(str(p.relative_to(project)) for p in project.rglob("*") if p.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            delivery.prepare(project, project / "delivery-manifest.yaml", output=Path(tmp) / "out", dry_run=False)
        after = sorted(str(p.relative_to(project)) for p in project.rglob("*") if p.is_file())
        self.assertEqual(before, after)

    def test_09_dry_run_creates_no_delivery_copy(self):
        project = self.copy_fixture("valid-project")
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "out"
            delivery.prepare(project, project / "delivery-manifest.yaml", output=output, dry_run=True)
            self.assertFalse(output.exists())

    def test_10_delivery_staging_contains_expected_files(self):
        project = self.copy_fixture("valid-project")
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "out"
            report = delivery.prepare(project, project / "delivery-manifest.yaml", output=output, dry_run=False)
            self.assertEqual("PASS", report["status"])
            self.assertTrue((output / "README.md").exists())
            self.assertTrue((output / "backend" / "app.txt").exists())
            self.assertFalse((output / "CANONICAL_MAPPING.md").exists())

    def test_11_excluded_runtime_dependency_causes_fail(self):
        project = self.copy_fixture("runtime-missing-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertEqual("FAIL", report["status"])
        self.assertTrue(any(f["code"] == "DELIVERY_RUNTIME_DEPENDENCY_MISSING" for f in report["findings"]))

    def test_12_invalid_manifest_rejected_by_workflow_validator(self):
        validator_path = ROOT / "requirement-workflow" / "tools" / "validate_workflow_artifacts.py"
        spec = importlib.util.spec_from_file_location("validate_workflow_artifacts", str(validator_path))
        validator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(validator)
        findings = validator.validate_artifact(ROOT, ROOT / "requirement-workflow" / "fixtures" / "delivery" / "invalid-manifest.yaml")
        self.assertTrue(any(f["code"] == "INVALID_DELIVERY_MANIFEST" for f in findings))

    def test_13_internal_validation_report_excluded(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn("reports/browser-qa/result.txt", report["excluded"])

    def test_14_demo_asset_retained_when_runtime_required(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn("demo-assets/product.txt", report["included"])

    def test_15_requirement_workflow_excluded_from_normal_delivery(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn("requirement-workflow/internal.txt", report["excluded"])

    def test_16_p2_mapping_artifacts_are_internal_by_default(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn("requirement-workflow/runs/demo/p2/canonical-mapping.yaml", report["excluded"])

    def test_17_p3_planning_artifacts_are_internal_by_default(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn("requirement-workflow/runs/demo/p3/product-plan.yaml", report["excluded"])

    def test_18_p4_execution_artifacts_are_internal_by_default(self):
        project = self.copy_fixture("valid-project")
        report = delivery.prepare(project, project / "delivery-manifest.yaml", dry_run=True)
        self.assertIn("requirement-workflow/runs/demo/p4/execution-plan.yaml", report["excluded"])
        self.assertIn("requirement-workflow/runs/demo/p4/execution-journal.yaml", report["excluded"])
        self.assertIn("requirement-workflow/runs/demo/p4/execution-result.yaml", report["excluded"])


if __name__ == "__main__":
    unittest.main()
