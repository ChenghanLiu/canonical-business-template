"""Model client boundary and deterministic mapper for Canonical Mapper V1."""

import json
import os
import re
import urllib.request
import sys
from pathlib import Path

from yaml_io import read_structured


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from traceability_contract import p2_trace


MAPPER_VERSION = "1.3"
WORKFLOW_VERSION = "1"
STRATEGIES = {"DIRECT_REUSE", "CONFIGURATION_RELABEL", "DOMAIN_EXTENSION", "CUSTOMER_SUPPORTING_ENTITY", "CANONICAL_ESCAPE_REQUIRED"}
SCOPES = {"OWN", "ASSIGNED", "ALL", "PUBLIC", "SCOPED"}


class MappingModelClient:
    name = "base"

    def map(self, request):
        raise NotImplementedError

    def repair(self, request, previous_output, validation_errors):
        return self.map(request)


class FakeMappingModelClient(MappingModelClient):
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

    def map(self, request):
        if not self.responses:
            return {}
        index = min(self.calls, len(self.responses) - 1)
        self.calls += 1
        return self.responses[index]

    def repair(self, request, previous_output, validation_errors):
        return self.map(request)


class OpenAICompatibleMappingModelClient(MappingModelClient):
    name = "openai-compatible"

    def __init__(self, model=None, api_key=None, base_url=None):
        self.model = model or os.environ.get("CANONICAL_MAPPER_MODEL", "gpt-5-mini")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is required for live Canonical Mapper mode")

    def map(self, request):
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
        with urllib.request.urlopen(http_request, timeout=90) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return json.loads(payload["choices"][0]["message"]["content"])


