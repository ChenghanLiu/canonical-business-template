import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
import sys
if str(BLACKBOX) not in sys.path:
    sys.path.insert(0, str(BLACKBOX))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


boundary = load_module("stage2_backend_boundary", BLACKBOX / "generation" / "provider" / "boundary.py")


class BackendBuildVerifierTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.original_run_command = boundary.run_command

    def tearDown(self):
        boundary.run_command = self.original_run_command
        self.tmp.cleanup()

    def workspace(self):
        workspace = self.root / "customer"
        (workspace / "backend").mkdir(parents=True)
        return workspace

    def test_requirements_txt_python_backend_is_detected_and_verified(self):
        workspace = self.workspace()
        backend = workspace / "backend"
        (backend / "requirements.txt").write_text("", encoding="utf-8")
        (backend / "app.py").write_text("print('ok')\n", encoding="utf-8")
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("PASS", result["status"])
        self.assertEqual("PYTHON", result["backendKind"])
        self.assertEqual("PYTHON_METADATA", result["detectedBuildSystem"])
        self.assertEqual("PASS", result["syntaxValidationStatus"])

    def test_pyproject_python_backend_is_detected(self):
        workspace = self.workspace()
        backend = workspace / "backend"
        (backend / "pyproject.toml").write_text("[project]\nname='sample'\nversion='0.1.0'\n", encoding="utf-8")
        (backend / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("PASS", result["status"])
        self.assertEqual("PYTHON", result["backendKind"])

    def test_python_syntax_failure_fails(self):
        workspace = self.workspace()
        backend = workspace / "backend"
        (backend / "requirements.txt").write_text("", encoding="utf-8")
        (backend / "app.py").write_text("def broken(:\n", encoding="utf-8")
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("FAIL", result["syntaxValidationStatus"])

    def test_python_dependency_failure_fails(self):
        workspace = self.workspace()
        backend = workspace / "backend"
        (backend / "requirements.txt").write_text("definitely-not-a-real-package-xyz==0.0.1\n", encoding="utf-8")
        (backend / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("FAIL", result["dependencyInstallStatus"])

    def test_python_pytest_pass_is_executed_when_declared(self):
        workspace = self.workspace()
        backend = workspace / "backend"
        (backend / "requirements.txt").write_text("pytest\n", encoding="utf-8")
        (backend / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
        (backend / "tests").mkdir()
        (backend / "tests" / "test_app.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")

        commands = []

        def fake_run(cmd, cwd, timeout_seconds=180):
            commands.append(cmd)
            return {"status": "PASS", "exitCode": 0, "stdout": "ok", "stderr": "", "durationSeconds": 0}

        boundary.run_command = fake_run
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("PASS", result["status"])
        self.assertEqual("PASS", result["customerTestStatus"])
        self.assertTrue(any(cmd[-1] == "pytest" for cmd in commands))

    def test_python_pytest_failure_fails(self):
        workspace = self.workspace()
        backend = workspace / "backend"
        (backend / "requirements.txt").write_text("pytest\n", encoding="utf-8")
        (backend / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
        (backend / "tests").mkdir()
        (backend / "tests" / "test_app.py").write_text("def test_bad():\n    assert False\n", encoding="utf-8")
        calls = {"pytest": 0}

        def fake_run(cmd, cwd, timeout_seconds=180):
            if cmd[-1] == "pytest":
                calls["pytest"] += 1
                return {"status": "FAIL", "exitCode": 1, "stdout": "", "stderr": "failed", "durationSeconds": 0}
            return {"status": "PASS", "exitCode": 0, "stdout": "ok", "stderr": "", "durationSeconds": 0}

        boundary.run_command = fake_run
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("FAIL", result["customerTestStatus"])
        self.assertEqual(1, calls["pytest"])

    def test_valid_python_backend_without_tests_can_pass(self):
        workspace = self.workspace()
        backend = workspace / "backend"
        (backend / "requirements.txt").write_text("", encoding="utf-8")
        (backend / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("PASS", result["status"])
        self.assertEqual("NOT_PRESENT", result["customerTestStatus"])

    def test_random_non_backend_directory_is_not_detected_as_backend(self):
        workspace = self.root / "customer"
        workspace.mkdir()
        (workspace / "utility.py").write_text("VALUE = 1\n", encoding="utf-8")
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("NOT_PRESENT", result["status"])

    def test_unknown_backend_build_system_is_explicit(self):
        workspace = self.workspace()
        (workspace / "backend" / "README.md").write_text("custom backend\n", encoding="utf-8")
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("UNSUPPORTED_BUILD_SYSTEM", result["status"])

    def test_maven_backend_regression_uses_clean_package_including_tests(self):
        workspace = self.workspace()
        (workspace / "backend" / "pom.xml").write_text("<project />\n", encoding="utf-8")
        seen = []
        boundary.run_command = lambda cmd, cwd, timeout_seconds=180: seen.append(cmd) or {"status": "PASS", "exitCode": 0, "stdout": "", "stderr": "", "durationSeconds": 0}
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(["mvn", "clean", "package"], seen[0])
        self.assertEqual("MAVEN", result["detectedBuildSystem"])

    def test_node_backend_regression_separates_build_and_tests(self):
        workspace = self.workspace()
        (workspace / "backend" / "package.json").write_text('{"scripts":{"test":"echo ok"}}\n', encoding="utf-8")
        (workspace / "backend" / "server.js").write_text("const value = 1;\n", encoding="utf-8")
        seen = []
        boundary.run_command = lambda cmd, cwd, timeout_seconds=180: seen.append(cmd) or {"status": "PASS", "exitCode": 0, "stdout": "", "stderr": "", "durationSeconds": 0}
        result = boundary.verify_backend_build(workspace)
        self.assertEqual("PASS", result["status"])
        self.assertEqual([["npm", "install", "--no-audit", "--no-fund"], ["node", "--check", "./server.js"]], seen)
        self.assertEqual("NPM", result["detectedBuildSystem"])
        self.assertEqual("PASS", boundary.run_customer_tests(workspace)["status"])
        self.assertEqual(["npm", "test"], seen[-1])


if __name__ == "__main__":
    unittest.main()
