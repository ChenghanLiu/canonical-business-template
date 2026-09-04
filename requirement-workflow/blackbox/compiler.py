#!/usr/bin/env python3
"""Compile raw requirements into a frozen Black-Box Acceptance Plan."""

import argparse
import json
import re
import sys
from pathlib import Path

BLACKBOX_DIR = Path(__file__).resolve().parent
if str(BLACKBOX_DIR) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_DIR))

from freeze import data_hash, file_hash, freeze_manifest
from models import ACCEPTANCE_PLAN_VERSION, Ambiguity, AcceptanceObligation, SourceProvenance, SourceRequirement, empty_summary, to_plain
from quality import validate_acceptance_plan
from traceability import build_coverage_matrix


ACTION_WORDS = [
    "create",
    "submit",
    "approve",
    "reject",
    "fulfill",
    "view",
    "update",
    "delete",
    "cancel",
    "upload",
    "download",
    "assign",
    "complete",
    "pay",
    "purchase",
    "book",
    "reserve",
    "login",
    "register",
    "can",
    "may",
    "must",
    "should",
    "新增",
    "创建",
    "提交",
    "审批",
    "批准",
    "拒绝",
    "查看",
    "修改",
    "删除",
    "取消",
    "上传",
    "完成",
    "支付",
    "购买",
    "预约",
    "登录",
    "注册",
    "可以",
    "必须",
    "需要",
]
NEGATIVE_WORDS = ["cannot", "must not", "unauthorized", "insufficient", "prevent", "reject", "invalid", "duplicate", "禁止", "不得", "不能", "未授权", "不足", "无效", "重复"]
PERSISTENCE_WORDS = ["create", "submit", "approve", "reject", "fulfill", "update", "delete", "cancel", "upload", "state", "status", "persist", "record", "store", "decrease", "increase", "新增", "创建", "提交", "审批", "批准", "拒绝", "修改", "删除", "取消", "上传", "状态", "记录", "保存", "扣减", "增加"]
VISUAL_WORDS = ["visual", "ui", "layout", "responsive", "homepage", "image", "avatar", "gallery", "cover", "界面", "视觉", "布局", "响应式", "首页", "图片", "头像", "封面"]
SIDE_EFFECT_WORDS = ["decrease", "increase", "refund", "deduct", "notify", "generate", "resource", "balance", "quantity", "同步", "扣减", "增加", "退款", "通知", "生成", "资源", "余额", "数量"]
AMBIGUOUS_WORDS = ["appropriate", "as needed", "etc.", "and so on", "handle requests", "相关", "等等", "适当", "按需"]
OPTIONAL_WORDS = ["optional", "nice to have", "may optionally", "可选", "可以考虑"]


def stable_id(prefix, index):
    return "%s-%03d" % (prefix, index)


def short_hash(text):
    return data_hash({"text": text})[:16]


def clean_requirement_text(line):
    return re.sub(r"^\s*[-*+]\s+|^\s*\d+[\.)]\s+", "", line).strip()


def extract_source_requirements(input_path):
    path = Path(input_path)
    current_section = ""
    requirements = []
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#"):
            current_section = line.strip("# ").strip()
            continue
        text = clean_requirement_text(line)
        if not text:
            continue
        classification = "OPTIONAL" if any(word in text.lower() for word in OPTIONAL_WORDS) else "REQUIRED"
        req = SourceRequirement(
            requirementId=stable_id("REQ", len(requirements) + 1),
            text=text,
            classification=classification,
            provenance=SourceProvenance(
                sourceDocument=str(path),
                section=current_section,
                lineStart=line_number,
                lineEnd=line_number,
                textHash=short_hash(text),
            ),
        )
        requirements.append(req)
    return requirements