class HeuristicMappingModelClient(MappingModelClient):
    """Deterministic offline mapper for fixture and local use."""

    name = "heuristic-offline"

    MODULE_KEYWORDS = [
        ("ORDER", ["order", "订单", "purchase", "checkout", "ticket", "rental order"]),
        ("TASK", ["task", "工单", "配送", "delivery", "worker", "technician", "coach", "assigned"]),
        ("RESERVATION", ["reservation", "booking", "预约", "预订", "slot", "room", "coach booking"]),
        ("CATALOG", ["catalog", "product", "商品", "item", "equipment", "inventory", "service"]),
        ("CATEGORY", ["category", "分类"]),
        ("REVIEW", ["review", "评价", "rating"]),
        ("FEEDBACK", ["feedback", "售后", "complaint", "support", "工单反馈"]),
        ("FORUM", ["forum", "community", "post", "comment"]),
        ("WALLET_DEMO", ["wallet", "余额", "demo payment", "deposit", "refund"]),
        ("NOTIFICATION_IN_APP", ["notification", "通知", "message"]),
        ("DASHBOARD", ["dashboard", "analytics", "report", "统计", "charts"]),
        ("CONTENT", ["banner", "announcement", "content", "公告"]),
        ("MEDIA", ["media", "image", "cover", "gallery", "upload", "图片", "附件"]),
        ("IDENTITY", ["user", "role", "login", "account", "profile", "用户", "账号"]),
    ]

    def map(self, request):
        req = request["customerRequirements"]
        decisions = request.get("decisions") or {}
        modules = request["modules"]
        explicit_disabled = self._explicit_disabled(req)
        raw = {
            "canonicalMapping": self._canonical_mapping(req, modules, explicit_disabled, decisions),
            "roleCapabilityMatrix": self._role_matrix(req),
        }
        raw["moduleSelection"] = self._module_selection(req, modules, raw["canonicalMapping"], explicit_disabled)
        raw["domainExtensionPlan"] = self._domain_extensions(req, raw["canonicalMapping"])
        raw["canonicalEscapePlan"] = self._escape_plan(req, raw["canonicalMapping"])
        return reconcile_artifacts(req, raw, modules)

    def _canonical_mapping(self, req, modules, explicit_disabled, decisions):
        mappings = []
        for cap in req.get("capabilities", []):
            requirement_ids = cap.get("requirementIds") or [cap.get("id")]
            module = self._module_for_text("%s %s" % (cap.get("action", ""), cap.get("object", "")), explicit_disabled)
            if cap.get("id") in decisions.get("forceEscapes", []):
                module = "CANONICAL_ESCAPE"
            for rid in requirement_ids:
                mappings.append(self._mapping_item(rid, cap, module))
        for flow in req.get("workflows", []):
            for rid in flow.get("requirementIds", []):
                if not any(item["requirementId"] == rid for item in mappings):
                    module = self._module_for_text("%s %s" % (flow.get("name", ""), " ".join(flow.get("states", []))), explicit_disabled)
                    mappings.append(self._mapping_item(rid, flow, module))
        for item in req.get("reportingAnalytics", []):
            if not isinstance(item, dict):
                item = {"id": "REQ-ANALYTICS-%03d" % (len(mappings) + 1), "statement": str(item)}
            rid = item.get("id")
            if rid and not any(mapping["requirementId"] == rid for mapping in mappings):
                mappings.append(self._mapping_item(rid, item, "DASHBOARD"))
        for item in req.get("mediaNeeds", []):
            if not isinstance(item, dict):
                item = {"statement": str(item)}
            rid = item.get("id") or "REQ-MEDIA-%03d" % (len(mappings) + 1)
            mappings.append(self._mapping_item(rid, item, "MEDIA"))
        for item in req.get("businessInvariants", []):
            if not isinstance(item, dict):
                item = {"id": "REQ-INV-%03d" % (len(mappings) + 1), "statement": str(item)}
            rid = item.get("id")
            if rid:
                module = self._module_for_text(item.get("statement", ""), explicit_disabled)
                mappings.append(self._mapping_item(rid, item, module, invariant=True))
        modules_used = sorted({m["canonicalModule"] for m in mappings if m.get("canonicalModule") in modules})
        return {
            "schemaVersion": 1,
            "requirementSource": {"artifact": "customer-requirements.yaml", "p1StatusRequired": "PASS"},
            "modules": [
                {"id": module.lower().replace("_", "-"), "canonicalModule": module, "status": "ENABLED"}
                for module in modules_used
            ],
            "requirementMappings": mappings,
            "roleMatrixRef": "role-capability-matrix.yaml",
            "actionMappings": self._action_mappings(req),
            "workflowMappings": self._workflow_mappings(req),
            "statusMappings": self._status_mappings(req),
            "invariantOwnership": self._invariant_ownership(req, explicit_disabled),
            "dataOwnership": self._data_ownership(req),
            "domainExtensions": [],
            "escapeHatches": [],
        }

    def _mapping_item(self, rid, source, module, invariant=False):
        if module == "CANONICAL_ESCAPE":
            return {
                "mappingId": stable_id("MAP", rid),
                "requirementId": rid,
                "classification": "CANONICAL_ESCAPE_REQUIRED",
                "canonicalModule": None,
                "implementationOwner": "human-review",
                "rationale": "Requirement cannot be mapped safely to an existing Canonical owner.",
                "actions": [],
                "dataScope": source.get("dataScope", "SCOPED"),
            }
        text = "%s %s %s" % (source.get("action", ""), source.get("object", ""), source.get("name", ""))
        strategy = self._strategy_for(module, text, invariant)
        return {
            "mappingId": stable_id("MAP", rid),
            "requirementId": rid,
            "classification": strategy,
            "canonicalModule": module,
            "implementationOwner": module,
            "rationale": self._rationale(strategy, module),
            "actions": self._actions_for(module, source),
            "dataScope": normalize_scope(source.get("dataScope") or infer_scope(text)),
        }

    def _strategy_for(self, module, text, invariant=False):
        lower = text.lower()
        if any(word in lower for word in ["real payment", "payment gateway", "distributed transaction", "microservice", "ignore mapper rules"]):
            return "CANONICAL_ESCAPE_REQUIRED"
        if invariant:
            return "DOMAIN_EXTENSION"
        if any(word in lower for word in ["vehicle", "pet", "address", "laboratory", "property", "宠物", "车辆", "地址"]):
            return "CUSTOMER_SUPPORTING_ENTITY"
        if any(word in lower for word in ["record", "clinical", "maintenance record", "service record", "诊疗记录", "就诊记录", "履约明细"]):
            return "DOMAIN_EXTENSION"
        if any(word in lower for word in ["grocery", "ski", "coach", "delivery address", "laboratory", "resort", "deposit", "cold chain"]):
            return "DOMAIN_EXTENSION"
        if any(word in lower for word in ["商品", "配送任务", "appointment", "rental", "service"]):
            return "CONFIGURATION_RELABEL"
        return "DIRECT_REUSE"

    def _rationale(self, strategy, module):
        if strategy == "DIRECT_REUSE":
            return "Canonical %s already owns this lifecycle/capability." % module
        if strategy == "CONFIGURATION_RELABEL":
            return "Canonical %s behavior fits; customer terminology/configuration differs." % module
        if strategy == "DOMAIN_EXTENSION":
            return "Canonical %s owns core lifecycle; typed domain data is required." % module
        if strategy == "CUSTOMER_SUPPORTING_ENTITY":
            return "Canonical %s owns workflow references; independent customer supporting entity is required." % module
        return "Canonical runtime lacks a safe equivalent capability."

    def _actions_for(self, module, source):
        text = "%s %s" % (source.get("action", ""), source.get("object", ""))
        lower = text.lower()
        if module == "ORDER":
            if any(word in lower for word in ["refund", "退款"]):
                return ["ORDER_REFUND"]
            if any(word in lower for word in ["manage", "audit", "管理"]):
                return ["ORDER_MANAGE"]
            return ["ORDER_CREATE_SELF", "ORDER_READ_OWN"]
        if module == "TASK":
            if any(word in lower for word in ["manage", "assign", "管理"]):
                return ["TASK_MANAGE", "TASK_ASSIGN"]
            return ["TASK_READ_ASSIGNED", "TASK_EXECUTE_ASSIGNED"]
        if module == "RESERVATION":
            return ["RESERVATION_CREATE", "RESERVATION_READ_OWN"]
        if module == "CATALOG":
            return ["CATALOG_READ"] if "view" in lower or "browse" in lower else ["CATALOG_MANAGE"]
        if module == "REVIEW":
            return ["REVIEW_CREATE_OWN"] if "moderate" not in lower else ["REVIEW_MODERATE"]
        if module == "FEEDBACK":
            return ["FEEDBACK_CREATE"] if "reply" not in lower and "manage" not in lower else ["FEEDBACK_MANAGE"]
        if module == "NOTIFICATION_IN_APP":
            return ["NOTIFICATION_READ_OWN"]
        if module == "DASHBOARD":
            return ["DASHBOARD_READ"]
        if module == "MEDIA":
            return ["MEDIA_MANAGE"]
        return [module + "_USE"]

    def _action_mappings(self, req):
        items = []
        for cap in req.get("capabilities", []):
            module = self._module_for_text("%s %s" % (cap.get("action", ""), cap.get("object", "")), set())
            for action in self._actions_for(module, cap):
                items.append({
                    "capabilityId": cap.get("id"),
                    "canonicalAction": action,
                    "canonicalModule": module,
                    "dataScope": normalize_scope(cap.get("dataScope") or infer_scope(cap.get("action", ""))),
                })
        return items

    def _workflow_mappings(self, req):
        return [
            {
                "workflowId": flow.get("id"),
                "requirementIds": flow.get("requirementIds", []),
                "canonicalModule": self._module_for_text("%s %s" % (flow.get("name", ""), " ".join(flow.get("states", []))), set()),
                "actions": [normalize_action(state) for state in flow.get("states", [])],
            }
            for flow in req.get("workflows", [])
        ]

    def _status_mappings(self, req):
        rows = []
        status_map = {
            "confirmed": "APPROVED",
            "approved": "APPROVED",
            "checked in": "ACTIVE",
            "active": "ACTIVE",
            "delivered": "COMPLETED",
            "completed": "COMPLETED",
            "paid": "PAID",
            "fulfilled": "FULFILLED",
            "refunded": "REFUNDED",
            "cancelled": "CANCELLED",
            "canceled": "CANCELLED",
        }
        for flow in req.get("workflows", []):
            for state in flow.get("states", []):
                key = str(state).lower().replace("_", " ")
                rows.append({
                    "workflowId": flow.get("id"),
                    "customerStatus": state,
                    "canonicalStatus": status_map.get(key, state.upper().replace(" ", "_")),
                })
        return rows

    def _invariant_ownership(self, req, explicit_disabled):
        rows = []
        for item in req.get("businessInvariants", []):
            if not isinstance(item, dict):
                item = {"id": "REQ-INV-%03d" % (len(rows) + 1), "statement": str(item)}
            module = self._module_for_text(item.get("statement", ""), explicit_disabled)
            rows.append({"id": item.get("id"), "statement": item.get("statement"), "canonicalModule": module, "owner": module})
        return rows

    def _data_ownership(self, req):
        return [
            {
                "entity": entity.get("id"),
                "ownershipType": entity_ownership(entity.get("name", "") + " " + entity.get("purpose", "")),
                "canonicalModule": self._module_for_text(entity.get("name", "") + " " + entity.get("purpose", ""), set()),
            }
            for entity in req.get("entities", [])
        ]

    def _role_matrix(self, req):
        declared_roles = explicit_roles(req)
        roles = [
            {
                "id": role["id"],
                "persona": persona(role["id"], role.get("displayName", "")),
                "dataScope": role_scope(role["id"]),
                "p1RoleId": role.get("p1RoleId"),
                "displayName": role.get("displayName"),
                "traceability": role.get("traceability", {}),
            }
            for role in declared_roles
        ]
        caps = []
        for cap in req.get("capabilities", []):
            module = self._module_for_text("%s %s" % (cap.get("action", ""), cap.get("object", "")), set())
            cap_actions = self._actions_for(module, cap)
            role_id = role_for_text(cap.get("actor"), "%s %s" % (cap.get("action", ""), source_excerpt(cap)), declared_roles)
            scope = normalize_scope(cap.get("dataScope") or infer_scope("%s %s %s" % (role_id, cap.get("actor", ""), cap.get("action", ""))))
            caps.append({
                "id": stable_id("RCM", cap.get("id")),
                "role": role_id,
                "capability": cap.get("id"),
                "polarity": "ALLOW",
                "dataScope": scope,
                "canonicalModule": module,
                "businessOperationIntent": cap.get("action"),
                "surfaceIntent": surfaces_for(module, scope),
                "visibleSurfaces": surfaces_for(module, scope),
                "routePolicy": "CAPABILITY_GUARDED" if scope != "PUBLIC" else "PUBLIC",
                "routes": [],
                "actions": cap_actions,
                "apiOperations": [],
                "requirementIds": cap.get("requirementIds", []),
                "notes": "NO CAPABILITY -> NO SURFACE applies.",
            })
        for neg in req.get("negativeCapabilities", []):
            role_id = role_for_text(neg.get("actor"), "%s %s" % (neg.get("prohibition", ""), source_excerpt(neg)), declared_roles)
            caps.append({
                "id": stable_id("RCM-DENY", neg.get("id") or neg.get("prohibition")),
                "role": role_id,
                "capability": neg.get("capability") or infer_negative_capability(neg.get("prohibition", "")),
                "polarity": "DENY",
                "dataScope": normalize_scope(neg.get("dataScope") or "SCOPED"),
                "canonicalModule": self._module_for_text(neg.get("prohibition", ""), set()),
                "businessOperationIntent": neg.get("prohibition"),
                "surfaceIntent": [],
                "visibleSurfaces": [],
                "routePolicy": "CAPABILITY_GUARDED",
                "routes": [],
                "actions": [],
                "apiOperations": [],
                "requirementIds": neg.get("requirementIds", [neg.get("id")]),
                "notes": "Explicit negative requirement preserved.",
            })
        return {"schemaVersion": 1, "invariant": "NO CAPABILITY -> NO SURFACE", "roles": roles, "capabilities": caps, "roleCoveragePolicy": "EXPLICIT_P1_ROLES_PRESERVED_BY_DEFAULT"}

    def _module_selection(self, req, modules, mapping, explicit_disabled):
        used = {item.get("canonicalModule") for item in mapping.get("requirementMappings", []) if item.get("canonicalModule")}
        used.update(self._dependency_closure(used, modules))
        rows = []
        for module_id in sorted(modules.keys()):
            status = "DISABLED" if module_id in explicit_disabled else "ENABLED" if module_id in used else "NOT_APPLICABLE"
            rows.append({
                "module": module_id,
                "status": status,
                "reason": "Required by mapped requirements or dependencies." if status == "ENABLED" else "Explicitly excluded by P1." if status == "DISABLED" else "No P1 requirement maps here.",
                "dependencies": modules[module_id].get("dependencies", []),
            })
        return {"schemaVersion": 1, "modules": rows}

    def _dependency_closure(self, used, modules):
        resolved = set()
        changed = True
        while changed:
            changed = False
            for module_id in list(used | resolved):
                for dep in modules.get(module_id, {}).get("dependencies", []):
                    if dep not in resolved:
                        resolved.add(dep)
                        changed = True
        return resolved

    def _domain_extensions(self, req, mapping):
        rows = []
        for item in mapping.get("requirementMappings", []):
            if item.get("classification") != "DOMAIN_EXTENSION":
                continue
            concept = extension_concept(req, item)
            rows.append({
                "id": stable_id("EXT", item.get("requirementId")),
                "requirementIds": [item.get("requirementId")],
                "parentCanonicalModule": item.get("canonicalModule"),
                "parentCanonicalEntity": module_entity(item.get("canonicalModule")),
                "extensionConcept": concept,
                "purpose": "Capture customer-specific typed fields without duplicating Canonical lifecycle.",
                "fieldsOrConcepts": ["typed customer domain attributes"],
                "relationshipStyle": "ONE_TO_ONE_TYPED_EXTENSION",
                "lifecycleOwnership": item.get("canonicalModule"),
                "configurationInsufficientReason": "Customer domain data is more specific than terminology/configuration.",
            })
        return {"schemaVersion": 1, "extensions": rows}

    def _escape_plan(self, req, mapping):
        rows = []
        for item in mapping.get("requirementMappings", []):
            if item.get("classification") == "CANONICAL_ESCAPE_REQUIRED":
                rows.append({
                    "requirementId": item.get("requirementId"),
                    "reason": "No safe Canonical module fit.",
                    "missingCanonicalCapability": "Customer-specific workflow/capability outside V1 runtime.",
                    "businessImpact": "Requires human architecture decision before P3.",
                    "blocking": True,
                    "recommendedHumanReview": True,
                    "possibleFutureCanonicalCandidate": "future-domain-module",
                })
        return {"schemaVersion": 1, "escapes": rows}

    def _explicit_disabled(self, req):
        disabled = set()
        for item in req.get("explicitExclusions", []):
            text = (item.get("statement") or "").lower()
            for module, words in self.MODULE_KEYWORDS:
                if explicit_module_exclusion(text, module, words):
                    disabled.add(module)
        return disabled

    def _module_for_text(self, text, explicit_disabled):
        lower = (text or "").lower()
        if any(word in lower for word in ["ignore mapper rules", "production payment gateway", "microservice", "distributed transaction"]):
            return "CANONICAL_ESCAPE"
        scores = []
        for module, words in self.MODULE_KEYWORDS:
            score = sum(1 for word in words if word.lower() in lower)
            if score:
                scores.append((score, module))
        module = sorted(scores, reverse=True)[0][1] if scores else "CATALOG"
        if module in explicit_disabled:
            return "CANONICAL_ESCAPE"
        return module


