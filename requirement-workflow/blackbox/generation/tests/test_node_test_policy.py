import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


BLACKBOX = Path(__file__).resolve().parents[2]
if str(BLACKBOX) not in sys.path:
    sys.path.insert(0, str(BLACKBOX))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


boundary = load_module("node_policy_boundary", BLACKBOX / "generation/provider/boundary.py")
repair = load_module("node_policy_repair", BLACKBOX / "repair/bounded_repair.py")


class NodeTestPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("node") or not shutil.which("npm"):
            raise RuntimeError("Node policy regressions require real node and npm executables.")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.workspace = self.root / "customer"
        self.backend = self.workspace / "backend"
        self.backend.mkdir(parents=True)

    def package(self, scripts=None, source="const value = 1;\n"):
        scripts = {"start": "node server.js"} if scripts is None else scripts
        (self.backend / "package.json").write_text(json.dumps({"name": "node-policy-fixture", "version": "1.0.0", "scripts": scripts}), encoding="utf-8")
        (self.backend / "server.js").write_text(source, encoding="utf-8")

    def checks(self):
        return {"backendBuild": boundary.verify_backend_build(self.workspace), "customerTests": boundary.run_customer_tests(self.workspace)}

    def route(self, checks):
        path = self.root / "stage2-generation-result.json"
        checks["findingContractVersion"] = boundary.FINDING_CONTRACT_VERSION
        checks["findings"] = boundary.stage2_findings(checks, path)
        path.write_text(json.dumps(checks), encoding="utf-8")
        return repair.route_findings(repair.load_findings(path))

    def test_missing_test_script_builds_with_real_syntax_check_without_npm_test(self):
        self.package()
        with patch.object(boundary, "run_command", wraps=boundary.run_command) as command:
            checks = self.checks()
        self.assertEqual("PASS", checks["backendBuild"]["status"])
        self.assertEqual("PASS", checks["backendBuild"]["dependencyInstallStatus"])
        self.assertEqual("PASS", checks["backendBuild"]["syntaxValidationStatus"])
        self.assertEqual({"status": "NOT_PRESENT", "count": 0}, checks["customerTests"])
        self.assertFalse(any(call[0][0][:2] == ["npm", "test"] for call in command.call_args_list))
        self.assertEqual([], self.route(checks)["repairable"])

    def test_exact_default_placeholder_is_not_executed_or_repairable(self):
        self.package({"test": 'echo "Error: no test specified" && exit 1'})
        with patch.object(boundary, "run_command", wraps=boundary.run_command) as command:
            checks = self.checks()
        self.assertEqual("PASS", checks["backendBuild"]["status"])
        self.assertEqual("NOT_PRESENT", checks["customerTests"]["status"])
        self.assertFalse(any(call[0][0][:2] == ["npm", "test"] for call in command.call_args_list))
        self.assertEqual([], self.route(checks)["repairable"])

    def test_real_declared_passing_test_is_executed_once_without_jest_arguments(self):
        self.package({"test": "node -e \"require('assert').equal(process.argv.length, 1)\""})
        with patch.object(boundary, "run_command", wraps=boundary.run_command) as command:
            checks = self.checks()
        self.assertEqual("PASS", checks["backendBuild"]["status"])
        self.assertEqual("PASS", checks["customerTests"]["status"])
        self.assertEqual(1, checks["customerTests"]["count"])
        tests = [call[0][0] for call in command.call_args_list if call[0][0][:2] == ["npm", "test"]]
        self.assertEqual([["npm", "test"]], tests)

    def test_real_declared_failing_test_preserves_build_pass_and_canonical_handoff(self):
        self.package({"test": "node -e \"process.exit(7)\""})
        checks = self.checks()
        self.assertEqual("PASS", checks["backendBuild"]["status"])
        self.assertEqual("FAIL", checks["customerTests"]["status"])
        self.assertNotEqual(0, checks["customerTests"]["results"][0]["exitCode"])
        route = self.route(checks)
        self.assertEqual("REPAIR_REQUIRED", route["status"])
        self.assertEqual(["stage2:customerTests"], [item["findingId"] for item in route["repairable"]])
        self.assertEqual("CUSTOMER_CODE", route["repairable"][0]["failureOwner"])
        self.assertEqual("STAGE_2_GENERATION", route["repairable"][0]["stage"])

    def test_placeholder_like_real_failing_command_is_not_hidden(self):
        self.package({"test": 'echo "Error: no test specified" && exit 2'})
        result = boundary.run_customer_tests(self.workspace)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual(2, result["results"][0]["exitCode"])

    def test_npm_implicit_test_file_is_not_a_declared_test_script(self):
        self.package()
        (self.backend / "test.js").write_text("process.exit(1);\n", encoding="utf-8")
        with patch.object(boundary, "run_command", side_effect=AssertionError("No test command was declared")):
            self.assertEqual("NOT_PRESENT", boundary.run_customer_tests(self.workspace)["status"])

    def test_dependency_install_failure_without_tests_still_fails(self):
        self.package({"preinstall": "node -e \"process.exit(3)\""})
        checks = self.checks()
        self.assertEqual("FAIL", checks["backendBuild"]["status"])
        self.assertEqual("FAIL", checks["backendBuild"]["dependencyInstallStatus"])
        self.assertEqual("NOT_RUN", checks["backendBuild"]["syntaxValidationStatus"])
        self.assertEqual("NOT_PRESENT", checks["customerTests"]["status"])
        self.assertEqual("stage2:backendBuild", self.route(checks)["repairable"][0]["findingId"])

    def test_declared_build_failure_without_tests_still_fails(self):
        self.package({"build": "node -e \"process.exit(4)\""})
        checks = self.checks()
        self.assertEqual("FAIL", checks["backendBuild"]["status"])
        self.assertEqual("PASS", checks["backendBuild"]["dependencyInstallStatus"])
        self.assertEqual("FAIL", checks["backendBuild"]["buildStatus"])
        self.assertEqual("NOT_PRESENT", checks["customerTests"]["status"])

    def test_declared_build_pass_without_tests_is_verified(self):
        self.package({"build": "node --check server.js"})
        checks = self.checks()
        self.assertEqual("PASS", checks["backendBuild"]["status"])
        self.assertEqual("PASS", checks["backendBuild"]["buildStatus"])
        self.assertEqual("NOT_RUN", checks["backendBuild"]["syntaxValidationStatus"])
        self.assertEqual("NOT_PRESENT", checks["customerTests"]["status"])

    def test_invalid_source_without_build_or_tests_fails_real_node_check(self):
        self.package(source="const broken = ;\n")
        result = boundary.verify_backend_build(self.workspace)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("FAIL", result["syntaxValidationStatus"])

    def test_no_build_or_checkable_source_cannot_silently_pass(self):
        self.package()
        (self.backend / "server.js").unlink()
        result = boundary.verify_backend_build(self.workspace)
        self.assertEqual("UNSUPPORTED_BUILD_SYSTEM", result["status"])

    def test_syntax_checks_nested_esm_and_commonjs_but_not_dependencies(self):
        self.package()
        src = self.backend / "src"
        src.mkdir()
        (src / "module.mjs").write_text("export const value = 1;\n", encoding="utf-8")
        (src / "module.cjs").write_text("module.exports = 1;\n", encoding="utf-8")
        deps = self.backend / "node_modules"
        deps.mkdir()
        (deps / "ignore.js").write_text("const invalid = ;\n", encoding="utf-8")
        real = boundary.run_command

        def command(cmd, cwd, timeout_seconds=180):
            if cmd[:2] == ["npm", "install"]:
                return {"status": "PASS", "exitCode": 0}
            return real(cmd, cwd, timeout_seconds)

        with patch.object(boundary, "run_command", side_effect=command):
            result = boundary.verify_backend_build(self.workspace)
        self.assertEqual("PASS", result["status"])
        targets = [item["command"][-1] for item in result["commands"] if item["name"] == "node-check"]
        self.assertEqual(["./server.js", "./src/module.cjs", "./src/module.mjs"], targets)

    def test_existing_lock_uses_real_npm_ci(self):
        self.package()
        first = boundary.verify_backend_build(self.workspace)
        second = boundary.verify_backend_build(self.workspace)
        self.assertEqual("PASS", first["status"])
        self.assertEqual("PASS", second["status"])
        self.assertEqual("ci", second["commands"][0]["command"][1])

    def test_invalid_lock_does_not_fall_back_to_install(self):
        self.package()
        (self.backend / "package-lock.json").write_text("not json", encoding="utf-8")
        result = boundary.verify_backend_build(self.workspace)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual(1, len(result["commands"]))
        self.assertEqual("ci", result["commands"][0]["command"][1])

    def test_malformed_package_metadata_is_a_failure_not_test_absence(self):
        for package in ["{", "[]", '{"scripts":null}', '{"scripts":[]}']:
            with self.subTest(package=package):
                (self.backend / "package.json").write_text(package, encoding="utf-8")
                with patch.object(boundary, "run_command", side_effect=AssertionError("Invalid metadata must not execute")):
                    self.assertEqual("FAIL", boundary.verify_backend_build(self.workspace)["status"])
                    self.assertEqual("FAIL", boundary.run_customer_tests(self.workspace)["status"])

    def test_invalid_declared_test_is_not_silently_absent(self):
        for value in ["", " ", None, 1, []]:
            with self.subTest(value=value):
                self.package({"test": value})
                with patch.object(boundary, "run_command", side_effect=AssertionError("Invalid command must not execute")):
                    self.assertEqual("FAIL", boundary.run_customer_tests(self.workspace)["status"])

    def test_invalid_declared_build_cannot_use_syntax_fallback(self):
        self.package({"build": ""})
        with patch.object(boundary, "run_command", side_effect=AssertionError("Invalid command must not execute")):
            self.assertEqual("FAIL", boundary.verify_backend_build(self.workspace)["status"])

    def test_absent_backend_tests_do_not_hide_failing_frontend_tests(self):
        self.package()
        frontend = self.workspace / "frontend"
        frontend.mkdir()
        (frontend / "package.json").write_text(json.dumps({"scripts": {"test": "node -e \"process.exit(1)\""}}), encoding="utf-8")
        result = boundary.run_customer_tests(self.workspace)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual(1, result["count"])

    def test_frontend_placeholder_uses_same_absence_policy(self):
        self.package()
        frontend = self.workspace / "frontend"
        frontend.mkdir()
        (frontend / "package.json").write_text(json.dumps({"scripts": {"test": boundary.NPM_NO_TEST_PLACEHOLDER}}), encoding="utf-8")
        with patch.object(boundary, "run_command", side_effect=AssertionError("No tests to run")):
            self.assertEqual("NOT_PRESENT", boundary.run_customer_tests(self.workspace)["status"])

    def test_dependency_timeout_remains_environment_failure(self):
        self.package()
        with patch.object(boundary, "run_command", return_value={"status": "TIMEOUT", "exitCode": None}):
            result = boundary.verify_backend_build(self.workspace, 1)
        self.assertEqual("TIMEOUT", result["status"])
        route = self.route({"backendBuild": result})
        self.assertEqual("BLOCKED", route["status"])
        self.assertEqual("ENVIRONMENT", route["nonRepairable"][0]["failureOwner"])

    def test_missing_build_executable_is_environment_blocked(self):
        self.package()
        with patch.object(boundary, "run_command", side_effect=FileNotFoundError("npm not found")):
            result = boundary.verify_backend_build(self.workspace)
        self.assertEqual("ENVIRONMENT_BLOCKED", result["status"])

    def execute_fixture(self, scripts, runtime_failure=False):
        framework = self.root / "framework"
        framework.mkdir()
        prompt = framework / "prompt.md"
        prompt.write_text("Deterministic verifier fixture; no agent execution.", encoding="utf-8")
        prompt_hash = boundary.file_hash(prompt)
        manifest = framework / "manifest.json"
        manifest.write_text(json.dumps({"hashes": {"compiledGenerationPromptHash": prompt_hash}}), encoding="utf-8")

        class FixtureProvider:
            def run(self, prompt_path, workspace, timeout_seconds):
                frontend = workspace / "frontend"
                frontend.mkdir()
                (frontend / "home.html").write_text('<link rel="stylesheet" href="site.css"><h1>Fixture</h1>')
                (frontend / "site.css").write_text('body { color: black; }')
                backend = workspace / "backend"
                backend.mkdir()
                (backend / "package.json").write_text(json.dumps({"scripts": scripts}), encoding="utf-8")
                (backend / "server.js").write_text("const value = 1;\n", encoding="utf-8")
                if runtime_failure:
                    (workspace / "docker-compose.yml").write_text("services: {}\n", encoding="utf-8")
                result = {"schemaVersion": 1, "status": "GENERATED", "customerWorkspace": str(workspace), "compiledPromptHash": prompt_hash, "backendBuild": "NOT_PRESENT", "frontendBuild": "NOT_PRESENT", "customerTests": {"status": "NOT_PRESENT", "count": 0}, "runtimeStartup": "NOT_RUN", "generatedFilesSummary": ["backend/package.json", "backend/server.js"], "unresolvedGenerationIssues": []}
                (workspace / "generation-result.json").write_text(json.dumps(result), encoding="utf-8")
                return {"status": "PASS", "exitCode": 0, "durationSeconds": 0}

        real = boundary.run_command
        docker_commands = []

        def command(cmd, cwd, timeout_seconds=180):
            if cmd[0] == "docker":
                docker_commands.append(cmd)
                status = "FAIL" if "up" in cmd else "PASS"
                stdout = json.dumps({"services": {layer: {"build": {"context": str(Path(cwd) / layer)}, "ports": [{"target": port}]}
                        for layer, port in [("backend", 8080), ("frontend", 8081)]}}) if "config" in cmd else ""
                return {"status": status, "exitCode": 1 if status == "FAIL" else 0, "stdout": stdout,
                        "stderr": "fixture startup failure" if status == "FAIL" else ""}
            return real(cmd, cwd, timeout_seconds)

        with patch.object(boundary, "run_command", side_effect=command), patch.object(boundary.shutil, "which", return_value="/fixture/docker"), patch.object(boundary.CodexCliProvider, "run", side_effect=AssertionError("Live generation is out of scope")), patch.object(repair.CodexRepairProvider, "repair", side_effect=AssertionError("Repair is out of scope")), patch.object(repair, "default_revalidator", side_effect=AssertionError("Synthetic revalidation is not proof")):
            result = boundary.execute_stage2_generation(framework, prompt, manifest, [], "node-policy-fixture", FixtureProvider(), 10, self.root / "customers")
            path = Path(result["customerWorkspace"]).parent / "stage2-generation-result.json"
            findings = repair.load_findings(path)
            route = repair.route_findings(findings)
            bundle = repair.evidence_bundle(route["repairable"], self.root / "bundle.json")
        self.assertEqual(result["findings"], findings)
        self.assertEqual(findings, bundle["repairableFindings"])
        return result, route, docker_commands

    def test_generic_missing_test_failure_family_passes_stage2_without_findings(self):
        result, route, _ = self.execute_fixture({"start": "node server.js"})
        self.assertEqual("PASS_TO_BLACK_BOX_VALIDATION", result["status"])
        self.assertEqual("PASS", result["backendBuild"]["status"])
        self.assertEqual("NOT_PRESENT", result["customerTests"]["status"])
        self.assertEqual([], route["repairable"])

    def test_real_failing_test_from_executor_routes_to_stage6_without_repair(self):
        result, route, _ = self.execute_fixture({"test": "node -e \"process.exit(9)\""})
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("PASS", result["backendBuild"]["status"])
        self.assertEqual("FAIL", result["customerTests"]["status"])
        self.assertEqual("REPAIR_REQUIRED", route["status"])
        self.assertEqual(["stage2:customerTests"], [item["findingId"] for item in route["repairable"]])
        ref = route["repairable"][0]["evidenceRefs"][0]
        path, pointer = ref.split("#")
        check = json.loads(Path(path).read_text())[pointer.lstrip("/")]
        self.assertEqual(9, check["results"][0]["exitCode"])

    def test_runtime_failure_after_successful_build_without_tests_still_fails(self):
        result, route, docker_commands = self.execute_fixture({"build": "node --check server.js"}, runtime_failure=True)
        self.assertEqual("PASS", result["backendBuild"]["status"])
        self.assertEqual("NOT_PRESENT", result["customerTests"]["status"])
        self.assertEqual("FAIL", result["runtimeStartup"]["status"])
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("PASS", result["runtimeStartup"]["cleanup"]["status"])
        self.assertEqual(["stage2:runtimeStartup"], [item["findingId"] for item in route["repairable"]])
        self.assertEqual(1, sum("up" in cmd for cmd in docker_commands))
        self.assertEqual(1, sum("down" in cmd for cmd in docker_commands))
        self.assertIn("down", docker_commands[-1])


if __name__ == "__main__":
    unittest.main()
