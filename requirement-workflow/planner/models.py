"""Model client boundary and deterministic planner for Product Planner V1.1."""

import json
import os
import re
import urllib.request
import sys
from pathlib import Path

from policy_loader import UI_ENUMS
from yaml_io import read_structured


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from traceability_contract import p3_trace


PLANNER_VERSION = "1.3"
WORKFLOW_VERSION = "1"


class PlanningModelClient:
    name = "base"

    def plan(self, request):
        raise NotImplementedError

    def repair(self, request, previous_output, validation_errors):
        return self.plan(request)


class FakePlanningModelClient(PlanningModelClient):
    name = "fixture"

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = 0

    @classmethod
    def from_path(cls, path):
        data = read_structured(path)
        return cls(data["responses"] if isinstance(data, dict) and "responses" in data else [data])

    def plan(self, request):
        index = min(self.calls, len(self.responses) - 1)
        self.calls += 1
        return self.responses[index] if self.responses else {}

    def repair(self, request, previous_output, validation_errors):
        return self.plan(request)


class OpenAICompatiblePlanningModelClient(PlanningModelClient):
    name = "openai-compatible"

    def __init__(self, model=None, api_key=None, base_url=None):
        self.model = model or os.environ.get("CANONICAL_PRODUCT_PLANNER_MODEL", "gpt-5-mini")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is required for live Product Planner mode")

    def plan(self, request):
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


class HeuristicPlanningModelClient(PlanningModelClient):
    name = "heuristic-offline"

    def plan(self, request):
        data = request["inputs"]
        req = data["requirements"]
        mapping = data["mapping"]
        role_matrix = data["roleMatrix"]
        modules = data["modules"]
        extensions = data.get("extensions", {})
        escape_plan = data.get("escapePlan", {})
        decisions = request.get("decisions") or {}
        profile = choose_profile(req, decisions)
        inventory = semantic_inventory(req, mapping, role_matrix, modules, extensions, escape_plan)
        product_plan = self._product_plan(req, mapping, role_matrix, modules, extensions, profile, decisions, inventory)
        build_spec = self._build_spec(req, mapping, role_matrix, modules, extensions, escape_plan, product_plan, inventory)
        return {"productPlan": product_plan, "customerBuildSpec": build_spec}

    def _product_plan(self, req, mapping, role_matrix, modules, extensions, profile, decisions, inventory):
        enabled = enabled_modules(modules)
        roles = [role.get("id") for role in role_matrix.get("roles", [])]
        terminology = terminology_for(req, mapping, extensions, profile, inventory)
        role_landings = role_landings_for(role_matrix)
        analytics = analytics_for(enabled, role_landings, req, mapping, inventory)
        media_intensity = profile["mediaIntensity"]
        media_opportunities = media_for(req, mapping, extensions, enabled, media_intensity, profile, inventory)
        homepage_sections = sections_for(enabled, profile)
        return {
            "schemaVersion": 1,
            "productIdentity": {
                "name": req.get("system", {}).get("name", "Customer System"),
                "shortName": short_name(req.get("system", {}).get("name", "Customer System")),
                "positioning": req.get("system", {}).get("businessPurpose", "Customer-facing operations product."),
                "taglineDirection": profile["tagline"],
            },
            "locale": {
                "primary": req.get("locale", {}).get("primary", "en-US"),
                "customerVisibleLanguages": req.get("locale", {}).get("customerVisibleLanguages", ["en-US"]),
                "elementPlusLocale": req.get("locale", {}).get("primary", "en-US"),
                "statusLabelsRequired": True,
                "dateNumberCurrencyFormatting": "locale-aware",
            },
            "terminology": terminology,
            "entry": {
                "rootBehavior": decisions.get("rootBehavior") or ("PUBLIC_HOMEPAGE" if profile["publicFirst"] else "LOGIN_FIRST"),
                "anonymousAccess": "PUBLIC_CATALOG" if profile["publicFirst"] and "CATALOG" in enabled else "LOGIN",
                "postLogin": [{"role": item["role"], "landing": item["landingType"]} for item in role_landings],
            },
            "uiDna": {
                "preset": profile["preset"],
                "personality": profile["personality"],
                "palette": profile["palette"],
                "density": profile["density"],
                "whitespace": profile["whitespace"],
                "radius": profile["radius"],
                "elevation": profile["elevation"],
                "navigationVariant": profile["navigation"],
                "homepageArchetype": profile["homepage"],
                "heroArchetype": profile["hero"],
                "listingArchetype": profile["listing"],
                "listingMediaRatio": "3 / 2",
                "detailArchetype": profile["detail"],
                "authArchetype": profile["auth"],
                "dashboardArchetypes": dashboard_archetypes(role_landings),
                "mediaIntensity": media_intensity,
                "lowVisualVariationRisk": profile["lowVariation"],
            },
            "navigation": navigation_for(role_matrix, enabled, terminology),
            "mobileNavigation": [{"role": role, "intent": "same-critical-surfaces"} for role in roles],
            "homepage": {"archetype": profile["homepage"], "hero": profile["hero"], "sections": homepage_sections},
            "listing": {"archetype": profile["listing"], "mediaRatio": "3 / 2"},
            "detail": {"archetype": profile["detail"]},
            "auth": {"archetype": profile["auth"], "requiresLocalMedia": profile["auth"] == "SPLIT_MEDIA"},
            "dashboards": [{"role": item["role"], "archetype": item["landingType"] if item["landingType"] in UI_ENUMS["dashboard"] else "OPERATIONAL"} for item in role_landings],
            "roleLandingPages": role_landings,
            "supportingEntities": inventory["supportingEntities"],
            "domainExtensions": inventory["domainExtensions"],
            "semanticInventory": {
                "roles": inventory["roles"],
                "enabledModules": sorted(inventory["enabledModules"]),
                "negativeCapabilityCount": len(inventory["negativeCapabilities"]),
                "mappedWorkflowCount": len(inventory["mappedWorkflows"]),
            },
            "mediaPlan": {
                "intensity": media_intensity,
                "generatedSyntheticImages": 0,
                "semanticRelevanceGate": "MEDIA_SEMANTIC_RELEVANCE",
                "runtimeLocalAssetsRequired": True,
                "hotlinksForbidden": True,
                "opportunities": media_opportunities,
            },
            "demoData": demo_data_for(req, role_matrix, analytics, inventory),
            "analyticsPlan": analytics,
            "contentPlan": content_for(enabled, profile),
            "statusPresentation": status_presentation(mapping, req),
            "actionPresentation": action_presentation(role_matrix, req),
            "deliveryDocumentationIntent": "P3 artifacts are internal build artifacts; P4 may materialize customer delivery docs.",
        }

    def _build_spec(self, req, mapping, role_matrix, modules, extensions, escape_plan, plan, inventory):
        return {
            "schemaVersion": 1,
            "sources": {
                "customerRequirements": "customer-requirements.yaml",
                "canonicalMapping": "canonical-mapping.yaml",
                "roleCapabilityMatrix": "role-capability-matrix.yaml",
                "productPlan": "product-plan.yaml",
                "moduleSelection": "module-selection.yaml",
                "domainExtensionPlan": "domain-extension-plan.yaml",
                "canonicalEscapePlan": "canonical-escape-plan.yaml",
            },
            "executableDecisions": [
                {"id": "DEC-LOCALE", "sourceRequirementIds": [], "decision": plan["locale"]["primary"], "ownerPhase": "P3"},
                {"id": "DEC-UI-DNA", "sourceRequirementIds": [], "decision": plan["uiDna"]["preset"], "ownerPhase": "P3"},
            ],
            "modules": [{"id": item.get("module"), "status": item.get("status")} for item in modules.get("modules", [])],
            "roles": build_spec_roles(role_matrix, plan, inventory),
            "roleRuntimeIntent": build_spec_roles(role_matrix, plan, inventory),
            "rolePolicies": build_spec_role_policies(role_matrix),
            "routes": [{"path": item.get("intent"), "module": item.get("module"), "visibleToRoles": [item.get("role")]} for item in plan["navigation"]],
            "supportingEntities": inventory["supportingEntities"],
            "domainExtensions": inventory["domainExtensions"],
            "workflows": inventory["mappedWorkflows"],
            "terminology": plan["terminology"],
            "uiDna": plan["uiDna"],
            "navigation": plan["navigation"],
            "demoData": plan["demoData"],
            "media": plan["mediaPlan"],
            "analytics": plan["analyticsPlan"],
            "validationPlan": {"expectedGates": ["localization", "demo-media", "role-surfaces", "executive-analytics"]},
            "delivery": {"manifest": "delivery-manifest.yaml", "mode": "DEMO_SHOWCASE"},
        }


