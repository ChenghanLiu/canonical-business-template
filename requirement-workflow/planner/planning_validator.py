"""Validation for Product Planner V1.1 artifacts."""

import json
import sys
from pathlib import Path

from policy_loader import UI_ENUMS
from models import role_semantic_category, semantic_inventory, terminology_traceable


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from traceability_contract import required_failures


P4_LEAK_TERMS = {"Controller.java", "Repository.java", "GroceryHome.vue", "Vue component", "JPA query", "CSS grid", "Flyway SQL", ".java", ".vue"}
GENERIC_MEDIA_TERMS = {"user", "user image", "product image", "real product-context login hero"}


def finding(code, severity, message):
    return {"code": code, "severity": severity, "message": message}


def validate_schema_shape(artifacts):
    findings = []
    plan = artifacts.get("productPlan", {})
    spec = artifacts.get("customerBuildSpec", {})
    for key in ["schemaVersion", "productIdentity", "locale", "terminology", "uiDna", "navigation", "roleLandingPages", "mediaPlan", "analyticsPlan"]:
        if key not in plan:
            findings.append(finding("PRODUCT_PLAN_SCHEMA_INVALID", "BLOCKING", "product-plan missing %s" % key))
    for key in ["schemaVersion", "sources", "executableDecisions", "modules", "roles", "routes", "supportingEntities", "domainExtensions", "roleRuntimeIntent", "rolePolicies", "workflows", "demoData", "media", "validationPlan", "delivery"]:
        if key not in spec:
            findings.append(finding("BUILD_SPEC_INCOMPLETE", "BLOCKING", "customer-build-spec missing %s" % key))
    return findings


