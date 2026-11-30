import importlib.util
import json
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[4]
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
BROWSER_ACCEPTANCE_PATH = BLACKBOX / "browser_acceptance" / "browser_acceptance.py"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


browser_acceptance = load_module("browser_acceptance_impl", BROWSER_ACCEPTANCE_PATH)


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")


def browser_result(oid, status="PASS", owner="", evidence=None, network=None, console=None):
    return {
        "obligationId": oid,
        "status": status,
        "failureOwner": owner,
        "actualResult": status,
        "browser": {"launched": True},
        "pageLoads": [{"url": "http://frontend.example/any"}],
        "actions": [{"name": "customer-specific action"}],
        "browserEvidenceRefs": ["journey"],
        "screenshotRefs": ["final.png"],
        "networkEvidenceRefs": ["network.json"],
        "consoleEvidenceRefs": ["console.json"],
        "readBackEvidenceRefs": ["readback.json"],
        "networkEvents": network if network is not None else [{"url": "http://backend.example/api", "status": 200}],
        "consoleEvents": console if console is not None else [],
        "durationSeconds": 0.1,
        "evidence": evidence if evidence is not None else {"readBack": {"status": "SUBMITTED"}, "uiFacts": [{"name": "status", "value": "SUBMITTED"}]},
    }


def sample_plan():
    return {
        "schemaVersion": 1,
        "acceptancePlanVersion": "black-box-acceptance-plan-v1",
        "status": "PASS",
        "source": {"requirementsHash": "req-hash"},
        "sourceRequirements": [
            {"requirementId": "REQ-001"},
            {"requirementId": "REQ-002"},
            {"requirementId": "REQ-003"},
            {"requirementId": "REQ-004"},
            {"requirementId": "REQ-005"},
        ],
        "acceptanceObligations": [
            {
                "obligationId": "ACC-001",
                "sourceRequirementIds": ["REQ-001"],
                "criticality": "REQUIRED",
                "expectedResult": "User creates a request and sees submitted state.",
                "evidenceRequirements": ["BROWSER", "PERSISTENCE"],
                "negativeCase": False,
                "sideEffects": [],
            },
            {
                "obligationId": "ACC-002",
                "sourceRequirementIds": ["REQ-002"],
                "criticality": "REQUIRED",
                "expectedResult": "Manager approves request through UI.",
                "evidenceRequirements": ["BROWSER", "AUTHORIZATION", "PERSISTENCE"],
                "negativeCase": False,
                "sideEffects": ["inventory decreases"],
            },
            {
                "obligationId": "ACC-003",
                "sourceRequirementIds": ["REQ-003"],
                "criticality": "REQUIRED",
                "expectedResult": "Unauthorized actor cannot approve.",
                "evidenceRequirements": ["BROWSER", "AUTHORIZATION", "NEGATIVE_BEHAVIOR"],
                "negativeCase": True,
                "negativeCaseType": "UNAUTHORIZED_ACTION",
                "sideEffects": [],
            },
            {
                "obligationId": "ACC-004",
                "sourceRequirementIds": ["REQ-004"],
                "criticality": "REQUIRED",
                "expectedResult": "Backend-only API can list records.",
                "evidenceRequirements": ["BACKEND_API"],
                "negativeCase": False,
                "sideEffects": [],
            },
            {
                "obligationId": "ACC-005",
                "sourceRequirementIds": ["REQ-005"],
                "criticality": "OPTIONAL",
                "expectedResult": "Optional browser behavior.",
                "evidenceRequirements": ["BROWSER"],
                "negativeCase": False,
                "sideEffects": [],
            },
        ],
    }


def sample_matrix():
    return {
        "schemaVersion": 1,
        "sourceToObligations": {
            "REQ-001": [{"obligationId": "ACC-001"}],
            "REQ-002": [{"obligationId": "ACC-002"}],
            "REQ-003": [{"obligationId": "ACC-003"}],
            "REQ-004": [{"obligationId": "ACC-004"}],
            "REQ-005": [{"obligationId": "ACC-005"}],
        },
        "unaccountedRequiredRequirementIds": [],
    }