def reconcile_artifacts(inputs, artifacts):
    """Preserve P2 semantics after model output before validation."""
    req = inputs.get("requirements", {})
    mapping = inputs.get("mapping", {})
    role_matrix = inputs.get("roleMatrix", {})
    modules = inputs.get("modules", {})
    extensions = inputs.get("extensions", {})
    escape_plan = inputs.get("escapePlan", {})
    inventory = semantic_inventory(req, mapping, role_matrix, modules, extensions, escape_plan)
    plan = artifacts.get("productPlan") or {}
    spec = artifacts.get("customerBuildSpec") or {}
    if plan:
        role_landings = role_landings_for(role_matrix, plan.get("roleLandingPages"))
        plan["roleLandingPages"] = role_landings
        plan.setdefault("uiDna", {})["dashboardArchetypes"] = dashboard_archetypes(role_landings)
        plan["terminology"] = terminology_for(req, mapping, extensions, {}, inventory, existing=plan.get("terminology", []))
        plan["supportingEntities"] = inventory["supportingEntities"]
        plan["domainExtensions"] = inventory["domainExtensions"]
        plan["semanticInventory"] = {
            "roles": inventory["roles"],
            "enabledModules": sorted(inventory["enabledModules"]),
            "negativeCapabilityCount": len(inventory["negativeCapabilities"]),
            "mappedWorkflowCount": len(inventory["mappedWorkflows"]),
        }
        plan.setdefault("mediaPlan", {})
        plan["mediaPlan"]["generatedSyntheticImages"] = 0
        plan["mediaPlan"]["opportunities"] = refine_media_opportunities(
            plan.get("mediaPlan", {}).get("opportunities", []),
            req,
            mapping,
            extensions,
            inventory,
            plan.get("uiDna", {}).get("authArchetype"),
        )
        plan["analyticsPlan"] = refine_analytics_plan(plan.get("analyticsPlan", {}), enabled_modules(modules), req, mapping, inventory)
        plan["demoData"] = demo_data_for(req, role_matrix, plan["analyticsPlan"], inventory)
    if spec:
        spec.setdefault("sources", {})
        spec["sources"].update({
            "customerRequirements": "customer-requirements.yaml",
            "canonicalMapping": "canonical-mapping.yaml",
            "roleCapabilityMatrix": "role-capability-matrix.yaml",
            "productPlan": "product-plan.yaml",
            "moduleSelection": "module-selection.yaml",
            "domainExtensionPlan": "domain-extension-plan.yaml",
            "canonicalEscapePlan": "canonical-escape-plan.yaml",
        })
        spec["supportingEntities"] = inventory["supportingEntities"]
        spec["domainExtensions"] = inventory["domainExtensions"]
        spec["workflows"] = inventory["mappedWorkflows"]
        spec["roles"] = build_spec_roles(role_matrix, plan, inventory)
        spec["roleRuntimeIntent"] = build_spec_roles(role_matrix, plan, inventory)
        spec["rolePolicies"] = build_spec_role_policies(role_matrix)
        if plan:
            spec["terminology"] = plan.get("terminology", [])
            spec["media"] = plan.get("mediaPlan", spec.get("media", {}))
            spec["analytics"] = plan.get("analyticsPlan", spec.get("analytics", {}))
            spec["uiDna"] = plan.get("uiDna", spec.get("uiDna", {}))
            spec["navigation"] = plan.get("navigation", spec.get("navigation", []))
    trace, obligations = p3_trace(inputs, {"productPlan": plan, "customerBuildSpec": spec})
    if plan is not None:
        plan["traceabilityContract"] = trace
    if spec is not None:
        spec["traceabilityContract"] = trace
        spec["implementationObligations"] = obligations
    return {"productPlan": plan, "customerBuildSpec": spec}


