"""Canonical Requirement Traceability Contract V1 helpers.

This module is intentionally deterministic and domain-neutral. It carries raw
customer requirement units through P1-P6 so later phases cannot pass after
silently narrowing the original requirement denominator.
"""

import hashlib
import json
import re
import subprocess
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


CONTRACT_VERSION = 2
REQUIREMENT_TYPES = {
    "PRODUCT_LANGUAGE",
    "ROLE",
    "ROLE_CAPABILITY",
    "MODULE",
    "WORKFLOW",
    "STATE_MODEL",
    "DATA_REQUIREMENT",
    "NAVIGATION",
    "SEARCH_FILTER",
    "DEMO_DATA",
    "NON_PRODUCTION_POLICY",
    "UI_REQUIREMENT",
    "OTHER",
}
CRITICALITIES = {"REQUIRED", "OPTIONAL", "INFORMATIONAL"}
ACCOUNTED_STATES = {"DIRECTLY_MAPPED", "ACCOUNTED_BY_PARENT_MAPPING", "CROSS_CUTTING_PASSTHROUGH"}
PASS_STATES = {"PRESERVED", "MAPPED", "PLANNED", "MATERIALIZED", "VALIDATED", "RUNTIME_VERIFIED", "NOT_APPLICABLE"} | ACCOUNTED_STATES
FAIL_STATES = {
    "WEAKENED",
    "UNMAPPED",
    "UNPLANNED",
    "NOT_MATERIALIZED",
    "NOT_VALIDATED",
    "NOT_RUNTIME_VERIFIED",
    "BLOCKED",
}