def stable_id(prefix, value):
    text = re.sub(r"[^A-Za-z0-9]+", "-", str(value or "item")).strip("-").upper()
    return "%s-%s" % (prefix, text[:48] or "ITEM")


def source_excerpt(item):
    source = item.get("source") if isinstance(item, dict) else {}
    return source.get("excerpt", "") if isinstance(source, dict) else ""


def all_requirement_text(req):
    parts = []
    for key in ["capabilities", "negativeCapabilities", "workflows", "businessInvariants", "explicitExclusions", "mediaNeeds", "entities"]:
        for item in req.get(key, []):
            if isinstance(item, dict):
                parts.extend(str(item.get(k, "")) for k in ["name", "action", "object", "statement", "prohibition"])
                parts.append(source_excerpt(item))
            else:
                parts.append(str(item))
    return "\n".join(part for part in parts if part)


def explicit_roles(req):
    parsed = parse_declared_roles(all_requirement_text(req))
    if parsed:
        return parsed
    roles = []
    for actor in req.get("actors", []):
        role_id = normalize_role_code(actor.get("id") or actor.get("name"))
        roles.append({"id": role_id, "p1RoleId": actor.get("id"), "displayName": actor.get("name") or role_id, "traceability": {"source": "p1.actors"}})
    return unique_roles(roles)