def choose_profile(req, decisions):
    text = " ".join([
        req.get("system", {}).get("domain", ""),
        req.get("system", {}).get("name", ""),
        req.get("system", {}).get("businessPurpose", ""),
        " ".join(str(item) for item in req.get("presentationRequirements", [])),
    ]).lower()
    if decisions.get("uiDnaGap"):
        return base_profile("GAP")
    if any(word in text for word in ["resort", "ski", "travel", "hotel", "mountain"]):
        return base_profile("RESORT")
    if any(word in text for word in ["grocery", "marketplace", "shop", "商品"]):
        return base_profile("GROCERY")
    if any(word in text for word in ["hospital", "clinic", "medical", "health", "医生", "医院", "兽医", "宠物"]):
        return base_profile("HEALTH")
    if any(word in text for word in ["lab", "laboratory", "scientific", "equipment"]):
        return base_profile("LAB")
    if any(word in text for word in ["auto", "service", "industrial", "repair"]):
        return base_profile("SERVICE")
    return base_profile("LAB")


def base_profile(kind):
    profiles = {
        "GROCERY": dict(preset="WARM_MARKETPLACE", personality=["warm", "marketplace"], palette="WARM_LIFESTYLE", density="medium", whitespace="generous", radius="large", elevation="subtle", navigation="STANDARD_HEADER", homepage="MARKETPLACE", hero="SEARCH_HERO", listing="VISUAL_GRID", detail="PRODUCT_DETAIL", auth="SPLIT_MEDIA", mediaIntensity="HIGH", publicFirst=True, lowVariation=False, tagline="fresh local marketplace"),
        "LAB": dict(preset="SCIENTIFIC_INSTITUTIONAL", personality=["scientific", "institutional"], palette="SCIENTIFIC_BLUE", density="medium", whitespace="medium", radius="medium", elevation="subtle", navigation="STANDARD_HEADER", homepage="INSTITUTIONAL", hero="SPLIT_MEDIA", listing="SEARCH_DIRECTORY", detail="TECHNICAL_DETAIL", auth="MINIMAL", mediaIntensity="MEDIUM", publicFirst=False, lowVariation=False, tagline="precise operations workspace"),
        "RESORT": dict(preset="OUTDOOR_PREMIUM", personality=["outdoor", "premium"], palette="OUTDOOR_ICE", density="relaxed", whitespace="generous", radius="large", elevation="elevated", navigation="TRANSPARENT_HERO_HEADER", homepage="PREMIUM_VISUAL", hero="FULL_BLEED_MEDIA", listing="VISUAL_GRID", detail="GALLERY_FIRST", auth="SPLIT_MEDIA", mediaIntensity="VERY_HIGH", publicFirst=True, lowVariation=False, tagline="premium destination experience"),
        "SERVICE": dict(preset="INDUSTRIAL_SERVICE", personality=["industrial", "service"], palette="INDUSTRIAL_DARK", density="compact", whitespace="medium", radius="small", elevation="flat", navigation="DARK_HEADER", homepage="SERVICE_FIRST", hero="SERVICE_HERO", listing="CATEGORY_EXPLORER", detail="SERVICE_DETAIL", auth="MINIMAL", mediaIntensity="MEDIUM", publicFirst=False, lowVariation=False, tagline="efficient service operations"),
        "HEALTH": dict(preset="SCIENTIFIC_INSTITUTIONAL", personality=["clean", "healthcare", "friendly"], palette="HEALTHCARE_CLEAN", density="medium", whitespace="medium", radius="medium", elevation="subtle", navigation="STANDARD_HEADER", homepage="INSTITUTIONAL", hero="SPLIT_MEDIA", listing="SEARCH_DIRECTORY", detail="TECHNICAL_DETAIL", auth="SPLIT_MEDIA", mediaIntensity="HIGH", publicFirst=False, lowVariation=False, tagline="trusted care operations"),
        "GAP": dict(preset="MAGIC_SUPER_UI", personality=["unknown"], palette="MAGIC", density="medium", whitespace="medium", radius="medium", elevation="subtle", navigation="STANDARD_HEADER", homepage="MAGIC_SUPER_UI", hero="MINIMAL_HERO", listing="VISUAL_GRID", detail="PRODUCT_DETAIL", auth="MINIMAL", mediaIntensity="LOW", publicFirst=False, lowVariation=True, tagline="manual review required"),
    }
    return profiles[kind]


