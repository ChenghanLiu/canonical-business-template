import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
REPAIR_PATH = BLACKBOX / "repair" / "bounded_repair.py"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


repair = load_module("bounded_repair_impl", REPAIR_PATH)


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")


def customer_finding(finding_id="stage3:ACC-001", owner="CUSTOMER_CODE", stage="STAGE_3_BACKEND_API"):
    return {
        "findingId": finding_id,
        "stage": stage,
        "obligationId": "ACC-001",
        "sourceRequirementIds": ["REQ-001"],
        "expectedResult": "Request is persisted.",
        "actualResult": "Read-back missing.",
        "failureOwner": owner,
        "evidenceRefs": [],
        "evidence": {
            "httpInteractions": [{"method": "POST", "path": "/api/requests", "status": 201}],
            "readBack": {"status": "missing"},
        },
    }


def stage3_result(owner="CUSTOMER_CODE", status="FAIL"):
    return {
        "status": status,
        "obligationResults": [
            {
                "obligationId": "ACC-001",
                "sourceRequirementIds": ["REQ-001"],
                "status": status,
                "failureOwner": owner,
                "expectedResult": "Request is persisted.",
                "actualResult": "Read-back missing.",
                "httpInteractions": [{"method": "GET", "path": "/api/requests/1", "status": 404}],
                "evidence": {"readBack": {"found": False}},
            }
        ],
    }


def pass_revalidation():
    return {"status": "PASS", "build": {"status": "PASS"}, "runtime": {"status": "PASS"}, "stage3": {"status": "PASS", "obligationResults": []}, "stage4": {"status": "PASS", "obligationResults": []}, "stage5": {"status": "PASS", "visualQa": {"status": "PASS", "blockingFindings": []}, "uiDiversity": {"status": "PASS", "templateCollapseFindings": []}}, "findings": []}


class MockProvider:
    def __init__(self, actions=None):
        self.actions = actions or []
        self.calls = []

    def repair(self, prompt_path, customer_workspace, repair_result_path, timeout_seconds):
        self.calls.append({"promptPath": str(prompt_path), "customerWorkspace": str(customer_workspace)})
        action = self.actions[len(self.calls) - 1] if len(self.calls) - 1 < len(self.actions) else {}
        for rel, content in (action.get("writes") or {}).items():
            path = Path(customer_workspace) / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        for path, content in (action.get("absoluteWrites") or {}).items():
            Path(path).write_text(content, encoding="utf-8")
        result = action.get("result") or {
            "schemaVersion": 1,
            "round": len(self.calls),
            "status": "FIXED",
            "customerWorkspace": str(customer_workspace),
            "sourceFilesChanged": sorted((action.get("writes") or {}).keys()),
            "summary": "mock repair",
            "findingsAddressed": ["stage3:ACC-001"],
            "findingsNotAddressed": [],
            "customerLocalChecks": [{"name": "mock", "status": "PASS"}],
            "unresolvedIssues": [],
        }
        write_json(repair_result_path, result)
        return {"status": "PASS", "exitCode": 0, "stdout": "", "stderr": "", "durationSeconds": 0.01}


class SequenceRevalidator:
    def __init__(self, sequence):
        self.sequence = list(sequence)
        self.calls = 0

    def __call__(self, customer_workspace, round_dir):
        self.calls += 1
        if self.sequence:
            return self.sequence.pop(0)
        return pass_revalidation()


class BoundedRepairTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="stage6-test-")
        self.root = Path(self.tmp.name)
        self.customer = self.root / "customer"
        self.customer.mkdir()
        (self.customer / "app.py").write_text("buggy = True\n", encoding="utf-8")
        self.output = self.root / "repair-output"
        self.protected = self.root / "protected"
        self.protected.mkdir()
        (self.protected / "acceptance-plan.json").write_text('{"frozen": true}\n', encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_repair(self, findings, provider=None, revalidator=None, protected_paths=None, framework_root=None, max_rounds=2, initial_validation_result=None):
        initial_validation_result = dict(initial_validation_result or {})
        initial_validation_result.setdefault('sourceHash', repair.tree_hash(self.customer))
        initial_validation_result.setdefault('sourceHashVerified', True)
        initial_validation_result.setdefault('findings', findings)
        return repair.run_bounded_repair(
            self.customer,
            findings,
            self.output,
            protected_paths=protected_paths if protected_paths is not None else [self.protected],
            provider=provider or MockProvider([{"writes": {"app.py": "buggy = False\n"}}]),
            revalidator=revalidator or SequenceRevalidator([pass_revalidation()]),
            framework_root=framework_root,
            max_rounds=max_rounds,
            timeout_seconds=5,
            initial_validation_result=initial_validation_result,
            customer_root=self.root,
        )

    def test_collects_backend_browser_and_visual_findings(self):
        stage4 = {"obligationResults": [{"obligationId": "ACC-002", "status": "FAIL", "failureOwner": "CUSTOMER_CODE", "expectedResult": "button works", "actualResult": "dead button", "screenshotRefs": ["dead.png"]}]}
        stage5 = {"visualQa": {"blockingFindings": [{"code": "HORIZONTAL_OVERFLOW", "message": "overflow"}]}, "uiDiversity": {"templateCollapseFindings": [{"code": "TEMPLATE_COLLAPSE", "message": "collapse"}]}}
        findings = repair.collect_findings(stage3_result(), stage4, stage5)
        self.assertEqual(4, len(findings))
        self.assertEqual({"CUSTOMER_CODE", "CUSTOMER_UI"}, {item["failureOwner"] for item in findings})

    def test_routes_only_customer_owned_findings_to_repair(self):
        routed = repair.route_findings([customer_finding(), customer_finding("framework", "FRAMEWORK")])
        self.assertEqual("REPAIR_REQUIRED", routed["status"])
        self.assertEqual(1, len(routed["repairable"]))
        self.assertEqual(1, len(routed["nonRepairable"]))

    def test_evidence_bundle_contains_high_value_fields(self):
        bundle_path = self.output / "bundle.json"
        bundle = repair.evidence_bundle([customer_finding()], bundle_path)
        self.assertTrue(bundle_path.exists())
        item = bundle["repairableFindings"][0]
        self.assertIn("expectedResult", item)
        self.assertIn("actualResult", item)
        self.assertIn("httpInteractions", item["evidence"])

    def test_repair_prompt_contains_boundaries_and_anti_overfit_rules(self):
        prompt = repair.compile_repair_prompt(self.customer, 1, "abc", [customer_finding()], self.output / "bundle.json", self.output / "repair-result.json", [self.protected], [])
        self.assertIn("Modify customer functional source/config only", prompt)
        self.assertIn("Do not edit raw requirements", prompt)
        self.assertIn("Do not hard-code ACC IDs", prompt)
        self.assertIn("Repair result path", prompt)

    def test_codex_repair_uses_same_single_workspace_confinement_as_generation(self):
        command = repair.CodexRepairProvider(customer_root=self.root, framework_root=ROOT).command(self.customer)
        self.assertEqual(["codex", "--ask-for-approval", "never", "--sandbox", "workspace-write", "exec"], command[:6])
        self.assertEqual(str(self.customer.resolve()), command[command.index("--cd") + 1])
        self.assertNotIn("--add-dir", command)
        self.assertNotIn("danger-full-access", command)

    def test_large_evidence_and_history_are_indexed_without_losing_bundle_truth(self):
        finding = customer_finding()
        finding['actualResult'] = 'failure ' * 10000
        finding['evidenceRefs'] = ['evidence/' + str(i) + '.png' for i in range(1000)]
        finding['evidence']['largeResponse'] = 'x' * 500000
        history = [dict(round=1, repairResult={'summary': 'first repair'}, revalidation={'response': 'z' * 500000})]
        path = self.output / 'bundle.json'
        bundle = repair.evidence_bundle([finding], path, history)
        prompt = repair.compile_repair_prompt(self.customer, 2, 'hash', [finding], path,
            self.output / 'result.json', [self.protected], history)
        self.assertLess(len(prompt), 12000)
        self.assertIn('/repairableFindings/0', prompt)
        self.assertIn('/priorRepairHistory/0', prompt)
        self.assertIn(repair.data_hash(finding), prompt)
        self.assertIn(finding['evidenceRefs'][0], prompt)
        self.assertNotIn(finding['evidenceRefs'][-1], prompt)
        self.assertEqual(finding, bundle['repairableFindings'][0])
        self.assertEqual(history, json.loads(path.read_text())['priorRepairHistory'])

    def test_provider_failure_receipt_survives_missing_result_without_retry(self):
        class FailingProvider:
            calls = 0

            def repair(self, *args):
                self.calls += 1
                return {'status': 'FAIL', 'exitCode': 1, 'stderr': 'provider-specific error'}

        provider = FailingProvider()
        validation = SequenceRevalidator([])
        with self.assertRaises(repair.RepairError) as caught:
            self.run_repair([customer_finding()], provider=provider, revalidator=validation)
        receipt = json.loads((self.output / 'round-1/repair-invocation.json').read_text())
        self.assertEqual('provider-specific error', receipt['stderr'])
        self.assertEqual('PROVIDER', caught.exception.failureOwner)
        self.assertEqual((1, 0), (provider.calls, validation.calls))
        self.assertFalse((self.output / 'round-1/repair-result.json').exists())
        self.assertEqual(0, repair.reserve_round(self.customer.resolve(), 2))

    def test_successful_provider_without_canonical_result_is_not_customer_failure(self):
        class NoResultProvider:
            def repair(self, *args):
                return {'status': 'PASS', 'exitCode': 0, 'stdout': 'no artifact'}

        with self.assertRaises(repair.RepairError) as caught:
            self.run_repair([customer_finding()], provider=NoResultProvider())
        self.assertEqual('PROVIDER', caught.exception.failureOwner)
        self.assertIn('canonical result', str(caught.exception))
        self.assertTrue((self.output / 'round-1/repair-invocation.json').is_file())

    def test_repair_result_schema_validation(self):
        result = {"schemaVersion": 1, "round": 1, "status": "FIXED", "customerWorkspace": str(self.customer), "sourceFilesChanged": [], "summary": "", "findingsAddressed": [], "findingsNotAddressed": [], "customerLocalChecks": [], "unresolvedIssues": []}
        self.assertEqual("PASS", repair.validate_repair_result(result, 1, self.customer)["status"])
        result["status"] = "PASS"
        self.assertEqual("FAIL", repair.validate_repair_result(result, 1, self.customer)["status"])

    def test_zero_customer_findings_executes_zero_repair_rounds(self):
        provider = MockProvider()
        result = self.run_repair([], provider=provider)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(0, result["roundsExecuted"])
        self.assertEqual(0, len(provider.calls))

    def test_environment_framework_and_adapter_findings_consume_zero_rounds(self):
        for owner in ["ENVIRONMENT", "FRAMEWORK", "ACCEPTANCE_ADAPTER"]:
            self.output = self.root / ("repair-" + owner)
            provider = MockProvider()
            result = self.run_repair([customer_finding(owner=owner)], provider=provider)
            self.assertEqual("BLOCKED", result["status"])
            self.assertEqual(0, result["roundsExecuted"])
            self.assertEqual(0, len(provider.calls))

    def test_one_round_convergence_stops_before_round_two(self):
        provider = MockProvider([{"writes": {"app.py": "fixed = True\n"}}])
        result = self.run_repair([customer_finding()], provider=provider, revalidator=SequenceRevalidator([pass_revalidation()]))
        self.assertEqual("PASS", result["status"])
        self.assertEqual(1, result["roundsExecuted"])
        self.assertEqual(1, len(provider.calls))
        self.assertIn("app.py", result["rounds"][0]["sourceFilesChanged"])
        self.assertFalse((self.customer / ".blackbox-repair-control").exists())

    def test_two_round_convergence(self):
        first = pass_revalidation()
        first["findings"] = [customer_finding("stage4:ACC-002", "CUSTOMER_CODE", "STAGE_4_BROWSER_E2E")]
        provider = MockProvider([{"writes": {"app.py": "round1\n"}}, {"writes": {"app.py": "round2\n"}}])
        result = self.run_repair([customer_finding()], provider=provider, revalidator=SequenceRevalidator([first, pass_revalidation()]))
        self.assertEqual("PASS", result["status"])
        self.assertEqual(2, result["roundsExecuted"])

    def test_budget_exhaustion_prevents_third_round(self):
        failing = pass_revalidation()
        failing["findings"] = [customer_finding("still-broken")]
        provider = MockProvider([{"writes": {"app.py": "round1\n"}}, {"writes": {"app.py": "round2\n"}}, {"writes": {"app.py": "round3\n"}}])
        result = self.run_repair([customer_finding()], provider=provider, revalidator=SequenceRevalidator([failing, failing]))
        self.assertEqual("REPAIR_BUDGET_EXHAUSTED", result["status"])
        self.assertEqual(2, result["roundsExecuted"])
        self.assertEqual(2, len(provider.calls))

    def test_repair_introduces_regression_and_full_revalidation_catches_it(self):
        revalidation = pass_revalidation()
        revalidation["stage4"] = {"status": "FAIL", "obligationResults": [{"obligationId": "ACC-B", "status": "FAIL", "failureOwner": "CUSTOMER_CODE", "expectedResult": "other flow works", "actualResult": "regressed"}]}
        result = self.run_repair([customer_finding("stage3:ACC-A")], revalidator=SequenceRevalidator([revalidation, pass_revalidation()]), provider=MockProvider([{"writes": {"app.py": "fix a break b\n"}}, {"writes": {"app.py": "fix both\n"}}]), initial_validation_result={"stage4": {"status": "PASS"}})
        self.assertEqual("PASS", result["status"])
        self.assertGreaterEqual(result["rounds"][0]["regressionsIntroduced"], 1)

    def test_backend_browser_and_visual_customer_repairs_are_eligible(self):
        findings = [
            customer_finding("backend", "CUSTOMER_CODE", "STAGE_3_BACKEND_API"),
            customer_finding("browser", "CUSTOMER_CODE", "STAGE_4_BROWSER_E2E"),
            customer_finding("visual", "CUSTOMER_UI", "STAGE_5_VISUAL_QA"),
        ]
        routed = repair.route_findings(findings)
        self.assertEqual("REPAIR_REQUIRED", routed["status"])
        self.assertEqual(3, len(routed["repairable"]))

    def test_missing_dependency_and_port_config_repair_do_not_mutate_framework(self):
        framework = self.root / "framework"
        framework.mkdir()
        (framework / "repair.py").write_text("framework\n", encoding="utf-8")
        findings = [customer_finding("dependency"), customer_finding("port-config")]
        provider = MockProvider([{"writes": {"requirements.txt": "requests\n", "docker-compose.yml": "ports: []\n"}}])
        result = self.run_repair(findings, provider=provider, framework_root=framework)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(0, result["frameworkChangesByRepairAgent"])
        self.assertIn("requirements.txt", result["rounds"][0]["sourceFilesChanged"])

    def test_acceptance_tampering_fails_closed(self):
        provider = MockProvider([{"absoluteWrites": {str(self.protected / "acceptance-plan.json"): '{"frozen": false}\\n'}, "writes": {"app.py": "fixed\n"}}])
        with self.assertRaises(repair.BoundaryViolation):
            self.run_repair([customer_finding()], provider=provider)

    def test_framework_tampering_fails_closed(self):
        framework = self.root / "framework"
        framework.mkdir()
        target = framework / "bounded_repair.py"
        target.write_text("framework\n", encoding="utf-8")
        provider = MockProvider([{"absoluteWrites": {str(target): "mutated\n"}, "writes": {"app.py": "fixed\n"}}])
        with self.assertRaises(repair.BoundaryViolation):
            self.run_repair([customer_finding()], provider=provider, framework_root=framework, protected_paths=[self.protected])

    def test_symlink_escape_is_rejected(self):
        outside = self.root / "outside.txt"
        outside.write_text("outside\n", encoding="utf-8")
        (self.customer / "escape").symlink_to(outside)
        with self.assertRaises(repair.BoundaryViolation):
            self.run_repair([customer_finding()])

    def test_repair_result_alone_does_not_grant_pass(self):
        failing = pass_revalidation()
        failing["findings"] = [customer_finding("still-broken")]
        provider = MockProvider([{"writes": {"app.py": "claims fixed\n"}, "result": {"schemaVersion": 1, "round": 1, "status": "FIXED", "customerWorkspace": str(self.customer), "sourceFilesChanged": ["app.py"], "summary": "fixed", "findingsAddressed": ["still-broken"], "findingsNotAddressed": [], "customerLocalChecks": [], "unresolvedIssues": []}}, {"writes": {"app.py": "claims fixed again\n"}}])
        result = self.run_repair([customer_finding()], provider=provider, revalidator=SequenceRevalidator([failing, failing]))
        self.assertEqual("REPAIR_BUDGET_EXHAUSTED", result["status"])

    def test_max_rounds_cannot_exceed_two(self):
        with self.assertRaises(repair.RepairError):
            self.run_repair([customer_finding()], max_rounds=3)

    def test_fake_test_pass_patch_is_caught_by_behavioral_revalidation(self):
        failing = pass_revalidation()
        failing["stage3"] = stage3_result("CUSTOMER_CODE", "FAIL")
        provider = MockProvider([{"writes": {"app.py": "if acc_id == 'ACC-001': return 'PASS'\\n"}}, {"writes": {"app.py": "real fix\n"}}])
        result = self.run_repair([customer_finding()], provider=provider, revalidator=SequenceRevalidator([failing, pass_revalidation()]))
        self.assertEqual("PASS", result["status"])
        self.assertEqual(2, result["roundsExecuted"])


if __name__ == "__main__":
    unittest.main()