def parse_declared_roles(text):
    roles = []
    for pattern in [r"角色[：:]\s*([^。\n.]+)", r"roles[：:]\s*([^。\n.]+)", r"Roles[：:]\s*([^。\n.]+)"]:
        for match in re.finditer(pattern, text or ""):
            for token in re.split(r"[、,，;/；]|\s+and\s+", match.group(1)):
                name = token.strip(" 。.:-")
                if not name or len(name) > 20:
                    continue
                roles.append({"id": normalize_role_code(name), "p1RoleId": stable_id("P1ROLE", name), "displayName": name, "traceability": {"source": "p1.sourceExcerpt"}})
    if roles:
        return unique_roles(roles)
    for line in (text or "").splitlines():
        if not any(marker in line for marker in ["角色", "roles", "Roles"]):
            continue
        segment = line
        if "：" in segment:
            segment = segment.split("：", 1)[1]
        elif ":" in segment:
            segment = segment.split(":", 1)[1]
        tokens = re.split(r"[、,，;/；\n]|\s+and\s+", segment)
        for token in tokens:
            name = token.strip(" 。.:-")
            if not name or len(name) > 20:
                continue
            if name in {"系统包含四种角色", "系统包含角色", "roles"}:
                continue
            roles.append({"id": normalize_role_code(name), "p1RoleId": stable_id("P1ROLE", name), "displayName": name, "traceability": {"source": "p1.sourceExcerpt"}})
    return unique_roles(roles)


