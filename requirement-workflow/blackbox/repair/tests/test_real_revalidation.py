import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TESTS = Path(__file__).resolve().parent
if str(TESTS) not in sys.path:
    sys.path.insert(0, str(TESTS))
from revalidation_fixture import create_fixture, LocalRuntime, write_json
import acceptance_revalidation as validation
from acceptance_runtime import RuntimeFailure, OwnedAcceptanceRuntime
from repair import bounded_repair as repair
from findings import make_finding


class FixtureRepair:
    def __init__(self, actions):
        self.actions = actions
        self.calls = []

    def repair(self, prompt, customer, result_path, timeout_seconds):
        self.calls.append(Path(prompt).read_text())
        action = self.actions[len(self.calls) - 1]
        action(Path(customer))
        write_json(result_path, {"schemaVersion": 1, "round": len(self.calls), "status": "FIXED", "customerWorkspace": str(customer), "sourceFilesChanged": [], "summary": "Fixture claim; independent validation remains required.", "findingsAddressed": [], "findingsNotAddressed": [], "customerLocalChecks": [], "unresolvedIssues": []})
        return {"status": "PASS", "exitCode": 0, "durationSeconds": 0}


def fix(customer):
    path = customer / "backend/server.cjs"
    path.write_text(path.read_text().replace("state.count += 2;", "state.count += 1;"))


def unchanged(customer):
    pass


class RealRevalidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.customer, self.context, self.framework = create_fixture(self.root)
        self.initial = [make_finding("stage3:ACC-API", "STAGE_3_BACKEND_API", "CUSTOMER_CODE", "Counter increments once.", "Counter increments twice.", evidence={"count": 2})]
        LocalRuntime.instances = []

    def real(self, good=False):
        if good:
            fix(self.customer)
        return validation.RealAcceptanceRevalidator(self.context, self.framework, LocalRuntime)

    def run_rounds(self, actions, initial=None, runtime=LocalRuntime, max_rounds=2):
        provider = FixtureRepair(actions)
        baseline = initial if isinstance(initial, dict) else None
        if baseline is not None:
            initial = baseline["findings"]
        with patch.object(validation, "OwnedAcceptanceRuntime", runtime):
            result = repair.run_bounded_repair(self.customer, self.initial if initial is None else initial, self.root / "repair", customer_root=self.root, provider=provider, framework_root=self.framework, revalidation_context=self.context, max_rounds=max_rounds, initial_validation_result=baseline)
        return result, provider

    def test_default_without_context_fails_closed_before_repair(self):
        provider = FixtureRepair([fix])
        result = repair.run_bounded_repair(self.customer, self.initial, self.root / "repair", customer_root=self.root, provider=provider, framework_root=self.framework)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(0, result["roundsExecuted"])
        self.assertEqual([], provider.calls)
        with self.assertRaises(validation.RevalidationError):
            repair.default_revalidator(self.customer, self.root)

    def test_zero_findings_still_executes_zero_repairs(self):
        result, provider = self.run_rounds([fix], initial=[])
        self.assertEqual("PASS", result["status"])
        self.assertEqual([], provider.calls)

    def test_missing_frozen_visual_dependency_blocks_construction(self):
        (self.context.parent / "visual-rules.json").unlink()
        result, provider = self.run_rounds([fix])
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual([], provider.calls)

    def test_freeze_identity_mismatch_is_rejected(self):
        write_json(self.context.parent / "plan.json", {"status": "PASS"})
        with self.assertRaises(validation.RevalidationError):
            self.real()

    def test_missing_reset_cannot_use_stage4_optional_success_path(self):
        write_json(self.context.parent / "state.json", {})
        with self.assertRaises(validation.RevalidationError):
            self.real()

    def test_one_round_default_path_real_convergence_and_spies(self):
        initial = self.real()(self.customer, self.root / "initial")
        self.assertEqual("FAIL", initial["status"])
        self.assertEqual("PASS", initial["stage5"]["status"])
        with patch.object(validation.boundary, "verify_backend_build", wraps=validation.boundary.verify_backend_build) as build, patch.object(validation.api, "run_backend_acceptance", wraps=validation.api.run_backend_acceptance) as stage3, patch.object(validation.browser, "run_browser_acceptance", wraps=validation.browser.run_browser_acceptance) as stage4, patch.object(validation.browser, "run_state_isolation", wraps=validation.browser.run_state_isolation) as reset, patch.object(validation.visual, "run_visual_qa", wraps=validation.visual.run_visual_qa) as stage5:
            result, provider = self.run_rounds([fix], initial)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(1, len(provider.calls))
        for spy in [build, stage3, reset, stage4, stage5]:
            self.assertEqual(1, spy.call_count)
        row = result["rounds"][0]
        self.assertEqual(row["sourceHashAfter"], row["revalidatedSourceHash"])
        self.assertNotEqual(row["sourceHashBefore"], row["sourceHashAfter"])
        self.assertTrue(row["revalidation"]["sourceHashVerified"])
        self.assertTrue(row["revalidation"]["acceptanceImmutabilityVerified"])
        self.assertEqual("PASS", row["revalidation"]["stage4"]["stateIsolation"]["status"])
        self.assertEqual(2, len(row["findingsResolvedByRevalidation"]))
        self.assertNotEqual(initial["runtime"]["identity"], row["revalidation"]["runtime"]["identity"])
        self.assertTrue(all(p.poll() is not None for runtime in LocalRuntime.instances for p in runtime.processes))
        self.assertTrue((self.root / "initial/revalidation/acceptance-revalidation-result.json").is_file())

    def test_two_round_convergence_uses_fresh_evidence(self):
        result, provider = self.run_rounds([unchanged, fix])
        self.assertEqual("PASS", result["status"])
        self.assertEqual(2, len(provider.calls))
        self.assertIn("round-1", provider.calls[1])
        self.assertIn("read-back", provider.calls[1])
        identities = [row["revalidation"]["runtime"]["identity"] for row in result["rounds"]]
        self.assertEqual(2, len(set(identities)))

    def test_budget_exhaustion_ignores_fixed_claim_and_never_runs_three(self):
        result, provider = self.run_rounds([unchanged, unchanged, fix])
        self.assertEqual("REPAIR_BUDGET_EXHAUSTED", result["status"])
        self.assertEqual(2, len(provider.calls))
        self.assertTrue(result["repairBudgetExhausted"])

    def test_repair_introduces_new_visual_regression(self):
        initial = self.real()(self.customer, self.root / "initial")
        self.assertEqual("PASS", initial["stage5"]["status"])
        def regress(customer):
            fix(customer)
            path = customer / "frontend/index.html"
            path.write_text(path.read_text() + '<style>button{width:600px}</style>')
        result, _ = self.run_rounds([regress], initial, max_rounds=1)
        self.assertEqual("REPAIR_BUDGET_EXHAUSTED", result["status"])
        row = result["rounds"][0]
        self.assertEqual("PASS", row["revalidation"]["stage3"]["status"])
        self.assertEqual("PASS", row["revalidation"]["stage4"]["status"])
        self.assertEqual("FAIL", row["revalidation"]["stage5"]["status"])
        self.assertGreater(row["regressionsIntroduced"], 0)

    def test_build_regression_yields_canonical_finding_without_runtime(self):
        def broken(customer):
            (customer / "backend/server.cjs").write_text("const broken = ;")
        result, _ = self.run_rounds([broken], max_rounds=1)
        self.assertEqual("REPAIR_BUDGET_EXHAUSTED", result["status"])
        self.assertEqual("stage2:backendBuild", result["finalRemainingFindings"][0]["findingId"])
        self.assertEqual([], LocalRuntime.instances)
        self.assertEqual([], result["rounds"][0]["findingsResolvedByRevalidation"])

    def test_runtime_regression_blocks_later_stages(self):
        class BrokenRuntime(LocalRuntime):
            def start(self):
                raise RuntimeFailure("Customer process exits immediately.")
        result, _ = self.run_rounds([fix], runtime=BrokenRuntime, max_rounds=1)
        self.assertEqual("REPAIR_BUDGET_EXHAUSTED", result["status"])
        self.assertEqual("FAIL", result["rounds"][0]["revalidation"]["runtime"]["status"])
        self.assertEqual("BLOCKED", result["rounds"][0]["revalidation"]["stage3"]["status"])

    def test_stage3_failure_is_consumed_from_actual_result(self):
        result = self.real()(self.customer, self.root / "initial")
        self.assertEqual("FAIL", result["stage3"]["status"])
        self.assertIn("stage3:ACC-API", [f["findingId"] for f in result["findings"]])

    def test_stage4_failure_after_passing_api_is_not_pass(self):
        fix(self.customer)
        path = self.customer / "frontend/index.html"
        path.write_text(path.read_text().replace(".json()).count;", ".json()).count + 1;"))
        result = self.real()(self.customer, self.root / "initial")
        self.assertEqual("PASS", result["stage3"]["status"])
        self.assertEqual("FAIL", result["stage4"]["status"])
        self.assertEqual("FAIL", result["status"])

    def test_environment_blocker_does_not_invoke_second_repair(self):
        class Unavailable(LocalRuntime):
            def start(self):
                raise RuntimeFailure("Docker unavailable", "ENVIRONMENT")
        result, provider = self.run_rounds([fix, fix], runtime=Unavailable)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(1, len(provider.calls))
        self.assertFalse(result["repairBudgetExhausted"])

    def test_acceptance_adapter_failure_is_not_customer_repair(self):
        (self.context.parent / "api-adapter.py").write_text("raise RuntimeError('broken adapter')\n")
        result, provider = self.run_rounds([fix, fix])
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(1, len(provider.calls))
        self.assertEqual("ACCEPTANCE_ADAPTER", result["finalRemainingFindings"][0]["failureOwner"])

    def test_visual_adapter_failure_cannot_be_empty_findings_pass(self):
        write_json(self.context.parent / "visual.json", {"command": [sys.executable, "-c", "raise RuntimeError('visual adapter')"]})
        result, _ = self.run_rounds([fix])
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual("ACCEPTANCE_ADAPTER", result["finalRemainingFindings"][0]["failureOwner"])

    def test_frozen_asset_mutation_during_revalidation_fails_closed(self):
        revalidator = self.real(good=True)
        real = validation.api.run_backend_acceptance
        def mutate(*args, **kwargs):
            result = real(*args, **kwargs)
            (self.context.parent / "visual-rules.json").write_text('{}')
            return result
        with patch.object(validation.api, "run_backend_acceptance", side_effect=mutate):
            result = revalidator(self.customer, self.root / "initial")
        self.assertEqual("BLOCKED", result["status"])
        self.assertIn("revalidation:immutability", [f["findingId"] for f in result["findings"]])

    def test_source_mutation_during_validation_is_detected(self):
        revalidator = self.real(good=True)
        real = validation.api.run_backend_acceptance
        def mutate(*args, **kwargs):
            result = real(*args, **kwargs)
            (self.customer / "README.md").write_text('changed source')
            return result
        with patch.object(validation.api, "run_backend_acceptance", side_effect=mutate):
            result = revalidator(self.customer, self.root / "initial")
        self.assertEqual("BLOCKED", result["status"])
        self.assertFalse(result["sourceHashVerified"])

    def test_validator_exception_fails_closed_and_cleans_runtime(self):
        with patch.object(validation.api, "run_backend_acceptance", side_effect=RuntimeError("validator broken")):
            result, provider = self.run_rounds([fix, fix])
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(1, len(provider.calls))
        self.assertEqual("FRAMEWORK", result["finalRemainingFindings"][0]["failureOwner"])
        self.assertTrue(all(p.poll() is not None for runtime in LocalRuntime.instances for p in runtime.processes))

    def test_round_evidence_cannot_overwrite_previous_result(self):
        revalidator = self.real(good=True)
        revalidator(self.customer, self.root / "initial")
        with self.assertRaises(FileExistsError):
            revalidator(self.customer, self.root / "initial")

    def test_real_default_is_owned_docker_runtime(self):
        self.assertIs(OwnedAcceptanceRuntime, validation.RealAcceptanceRevalidator(self.context, self.framework).runtime_factory)

    def test_unsafe_runtime_bind_mount_is_rejected(self):
        runtime = OwnedAcceptanceRuntime(self.customer, self.root / "runtime", {"backendService": "backend", "backendPort": 8080, "frontendService": "frontend", "frontendPort": 8081}, 1)
        configuration = {"services": {"backend": {"volumes": [{"type": "bind", "source": "/tmp", "target": "/outside"}]}}}
        with patch.object(runtime, "daemon"), patch.object(runtime, "command", return_value={"status": "PASS", "stdout": json.dumps(configuration)}):
            with self.assertRaises(RuntimeFailure):
                runtime.prepare()

    def test_owned_runtime_forces_recreate_and_never_global_cleanup(self):
        runtime = OwnedAcceptanceRuntime(self.customer, self.root / "runtime", {"backendService": "backend", "backendPort": 8080, "frontendService": "frontend", "frontendPort": 8081}, 1)
        commands = []
        def command(args, check=True):
            commands.append(args)
            stdout = 'owned-id'
            if 'inspect' in args:
                stdout = json.dumps([{"Config": {"Labels": {"blackbox.acceptance.identity": runtime.identity}}}])
            if 'port' in args:
                stdout = '127.0.0.1:12345'
            return {"status": "PASS", "stdout": stdout}
        with patch.object(runtime, "prepare"), patch.object(runtime, "command", side_effect=command), patch.object(runtime, "probe", return_value={"status": "PASS"}):
            runtime.start()
            runtime.cleanup()
        self.assertTrue(any('--force-recreate' in command for command in commands))
        self.assertTrue(any('down' in command and runtime.identity in command for command in commands))
        self.assertFalse(any('prune' in command for command in commands))

    def test_wrong_container_identity_is_rejected(self):
        runtime = OwnedAcceptanceRuntime(self.customer, self.root / "runtime", {"backendService": "backend", "backendPort": 8080, "frontendService": "frontend", "frontendPort": 8081}, 1)
        def command(args, check=True):
            return {"status": "PASS", "stdout": json.dumps([{"Config": {"Labels": {"blackbox.acceptance.identity": "stale"}}}]) if 'inspect' in args else 'old-container'}
        with patch.object(runtime, "prepare"), patch.object(runtime, "command", side_effect=command):
            with self.assertRaises(RuntimeFailure) as caught:
                runtime.start()
        self.assertEqual("FRAMEWORK", caught.exception.owner)

    def test_cleanup_failure_blocks_acceptance(self):
        class CleanupFailure(LocalRuntime):
            def cleanup(self):
                super().cleanup()
                raise RuntimeFailure("Cleanup was not proven.", "ENVIRONMENT")
        result, provider = self.run_rounds([fix, fix], runtime=CleanupFailure)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(1, len(provider.calls))

    def test_required_diversity_invokes_existing_engine(self):
        systems = [
            {"systemId": "one", "domain": "one", "requirementTraits": ["queue"], "pageTypes": ["queue"]},
            {"systemId": "two", "domain": "two", "requirementTraits": ["calendar"], "pageTypes": ["calendar"]},
        ]
        script = "import json,os\nwith open(os.environ['UI_DIVERSITY_EVIDENCE_PATH'],'w') as f: json.dump(%r,f)\n" % {"systems": systems}
        (self.context.parent / "diversity.py").write_text(script)
        write_json(self.context.parent / "diversity.json", {"command": [sys.executable, "-B", "diversity.py"]})
        context = json.loads(self.context.read_text())
        context.update({"diversityRequired": True, "diversityAdapter": "diversity.json"})
        write_json(self.context, context)
        with patch.object(validation.diversity, "evaluate_diversity", wraps=validation.diversity.evaluate_diversity) as spy:
            result = self.real(good=True)(self.customer, self.root / "initial")
        self.assertEqual("PASS", result["status"])
        self.assertEqual(1, spy.call_count)
        self.assertEqual(1, result["stage5"]["uiDiversity"]["pairCount"])


if __name__ == "__main__":
    unittest.main()