def detect_actor(text):
    patterns = [
        r"^([A-Z][A-Za-z ]{1,40})\s+(?:can|may|must|should|creates?|submits?|approves?|views?|updates?|deletes?|uploads?)\b",
        r"^(employee|manager|administrator|admin|customer|staff|user|member|requester|approver)\b",
        r"^(员工|经理|主管|管理员|客户|用户|会员|客服|人员)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.I)
        if match:
            return normalize_actor(match.group(1))
    if re.search(r"\bunauthenticated\b|未登录", text, re.I):
        return "unauthenticated user"
    if re.search(r"\bsystem\b|系统", text, re.I):
        return "system"
    return "unspecified business actor"


def normalize_actor(value):
    return re.sub(r"\s+", " ", str(value).strip()).lower()


def has_action(text):
    lowered = text.lower()
    return any(word.lower() in lowered for word in ACTION_WORDS)


def is_negative(text):
    lowered = text.lower()
    return any(word.lower() in lowered for word in NEGATIVE_WORDS)


def is_visual(text):
    lowered = text.lower()
    return any(word.lower() in lowered for word in VISUAL_WORDS)


def is_persistent(text):
    lowered = text.lower()
    return any(word.lower() in lowered for word in PERSISTENCE_WORDS)


def side_effects(text):
    pieces = re.split(r"\band\b|;|，|；", text, flags=re.I)
    return [piece.strip() for piece in pieces[1:] if any(word.lower() in piece.lower() for word in SIDE_EFFECT_WORDS)]


def is_ambiguous(text):
    lowered = text.lower()
    return any(word in lowered for word in AMBIGUOUS_WORDS) and not re.search(r"\b(approve|submit|create|reject|view|upload|delete|update|登录|提交|审批|查看|上传|删除|修改)\b", lowered)


def split_actions(text):
    parts = [clean_requirement_text(part) for part in re.split(r"\s+and\s+then\s+|\s+then\s+|；|;", text, flags=re.I)]
    parts = [part for part in parts if part]
    return parts or [text]


def evidence_for(text, actor, negative, visual, effects):
    evidence = ["BACKEND_API"]
    if actor != "system" and (re.search(r"\buser|customer|employee|manager|admin|staff|member|requester|approver\b", actor, re.I) or re.search(r"\bcan|may|view|submit|upload|login|register\b|可以|查看|提交|上传|登录|注册", text, re.I)):
        evidence.append("BROWSER")
    if is_persistent(text) or effects:
        evidence.append("PERSISTENCE")
    if re.search(r"\bonly\b|\bunauthorized\b|\bmay\b|\bcan\b|未授权|只能|权限|可以", text, re.I):
        evidence.append("AUTHORIZATION")
    if visual:
        evidence.append("VISUAL")
    if negative:
        evidence.append("NEGATIVE_BEHAVIOR")
    return sorted(set(evidence), key=evidence.index)


def obligation_title(text):
    return text[:90] + ("..." if len(text) > 90 else "")


def compile_obligations(source_requirements):
    obligations = []
    ambiguities = []
    for source in source_requirements:
        if is_ambiguous(source.text):
            ambiguities.append(
                Ambiguity(
                    ambiguityId=stable_id("AMB", len(ambiguities) + 1),
                    sourceRequirementId=source.requirementId,
                    issue="Requirement is too ambiguous to define a stable acceptance oracle.",
                    impact="Stage 1 cannot freeze an executable-ready acceptance obligation without clarification.",
                    blocking=source.classification == "REQUIRED",
                )
            )
            continue
        actions = split_actions(source.text)
        for action_text in actions:
            if not has_action(action_text) and source.classification == "REQUIRED":
                ambiguities.append(
                    Ambiguity(
                        ambiguityId=stable_id("AMB", len(ambiguities) + 1),
                        sourceRequirementId=source.requirementId,
                        issue="Required source requirement lacks an externally testable business action.",
                        impact="No atomic acceptance obligation can be safely inferred.",
                        blocking=True,
                    )
                )
                continue
            negative = is_negative(action_text)
            visual = is_visual(action_text)
            effects = side_effects(action_text)
            actor = detect_actor(action_text)
            evidence = evidence_for(action_text, actor, negative, visual, effects)
            expected = expected_result_for(action_text, negative, visual)
            obligations.append(
                AcceptanceObligation(
                    obligationId=stable_id("ACC", len(obligations) + 1),
                    sourceRequirementIds=[source.requirementId],
                    title=obligation_title(action_text),
                    actor=actor,
                    preconditions=preconditions_for(action_text),
                    action=action_text,
                    expectedResult=expected,
                    evidenceRequirements=evidence,
                    criticality=source.classification,
                    negativeCase=negative,
                    negativeCaseType=negative_type(action_text) if negative else "",
                    sideEffects=effects,
                )
            )
    return obligations, ambiguities


def expected_result_for(text, negative, visual):
    if negative:
        return "The prohibited or invalid business action is rejected and affected business state remains valid."
    if visual:
        return "The user-facing experience presents the required UI behavior with acceptable visual quality."
    return "The requested business action succeeds and the observable business state matches the requirement."


def preconditions_for(text):
    conditions = []
    if re.search(r"\bsubmitted\b|已提交", text, re.I):
        conditions.append("related business item is submitted")
    if re.search(r"\bapproved\b|已批准|已审批", text, re.I):
        conditions.append("related business item is approved")
    if re.search(r"\binsufficient\b|不足", text, re.I):
        conditions.append("required resource is insufficient")
    if re.search(r"\bunauthorized\b|未授权", text, re.I):
        conditions.append("actor lacks permission for the action")
    return conditions


def negative_type(text):
    if re.search(r"\bunauthorized\b|未授权", text, re.I):
        return "UNAUTHORIZED_ACTION"
    if re.search(r"\binsufficient\b|不足", text, re.I):
        return "INSUFFICIENT_RESOURCE"
    if re.search(r"\bduplicate\b|重复", text, re.I):
        return "DUPLICATE_OPERATION"
    if re.search(r"\binvalid\b|无效", text, re.I):
        return "INVALID_INPUT_OR_TRANSITION"
    return "NEGATIVE_BEHAVIOR"


def build_summary(source_requirements, obligations, matrix, ambiguities):
    summary = empty_summary()
    source = [to_plain(item) for item in source_requirements]
    obs = [to_plain(item) for item in obligations]
    summary["sourceRequirementCount"] = len(source)
    summary["requiredSourceRequirementCount"] = len([item for item in source if item["classification"] == "REQUIRED"])
    summary["acceptanceObligationCount"] = len(obs)
    summary["negativeObligationCount"] = len([item for item in obs if item.get("negativeCase")])
    for key, evidence in [
        ("backendApiEvidenceCount", "BACKEND_API"),
        ("browserEvidenceCount", "BROWSER"),
        ("persistenceEvidenceCount", "PERSISTENCE"),
        ("authorizationEvidenceCount", "AUTHORIZATION"),
        ("visualEvidenceCount", "VISUAL"),
    ]:
        summary[key] = len([item for item in obs if evidence in item.get("evidenceRequirements", [])])
    summary["unaccountedRequiredRequirementCount"] = len(matrix.get("unaccountedRequiredRequirementIds") or [])
    summary["ambiguityCount"] = len(ambiguities)
    return summary


def compile_acceptance_plan(input_path):
    input_path = Path(input_path)
    if input_path.suffix.lower() not in {".md", ".txt"}:
        raise ValueError("Black-Box Stage 1 supports Markdown and plain-text requirements only.")
    source_requirements = extract_source_requirements(input_path)
    obligations, ambiguities = compile_obligations(source_requirements)
    source_plain = [to_plain(item) for item in source_requirements]
    obligation_plain = [to_plain(item) for item in obligations]
    ambiguity_plain = [to_plain(item) for item in ambiguities]
    matrix = build_coverage_matrix(source_plain, obligation_plain)
    plan = {
        "schemaVersion": 1,
        "acceptancePlanVersion": ACCEPTANCE_PLAN_VERSION,
        "principle": "OBSERVABLE_BEHAVIOR",
        "source": {
            "inputPath": str(input_path),
            "requirementsHash": file_hash(input_path),
        },
        "sourceRequirements": source_plain,
        "acceptanceObligations": obligation_plain,
        "ambiguities": ambiguity_plain,
        "coverageSummary": build_summary(source_requirements, obligations, matrix, ambiguity_plain),
    }
    validation = validate_acceptance_plan(plan)
    plan["status"] = validation["status"]
    plan["qualityGate"] = {
        "status": validation["status"],
        "findings": validation["findings"],
        "unaccountedRequiredRequirements": matrix.get("unaccountedRequiredRequirementIds") or [],
    }
    return plan, matrix


def write_human_plan(path, plan, matrix):
    lines = [
        "# Black-Box Acceptance Plan",
        "",
        "Status: `%s`" % plan.get("status"),
        "",
        "## Coverage Summary",
        "",
    ]
    for key, value in plan.get("coverageSummary", {}).items():
        lines.append("- `%s`: %s" % (key, value))
    lines.extend(["", "## Requirement Coverage", ""])
    obligations = {item["obligationId"]: item for item in plan.get("acceptanceObligations") or []}
    for req in plan.get("sourceRequirements") or []:
        lines.append("### %s" % req["requirementId"])
        lines.append("")
        lines.append(req["text"])
        lines.append("")
        refs = matrix.get("sourceToObligations", {}).get(req["requirementId"], [])
        if not refs:
            lines.append("- No acceptance obligation mapped.")
        for ref in refs:
            obligation = obligations[ref["obligationId"]]
            lines.append("- `%s`: %s" % (obligation["obligationId"], obligation["title"]))
            lines.append("  Expected: %s" % obligation["expectedResult"])
            lines.append("  Evidence: %s" % ", ".join(obligation["evidenceRequirements"]))
        lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def write_outputs(input_path, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    plan, matrix = compile_acceptance_plan(input_path)
    plan_path = output_dir / "black-box-acceptance-plan-v1.json"
    matrix_path = output_dir / "requirement-coverage-matrix.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    matrix_path.write_text(json.dumps(matrix, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_human_plan(output_dir / "black-box-acceptance-plan-v1.md", plan, matrix)
    manifest = freeze_manifest(plan["source"]["requirementsHash"], plan, matrix, plan["status"])
    manifest_path = output_dir / "acceptance-plan-freeze-manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return plan, matrix, manifest, plan_path, manifest_path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Raw requirements .md or .txt")
    parser.add_argument("--output", required=True, help="Output directory for Stage 1 artifacts")
    args = parser.parse_args(argv)
    try:
        plan, _matrix, manifest, plan_path, _manifest_path = write_outputs(args.input, args.output)
    except Exception as exc:
        print("Black-Box Stage 1: FAIL")
        print(str(exc))
        return 1
    summary = plan.get("coverageSummary") or {}
    print("Black-Box Stage 1: %s" % plan.get("status"))
    print("source requirements: %s" % summary.get("sourceRequirementCount"))
    print("acceptance obligations: %s" % summary.get("acceptanceObligationCount"))
    print("unaccounted required requirements: %s" % summary.get("unaccountedRequiredRequirementCount"))
    print("ambiguities: %s" % summary.get("ambiguityCount"))
    print("plan: %s" % plan_path)
    print("plan hash: %s" % manifest.get("acceptancePlanHash"))
    return 0 if plan.get("status") == "PASS" else 2 if plan.get("status") == "NEEDS_REQUIREMENT_CLARIFICATION" else 1


if __name__ == "__main__":
    sys.exit(main())
