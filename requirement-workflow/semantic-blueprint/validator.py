"""Deterministic Blueprint Validator V2."""

import sys
from pathlib import Path

from catalog import catalog_ids

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from blueprint_validation_contract import role_integrity_report


BLUEPRINT_VALIDATOR_VERSION = "2"
VALID_STATUSES = {"PASS", "REPAIR_REQUIRED", "FAIL"}


def validate_blueprint(blueprint, catalog):
    findings = []
    if blueprint.get("blueprintVersion") != "1":
        findings.append(finding("INVALID_BLUEPRINT", "BLOCKING", "Blueprint version must be 1."))
    for key in ["product", "roles", "capabilities", "entities", "workflows", "navigation", "ui", "demoData", "crossCutting", "traceability"]:
        if key not in blueprint:
            findings.append(finding("INVALID_BLUEPRINT", "BLOCKING", "Missing top-level field %s." % key))
    if findings:
        return result("FAIL", findings, blueprint)

    ids = index_ids(blueprint, findings)
    validate_references(blueprint, ids, findings)
    validate_language(blueprint, findings)
    validate_coverage(blueprint, findings)
    validate_templates(blueprint, catalog_ids(catalog), findings)
    validate_giant_capabilities(blueprint, findings)
    validate_over_fragmentation(blueprint, findings)
    validate_role_integrity(blueprint, findings)
    validate_required_shells(blueprint, findings)

    status = "PASS"
    if any(item["severity"] == "BLOCKING" for item in findings):
        status = "FAIL"
    elif findings:
        status = "REPAIR_REQUIRED"
    return result(status, findings, blueprint)


def finding(code, severity, message, **extra):
    row = {"code": code, "severity": severity, "message": message}
    row.update(extra)
    return row


def result(status, findings, blueprint):
    trace = blueprint.get("traceability", {})
    coverage = dict(trace.get("coverage") or {})
    if not coverage:
        coverage = compute_coverage(blueprint)
    return {
        "schemaVersion": 1,
        "blueprintValidatorVersion": BLUEPRINT_VALIDATOR_VERSION,
        "status": status,
        "findingCount": len(findings),
        "blockingCount": len([item for item in findings if item["severity"] == "BLOCKING"]),
        "findings": findings,
        "coverage": coverage,
        "nextPhaseAllowed": "P4_COMPATIBILITY_ADAPTER" if status == "PASS" else None,
    }


def index_ids(blueprint, findings):
    groups = {
        "roles": ("roleId", set()),
        "capabilities": ("capabilityId", set()),
        "entities": ("entityId", set()),
        "workflows": ("workflowId", set()),
        "pages": ("pageId", set()),
        "navigation": ("navId", set()),
    }
    for role in blueprint.get("roles", []):
        collect(groups["roles"], role, findings, "role")
    for cap in blueprint.get("capabilities", []):
        collect(groups["capabilities"], cap, findings, "capability")
        for page in cap.get("pages", []):
            if page:
                groups["pages"][1].add(page)
    for entity in blueprint.get("entities", []):
        collect(groups["entities"], entity, findings, "entity")
    for workflow in blueprint.get("workflows", []):
        collect(groups["workflows"], workflow, findings, "workflow")
    for nav in blueprint.get("navigation", []):
        for entry in nav.get("entries", []):
            collect(groups["navigation"], entry, findings, "navigation")
            if entry.get("targetPage"):
                groups["pages"][1].add(entry["targetPage"])
    return {name: ids for name, (_, ids) in groups.items()}


def collect(group, row, findings, label):
    key, ids = group
    value = row.get(key)
    if not value:
        findings.append(finding("INVALID_BLUEPRINT", "BLOCKING", "Missing %s id." % label))
    elif value in ids:
        findings.append(finding("INVALID_BLUEPRINT", "BLOCKING", "Duplicate %s id %s." % (label, value)))
    else:
        ids.add(value)


def validate_references(blueprint, ids, findings):
    for role in blueprint.get("roles", []):
        for cap_id in role.get("capabilities", []):
            if cap_id not in ids["capabilities"]:
                findings.append(finding("DANGLING_REFERENCE", "BLOCKING", "Role references missing capability %s." % cap_id))
    for cap in blueprint.get("capabilities", []):
        check_refs(cap.get("roles", []), ids["roles"], findings, "Capability role")
        check_refs(cap.get("entities", []), ids["entities"], findings, "Capability entity")
        check_refs(cap.get("workflows", []), ids["workflows"], findings, "Capability workflow")
        check_refs(cap.get("navigation", []), ids["navigation"], findings, "Capability navigation")
    for workflow in blueprint.get("workflows", []):
        check_refs(workflow.get("actors", []), ids["roles"], findings, "Workflow actor")
        check_refs(workflow.get("relatedEntities", []), ids["entities"], findings, "Workflow entity")
        check_refs(workflow.get("relatedCapabilities", []), ids["capabilities"], findings, "Workflow capability")
        states = set(workflow.get("states", []))
        for transition in workflow.get("transitions", []):
            if transition.get("from") and transition.get("from") not in states:
                findings.append(finding("CONTRADICTORY_WORKFLOW", "BLOCKING", "Transition from-state is not declared."))
            if transition.get("to") and transition.get("to") not in states:
                findings.append(finding("CONTRADICTORY_WORKFLOW", "BLOCKING", "Transition to-state is not declared."))
            if transition.get("actor") and transition.get("actor") not in ids["roles"]:
                findings.append(finding("DANGLING_REFERENCE", "BLOCKING", "Transition actor is missing."))
    for nav in blueprint.get("navigation", []):
        if nav.get("roleId") not in ids["roles"]:
            findings.append(finding("DANGLING_REFERENCE", "BLOCKING", "Navigation role is missing."))
        for entry in nav.get("entries", []):
            if entry.get("targetPage") not in ids["pages"]:
                findings.append(finding("DANGLING_REFERENCE", "BLOCKING", "Navigation target page is missing."))