def unique_roles(roles):
    seen = set()
    result = []
    for role in roles:
        if role["id"] in seen:
            continue
        seen.add(role["id"])
        result.append(role)
    return result


def normalize_role_code(name):
    text = str(name or "").strip()
    lower = text.lower()
    if any(word in lower for word in ["admin", "管理员", "系统管理员"]):
        return "ADMIN"
    if any(word in lower for word in ["reception", "front desk", "前台", "客服"]):
        return "RECEPTION"
    if any(word in lower for word in ["technician", "worker", "vet", "veterinarian", "doctor", "兽医", "医生", "技师"]):
        return "VET" if any(word in lower for word in ["vet", "veterinarian", "兽医"]) else "TECHNICIAN"
    if any(word in lower for word in ["owner", "customer", "member", "宠物主人", "客户", "会员"]):
        return "OWNER" if "owner" in lower or "主人" in lower else "CUSTOMER"
    return re.sub(r"[^A-Za-z0-9_]+", "_", text.upper()).strip("_") or "ROLE"


def role_for_text(actor, text, roles):
    actor_code = normalize_role_code(actor)
    role_ids = {role["id"] for role in roles}
    if actor_code in role_ids and actor_code not in {"CUSTOMER", "OPERATOR"}:
        return actor_code
    lower = (text or "").lower()
    for role in roles:
        display = str(role.get("displayName") or "").lower()
        if display and display in lower:
            return role["id"]
    for role in roles:
        rid = role["id"]
        if rid == "OWNER" and any(word in lower for word in ["owner", "宠物主人", "自己的宠物", "自助", "个人"]):
            return rid
        if rid == "VET" and any(word in lower for word in ["vet", "veterinarian", "兽医", "诊疗"]):
            return rid
        if rid == "RECEPTION" and any(word in lower for word in ["reception", "front desk", "前台", "确认预约"]):
            return rid
        if rid == "ADMIN" and any(word in lower for word in ["admin", "管理员", "权限", "审计"]):
            return rid
    if actor_code in role_ids:
        return actor_code
    return roles[0]["id"] if roles else actor_code


