import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[3]
ENTRY = ROOT / "run-customer-demo.py"
SHELL_ENTRY = ROOT / "run-customer-demo.sh"


def load_entrypoint():
    spec = importlib.util.spec_from_file_location("customer_entrypoint", ENTRY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CustomerEntrypointRuntimeTests(unittest.TestCase):
    def test_framework_runtime_minimum_is_enforced(self):
        entrypoint = load_entrypoint()
        self.assertEqual(entrypoint.MIN_SUPPORTED_PYTHON, (3, 12))
        with self.assertRaises(SystemExit):
            entrypoint.ensure_supported_python((3, 11))
        entrypoint.ensure_supported_python((3, 12))

    def test_shell_entrypoint_uses_supported_runtime_for_preflight(self):
        requirements = ROOT / "requirement-workflow/runs/coherent-demo-engineering-20260908/lending-requirements.md"
        output = Path("/tmp/blackbox-entrypoint-runtime-regression")
        if output.exists():
            self.skipTest("preflight output path already exists")
        result = subprocess.run(
            [str(SHELL_ENTRY), str(requirements), "--name", "runtime-regression",
             "--output", str(output), "--preflight-only"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PREFLIGHT_PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
