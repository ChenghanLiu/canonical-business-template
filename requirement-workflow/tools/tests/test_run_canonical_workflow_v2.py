import importlib.util
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock


ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "requirement-workflow/tools/run_canonical_workflow_v2.py"
spec = importlib.util.spec_from_file_location("run_canonical_workflow_v2", str(MODULE_PATH))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class RunCanonicalWorkflowV2Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.req = self.tmp / "requirements.md"
        self.req.write_text("# Requirements\n", encoding="utf-8")
        self.framework = self.tmp / "framework"
        (self.framework / "requirement-workflow/tools").mkdir(parents=True)
        (self.framework / "requirement-workflow/orchestrator").mkdir(parents=True)
        (self.framework / "requirement-workflow/runs").mkdir(parents=True)
        (self.framework / "requirement-workflow/baselines/v2-generalization").mkdir(parents=True)
        (self.framework / "requirement-workflow/baselines/v2-generalization/framework-hashes.json").write_text('{"files":[]}\n', encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(str(self.tmp))

    def args(self, **overrides):
        values = {
            "requirements": str(self.req),
            "name": "Demo System",
            "output": None,
            "customer_output": None,
            "workspace": str(self.tmp / "workspace"),
            "delivery_output": None,
            "run_id": "normal-v2-demo",
            "run_dir": None,
            "framework_root": str(self.framework),
            "backend_url": "http://localhost:8080",
            "frontend_url": "http://localhost:5173",
            "base_url": None,
            "max_repair_rounds": 2,
            "phase_timeout_seconds": 1800,
            "skip_runtime_probes": True,
            "skip_delivery_docker": True,
            "resume": False,
            "allow_baseline_drift": False,
            "python": "python3",
            "print_command": False,
        }
        values.update(overrides)
        return SimpleNamespace(**values)

    def request(self, **overrides):
        return runner.resolve_request(self.args(**overrides))

    def test_minimal_cli_arguments_supported(self):
        parsed = runner.parse_args(["--requirements", str(self.req), "--name", "我的管理系统"])
        self.assertEqual("我的管理系统", parsed.name)
        self.assertEqual(2, parsed.max_repair_rounds)

    def test_baseline_mismatch_blocks_before_pipeline(self):
        args = self.args()
        req = runner.resolve_request(args)
        baseline = {"status": "DIVERGED", "changedFiles": [{"path": "a.py"}]}
        problems = runner.preflight(req, args, baseline)
        self.assertEqual("BASELINE_DRIFT_DETECTED", problems[-1]["code"])

    def test_missing_requirements_blocks_preflight(self):
        args = self.args(requirements=str(self.tmp / "missing.md"))
        req = runner.resolve_request(args)
        problems = runner.preflight(req, args, {"status": "MATCH"})
        self.assertEqual("MISSING_REQUIREMENTS", problems[0]["code"])

    def test_existing_output_is_not_silently_overwritten(self):
        output = self.tmp / "existing-customer"
        output.mkdir()
        (output / "owned.txt").write_text("user work", encoding="utf-8")
        args = self.args(name=None, output=str(output))
        req = runner.resolve_request(args)
        problems = runner.preflight(req, args, {"status": "MATCH"})
        self.assertEqual("TARGET_EXISTS", problems[0]["code"])

    def test_complete_run_result_is_written(self):
        args = self.args()
        req = runner.resolve_request(args)
        archive = req["deliveryTarget"] / "delivery.tar.gz"
        archive.parent.mkdir(parents=True)
        archive.write_text("fake", encoding="utf-8")
        orchestrator = {
            "workflowStatus": "COMPLETE",
            "phaseStatuses": {"P1": "PASS", "P2": "PASS", "P3": "PASS", "P4": "PASS", "P5-round-0": "PASS", "P6-round-0": "PASS", "P8": "PASS"},
            "repairRoundsExecuted": 0,
            "deliveryArchive": str(archive),
            "reason": "done",
        }
        result = runner.make_result(req, args, runner.top_status(orchestrator, 0), {"status": "MATCH"}, orchestrator=orchestrator)
        runner.write_summary(req, result)
        written = json.loads((req["summaryDir"] / "result.json").read_text(encoding="utf-8"))
        self.assertEqual("COMPLETE", written["status"])
        self.assertTrue(written["archiveCreated"])

    def test_truthful_block_result_maps_owner(self):
        args = self.args()
        req = runner.resolve_request(args)
        orchestrator = {"workflowStatus": "REPAIR_REQUIRED", "phaseStatuses": {"P6-round-0": "REPAIR_REQUIRED"}, "reason": "P6 required browser contexts failed."}
        result = runner.make_result(req, args, runner.top_status(orchestrator, 1), {"status": "MATCH"}, orchestrator=orchestrator, exit_code=1)
        self.assertEqual("TRUTHFULLY_BLOCKED", result["status"])
        self.assertEqual("P6", result["firstBlockingOwner"])

    def test_repair_round_result_records_count(self):
        args = self.args()
        req = runner.resolve_request(args)
        orchestrator = {"workflowStatus": "COMPLETE", "phaseStatuses": {"P6-round-0": "REPAIR_REQUIRED", "P7-round-1": "PASS", "P6-round-1": "PASS"}, "repairRoundsExecuted": 1}
        result = runner.make_result(req, args, runner.top_status(orchestrator, 0), {"status": "MATCH"}, orchestrator=orchestrator)
        self.assertEqual(1, result["repairRounds"])

    def test_repair_budget_bounds(self):
        with self.assertRaises(ValueError):
            self.request(max_repair_rounds=3)

    def test_p8_failure_does_not_report_archive(self):
        args = self.args()
        req = runner.resolve_request(args)
        orchestrator = {"workflowStatus": "FAILED", "phaseStatuses": {"P8": "FAIL"}, "p8Status": "FAIL", "deliveryArchive": str(self.tmp / "missing.tar.gz")}
        result = runner.make_result(req, args, runner.top_status(orchestrator, 1), {"status": "MATCH"}, orchestrator=orchestrator)
        self.assertEqual("FAILED", result["status"])
        self.assertFalse(result["archiveCreated"])
        self.assertEqual("", result["archivePath"])

    def test_chinese_project_name_preserves_display_and_creates_safe_slug(self):
        req = self.request(name="我的管理系统")
        self.assertEqual("我的管理系统", req["displayName"])
        self.assertTrue(req["slug"])
        self.assertNotIn("/", req["slug"])

    def test_path_traversal_project_name_rejected(self):
        with self.assertRaises(ValueError):
            self.request(name="../bad")

    def test_default_workspace_resolution(self):
        with mock.patch.dict(runner.os.environ, {}, clear=True):
            self.assertEqual(Path.home() / "Desktop" / "canonical-workflow-benchmarks", runner.default_workspace())

    def test_custom_workspace_resolution(self):
        custom = (self.tmp / "custom").resolve()
        req = self.request(workspace=str(custom))
        self.assertTrue(str(req["projectRoot"]).startswith(str(custom)))

    def test_machine_readable_result_validation_shape(self):
        args = self.args()
        req = runner.resolve_request(args)
        result = runner.make_result(req, args, "ENVIRONMENT_BLOCKED", {"status": "MATCH"}, preflight_problems=[{"code": "MISSING_DEPENDENCY", "message": "docker is not available"}])
        required = {"interfaceVersion", "runId", "displayName", "slug", "status", "baseline", "requirements", "workspace", "phaseStatuses", "repairRounds", "archivePath", "runArtifacts"}
        self.assertTrue(required.issubset(set(result)))

    def test_baseline_check_and_orchestrator_are_called_and_summary_written(self):
        args = self.args()
        calls = []

        def fake_run(command, **kwargs):
            calls.append(command)
            if "verify_v2_baseline.py" in " ".join(command):
                return subprocess.CompletedProcess(command, 0, stdout=json.dumps({"status": "MATCH"}), stderr="")
            run_dir = Path(command[command.index("--run-dir") + 1])
            out = run_dir / "orchestrator/workflow-result.json"
            out.parent.mkdir(parents=True)
            archive = Path(command[command.index("--delivery-output") + 1]) / "delivery.tar.gz"
            archive.parent.mkdir(parents=True)
            archive.write_text("fake", encoding="utf-8")
            out.write_text(json.dumps({"workflowStatus": "COMPLETE", "phaseStatuses": {"P8": "PASS"}, "deliveryArchive": str(archive), "repairRoundsExecuted": 0}), encoding="utf-8")
            return subprocess.CompletedProcess(command, 0)

        expected_summary = runner.resolve_request(args)["summaryDir"]
        with mock.patch.object(runner.subprocess, "run", side_effect=fake_run), mock.patch.object(runner.shutil, "which", return_value="/bin/tool"):
            code = runner.run_normal(args)
        self.assertEqual(0, code)
        self.assertTrue(any("verify_v2_baseline.py" in " ".join(c) for c in calls))
        self.assertTrue(any("workflow_orchestrator.py" in " ".join(c) for c in calls))
        self.assertTrue((expected_summary / "result.json").exists())