def validate_semantics(inputs, artifacts):
    findings = []
    plan = artifacts.get("productPlan", {})
    spec = artifacts.get("customerBuildSpec", {})
    inventory = semantic_inventory(
        inputs.get("requirements", {}),
        inputs.get("mapping", {}),
        inputs.get("roleMatrix", {}),
        inputs.get("modules", {}),
        inputs.get("extensions", {}),
        inputs.get("escapePlan", {}),
    )
    enabled = {item.get("module") for item in inputs.get("modules", {}).get("modules", []) if item.get("status") == "ENABLED"}
    disabled = {item.get("module") for item in inputs.get("modules", {}).get("modules", []) if item.get("status") == "DISABLED"}
    ui = plan.get("uiDna", {})
    enum_checks = [
        ("preset", "presets", "UI_DNA_INVALID"),
        ("palette", "palettes", "UI_DNA_INVALID"),
        ("homepageArchetype", "homepage", "UI_DNA_INVALID"),
        ("heroArchetype", "hero", "UI_DNA_INVALID"),
        ("listingArchetype", "listing", "UI_DNA_INVALID"),
        ("detailArchetype", "detail", "UI_DNA_INVALID"),
        ("authArchetype", "auth", "UI_DNA_INVALID"),
        ("mediaIntensity", "mediaIntensity", "UI_DNA_INVALID"),
    ]
    for field, enum_name, code in enum_checks:
        if ui.get(field) not in UI_ENUMS[enum_name]:
            findings.append(finding(code, "BLOCKING", "Invalid UI DNA %s: %s" % (field, ui.get(field))))
    for item in ui.get("dashboardArchetypes", {}).values() if isinstance(ui.get("dashboardArchetypes"), dict) else []:
        if item not in UI_ENUMS["dashboard"]:
            findings.append(finding("UI_DNA_INVALID", "BLOCKING", "Invalid dashboard archetype: %s" % item))
    for nav in plan.get("navigation", []):
        if nav.get("module") in disabled:
            findings.append(finding("DISABLED_MODULE_SURFACE", "BLOCKING", "Navigation uses disabled module %s" % nav.get("module")))
    for chart in plan.get("analyticsPlan", {}).get("charts", []):
        if chart.get("sourceModule") in disabled:
            findings.append(finding("DISABLED_MODULE_SURFACE", "BLOCKING", "Analytics uses disabled module %s" % chart.get("sourceModule")))
        if chart.get("sourceModule") not in enabled:
            findings.append(finding("EXECUTIVE_ANALYTICS_PLAN_MISSING", "BLOCKING", "Chart source is not enabled: %s" % chart.get("sourceModule")))
        if chart.get("sectionType") not in UI_ENUMS["chartSections"] or chart.get("metric") not in UI_ENUMS["metrics"]:
            findings.append(finding("EXECUTIVE_ANALYTICS_PLAN_MISSING", "BLOCKING", "Invalid chart semantics"))
    if plan.get("analyticsPlan", {}).get("executiveDashboardRequired") and not plan.get("analyticsPlan", {}).get("charts"):
        findings.append(finding("EXECUTIVE_ANALYTICS_PLAN_MISSING", "BLOCKING", "Executive dashboard requires at least one real chart plan"))
    if plan.get("mediaPlan", {}).get("generatedSyntheticImages") != 0:
        findings.append(finding("GENERATED_MEDIA_PLANNED", "BLOCKING", "Generated/synthetic images must be zero"))
    opportunities = plan.get("mediaPlan", {}).get("opportunities", [])
    required_media = [item for item in opportunities if item.get("required")]
    if ui.get("mediaIntensity") in {"HIGH", "VERY_HIGH"} and len(required_media) < 2:
        findings.append(finding("MEDIA_PLAN_INSUFFICIENT", "BLOCKING", "High media requires multiple required semantic opportunities"))
    if ui.get("authArchetype") == "SPLIT_MEDIA" and not any(item.get("slot") == "AUTH_LOGIN_HERO" for item in opportunities):
        findings.append(finding("MEDIA_PLAN_INSUFFICIENT", "BLOCKING", "Split-media auth requires AUTH_LOGIN_HERO opportunity"))
    for item in opportunities:
        if item.get("required") and not item.get("semanticSubject"):
            findings.append(finding("MEDIA_SEMANTIC_REQUIREMENT_MISSING", "BLOCKING", "Required media lacks semantic subject"))
        if item.get("required") and str(item.get("semanticSubject", "")).strip().lower() in GENERIC_MEDIA_TERMS:
            findings.append(finding("MEDIA_SEMANTIC_SPECIFICITY_MISSING", "BLOCKING", "Required media is not domain-semantic: %s" % item.get("semanticSubject")))
        if item.get("generatedImageForbidden") is not True:
            findings.append(finding("GENERATED_MEDIA_PLANNED", "BLOCKING", "Media opportunity does not forbid generated images"))
    grants = {(cap.get("role"), cap.get("capability")) for cap in inputs.get("roleMatrix", {}).get("capabilities", []) if cap.get("polarity") == "ALLOW"}
    denials = {(cap.get("role"), cap.get("capability")) for cap in inputs.get("roleMatrix", {}).get("capabilities", []) if cap.get("polarity") == "DENY"}
    for landing in plan.get("roleLandingPages", []):
        if landing.get("role") == "ADMIN" and landing.get("landingType") == "ACCOUNT_CENTER" and ("ADMIN", "ORDER_CREATE_SELF") in denials:
            findings.append(finding("ROLE_LANDING_CONFLICT", "BLOCKING", "Admin cannot land in customer Account Center when self-order is denied"))
    for role in inputs.get("roleMatrix", {}).get("roles", []):
        expected = expected_landing_for(role, inputs.get("roleMatrix", {}).get("capabilities", []))
        actual = next((item.get("landingType") for item in plan.get("roleLandingPages", []) if item.get("role") == role.get("id")), None)
        if actual and expected and actual != expected:
            findings.append(finding("ROLE_LANDING_SEMANTIC_CONFLICT", "BLOCKING", "Role %s landing %s conflicts with semantic category; expected %s" % (role.get("id"), actual, expected)))
    findings.extend(validate_build_spec_loss(inputs, artifacts, inventory))
    findings.extend(validate_terminology_domain(inputs, artifacts, inventory))
    findings.extend(validate_analytics_domain(inputs, artifacts))
    text = json.dumps(artifacts, ensure_ascii=False)
    for term in P4_LEAK_TERMS:
        if term in text:
            findings.append(finding("IMPLEMENTATION_LEAK", "BLOCKING", "P4 implementation leak: %s" % term))
    for source in ["customerRequirements", "canonicalMapping", "roleCapabilityMatrix", "moduleSelection", "domainExtensionPlan", "canonicalEscapePlan", "productPlan"]:
        if source not in spec.get("sources", {}):
            findings.append(finding("BUILD_SPEC_INCOMPLETE", "BLOCKING", "Build spec missing source %s" % source))
    obligations = spec.get("implementationObligations", [])
    if not obligations and inputs.get("requirements", {}).get("requirementTraceability"):
        findings.append(finding("REQUIRED_REQUIREMENT_OBLIGATION_MISSING", "BLOCKING", "Build spec has no implementation obligations for P1 traceability."))
    for item in required_failures(spec.get("traceabilityContract", {}).get("requirements", [])):
        findings.append(finding("P3_REQUIRED_REQUIREMENT_UNPLANNED", "BLOCKING", "Required requirement %s is not planned by P3: %s" % (item.get("requirementId"), item.get("reason", ""))))
    return findings


