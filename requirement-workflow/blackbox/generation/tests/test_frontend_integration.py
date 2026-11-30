import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from static_frontend_fixture import StaticFixture, StaticLocalRuntime, boundary
from findings import is_repairable


class FrontendIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.fixture = StaticFixture(self.root)
        StaticLocalRuntime.instances = []

    def missing_browser(self):
        shim = self.root / "missing-playwright.cjs"
        shim.write_text("const Module=require('node:module');const load=Module._load;"
                        "Module._load=function(id,...args){if(id==='playwright')"
                        "throw Error('fixture Playwright unavailable');return load.call(this,id,...args);};")
        return patch.dict('os.environ', {'NODE_OPTIONS': '--require=' + str(shim)})

    def test_static_stage2_reports_blocked_when_the_browser_adapter_dependency_is_missing(self):
        with self.missing_browser():
            result = self.fixture.run(self.root / "evidence")
        self.assertEqual("FAIL", result["status"], result)
        real = result["realRevalidation"]
        self.assertEqual("BLOCKED", real["status"])
        self.assertEqual("BLOCKED", real["stage4"]["status"])
        self.assertEqual("BROWSER_ADAPTER", real["findings"][0]["failureOwner"])
        self.assertEqual("PASS", real["stage4"]["stateIsolation"]["status"])
        self.assertTrue(real["sourceHashVerified"])
        self.assertTrue(real["acceptanceImmutabilityVerified"])
        self.assertTrue(all(p.poll() is not None for r in StaticLocalRuntime.instances for p in r.processes))

    def test_missing_required_frontend_fails_native_stage2_and_real_revalidation(self):
        shutil.rmtree(str(self.fixture.source / "frontend"))
        with patch.object(boundary, "verify_runtime_startup", return_value={"status": "NOT_RUN"}):
            result = self.fixture.stage2(self.root / "stage2", live=True)
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(result["frontendBuild"]["frontendExists"])
        real = self.fixture.revalidate(self.fixture.source, self.root / "acceptance")
        self.assertEqual("FAIL", real["status"])
        self.assertEqual("CUSTOMER_CODE", real["findings"][0]["failureOwner"])
        self.assertEqual([], StaticLocalRuntime.instances)

    def test_unknown_frontend_blocks_native_stage2_and_real_revalidation(self):
        shutil.rmtree(str(self.fixture.source / "frontend"))
        (self.fixture.source / "frontend").mkdir()
        (self.fixture.source / "frontend/notes.txt").write_text("Unknown artifact")
        with patch.object(boundary, "verify_runtime_startup", return_value={"status": "NOT_RUN"}):
            result = self.fixture.stage2(self.root / "stage2", live=True)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("UNKNOWN", result["frontendBuild"]["frontendKind"])
        real = self.fixture.revalidate(self.fixture.source, self.root / "acceptance")
        self.assertEqual("BLOCKED", real["status"])
        self.assertEqual("FRAMEWORK", real["findings"][0]["failureOwner"])
        self.assertEqual([], StaticLocalRuntime.instances)

    def test_validator_invented_probe_path_is_blocked_not_customer_failure(self):
        class InventedProbe(StaticLocalRuntime):
            def probe(self, url):
                if url.endswith("/"):
                    self.timeout = 1
                    url += "missing"
                return super().probe(url)
        result = self.fixture.revalidate(self.fixture.source, self.root / "evidence", runtime=InventedProbe)
        self.assertEqual("PASS", result["build"]["status"])
        self.assertEqual("NOT_APPLICABLE", result["build"]["frontendBuild"]["buildStatus"])
        self.assertEqual("BLOCKED", result["runtime"]["status"])
        self.assertEqual("FRAMEWORK", result["runtime"]["failureOwner"])
        self.assertIn("404", result["runtime"]["reason"])
        self.assertEqual("BLOCKED", result["stage4"]["status"])
        self.assertEqual("BLOCKED", result["status"])
        self.assertFalse(any(is_repairable(f) for f in result['findings']))
        self.assertTrue(all(p.poll() is not None for r in InventedProbe.instances for p in r.processes))

    def test_static_customer_mutation_is_not_mislabeled_as_a_customer_failure_when_browser_cannot_start(self):
        path = self.fixture.source / "frontend/app.js"
        path.write_text(path.read_text().replace(".json()).count;", ".json()).count + 1;"))
        with self.missing_browser():
            result = self.fixture.revalidate(self.fixture.source, self.root / "evidence")
        self.assertEqual("PASS", result["build"]["status"])
        self.assertEqual("PASS", result["runtime"]["status"])
        self.assertEqual("PASS", result["stage3"]["status"])
        self.assertEqual("BLOCKED", result["stage4"]["status"])
        self.assertEqual("BROWSER_ADAPTER", result["findings"][0]["failureOwner"])
        self.assertEqual("BLOCKED", result["status"])


if __name__ == "__main__":
    unittest.main()