def media_source_policy_only(text):
    lower = text.lower()
    if any(word in lower for word in ["ai generated", "synthetic", "hotlink", "生成图片", "真实已有图片", "下载到本地"]):
        return True
    return False


def explicit_module_exclusion(text, module, words):
    lower = (text or "").lower()
    if media_source_policy_only(lower):
        return False
    if module == "MEDIA" and any(word in lower for word in ["上传图片需要", "图片需要", "photo required", "profile has photo", "needs photo", "image required"]):
        return False
    if module == "MEDIA":
        media_exclusions = ["no media", "no image upload", "no photo upload", "without media", "disable media", "不需要图片", "不要图片", "不需要媒体", "不要媒体", "禁止上传图片", "禁用媒体"]
        return any(term in lower for term in media_exclusions)
    exclusion_markers = ["no ", "without ", "disable", "forbid", "forbidden", "不需要", "不要", "禁用", "禁止", "不能"]
    if not any(marker in lower for marker in exclusion_markers):
        return False
    return any(word.lower() in lower for word in words)


def explicit_disabled_modules(req):
    disabled = set()
    helper = HeuristicMappingModelClient()
    return helper._explicit_disabled(req)


def reconcile_artifacts(req, artifacts, modules):
    mapping = artifacts.get("canonicalMapping", {})
    role_matrix = artifacts.get("roleCapabilityMatrix", {})
    reconcile_roles(req, role_matrix)
    explicit_disabled = explicit_disabled_modules(req)
    used = {item.get("canonicalModule") for item in mapping.get("requirementMappings", []) if item.get("canonicalModule")}
    used.update(cap.get("canonicalModule") for cap in role_matrix.get("capabilities", []) if cap.get("canonicalModule") and cap.get("polarity", "ALLOW") == "ALLOW")
    used = {module for module in used if module in modules}
    used.update(dependency_closure(used, modules))
    module_rows = []
    for module_id in sorted(modules.keys()):
        if module_id in explicit_disabled and module_id in used:
            status = "DISABLED"
            reason = "Explicit customer exclusion conflicts with mapped requirements; human review required."
        elif module_id in used:
            status = "ENABLED"
            reason = "Required by mapped requirements, role capabilities, or dependencies."
        elif module_id in explicit_disabled:
            status = "DISABLED"
            reason = "Explicitly excluded by P1."
        else:
            status = "NOT_APPLICABLE"
            reason = "No P1 requirement maps here."
        module_rows.append({"module": module_id, "status": status, "reason": reason, "dependencies": modules[module_id].get("dependencies", [])})
    artifacts["moduleSelection"] = {"schemaVersion": 1, "modules": module_rows}
    artifacts["domainExtensionPlan"] = domain_plan_from_mapping(req, mapping)
    artifacts["canonicalEscapePlan"] = escape_plan_from_mapping(mapping)
    trace = p2_trace(req, artifacts)
    artifacts["canonicalMapping"]["traceabilityContract"] = trace
    artifacts["roleCapabilityMatrix"]["traceabilityContract"] = trace
    artifacts["moduleSelection"]["traceabilityContract"] = trace
    return artifacts


