"""Model client boundary and heuristic compiler for Semantic Blueprint V1."""

import hashlib
import json
import os
import re
import urllib.request
from pathlib import Path

from yaml_io import read_structured


BLUEPRINT_AGENT_VERSION = "2"
BLUEPRINT_SCHEMA_VERSION = "1"
WORKFLOW_VERSION = "2"


class BlueprintModelClient:
    name = "base"

    def generate(self, request):
        raise NotImplementedError

    def repair(self, request, previous_output, findings):
        return self.generate(request)


class FakeBlueprintModelClient(BlueprintModelClient):
    name = "fixture"

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = 0

    @classmethod
    def from_path(cls, path):
        data = read_structured(path)
        return cls(data.get("responses", [data]) if isinstance(data, dict) else [data])

    def generate(self, request):
        if not self.responses:
            return {}
        index = min(self.calls, len(self.responses) - 1)
        self.calls += 1
        return self.responses[index]

    def repair(self, request, previous_output, findings):
        return self.generate(request)


class OpenAICompatibleBlueprintModelClient(BlueprintModelClient):
    name = "openai-compatible"

    def __init__(self, model=None, api_key=None, base_url=None):
        self.model = model or os.environ.get("SEMANTIC_BLUEPRINT_MODEL", "gpt-5-mini")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is required for live Semantic Blueprint mode")

    def generate(self, request):
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": request["systemPrompt"]},
                {"role": "user", "content": request["userPrompt"]},
            ],
            "response_format": {"type": "json_object"},
        }
        http_request = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={"Authorization": "Bearer " + self.api_key, "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(http_request, timeout=120) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return json.loads(payload["choices"][0]["message"]["content"])


class HeuristicBlueprintModelClient(BlueprintModelClient):
    """Deterministic offline Semantic Blueprint compiler.

    This is deliberately generic. It uses document structure, role-like text,
    action/status/data cues, and catalog primitives. It does not encode customer
    benchmark domain nouns.
    """

    name = "heuristic-offline"

    ROLE_HINTS = [
        "role",
        "actor",
        "user",
        "staff",
        "manager",
        "admin",
        "member",
        "customer",
        "operator",
        "agent",
        "owner",
        "reviewer",
        "specialist",
        "clerk",
        "coordinator",
        "管理员",
        "用户",
        "会员",
        "客户",
        "客服",
        "员工",
        "经理",
        "人员",
        "角色",
    ]
    ACTION_HINTS = [
        "create",
        "update",
        "delete",
        "view",
        "list",
        "search",
        "filter",
        "submit",
        "approve",
        "reject",
        "cancel",
        "complete",
        "upload",
        "reply",
        "assign",
        "生成",
        "新增",
        "创建",
        "修改",
        "删除",
        "查看",
        "查询",
        "搜索",
        "筛选",
        "提交",
        "审核",
        "批准",
        "拒绝",
        "取消",
        "完成",
        "上传",
        "回复",
        "分配",
        "统计",
        "购买",
        "支付",
        "归还",
    ]
    STATUS_HINTS = ["status", "state", "pending", "approved", "rejected", "active", "completed", "状态", "待", "已", "中", "完成"]
    FIELD_HINTS = ["name", "date", "time", "amount", "price", "phone", "email", "number", "id", "姓名", "日期", "时间", "金额", "价格", "电话", "编号", "数量", "地址", "备注", "类型", "规格"]
    WORKFLOW_HINTS = ["->", "→", "then", "after", "before", "流程", "步骤", "状态流转", "从", "到", "后"]
    ACTOR_ACTION_MARKERS = [" can ", " may ", " should ", "负责", "可以", "能够"]
    LANGUAGE_HINTS = {
        "zh-CN": ["zh-CN", "中文", "Chinese", "简体中文"],
        "en-US": ["en-US", "English"],
        "fr-FR": ["fr-FR", "French", "français"],
        "es-ES": ["es-ES", "Spanish", "español"],
    }

    def generate(self, request):
        raw_text = request["rawText"]
        sections = parse_sections(raw_text)
        roles = infer_roles(sections, raw_text, self.ROLE_HINTS)
        capabilities, entities, workflows, navigation = build_semantics(sections, roles, request["catalog"], self)
        cross_cutting = cross_cutting_for(raw_text, self)
        product = product_for(raw_text, sections, cross_cutting)
        blueprint = {
            "blueprintVersion": BLUEPRINT_SCHEMA_VERSION,
            "product": product,
            "roles": roles,
            "capabilities": capabilities,
            "entities": entities,
            "workflows": workflows,
            "navigation": navigation,
            "ui": ui_for(capabilities, navigation),
            "demoData": demo_data_for(roles, raw_text),
            "crossCutting": cross_cutting,
            "traceability": traceability_for(sections, capabilities, roles, workflows, cross_cutting),
        }
        return blueprint


def stable_id(prefix, text, index):
    digest = hashlib.sha1((text or str(index)).encode("utf-8")).hexdigest()[:6].upper()
    return "%s-%03d-%s" % (prefix, index, digest)


def slug(text, fallback):
    ascii_text = re.sub(r"[^A-Za-z0-9]+", "_", text or "").strip("_")
    if ascii_text:
        return ascii_text[:48]
    return fallback


def parse_sections(raw_text):
    sections = []
    current = None
    for line_no, line in enumerate(raw_text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        heading = heading_text(stripped)
        if heading:
            current = {
                "sectionId": stable_id("SEC", heading, len(sections) + 1),
                "title": heading[:120],
                "line": line_no,
                "items": [],
            }
            sections.append(current)
            continue
        if current is None:
            current = {"sectionId": stable_id("SEC", "Overview", 1), "title": "Overview", "line": line_no, "items": []}
            sections.append(current)
        current["items"].append({"detailId": stable_id("DET", stripped, line_no), "sourceText": clean_marker(stripped), "line": line_no})
    return sections or [{"sectionId": "SEC-001-EMPTY", "title": "Overview", "line": 1, "items": []}]


def heading_text(stripped):
    if stripped.startswith("#"):
        return stripped.lstrip("#").strip(" ：:")
    if re.match(r"^第?[一二三四五六七八九十0-9]+[、.．)]", stripped):
        return stripped.strip(" ：:")
    if re.match(r"^[A-Z][.)、]\\s+", stripped):
        return stripped[2:].strip(" ：:")
    if len(stripped) <= 40 and not stripped.startswith(("-", "*")) and stripped.endswith(("：", ":")):
        return stripped.strip(" ：:")
    return None


def clean_marker(text):
    return re.sub(r"^[-*+]\s*", "", text).strip()


def infer_roles(sections, raw_text, role_hints):
    candidates = []
    for index, section in enumerate(sections):
        title = clean_marker(section["title"])
        items = section.get("items") or []
        next_section = sections[index + 1] if index + 1 < len(sections) else {}
        candidate = role_candidate_from_section(section, next_section, role_hints)
        if candidate:
            candidates.append(candidate)
        for item in items:
            candidate = role_candidate_from_text(item["sourceText"], role_hints)
            if candidate:
                candidates.append(dict(candidate, sourceSections=[section["sectionId"]], sourceRequirementRefs=[item["detailId"]]))
    if not candidates:
        candidates = ["User", "Administrator"] if "admin" in raw_text.lower() else ["User"]
    roles = []
    seen = set()
    for index, candidate in enumerate(candidates, start=1):
        name = candidate["name"] if isinstance(candidate, dict) else candidate
        role_id = stable_id("ROLE", name, index)
        if normalized(name) in seen:
            continue
        seen.add(normalized(name))
        source_sections = candidate.get("sourceSections") if isinstance(candidate, dict) else source_sections_for_text(sections, name)
        source_requirement_refs = candidate.get("sourceRequirementRefs") if isinstance(candidate, dict) else []
        roles.append(
            {
                "roleId": role_id,
                "name": clean_marker(name)[:80],
                "description": "Role inferred from actor responsibility/access semantics in source requirements.",
                "capabilities": [],
                "authExpectation": {"loginRequired": True, "demoAccountRequired": False},
                "sourceRefs": {"sourceSections": source_sections[:5], "sourceRequirementRefs": source_requirement_refs[:10]},
            }
        )
        if len(roles) >= 8:
            break
    return roles or [{"roleId": "ROLE-001-DEFAULT", "name": "User", "description": "Default user role.", "capabilities": [], "authExpectation": {"loginRequired": True, "demoAccountRequired": False}, "sourceRefs": {"sourceSections": [], "sourceRequirementRefs": []}}]


def role_candidate_from_section(section, next_section, role_hints):
    title = clean_marker(section["title"])
    stripped = strip_enumeration(title)
    items = section.get("items") or []
    source_sections = [section["sectionId"]]
    if looks_like_actor_action_heading(stripped):
        actor = actor_name_from_action_heading(stripped)
        if looks_like_actor_label(actor, role_hints):
            return {"name": actor, "sourceSections": source_sections, "sourceRequirementRefs": [item["detailId"] for item in items[:10]]}
    next_title = clean_marker(next_section.get("title") or "")
    if not items and next_title and actor_name_from_action_heading(next_title) == stripped:
        source_sections.append(next_section.get("sectionId"))
        return {"name": stripped, "sourceSections": source_sections, "sourceRequirementRefs": [item["detailId"] for item in (next_section.get("items") or [])[:10]]}
    if items and looks_like_actor_label(stripped, role_hints):
        return {"name": stripped, "sourceSections": source_sections, "sourceRequirementRefs": [item["detailId"] for item in items[:10]]}
    return None


def role_candidate_from_text(text, role_hints):
    stripped = strip_enumeration(clean_marker(text))
    if not (len(stripped) <= 80 and looks_like_actor_action_heading(stripped)):
        return None
    name = actor_name_from_action_heading(stripped)
    if looks_like_actor_label(name, role_hints):
        return {"name": name, "sourceSections": [], "sourceRequirementRefs": []}
    return None


def strip_enumeration(text):
    text = re.sub(r"^第?[一二三四五六七八九十0-9]+[、.．)]\s*", "", str(text or "")).strip()
    return text.strip(" ：:")


def looks_like_actor_action_heading(text):
    return actor_name_from_action_heading(text) != text


def actor_name_from_action_heading(text):
    text = strip_enumeration(text)
    for marker in [" can ", " may ", " should "]:
        low = text.lower()
        if marker in low:
            return text[: low.index(marker)].strip(" ：:")
    for marker in ["负责", "可以", "能够"]:
        if marker in text and text.index(marker) > 0:
            return text[: text.index(marker)].strip(" ：:")
    return text


def looks_like_actor_label(text, role_hints):
    stripped = strip_enumeration(text)
    if not stripped or len(stripped) > 60:
        return False
    low = stripped.lower()
    if low in {"ui", "ux", "ui ux", "ui/ux", "ui / ux"} or "interface" in low:
        return False
    if any(term in low for term in [" field", " fields", " data", " status", " workflow", " report", " dashboard", " page", " screen"]):
        return False
    if re.search(r"[\u4e00-\u9fff]", stripped):
        if len(stripped) > 12:
            return False
        structural_terms = ["如果", "至少", "不同", "个人中心", "仪表盘", "列表", "详情", "状态", "流程", "场景"]
        if any(term in stripped for term in structural_terms):
            return False
    if any(hint.lower() in low for hint in role_hints):
        return True
    return bool(re.match(r"^[A-Z][A-Za-z0-9 _-]{2,40}$", stripped))


def has_action_responsibilities(items):
    for item in items:
        text = item.get("sourceText", "")
        if any(marker in text.lower() for marker in ["create", "update", "delete", "view", "submit", "approve", "review", "manage"]):
            return True
        if any(marker in text for marker in ["新增", "创建", "修改", "删除", "查看", "查询", "提交", "审批", "批准", "拒绝", "管理", "浏览", "搜索", "筛选"]):
            return True
    return False


def build_semantics(sections, roles, catalog, client):
    catalog_entries = catalog.get("entries", [])
    catalog_ids = {entry.get("moduleId") for entry in catalog_entries}
    capabilities = []
    entities = []
    workflows = []
    navigation = []
    role_ids = [role["roleId"] for role in roles]
    for index, section in enumerate([s for s in sections if s["items"]], start=1):
        details = [detail_for(item, section, client) for item in section["items"]]
        capability_id = stable_id("CAP", section["title"], index)
        entity_id = stable_id("ENT", section["title"], index)
        workflow_items = [item for item in details if item["detailType"] in {"ACTION", "STATUS", "RULE"}]
        page_id = stable_id("PAGE", section["title"], index)
        selected = select_templates(details, catalog_entries, catalog_ids)
        actions = [item["sourceText"] for item in details if item["detailType"] == "ACTION"][:20]
        fields = [item for item in details if item["detailType"] == "FIELD"]
        statuses = [item["sourceText"] for item in details if item["detailType"] == "STATUS"][:20]
        cap_type = capability_type(details, actions, statuses)
        assigned_role_ids, assignment_evidence = roles_for_section(section, details, roles)
        capabilities.append(
            {
                "capabilityId": capability_id,
                "name": section["title"],
                "type": cap_type,
                "description": "Semantic capability grouped from one major source section.",
                "required": True,
                "roles": assigned_role_ids,
                "entities": [entity_id],
                "actions": actions,
                "workflows": [],
                "pages": [page_id],
                "filters": [item["sourceText"] for item in details if "filter" in item["sourceText"].lower() or "筛选" in item["sourceText"] or "查询" in item["sourceText"]][:10],
                "navigation": [stable_id("NAV", section["title"], index)],
                "validationExpectations": ["capability materialized", "atomic details preserved"],
                "templateHints": selected,
                "sourceRefs": {"sourceSections": [section["sectionId"]], "sourceRequirementRefs": [item["detailId"] for item in details]},
                "includedAtomicDetails": details,
                "roleAssignmentEvidence": assignment_evidence,
            }
        )
        entities.append(
            {
                "entityId": entity_id,
                "name": slug(section["title"], "Entity%03d" % index),
                "fields": [{"fieldId": item["detailId"], "name": item["sourceText"][:80], "typeHint": "string", "required": True} for item in fields],
                "relationships": [],
                "lifecycle": {"states": statuses, "initialState": statuses[0] if statuses else "", "terminalStates": statuses[-1:] if statuses else []},
                "sourceRefs": {"sourceSections": [section["sectionId"]], "sourceRequirementRefs": [item["detailId"] for item in details]},
            }
        )
        if workflow_items or statuses:
            workflow_id = stable_id("WF", section["title"], len(workflows) + 1)
            capabilities[-1]["workflows"].append(workflow_id)
            workflows.append(
                {
                    "workflowId": workflow_id,
                    "name": section["title"] + " workflow",
                    "actors": assigned_role_ids or role_ids[:1],
                    "states": statuses or ["requested", "completed"],
                    "transitions": transitions_for(actions, statuses, assigned_role_ids or role_ids[:1]),
                    "effects": [],
                    "relatedEntities": [entity_id],
                    "relatedCapabilities": [capability_id],
                    "sourceRefs": {"sourceSections": [section["sectionId"]], "sourceRequirementRefs": [item["detailId"] for item in workflow_items]},
                }
            )
        navigation.append(
            {
                "roleId": (assigned_role_ids or role_ids[:1])[0],
                "entries": [
                    {
                        "navId": stable_id("NAV", section["title"], index),
                        "label": section["title"][:40],
                        "targetPage": page_id,
                        "routeExpectation": "/" + slug(section["title"], "page-%03d" % index).lower(),
                    }
                ],
            }
        )
    for role in roles:
        role["capabilities"] = [cap["capabilityId"] for cap in capabilities if role["roleId"] in cap.get("roles", [])]
        role["capabilityAssignmentEvidence"] = [
            evidence for cap in capabilities for evidence in cap.get("roleAssignmentEvidence", [])
            if evidence.get("roleId") == role["roleId"]
        ][:20]
    return capabilities, entities, workflows, navigation


def roles_for_section(section, details, roles):
    section_text = " ".join([section.get("title", "")] + [detail.get("sourceText", "") for detail in details])
    assigned = []
    evidence = []
    for role in roles:
        name = role.get("name") or ""
        if not name:
            continue
        matched = False
        if name in section_text:
            matched = True
        else:
            compact_name = normalized(name)
            matched = bool(compact_name and compact_name in normalized(section_text))
        if matched:
            assigned.append(role["roleId"])
            evidence.append({
                "roleId": role["roleId"],
                "sourceSections": [section["sectionId"]],
                "reason": "role name appears in capability source section or action details",
            })
    if assigned:
        return assigned, evidence
    broad = [role for role in roles if role_has_broad_access_evidence(role, section)]
    if broad:
        return [role["roleId"] for role in broad[:1]], [{
            "roleId": broad[0]["roleId"],
            "sourceSections": [section["sectionId"]],
            "reason": "role source responsibilities explicitly describe broad access",
        }]
    return role_ids_with_product_access(roles, section)


def role_has_broad_access_evidence(role, section):
    text = " ".join([role.get("name", ""), role.get("description", ""), " ".join((role.get("sourceRefs") or {}).get("sourceSections", []))])
    return False


def role_ids_with_product_access(roles, section):
    if not roles:
        return [], []
    role = roles[0]
    return [role["roleId"]], [{
        "roleId": role["roleId"],
        "sourceSections": [section["sectionId"]],
        "reason": "unscoped capability assigned to primary actor rather than all roles",
    }]


def detail_for(item, section, client):
    text = item["sourceText"]
    return {
        "detailId": item["detailId"],
        "sourceText": text,
        "detailType": classify_detail(text, client),
        "sourceSectionId": section["sectionId"],
        "sourceLine": item["line"],
    }


def classify_detail(text, client):
    low = text.lower()
    if any(hint in text or hint in low for hint in client.WORKFLOW_HINTS):
        return "RULE"
    if any(hint in text or hint in low for hint in client.ACTION_HINTS):
        return "ACTION"
    if any(hint in text or hint in low for hint in client.STATUS_HINTS) and len(text) <= 40:
        return "STATUS"
    if any(hint in text or hint in low for hint in client.FIELD_HINTS) or len(text) <= 30:
        return "FIELD"
    return "RULE"


def select_templates(details, catalog_entries, catalog_ids):
    detail_types = {item["detailType"] for item in details}
    selected = []
    preferred = []
    if "ACTION" in detail_types or "FIELD" in detail_types:
        preferred.extend(["CATALOG", "DATA_TABLE", "FORM"])
    if "STATUS" in detail_types or "RULE" in detail_types:
        preferred.extend(["TASK", "WORKFLOW_STEPPER", "RESERVATION"])
    if any("upload" in item["sourceText"].lower() or "上传" in item["sourceText"] for item in details):
        preferred.extend(["MEDIA", "FORM"])
    if any("统计" in item["sourceText"] or "dashboard" in item["sourceText"].lower() or "report" in item["sourceText"].lower() for item in details):
        preferred.extend(["DASHBOARD", "DASHBOARD_METRIC"])
    for module_id in preferred:
        if module_id in catalog_ids and module_id not in selected:
            selected.append(module_id)
    if not selected:
        selected = ["DATA_TABLE"] if "DATA_TABLE" in catalog_ids else sorted(catalog_ids)[:1]
    return {
        "templateFamilyIds": selected[:4],
        "uiPatterns": sorted({pattern for entry in catalog_entries if entry.get("moduleId") in selected for pattern in entry.get("supportedUiPatterns", [])}),
        "backendPatterns": sorted({pattern for entry in catalog_entries if entry.get("moduleId") in selected for pattern in entry.get("supportedEntityPatterns", []) + entry.get("supportedWorkflowPatterns", [])}),
        "selectionReason": "Selected from compact catalog by generic detail and workflow cues.",
    }


def capability_type(details, actions, statuses):
    if statuses:
        return "WORKFLOW"
    if any("upload" in item["sourceText"].lower() or "上传" in item["sourceText"] for item in details):
        return "MEDIA"
    if any("统计" in item["sourceText"] or "dashboard" in item["sourceText"].lower() or "report" in item["sourceText"].lower() for item in details):
        return "ANALYTICS"
    return "CRUD" if actions else "OTHER"


def transitions_for(actions, statuses, role_ids):
    if not statuses:
        return [{"from": "requested", "action": action, "to": "completed", "actor": role_ids[0], "guards": [], "effects": []} for action in actions[:5]]
    transitions = []
    for index, status in enumerate(statuses[:-1]):
        transitions.append({"from": status, "action": actions[index] if index < len(actions) else "advance", "to": statuses[index + 1], "actor": role_ids[min(index, len(role_ids) - 1)], "guards": [], "effects": []})
    return transitions


def cross_cutting_for(raw_text, client):
    language = primary_language(raw_text, client)
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    return {
        "productLanguage": language,
        "demoNonProductionPolicies": [line for line in lines if re.search(r"demo|non-production|演示|非生产|测试", line, re.I)],
        "globalUiConstraints": [line for line in lines if re.search(r"responsive|mobile|layout|界面|移动端|响应式", line, re.I)],
        "accessibilityExpectations": [line for line in lines if re.search(r"accessibility|a11y|可访问", line, re.I)],
        "globalRules": [line for line in lines if re.search(r"security|audit|安全|审计", line, re.I)],
    }


def primary_language(raw_text, client):
    for code, hints in client.LANGUAGE_HINTS.items():
        if any(hint.lower() in raw_text.lower() for hint in hints):
            return code
    chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", raw_text))
    ascii_letters = len(re.findall(r"[A-Za-z]", raw_text))
    if chinese_chars > ascii_letters / 4:
        return "zh-CN"
    return "en-US"


def product_for(raw_text, sections, cross_cutting):
    title = next((section["title"] for section in sections if section["title"] != "Overview"), sections[0]["title"])
    return {
        "name": title[:80],
        "description": first_sentence(raw_text)[:240],
        "primaryLanguage": cross_cutting["productLanguage"],
        "productMode": "DEMO",
        "demoPolicy": "Non-production demo data is allowed unless requirements say otherwise.",
    }


def first_sentence(text):
    for line in text.splitlines():
        stripped = line.strip("# \t")
        if stripped:
            return stripped
    return "Customer business system"


def ui_for(capabilities, navigation):
    return {
        "layoutIntent": "role-aware operational interface",
        "pageHierarchy": [{"pageId": page, "name": page, "purpose": "Capability surface"} for cap in capabilities for page in cap.get("pages", [])],
        "reusableUiModules": sorted({pattern for cap in capabilities for pattern in cap.get("templateHints", {}).get("uiPatterns", [])}),
        "dashboardExpectations": ["role scoped summary"] if any(cap.get("type") == "ANALYTICS" for cap in capabilities) else [],
        "responsiveExpectations": ["desktop and mobile usable surfaces"],
    }


def demo_data_for(roles, raw_text):
    required = bool(re.search(r"demo|演示|测试账号|账号", raw_text, re.I))
    return {
        "scenarios": ["representative records for each required capability"],
        "roleAccountExpectations": [{"roleId": role["roleId"], "required": required} for role in roles],
    }


def traceability_for(sections, capabilities, roles, workflows, cross_cutting):
    major_sections = [section for section in sections if section["items"]]
    atomic_refs = []
    for cap in capabilities:
        for detail in cap.get("includedAtomicDetails", []):
            atomic_refs.append({"detailId": detail["detailId"], "parentConstructId": cap["capabilityId"], "sourceSectionId": detail.get("sourceSectionId")})
    return {
        "majorSourceSections": [{"sectionId": section["sectionId"], "title": section["title"]} for section in major_sections],
        "capabilitySourceRefs": [{"capabilityId": cap["capabilityId"], "sourceSections": cap.get("sourceRefs", {}).get("sourceSections", [])} for cap in capabilities],
        "atomicDetailRefs": atomic_refs,
        "compressionEvidence": [{"capabilityId": cap["capabilityId"], "sourceSections": cap.get("sourceRefs", {}).get("sourceSections", []), "includedAtomicDetailCount": len(cap.get("includedAtomicDetails", [])), "rationaleTags": ["same-source-section", "shared-business-surface"]} for cap in capabilities],
        "coverage": {
            "majorRawSectionsTotal": len(major_sections),
            "majorRawSectionsAccounted": len({sec for cap in capabilities for sec in cap.get("sourceRefs", {}).get("sourceSections", [])}),
            "capabilitiesTotal": len(capabilities),
            "atomicDetailsTotal": sum(len(section["items"]) for section in sections),
            "atomicDetailsAccounted": len(atomic_refs),
            "atomicDetailsOrphaned": 0,
            "crossCuttingRequirementsTotal": sum(len(value) if isinstance(value, list) else 1 for value in cross_cutting.values()),
            "crossCuttingRequirementsAccounted": sum(len(value) if isinstance(value, list) else 1 for value in cross_cutting.values()),
        },
    }


def source_sections_for_text(sections, text):
    matches = []
    for section in sections:
        if text in section["title"] or any(text in item["sourceText"] for item in section["items"]):
            matches.append(section["sectionId"])
    return matches[:3]


def normalized(text):
    return re.sub(r"\s+", "", clean_marker(text).lower())