def enabled_modules(module_selection):
    return {item.get("module") for item in module_selection.get("modules", []) if item.get("status") == "ENABLED"}


def terminology_for(req, mapping, extensions, profile, inventory, existing=None):
    locale = req.get("locale", {}).get("primary", "en-US")
    zh = locale == "zh-CN"
    text = domain_text(req, mapping, extensions)
    grocery_domain = any(word in text.lower() for word in ["grocery", "marketplace", "shop", "product"]) or "商品" in text
    health_domain = any(word in text for word in ["宠物", "兽医", "医院", "医生", "clinic", "hospital", "veterinarian"])
    module_terms = {
        "CATALOG": ("商品" if grocery_domain else "兽医资料" if health_domain else "目录") if zh else ("Products" if grocery_domain else "Directory"),
        "CATEGORY": ("商品分类" if grocery_domain else "分类") if zh else "Categories",
        "ORDER": "订单" if zh else "Orders",
        "TASK": "配送任务" if zh and grocery_domain else "工作任务" if zh else "Tasks",
        "FEEDBACK": "反馈" if zh else "Feedback",
        "REVIEW": "评价" if zh else "Reviews",
        "DASHBOARD": "统计看板" if zh else "Dashboard",
        "RESERVATION": "预约" if zh else "Reservations",
        "IDENTITY": "用户中心" if zh else "Identity",
        "MEDIA": "图片素材" if zh else "Media",
        "NOTIFICATION_IN_APP": "通知" if zh else "Notifications",
        "CONTENT": "公告" if zh else "Content",
    }
    rows = []
    for item in existing or []:
        canonical = item.get("canonical")
        customer_term = item.get("customerTerm")
        if canonical and customer_term and terminology_traceable(customer_term, text, inventory):
            rows.append({"canonical": canonical, "customerTerm": customer_term})
    existing_keys = {item["canonical"] for item in rows}
    for key, value in module_terms.items():
        if key not in inventory.get("enabledModules", set()):
            continue
        if key not in existing_keys:
            rows.append({"canonical": key, "customerTerm": value})
    for entity in req.get("entities", []):
        if str(entity.get("id") or entity.get("name") or "").lower() in {"user", "customer", "admin", "profile"} and inventory.get("supportingEntities"):
            continue
        rows.append({"canonical": entity.get("id"), "customerTerm": entity.get("name", entity.get("id"))})
    for item in inventory["supportingEntities"]:
        rows.append({"canonical": item.get("entityConcept"), "customerTerm": item.get("entityConcept")})
    for role in inventory["roles"]:
        if role.get("displayName"):
            rows.append({"canonical": role.get("id"), "customerTerm": role.get("displayName")})
    for concept in explicit_domain_concepts(text, zh):
        rows.append({"canonical": concept, "customerTerm": concept})
    return dedupe_by_pair(rows)


def role_landings_for(role_matrix, existing=None):
    existing_by_role = {item.get("role"): item for item in existing or []}
    rows = []
    for role in role_matrix.get("roles", []):
        rid = role.get("id")
        category = role_semantic_category(role, role_matrix.get("capabilities", []))
        if category == "MANAGEMENT":
            landing = "EXECUTIVE"
        elif category == "WORKER_ASSIGNED_EXECUTION":
            landing = "PERSONAL_WORKSPACE"
        elif category == "OPERATIONS_STAFF":
            landing = "OPERATIONAL"
        else:
            landing = "ACCOUNT_CENTER"
        previous = existing_by_role.get(rid, {})
        rows.append({
            "role": rid,
            "p1RoleId": role.get("p1RoleId"),
            "displayName": role.get("displayName"),
            "semanticCategory": category,
            "route": landing,
            "landingType": landing,
            "rationale": "Derived from P2 capabilities, data scope, explicit role semantics, and negative capability constraints.",
            "previousLandingType": previous.get("landingType") if previous.get("landingType") != landing else None,
        })
    return rows