def read_structured(path):
    path = Path(path)
    if not path.exists():
        return {}
    if path.suffix.lower() == ".json":
        return json.loads(path.read_text(encoding="utf-8") or "{}")
    if yaml is not None:
        with path.open("r", encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}
    command = ["ruby", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.load_file(ARGV[0]))", str(path)]
    result = subprocess.run(command, check=True, universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads(result.stdout or "{}") or {}


def write_structured(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".json" or yaml is None:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=True)


def stable_requirement_id(line_no, text):
    digest = hashlib.sha1((str(line_no) + "\n" + (text or "")).encode("utf-8")).hexdigest()[:8].upper()
    return "REQ-UNIT-%04d-%s" % (line_no, digest)


def stable_obligation_id(requirement_id):
    return "OBL-" + re.sub(r"[^A-Za-z0-9]+", "-", str(requirement_id or "REQ")).strip("-")[:64]


def normalize_lines(raw_text):
    rows = []
    for line_no, line in enumerate((raw_text or "").splitlines(), start=1):
        text = line.strip()
        if not text or set(text) <= {"-", "=", "_"}:
            continue
        rows.append({"line": line_no, "text": text})
    return rows


def requirement_type(text):
    lower = (text or "").lower()
    checks = [
        ("PRODUCT_LANGUAGE", ["language", "locale", "localization", "中文", "汉语", "简体", "english", "zh-cn", "en-us"]),
        ("ROLE", ["角色", "role", "persona"]),
        ("ROLE_CAPABILITY", ["can ", "cannot", "must not", "权限", "可以", "不能", "不得", "禁止", "负责"]),
        ("MODULE", ["模块", "module", "management", "管理", "中心"]),
        ("WORKFLOW", ["workflow", "flow", "流程", "->", "→", "步骤", "step"]),
        ("STATE_MODEL", ["status", "state", "状态", "完成", "取消", "待", "已"]),
        ("DATA_REQUIREMENT", ["field", "data", "database", "表", "字段", "信息", "记录"]),
        ("NAVIGATION", ["navigation", "route", "menu", "导航", "菜单", "页面"]),
        ("SEARCH_FILTER", ["search", "filter", "query", "筛选", "搜索", "查询"]),
        ("NON_PRODUCTION_POLICY", ["no real", "mock", "demo payment", "non-production", "showcase", "无需真实", "不连接真实", "模拟", "演示支付"]),
        ("DEMO_DATA", ["demo", "seed", "sample", "演示", "种子", "账号", "登录"]),
        ("UI_REQUIREMENT", ["ui", "frontend", "interface", "view", "界面", "前端", "图表", "轮播"]),
    ]
    for kind, terms in checks:
        if any(term in lower or term in text for term in terms):
            return kind
    return "OTHER"


def criticality(text):
    lower = (text or "").lower()
    if any(term in lower for term in ["optional", "nice to have", "可选", "可根据"]):
        return "OPTIONAL"
    if any(term in lower for term in ["must", "required", "shall", "cannot", "must not", "需要", "必须", "不可", "不能", "不得", "至少", "支持", "实现", "完成"]):
        return "REQUIRED"
    if re.match(r"^\s*[-*]\s+", text or ""):
        return "REQUIRED"
    if re.match(r"^#{1,6}\s+", text or ""):
        return "INFORMATIONAL"
    return "REQUIRED" if len(text or "") >= 18 else "INFORMATIONAL"


def contract(requirements=None, phase="P1", status="PASS", summary=None):
    return {
        "contractVersion": CONTRACT_VERSION,
        "phase": phase,
        "status": status,
        "requirements": requirements or [],
        "summary": summary or summarize_requirements(requirements or []),
    }


def summarize_requirements(requirements):
    required = [item for item in requirements if item.get("criticality") == "REQUIRED"]
    failed = [item for item in required if item.get("state") in FAIL_STATES]
    directly_mapped = len([item for item in required if item.get("state") in {"MAPPED", "DIRECTLY_MAPPED"}])
    accounted_by_parent = len([item for item in required if item.get("state") == "ACCOUNTED_BY_PARENT_MAPPING"])
    cross_cutting = len([item for item in required if item.get("state") == "CROSS_CUTTING_PASSTHROUGH"])
    not_applicable = len([item for item in required if item.get("state") == "NOT_APPLICABLE"])
    blocked = len([item for item in required if item.get("state") == "BLOCKED"])
    unmapped = len([item for item in required if item.get("state") == "UNMAPPED"])
    accounted_total = directly_mapped + accounted_by_parent + cross_cutting
    return {
        "total": len(requirements),
        "required": len(required),
        "requiredPassed": len(required) - len(failed),
        "requiredFailed": len(failed),
        "optional": len([item for item in requirements if item.get("criticality") == "OPTIONAL"]),
        "informational": len([item for item in requirements if item.get("criticality") == "INFORMATIONAL"]),
        "directlyMapped": directly_mapped,
        "accountedByParent": accounted_by_parent,
        "crossCuttingPassthrough": cross_cutting,
        "notApplicable": not_applicable,
        "blocked": blocked,
        "unmapped": unmapped,
        "accountedTotal": accounted_total,
        "unaccountedTotal": blocked + unmapped,
    }


def raw_requirement_units(raw_text):
    units = []
    current_section = None
    current_root = None
    for row in normalize_lines(raw_text):
        text = row["text"]
        sectionish = is_section_heading(text)
        if sectionish:
            current_section = stable_requirement_id(row["line"], text)
        if sectionish and is_root_heading(text):
            current_root = current_section
        units.append({
            "requirementId": stable_requirement_id(row["line"], text),
            "sourceLine": row["line"],
            "sourceText": text[:600],
            "sourceSectionRequirementId": current_section,
            "rootRequirementId": current_root or current_section,
            "semanticScope": semantic_scope(text),
            "requirementType": requirement_type(text),
            "criticality": criticality(text),
            "state": "PRESERVED",
            "reason": "Captured from raw customer requirement text.",
        })
    return units


def is_section_heading(text):
    value = (text or "").strip()
    if not value or value.startswith(("-", "*")):
        return False
    if re.match(r"^[A-Z]\.\s+", value):
        return True
    if re.match(r"^\d+[.、]\s*\S+", value):
        return True
    if value.startswith("#"):
        return True
    return len(value) <= 40 and any(term in value for term in ["模块", "流程", "角色", "页面", "导航", "需求", "Requirements", "REQUIREMENTS", "Module", "Workflow", "Roles"])


def is_root_heading(text):
    value = (text or "").strip()
    return bool(re.match(r"^#{1,6}\s+|^\d+[.、]\s+|^[一二三四五六七八九十]+[、.]\s+", value)) or value.isupper()


def semantic_scope(text):
    rtype = requirement_type(text)
    if rtype in {"MODULE", "WORKFLOW", "ROLE", "ROLE_CAPABILITY", "NAVIGATION"}:
        return rtype
    if is_atomic_requirement({"sourceText": text, "requirementType": rtype}):
        return "ATOMIC_DETAIL"
    if rtype in {"PRODUCT_LANGUAGE", "NON_PRODUCTION_POLICY", "UI_REQUIREMENT", "DEMO_DATA"}:
        return "CROSS_CUTTING"
    return "GENERAL"


def attach_p1_trace(raw_text, artifact):
    artifact = artifact or {}
    existing = artifact.get("requirementTraceability")
    requirements = existing if isinstance(existing, list) and existing else raw_requirement_units(raw_text)
    existing_ids = {item.get("requirementId") for item in requirements}
    for legacy_id in legacy_requirement_ids(artifact):
        if legacy_id and legacy_id not in existing_ids:
            requirements.append({
                "requirementId": legacy_id,
                "sourceLine": None,
                "sourceText": legacy_id,
                "requirementType": "OTHER",
                "criticality": "REQUIRED",
                "state": "PRESERVED",
                "reason": "Existing P1 structured requirement retained by compatibility trace.",
            })
            existing_ids.add(legacy_id)
    artifact["requirementTraceability"] = requirements
    artifact["traceabilityContract"] = contract(requirements, phase="P1")
    return artifact


def legacy_requirement_ids(artifact):
    ids = []
    for key in ["capabilities", "negativeCapabilities", "workflows", "businessInvariants", "mediaNeeds", "reportingAnalytics"]:
        for item in artifact.get(key, []):
            if not isinstance(item, dict):
                continue
            ids.extend(item.get("requirementIds") or [])
            if item.get("id", "").startswith("REQ-"):
                ids.append(item.get("id"))
    return [item for item in ids if item]


def phase_trace(requirements, phase, resolver):
    rows = []
    for item in requirements or []:
        row = dict(item)
        status, reason, evidence = resolver(row)
        row["state"] = status
        row["phase"] = phase
        row["reason"] = reason
        if evidence:
            row["evidence"] = evidence
        rows.append(row)
    return contract(rows, phase=phase, status="PASS" if not required_failures(rows) else "FAIL")


def required_failures(requirements):
    return [item for item in requirements or [] if item.get("criticality") == "REQUIRED" and item.get("state") in FAIL_STATES]


def trace_findings(requirements, code, message_prefix, severity="BLOCKING"):
    findings = []
    for item in required_failures(requirements):
        findings.append({
            "code": code,
            "severity": severity,
            "message": "%s: %s (%s)" % (message_prefix, item.get("requirementId"), item.get("reason", "")),
            "requirementId": item.get("requirementId"),
        })
    return findings


def p2_trace(customer_requirements, artifacts):
    source = enrich_requirement_hierarchy(customer_requirements.get("requirementTraceability") or customer_requirements.get("traceabilityContract", {}).get("requirements", []))
    mapped_ids = {item.get("requirementId") for item in artifacts.get("canonicalMapping", {}).get("requirementMappings", []) if item.get("requirementId")}
    mapped_items = {item.get("requirementId"): item for item in artifacts.get("canonicalMapping", {}).get("requirementMappings", []) if item.get("requirementId")}
    structured_map = structured_requirement_evidence(customer_requirements, mapped_ids, artifacts)
    artifact_text = json.dumps(artifacts, ensure_ascii=False)
    role_text = json.dumps(artifacts.get("roleCapabilityMatrix", {}), ensure_ascii=False)
    module_text = json.dumps(artifacts.get("moduleSelection", {}), ensure_ascii=False)

    def direct_resolve(item):
        rid = item.get("requirementId")
        text = item.get("sourceText", "")
        rtype = item.get("requirementType")
        if rid in mapped_ids:
            mapping = mapped_items.get(rid, {})
            return accounted_row("DIRECTLY_MAPPED", "Mapped to canonical or extension ownership.", [{"artifact": "canonical-mapping.yaml", "requirementId": rid, "mappingId": mapping.get("mappingId")}], mapping=mapping)
        if text in structured_map:
            evidence = structured_map[text]
            return accounted_row("DIRECTLY_MAPPED", "P1 structured requirement exact source text maps to canonical or role-capability evidence.", evidence.get("evidence", []), mapping=evidence.get("mapping"))
        if rtype == "ROLE" and any(token and token in role_text for token in role_tokens(text)):
            return accounted_row("DIRECTLY_MAPPED", "Role requirement preserved in role matrix.", [{"artifact": "role-capability-matrix.yaml"}])
        if rtype in {"PRODUCT_LANGUAGE", "NON_PRODUCTION_POLICY"} or cross_cutting_type(rtype, text):
            return accounted_row("CROSS_CUTTING_PASSTHROUGH", "Requirement carried as product/runtime policy metadata without fake capability mapping.", [{"artifact": "customer-requirements.yaml", "passthroughType": rtype}], passthrough_type=rtype)
        if rtype == "MODULE" and any(token and token in module_text for token in semantic_tokens(text)):
            return accounted_row("DIRECTLY_MAPPED", "Module requirement has explicit module selection evidence.", [{"artifact": "module-selection.yaml"}])
        if rtype in {"ROLE_CAPABILITY", "WORKFLOW", "STATE_MODEL", "DATA_REQUIREMENT", "NAVIGATION", "SEARCH_FILTER", "UI_REQUIREMENT", "DEMO_DATA"} and text and text in artifact_text:
            state = "CROSS_CUTTING_PASSTHROUGH" if cross_cutting_type(rtype, text) else "DIRECTLY_MAPPED"
            return accounted_row(state, "Requirement source text is preserved in P2 mapping evidence.", [{"artifact": "canonical-mapping.yaml"}], passthrough_type=rtype if state == "CROSS_CUTTING_PASSTHROUGH" else None)
        tokens = semantic_tokens(text)
        if rtype in {"ROLE_CAPABILITY", "WORKFLOW", "STATE_MODEL", "DATA_REQUIREMENT", "NAVIGATION", "SEARCH_FILTER", "UI_REQUIREMENT", "DEMO_DATA"} and tokens and sum(1 for token in tokens if token in artifact_text) >= min(2, len(tokens)):
            state = "CROSS_CUTTING_PASSTHROUGH" if cross_cutting_type(rtype, text) else "DIRECTLY_MAPPED"
            return accounted_row(state, "Requirement semantic tokens are preserved in P2 evidence.", [{"artifact": "canonical-mapping.yaml"}], passthrough_type=rtype if state == "CROSS_CUTTING_PASSTHROUGH" else None)
        if item.get("criticality") != "REQUIRED":
            return accounted_row("NOT_APPLICABLE", "Optional/informational requirement does not block P2.", [])
        return accounted_row("UNMAPPED", "Required requirement has no P2 mapping, role, module, or policy evidence.", [])

    rows = []
    section_parent = None
    root_parent = None
    for item in source or []:
        row = dict(item)
        state, reason, evidence, metadata = direct_resolve(row)
        row["state"] = state
        row["phase"] = "P2"
        row["accountingState"] = state
        row["accountingReason"] = reason
        if metadata:
            row.update(metadata)
        if evidence:
            row["evidence"] = evidence
        if state in {"DIRECTLY_MAPPED", "CROSS_CUTTING_PASSTHROUGH", "NOT_APPLICABLE"}:
            row["reason"] = reason
        else:
            parent = safe_parent_for(row, section_parent, root_parent)
            if parent:
                row["state"] = "ACCOUNTED_BY_PARENT_MAPPING"
                row["accountingState"] = "ACCOUNTED_BY_PARENT_MAPPING"
                row["parentRequirementId"] = parent.get("requirementId")
                row["rootRequirementId"] = parent.get("rootRequirementId") or parent.get("requirementId")
                row["mappingId"] = parent.get("mappingId")
                row["reason"] = "Atomic requirement accounted by source hierarchy under mapped parent %s; child ID remains downstream-visible." % parent.get("requirementId")
                row["accountingReason"] = row["reason"]
                row["evidence"] = [{"artifact": "requirement-traceability.yaml", "relationship": "SOURCE_HIERARCHY_PARENT", "parentRequirementId": parent.get("requirementId")}]
            else:
                row["reason"] = reason
        rows.append(row)
        if eligible_parent(row):
            section_parent = row
            if row.get("semanticScope") in {"MODULE", "WORKFLOW", "ROLE", "NAVIGATION"} or row.get("requirementType") in {"MODULE", "WORKFLOW", "ROLE", "NAVIGATION"}:
                root_parent = row
    return contract(rows, phase="P2", status="PASS" if not required_failures(rows) else "FAIL")


def enrich_requirement_hierarchy(requirements):
    rows = []
    current_section = None
    current_root = None
    for item in sorted(requirements or [], key=lambda row: row.get("sourceLine") or 0):
        row = dict(item)
        text = row.get("sourceText", "")
        if is_section_heading(text):
            current_section = row.get("requirementId")
        if is_section_heading(text) and is_root_heading(text):
            current_root = current_section
        row.setdefault("sourceSectionRequirementId", current_section)
        row.setdefault("rootRequirementId", current_root or current_section)
        row.setdefault("semanticScope", semantic_scope(text))
        rows.append(row)
    return rows


def accounted_row(state, reason, evidence, mapping=None, passthrough_type=None):
    metadata = {}
    if mapping:
        metadata["mappingId"] = mapping.get("mappingId")
        metadata["canonicalModule"] = mapping.get("canonicalModule")
        metadata["implementationOwner"] = mapping.get("implementationOwner")
    if passthrough_type:
        metadata["passthroughType"] = passthrough_type
    return state, reason, evidence, metadata


def structured_requirement_evidence(customer_requirements, mapped_ids, artifacts):
    result = {}
    mapping_by_id = {item.get("requirementId"): item for item in artifacts.get("canonicalMapping", {}).get("requirementMappings", []) if item.get("requirementId")}
    mapped_role_ids = set()
    for cap in artifacts.get("roleCapabilityMatrix", {}).get("capabilities", []):
        mapped_role_ids.update(cap.get("requirementIds") or [])
    for key in ["capabilities", "workflows", "businessInvariants", "mediaNeeds", "reportingAnalytics", "presentationRequirements", "nonFunctionalRequirements"]:
        for item in customer_requirements.get(key, []) or []:
            if not isinstance(item, dict):
                continue
            ids = [rid for rid in (item.get("requirementIds") or [item.get("id")]) if rid]
            mapped = [rid for rid in ids if rid in mapped_ids or rid in mapped_role_ids]
            if not mapped:
                continue
            texts = structured_texts(item)
            for text in texts:
                mapping = mapping_by_id.get(mapped[0], {})
                result[text] = {
                    "mapping": mapping,
                    "evidence": [{"artifact": "canonical-mapping.yaml" if mapped[0] in mapped_ids else "role-capability-matrix.yaml", "requirementId": mapped[0], "mappingId": mapping.get("mappingId")}],
                }
    return result


def structured_texts(item):
    values = []
    for key in ["action", "object", "statement", "name", "purpose"]:
        value = item.get(key)
        if value:
            values.append(str(value).strip())
    source = item.get("source") if isinstance(item.get("source"), dict) else {}
    if source.get("excerpt"):
        values.append(str(source.get("excerpt")).strip())
    return {value for value in values if value}


def cross_cutting_type(rtype, text):
    lower = (text or "").lower()
    return rtype in {"PRODUCT_LANGUAGE", "NON_PRODUCTION_POLICY"} or (
        rtype in {"UI_REQUIREMENT", "DEMO_DATA", "OTHER"} and any(term in lower for term in ["language", "locale", "demo", "showcase", "responsive", "ui", "ux", "non-production", "no real", "mock"])
    )


def eligible_parent(row):
    if row.get("state") not in {"DIRECTLY_MAPPED", "ACCOUNTED_BY_PARENT_MAPPING"}:
        return False
    if is_atomic_requirement(row):
        return False
    if row.get("requirementType") in {"MODULE", "WORKFLOW", "ROLE", "ROLE_CAPABILITY", "NAVIGATION", "DATA_REQUIREMENT", "STATE_MODEL"}:
        return True
    return row.get("mappingId") and not str(row.get("sourceText", "")).strip().startswith("-")


def safe_parent_for(row, section_parent, root_parent):
    if not is_atomic_requirement(row):
        return None
    candidates = [parent for parent in [section_parent, root_parent] if parent and parent.get("state") in {"DIRECTLY_MAPPED", "ACCOUNTED_BY_PARENT_MAPPING"}]
    if not candidates:
        return None
    parent = candidates[0]
    if strong_parent_evidence(row, parent):
        return parent
    return None


def strong_parent_evidence(row, parent):
    if row.get("sourceSectionRequirementId") and row.get("sourceSectionRequirementId") == parent.get("sourceSectionRequirementId"):
        return True
    if row.get("rootRequirementId") and row.get("rootRequirementId") == parent.get("rootRequirementId"):
        return True
    return False


def is_atomic_requirement(item):
    rtype = item.get("requirementType")
    text = item.get("sourceText", "") or ""
    if rtype in {"STATE_MODEL", "DATA_REQUIREMENT", "SEARCH_FILTER"}:
        return True
    if rtype in {"UI_REQUIREMENT", "DEMO_DATA"} and str(text).strip().startswith(("-", "*")):
        return True
    if rtype == "OTHER" and str(text).strip().startswith(("-", "*")):
        return not any(word in text for word in ["查看", "创建", "编辑", "更新", "审核", "处理", "提交", "访问", "管理", "浏览", "选择", "填写", "取消", "确认", "生成", "can ", "manage", "create", "view", "submit"])
    return False


def implementation_obligations(requirements):
    rows = []
    for item in requirements or []:
        if item.get("criticality") != "REQUIRED" or item.get("state") in {"UNMAPPED", "BLOCKED"}:
            continue
        expected = expected_evidence_for(item.get("requirementType"))
        rows.append({
            "obligationId": stable_obligation_id(item.get("requirementId")),
            "requirementId": item.get("requirementId"),
            "requirementType": item.get("requirementType", "OTHER"),
            "criticality": item.get("criticality", "REQUIRED"),
            "accountingState": item.get("accountingState") or item.get("state"),
            "parentRequirementId": item.get("parentRequirementId"),
            "rootRequirementId": item.get("rootRequirementId"),
            "mappingId": item.get("mappingId"),
            "passthroughType": item.get("passthroughType"),
            "accountingReason": item.get("accountingReason") or item.get("reason"),
            "expectedEvidence": expected,
            "state": "PLANNED",
            "sourceText": item.get("sourceText", ""),
        })
    return rows


def expected_evidence_for(requirement_type_name):
    mapping = {
        "PRODUCT_LANGUAGE": ["LOCALIZATION_CONFIG", "CUSTOMER_VISIBLE_LANGUAGE_RUNTIME"],
        "ROLE": ["ROLE_IDENTITY", "DEMO_ACCOUNT", "ROLE_LANDING"],
        "ROLE_CAPABILITY": ["ROLE_SURFACE", "API_OR_UI_OPERATION"],
        "MODULE": ["MODULE_SOURCE", "ROUTE_OR_NAVIGATION"],
        "WORKFLOW": ["WORKFLOW_SOURCE_OR_SEED"],
        "STATE_MODEL": ["STATE_MODEL_SOURCE_OR_SEED"],
        "DATA_REQUIREMENT": ["PERSISTENCE_OR_FORM_FIELD"],
        "NAVIGATION": ["ROUTE_OR_NAVIGATION"],
        "SEARCH_FILTER": ["SEARCH_FILTER_UI_OR_API"],
        "DEMO_DATA": ["DEMO_SEED_OR_ACCOUNT"],
        "NON_PRODUCTION_POLICY": ["RUNTIME_POLICY"],
        "UI_REQUIREMENT": ["FRONTEND_SOURCE"],
    }
    return mapping.get(requirement_type_name, ["CUSTOMER_SOURCE_EVIDENCE"])


def p3_trace(inputs, artifacts):
    p2_contract = inputs.get("mapping", {}).get("traceabilityContract") or inputs.get("requirements", {}).get("traceabilityContract", {})
    source = p2_contract.get("requirements") or inputs.get("requirements", {}).get("requirementTraceability", [])
    obligations = implementation_obligations(source)
    by_req = {item["requirementId"]: item for item in obligations}

    def resolve(item):
        if item.get("criticality") != "REQUIRED":
            return "NOT_APPLICABLE", "Optional/informational requirement does not block P3.", []
        obligation = by_req.get(item.get("requirementId"))
        if obligation:
            return "PLANNED", "Required requirement has concrete implementation obligation.", [{"artifact": "customer-build-spec.yaml", "obligationId": obligation["obligationId"]}]
        return "UNPLANNED", "Required requirement has no implementation obligation.", []

    phase = phase_trace(source, "P3", resolve)
    artifacts.setdefault("customerBuildSpec", {})["implementationObligations"] = obligations
    artifacts.setdefault("customerBuildSpec", {})["traceabilityContract"] = phase
    artifacts.setdefault("productPlan", {})["traceabilityContract"] = phase
    return phase, obligations


def p4_requirement_coverage(spec, result, plan):
    obligations = spec.get("implementationObligations", [])
    roles = plan.get("roleMaterializationEvidence", {}).get("roles", [])
    role_ids = {role.get("plannedRoleId") or role.get("runtimeRoleId") for role in roles}
    demo_roles = {role.get("plannedRoleId") or role.get("runtimeRoleId") for role in roles if role.get("demoAccount", {}).get("enabled") is True}
    modules = {item.get("id") for item in spec.get("modules", []) if item.get("status") != "DISABLED"}
    rows = []
    for obligation in obligations:
        expected = set(obligation.get("expectedEvidence") or [])
        ok = True
        evidence = []
        if "ROLE_IDENTITY" in expected:
            ok = ok and bool(role_ids)
            evidence.append({"kind": "ROLE_IDENTITY", "count": len(role_ids)})
        if "DEMO_ACCOUNT" in expected:
            ok = ok and bool(demo_roles)
            evidence.append({"kind": "DEMO_ACCOUNT", "count": len(demo_roles)})
        if "MODULE_SOURCE" in expected:
            ok = ok and bool(modules)
            evidence.append({"kind": "MODULE_SOURCE", "count": len(modules)})
        if "LOCALIZATION_CONFIG" in expected:
            ok = ok and bool(spec.get("terminology") or spec.get("uiDna") or spec.get("validationPlan"))
            evidence.append({"kind": "LOCALIZATION_CONFIG", "present": ok})
        if not expected.intersection({"ROLE_IDENTITY", "DEMO_ACCOUNT", "MODULE_SOURCE", "LOCALIZATION_CONFIG"}):
            ok = ok and result.get("materializationLevel") == "TRUE_MATERIALIZER"
            evidence.append({"kind": "TRUE_MATERIALIZER", "present": result.get("materializationLevel")})
        rows.append({
            "obligationId": obligation.get("obligationId"),
            "requirementId": obligation.get("requirementId"),
            "requirementType": obligation.get("requirementType"),
            "criticality": obligation.get("criticality"),
            "expectedEvidence": list(expected),
            "state": "MATERIALIZED" if ok else "NOT_MATERIALIZED",
            "evidence": evidence,
            "reason": "P4 found materialization evidence." if ok else "P4 did not find required materialization evidence.",
        })
    return contract(rows, phase="P4", status="PASS" if not required_failures(rows) else "FAIL")


def role_tokens(text):
    return [token for token in semantic_tokens(text) if len(token) >= 2]


def semantic_tokens(text):
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}|[\u4e00-\u9fff]{2,}", text or "")
    stop = {"system", "module", "role", "user", "功能", "系统", "模块", "角色", "管理"}
    return [token for token in tokens if token.lower() not in stop]


def visible_language_mismatch(locale, visible_text):
    text = visible_text or ""
    if not locale:
        return False
    if locale.lower().startswith("zh"):
        cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
        latin_words = len(re.findall(r"\b[A-Za-z]{4,}\b", text))
        return cjk < 20 and latin_words >= 4
    if locale.lower().startswith("en"):
        latin_words = len(re.findall(r"\b[A-Za-z]{3,}\b", text))
        return latin_words < 5 and bool(text.strip())
    return False
