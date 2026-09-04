import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
BOUNDARY_PATH = ROOT / "requirement-workflow" / "blackbox" / "generation" / "provider" / "boundary.py"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


boundary = load_module("codex_confinement_boundary", BOUNDARY_PATH)


class CodexConfinementTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.customer_root = self.base / "canonical-workflow-blackbox-customers"
        self.workspace = self.customer_root / "run-r3" / "customer"
        self.workspace.mkdir(parents=True)
        self.framework = self.base / "canonical-business-template-blackbox"
        self.framework.mkdir()
        self.result = self.workspace / "generation-result.json"
        self.command = boundary.confined_codex_command(self.workspace)

    def tearDown(self):
        self.tmp.cleanup()

    def validate(self, **overrides):
        values = {
            "command": self.command,
            "process_cwd": self.workspace,
            "customer_workspace": self.workspace,
            "customer_root": self.customer_root,
            "result_path": self.result,
            "framework_root": self.framework,
        }
        values.update(overrides)
        return boundary.validate_codex_confinement(**values)

    def test_normal_generation_is_confined_to_one_exact_workspace(self):
        result = self.validate()
        self.assertEqual("PASS", result["status"])
        self.assertEqual("workspace-write", result["sandbox"])
        self.assertEqual([str(self.workspace.resolve())], result["writableRoots"])
        self.assertNotIn("--add-dir", self.command)
        self.assertNotIn("danger-full-access", self.command)

    def test_relative_and_in_root_absolute_targets_are_allowed(self):
        for target in [self.workspace / "backend" / "app.py", self.workspace / "frontend" / "src" / "App.tsx"]:
            self.assertEqual(target.resolve(), boundary.assert_under(target, self.workspace, "write target"))

    def test_traversal_and_out_of_root_absolute_targets_are_rejected(self):
        targets = [
            self.workspace / ".." / "escaped.txt",
            self.customer_root / "plausible-r2-sibling" / "customer" / "escaped.txt",
            self.framework / "escaped.txt",
            self.base / "requirement-workflow" / "runs" / "escaped.txt",
            Path("/Users/liuchenghan/Developer/escaped.txt"),
            Path("/Users/liuchenghan/Desktop/escaped.txt"),
        ]
        for target in targets:
            with self.subTest(target=target), self.assertRaises(boundary.BoundaryError):
                boundary.assert_under(target, self.workspace, "write target")

    def test_wrong_cwd_and_wrong_cli_workspace_fail_closed(self):
        with self.assertRaises(boundary.BoundaryError):
            self.validate(process_cwd=self.customer_root)
        wrong = list(self.command)
        wrong[wrong.index("--cd") + 1] = str(self.customer_root)
        with self.assertRaises(boundary.BoundaryError):
            self.validate(command=wrong)

    def test_unrestricted_sandbox_and_additional_writable_root_fail_closed(self):
        danger = ["danger-full-access" if item == "workspace-write" else item for item in self.command]
        with self.assertRaises(boundary.BoundaryError):
            self.validate(command=danger)
        with self.assertRaises(boundary.BoundaryError):
            self.validate(command=self.command[:-1] + ["--add-dir", str(self.framework), "-"])

    def test_canonical_result_must_remain_inside_workspace(self):
        self.assertEqual(self.result.resolve(), boundary.canonical_result_path_for_workspace(self.workspace, self.customer_root))
        with self.assertRaises(boundary.BoundaryError):
            self.validate(result_path=self.customer_root / "generation-result.json")

    def test_symlink_escape_fails_before_codex_invocation(self):
        outside = self.base / "outside"
        outside.mkdir()
        (self.workspace / "escape").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(boundary.BoundaryError):
            self.validate()

    def test_framework_cannot_be_nested_in_writable_workspace(self):
        nested_framework = self.workspace / "framework"
        nested_framework.mkdir()
        with self.assertRaises(boundary.BoundaryError):
            self.validate(framework_root=nested_framework)


if __name__ == "__main__":
    unittest.main()
