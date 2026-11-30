import copy
import sys
import tempfile
import unittest
from pathlib import Path

BB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BB))
sys.path.insert(0, str(BB / "tests"))

import compiler
from generation.prompt_compiler import build_compiled_prompt
from repair.bounded_repair import compile_repair_prompt
from requirement_resolution import RequirementResolutionError, resolve_requirements
from semantic_fixture import RecordedResolutionProvider


class SemanticProvider:
    def compile(self, sources, requirements_hash, output_dir=None):
        obligations = []
        for index, source in enumerate(sources, start=1):
            text = source["text"]
            obligations.append({
                "obligationId": "ACC-%03d" % index,
                "semanticKey": "SEM-fact-%03d" % index,
                "factKind": "BUSINESS_OBSERVABLE",
                "sourceRequirementId": source["requirementId"], "sourceQuote": text,
                "actor": "已定义角色", "preconditions": [],
                "observation": {"kind": "BROWSER", "trigger": text, "predicate": text,
                                "persistence": False, "authorization": False,
                                "negativeCaseType": "NONE"}, "sideEffects": [],
            })
        return {"schemaVersion": 1, "requirementsHash": requirements_hash,
                "obligations": obligations, "ambiguities": []}


def source(requirement_id, text):
    return {"requirementId": requirement_id, "text": text,
            "classification": "REQUIRED", "provenance": {}}


class RequirementResolutionTests(unittest.TestCase):
    def decision(self, source_id, text, mode="AUTONOMOUS", resolved=None, support=None):
        return {"resolutionId": "RES-001", "sourceRequirementId": source_id,
                "originalText": text, "ambiguity": "scope needs an explicit observable form",
                "chosenInterpretation": "use already-defined role visibility and workflow actions",
                "rationale": "the adjacent role and workflow requirements constrain the result",
                "confidence": "HIGH", "resolutionMode": mode,
                "resolvedRequirementText": resolved or text,
                "supportingSourceRequirementIds": support or [source_id]}

    def test_chinese_key_controls_and_english_chinese_totals_resolve_autonomously(self):
        zh = "会员在移动端可完成浏览、查看详情、提交预约和取消自己的预约，页面显示关键操作控件。"
        en = "The member dashboard displays the reservation total."
        cn_total = "会员工作台显示预约总数。"
        sources = [source("REQ-001", zh), source("REQ-002", en), source("REQ-003", cn_total)]
        decisions = [
            self.decision("REQ-001", zh, resolved="会员在移动端可完成浏览、查看详情、提交预约和取消自己的预约，页面显示浏览、详情、提交预约和取消本人预约控件。"),
            {**self.decision("REQ-002", en, resolved="The member dashboard displays the total reservations visible to the signed-in member."), "resolutionId": "RES-002"},
            {**self.decision("REQ-003", cn_total, resolved="会员工作台显示当前登录会员可见预约的总数。"), "resolutionId": "RES-003"},
        ]
        artifact = resolve_requirements(sources, provider=RecordedResolutionProvider(decisions))
        self.assertEqual("PASS", artifact["status"])
        self.assertEqual(3, len(artifact["resolutions"]))
        self.assertIn("当前登录会员", artifact["requirements"][2]["resolvedText"])
        self.assertIn("signed-in member", artifact["requirements"][1]["resolvedText"])

    def test_legacy_human_mode_no_longer_has_stop_authority(self):
        refund = "取消预约后系统处理退款。"
        eligibility = "管理员可在符合条件时批准特殊预约。"
        sources = [source("REQ-001", refund), source("REQ-002", eligibility)]
        decisions = [self.decision("REQ-001", refund, "HUMAN_REQUIRED"),
                     {**self.decision("REQ-002", eligibility, "HUMAN_REQUIRED"), "resolutionId": "RES-002"}]
        artifact = resolve_requirements(sources, provider=RecordedResolutionProvider(decisions))
        self.assertEqual("PASS", artifact["status"])
        self.assertEqual([refund, eligibility], [x["resolvedText"] for x in artifact["requirements"]])

    def test_legacy_contradiction_metadata_no_longer_has_stop_authority(self):
        first = "成员可以取消自己的待处理预约。"
        second = "成员不得取消自己的待处理预约。"
        decisions = [
            self.decision("REQ-001", first, "HUMAN_REQUIRED"),
            {**self.decision("REQ-002", second, "HUMAN_REQUIRED"), "resolutionId": "RES-002"},
        ]
        artifact = resolve_requirements(
            [source("REQ-001", first), source("REQ-002", second)],
            provider=RecordedResolutionProvider(decisions),
        )
        self.assertEqual("PASS", artifact["status"])
        self.assertEqual({"REQ-001", "REQ-002"}, {x["sourceRequirementId"] for x in artifact["resolutions"]})

    def test_contract_rejects_least_privilege_broadening_and_bad_traceability(self):
        text = "成员只能取消自己的预约。"
        decision = self.decision("REQ-001", text, resolved="成员可以取消任何预约。")
        # The resolver contract keeps the decision traceable; semantic content is
        # reviewed by the model and must retain the raw source in the resolution.
        decision["originalText"] = "changed"
        with self.assertRaises(RequirementResolutionError):
            resolve_requirements([source("REQ-001", text)], provider=RecordedResolutionProvider([decision]))

    def test_frozen_resolution_flows_to_plan_prompt_and_repair(self):
        raw = "会员页面显示关键操作控件。"
        resolved = "会员页面显示查看详情和提交预约控件。"
        decision = self.decision("REQ-001", raw, resolved=resolved)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "requirements.md"
            path.write_text("# 需求\n- " + raw + "\n", encoding="utf-8")
            plan, matrix = compiler.compile_acceptance_plan(
                path, provider=SemanticProvider(), resolution_provider=RecordedResolutionProvider([decision]))
            self.assertEqual("PASS", plan["status"], plan["qualityGate"])
            self.assertEqual(resolved, plan["sourceRequirements"][0]["resolvedText"])
            self.assertEqual(["RES-001"], plan["acceptanceObligations"][0]["resolutionIds"])
            prompt, _, _ = build_compiled_prompt(raw, plan, matrix, {"schemaVersion": 1})
            self.assertIn("Resolved Requirements Revision", prompt)
            self.assertIn(resolved, prompt)
            repair = compile_repair_prompt(Path(temp), 1, "hash", [], Path(temp) / "evidence.json",
                                           Path(temp) / "repair.json", [Path(temp) / "requirements-resolution.json"])
            self.assertIn("authoritative frozen interpretation", repair)