def dashboard_archetypes(role_landings):
    return {item["role"]: item["landingType"] for item in role_landings if item["landingType"] in UI_ENUMS["dashboard"]}


def navigation_for(role_matrix, enabled, terminology):
    term = {item.get("canonical"): item.get("customerTerm") for item in terminology}
    rows = []
    for cap in role_matrix.get("capabilities", []):
        if cap.get("polarity") == "DENY":
            continue
        module = cap.get("canonicalModule")
        if module not in enabled:
            continue
        rows.append({"role": cap.get("role"), "module": module, "label": term.get(module, module), "intent": cap.get("surfaceIntent", ["Workspace"])[0], "routePolicy": cap.get("routePolicy", "CAPABILITY_GUARDED")})
    return rows


def sections_for(enabled, profile):
    sections = ["QUICK_ACTIONS"]
    if "CATALOG" in enabled:
        sections.extend(["SEARCH_DISCOVERY" if profile["homepage"] == "MARKETPLACE" else "FEATURED_CATALOG", "CATEGORY_EXPLORER"])
    if "CONTENT" in enabled:
        sections.append("ANNOUNCEMENT_STRIP")
    if "REVIEW" in enabled:
        sections.append("TRUST_SIGNALS")
    if profile["homepage"] == "SERVICE_FIRST":
        sections.append("HOW_IT_WORKS")
    return [item for item in sections if item in UI_ENUMS["sections"]]


def analytics_for(enabled, role_landings, req, mapping, inventory):
    executive = any(item["landingType"] == "EXECUTIVE" for item in role_landings) and "DASHBOARD" in enabled
    charts = []
    kpis = []
    if executive:
        text = domain_text(req, mapping, {"supportingEntities": inventory.get("supportingEntities", []), "extensions": inventory.get("domainExtensions", [])})
        reservation_requested = "RESERVATION" in enabled and any(term in text for term in ["appointment", "reservation", "预约", "就诊"])
        if reservation_requested:
            charts.append({"id": "CHART-RESERVATION-TREND", "sectionType": "TREND_CHART", "metric": "COUNT_OVER_TIME", "sourceModule": "RESERVATION", "semantic": "appointment reservation trend"})
            charts.append({"id": "CHART-RESERVATION-STATUS", "sectionType": "DISTRIBUTION_CHART", "metric": "STATUS_DISTRIBUTION", "sourceModule": "RESERVATION", "semantic": "appointment status distribution"})
            kpis.append({"id": "KPI-RESERVATION-COUNT", "sourceModule": "RESERVATION", "semantic": "appointment volume"})
        if "ORDER" in enabled and any(term in text.lower() for term in ["order", "订单", "sales", "purchase"]):
            charts.append({"id": "CHART-ORDER-TREND", "sectionType": "TREND_CHART", "metric": "AMOUNT_OVER_TIME", "sourceModule": "ORDER", "semantic": "7-day order amount trend"})
            charts.append({"id": "CHART-ORDER-STATUS", "sectionType": "DISTRIBUTION_CHART", "metric": "STATUS_DISTRIBUTION", "sourceModule": "ORDER", "semantic": "order status distribution"})
            kpis.append({"id": "KPI-ORDER-REVENUE", "sourceModule": "ORDER", "semantic": "paid order revenue"})
        if "TASK" in enabled:
            charts.append({"id": "CHART-TASK-TREND", "sectionType": "TREND_CHART", "metric": "COUNT_OVER_TIME", "sourceModule": "TASK", "semantic": "task throughput trend"})
        if "CATALOG" in enabled and not reservation_requested and any(term in text.lower() for term in ["catalog", "category", "product", "商品", "分类"]):
            charts.append({"id": "CHART-CATEGORY", "sectionType": "COMPARISON_CHART", "metric": "CATEGORY_COMPARISON", "sourceModule": "CATALOG", "semantic": "catalog category comparison"})
    return {"executiveDashboardRequired": executive, "kpis": kpis[:6], "charts": charts[:6], "noFakeDatasets": True}


def media_for(req, mapping, extensions, enabled, intensity, profile, inventory):
    opportunities = []
    concepts = media_concepts(req, extensions, inventory)
    if profile["auth"] == "SPLIT_MEDIA":
        opportunities.append(media_item("AUTH", "login", "AUTH_LOGIN_HERO", True, 1, auth_media_subject(req, concepts)))
    if "CATALOG" in enabled and intensity in {"MEDIUM", "HIGH", "VERY_HIGH"}:
        for subject in concepts[:6]:
            opportunities.append(media_item("CATALOG", subject, "COVER", True, 1, semantic_subject(subject)))
            if intensity == "VERY_HIGH":
                opportunities.append(media_item("CATALOG", subject, "GALLERY", False, 3, semantic_subject(subject)))
    if "MEDIA" in enabled and intensity in {"HIGH", "VERY_HIGH"}:
        for subject in concepts[:3]:
            opportunities.append(media_item("DOMAIN_ENTITY", subject, "PROFILE" if professional_like(subject) else "COVER", True, 1, semantic_subject(subject)))
    return opportunities


