import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

BLACKBOX = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BLACKBOX))
from generation.provider import boundary
from delivery import portable_delivery


class MavenRuntimeReadyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.customer = Path(self.tmp.name) / "customer"
        self.backend = self.customer / "backend"
        fixture = Path(__file__).parent / "fixtures/maven-runtime-ready"
        shutil.copytree(fixture, self.backend)
        self.jar = self.backend / "target/runtime-ready-1.0.0.jar"

    def build(self):
        result = boundary.verify_backend_build(self.customer)
        self.assertEqual("PASS", result["status"], result.get("stdout", "") + result.get("stderr", ""))
        return result

    def assert_current_jar(self, expected):
        result = boundary.run_command(["java", "-jar", str(self.jar)], self.customer, 30)
        self.assertEqual("PASS", result["status"], result)
        self.assertIn(expected, result["stdout"])

    def test_clean_source_materializes_executable_artifact_before_customer_tests(self):
        self.assertFalse(self.jar.exists())
        self.build()
        self.assert_current_jar("current-source-v1")
        tests = boundary.run_customer_tests(self.customer)
        self.assertEqual("PASS", tests["status"])
        self.assert_current_jar("current-source-v1")

    def test_repaired_source_replaces_old_jar_and_removes_obsolete_outputs(self):
        self.build()
        before = boundary.tree_hash(self.customer)
        old = self.backend / "target/obsolete.jar"
        old.write_text("stale output")
        source = self.backend / "src/main/java/fixture/Main.java"
        source.write_text(source.read_text().replace("current-source-v1", "current-source-v2"))
        self.assertNotEqual(before, boundary.tree_hash(self.customer))
        self.build()
        self.assertFalse(old.exists())
        self.assert_current_jar("current-source-v2")

    def test_failed_tests_cannot_leave_previous_artifact_authoritative(self):
        self.build()
        self.assert_current_jar("current-source-v1")
        test = self.backend / "src/test/java/fixture/MainTest.java"
        test.write_text(test.read_text().replace("assertTrue(true)", "assertTrue(false)"))
        result = boundary.verify_backend_build(self.customer)
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(self.jar.exists())
        finding = boundary.stage2_findings({"backendBuild": result}, "build.json")[0]
        self.assertEqual("CUSTOMER_CODE", finding["failureOwner"])

    def test_restore_uses_same_lifecycle_before_runtime(self):
        def runtime(customer, *args, **kwargs):
            self.assertEqual(self.customer, customer)
            self.assert_current_jar("current-source-v1")
            return {"status": "PASS", "backendReachable": True, "frontendReachable": True}
        with patch.object(portable_delivery, "verify_frontend_build", return_value={}), patch.object(
            portable_delivery, "verify_restored_runtime", side_effect=runtime
        ):
            result = portable_delivery.default_restore_verifier(self.customer, "fixture", {})
        self.assertEqual("PASS", result["backendBuild"]["status"])
        self.assertEqual("PASS", result["runtime"]["status"])


if __name__ == "__main__":
    unittest.main()
