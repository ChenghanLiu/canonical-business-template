"""Schema and semantic validation for Canonical Mapper V1 outputs."""

from pathlib import Path
import sys

from models import STRATEGIES, SCOPES, explicit_roles
from policy_loader import load_module_inventory, repo_root


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from traceability_contract import required_failures


P2_ACCOUNTED_STATES = {"MAPPED", "DIRECTLY_MAPPED", "ACCOUNTED_BY_PARENT_MAPPING", "CROSS_CUTTING_PASSTHROUGH", "NOT_APPLICABLE"}


P3_LEAK_TERMS = {
    "WARM_MARKETPLACE",
    "SCIENTIFIC_BLUE",
    "VISUAL_GRID",
    "SPLIT_MEDIA",
    "UI_DNA",
    "hero composition",
    "palette",
    "media intensity",
}
P4_LEAK_TERMS = {
    "Controller.java",
    "Repository.java",
    "Vue component",
    "JPA query",
    "migration SQL",
    "Dockerfile",
    ".vue",
    ".java",
}


def finding(code, severity, message, path=None):
    item = {"code": code, "severity": severity, "message": message}
    if path:
        item["path"] = str(path)
    return item


def required_requirement_ids(customer_requirements):
    ids = set()
    for capability in customer_requirements.get("capabilities", []):
        ids.update(capability.get("requirementIds", []))
    for workflow in customer_requirements.get("workflows", []):
        ids.update(workflow.get("requirementIds", []))
    for item in customer_requirements.get("reportingAnalytics", []):
        if not isinstance(item, dict):
            continue
        if item.get("id"):
            ids.add(item["id"])
    for item in customer_requirements.get("businessInvariants", []):
        if not isinstance(item, dict):
            continue
        if item.get("id"):
            ids.add(item["id"])
    return {item for item in ids if item}


def validate_schema_shape(artifacts, root=None):
    findings = []
    mapping = artifacts.get("canonicalMapping", {})
    role = artifacts.get("roleCapabilityMatrix", {})
    modules = artifacts.get("moduleSelection", {})
    extensions = artifacts.get("domainExtensionPlan", {})
    escapes = artifacts.get("canonicalEscapePlan", {})
    required = {
        "canonicalMapping": ["schemaVersion", "requirementSource", "modules", "requirementMappings", "roleMatrixRef"],
        "roleCapabilityMatrix": ["schemaVersion", "roles", "capabilities"],
        "moduleSelection": ["schemaVersion", "modules"],
        "domainExtensionPlan": ["schemaVersion", "extensions"],
        "canonicalEscapePlan": ["schemaVersion", "escapes"],
    }
    for artifact_name, keys in required.items():
        data = artifacts.get(artifact_name, {})
        if not isinstance(data, dict):
            findings.append(finding("SCHEMA_ARTIFACT_INVALID", "BLOCKING", "%s must be a map" % artifact_name))
            continue
        for key in keys:
            if key not in data:
                findings.append(finding("SCHEMA_REQUIRED_FIELD_MISSING", "BLOCKING", "%s missing %s" % (artifact_name, key)))
    for index, item in enumerate(mapping.get("requirementMappings", [])):
        for key in ["requirementId", "classification", "implementationOwner"]:
            if key not in item:
                findings.append(finding("SCHEMA_ITEM_FIELD_MISSING", "BLOCKING", "requirementMappings[%d] missing %s" % (index, key)))
        if item.get("classification") not in STRATEGIES:
            findings.append(finding("UNKNOWN_MAPPING_STRATEGY", "BLOCKING", "Unknown strategy %s" % item.get("classification")))
    for index, item in enumerate(role.get("capabilities", [])):
        for key in ["id", "role", "capability", "dataScope", "visibleSurfaces", "routes", "actions", "apiOperations"]:
            if key not in item:
                findings.append(finding("SCHEMA_ITEM_FIELD_MISSING", "BLOCKING", "role capabilities[%d] missing %s" % (index, key)))
        if item.get("dataScope") not in SCOPES:
            findings.append(finding("DATA_SCOPE_UNRESOLVED", "BLOCKING", "Invalid data scope %s" % item.get("dataScope")))
    return findings