def summarize(artifacts, findings, repair_attempts):
    plan = artifacts.get("productPlan", {})
    spec = artifacts.get("customerBuildSpec", {})
    media = plan.get("mediaPlan", {})
    analytics = plan.get("analyticsPlan", {})
    blocking = [item for item in findings if item["severity"] in {"BLOCKING", "HUMAN_REQUIRED"}]
    review_questions = [item for item in findings if item["code"] in {"UI_DNA_GAP", "MEDIA_SEMANTIC_REQUIREMENT_MISSING", "EXECUTIVE_ANALYTICS_PLAN_MISSING"}]
    status = "FAIL" if blocking else "MANUAL_REVIEW_REQUIRED" if review_questions else "PASS"
    return {
        "schemaVersion": 1,
        "status": status,
        "schemaValidation": "FAIL" if any(item["code"] in {"PRODUCT_PLAN_SCHEMA_INVALID", "BUILD_SPEC_INCOMPLETE"} for item in findings) else "PASS",
        "crossArtifactValidation": "FAIL" if blocking else "PASS",
        "locale": plan.get("locale", {}).get("primary"),
        "uiDnaValid": not any(item["code"] == "UI_DNA_INVALID" for item in findings),
        "roleLandingValid": not any(item["code"] == "ROLE_LANDING_CONFLICT" for item in findings),
        "deadSurfacePlanCount": sum(1 for item in findings if item["code"] in {"DEAD_SURFACE_PLAN", "DISABLED_MODULE_SURFACE"}),
        "supportingEntityPreservationCoverage": 0.0 if any(item["code"] == "BUILD_SPEC_SEMANTIC_LOSS" and "supporting entities" in item["message"] for item in findings) else 1.0,
        "domainExtensionPreservationCoverage": 0.0 if any(item["code"] == "BUILD_SPEC_SEMANTIC_LOSS" and "domain extensions" in item["message"] for item in findings) else 1.0,
        "explicitRolePreservationCoverage": role_coverage_metric(artifacts, findings),
        "roleLandingSemanticConflictCount": sum(1 for item in findings if item["code"] == "ROLE_LANDING_SEMANTIC_CONFLICT"),
        "terminologyDomainConflictCount": sum(1 for item in findings if item["code"] == "TERMINOLOGY_DOMAIN_CONFLICT"),
        "mediaSemanticSpecificityIssueCount": sum(1 for item in findings if item["code"] in {"MEDIA_SEMANTIC_SPECIFICITY_MISSING", "MEDIA_SEMANTIC_REQUIREMENT_MISSING"}),
        "analyticsDomainConflictCount": sum(1 for item in findings if item["code"] == "ANALYTICS_DOMAIN_CONFLICT"),
        "buildSpecLossCount": sum(1 for item in findings if item["code"] == "BUILD_SPEC_SEMANTIC_LOSS"),
        "traceabilityContractVersion": spec.get("traceabilityContract", {}).get("contractVersion"),
        "traceabilityCoverage": spec.get("traceabilityContract", {}).get("summary", {}),
        "implementationObligationCount": len(spec.get("implementationObligations", [])),
        "mediaOpportunityCount": len(media.get("opportunities", [])),
        "requiredMediaCount": sum(1 for item in media.get("opportunities", []) if item.get("required")),
        "generatedMediaPlannedCount": media.get("generatedSyntheticImages", 0),
        "executiveAnalyticsSatisfied": not any(item["code"] == "EXECUTIVE_ANALYTICS_PLAN_MISSING" for item in findings) and (not analytics.get("executiveDashboardRequired") or bool(analytics.get("charts"))),
        "lowVisualVariationRisk": plan.get("uiDna", {}).get("lowVisualVariationRisk", False),
        "repairAttempts": repair_attempts,
        "reviewQuestionCount": len(review_questions),
        "nextPhaseAllowed": "P4" if status == "PASS" else None,
        "findings": findings,
    }


