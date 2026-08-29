import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
VALIDATOR_PATH = ROOT / "requirement-workflow" / "tools" / "validate_workflow_artifacts.py"
spec = importlib.util.spec_from_file_location("validate_workflow_artifacts", str(VALIDATOR_PATH))
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class WorkflowArtifactValidatorTests(unittest.TestCase):
    def test_seed_manifest_business_status_value_is_not_control_status(self):
        data = {"seedManifest": {"rows": [{"values": {"status": "客户业务状态"}}]}}
        findings = validator.validate_controlled_values(data, Path("execution-plan.yaml"))
        self.assertNotIn("UNKNOWN_STATUS", {item["code"] for item in findings})

    def test_control_status_values_are_still_checked(self):
        data = {"status": "客户业务状态"}
        findings = validator.validate_controlled_values(data, Path("execution-result.yaml"))
        self.assertIn("UNKNOWN_STATUS", {item["code"] for item in findings})


if __name__ == "__main__":
    unittest.main()