def validate_semantics(customer_requirements, artifacts, root=None):
    root = Path(root or repo_root())
    modules = load_module_inventory(root)
    module_ids = set(modules.keys())
    findings = []
    mapping = artifacts.get("canonicalMapping", {})
    role = artifacts.get("roleCapabilityMatrix", {})
    module_selection = artifacts.get("moduleSelection", {})
    extensions = artifacts.get("domainExtensionPlan", {})
    escapes = artifacts.get("canonicalEscapePlan", {})

    required_ids = required_requirement_ids(customer_requirements)
    mapped_ids = {item.get("requirementId") for item in mapping.get("requirementMappings", [])}
    trace_requirements = mapping.get("traceabilityContract", {}).get("requirements", [])
    mapping_ids = {item.get("mappingId") for item in mapping.get("requirementMappings", []) if item.get("mappingId")}
    accounted_ids = accounted_requirement_ids(trace_requirements, mapped_ids, mapping_ids)
    for req_id in sorted(required_ids - mapped_ids - accounted_ids):
        findings.append(finding("UNMAPPED_REQUIREMENT", "BLOCKING", "Requirement %s is not mapped" % req_id))

    selected = {item.get("module"): item.get("status") for item in module_selection.get("modules", [])}
    for module_id in module_ids:
        if module_id not in selected:
            findings.append(finding("MODULE_SELECTION_INCOMPLETE", "BLOCKING", "Module %s has no explicit selection" % module_id))

    disabled = {module for module, status in selected.items() if status == "DISABLED"}
    disabled_reasons = {item.get("module"): item.get("reason", "") for item in module_selection.get("modules", [])}
    for item in mapping.get("requirementMappings", []):
        module = item.get("canonicalModule")
        if module and module not in module_ids:
            findings.append(finding("MODULE_REFERENCE_INVALID", "BLOCKING", "Unknown module %s" % module))
        if module in disabled:
            code = "EXPLICIT_EXCLUSION_CONFLICT" if "conflict" in disabled_reasons.get(module, "").lower() else "MAPPED_REQUIREMENT_USES_DISABLED_MODULE"
            severity = "HUMAN_REQUIRED" if code == "EXPLICIT_EXCLUSION_CONFLICT" else "BLOCKING"
            findings.append(finding(code, severity, "Disabled module %s is used by %s" % (module, item.get("requirementId"))))
    for capability in role.get("capabilities", []):
        module = capability.get("canonicalModule")
        if capability.get("polarity") == "DENY":
            module = None
        if module in disabled:
            code = "EXPLICIT_EXCLUSION_CONFLICT" if "conflict" in disabled_reasons.get(module, "").lower() else "MAPPED_REQUIREMENT_USES_DISABLED_MODULE"
            severity = "HUMAN_REQUIRED" if code == "EXPLICIT_EXCLUSION_CONFLICT" else "BLOCKING"
            findings.append(finding(code, severity, "Disabled module %s is used by role capability %s" % (module, capability.get("id"))))
        if capability.get("polarity") == "DENY" and capability.get("visibleSurfaces"):
            findings.append(finding("DEAD_SURFACE", "BLOCKING", "Denied capability %s exposes surfaces" % capability.get("id")))
        if capability.get("polarity", "ALLOW") == "ALLOW" and not capability.get("capability"):
            findings.append(finding("ROLE_CAPABILITY_AMBIGUOUS", "BLOCKING", "Allow capability missing capability id"))

    granted = {(cap.get("role"), cap.get("capability")) for cap in role.get("capabilities", []) if cap.get("polarity", "ALLOW") == "ALLOW"}
    denied = {(cap.get("role"), cap.get("capability")) for cap in role.get("capabilities", []) if cap.get("polarity") == "DENY"}
    for pair in sorted(granted & denied):
        findings.append(finding("ROLE_CAPABILITY_CONFLICT", "BLOCKING", "Role %s both grants and denies %s" % pair))

    role_ids = {role.get("id") for role in role.get("roles", [])}
    expected_roles = {item.get("id") for item in explicit_roles(customer_requirements)}
    missing_roles = sorted(expected_roles - role_ids)
    for role_id in missing_roles:
        findings.append(finding("ROLE_COVERAGE_INCOMPLETE", "BLOCKING", "Explicit P1 role missing from P2 role matrix: %s" % role_id))
    for capability in role.get("capabilities", []):
        if capability.get("role") not in role_ids:
            findings.append(finding("ROLE_REFERENCE_MISMATCH", "BLOCKING", "Capability %s references unknown role %s" % (capability.get("id"), capability.get("role"))))

    for capability in role.get("capabilities", []):
        if capability.get("polarity", "ALLOW") == "ALLOW" and capability.get("role") == "ADMIN" and capability.get("capability") in {"ORDER_CREATE_SELF", "TASK_EXECUTE_ASSIGNED"}:
            findings.append(finding("UNINTENDED_PERSONA_INHERITANCE", "BLOCKING", "ADMIN receives business persona capability %s" % capability.get("capability")))

    for ext in extensions.get("extensions", []):
        parent = ext.get("parentCanonicalModule")
        if parent not in module_ids:
            findings.append(finding("DOMAIN_EXTENSION_PARENT_INVALID", "BLOCKING", "Extension parent %s is not a Canonical module" % parent))
    for entity in extensions.get("supportingEntities", []):
        parent = entity.get("referencedByCanonicalModule")
        if parent not in module_ids:
            findings.append(finding("SUPPORTING_ENTITY_PARENT_INVALID", "BLOCKING", "Supporting entity parent %s is not a Canonical module" % parent))
        if not entity.get("requirementIds"):
            findings.append(finding("SUPPORTING_ENTITY_UNOWNED", "BLOCKING", "Supporting entity lacks requirement traceability"))

    for escape in escapes.get("escapes", []):
        if escape.get("requirementId") not in mapped_ids:
            findings.append(finding("ESCAPE_REFERENCE_INVALID", "BLOCKING", "Escape references unmapped requirement %s" % escape.get("requirementId")))
        for key in ["extensionInsufficientReason", "supportingEntityInsufficientReason"]:
            if not escape.get(key):
                findings.append(finding("ESCAPE_RATIONALE_INCOMPLETE", "BLOCKING", "Escape %s lacks %s" % (escape.get("requirementId"), key)))

    text = flatten_text(artifacts)
    for term in P3_LEAK_TERMS:
        if term in text:
            findings.append(finding("PRODUCT_PLANNING_LEAK", "BLOCKING", "P3 vocabulary leak: %s" % term))
    for term in P4_LEAK_TERMS:
        if term in text:
            findings.append(finding("IMPLEMENTATION_LEAK", "BLOCKING", "P4 implementation leak: %s" % term))

    duplicate_modules = {}
    for item in mapping.get("requirementMappings", []):
        duplicate_modules.setdefault(item.get("requirementId"), set()).add(item.get("canonicalModule"))
    for req_id, owners in duplicate_modules.items():
        real_owners = {owner for owner in owners if owner}
        if len(real_owners) > 1:
            findings.append(finding("MODULE_MAPPING_CONFLICT", "BLOCKING", "Requirement %s maps to multiple modules: %s" % (req_id, sorted(real_owners))))

    trace = mapping.get("traceabilityContract", {})
    for item in required_failures(trace.get("requirements", [])):
        findings.append(finding(
            "P2_REQUIRED_REQUIREMENT_UNMAPPED",
            "BLOCKING",
            "Required requirement %s is not mapped by P2: %s" % (item.get("requirementId"), item.get("reason", "")),
        ))

    return findings


