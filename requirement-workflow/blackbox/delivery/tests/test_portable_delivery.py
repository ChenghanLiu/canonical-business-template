import importlib.util
import json
import os
import socket
import tempfile
import unittest
import zipfile
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "portable_delivery.py"
SPEC = importlib.util.spec_from_file_location("portable_delivery_impl", MODULE_PATH)
delivery = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(delivery)


def accepted_results(stage6=False):
    result = {
        "stage3": {"status": "PASS"},
        "stage4": {"status": "PASS"},
        "stage5": {"status": "PASS"},
        "references": {"stage3": "/internal/stage3.json"},
    }
    if stage6:
        result["stage6"] = {"status": "PASS"}
    return result


def passing_frontend():
    return {"verificationVersion": delivery.FRONTEND_VERIFICATION_VERSION,
            "frontendExists": True, "frontendRequired": True, "frontendKind": "NPM",
            "buildStepApplicable": True, "buildStatus": "PASS", "status": "PASS"}


def passing_verifier(restored, run_id, runtime):
    return {
        "backendBuild": {"status": "PASS", "workspace": str(restored)},
        "frontendBuild": passing_frontend(),
        "runtime": {"status": "PASS", "backendReachable": True, "frontendReachable": True},
    }


class PortableDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.customer_tmp = tempfile.TemporaryDirectory(prefix="stage7-test-")
        self.customer = Path(self.customer_tmp.name) / "customer"
        self.customer.mkdir()
        (self.customer / "backend").mkdir()
        (self.customer / "backend" / "app.py").write_text("print('demo')\n", encoding="utf-8")
        (self.customer / "frontend").mkdir()
        (self.customer / "frontend" / "package.json").write_text('{"scripts":{"build":"echo built"}}\n', encoding="utf-8")
        (self.customer / "docker-compose.yml").write_text("services: {}\n", encoding="utf-8")
        (self.customer / "README.md").write_text(
            "# Demo\nPrerequisites: Docker. Start with docker compose up. Open http://localhost. Stop with docker compose down.\n",
            encoding="utf-8",
        )
        self.other_tmp = tempfile.TemporaryDirectory(prefix="stage7-output-")
        self.base = Path(self.other_tmp.name)

    def tearDown(self):
        self.customer_tmp.cleanup()
        self.other_tmp.cleanup()

    def run_delivery(self, results=None, accepted_hash=None, verifier=passing_verifier, run_id="fixture"):
        accepted_hash = accepted_hash or delivery.functional_source_hash(self.customer)
        return delivery.create_portable_delivery(
            self.customer, accepted_hash, results or accepted_results(), self.base / "output",
            self.base / "restores", {}, verifier, run_id=run_id, customer_root=Path(self.customer_tmp.name),
        )

    def test_acceptance_gate_requires_stage3_stage4_stage5_pass(self):
        for stage in ("stage3", "stage4", "stage5"):
            results = accepted_results()
            results[stage]["status"] = "FAIL"
            self.assertEqual("BLOCKED", delivery.acceptance_gate(results["stage3"], results["stage4"], results["stage5"])["status"])

    def test_blocked_acceptance_produces_no_archive(self):
        results = accepted_results()
        results["stage4"]["status"] = "BLOCKED"
        result = self.run_delivery(results)
        self.assertEqual("BLOCKED", result["status"])
        self.assertFalse(list((self.base / "output").glob("*.zip")))

    def test_repair_must_pass_when_present(self):
        results = accepted_results(stage6=True)
        results["stage6"]["status"] = "FAIL"
        self.assertEqual("BLOCKED", self.run_delivery(results)["status"])

    def test_exact_source_packages_and_restores_with_matching_identity(self):
        result = self.run_delivery()
        self.assertEqual("PASS", result["status"])
        self.assertEqual(result["acceptedSourceHash"], result["packagedSourceHash"])
        self.assertEqual(result["acceptedSourceHash"], result["restoredSourceHash"])

    def test_post_acceptance_mutation_is_rejected(self):
        accepted_hash = delivery.functional_source_hash(self.customer)
        (self.customer / "backend" / "app.py").write_text("print('changed')\n", encoding="utf-8")
        result = self.run_delivery(accepted_hash=accepted_hash)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("BOUNDARY", result["failureOwner"])

    def test_final_post_repair_hash_is_eligible(self):
        result = self.run_delivery(accepted_results(stage6=True))
        self.assertEqual("PASS", result["status"])

    def test_framework_and_acceptance_evidence_are_excluded(self):
        (self.customer / "requirement-workflow").mkdir()
        (self.customer / "requirement-workflow" / "framework.py").write_text("internal\n")
        (self.customer / "browser-acceptance").mkdir()
        (self.customer / "browser-acceptance" / "adapter.js").write_text("internal\n")
        result = self.run_delivery()
        with zipfile.ZipFile(result["evidenceRefs"]["archive"]) as archive:
            names = archive.namelist()
        self.assertFalse(any("requirement-workflow" in name or "browser-acceptance" in name for name in names))

    def test_repair_evidence_and_build_caches_are_excluded(self):
        for relative in ("repair-evidence/prompt.md", "backend/target/app.jar", "frontend/node_modules/x.js", "backend/__pycache__/x.pyc"):
            path = self.customer / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("internal\n")
        result = self.run_delivery()
        with zipfile.ZipFile(result["evidenceRefs"]["archive"]) as archive:
            names = archive.namelist()
        self.assertFalse(any(delivery.is_excluded(name) for name in names))

    def test_realistic_secret_fails_closed(self):
        (self.customer / "backend" / "settings.py").write_text("API_KEY='sk-abcdefghijklmnopqrstuvwxyz123456'\n")
        result = self.run_delivery()
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("FAIL", result["secretScanStatus"])

    def test_safe_env_example_is_allowed(self):
        (self.customer / ".env.example").write_text("API_KEY=your-api-key\nPASSWORD=change-me\n")
        self.assertEqual("PASS", self.run_delivery()["status"])

    def test_dynamic_credentials_and_empty_config_do_not_block_delivery(self):
        (self.customer / "backend" / "Auth.java").write_text('String password = request.get("password");\n')
        (self.customer / "backend" / "application.properties").write_text("db.password=\napplication.mode=create-drop\n")
        result = self.run_delivery()
        self.assertEqual("PASS", result["status"])
        self.assertEqual([], result["secretFindings"])
        self.assertEqual(result["acceptedSourceHash"], result["restoredSourceHash"])

    def test_real_env_file_is_excluded(self):
        (self.customer / ".env").write_text("TOKEN=not-packaged\n")
        result = self.run_delivery()
        with zipfile.ZipFile(result["evidenceRefs"]["archive"]) as archive:
            self.assertNotIn(".env", archive.namelist())

    def test_local_developer_path_fails(self):
        (self.customer / "config.yml").write_text("root: /Users/liuchenghan/original\n")
        result = self.run_delivery()
        self.assertEqual("FAIL", result["pathPortabilityStatus"])

    def test_readme_requires_setup_start_access_and_stop(self):
        (self.customer / "README.md").write_text("# Demo\n", encoding="utf-8")
        result = self.run_delivery()
        self.assertEqual("FAIL", result["readmeValidation"]["status"])

    def test_deterministic_archive_hash(self):
        one = delivery.build_deterministic_zip(self.customer, self.base / "one.zip")
        two = delivery.build_deterministic_zip(self.customer, self.base / "two.zip")
        self.assertEqual(delivery.sha256_file(one), delivery.sha256_file(two))

    def test_archive_hash_and_size_are_recorded(self):
        result = self.run_delivery()
        archive = Path(result["evidenceRefs"]["archive"])
        self.assertEqual(delivery.sha256_file(archive), result["archiveHash"])
        self.assertEqual(archive.stat().st_size, result["archiveSize"])

    def test_archive_traversal_is_rejected(self):
        archive = self.base / "unsafe.zip"
        with zipfile.ZipFile(archive, "w") as output:
            output.writestr("../escape.txt", "bad")
        with self.assertRaises(delivery.DeliveryBoundaryError):
            delivery.safe_extract(archive, self.base / "extract")

    def test_archive_symlink_is_rejected(self):
        archive = self.base / "symlink.zip"
        with zipfile.ZipFile(archive, "w") as output:
            info = zipfile.ZipInfo("link")
            info.external_attr = (0o120777 << 16)
            output.writestr(info, "outside")
        with self.assertRaises(delivery.DeliveryBoundaryError):
            delivery.validate_archive_entries(archive)

    def test_customer_workspace_symlink_is_rejected(self):
        (self.customer / "outside-link").symlink_to(self.base)
        with self.assertRaises(delivery.DeliveryBoundaryError):
            delivery.functional_source_hash(self.customer)

    def test_restore_occurs_outside_original_workspace(self):
        result = self.run_delivery()
        restored = Path(result["evidenceRefs"]["restoredWorkspace"])
        self.assertNotEqual(self.customer, restored)
        self.assertNotIn(self.customer, restored.parents)

    def test_manifest_tampering_is_detected(self):
        result = self.run_delivery()
        manifest = json.loads(Path(result["evidenceRefs"]["manifest"]).read_text())
        manifest["acceptedSourceHash"] = "0" * 64
        checked = delivery.validate_delivery_manifest(manifest, result["evidenceRefs"]["archive"], result["restoredSourceHash"])
        self.assertEqual("FAIL", checked["status"])

    def test_missing_runtime_file_fails_restored_verification(self):
        def verifier(restored, run_id, runtime):
            return {"backendBuild": {"status": "PASS"}, "frontendBuild": passing_frontend(), "runtime": {"status": "FAIL", "backendReachable": False, "frontendReachable": False}}
        result = self.run_delivery(verifier=verifier)
        self.assertEqual("FAIL", result["status"])

    def test_repair_result_or_verifier_claim_alone_does_not_grant_pass(self):
        def verifier(restored, run_id, runtime):
            return {"backendBuild": {"status": "PASS"}, "frontendBuild": passing_frontend(), "runtime": {"status": "PASS", "backendReachable": False, "frontendReachable": True}}
        self.assertEqual("FAIL", self.run_delivery(verifier=verifier)["status"])

    def test_environment_block_is_owned_by_environment(self):
        def verifier(restored, run_id, runtime):
            return {"backendBuild": {"status": "PASS"}, "frontendBuild": passing_frontend(), "runtime": {"status": "BLOCKED", "backendReachable": False, "frontendReachable": False}}
        result = self.run_delivery(verifier=verifier)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual("ENVIRONMENT", result["failureOwner"])

    def test_python_maven_and_node_build_systems_are_detected_generically(self):
        fixtures = {
            "python": ("requirements.txt", ""),
            "maven": ("pom.xml", "<project/>"),
            "node": ("package.json", "{}"),
        }
        expected = {"python": "PYTHON", "maven": "MAVEN", "node": "NPM"}
        for name, (filename, content) in fixtures.items():
            with self.subTest(name=name):
                with tempfile.TemporaryDirectory() as temp:
                    backend = Path(temp)
                    (backend / filename).write_text(content)
                    detected = delivery.detect_backend_kind(backend)
                    value = detected["backendKind"] if name == "python" else detected["detectedBuildSystem"]
                    self.assertEqual(expected[name], value)

    def test_isolated_python_backend_build_executes(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            backend = workspace / "backend"
            backend.mkdir()
            (backend / "requirements.txt").write_text("", encoding="utf-8")
            (backend / "app.py").write_text("print('python build')\n", encoding="utf-8")
            result = delivery.verify_backend_build(workspace, timeout_seconds=120)
            self.assertEqual("PASS", result["status"], result)

    def test_isolated_maven_backend_build_executes(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            backend = workspace / "backend"
            backend.mkdir()
            (backend / "pom.xml").write_text(
                "<project xmlns=\"http://maven.apache.org/POM/4.0.0\"><modelVersion>4.0.0</modelVersion>"
                "<groupId>fixture</groupId><artifactId>delivery</artifactId><version>1</version></project>\n",
                encoding="utf-8",
            )
            self.assertEqual("PASS", delivery.verify_backend_build(workspace, timeout_seconds=120)["status"])

    def test_isolated_node_backend_build_executes(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            backend = workspace / "backend"
            backend.mkdir()
            (backend / "package.json").write_text(
                '{"scripts":{"test":"node -e \\\"process.exit(0)\\\" --"}}\n', encoding="utf-8",
            )
            (backend / "server.js").write_text("const value = 1;\n", encoding="utf-8")
            result = delivery.verify_backend_build(workspace, timeout_seconds=120)
            self.assertEqual("PASS", result["status"])
            self.assertEqual("PASS", result["dependencyInstallStatus"])
            self.assertEqual("PASS", result["syntaxValidationStatus"])

    def test_isolated_frontend_build_executes(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            frontend = workspace / "frontend"
            frontend.mkdir()
            (frontend / "package.json").write_text(
                '{"scripts":{"build":"node -e \\\"process.exit(0)\\\""}}\n', encoding="utf-8",
            )
            self.assertEqual("PASS", delivery.verify_frontend_build(workspace)["status"])

    def test_restore_verifier_receives_restored_workspace_only(self):
        seen = {}
        def verifier(restored, run_id, runtime):
            seen["restored"] = Path(restored)
            return passing_verifier(restored, run_id, runtime)
        self.run_delivery(verifier=verifier)
        self.assertNotEqual(self.customer, seen["restored"])

    def test_archive_does_not_require_git(self):
        (self.customer / ".git").mkdir()
        (self.customer / ".git" / "config").write_text("private\n")
        result = self.run_delivery()
        with zipfile.ZipFile(result["evidenceRefs"]["archive"]) as archive:
            self.assertFalse(any(name.startswith(".git/") for name in archive.namelist()))

    @unittest.skipUnless(os.environ.get("RUN_STAGE7_LIVE_SMOKE") == "1", "bounded live delivery smoke is opt-in")
    def test_live_fresh_restore_runtime_and_reachability(self):
        def free_port():
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                return sock.getsockname()[1]

        backend_port = free_port()
        frontend_port = free_port()
        (self.customer / "backend" / "requirements.txt").write_text("", encoding="utf-8")
        (self.customer / "backend" / "Dockerfile").write_text(
            "FROM python:3.12-alpine\nWORKDIR /app\nCOPY . .\nCMD [\"python\",\"-m\",\"http.server\",\"8000\"]\n",
            encoding="utf-8",
        )
        (self.customer / "frontend" / "index.html").write_text("<!doctype html><title>Portable demo</title>\n", encoding="utf-8")
        (self.customer / "frontend" / "Dockerfile").write_text(
            "FROM python:3.12-alpine\nWORKDIR /app\nCOPY . .\nCMD [\"python\",\"-m\",\"http.server\",\"8080\"]\n",
            encoding="utf-8",
        )
        (self.customer / "docker-compose.yml").write_text(
            "services:\n"
            "  backend:\n    build: ./backend\n    ports:\n      - \"%s:8000\"\n"
            "  frontend:\n    build: ./frontend\n    ports:\n      - \"%s:8080\"\n" % (backend_port, frontend_port),
            encoding="utf-8",
        )
        result = delivery.create_portable_delivery(
            self.customer, delivery.functional_source_hash(self.customer), accepted_results(),
            self.base / "live-output", self.base / "live-restores",
            {"backendUrl": "http://127.0.0.1:%s/" % backend_port, "frontendUrl": "http://127.0.0.1:%s/" % frontend_port},
            run_id="live-fixture",
            customer_root=Path(self.customer_tmp.name),
        )
        self.assertEqual("PASS", result["status"])
        self.assertTrue(result["backendReachable"])
        self.assertTrue(result["frontendReachable"])


if __name__ == "__main__":
    unittest.main()