def expected_landing_for(role, capabilities):
    category = role_semantic_category(role, capabilities)
    if category == "MANAGEMENT":
        return "EXECUTIVE"
    if category == "WORKER_ASSIGNED_EXECUTION":
        return "PERSONAL_WORKSPACE"
    if category == "OPERATIONS_STAFF":
        return "OPERATIONAL"
    return "ACCOUNT_CENTER"


def validate_build_spec_loss(inputs, artifacts, inventory):
    findings = []
    spec = artifacts.get("customerBuildSpec", {})
    plan = artifacts.get("productPlan", {})
    if missing_ids(inventory.get("supportingEntities", []), spec.get("supportingEntities", []), "id"):
        findings.append(finding("BUILD_SPEC_SEMANTIC_LOSS", "BLOCKING", "Build spec dropped P2 supporting entities"))
    if missing_ids(inventory.get("supportingEntities", []), plan.get("supportingEntities", []), "id"):
        findings.append(finding("BUILD_SPEC_SEMANTIC_LOSS", "BLOCKING", "Product plan dropped P2 supporting entities"))
    if missing_ids(inventory.get("domainExtensions", []), spec.get("domainExtensions", []), "id"):
        findings.append(finding("BUILD_SPEC_SEMANTIC_LOSS", "BLOCKING", "Build spec dropped P2 domain extensions"))
    if missing_ids(inventory.get("domainExtensions", []), plan.get("domainExtensions", []), "id"):
        findings.append(finding("BUILD_SPEC_SEMANTIC_LOSS", "BLOCKING", "Product plan dropped P2 domain extensions"))
    p2_roles = {role.get("id") for role in inputs.get("roleMatrix", {}).get("roles", [])}
    spec_roles = {role.get("id") for role in spec.get("roles", [])}
    if p2_roles - spec_roles:
        findings.append(finding("BUILD_SPEC_SEMANTIC_LOSS", "BLOCKING", "Build spec dropped explicit P2 roles: %s" % sorted(p2_roles - spec_roles)))
    p2_modules = {item.get("module") for item in inputs.get("modules", {}).get("modules", []) if item.get("status") == "ENABLED"}
    spec_modules = {item.get("id") for item in spec.get("modules", []) if item.get("status") == "ENABLED"}
    if p2_modules - spec_modules:
        findings.append(finding("BUILD_SPEC_SEMANTIC_LOSS", "BLOCKING", "Build spec dropped enabled modules: %s" % sorted(p2_modules - spec_modules)))
    p2_denials = {cap.get("id") for cap in inputs.get("roleMatrix", {}).get("capabilities", []) if cap.get("polarity") == "DENY"}
    spec_denials = {cap.get("id") for cap in spec.get("rolePolicies", {}).get("negativeCapabilities", [])}
    if p2_denials - spec_denials:
        findings.append(finding("BUILD_SPEC_SEMANTIC_LOSS", "BLOCKING", "Build spec dropped negative capabilities"))
    if inventory.get("mappedWorkflows") and not spec.get("workflows"):
        findings.append(finding("BUILD_SPEC_SEMANTIC_LOSS", "BLOCKING", "Build spec dropped mapped workflow references"))
    return findings