def media_item(entity_type, identity, slot, required, count, subject):
    return {"entityType": entity_type, "semanticEntityIdentity": identity, "slot": slot, "required": required, "expectedCoverage": "100%" if required else "optional", "semanticSubject": subject, "minimumGalleryCount": count if slot == "GALLERY" else 0, "provenanceRequired": True, "runtimeLocalAssetRequired": True, "generatedImageForbidden": True}


def semantic_subject(subject):
    text = str(subject)
    if "Blueberries" in text or "blueberries" in text:
        return "blueberries"
    return text


def demo_data_for(req, role_matrix, analytics, inventory):
    entities = [{"entityType": entity.get("id"), "targetCount": 12 if "Product" in entity.get("id", "") else 6, "variation": "status and category diversity"} for entity in req.get("entities", [])]
    for item in inventory.get("supportingEntities", []):
        entities.append({"entityType": item.get("entityConcept"), "targetCount": 6, "variation": "customer-owned domain variation"})
    return {"entities": dedupe_by_key(entities, "entityType"), "accounts": [{"role": role.get("id"), "displayName": role.get("displayName"), "usernameConvention": role.get("id", "user").lower() + "1", "intendedLanding": role.get("id")} for role in role_matrix.get("roles", [])], "analyticsHistoryRequired": bool(analytics.get("charts"))}


def content_for(enabled, profile):
    if "CONTENT" not in enabled:
        return {"banners": [], "announcements": []}
    return {"banners": [{"purpose": "product identity hero support"}], "announcements": [{"purpose": "customer-relevant operating update"}]}


def status_presentation(mapping, req):
    locale = req.get("locale", {}).get("primary")
    zh = locale == "zh-CN"
    return [{"canonicalStatus": item.get("canonicalStatus"), "customerLabel": zh_label(item.get("canonicalStatus")) if zh else str(item.get("canonicalStatus", "")).title()} for item in mapping.get("statusMappings", [])]


def action_presentation(role_matrix, req):
    zh = req.get("locale", {}).get("primary") == "zh-CN"
    rows = []
    for cap in role_matrix.get("capabilities", []):
        for action in cap.get("actions", []):
            rows.append({"canonicalAction": action, "customerLabel": zh_action(action) if zh else action.replace("_", " ").title()})
    return rows


def zh_label(status):
    return {"APPROVED": "已确认", "COMPLETED": "已完成", "CANCELLED": "已取消", "PAID": "已支付", "FULFILLED": "已履约"}.get(status, str(status))


def zh_action(action):
    return {"TASK_EXECUTE_ASSIGNED": "完成配送", "ORDER_CREATE_SELF": "下单", "ORDER_MANAGE": "管理订单"}.get(action, str(action))


def semantic_inventory(req, mapping, role_matrix, modules, extensions, escape_plan):
    supporting_entities = list(extensions.get("supportingEntities", []))
    domain_extensions = list(extensions.get("extensions", []))
    roles = []
    for role in role_matrix.get("roles", []):
        roles.append({
            "id": role.get("id"),
            "p1RoleId": role.get("p1RoleId"),
            "displayName": role.get("displayName"),
            "persona": role.get("persona"),
            "dataScope": role.get("dataScope"),
            "semanticCategory": role_semantic_category(role, role_matrix.get("capabilities", [])),
        })
    return {
        "supportingEntities": supporting_entities,
        "domainExtensions": domain_extensions,
        "roles": roles,
        "enabledModules": enabled_modules(modules),
        "negativeCapabilities": [item for item in role_matrix.get("capabilities", []) if item.get("polarity") == "DENY"],
        "mappedWorkflows": mapped_workflows(req, mapping, role_matrix),
        "escapePlan": escape_plan,
    }


def mapped_workflows(req, mapping, role_matrix):
    workflows = []
    for workflow in req.get("workflows", []):
        workflows.append({
            "id": workflow.get("id"),
            "name": workflow.get("name"),
            "actors": workflow.get("actors", []),
            "states": workflow.get("states", []),
            "requirementIds": workflow.get("requirementIds", []),
        })
    seen = {item.get("id") for item in workflows}
    for item in mapping.get("requirementMappings", []):
        module = item.get("canonicalModule")
        if module and module not in seen:
            workflows.append({
                "id": module,
                "name": module.title() + " mapped lifecycle",
                "actors": sorted({cap.get("role") for cap in role_matrix.get("capabilities", []) if cap.get("canonicalModule") == module and cap.get("role")}),
                "states": [],
                "requirementIds": [item.get("requirementId")] if item.get("requirementId") else [],
            })
            seen.add(module)
    return workflows