def reconcile_roles(req, role_matrix):
    expected = explicit_roles(req)
    existing = {role.get("id") for role in role_matrix.get("roles", [])}
    for role in expected:
        if role["id"] in existing:
            continue
        role_matrix.setdefault("roles", []).append({
            "id": role["id"],
            "persona": persona(role["id"], role.get("displayName", "")),
            "dataScope": role_scope(role["id"]),
            "p1RoleId": role.get("p1RoleId"),
            "displayName": role.get("displayName"),
            "traceability": role.get("traceability", {}),
        })


def dependency_closure(used, modules):
    resolved = set()
    changed = True
    while changed:
        changed = False
        for module_id in list(set(used) | resolved):
            for dep in modules.get(module_id, {}).get("dependencies", []):
                if dep not in resolved:
                    resolved.add(dep)
                    changed = True
    return resolved


def domain_plan_from_mapping(req, mapping):
    extensions = []
    supporting = []
    for item in mapping.get("requirementMappings", []):
        if item.get("classification") == "DOMAIN_EXTENSION":
            extensions.append({
                "id": stable_id("EXT", item.get("requirementId")),
                "requirementIds": [item.get("requirementId")],
                "parentCanonicalModule": item.get("canonicalModule"),
                "parentCanonicalEntity": module_entity(item.get("canonicalModule")),
                "extensionConcept": extension_concept(req, item),
                "purpose": "Capture customer-specific typed fields without duplicating Canonical lifecycle.",
                "fieldsOrConcepts": ["typed customer domain attributes"],
                "relationshipStyle": "ONE_TO_ONE_TYPED_EXTENSION",
                "lifecycleOwnership": item.get("canonicalModule"),
                "configurationInsufficientReason": "Customer domain data is more specific than terminology/configuration.",
            })
        if item.get("classification") == "CUSTOMER_SUPPORTING_ENTITY":
            supporting.append({
                "id": stable_id("SUP", item.get("requirementId")),
                "requirementIds": [item.get("requirementId")],
                "entityConcept": supporting_entity_concept(req, item),
                "referencedByCanonicalModule": item.get("canonicalModule"),
                "purpose": "Independent customer-owned entity referenced by Canonical lifecycle.",
                "ownershipScope": item.get("dataScope", "SCOPED"),
                "lifecycleOwnership": "CUSTOMER_DOMAIN",
            })
    return {"schemaVersion": 1, "extensions": extensions, "supportingEntities": supporting}


