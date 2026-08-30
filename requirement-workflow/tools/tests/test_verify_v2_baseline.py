import hashlib
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "requirement-workflow/tools/verify_v2_baseline.py"
spec = importlib.util.spec_from_file_location("verify_v2_baseline", str(MODULE_PATH))
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class VerifyV2BaselineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.framework_file = self.tmp / "requirement-workflow/tools/example.py"
        self.framework_file.parent.mkdir(parents=True)
        self.framework_file.write_text("print('ok')\n", encoding="utf-8")
        self.manifest = self.tmp / "manifest.json"
        self.write_manifest()

    def tearDown(self):
        shutil.rmtree(str(self.tmp))

    def write_manifest(self):
        self.manifest.write_text(
            json.dumps(
                {
                    "baselineId": "canonical-workflow-v2-generalization-baseline",
                    "files": [
                        {
                            "path": "requirement-workflow/tools/example.py",
                            "sha256": digest(self.framework_file),
                            "component": "test",
                            "baselineVersion": "canonical-workflow-v2-generalization-baseline",
                        }
                    ],
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    def test_unchanged_tree_matches(self):
        result = baseline.compare_baseline(self.tmp, self.manifest)
        self.assertEqual("MATCH", result["status"])

    def test_changed_executable_file_diverges(self):
        self.framework_file.write_text("print('changed')\n", encoding="utf-8")
        result = baseline.compare_baseline(self.tmp, self.manifest)
        self.assertEqual("DIVERGED", result["status"])
        self.assertEqual(["requirement-workflow/tools/example.py"], [row["path"] for row in result["changedFiles"]])

    def test_new_executable_framework_file_diverges(self):
        new_file = self.tmp / "requirement-workflow/tools/new_tool.py"
        new_file.write_text("print('new')\n", encoding="utf-8")
        result = baseline.compare_baseline(self.tmp, self.manifest)
        self.assertEqual("DIVERGED", result["status"])
        self.assertIn("requirement-workflow/tools/new_tool.py", result["newExecutableFiles"])

    def test_run_artifact_addition_is_ignored(self):
        run_file = self.tmp / "requirement-workflow/runs/example/generated.py"
        run_file.parent.mkdir(parents=True)
        run_file.write_text("print('artifact')\n", encoding="utf-8")
        result = baseline.compare_baseline(self.tmp, self.manifest)
        self.assertEqual("MATCH", result["status"])