def role_semantic_category(role, capabilities):
    rid = role.get("id")
    persona = str(role.get("persona") or "").lower()
    data_scope = str(role.get("dataScope") or "")
    display = str(role.get("displayName") or "")
    direct_caps = [cap for cap in capabilities if cap.get("role") == rid]
    role_text = " ".join([rid or "", display, persona, data_scope] + [str(cap.get("businessOperationIntent", "")) for cap in direct_caps])
    mentioned_caps = [cap for cap in capabilities if display and display in str(cap.get("businessOperationIntent", ""))]
    mentioned_text = " ".join(str(cap.get("businessOperationIntent", "")) for cap in mentioned_caps)
    text = (role_text + " " + mentioned_text).lower()
    if rid == "ADMIN" or persona == "admin" or data_scope == "ALL" or display in {"管理员", "系统管理员", "Admin", "Administrator"}:
        return "MANAGEMENT"
    if has_any(display.lower(), ["customer", "owner", "client", "member", "客户", "主人", "用户"]):
        return "CUSTOMER_SELF_SERVICE"
    if has_any(display.lower(), ["technician", "doctor", "veterinarian", "professional", "技师", "医生", "兽医"]):
        return "WORKER_ASSIGNED_EXECUTION"
    if persona == "operator" or has_any(text, ["confirm appointment", "coordinate", "handle feedback", "manage appointments", "assign tasks", "operations queue", "运营", "前台", "确认", "调整", "排班", "协助", "处理取消", "回复反馈", "发布/管理"]):
        return "OPERATIONS_STAFF"
    if data_scope == "ASSIGNED" or has_any(text, ["assigned", "start", "complete", "execute", "own work queue", "分配", "开始", "完成", "处理分配", "工作台", "就诊"]):
        return "WORKER_ASSIGNED_EXECUTION"
    if persona == "worker":
        return "WORKER_ASSIGNED_EXECUTION"
    if has_any(text, ["manage users", "role management", "audit all", "system configuration", "analytics", "管理用户", "角色/权限", "审计", "统计"]):
        return "MANAGEMENT"
    return "CUSTOMER_SELF_SERVICE"


def has_any(text, terms):
    return any(term.lower() in text for term in terms)


def domain_text(req, mapping, extensions):
    chunks = [
        req.get("system", {}).get("name", ""),
        req.get("system", {}).get("domain", ""),
        req.get("system", {}).get("businessPurpose", ""),
    ]
    for key in ["capabilities", "negativeCapabilities", "entities", "workflows", "mediaNeeds", "reportingAnalytics"]:
        for item in req.get(key, []):
            chunks.append(json.dumps(item, ensure_ascii=False))
    for item in mapping.get("requirementMappings", []):
        chunks.append(json.dumps(item, ensure_ascii=False))
    for item in extensions.get("supportingEntities", []):
        chunks.append(json.dumps(item, ensure_ascii=False))
    for item in extensions.get("extensions", []):
        chunks.append(json.dumps(item, ensure_ascii=False))
    return " ".join(chunks)


def explicit_domain_concepts(text, zh):
    if zh:
        candidates = ["宠物", "兽医", "医生", "预约", "就诊记录", "前台", "管理员", "反馈", "公告", "通知", "客户", "工作台", "诊疗记录"]
    else:
        candidates = ["appointment", "reservation", "customer", "operator", "feedback", "notification", "profile", "dashboard", "task", "record"]
    return [item for item in candidates if item in text]


def terminology_traceable(term, text, inventory):
    if not term:
        return False
    suspicious = ["商品", "酒店房间", "兽医", "veterinarian", "hotel room", "product"]
    if term in {"商品", "商品分类", "product"} and any(marker in text.lower() for marker in ["grocery", "product", "marketplace", "shop", "catalog"]):
        return True
    if term in {"配送任务"} and any(marker in text.lower() for marker in ["delivery", "task"]):
        return True
    if term in suspicious and term not in text:
        return False
    if term in text:
        return True
    if any(term == item.get("entityConcept") for item in inventory.get("supportingEntities", [])):
        return True
    if any(term == role.get("displayName") for role in inventory.get("roles", [])):
        return True
    neutral = {"Catalog", "Directory", "Categories", "Orders", "Tasks", "Feedback", "Reviews", "Dashboard", "Reservations", "Identity", "Media", "Notifications", "Content", "目录", "分类", "订单", "工作任务", "反馈", "评价", "统计看板", "预约", "用户中心", "图片素材", "通知", "公告", "兽医资料"}
    return term in neutral


def refine_media_opportunities(existing, req, mapping, extensions, inventory, auth_archetype):
    concepts = media_concepts(req, extensions, inventory)
    refined = []
    for item in existing or []:
        copy = dict(item)
        subject = str(copy.get("semanticSubject") or "")
        identity = str(copy.get("semanticEntityIdentity") or "")
        if subject.lower() in {"user", "user image", "product image", "real product-context login hero", ""}:
            replacement = concepts[0] if concepts else req.get("system", {}).get("name", "customer domain")
            copy["semanticEntityIdentity"] = replacement if identity.lower() in {"user", "product", "login", ""} else identity
            copy["semanticSubject"] = auth_media_subject(req, concepts) if copy.get("slot") == "AUTH_LOGIN_HERO" else semantic_subject(replacement)
        copy["generatedImageForbidden"] = True
        copy["runtimeLocalAssetRequired"] = True
        copy["provenanceRequired"] = True
        refined.append(copy)
    if auth_archetype == "SPLIT_MEDIA" and not any(item.get("slot") == "AUTH_LOGIN_HERO" for item in refined):
        refined.insert(0, media_item("AUTH", "login", "AUTH_LOGIN_HERO", True, 1, auth_media_subject(req, concepts)))
    if concepts and not refined:
        refined.append(media_item("DOMAIN_ENTITY", concepts[0], "COVER", True, 1, semantic_subject(concepts[0])))
    return refined