def check_refs(values, allowed, findings, label):
    for value in values:
        if value not in allowed:
            findings.append(finding("DANGLING_REFERENCE", "BLOCKING", "%s references missing id %s." % (label, value)))


def validate_language(blueprint, findings):
    product_language = blueprint.get("product", {}).get("primaryLanguage")
    cross_language = blueprint.get("crossCutting", {}).get("productLanguage")
    if not product_language or not cross_language or product_language != cross_language:
        findings.append(finding("SEMANTIC_COVERAGE_GAP", "BLOCKING", "Product language must be preserved as cross-cutting language."))


def validate_coverage(blueprint, findings):
    coverage = compute_coverage(blueprint)
    if coverage["majorRawSectionsTotal"] and coverage["majorRawSectionsAccounted"] < coverage["majorRawSectionsTotal"]:
        findings.append(finding("SEMANTIC_COVERAGE_GAP", "BLOCKING", "Not all major source sections are accounted."))
    if coverage["atomicDetailsOrphaned"]:
        findings.append(finding("UNRESOLVED_REQUIREMENT", "BLOCKING", "Atomic details are orphaned.", orphaned=coverage["atomicDetailsOrphaned"]))
    trace_refs = {item.get("detailId") for item in blueprint.get("traceability", {}).get("atomicDetailRefs", [])}
    included = {item.get("detailId") for cap in blueprint.get("capabilities", []) for item in cap.get("includedAtomicDetails", [])}
    if included - trace_refs:
        findings.append(finding("UNRESOLVED_REQUIREMENT", "BLOCKING", "Included atomic details are missing traceability refs."))


def validate_templates(blueprint, valid_ids, findings):
    for cap in blueprint.get("capabilities", []):
        for template_id in cap.get("templateHints", {}).get("templateFamilyIds", []):
            if template_id not in valid_ids:
                findings.append(finding("UNKNOWN_TEMPLATE_SELECTION", "BLOCKING", "Unknown template/module id %s." % template_id, capabilityId=cap.get("capabilityId")))


def validate_giant_capabilities(blueprint, findings):
    section_total = len(blueprint.get("traceability", {}).get("majorSourceSections", []))
    for cap in blueprint.get("capabilities", []):
        sections = cap.get("sourceRefs", {}).get("sourceSections", [])
        entity_count = len(cap.get("entities", []))
        workflow_count = len(cap.get("workflows", []))
        nav_count = len(cap.get("navigation", []))
        detail_count = len(cap.get("includedAtomicDetails", []))
        if section_total >= 4 and len(sections) >= max(4, section_total - 1) and (entity_count > 2 or workflow_count > 2 or nav_count > 3 or detail_count > 40):
            findings.append(finding("GIANT_CAPABILITY", "BLOCKING", "Capability collapses too many unrelated source areas.", capabilityId=cap.get("capabilityId")))


def validate_over_fragmentation(blueprint, findings):
    caps = blueprint.get("capabilities", [])
    if len(caps) < 8:
        return
    atomic_like = 0
    for cap in caps:
        details = cap.get("includedAtomicDetails", [])
        types = {item.get("detailType") for item in details}
        if len(details) <= 1 and types <= {"FIELD", "STATUS"} and len(cap.get("actions", [])) <= 1 and not cap.get("workflows"):
            atomic_like += 1
    if atomic_like >= max(5, len(caps) // 2):
        findings.append(finding("OVER_FRAGMENTED_BLUEPRINT", "BLOCKING", "Too many capabilities look like isolated fields/statuses."))


def validate_required_shells(blueprint, findings):
    for cap in blueprint.get("capabilities", []):
        if cap.get("required") and not (cap.get("includedAtomicDetails") or cap.get("actions") or cap.get("entities") or cap.get("workflows")):
            findings.append(finding("INVALID_BLUEPRINT", "BLOCKING", "Required capability is empty.", capabilityId=cap.get("capabilityId")))


def validate_role_integrity(blueprint, findings):
    report = role_integrity_report(blueprint)
    for item in report.get("findings") or []:
        severity = "BLOCKING" if item.get("severity") == "BLOCKING" else "WARNING"
        findings.append(finding(item.get("code") or "INVALID_ROLE_MODEL", severity, item.get("message") or "Role model integrity failed.", roleIntegrity=report))


def compute_coverage(blueprint):
    major = blueprint.get("traceability", {}).get("majorSourceSections", [])
    cap_sections = {sec for cap in blueprint.get("capabilities", []) for sec in cap.get("sourceRefs", {}).get("sourceSections", [])}
    included = {item.get("detailId") for cap in blueprint.get("capabilities", []) for item in cap.get("includedAtomicDetails", [])}
    refs = {item.get("detailId") for item in blueprint.get("traceability", {}).get("atomicDetailRefs", [])}
    cross = blueprint.get("crossCutting", {})
    cross_total = sum(len(value) if isinstance(value, list) else 1 for value in cross.values())
    return {
        "majorRawSectionsTotal": len(major),
        "majorRawSectionsAccounted": len([item for item in major if item.get("sectionId") in cap_sections]),
        "capabilitiesTotal": len(blueprint.get("capabilities", [])),
        "atomicDetailsTotal": len(included | refs),
        "atomicDetailsAccounted": len(included & refs),
        "atomicDetailsOrphaned": len((included | refs) - (included & refs)),
        "crossCuttingRequirementsTotal": cross_total,
        "crossCuttingRequirementsAccounted": cross_total,
    }
