import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[4]
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
if str(BLACKBOX) not in sys.path:
    sys.path.insert(0, str(BLACKBOX))

from findings import CORE_FIELDS, FindingContractError, make_finding, validate_finding, validate_findings
from generation.provider import boundary
from repair import bounded_repair as repair


class FindingHandoffTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.evidence_path = self.root / "stage2-generation-result.json"

    def tearDown(self):
        self.tmp.cleanup()

    def check_result(self, status="FAIL", owner=None):
        result = {"status": status, "exitCode": 1, "stderr": "Independent verification failed."}
        if owner is not None:
            result["failureOwner"] = owner
        return result

    def findings(self, key="backendBuild", owner=None):
        result = {key: self.check_result(owner=owner)}
        result["findings"] = boundary.stage2_findings(result, self.evidence_path)
        self.evidence_path.write_text(json.dumps(result), encoding="utf-8")
        return repair.load_findings(self.evidence_path)

    def test_stage2_preacceptance_customer_finding_routes_to_stage6(self):
        findings = self.findings()
        self.assertEqual("REPAIR_REQUIRED", repair.route_findings(findings)["status"])
        self.assertIs(findings[0], validate_finding(findings[0]))
        self.assertEqual("STAGE_2_GENERATION", findings[0]["stage"])

    def test_stage2_runtime_failure_handoff(self):
        findings = self.findings("runtimeStartup")
        route = repair.route_findings(findings)
        self.assertEqual(findings, route["repairable"])
        self.assertEqual("stage2:runtimeStartup", findings[0]["findingId"])

    def test_preacceptance_omits_obligation_and_requirement_ids(self):
        finding = self.findings()[0]
        self.assertNotIn("obligationId", finding)
        self.assertNotIn("sourceRequirementIds", finding)
        validate_finding(finding)
        finding["obligationId"] = None
        validate_finding(finding)

    def test_all_stage2_failure_checks_have_distinct_stable_ids(self):
        result = {key: self.check_result() for key in ["backendBuild", "frontendBuild", "customerTests", "runtimeStartup"]}
        initial = boundary.stage2_findings(result, self.evidence_path)
        repeated = boundary.stage2_findings(result, self.evidence_path)
        self.assertEqual(initial, repeated)
        self.assertEqual(4, len({item["findingId"] for item in initial}))
        result["backendBuild"] = {"status": "PASS"}
        remaining = boundary.stage2_findings(result, self.evidence_path)
        self.assertEqual({item["findingId"] for item in initial[1:]}, {item["findingId"] for item in remaining})

    def test_stage2_nonfailure_statuses_emit_no_findings(self):
        for status in ["PASS", "NOT_PRESENT", "NOT_RUN"]:
            self.assertEqual([], boundary.stage2_findings({"backendBuild": {"status": status}}, self.evidence_path))

    def test_stage2_environment_and_unsupported_check_ownership(self):
        for status, owner in [("ENVIRONMENT_BLOCKED", "ENVIRONMENT"), ("TIMEOUT", "ENVIRONMENT"), ("UNSUPPORTED_BUILD_SYSTEM", "FRAMEWORK")]:
            result = boundary.stage2_findings({"backendBuild": self.check_result(status)}, self.evidence_path)
            self.assertEqual(owner, result[0]["failureOwner"])
            self.assertEqual("BLOCKED", repair.route_findings(result)["status"])

    def assert_no_repair_rounds(self, owner):
        findings = self.findings(owner=owner)
        customer = self.root / "customer"
        customer.mkdir()
        with patch.object(repair.CodexRepairProvider, "repair", side_effect=AssertionError("provider must not run")), patch.object(repair, "default_revalidator", side_effect=AssertionError("revalidator must not run")):
            result = repair.run_bounded_repair(customer, findings, self.root / "repair", customer_root=self.root)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(0, result["roundsExecuted"])

    def test_stage2_environment_consumes_zero_repair_rounds(self):
        self.assert_no_repair_rounds("ENVIRONMENT")

    def test_stage2_framework_consumes_zero_repair_rounds(self):
        self.assert_no_repair_rounds("FRAMEWORK")

    def test_stage2_adapter_consumes_zero_repair_rounds(self):
        self.assert_no_repair_rounds("ACCEPTANCE_ADAPTER")

    def acceptance_result(self, owner="CUSTOMER_CODE"):
        return {"obligationResults": [{
            "obligationId": "ACC-1", "sourceRequirementIds": ["REQ-1"],
            "status": "FAIL", "failureOwner": owner,
            "expectedResult": "The persisted change is visible.",
            "actualResult": "Read-back did not contain the change.",
            "httpInteractions": [{"status": 500}],
            "evidence": {"readBack": {"found": False}, "sideEffects": {"preserved": True}},
            "screenshotRefs": ["screenshots/failure.png"],
            "consoleEvidenceRefs": ["console.json"],
        }]}

    def assert_acceptance_compatible(self, stage):
        result = self.acceptance_result()
        findings = repair.collect_findings(**{stage + "_result": result})
        validate_findings(findings)
        bundle = repair.evidence_bundle(findings, self.root / "bundle.json")
        finding = bundle["repairableFindings"][0]
        self.assertEqual("ACC-1", finding["obligationId"])
        self.assertEqual(["REQ-1"], finding["sourceRequirementIds"])
        self.assertEqual(result["obligationResults"][0], finding["evidence"])
        self.assertEqual("REPAIR_REQUIRED", repair.route_findings(findings)["status"])
        self.assertIn("console.json", finding["evidenceRefs"])

    def test_stage3_finding_and_linkage_remain_compatible(self):
        self.assert_acceptance_compatible("stage3")

    def test_stage4_finding_and_linkage_remain_compatible(self):
        self.assert_acceptance_compatible("stage4")

    def test_owner_routing_is_independent_of_stage(self):
        findings = repair.collect_findings(stage4_result=self.acceptance_result("FRAMEWORK"))
        self.assertEqual("BLOCKED", repair.route_findings(findings)["status"])
        self.assertEqual([], repair.route_findings(findings)["repairable"])

    def test_stage5_visual_and_diversity_evidence_remains_supported(self):
        visual = {"code": "CRITICAL_ELEMENT_CLIPPED", "message": "Primary action is clipped.", "evidence": {"visibleRatio": 0.1}}
        diversity = {"code": "TEMPLATE_COLLAPSE", "message": "Distinct workflows have identical structure."}
        findings = repair.collect_findings(stage5_result={"visualQa": {"blockingFindings": [visual], "screenshotRefs": ["mobile.png"]}, "uiDiversity": {"templateCollapseFindings": [diversity]}})
        self.assertEqual(2, len(findings))
        self.assertEqual(visual, findings[0]["evidence"])
        self.assertEqual(diversity, findings[1]["evidence"])
        self.assertIn("mobile.png", findings[0]["evidenceRefs"])
        self.assertEqual(2, len(repair.route_findings(findings)["repairable"]))

    def test_missing_core_field_fails_closed(self):
        for key in CORE_FIELDS:
            finding = self.findings()[0]
            del finding[key]
            with self.assertRaises(FindingContractError):
                repair.route_findings([finding])

    def test_ad_hoc_field_names_are_rejected_without_aliases(self):
        legacy = {"id": "build-1", "owner": "CUSTOMER_CODE", "summary": "Failed", "evidence": "failure.log", "source": "build"}
        self.evidence_path.write_text(json.dumps({"findings": [legacy]}), encoding="utf-8")
        with self.assertRaises(FindingContractError):
            repair.load_findings(self.evidence_path)
        self.assertEqual(legacy, json.loads(self.evidence_path.read_text())["findings"][0])

    def test_malformed_finding_blocks_before_output_or_provider(self):
        malformed = self.findings()[0]
        del malformed["actualResult"]
        with patch.object(repair.CodexRepairProvider, "repair", side_effect=AssertionError("provider must not run")):
            with self.assertRaises(FindingContractError):
                repair.run_bounded_repair(self.root / "customer", [malformed], self.root / "output", customer_root=self.root)
        self.assertFalse((self.root / "output").exists())

    def test_invalid_owner_context_and_duplicate_ids_are_rejected(self):
        original = self.findings()[0]
        for key, value in [("failureOwner", "UNKNOWN"), ("evidenceRefs", "not-a-list"), ("obligationId", 3), ("sourceRequirementIds", [None]), ("actualResult", "")]:
            finding = dict(original, **{key: value})
            with self.assertRaises(FindingContractError):
                validate_finding(finding)
        with self.assertRaises(FindingContractError):
            validate_findings([original, original])

    def test_producer_rejects_malformed_evidence_references(self):
        check = self.check_result()
        check["evidenceRefs"] = "failure.log"
        with self.assertRaises(FindingContractError):
            boundary.stage2_findings({"backendBuild": check}, self.evidence_path)
        result = self.acceptance_result()
        result["obligationResults"][0]["screenshotRefs"] = "failure.png"
        with self.assertRaises(FindingContractError):
            repair.collect_findings(stage4_result=result)

    def test_loader_rejects_unknown_contract_version(self):
        findings = self.findings()
        self.evidence_path.write_text(json.dumps({"findings": findings, "findingContractVersion": "unknown"}), encoding="utf-8")
        with self.assertRaises(FindingContractError):
            repair.load_findings(self.evidence_path)

    def test_build_and_runtime_evidence_survives_bundle_and_prompt(self):
        for check in ["backendBuild", "runtimeStartup"]:
            findings = self.findings(check)
            bundle_path = self.root / "bundle.json"
            bundle = repair.evidence_bundle(findings, bundle_path)
            refs = bundle["repairableFindings"][0]["evidenceRefs"]
            path, pointer = refs[0].split("#", 1)
            saved = json.loads(Path(path).read_text())
            self.assertEqual("Independent verification failed.", saved[pointer.lstrip("/")]["stderr"])
            prompt = repair.compile_repair_prompt(self.root, 1, "hash", findings, bundle_path, self.root / "repair-result.json", [], [])
            self.assertIn(refs[0], prompt)
            self.assertIn(findings[0]["findingId"], prompt)

    def test_bundle_keeps_full_evidence_while_prompt_can_bound_excerpt(self):
        finding = make_finding("stage3:ACC-2", "STAGE_3_BACKEND_API", "CUSTOMER_CODE", "Check passes.", "Check failed.", evidence_refs=["full-evidence.json"], evidence={"log": "x" * 5000})
        bundle = repair.evidence_bundle([finding], self.root / "bundle.json")
        self.assertEqual(finding, bundle["repairableFindings"][0])
        excerpt = repair.summarize_finding(finding, evidence_limit=100)
        self.assertIn("truncatedJson", excerpt["evidence"])
        self.assertEqual(finding["evidenceRefs"], excerpt["evidenceRefs"])

    def test_explicit_empty_findings_are_not_reinterpreted(self):
        self.evidence_path.write_text(json.dumps({"findings": [], "stage3": self.acceptance_result()}), encoding="utf-8")
        self.assertEqual([], repair.load_findings(self.evidence_path))

    def test_stage2_verifier_to_stage6_bundle_integration_stops_before_repair(self):
        framework = self.root / "framework"
        framework.mkdir()
        prompt = framework / "prompt.md"
        prompt.write_text("Synthetic provider contract fixture.", encoding="utf-8")
        prompt_hash = "a" * 64
        manifest = framework / "manifest.json"
        manifest.write_text(json.dumps({"hashes": {"compiledGenerationPromptHash": prompt_hash}}), encoding="utf-8")

        class SyntheticGenerationProvider:
            def run(self, prompt_path, workspace, timeout_seconds):
                frontend = workspace / "frontend"
                frontend.mkdir()
                (frontend / "home.html").write_text('<link rel="stylesheet" href="site.css"><h1>Fixture</h1>')
                (frontend / "site.css").write_text('body { color: black; }')
                backend = workspace / "backend"
                backend.mkdir()
                (backend / "package.json").write_text('{"scripts":{"start":"node app.js"}}', encoding="utf-8")
                result = {"schemaVersion": 1, "status": "GENERATED", "customerWorkspace": str(workspace), "compiledPromptHash": prompt_hash, "backendBuild": "NOT_PRESENT", "frontendBuild": "NOT_PRESENT", "customerTests": {"status": "NOT_PRESENT", "count": 0}, "runtimeStartup": "NOT_RUN", "generatedFilesSummary": ["backend/package.json"], "unresolvedGenerationIssues": []}
                (workspace / "generation-result.json").write_text(json.dumps(result), encoding="utf-8")
                return {"status": "PASS", "exitCode": 0, "durationSeconds": 0}

        with patch.object(boundary, "run_command", return_value=self.check_result()), patch.object(boundary, "verify_runtime_startup", return_value={"status": "NOT_RUN"}), patch.object(repair.CodexRepairProvider, "repair", side_effect=AssertionError("repair is out of scope")), patch.object(repair, "default_revalidator", side_effect=AssertionError("synthetic revalidation is not proof")):
            result = boundary.execute_stage2_generation(framework, prompt, manifest, [], "handoff-fixture", SyntheticGenerationProvider(), 3, self.root / "customers")
            evidence_path = Path(result["customerWorkspace"]).parent / "stage2-generation-result.json"
            findings = repair.load_findings(evidence_path)
            route = repair.route_findings(findings)
            bundle = repair.evidence_bundle(route["repairable"], self.root / "repair-bundle.json")
        self.assertEqual("FAIL", result["backendBuild"]["status"])
        self.assertEqual("NOT_PRESENT", result["customerTests"]["status"])
        self.assertEqual(result["findings"], findings)
        self.assertEqual("REPAIR_REQUIRED", route["status"])
        self.assertEqual(1, len(bundle["repairableFindings"]))
        self.assertIn(str(evidence_path), bundle["repairableFindings"][0]["evidenceRefs"][0])
        self.assertNotIn("obligationId", findings[0])


if __name__ == "__main__":
    unittest.main()