def accounted_requirement_ids(trace_requirements, mapped_ids, mapping_ids):
    accounted = set()
    for item in trace_requirements:
        if item.get("criticality") != "REQUIRED":
            continue
        state = item.get("state")
        rid = item.get("requirementId")
        if state in {"MAPPED", "DIRECTLY_MAPPED"} and rid in mapped_ids:
            accounted.add(rid)
        elif state == "ACCOUNTED_BY_PARENT_MAPPING" and (item.get("mappingId") in mapping_ids or item.get("parentRequirementId") in accounted):
            accounted.add(rid)
        elif state in {"CROSS_CUTTING_PASSTHROUGH", "NOT_APPLICABLE"}:
            accounted.add(rid)
    return accounted


def flatten_text(value):
    if isinstance(value, dict):
        return " ".join(flatten_text(child) for child in value.values())
    if isinstance(value, list):
        return " ".join(flatten_text(child) for child in value)
    return str(value)


def summarize(customer_requirements, artifacts, findings, repair_attempts):
    required_ids = required_requirement_ids(customer_requirements)
    mappings = artifacts.get("canonicalMapping", {}).get("requirementMappings", [])
    mapped = {item.get("requirementId") for item in mappings if item.get("requirementId")}
    trace = artifacts.get("canonicalMapping", {}).get("traceabilityContract", {})
    trace_required = [item for item in trace.get("requirements", []) if item.get("criticality") == "REQUIRED"]
    directly_mapped = len([item for item in trace_required if item.get("state") in {"MAPPED", "DIRECTLY_MAPPED"}])
    accounted_by_parent = len([item for item in trace_required if item.get("state") == "ACCOUNTED_BY_PARENT_MAPPING"])
    cross_cutting = len([item for item in trace_required if item.get("state") == "CROSS_CUTTING_PASSTHROUGH"])
    not_applicable = len([item for item in trace_required if item.get("state") == "NOT_APPLICABLE"])
    blocked = len([item for item in trace_required if item.get("state") == "BLOCKED"])
    unmapped = len([item for item in trace_required if item.get("state") == "UNMAPPED"])
    accounted_total = directly_mapped + accounted_by_parent + cross_cutting
    counts = {strategy: 0 for strategy in STRATEGIES}
    for item in mappings:
        if item.get("classification") in counts:
            counts[item["classification"]] += 1
    escape_plan = artifacts.get("canonicalEscapePlan", {}).get("escapes", [])
    blocking_escapes = sum(1 for item in escape_plan if item.get("blocking"))
    blocking_findings = [item for item in findings if item["severity"] == "BLOCKING"]
    human_findings = [item for item in findings if item["severity"] == "HUMAN_REQUIRED"]
    coverage = len(required_ids & mapped) / len(required_ids) if required_ids else 1.0
    conflict_count = sum(1 for item in findings if "CONFLICT" in item["code"])
    module_conflict_count = sum(1 for item in findings if item["code"] in {"MODULE_MAPPING_CONFLICT", "MAPPED_REQUIREMENT_USES_DISABLED_MODULE"})
    expected_roles = {item.get("id") for item in explicit_roles(customer_requirements)}
    actual_roles = {item.get("id") for item in artifacts.get("roleCapabilityMatrix", {}).get("roles", [])}
    explicit_role_coverage = round(len(expected_roles & actual_roles) / len(expected_roles), 4) if expected_roles else 1.0
    if blocking_findings:
        status = "FAIL"
    elif human_findings:
        status = "MANUAL_REVIEW_REQUIRED"
    elif blocking_escapes:
        status = "MANUAL_REVIEW_REQUIRED"
    else:
        status = "PASS"
    fit = fit_for(counts, blocking_escapes, conflict_count)
    return {
        "schemaVersion": 1,
        "status": status,
        "schemaValidation": "PASS" if not any(item["code"].startswith("SCHEMA") for item in findings) else "FAIL",
        "coverage": {"requiredCount": len(required_ids), "mappedCount": len(required_ids & mapped), "ratio": round(coverage, 4)},
        "directReuseCount": counts["DIRECT_REUSE"],
        "configurationRelabelCount": counts["CONFIGURATION_RELABEL"],
        "domainExtensionCount": counts["DOMAIN_EXTENSION"],
        "supportingEntityCount": counts["CUSTOMER_SUPPORTING_ENTITY"],
        "escapeCount": counts["CANONICAL_ESCAPE_REQUIRED"],
        "blockingEscapeCount": blocking_escapes,
        "conflictCount": conflict_count,
        "explicitRoleCoverage": explicit_role_coverage,
        "traceabilityContractVersion": artifacts.get("canonicalMapping", {}).get("traceabilityContract", {}).get("contractVersion"),
        "traceabilityCoverage": artifacts.get("canonicalMapping", {}).get("traceabilityContract", {}).get("summary", {}),
        "traceabilityAccounting": {
            "requiredTotal": len(trace_required),
            "directlyMapped": directly_mapped,
            "accountedByParent": accounted_by_parent,
            "crossCuttingPassthrough": cross_cutting,
            "notApplicable": not_applicable,
            "blocked": blocked,
            "unmapped": unmapped,
            "accountedTotal": accounted_total,
            "unaccountedTotal": blocked + unmapped,
        },
        "moduleMappingConflictCount": module_conflict_count,
        "escapeRecheckedCount": counts["CANONICAL_ESCAPE_REQUIRED"] + counts["DOMAIN_EXTENSION"] + counts["CUSTOMER_SUPPORTING_ENTITY"],
        "escapeDowngradedToExtensionCount": counts["DOMAIN_EXTENSION"],
        "escapeDowngradedToSupportingEntityCount": counts["CUSTOMER_SUPPORTING_ENTITY"],
        "repairAttempts": repair_attempts,
        "fit": fit,
        "nextPhaseAllowed": "P3" if status == "PASS" else None,
        "findings": findings,
    }


def fit_for(counts, blocking_escapes, conflict_count):
    total = sum(counts.values()) or 1
    if blocking_escapes or conflict_count or counts["CANONICAL_ESCAPE_REQUIRED"]:
        return "LOW_FIT"
    if counts["DOMAIN_EXTENSION"] / total > 0.45:
        return "MEDIUM_FIT"
    return "HIGH_FIT"
