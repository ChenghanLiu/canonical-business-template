import copy
import tempfile
import unittest
from pathlib import Path

import test_requirement_resolution as fixture
from semantic_fixture import RecordedResolutionProvider
import compiler
from freeze import freeze_manifest, data_hash
from generation.prompt_compiler import build_compiled_prompt
from quality import validate_acceptance_plan


class ImplementationAuthorizedTests(unittest.TestCase):
    def test_ordinary_and_low_confidence_assumptions_freeze_and_continue(self):
        cases = [
            ("首页展示最近工单", "首页按创建时间倒序展示本人最近五条工单。", "HIGH"),
            ("Show recent entries.", "Show the current user's latest five entries by creation time descending.", "HIGH"),
            ("Staff process pending requests.", "Staff may advance a pending request once to processed; repeat processing is rejected.", "MEDIUM"),
            ("Provide useful navigation.", "Navigation contains the defined role's dashboard, list and detail destinations.", "MEDIUM"),
            ("Use a reasonable default view.", "Initially show the current user's open entries ordered newest first.", "LOW"),
        ]
        for raw, resolved, confidence in cases:
            with self.subTest(raw=raw), tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "requirements.md"
                path.write_text(raw, encoding="utf-8")
                decision = fixture.RequirementResolutionTests().decision("REQ-001", raw, resolved=resolved)
                decision["confidence"] = confidence
                plan, matrix = compiler.compile_acceptance_plan(path, provider=fixture.SemanticProvider(),
                    resolution_provider=RecordedResolutionProvider([decision]))
                self.assertEqual("PASS", plan["status"], plan["qualityGate"])
                frozen = freeze_manifest(plan["source"]["requirementsHash"], plan, matrix, plan["status"])
                self.assertEqual(data_hash(plan), frozen["acceptancePlanHash"])
                self.assertEqual("AUTONOMOUS", plan["requirementsResolution"]["resolutions"][0]["resolutionMode"])
                self.assertEqual(["RES-001"], plan["acceptanceObligations"][0]["resolutionIds"])
                prompt, _, _ = build_compiled_prompt(raw, plan, matrix, {"schemaVersion": 1})
                self.assertIn(resolved, prompt)
                changed = copy.deepcopy(plan)
                changed["requirementsResolution"]["resolutions"][0]["resolvedRequirementText"] = "Changed"
                self.assertNotEqual(data_hash(changed), frozen["acceptancePlanHash"])
                self.assertEqual("FAIL", validate_acceptance_plan(changed)["status"])

    def test_legacy_blocking_note_has_no_authority_when_observations_exist(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "requirements.md"
            path.write_text("Show records.")
            plan, _ = compiler.compile_acceptance_plan(path, provider=fixture.SemanticProvider(), resolution_provider=RecordedResolutionProvider())
            plan["ambiguities"] = [{"ambiguityId": "AMB-001", "sourceRequirementId": "REQ-001",
                "sourceQuote": "Show records.", "issue": "Use default order", "impact": "Creation descending", "blocking": True}]
            self.assertEqual("PASS", validate_acceptance_plan(plan)["status"])

    def test_missing_provider_observations_still_fail_technically(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "requirements.md"
            path.write_text("Show records.")
            plan, _ = compiler.compile_acceptance_plan(path, provider=fixture.SemanticProvider(), resolution_provider=RecordedResolutionProvider())
            plan["acceptanceObligations"] = []
            result = validate_acceptance_plan(plan)
            self.assertEqual("FAIL", result["status"])
            self.assertIn("UNACCOUNTED_REQUIRED_REQUIREMENT", [f["code"] for f in result["findings"]])