def refine_analytics_plan(plan, enabled, req, mapping, inventory):
    role_landings = [{"landingType": role.get("semanticCategory") == "MANAGEMENT" and "EXECUTIVE" or ""} for role in inventory.get("roles", [])]
    grounded = analytics_for(enabled, role_landings, req, mapping, inventory)
    if grounded.get("charts"):
        return grounded
    return plan or {"executiveDashboardRequired": False, "kpis": [], "charts": [], "noFakeDatasets": True}


def media_concepts(req, extensions, inventory):
    concepts = []
    for entity in req.get("entities", []):
        concepts.append(entity.get("name") or entity.get("id"))
    for item in extensions.get("supportingEntities", []):
        concepts.append(item.get("entityConcept"))
    for item in inventory.get("domainExtensions", []):
        concepts.append(item.get("extensionConcept"))
    text = domain_text(req, {}, extensions)
    for concept in explicit_domain_concepts(text, req.get("locale", {}).get("primary") == "zh-CN"):
        concepts.append(concept)
    deduped = [item for item in dedupe_values(concepts) if item]
    specific = [item for item in deduped if str(item).lower() not in {"user", "customer", "admin", "profile"}]
    return specific or deduped


def auth_media_subject(req, concepts):
    text = domain_text(req, {}, {"supportingEntities": [], "extensions": []})
    if "宠物" in text or "兽医" in text or "医院" in text:
        return "真实宠物医院场景或兽医专业形象"
    if concepts:
        return "real customer-domain context for " + str(concepts[0])
    return "real customer-domain login context"


def professional_like(subject):
    text = str(subject).lower()
    return any(term in text for term in ["doctor", "veterinarian", "professional", "医生", "兽医", "技师"])


def build_spec_roles(role_matrix, plan, inventory):
    landing_by_role = {item.get("role"): item for item in plan.get("roleLandingPages", [])} if plan else {}
    capabilities = role_matrix.get("capabilities", [])
    rows = []
    for role in role_matrix.get("roles", []):
        rid = role.get("id")
        landing = landing_by_role.get(rid, {})
        allowed = [cap for cap in capabilities if cap.get("role") == rid and cap.get("polarity") == "ALLOW"]
        denied = [cap for cap in capabilities if cap.get("role") == rid and cap.get("polarity") == "DENY"]
        rows.append({
            "id": rid,
            "p1RoleId": role.get("p1RoleId"),
            "displayName": role.get("displayName"),
            "persona": role.get("persona"),
            "dataScope": role.get("dataScope"),
            "semanticCategory": role_semantic_category(role, capabilities),
            "landingRoute": landing.get("landingType"),
            "landingType": landing.get("landingType"),
            "capabilityIds": [cap.get("capability") for cap in allowed if cap.get("capability")],
            "dataScopes": sorted({cap.get("dataScope") for cap in allowed if cap.get("dataScope")}),
            "visibleSurfaceGroups": sorted({surface for cap in allowed for surface in cap.get("visibleSurfaces", [])}),
            "negativeCapabilityIds": [cap.get("capability") for cap in denied if cap.get("capability")],
            "prohibitedSurfaceIntents": sorted({intent for cap in denied for intent in cap.get("surfaceIntent", [])}),
        })
    return rows


def build_spec_role_policies(role_matrix):
    return {
        "invariant": role_matrix.get("invariant", "NO CAPABILITY -> NO SURFACE"),
        "negativeCapabilities": [
            {
                "id": cap.get("id"),
                "role": cap.get("role"),
                "capability": cap.get("capability"),
                "canonicalModule": cap.get("canonicalModule"),
                "businessOperationIntent": cap.get("businessOperationIntent"),
                "requirementIds": cap.get("requirementIds", []),
            }
            for cap in role_matrix.get("capabilities", [])
            if cap.get("polarity") == "DENY"
        ],
    }


def dedupe_by_pair(rows):
    seen = set()
    out = []
    for row in rows:
        key = (row.get("canonical"), row.get("customerTerm"))
        if key not in seen and row.get("canonical") and row.get("customerTerm"):
            out.append(row)
            seen.add(key)
    return out


def dedupe_by_key(rows, key):
    seen = set()
    out = []
    for row in rows:
        value = row.get(key)
        if value and value not in seen:
            out.append(row)
            seen.add(value)
    return out


def dedupe_values(values):
    seen = set()
    out = []
    for value in values:
        if value and value not in seen:
            out.append(value)
            seen.add(value)
    return out


def short_name(name):
    return re.sub(r"\s+(System|Platform)$", "", name or "Product")[:40]