def validate_terminology_domain(inputs, artifacts, inventory):
    findings = []
    text = json.dumps(inputs, ensure_ascii=False)
    terms = artifacts.get("productPlan", {}).get("terminology", [])
    for item in terms:
        term = item.get("customerTerm")
        if term and not terminology_traceable(term, text, inventory):
            findings.append(finding("TERMINOLOGY_DOMAIN_CONFLICT", "BLOCKING", "Terminology is not traceable to P1/P2 domain: %s" % term))
    customer_terms = set()
    for role in inventory.get("roles", []):
        if role.get("displayName"):
            customer_terms.add(role.get("displayName"))
    for entity in inventory.get("supportingEntities", []):
        if entity.get("entityConcept"):
            customer_terms.add(entity.get("entityConcept"))
    planned = {item.get("customerTerm") for item in terms}
    if customer_terms and not customer_terms.intersection(planned):
        findings.append(finding("TERMINOLOGY_DOMAIN_CONFLICT", "BLOCKING", "Terminology omitted explicit customer role/entity terms"))
    return findings


def validate_analytics_domain(inputs, artifacts):
    findings = []
    text = json.dumps(inputs, ensure_ascii=False).lower()
    enabled = {item.get("module") for item in inputs.get("modules", {}).get("modules", []) if item.get("status") == "ENABLED"}
    for chart in artifacts.get("productPlan", {}).get("analyticsPlan", {}).get("charts", []):
        source = str(chart.get("sourceModule") or "").lower()
        semantic = str(chart.get("semantic") or "").lower()
        if chart.get("sourceModule") not in enabled:
            findings.append(finding("ANALYTICS_DOMAIN_CONFLICT", "BLOCKING", "Analytics source is not enabled by P2: %s" % chart.get("sourceModule")))
        if source == "order" and not any(term in text for term in ["order", "订单", "purchase", "sales"]):
            findings.append(finding("ANALYTICS_DOMAIN_CONFLICT", "BLOCKING", "Order analytics are not traceable to P1/P2"))
        if source == "catalog" and "catalog" not in text and "商品" not in text and "product" not in text and "目录" not in text:
            findings.append(finding("ANALYTICS_DOMAIN_CONFLICT", "BLOCKING", "Catalog analytics are not traceable to P1/P2"))
        if source == "reservation" and not any(term in text for term in ["reservation", "appointment", "预约", "就诊"]):
            findings.append(finding("ANALYTICS_DOMAIN_CONFLICT", "BLOCKING", "Reservation analytics are not traceable to P1/P2"))
        if source == "task" and not any(term in text for term in ["task", "delivery", "assigned", "任务", "配送"]):
            findings.append(finding("ANALYTICS_DOMAIN_CONFLICT", "BLOCKING", "Task analytics are not traceable to P1/P2"))
        if semantic and source not in {"order", "catalog", "reservation", "task"} and not any(token in text for token in semantic.split() if len(token) > 4):
            findings.append(finding("ANALYTICS_DOMAIN_CONFLICT", "BLOCKING", "Analytics semantic is not grounded: %s" % chart.get("semantic")))
    return findings


def missing_ids(expected, actual, key):
    expected_ids = {item.get(key) for item in expected if item.get(key)}
    actual_ids = {item.get(key) for item in actual if item.get(key)}
    return expected_ids - actual_ids

def role_coverage_metric(artifacts, findings):
    if any(item["code"] == "BUILD_SPEC_SEMANTIC_LOSS" and "roles" in item["message"] for item in findings):
        return 0.0
    return 1.0
