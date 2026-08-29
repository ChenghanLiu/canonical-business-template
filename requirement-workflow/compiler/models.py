"""Model client boundary for Requirement Compiler V1."""

import json
import os
import re
import urllib.request
from pathlib import Path
import sys

from yaml_io import read_structured


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from traceability_contract import attach_p1_trace


COMPILER_VERSION = "1.2"
WORKFLOW_VERSION = "1"
CONFIDENCE = {"HIGH", "MEDIUM", "LOW"}


class RequirementModelClient:
    name = "base"

    def compile(self, request):
        raise NotImplementedError

    def repair(self, request, previous_output, validation_errors):
        return self.compile(request)


class FakeModelClient(RequirementModelClient):
    name = "fixture"

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = 0

    @classmethod
    def from_path(cls, path):
        data = read_structured(path)
        if isinstance(data, dict) and "responses" in data:
            return cls(data["responses"])
        return cls([data])

    def compile(self, request):
        if not self.responses:
            return {}
        index = min(self.calls, len(self.responses) - 1)
        self.calls += 1
        return self.responses[index]

    def repair(self, request, previous_output, validation_errors):
        return self.compile(request)


class OpenAICompatibleModelClient(RequirementModelClient):
    name = "openai-compatible"

    def __init__(self, model=None, api_key=None, base_url=None):
        self.model = model or os.environ.get("REQUIREMENT_COMPILER_MODEL", "gpt-5-mini")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is required for live Requirement Compiler mode")

    def compile(self, request):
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
        with urllib.request.urlopen(http_request, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
        content = payload["choices"][0]["message"]["content"]
        return json.loads(content)


class HeuristicModelClient(RequirementModelClient):
    """Deterministic offline extractor used when no fixture/live client is supplied.

    It is intentionally conservative and compact. It exists to make the CLI
    useful offline; production-quality extraction can later use the live client
    behind the same boundary.
    """

    name = "heuristic-offline"

    ROLE_PATTERNS = [
        ("ADMIN", ["管理员", "后台", "admin", "administrator"]),
        ("CUSTOMER", ["客户", "用户", "会员", "customer", "member"]),
        ("OPERATOR", ["运营", "操作员", "operator"]),
        ("DELIVERY", ["配送员", "骑手", "courier", "delivery"]),
        ("TECHNICIAN", ["技师", "维修员", "technician", "worker"]),
    ]
    ENTITY_PATTERNS = [
        ("Order", ["订单", "order"]),
        ("Product", ["商品", "产品", "product"]),
        ("Room", ["房间", "room"]),
        ("Equipment", ["设备", "装备", "equipment"]),
        ("Task", ["任务", "工单", "task", "ticket"]),
        ("User", ["用户", "账号", "user", "account"]),
    ]

    def compile(self, request):
        text = request["rawText"]
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        roles = self._roles(text)
        entities = self._entities(text)
        caps = self._capabilities(lines, roles)
        workflows = self._workflows(lines, roles)
        conflicts = self._conflicts(text)
        unresolved = self._unresolved(text, roles)
        assumptions = self._assumptions(text, roles)
        return {
            "system": self._system(text),
            "locale": self._locale(text),
            "actors": roles,
            "capabilities": caps,
            "negativeCapabilities": self._negative_capabilities(lines, roles),
            "entities": entities,
            "workflows": workflows,
            "businessInvariants": self._invariants(lines),
            "nonFunctionalRequirements": self._nfr(lines),
            "technicalConstraints": self._technical(lines),
            "presentationRequirements": self._presentation(lines),
            "mediaNeeds": self._media(lines),
            "reportingAnalytics": self._analytics(lines),
            "explicitExclusions": self._exclusions(lines),
            "integrations": self._integrations(lines),
            "assumptions": assumptions,
            "conflicts": conflicts,
            "unresolvedItems": unresolved,
            "traceability": self._traceability(lines),
        }

    def _system(self, text):
        first = next((line.strip("#：: ") for line in text.splitlines() if line.strip()), "Customer System")
        return {"id": stable_slug(first), "name": first[:80], "domain": "customer requirements", "businessPurpose": first[:160]}

    def _locale(self, text):
        if re.search(r"中文|zh-CN|Chinese", text, re.I):
            return {"primary": "zh-CN", "customerVisibleLanguages": ["zh-CN"]}
        return {"primary": "en-US", "customerVisibleLanguages": ["en-US"]}

    def _roles(self, text):
        roles = []
        for code, words in self.ROLE_PATTERNS:
            if any(word.lower() in text.lower() for word in words):
                roles.append({"id": code, "name": words[0], "goals": ["Perform customer-stated responsibilities."]})
        if "后台" in text and not any(role["id"] == "ADMIN" for role in roles):
            roles.append({"id": "ADMIN", "name": "后台管理员", "goals": ["Manage backend operations."]})
        return roles or [{"id": "USER", "name": "User", "goals": ["Use the requested system."]}]

    def _entities(self, text):
        entities = []
        for name, words in self.ENTITY_PATTERNS:
            if any(word.lower() in text.lower() for word in words):
                entities.append({"id": name, "name": name, "purpose": "Customer-stated business concept."})
        return entities or [{"id": "BusinessItem", "name": "Business item", "purpose": "Primary customer business concept."}]

    def _capabilities(self, lines, roles):
        caps = []
        role_ids = [role["id"] for role in roles]
        for unit in classify_requirement_units(lines, role_ids):
            line = unit["text"]
            if unit["semanticType"] == "HUMAN_ACTION":
                role = unit.get("actor") or role_ids[0]
                rid = req_id("FUNC", len(caps) + 1)
                caps.append({"id": "CAP-" + rid[4:], "actor": role, "action": normalize_action(line), "object": infer_object(line), "dataScope": infer_scope(line), "requirementIds": [rid], "source": source_ref(line)})
        return caps or [{"id": "CAP-FUNC-001", "actor": role_ids[0], "action": "use requested capability", "object": "system", "requirementIds": ["REQ-FUNC-001"]}]

    def _negative_capabilities(self, lines, roles):
        role_ids = [role["id"] for role in roles]
        items = []
        for line in lines:
            if re.search(r"不能|不得|禁止|不允许|cannot|must not|no ", line, re.I):
                role = first_role_for_text(line, role_ids) or role_ids[0]
                items.append({"id": req_id("NEG", len(items) + 1), "actor": role, "prohibition": line, "source": source_ref(line), "confidence": "HIGH"})
        return items

    def _workflows(self, lines, roles):
        flows = []
        for line in lines:
            if "->" in line or "→" in line or re.search(r"提交.*确认|确认.*配送|完成", line):
                parts = [part.strip() for part in re.split(r"->|→", line) if part.strip()]
                flows.append({"id": "WF-%03d" % (len(flows) + 1), "name": "Customer-stated workflow", "actors": [role["id"] for role in roles], "states": parts or ["started", "completed"], "transitions": parts, "requirementIds": [req_id("WF", len(flows) + 1)], "source": source_ref(line)})
        return flows or [{"id": "WF-001", "name": "Primary workflow", "actors": [roles[0]["id"]], "states": ["requested", "completed"], "requirementIds": ["REQ-WF-001"]}]

    def _invariants(self, lines):
        keys = ["不能重复", "不能超卖", "不能为负", "只能看到", "only", "cannot", "double", "owner"]
        return [{"id": req_id("INV", i + 1), "statement": line, "source": source_ref(line)} for i, line in enumerate([line for line in lines if any(k.lower() in line.lower() for k in keys)])]

    def _nfr(self, lines):
        keys = ["响应", "并发", "Docker", "部署", "持久", "安全", "审计", "responsive", "concurrent", "response time"]
        return [{"id": req_id("NFR", i + 1), "statement": line, "source": source_ref(line)} for i, line in enumerate([line for line in lines if any(k.lower() in line.lower() for k in keys)])]

    def _technical(self, lines):
        keys = ["MyBatis", "Spring", "MySQL", "Docker", "Kubernetes", "JPA"]
        return [{"id": req_id("TECH", i + 1), "statement": line, "source": source_ref(line)} for i, line in enumerate([line for line in lines if any(k.lower() in line.lower() for k in keys)])]

    def _presentation(self, lines):
        keys = ["蓝色", "首页", "大图", "中文", "mobile", "responsive", "UI", "界面"]
        return [{"id": req_id("UI", i + 1), "statement": line, "source": source_ref(line)} for i, line in enumerate([line for line in lines if any(k.lower() in line.lower() for k in keys)])]

    def _media(self, lines):
        keys = ["封面", "图片", "头像", "附件", "gallery", "cover", "image", "avatar"]
        return [{"id": req_id("MEDIA", i + 1), "statement": line, "source": source_ref(line)} for i, line in enumerate([line for line in lines if any(k.lower() in line.lower() for k in keys)])]

    def _analytics(self, lines):
        keys = ["统计", "趋势", "报表", "销量", "analytics", "report", "trend"]
        return [{"id": req_id("ANALYTICS", i + 1), "statement": line, "source": source_ref(line)} for i, line in enumerate([line for line in lines if any(k.lower() in line.lower() for k in keys)])]

    def _exclusions(self, lines):
        return [{"id": req_id("EXC", i + 1), "statement": line, "source": source_ref(line)} for i, line in enumerate([line for line in lines if re.search(r"不需要|无需|不要|no real|no public|without", line, re.I)])]

    def _integrations(self, lines):
        keys = ["支付", "短信", "邮件", "地图", "API", "payment", "email", "SMS", "map"]
        return [{"id": req_id("INT", i + 1), "statement": line, "source": source_ref(line)} for i, line in enumerate([line for line in lines if any(k.lower() in line.lower() for k in keys)])]

    def _conflicts(self, text):
        conflicts = []
        low = text.lower()
        if ("所有用户" in text and "只有管理员" in text) or ("all users" in low and "only administrators" in low):
            conflicts.append({"id": "CON-001", "statementA": "Customer text says all users may register.", "statementB": "Customer text also says only administrators may create accounts.", "severity": "HUMAN_REQUIRED"})
        if ("不可退款" in text and "退款" in text) or ("not refundable" in low and "refund" in low):
            conflicts.append({"id": "CON-001", "statementA": "Customer text contains mutually exclusive access or lifecycle wording.", "statementB": "Conflicting requirement must be clarified.", "severity": "HUMAN_REQUIRED"})
        return conflicts

    def _unresolved(self, text, roles):
        unresolved = []
        role_ids = [role["id"] for role in roles]
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        for unit in classify_requirement_units(lines, role_ids):
            if unit["semanticType"] != "HUMAN_ACTION":
                continue
            text_requires_clarification = unit["actor"] is None and (unit["critical"] or unit["ambiguousOwnership"])
            if not text_requires_clarification:
                continue
            unresolved.append({
                "id": "UNR-%03d" % (len(unresolved) + 1),
                "question": "Which actor owns the referenced critical action?",
                "severity": "HUMAN_REQUIRED",
                "requirementId": unit["requirementId"],
                "sourceText": unit["text"],
                "semanticType": unit["semanticType"],
                "criticalAction": normalize_action(unit["text"]),
                "actorResolutionStatus": "UNRESOLVED",
                "reason": "classified critical human action has no same-line or section actor",
            })
        if not unresolved and not roles:
            for unit in classify_requirement_units(lines, []):
                if unit["semanticType"] == "HUMAN_ACTION" and re.search(r"相关人员|处理人员|staff|operator", unit["text"], re.I):
                    unresolved.append({
                        "id": "UNR-001",
                        "question": "Which actor owns the referenced staff action?",
                        "severity": "HUMAN_REQUIRED",
                        "requirementId": unit["requirementId"],
                        "sourceText": unit["text"],
                        "semanticType": unit["semanticType"],
                        "criticalAction": normalize_action(unit["text"]),
                        "actorResolutionStatus": "UNRESOLVED",
                        "reason": "staff-like action has no recognized actor set",
                    })
                    break
        return unresolved

    def _assumptions(self, text, roles):
        assumptions = []
        if "后台" in text and any(role["id"] == "ADMIN" for role in roles):
            assumptions.append({"id": "ASM-001", "statement": "后台 represents an administrative actor.", "reason": "Common customer wording for admin backend.", "affectedRequirementIds": ["REQ-ROLE-001"], "confidence": "HIGH", "blocking": False})
        return assumptions

    def _traceability(self, lines):
        return [{"sourceId": "SRC-%03d" % (i + 1), "excerpt": line[:160], "line": i + 1} for i, line in enumerate(lines)]


def req_id(kind, index):
    return "REQ-%s-%03d" % (kind, index)


def stable_slug(text):
    value = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return value[:48] or "customer-system"


def first_role_for_text(text, role_ids):
    low = text.lower()
    role_words = {
        "ADMIN": ["管理员", "后台", "admin"],
        "CUSTOMER": ["客户", "用户", "会员", "customer", "member"],
        "OPERATOR": ["运营", "operator"],
        "DELIVERY": ["配送", "courier", "delivery"],
        "TECHNICIAN": ["技师", "technician", "worker"],
    }
    for role_id in role_ids:
        if any(word.lower() in low for word in role_words.get(role_id, [role_id])):
            return role_id
    return None


ACTION_VERBS = [
    "创建", "提交", "管理", "查看", "完成", "确认", "审核", "上传", "下单", "退款", "批准",
    "处理", "更新", "编辑", "取消", "删除", "发起", "决定", "访问", "筛选", "选择", "填写",
    "create", "manage", "view", "complete", "approve", "upload", "submit", "confirm",
    "process", "update", "edit", "delete", "cancel",
]

DATA_CONTEXT_PATTERNS = [
    r"至少包含[:：]?$",
    r"需要包含[:：]?",
    r"包含[:：]?$",
    r"包括[:：]?$",
    r"字段[:：]?$",
    r"字段包括[:：]?$",
    r"信息包括[:：]?$",
    r"展示[:：]?$",
    r"需要展示[:：]?$",
    r"至少展示[:：]?$",
    r"至少支持[:：]?$",
    r"至少需要",
    r"状态[:：]$",
    r"类型示例[:：]?$",
    r"类别示例[:：]?$",
    r"示例[:：]?$",
    r"navigation[:：]?$",
    r"filters?[:：]?$",
    r"examples?[:：]?$",
    r"includes?[:：]?$",
]


def classify_requirement_units(lines, role_ids):
    units = []
    current_actor = None
    data_context = False
    for index, raw_line in enumerate(lines, 1):
        line = raw_line.strip()
        bare = normalize_action(line)
        explicit_actor = first_role_for_text(line, role_ids)
        section_actor = actor_from_section_lead(line, role_ids) or actor_from_role_heading(line, role_ids)
        if section_actor:
            current_actor = section_actor
        ambiguous_ownership = bool(re.search(r"unclear|who owns|which actor|related staff|相关人员|处理人员|谁|待定|不确定", line, re.I))
        semantic_type = classify_semantic_type(line, data_context, ambiguous_ownership=ambiguous_ownership)
        actor = explicit_actor or (current_actor if semantic_type == "HUMAN_ACTION" else None)
        units.append({
            "requirementId": req_id("UNIT", index),
            "text": line,
            "normalizedText": bare,
            "semanticType": semantic_type,
            "actor": actor,
            "actorSource": "SAME_LINE" if explicit_actor else "SECTION_CONTEXT" if actor else None,
            "critical": semantic_type == "HUMAN_ACTION" and has_action_verb(line),
            "ambiguousOwnership": ambiguous_ownership,
            "dataContext": data_context,
        })
        if is_data_context_lead(line):
            data_context = True
        elif data_context and is_bullet(line):
            data_context = True
        else:
            data_context = False
        if is_major_heading(line) and section_actor:
            current_actor = section_actor
    return units


def classify_semantic_type(line, data_context=False, ambiguous_ownership=False):
    bare = normalize_action(line)
    low = bare.lower()
    if not bare or re.match(r"^-+$", bare) or is_major_heading(bare):
        return "OTHER"
    if is_system_title(bare):
        return "OTHER"
    if re.match(r"^(系统|system)\b", bare, re.I) or bare.startswith("系统"):
        return "DISPLAY_REQUIREMENT" if re.search(r"展示|display|show|list", bare, re.I) else "SYSTEM_ACTION"
    if data_context and is_bullet(line):
        if has_action_verb(bare):
            return "DISPLAY_REQUIREMENT"
        return "DATA_FIELD"
    if is_data_context_lead(bare):
        return "DATA_REQUIREMENT"
    if is_state_or_outcome(bare):
        return "STATE_TRANSITION"
    if ambiguous_ownership:
        return "HUMAN_ACTION"
    if has_action_verb(bare):
        return "HUMAN_ACTION"
    if re.search(r"owner|assignee|负责人|开始日期|完成日期|状态|客户|设备|项目名称|start date|status", low, re.I):
        return "DATA_FIELD"
    return "OTHER"


def is_bullet(line):
    return bool(re.match(r"^[-*]\s+", line.strip()))


def is_data_context_lead(line):
    bare = normalize_action(line)
    return any(re.search(pattern, bare, re.I) for pattern in DATA_CONTEXT_PATTERNS)


def is_major_heading(line):
    bare = normalize_action(line)
    return bool(re.match(r"^([A-Z]\.|\d+\.|#+\s)", bare))


def is_state_or_outcome(line):
    return bool(re.search(r"(后|after).*(可进入|可以恢复|形成|恢复|更新|becomes?|enter|return to)", line, re.I) or re.search(r"^(可租|已完成|待处理|处理中|维修中|停用|已取消|已逾期|待归还确认)$", line))


def is_system_title(line):
    return bool(re.search(r"(系统|平台|service)$", line, re.I) and not re.search(r"可以|需要|must|can|may|should", line, re.I))


def has_action_verb(line):
    return any(verb.lower() in line.lower() for verb in ACTION_VERBS)


def actor_from_section_lead(line, role_ids):
    if not re.search(r"(可以|主要能力|may|can|is able to)[:：]?$", line, re.I):
        return None
    return first_role_for_text(line, role_ids)


def actor_from_role_heading(line, role_ids):
    bare = normalize_action(line)
    match = re.match(r"^\d+\.\s*(.+)$", bare)
    if not match:
        return None
    return first_role_for_text(match.group(1), role_ids)


def normalize_action(line):
    return re.sub(r"\s+", " ", line).strip(" -。.;")


def infer_object(line):
    for word in ["订单", "商品", "房间", "设备", "任务", "工单", "order", "product", "room", "equipment", "task"]:
        if word.lower() in line.lower():
            return word
    return "business object"


def infer_scope(line):
    if "分配" in line or "assigned" in line.lower():
        return "ASSIGNED"
    if "自己" in line or "own" in line.lower():
        return "OWN"
    if "所有" in line or "all" in line.lower():
        return "ALL"
    return "UNSPECIFIED"


def source_ref(line):
    return {"excerpt": line[:160]}
