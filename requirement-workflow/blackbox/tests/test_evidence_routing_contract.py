import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

BLACKBOX = Path(__file__).resolve().parents[1]
if str(BLACKBOX) not in sys.path:
    sys.path.insert(0, str(BLACKBOX))

import compiler
import observability
from evidence import EVIDENCE_MODALITIES, EvidenceContractError, select_obligations
from freeze import data_hash, freeze_manifest
from quality import validate_acceptance_plan
from backend_acceptance import backend_acceptance as api
from browser_acceptance import browser_acceptance as browser
from visual_qa import visual_qa as visual


def ids(items):
    return [item["obligationId"] for item in items]


class EvidenceRoutingContractTests(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(BLACKBOX / "tests"))
        from semantic_fixture import use_recorded_semantics
        use_recorded_semantics(self)

    def compile(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "requirements.md"
            path.write_text("# Synthetic requirements\n- " + text + "\n", encoding="utf-8")
            return compiler.compile_acceptance_plan(path)

    def obligation(self, text):
        plan, _ = self.compile(text)
        self.assertEqual("PASS", plan["status"], plan["qualityGate"])
        self.assertEqual(1, len(plan["acceptanceObligations"]))
        return plan, plan["acceptanceObligations"][0]

    def test_pure_backend_authorization(self):
        plan, obligation = self.obligation("Unauthorized users cannot approve submitted requests.")
        self.assertEqual({"BACKEND_API"}, set(obligation["evidenceRequirements"]) & EVIDENCE_MODALITIES)
        self.assertIn("AUTHORIZATION", obligation["evidenceRequirements"])
        self.assertIn("NEGATIVE_BEHAVIOR", obligation["evidenceRequirements"])
        self.assertEqual([obligation], api.select_backend_obligations(plan))
        self.assertEqual([], browser.select_browser_obligations(plan))
        self.assertEqual([], visual.select_visual_obligations(plan))

    def test_pure_backend_state_transition_and_readback(self):
        for text in ["Staff can update a request status to APPROVED.", "System must persist records across a process restart."]:
            with self.subTest(text=text):
                plan, obligation = self.obligation(text)
                self.assertIn("BACKEND_API", obligation["evidenceRequirements"])
                self.assertIn("PERSISTENCE", obligation["evidenceRequirements"])
                self.assertEqual([], browser.select_browser_obligations(plan))

    def test_actor_name_does_not_imply_browser(self):
        for actor in ["Staff", "Auditor", "Member", "System"]:
            with self.subTest(actor=actor):
                _, obligation = self.obligation(actor + " must reject an invalid API request.")
                self.assertEqual({"BACKEND_API"}, set(obligation["evidenceRequirements"]) & EVIDENCE_MODALITIES)

    def test_business_conflicts_are_not_layout_observations(self):
        _, obligation = self.obligation("A request must be rejected when reserved intervals overlap.")
        self.assertEqual({"BACKEND_API"}, set(obligation["evidenceRequirements"]) & EVIDENCE_MODALITIES)
        plan, _ = self.compile("Reservations must remain without overlap.")
        self.assertEqual("FAIL", plan["status"])

    def test_pure_browser_navigation_and_visibility(self):
        for text in ["Members must navigate to the served work screen.", "Members must not see approval controls.", "The form must reject invalid values."]:
            with self.subTest(text=text):
                plan, obligation = self.obligation(text)
                self.assertIn("BROWSER", obligation["evidenceRequirements"])
                self.assertEqual([], api.select_backend_obligations(plan))
                self.assertEqual([obligation], browser.select_browser_obligations(plan))

    def test_ui_submission_uses_browser_with_readback_not_fake_api_proof(self):
        plan, obligation = self.obligation("Member can submit a request through the served form.")
        self.assertIn("PERSISTENCE", obligation["evidenceRequirements"])
        self.assertEqual([], api.select_backend_obligations(plan))
        self.assertEqual([obligation], browser.select_browser_obligations(plan))

    def test_pure_visual_requires_browser_accounting_and_visual_gate(self):
        plan, obligation = self.obligation("Pages must remain without clipped controls at a width of 410 pixels.")
        self.assertEqual({"BROWSER", "VISUAL"}, set(obligation["evidenceRequirements"]) & EVIDENCE_MODALITIES)
        self.assertEqual([], api.select_backend_obligations(plan))
        self.assertEqual([obligation], browser.select_browser_obligations(plan))
        self.assertEqual([obligation], visual.select_visual_obligations(plan))
        self.assertEqual({"responsiveRequired": True}, visual.contract_from_plan(plan))

    def test_presentation_states_do_not_imply_persistence(self):
        _, obligation = self.obligation("Members must view a responsive layout with explicit loading states.")
        self.assertNotIn("PERSISTENCE", obligation["evidenceRequirements"])
        self.assertNotIn("BACKEND_API", obligation["evidenceRequirements"])

    def test_evidence_strength_and_side_effects_do_not_route_backend(self):
        for modalities in [["BROWSER"], ["BROWSER", "VISUAL"]]:
            for strength in ["PERSISTENCE", "AUTHORIZATION", "NEGATIVE_BEHAVIOR"]:
                with self.subTest(modalities=modalities, strength=strength):
                    obligation = {"obligationId": "OBS-X", "criticality": "REQUIRED", "evidenceRequirements": modalities + [strength], "sideEffects": ["independent readback"]}
                    self.assertEqual([], api.select_backend_obligations({"acceptanceObligations": [obligation]}))

    def test_a2_failure_family_without_customer_ids_or_domain(self):
        for text in [
            "Users must view an unclipped layout at 430 and 1280 pixels.",
            "Editors must view a responsive layout with readable labels and explicit loading states.",
            "Controls must remain without overlap at a narrow viewport.",
        ]:
            with self.subTest(text=text):
                plan, obligation = self.obligation(text)
                obligation["evidenceRequirements"] += ["PERSISTENCE", "AUTHORIZATION", "NEGATIVE_BEHAVIOR"]
                self.assertEqual([], api.select_backend_obligations(plan))
                self.assertEqual([obligation], browser.select_browser_obligations(plan))
                self.assertEqual([obligation], visual.select_visual_obligations(plan))

    def test_composite_cross_layer_is_atomic_and_fully_accounted(self):
        text = "Unauthorized users cannot approve requests and must not see approval controls."
        plan, matrix = self.compile(text)
        self.assertEqual("PASS", plan["status"])
        self.assertEqual(2, len(plan["acceptanceObligations"]))
        self.assertEqual(1, len(api.select_backend_obligations(plan)))
        self.assertEqual(1, len(browser.select_browser_obligations(plan)))
        self.assertEqual([], visual.select_visual_obligations(plan))
        self.assertEqual(2, len(matrix["sourceToObligations"]["REQ-001"]))
        self.assertEqual([], matrix["unaccountedRequiredRequirementIds"])
        self.assertEqual(["REQ-001"], plan["acceptanceObligations"][1]["sourceRequirementIds"])
        self.assertIn("Unauthorized users must not see", plan["acceptanceObligations"][1]["action"])
        for obligation in plan["acceptanceObligations"]:
            self.assertEqual(obligation["action"], obligation["expectedResult"])
        self.assertEqual(2, len(set(ids(api.select_backend_obligations(plan)) + ids(browser.select_browser_obligations(plan)))))

    def test_explicit_subjects_and_sentence_boundaries_split(self):
        for separator in [", and ", "; ", ". "]:
            with self.subTest(separator=separator):
                plan, _ = self.compile("System must reject unauthorized approval" + separator + "Members must not see its control.")
                self.assertEqual("PASS", plan["status"])
                self.assertEqual(2, len(plan["acceptanceObligations"]))

    def test_actor_and_object_lists_are_not_split(self):
        plan, obligation = self.obligation("Member and Staff must view labels and controls.")
        self.assertEqual("Member and Staff must view labels and controls.", obligation["action"])
        self.assertEqual([], api.select_backend_obligations(plan))

    def test_unknown_observability_fails_closed(self):
        for text in ["System must frobnicate the quux.", "Members must frobnicate the layout.", "Pages remain usable at mobile width."]:
            with self.subTest(text=text):
                plan, matrix = self.compile(text)
                self.assertEqual("FAIL", plan["status"])
                self.assertEqual([], plan["acceptanceObligations"])
                self.assertEqual(["REQ-001"], matrix["unaccountedRequiredRequirementIds"])

    def test_partial_compound_coverage_cannot_freeze_pass(self):
        plan, _ = self.compile("Staff can create a record and must frobnicate its quux.")
        self.assertEqual(1, len(plan["acceptanceObligations"]))
        self.assertFalse(plan["ambiguities"][0]["blocking"])
        # The old fixture quotes the full source despite producing only one clause.
        # Model its actual partial span: notes cannot cover missing observations.
        plan["acceptanceObligations"][0]["sourceQuote"] = "Staff can create a record"
        self.assertEqual("FAIL", validate_acceptance_plan(plan)["status"])

    def test_unresolved_cross_layer_result_fails_closed(self):
        plan, _ = self.compile("Staff must create a record with values visible on the screen.")
        self.assertEqual("FAIL", plan["status"])

    def test_semantic_freeze_guard_rejects_impossible_modality(self):
        for text, replacement in [
            ("Pages must remain without clipped labels.", ["BACKEND_API"]),
            ("System must reject unauthorized API requests.", ["BROWSER", "VISUAL", "NEGATIVE_BEHAVIOR"]),
        ]:
            with self.subTest(text=text):
                plan, obligation = self.obligation(text)
                obligation["evidenceRequirements"] = replacement
                result = validate_acceptance_plan(plan)
                self.assertEqual("FAIL", result["status"])
                self.assertIn("IMPOSSIBLE_EVIDENCE_MODALITY", [f["code"] for f in result["findings"]])

    def test_strength_only_and_unknown_tokens_fail_closed(self):
        for tokens in [[], ["PERSISTENCE"], ["DIRECT"], ["BROWSER", "DIRECT"], ["VISUAL"]]:
            with self.subTest(tokens=tokens):
                plan = {"acceptanceObligations": [{"obligationId": "OBS-X", "criticality": "REQUIRED", "evidenceRequirements": tokens}]}
                for select in [api.select_backend_obligations, browser.select_browser_obligations, visual.select_visual_obligations]:
                    with self.assertRaises(EvidenceContractError):
                        select(plan)

    def test_expected_result_cannot_cross_observation_boundary(self):
        plan, obligation = self.obligation("System must reject invalid HTTP requests.")
        obligation["expectedResult"] = "Pages must remain without clipped labels."
        result = validate_acceptance_plan(plan)
        self.assertEqual("FAIL", result["status"])
        self.assertIn("EXPECTED_RESULT_OBSERVATION_MISMATCH", [f["code"] for f in result["findings"]])

    def test_strength_is_not_a_stage(self):
        with self.assertRaises(EvidenceContractError):
            select_obligations({"acceptanceObligations": []}, "PERSISTENCE")

    def test_frozen_selection_never_calls_text_classifier(self):
        plan, _ = self.compile("System must persist a record. Members must see the saved record. Pages must remain without clipped labels.")
        before = copy.deepcopy(plan)
        expected = {m: ids(select_obligations(plan, m)) for m in EVIDENCE_MODALITIES}
        with patch.object(observability, "observation_modalities", side_effect=AssertionError("post-freeze NLP")):
            self.assertEqual(expected["BACKEND_API"], ids(api.select_backend_obligations(plan)))
            self.assertEqual(expected["BROWSER"], ids(browser.select_browser_obligations(plan)))
            self.assertEqual(expected["VISUAL"], ids(visual.select_visual_obligations(plan)))
            self.assertTrue(visual.contract_from_plan(plan)["responsiveRequired"])
        self.assertEqual(before, plan)

    def test_visual_applicability_cannot_be_overridden(self):
        plan, _ = self.obligation("Pages must remain without clipped labels.")
        with self.assertRaises(visual.VisualQaError):
            visual.contract_from_plan(plan, {"responsiveRequired": False})
        self.assertEqual(visual.contract_from_plan(plan), visual.contract_from_plan(plan, {"responsiveRequired": True}))
        backend, _ = self.obligation("System must persist records.")
        with self.assertRaises(visual.VisualQaError):
            visual.contract_from_plan(backend, {"responsiveRequired": True})

    def test_visual_rule_boolean_type_is_checked(self):
        plan, _ = self.obligation("Pages must remain without clipped labels.")
        with self.assertRaises(visual.VisualQaError):
            visual.contract_from_plan(plan, {"responsiveRequired": 1})

    def test_visual_only_cannot_escape_required_browser_accounting(self):
        plan, obligation = self.obligation("Pages must remain without clipped labels.")
        obligation["evidenceRequirements"] = ["VISUAL"]
        self.assertEqual("FAIL", validate_acceptance_plan(plan)["status"])
        with self.assertRaises(EvidenceContractError):
            visual.select_visual_obligations(plan)

    def test_api_rejects_impossible_backend_proof_even_if_handed_ui_obligation(self):
        _, obligation = self.obligation("Members must not see approval controls.")
        with self.assertRaises(api.BackendAcceptanceError):
            api.validate_result_for_obligation({"obligationId": obligation["obligationId"], "status": "PASS", "httpInteractions": [{"status": 200}]}, obligation)

    def test_browser_rejects_backend_only_obligation(self):
        _, obligation = self.obligation("System must persist records.")
        with self.assertRaises(browser.BrowserAcceptanceError):
            browser.validate_result_for_obligation({"obligationId": obligation["obligationId"], "status": "PASS"}, obligation, {})

    def test_optional_visual_does_not_escalate_required_applicability(self):
        plan, obligation = self.obligation("Pages must remain without clipped labels.")
        obligation["criticality"] = "OPTIONAL"
        self.assertEqual([], visual.select_visual_obligations(plan))
        self.assertEqual([obligation], visual.select_visual_obligations(plan, required_only=False))
        self.assertFalse(visual.contract_from_plan(plan)["responsiveRequired"])

    def test_visual_runner_requires_plan_before_executing_adapter(self):
        with patch.object(visual, "run_command") as run:
            with self.assertRaises(visual.VisualQaError):
                visual.run_visual_qa("unused", "unused")
        run.assert_not_called()

    def test_visual_runner_passes_frozen_plan_and_derived_applicability(self):
        plan, obligation = self.obligation("Pages must remain without clipped labels.")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "plan.json").write_text(json.dumps(plan))
            (root / "adapter.json").write_text(json.dumps({"command": ["test-adapter"]}))
            def collect(command, cwd, timeout, env):
                self.assertEqual(str((root / "plan.json").resolve()), env["ACCEPTANCE_PLAN_PATH"])
                Path(env["VISUAL_QA_EVIDENCE_PATH"]).write_text(json.dumps({"pages": [{"viewport": {"name": "mobile", "width": 390, "height": 844}, "catastrophicMobileBreakage": True}], "screenshotRefs": ["test.png"]}))
                return {"status": "PASS"}
            with patch.object(visual, "run_command", side_effect=collect):
                result = visual.run_visual_qa(root / "adapter.json", root / "out", plan_path=root / "plan.json")
            self.assertEqual("FAIL", result["status"])
            self.assertEqual([obligation["obligationId"]], result["requiredVisualObligationIds"])
            self.assertEqual(data_hash(plan), result["acceptancePlanHash"])

    def test_freeze_covers_routing_and_no_independent_flags_are_emitted(self):
        plan, matrix = self.compile("Members must see only permitted controls.")
        frozen = freeze_manifest("test", plan, matrix, plan["status"])
        obligation = plan["acceptanceObligations"][0]
        self.assertFalse(set(obligation) & {"backendRequired", "backendApiRequired", "browserRequired", "visualRequired", "evidenceModalities"})
        obligation["evidenceRequirements"].append("BACKEND_API")
        self.assertNotEqual(frozen["acceptancePlanHash"], data_hash(plan))
        self.assertEqual("FAIL", validate_acceptance_plan(plan)["status"])


if __name__ == "__main__":
    unittest.main()
