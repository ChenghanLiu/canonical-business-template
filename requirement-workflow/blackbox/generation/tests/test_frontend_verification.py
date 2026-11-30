import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "requirement-workflow/blackbox"))
from generation.provider import boundary
from delivery import portable_delivery as delivery


class FrontendVerificationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.customer = self.root / "customer"
        self.customer.mkdir()
        self.frontend = self.customer / "frontend"

    def static(self):
        self.frontend.mkdir()
        (self.frontend / "home.htm").write_text('<link rel="stylesheet" href="theme.css"><h1>Fixture</h1>')
        (self.frontend / "theme.css").write_text('body { color: black; background: white; }')

    def npm(self, script="node -e 'process.exit(0)'"):
        self.frontend.mkdir()
        (self.frontend / "package.json").write_text(json.dumps({"private": True, "scripts": {"build": script}}))

    def test_missing_required_frontend_has_distinct_absence_and_fails(self):
        result = boundary.verify_frontend_build(self.customer)
        self.assertFalse(result["frontendExists"])
        self.assertEqual("NOT_PRESENT", result["buildStatus"])
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(boundary.frontend_verification_passed(result))
        self.assertEqual("CUSTOMER_CODE", boundary.stage2_findings({"frontendBuild": result}, self.root / "result.json")[0]["failureOwner"])

    def test_explicitly_optional_absence_never_passes_required_gate(self):
        result = boundary.verify_frontend_build(self.customer, required=False)
        self.assertEqual("NOT_PRESENT", result["status"])
        self.assertTrue(boundary.frontend_verification_passed(result, required=False))
        self.assertFalse(boundary.frontend_verification_passed(result))

    def test_static_artifacts_are_recognized_without_build_tooling(self):
        self.static()
        with patch.object(boundary, "run_command", side_effect=AssertionError("Static artifacts need no build command")):
            result = boundary.verify_frontend_build(self.customer)
        self.assertTrue(result["frontendExists"])
        self.assertFalse(result["buildStepApplicable"])
        self.assertEqual("STATIC", result["frontendKind"])
        self.assertEqual("NOT_APPLICABLE", result["buildStatus"])
        self.assertTrue(boundary.frontend_verification_passed(result))
        self.assertFalse((self.frontend / "package.json").exists())
        self.assertEqual([], result["commands"])
        self.assertEqual([], boundary.stage2_findings({"frontendBuild": result}, self.root / "result.json"))

    def test_static_evidence_is_content_addressed_not_behavioral_pass(self):
        self.static()
        first = boundary.verify_frontend_build(self.customer)
        (self.frontend / "theme.css").write_text('body { color: red; }')
        second = boundary.verify_frontend_build(self.customer)
        self.assertNotEqual(first["staticAssets"], second["staticAssets"])
        self.assertNotIn("runtime", second)
        self.assertNotIn("browserAcceptance", second)

    def test_unknown_directory_is_not_static(self):
        self.frontend.mkdir()
        (self.frontend / "notes.txt").write_text("Not an application")
        result = boundary.verify_frontend_build(self.customer)
        self.assertTrue(result["frontendExists"])
        self.assertEqual("UNSUPPORTED_BUILD_SYSTEM", result["status"])
        self.assertIsNone(result["buildStepApplicable"])
        self.assertFalse(boundary.frontend_verification_passed(result))
        self.assertEqual("FRAMEWORK", boundary.stage2_findings({"frontendBuild": result}, self.root / "result.json")[0]["failureOwner"])

    def test_html_filename_alone_does_not_pass(self):
        self.frontend.mkdir()
        (self.frontend / "index.html").write_text("placeholder")
        self.assertEqual("UNSUPPORTED_BUILD_SYSTEM", boundary.verify_frontend_build(self.customer)["status"])

    def test_empty_artifact_fails(self):
        self.static()
        (self.frontend / "theme.css").write_text("  ")
        self.assertEqual("FAIL", boundary.verify_frontend_build(self.customer)["status"])

    def test_unbuilt_source_is_not_treated_as_static(self):
        self.static()
        (self.frontend / "app.tsx").write_text("export default () => <main/>;")
        self.assertEqual("UNSUPPORTED_BUILD_SYSTEM", boundary.verify_frontend_build(self.customer)["status"])

    def test_artifact_symlink_is_rejected(self):
        self.static()
        (self.frontend / "outside.js").symlink_to(self.root / "outside.js")
        self.assertEqual("FAIL", boundary.verify_frontend_build(self.customer)["status"])

    def test_non_directory_frontend_is_not_absent(self):
        self.frontend.write_text("invalid")
        result = boundary.verify_frontend_build(self.customer)
        self.assertTrue(result["frontendExists"])
        self.assertEqual("FAIL", result["status"])

    def test_read_failure_is_environment_owned(self):
        self.static()
        with patch.object(Path, "read_bytes", side_effect=PermissionError("unreadable")):
            result = boundary.verify_frontend_build(self.customer)
        self.assertEqual("ENVIRONMENT_BLOCKED", result["status"])
        self.assertEqual("ENVIRONMENT", boundary.stage2_findings({"frontendBuild": result}, self.root / "result.json")[0]["failureOwner"])

    def test_npm_install_and_build_commands_are_preserved(self):
        self.npm()
        with patch.object(boundary, "run_command", return_value={"status": "PASS", "exitCode": 0}) as runner:
            result = boundary.verify_frontend_build(self.customer)
        self.assertEqual([["npm", "install"], ["npm", "run", "build"]], [call[0][0] for call in runner.call_args_list])
        self.assertTrue(result["buildStepApplicable"])
        self.assertTrue(boundary.frontend_verification_passed(result))

    def test_environment_asset_gate_allows_only_explicit_local_vite_build(self):
        self.npm("node ../scripts/verify-assets.mjs && vite build")
        assets = {"status": "DEGRADED", "failureOwner": "ENVIRONMENT", "executionSafe": True,
                  "blockedChecks": ["frontendBuild"], "unavailableAssets": [{"required": True}]}
        with patch.object(boundary, "run_command", return_value={"status": "PASS", "exitCode": 0}) as runner:
            result = boundary.verify_frontend_build(self.customer, assets=assets)
        self.assertEqual("ASSET_INDEPENDENT_CODE_BUILD", result["buildMode"])
        self.assertEqual([["npm", "install"], ["./node_modules/.bin/vite", "build"],
                          ], [call[0][0] for call in runner.call_args_list])
        self.assertTrue(boundary.frontend_verification_passed(result))

    def test_environment_asset_gate_does_not_bypass_arbitrary_build_command(self):
        self.npm("node ../scripts/verify-assets.mjs && node build.js")
        assets = {"status": "DEGRADED", "failureOwner": "ENVIRONMENT", "executionSafe": True,
                  "blockedChecks": ["frontendBuild"]}
        with patch.object(boundary, "run_command", return_value={"status": "PASS", "exitCode": 0}) as runner:
            result = boundary.verify_frontend_build(self.customer, assets=assets)
        self.assertNotIn("buildMode", result)
        self.assertEqual([["npm", "install"], ["npm", "run", "build"]],
                         [call[0][0] for call in runner.call_args_list])

    def test_required_pending_asset_without_acquisition_plan_still_allows_code_build(self):
        self.npm("node ../scripts/verify-assets.mjs && vite build")
        assets = {"status": "DEGRADED", "failureOwner": "ENVIRONMENT", "executionSafe": True,
                  "unavailableAssets": [{"localPath": "frontend/public/demo-assets/rice.jpg", "required": True}]}
        with patch.object(boundary, "run_command", return_value={"status": "PASS", "exitCode": 0}) as runner:
            result = boundary.verify_frontend_build(self.customer, assets=assets)
        self.assertEqual("ASSET_INDEPENDENT_CODE_BUILD", result["buildMode"])
        self.assertTrue(boundary.frontend_verification_passed(result))
        self.assertEqual(["./node_modules/.bin/vite", "build"], runner.call_args_list[-1].args[0])

    def test_npm_missing_build_does_not_fall_back_to_static(self):
        self.static()
        (self.frontend / "package.json").write_text('{"scripts":{}}')
        result = boundary.verify_frontend_build(self.customer)
        self.assertEqual("NPM", result["frontendKind"])
        self.assertEqual("FAIL", result["buildStatus"])

    def test_malformed_npm_metadata_fails(self):
        self.npm()
        (self.frontend / "package.json").write_text("{")
        self.assertEqual("FAIL", boundary.verify_frontend_build(self.customer)["status"])

    def test_npm_timeout_remains_environment_owned(self):
        self.npm()
        with patch.object(boundary, "run_command", return_value={"status": "TIMEOUT"}):
            result = boundary.verify_frontend_build(self.customer)
        self.assertFalse(boundary.frontend_verification_passed(result))
        self.assertEqual("ENVIRONMENT", boundary.stage2_findings({"frontendBuild": result}, self.root / "result.json")[0]["failureOwner"])

    def test_missing_npm_tool_is_environment_blocked(self):
        self.npm()
        with patch.object(boundary, "run_command", side_effect=FileNotFoundError("npm unavailable")):
            result = boundary.verify_frontend_build(self.customer)
        self.assertEqual("ENVIRONMENT_BLOCKED", result["status"])

    def test_incomplete_or_unknown_pass_claim_fails_closed(self):
        self.assertFalse(boundary.frontend_verification_passed({"status": "PASS"}))
        self.static()
        result = boundary.verify_frontend_build(self.customer)
        result["frontendKind"] = "UNKNOWN"
        self.assertFalse(boundary.frontend_verification_passed(result))
        with self.assertRaises(boundary.FindingContractError):
            boundary.stage2_findings({"frontendBuild": result}, self.root / "result.json")

    def test_real_vite_build_pass(self):
        self.vite_case(False)

    def test_real_vite_build_failure(self):
        self.vite_case(True)

    def vite_case(self, broken):
        vite = ROOT / "frontend/node_modules/vite/bin/vite.js"
        self.assertTrue(vite.is_file(), "Install the framework frontend dependencies before running Vite integration tests.")
        self.npm('node "%s" build' % vite)
        (self.frontend / "index.html").write_text('<script type="module" src="/main.js"></script>')
        (self.frontend / "main.js").write_text("export const = ;" if broken else "document.title = 'Fixture';")
        result = boundary.verify_frontend_build(self.customer)
        self.assertEqual("FAIL" if broken else "PASS", result["buildStatus"])
        self.assertEqual(not broken, boundary.frontend_verification_passed(result))

    def test_delivery_runtime_failure_cannot_be_hidden_by_static_build(self):
        self.static()
        frontend = boundary.verify_frontend_build(self.customer)
        verification = {"backendBuild": {"status": "PASS"}, "frontendBuild": frontend,
                        "runtime": {"status": "FAIL", "backendReachable": True, "frontendReachable": False}}
        self.assertFalse(delivery.verification_passed(verification))
        verification["runtime"].update({"status": "PASS", "frontendReachable": True})
        self.assertTrue(delivery.verification_passed(verification))


if __name__ == "__main__":
    unittest.main()