class BrowserAcceptanceStage4Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.plan = sample_plan()
        self.matrix = sample_matrix()
        self.selected = browser_acceptance.select_browser_obligations(self.plan)

    def tearDown(self):
        self.tmp.cleanup()

    def write_inputs(self, adapter_script, covered=None, state_manifest=None):
        plan_path = self.root / "black-box-acceptance-plan-v1.json"
        matrix_path = self.root / "requirement-coverage-matrix.json"
        freeze_path = self.root / "acceptance-freeze-manifest.json"
        customer = self.root / "customer"
        adapter = self.root / "browser-acceptance" / "tests"
        customer.mkdir()
        adapter.mkdir(parents=True)
        write_json(plan_path, self.plan)
        write_json(matrix_path, self.matrix)
        write_json(freeze_path, {"schemaVersion": 1, "acceptancePlanHash": browser_acceptance.data_hash(self.plan)})
        (customer / "README.md").write_text("customer source\n", encoding="utf-8")
        (adapter / "adapter.py").write_text(textwrap.dedent(adapter_script), encoding="utf-8")
        manifest = {
            "schemaVersion": 1,
            "coveredObligationIds": covered or [item["obligationId"] for item in self.selected],
            "requiresRealBrowser": True,
            "capturesScreenshots": True,
            "capturesNetwork": True,
            "capturesConsole": True,
            "command": [str(Path(__import__("sys").executable)), "adapter.py"],
        }
        manifest_path = adapter / "browser-adapter-manifest.json"
        write_json(manifest_path, manifest)
        return plan_path, matrix_path, freeze_path, customer, manifest_path, state_manifest

    def successful_adapter_script(self):
        results = [
            browser_result("ACC-001"),
            browser_result("ACC-002", evidence={"readBack": {"status": "APPROVED"}, "authorization": {"managerSession": True}, "uiFacts": [{"name": "status", "value": "APPROVED"}]}),
            browser_result("ACC-003", evidence={"authorization": {"employeeDenied": True}, "negative": {"message": "forbidden"}, "uiFacts": [{"name": "error", "value": "forbidden"}]}),
        ]
        payload = {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}, "networkEvents": [{"status": 200}], "consoleEvents": []}, "results": results}
        return "import json, os\nopen(os.environ['BROWSER_ACCEPTANCE_EVIDENCE_PATH'], 'w', encoding='utf-8').write(%r)\n" % json.dumps(payload)

    def test_selector_keeps_required_browser_obligations_only(self):
        self.assertEqual(["ACC-001", "ACC-002", "ACC-003"], [item["obligationId"] for item in self.selected])

    def test_no_generic_ui_dsl_or_frontend_source_scanner_terms_are_defined(self):
        text = BROWSER_ACCEPTANCE_PATH.read_text(encoding="utf-8")
        for forbidden in ["Custom Route DSL", "Custom Selector DSL", "Custom Navigation DSL", "Custom Login UI DSL", "vue", "react", "buttonText", "fieldId"]:
            self.assertNotIn(forbidden, text)

    def test_manifest_must_cover_every_required_browser_obligation(self):
        validation = browser_acceptance.validate_adapter_manifest(
            {"schemaVersion": 1, "command": ["python"], "coveredObligationIds": ["ACC-001"], "requiresRealBrowser": True, "capturesScreenshots": True, "capturesNetwork": True, "capturesConsole": True},
            self.selected,
        )
        self.assertEqual("FAIL", validation["status"])
        self.assertIn("manifest missing required browser obligations", "; ".join(validation["findings"]))

    def test_manifest_requires_browser_network_console_and_screenshot_hooks(self):
        validation = browser_acceptance.validate_adapter_manifest({"schemaVersion": 1, "command": ["python"], "coveredObligationIds": [item["obligationId"] for item in self.selected]}, self.selected)
        self.assertEqual("FAIL", validation["status"])
        self.assertIn("requiresRealBrowser must be true", validation["findings"])
        self.assertIn("capturesNetwork must be true", validation["findings"])

    def test_missing_browser_launch_evidence_cannot_pass(self):
        bad = browser_result("ACC-001")
        bad["browser"] = {"launched": False}
        top, _, results = browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {}, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertEqual("BROWSER_ADAPTER", results[0]["failureOwner"])
        self.assertIn("missing real browser launch evidence", results[0]["findings"])

    def test_missing_navigation_or_action_evidence_cannot_pass(self):
        bad = browser_result("ACC-001")
        bad["pageLoads"] = []
        bad["actions"] = []
        top, _, results = browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}}, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("missing real frontend navigation evidence", results[0]["findings"])
        self.assertIn("missing browser action evidence", results[0]["findings"])

    def test_screenshot_network_and_console_capture_are_required_for_pass(self):
        bad = browser_result("ACC-001")
        bad["screenshotRefs"] = []
        bad["networkEvents"] = []
        bad["networkEvidenceRefs"] = []
        bad.pop("consoleEvents")
        bad["consoleEvidenceRefs"] = []
        top, _, results = browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}}, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("missing screenshot evidence", results[0]["findings"])
        self.assertIn("missing network evidence", results[0]["findings"])
        self.assertIn("missing console capture evidence", results[0]["findings"])

    def test_persistence_read_back_required_after_browser_action(self):
        bad = browser_result("ACC-001", evidence={"uiFacts": [{"name": "success", "value": True}]})
        bad["readBackEvidenceRefs"] = []
        top, _, results = browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}}, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("missing persisted state read-back evidence", results[0]["findings"])

    def test_negative_browser_behavior_required(self):
        bad = browser_result("ACC-003", evidence={"authorization": {"employeeDenied": True}})
        top, _, results = browser_acceptance.aggregate_results([self.selected[2]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}}, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("missing negative browser behavior evidence", results[0]["findings"])

    def test_authorization_through_ui_required(self):
        bad = browser_result("ACC-003", evidence={"negative": {"message": "blocked"}})
        top, _, results = browser_acceptance.aggregate_results([self.selected[2]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}}, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("missing authorization-through-ui evidence", results[0]["findings"])

    def test_network_failure_prevents_clean_pass(self):
        bad = browser_result("ACC-001", network=[{"url": "http://backend.example/api", "status": 500}])
        top, _, results = browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}}, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("critical network errors captured", results[0]["findings"])

    def test_console_error_prevents_clean_pass(self):
        bad = browser_result("ACC-001", console=[{"type": "error", "text": "uncaught"}])
        top, _, results = browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}}, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("critical console errors captured", results[0]["findings"])

    def test_bounded_console_noise_policy_can_ignore_expected_browser_noise(self):
        item = browser_result("ACC-001", console=[{"type": "error", "text": "Failed to load resource: the server responded with a status of 403"}])
        top, _, results = browser_acceptance.aggregate_results(
            [self.selected[0]],
            {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}, "ignoredConsoleErrorSubstrings": ["status of 403"]}, "results": [item]},
        )
        self.assertEqual("PASS", top)
        self.assertEqual([], results[0]["findings"])

    def test_unaccounted_required_browser_obligation_is_blocked(self):
        top, summary, results = browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {}, "results": []})
        self.assertEqual("BLOCKED", top)
        self.assertEqual(1, summary["requiredBrowserObligationsUnaccounted"])
        self.assertEqual("BROWSER_ADAPTER", results[0]["failureOwner"])

    def test_executed_customer_browser_assertion_is_fail_and_is_distinct_from_blocked_adapter(self):
        observed_failure = browser_result("ACC-001", status="FAIL", owner="CUSTOMER_CODE")
        top, _, results = browser_acceptance.aggregate_results(
            [self.selected[0]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}}, "results": [observed_failure]}
        )
        self.assertEqual("FAIL", top)
        self.assertEqual("CUSTOMER_CODE", results[0]["failureOwner"])

    def test_customer_code_failure_owner_is_preserved(self):
        failure = browser_result("ACC-001", status="FAIL", owner="CUSTOMER_CODE")
        top, _, results = browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}}, "results": [failure]})
        self.assertEqual("FAIL", top)
        self.assertEqual("CUSTOMER_CODE", results[0]["failureOwner"])

    def test_adapter_failure_is_not_customer_failure(self):
        inputs = self.write_inputs("raise SystemExit(2)\n")
        result = browser_acceptance.run_browser_acceptance(*inputs[:5], output_dir=self.root / "out", frontend_base_url="http://127.0.0.1:1", backend_base_url="http://127.0.0.1:2", state_isolation_manifest_path=inputs[5], timeout_seconds=5)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual({"BROWSER_ADAPTER"}, {item["failureOwner"] for item in result["obligationResults"]})

    def test_state_isolation_resets_contaminated_mutable_state(self):
        runtime = self.root / "runtime"
        runtime.mkdir()
        contaminated = runtime / "stage3-state.txt"
        contaminated.write_text("stage3 mutation\n", encoding="utf-8")
        state_manifest = self.root / "state-isolation.json"
        write_json(
            state_manifest,
            {
                "schemaVersion": 1,
                "cwd": str(runtime),
                "stage3RuntimeIdentity": "stage3-runtime",
                "stage4RuntimeIdentity": "stage4-runtime",
                "reuseBuildArtifacts": True,
                "resetCommand": [str(Path(__import__("sys").executable)), "-c", "import pathlib; pathlib.Path('stage3-state.txt').unlink()"],
                "backendReadinessCommand": [str(Path(__import__("sys").executable)), "-c", "raise SystemExit(0)"],
                "frontendReadinessCommand": [str(Path(__import__("sys").executable)), "-c", "raise SystemExit(0)"],
                "cleanStateCheckCommand": [str(Path(__import__("sys").executable)), "-c", "import pathlib, sys; sys.exit(0 if not pathlib.Path('stage3-state.txt').exists() else 1)"],
            },
        )
        evidence = browser_acceptance.run_state_isolation(state_manifest, self.root / "out", timeout_seconds=5)
        self.assertEqual("PASS", evidence["status"])
        self.assertFalse(contaminated.exists())
        self.assertTrue(evidence["buildArtifactReuse"])
        self.assertIn("backendReadinessCommand", [item["name"] for item in evidence["steps"]])
        self.assertIn("frontendReadinessCommand", [item["name"] for item in evidence["steps"]])

    def test_state_isolation_failure_blocks_browser_acceptance(self):
        runtime = self.root / "runtime"
        runtime.mkdir()
        state_manifest = self.root / "state-isolation.json"
        write_json(state_manifest, {"schemaVersion": 1, "cwd": str(runtime), "cleanStateCheckCommand": [str(Path(__import__("sys").executable)), "-c", "raise SystemExit(1)"]})
        inputs = self.write_inputs(self.successful_adapter_script(), state_manifest=state_manifest)
        result = browser_acceptance.run_browser_acceptance(*inputs[:5], output_dir=self.root / "out", frontend_base_url="http://127.0.0.1:1", backend_base_url="http://127.0.0.1:2", state_isolation_manifest_path=inputs[5], timeout_seconds=5)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual({"FRAMEWORK"}, {item["failureOwner"] for item in result["obligationResults"]})

    def test_successful_adapter_writes_result_report_and_coverage(self):
        inputs = self.write_inputs(self.successful_adapter_script())
        result = browser_acceptance.run_browser_acceptance(*inputs[:5], output_dir=self.root / "out", frontend_base_url="http://127.0.0.1:1", backend_base_url="http://127.0.0.1:2", state_isolation_manifest_path=inputs[5], timeout_seconds=5)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(3, result["summary"]["requiredBrowserObligationsPassed"])
        self.assertTrue((self.root / "out" / "browser-blackbox-acceptance-result.json").exists())
        self.assertTrue((self.root / "out" / "browser-acceptance-coverage.json").exists())
        self.assertTrue((self.root / "out" / "browser-blackbox-acceptance-report.md").exists())

    def test_failed_reset_preserves_owner_without_executing_browser(self):
        inputs = self.write_inputs(self.successful_adapter_script())
        for step_name in ["resetCommand", "cleanStateCheckCommand"]:
            for owner in ["CUSTOMER_CODE", "BROWSER_ADAPTER", "ENVIRONMENT"]:
                with self.subTest(step=step_name, owner=owner):
                    folder = self.root / (step_name + owner)
                    folder.mkdir()
                    manifest = folder / "state.json"
                    payload = {"status": "FAIL", "failureOwner": owner, "actualResult": "Native reset rejected the owned runtime identity."}
                    write_json(manifest, {step_name: [__import__("sys").executable, "-c", "print(%r); raise SystemExit(1)" % json.dumps(payload)]})
                    with patch.object(browser_acceptance, "execute_adapter") as execute:
                        result = browser_acceptance.run_browser_acceptance(*inputs[:5], output_dir=folder / "out", frontend_base_url="http://127.0.0.1:1", backend_base_url="http://127.0.0.1:2", state_isolation_manifest_path=manifest, timeout_seconds=5)
                    execute.assert_not_called()
                    self.assertEqual("BLOCKED", result["status"])
                    self.assertEqual(0, result["summary"]["requiredBrowserObligationsExecuted"])
                    self.assertEqual(0, result["summary"]["requiredBrowserObligationsPassed"])
                    for row in result["obligationResults"]:
                        self.assertEqual(owner, row["failureOwner"])
                        self.assertEqual(payload["actualResult"], row["actualResult"])
                        self.assertEqual(step_name, row["evidence"]["stateIsolation"]["failedStep"])

    def test_lifecycle_failure_envelope_fails_closed(self):
        valid = {"status": "FAIL", "failureOwner": "CUSTOMER_CODE", "actualResult": "Native reset failed."}
        for stdout in ["broken json", "[]", json.dumps(dict(valid, status="PASS")), json.dumps(dict(valid, failureOwner="unknown")), json.dumps(dict(valid, failureOwner=[])), json.dumps(dict(valid, status=[])), json.dumps(dict(valid, actualResult="")), json.dumps(valid) + "\n{}"]:
            with self.subTest(stdout=stdout):
                step = {"name": "resetCommand", "status": "FAIL", "exitCode": 1, "stdout": stdout}
                self.assertEqual("FRAMEWORK", browser_acceptance.state_isolation_failure(step)["failureOwner"])
        step = {"name": "resetCommand", "status": "TIMEOUT", "exitCode": None, "stdout": json.dumps(valid)}
        self.assertEqual("ENVIRONMENT", browser_acceptance.state_isolation_failure(step)["failureOwner"])
        step.update(status="PASS", exitCode=0)
        self.assertEqual("FRAMEWORK", browser_acceptance.state_isolation_failure(step)["failureOwner"])

    def test_authoritative_customer_workspace_reaches_reset_and_browser(self):
        inputs = self.write_inputs(self.successful_adapter_script())
        expected = str(Path(inputs[3]).resolve())
        with patch.object(browser_acceptance, "run_state_isolation", wraps=browser_acceptance.run_state_isolation) as reset, patch.object(browser_acceptance, "execute_adapter", wraps=browser_acceptance.execute_adapter) as execute:
            result = browser_acceptance.run_browser_acceptance(*inputs[:5], output_dir=self.root / "out", frontend_base_url="http://127.0.0.1:1", backend_base_url="http://127.0.0.1:2", state_isolation_manifest_path=inputs[5], timeout_seconds=5, runtime_env={"CUSTOMER_WORKSPACE": "/wrong-source"})
        self.assertEqual("PASS", result["status"])
        self.assertEqual(expected, reset.call_args.kwargs["runtime_env"]["CUSTOMER_WORKSPACE"])
        self.assertEqual(expected, execute.call_args.kwargs["runtime_env"]["CUSTOMER_WORKSPACE"])

    def test_different_routes_selectors_navigation_login_and_composition_are_adapter_concerns(self):
        a = browser_result("ACC-001")
        a["pageLoads"] = [{"url": "http://frontend.example/requests"}]
        b = browser_result("ACC-001")
        b["pageLoads"] = [{"url": "http://frontend.example/workspace/approvals"}]
        b["actions"] = [{"name": "top navigation journey"}, {"name": "alternate login journey"}]
        self.assertEqual("PASS", browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}, "networkEvents": [{"status": 200}], "consoleEvents": []}, "results": [a]})[0])
        self.assertEqual("PASS", browser_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "runEvidence": {"browser": {"launched": True}, "networkEvents": [{"status": 200}], "consoleEvents": []}, "results": [b]})[0])

    def test_plan_mutation_during_browser_acceptance_is_rejected(self):
        script = '''
import os
open(os.environ["ACCEPTANCE_PLAN_PATH"], "a", encoding="utf-8").write("mutated")
open(os.environ["BROWSER_ACCEPTANCE_EVIDENCE_PATH"], "w", encoding="utf-8").write('{"schemaVersion":1,"results":[]}')
'''
        inputs = self.write_inputs(script)
        with self.assertRaises(browser_acceptance.BrowserAcceptanceError):
            browser_acceptance.run_browser_acceptance(*inputs[:5], output_dir=self.root / "out", frontend_base_url="http://127.0.0.1:1", backend_base_url="http://127.0.0.1:2", state_isolation_manifest_path=inputs[5], timeout_seconds=5)

    def test_customer_source_mutation_during_browser_acceptance_is_rejected(self):
        script = '''
import json, os, pathlib
pathlib.Path(os.environ["BROWSER_ACCEPTANCE_EVIDENCE_PATH"]).write_text(json.dumps({"schemaVersion":1,"results":[]}), encoding="utf-8")
pathlib.Path.cwd().parents[1].joinpath("customer", "new.txt").write_text("mutation", encoding="utf-8")
'''
        inputs = self.write_inputs(script)
        with self.assertRaises(browser_acceptance.BrowserAcceptanceError):
            browser_acceptance.run_browser_acceptance(*inputs[:5], output_dir=self.root / "out", frontend_base_url="http://127.0.0.1:1", backend_base_url="http://127.0.0.1:2", state_isolation_manifest_path=inputs[5], timeout_seconds=5)

    def test_framework_source_mutation_during_browser_acceptance_is_rejected(self):
        framework = self.root / "framework"
        framework.mkdir()
        (framework / "source.txt").write_text("before\n", encoding="utf-8")
        script = '''
import json, os, pathlib
pathlib.Path(os.environ["BROWSER_ACCEPTANCE_EVIDENCE_PATH"]).write_text(json.dumps({"schemaVersion":1,"results":[]}), encoding="utf-8")
pathlib.Path.cwd().parents[1].joinpath("framework", "source.txt").write_text("after\\n", encoding="utf-8")
'''
        inputs = self.write_inputs(script)
        with self.assertRaises(browser_acceptance.BrowserAcceptanceError):
            browser_acceptance.run_browser_acceptance(*inputs[:5], output_dir=self.root / "out", frontend_base_url="http://127.0.0.1:1", backend_base_url="http://127.0.0.1:2", state_isolation_manifest_path=inputs[5], framework_root=framework, timeout_seconds=5)

    def test_auth_material_is_redacted_from_browser_evidence(self):
        redacted = browser_acceptance.redact({"Authorization": "Bearer abc", "safe": "ok", "nested": {"cookie": "secret"}})
        self.assertEqual("[REDACTED]", redacted["Authorization"])
        self.assertEqual("[REDACTED]", redacted["nested"]["cookie"])
        self.assertEqual("ok", redacted["safe"])


if __name__ == "__main__":
    unittest.main()