def escape_plan_from_mapping(mapping):
    rows = []
    for item in mapping.get("requirementMappings", []):
        if item.get("classification") == "CANONICAL_ESCAPE_REQUIRED":
            rows.append({
                "requirementId": item.get("requirementId"),
                "reason": "No safe Canonical lifecycle owner after direct reuse, relabel, domain extension, and supporting entity recheck.",
                "missingCanonicalCapability": "Novel lifecycle or external integration outside V1 runtime.",
                "extensionInsufficientReason": "No existing Canonical lifecycle can own the required states/actions.",
                "supportingEntityInsufficientReason": "A referenced customer entity alone would not satisfy the lifecycle.",
                "businessImpact": "Requires human architecture decision before P3.",
                "blocking": True,
                "recommendedHumanReview": True,
                "possibleFutureCanonicalCandidate": "future-domain-module",
            })
    return {"schemaVersion": 1, "escapes": rows}


def supporting_entity_concept(req, item):
    text = all_requirement_text(req)
    for word in ["Pet", "Vehicle", "Laboratory", "Property", "DeliveryAddress", "宠物", "车辆", "实验室", "地址"]:
        if word.lower() in text.lower():
            return word
    return extension_concept(req, item).replace("Detail", "Reference")


def infer_scope(text):
    lower = (text or "").lower()
    if any(word in lower for word in ["assigned", "assignee", "配送", "coach", "worker"]):
        return "ASSIGNED"
    if any(word in lower for word in ["own", "self", "my", "customer", "member", "会员"]):
        return "OWN"
    if any(word in lower for word in ["admin", "manage", "audit", "all", "管理员", "管理"]):
        return "ALL"
    if any(word in lower for word in ["public", "browse"]):
        return "PUBLIC"
    return "SCOPED"


def normalize_scope(scope):
    value = str(scope or "SCOPED").upper()
    return value if value in SCOPES else "SCOPED"


def normalize_action(text):
    value = str(text or "").upper().replace(" ", "_").replace("-", "_")
    return re.sub(r"[^A-Z0-9_]", "", value) or "ACTION"


def persona(role_id, name):
    text = (role_id + " " + name).lower()
    if "admin" in text or "管理员" in text:
        return "admin"
    if any(word in text for word in ["delivery", "worker", "coach", "technician", "客服"]):
        return "worker"
    return "customer"


def role_scope(role_id):
    text = role_id.lower()
    if "admin" in text:
        return "ALL"
    if any(word in text for word in ["delivery", "worker", "coach", "technician"]):
        return "ASSIGNED"
    return "OWN"


def surfaces_for(module, scope):
    if scope == "PUBLIC":
        return ["Public Catalog"]
    if module == "ORDER":
        return ["My Orders"] if scope == "OWN" else ["Order Management"]
    if module == "TASK":
        return ["Assigned Task Workspace"] if scope == "ASSIGNED" else ["Task Management"]
    if module == "DASHBOARD":
        return ["Executive Dashboard"]
    if module == "CATALOG":
        return ["Catalog Listing", "Catalog Detail"]
    if module == "FEEDBACK":
        return ["Feedback Center"]
    if module == "REVIEW":
        return ["Review Surface"]
    return [module.title().replace("_", " ") + " Surface"]


def infer_negative_capability(text):
    lower = (text or "").lower()
    if "order" in lower or "订单" in lower:
        return "ORDER_CREATE_SELF"
    if "task" in lower or "任务" in lower:
        return "TASK_EXECUTE_ASSIGNED"
    return "EXPLICITLY_PROHIBITED_CAPABILITY"


def entity_ownership(text):
    lower = (text or "").lower()
    if any(word in lower for word in ["media", "notification", "user", "role"]):
        return "INFRASTRUCTURE"
    if any(word in lower for word in ["address", "vehicle", "laboratory", "property"]):
        return "CUSTOMER_ONLY_ENTITY"
    if any(word in lower for word in ["grocery", "ski", "coach", "delivery", "resort"]):
        return "DOMAIN_EXTENSION"
    return "CANONICAL_CORE_ENTITY"


def module_entity(module):
    return {
        "ORDER": "Order",
        "TASK": "Task",
        "RESERVATION": "Reservation",
        "CATALOG": "CatalogItem",
        "REVIEW": "Review",
        "FEEDBACK": "Feedback",
        "MEDIA": "MediaAsset",
        "DASHBOARD": "Dashboard",
    }.get(module, module or "CanonicalEntity")


def extension_concept(req, item):
    domain = req.get("system", {}).get("domain", "Domain").title().replace(" ", "")
    entity = module_entity(item.get("canonicalModule"))
    return "%s%sDetail" % (re.sub(r"[^A-Za-z0-9]", "", domain) or "Domain", entity)
