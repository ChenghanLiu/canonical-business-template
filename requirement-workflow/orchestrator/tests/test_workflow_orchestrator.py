import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "requirement-workflow/orchestrator/workflow_orchestrator.py"
spec = importlib.util.spec_from_file_location("workflow_orchestrator", str(MODULE_PATH))
wo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wo)


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


class FakeRunner:
    python = "python3"

    def __init__(self, root, scenario):
        self.root = Path(root)
        self.scenario = scenario
        self.invocations = []

    def run(self, phase_id, command, cwd, timeout):
        self.invocations.append((phase_id, list(command)))
        paths = self.paths_from_command(phase_id, command)
        self.write_phase_result(phase_id, paths)
        return {
            "phaseId": phase_id,
            "command": command,
            "exitCode": 0,
            "startedAt": "2026-08-26T00:00:00Z",
            "completedAt": "2026-08-26T00:00:01Z",
            "outputTail": "fake %s" % phase_id,
        }

    def option(self, command, name):
        i = command.index(name)
        return Path(command[i + 1])

    def paths_from_command(self, phase_id, command):
        if phase_id == "P1":
            return {"output": self.option(command, "--output")}
        if phase_id in {"P2", "P3"}:
            return {"output": self.option(command, "--output")}
        if phase_id == "P4":
            return {"output": self.option(command, "--run-dir")}
        if phase_id in {"P5", "P6", "P7"}:
            return {"output": self.option(command, "--output-dir")}
        if phase_id == "P8":
            return {"output": self.option(command, "--output-dir")}
        return {}

    def write_phase_result(self, phase_id, paths):
        out = paths["output"]
        if phase_id == "P1":
            status = self.scenario.get("P1", "PASS")
            write_json(out / "p1/customer-requirements.yaml", {"systemIdentity": {"name": "fixture"}})
            write_json(out / "p1/compilation-result.yaml", {"status": status, "nextPhaseAllowed": "P2" if status == "PASS" else None})
        elif phase_id == "P2":
            status = self.scenario.get("P2", "PASS")
            for name in ["canonical-mapping.yaml", "role-capability-matrix.yaml", "module-selection.yaml", "domain-extension-plan.yaml", "canonical-escape-plan.yaml"]:
                write_json(out / name, {"schemaVersion": 1})
            write_json(out / "mapping-result.yaml", {"status": status, "nextPhaseAllowed": "P3" if status == "PASS" else None})
        elif phase_id == "P3":
            status = self.scenario.get("P3", "PASS")
            write_json(out / "product-plan.yaml", {"schemaVersion": 1})
            write_json(out / "customer-build-spec.yaml", {"schemaVersion": 1})
            write_json(out / "planning-result.yaml", {"status": status, "nextPhaseAllowed": "P4" if status == "PASS" else None})
        elif phase_id == "P4":
            status = self.scenario.get("P4", "PASS")
            data = {
                "status": status,
                "nextPhaseAllowed": "P5" if status == "PASS" else None,
                "materializationLevel": "TRUE_MATERIALIZER",
                "runtimeVerified": True,
                "runtimePolicyVerified": True,
                "semanticMaterializationVerified": True,
                "materializationEvidenceComplete": True,
            }
            data.update(self.scenario.get("P4_DATA", {}))
            write_json(out / "execution-result.yaml", data)
        elif phase_id == "P5":
            round_id = int(out.name.split("-")[-1])
            status = self.round_status("P5", round_id)
            findings = self.findings(round_id) if status != "PASS" else []
            write_json(out / "validation-result.json", {"status": status, "findings": findings})
            write_json(out / "repair-handoff.json", self.handoff(round_id))
        elif phase_id == "P6":
            round_id = int(out.name.split("-")[-1])
            status = self.round_status("P6", round_id)
            findings = self.findings(round_id) if status != "PASS" else []
            write_json(out / "visual-validation-result.json", {"status": status, "findings": findings})
            write_json(out / "repair-handoff.json", self.handoff(round_id))
            write_json(out / "browser-evidence.json", {"samples": []})
        elif phase_id == "P7":
            write_json(out / "repair-result.json", {
                "status": self.scenario.get("P7", "PASS"),
                "frameworkChangesByP7": self.scenario.get("frameworkChangesByP7", 0),
                "upstreamArtifactChangesByP7": 0,
                "manualBypassCount": 0,
                "giantFallbackCount": 0,
                "groups": [{"status": "KEPT"}],
            })
            write_json(out / "revalidation-handoff.json", {"runP5": True, "runP6": True})
        elif phase_id == "P8":
            status = self.scenario.get("P8", "PASS")
            write_json(out / "delivery-result.json", {"status": status, "archivePath": "/tmp/archive.tar.gz" if status == "PASS" else ""})

    def round_status(self, phase, round_id):
        seq = self.scenario.get(phase, ["PASS"])
        if isinstance(seq, str):
            return seq
        return seq[min(round_id, len(seq) - 1)]

    def findings(self, round_id):
        fp = self.scenario.get("fingerprints", ["f1"])
        value = fp[min(round_id, len(fp) - 1)]
        return [{"findingId": value, "fingerprint": value}]

    def handoff(self, round_id):
        scopes = self.scenario.get("scopes", {"default": ["CUSTOMER_CODE"]})
        round_scopes = scopes.get(round_id, scopes.get("default", ["CUSTOMER_CODE"]))
        return {
            "repairGroups": [{"repairGroupId": "rg-%s-%s" % (round_id, i), "repairScope": scope} for i, scope in enumerate(round_scopes)]
        }


class OrchestratorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.req = self.tmp / "requirements.md"
        self.req.write_text("# Requirements\n", encoding="utf-8")
        self.customer = self.tmp / "customer"
        self.delivery = self.tmp / "delivery"

    def tearDown(self):
        shutil.rmtree(str(self.tmp))

    def args(self, run_id="run", max_rounds=2):
        return SimpleNamespace(
            framework_root=str(ROOT),
            requirements=str(self.req),
            run_id=run_id,
            run_dir=str(self.tmp / run_id),
            customer_output=str(self.customer),
            delivery_output=str(self.delivery),
            max_repair_rounds=max_rounds,
            backend_url="http://localhost:1",
            frontend_url="http://localhost:2",
            base_url="http://localhost:2",
            skip_runtime_probes=True,
            skip_delivery_docker=True,
            phase_timeout_seconds=10,
            python="python3",
        )

    def run_scenario(self, scenario, run_id="run", max_rounds=2, resume=False):
        runner = FakeRunner(ROOT, scenario)
        orch = wo.WorkflowOrchestrator(self.args(run_id, max_rounds), runner=runner)
        state = orch.run(resume=resume)
        return orch, runner, state

    def test_happy_path_runs_p8_without_p7(self):
        orch, runner, state = self.run_scenario({"P5": ["PASS"], "P6": ["PASS"]})
        self.assertEqual("COMPLETE", state["workflowStatus"])
        self.assertNotIn("P7", [p for p, _ in runner.invocations])
        self.assertIn("P8", [p for p, _ in runner.invocations])

    def test_one_repair_round_converges(self):
        orch, runner, state = self.run_scenario({"P5": ["PASS", "PASS"], "P6": ["REPAIR_REQUIRED", "PASS"], "fingerprints": ["f1", ""]})
        self.assertEqual("COMPLETE", state["workflowStatus"])
        self.assertEqual(1, state["repairRoundsExecuted"])

    def test_two_repair_rounds_converge(self):
        orch, runner, state = self.run_scenario({"P5": ["PASS", "PASS", "PASS"], "P6": ["REPAIR_REQUIRED", "REPAIR_REQUIRED", "PASS"], "fingerprints": ["f1", "f2", ""]})
        self.assertEqual("COMPLETE", state["workflowStatus"])
        self.assertEqual(2, state["repairRoundsExecuted"])

    def test_repair_budget_exhausted(self):
        orch, runner, state = self.run_scenario({"P5": ["PASS", "PASS"], "P6": ["REPAIR_REQUIRED", "REPAIR_REQUIRED"], "fingerprints": ["f1", "f2"]}, max_rounds=1)
        self.assertEqual("REPAIR_REQUIRED", state["workflowStatus"])
        self.assertTrue(state["repairBudgetExhausted"])

    def test_no_progress_stops_before_second_p7(self):
        orch, runner, state = self.run_scenario({"P5": ["PASS", "PASS"], "P6": ["REPAIR_REQUIRED", "REPAIR_REQUIRED"], "fingerprints": ["same", "same"]})
        self.assertEqual("REPAIR_REQUIRED", state["workflowStatus"])
        self.assertTrue(state["noProgressStopTriggered"])
        self.assertEqual(1, len([p for p, _ in runner.invocations if p == "P7"]))

    def test_p4_environment_block(self):
        orch, runner, state = self.run_scenario({"P4_DATA": {"runtimeVerified": False, "environment": {"blocked": True}}})
        self.assertEqual("BLOCKED_ENVIRONMENT", state["workflowStatus"])
        self.assertNotIn("P5", [p for p, _ in runner.invocations])

    def test_upstream_finding_routes_without_p7(self):
        orch, runner, state = self.run_scenario({"P5": ["REPAIR_REQUIRED"], "P6": ["PASS"], "scopes": {0: ["P4_FRAMEWORK"]}})
        self.assertEqual("UPSTREAM_REVIEW_REQUIRED", state["workflowStatus"])
        self.assertNotIn("P7", [p for p, _ in runner.invocations])

    def test_p1_clarification_stops(self):
        orch, runner, state = self.run_scenario({"P1": "MANUAL_REVIEW_REQUIRED"})
        self.assertEqual("CLARIFICATION_REQUIRED", state["workflowStatus"])
        self.assertNotIn("P2", [p for p, _ in runner.invocations])

    def test_p2_fail_stops(self):
        orch, runner, state = self.run_scenario({"P2": "FAIL"})
        self.assertEqual("FAILED", state["workflowStatus"])
        self.assertNotIn("P3", [p for p, _ in runner.invocations])

    def test_p3_fail_stops(self):
        orch, runner, state = self.run_scenario({"P3": "FAIL"})
        self.assertEqual("FAILED", state["workflowStatus"])
        self.assertNotIn("P4", [p for p, _ in runner.invocations])

    def test_p8_fail_is_not_complete(self):
        orch, runner, state = self.run_scenario({"P5": ["PASS"], "P6": ["PASS"], "P8": "FAIL"})
        self.assertEqual("FAILED", state["workflowStatus"])

    def test_resume_reuses_completed_phase(self):
        orch, runner, state = self.run_scenario({"P5": ["PASS"], "P6": ["PASS"]}, run_id="resume")
        runner2 = FakeRunner(ROOT, {"P5": ["PASS"], "P6": ["PASS"]})
        orch2 = wo.WorkflowOrchestrator(self.args("resume"), runner=runner2)
        state2 = orch2.run(resume=True)
        self.assertEqual("COMPLETE", state2["workflowStatus"])
        self.assertEqual([], runner2.invocations)

    def test_requirement_hash_invalidation(self):
        orch, runner, state = self.run_scenario({"P5": ["PASS"], "P6": ["PASS"]}, run_id="invalidate")
        self.req.write_text("# Changed\n", encoding="utf-8")
        runner2 = FakeRunner(ROOT, {"P5": ["PASS"], "P6": ["PASS"]})
        orch2 = wo.WorkflowOrchestrator(self.args("invalidate"), runner=runner2)
        state2 = orch2.run(resume=True)
        self.assertEqual("COMPLETE", state2["workflowStatus"])
        self.assertIn("P1", [p for p, _ in runner2.invocations])

    def test_p7_safety_counters_fail_workflow(self):
        orch, runner, state = self.run_scenario({"P5": ["PASS"], "P6": ["REPAIR_REQUIRED"], "frameworkChangesByP7": 1})
        self.assertEqual("FAILED", state["workflowStatus"])
        self.assertEqual(0, state["manualBypassCount"])
        self.assertEqual(0, state["giantFallbackCount"])


if __name__ == "__main__":
    unittest.main()
