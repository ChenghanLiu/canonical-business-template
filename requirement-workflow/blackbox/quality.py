"""Fail-closed quality gates for Black-Box Acceptance Plans."""

from models import (
    CRITICALITIES,
    EVIDENCE_REQUIREMENTS,
    FORBIDDEN_PLAN_FIELDS,
    STATUS_FAIL,
    STATUS_NEEDS_CLARIFICATION,
    STATUS_PASS,
)


def find_forbidden_fields(value, path=""):
    findings = []
    if isinstance(value, dict):
        for key, item in value.items():
            current = "%s.%s" % (path, key) if path else key
            if key in FORBIDDEN_PLAN_FIELDS:
                findings.append({"code": "IMPLEMENTATION_SPECIFIC_FIELD", "path": current, "message": "Acceptance Plan contains implementation-specific runtime truth."})
            findings.extend(find_forbidden_fields(item, current))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            findings.extend(find_forbidden_fields(item, "%s[%d]" % (path, index)))
    return findings


def validate_acceptance_plan(plan):
    findings = []
    if plan.get("acceptancePlanVersion") != "black-box-acceptance-plan-v1":
        findings.append({"code": "INVALID_PLAN_VERSION", "message": "Unexpected acceptance plan version."})
    source_ids = {item.get("requirementId") for item in plan.get("sourceRequirements") or []}
    obligation_ids = []
    required_covered = set()
    for obligation in plan.get("acceptanceObligations") or []:
        oid = obligation.get("obligationId")
        if not oid:
            findings.append({"code": "MISSING_OBLIGATION_ID", "message": "Obligation is missing obligationId."})
        obligation_ids.append(oid)
        refs = obligation.get("sourceRequirementIds") or []
        if not refs:
            findings.append({"code": "OBLIGATION_WITHOUT_PROVENANCE", "obligationId": oid, "message": "Obligation lacks source requirement provenance."})
        for ref in refs:
            if ref not in source_ids:
                findings.append({"code": "BAD_SOURCE_REFERENCE", "obligationId": oid, "sourceRequirementId": ref, "message": "Obligation references a nonexistent source requirement."})
            else:
                required_covered.add(ref)
        if obligation.get("criticality") not in CRITICALITIES:
            findings.append({"code": "INVALID_CRITICALITY", "obligationId": oid, "message": "Invalid obligation criticality."})
        evidence = obligation.get("evidenceRequirements") or []
        invalid_evidence = [item for item in evidence if item not in EVIDENCE_REQUIREMENTS]
        if invalid_evidence:
            findings.append({"code": "INVALID_EVIDENCE_REQUIREMENT", "obligationId": oid, "actual": invalid_evidence})
        if obligation.get("criticality") != "DOCUMENTARY" and not evidence:
            findings.append({"code": "MISSING_EVIDENCE_REQUIREMENTS", "obligationId": oid, "message": "Executable obligation requires evidence requirements."})
        if obligation.get("criticality") == "REQUIRED" and not str(obligation.get("expectedResult") or "").strip():
            findings.append({"code": "MISSING_EXPECTED_RESULT", "obligationId": oid, "message": "Required obligation lacks business expected result."})
        if obligation.get("negativeCase") and "NEGATIVE_BEHAVIOR" not in evidence:
            findings.append({"code": "NEGATIVE_EVIDENCE_MISSING", "obligationId": oid, "message": "Negative obligation must require NEGATIVE_BEHAVIOR evidence."})
        if obligation.get("sideEffects") and "PERSISTENCE" not in evidence:
            findings.append({"code": "SIDE_EFFECT_EVIDENCE_TOO_WEAK", "obligationId": oid, "message": "Cross-entity side effects require persistence-capable evidence."})
    duplicate_ids = {oid for oid in obligation_ids if oid and obligation_ids.count(oid) > 1}
    for oid in sorted(duplicate_ids):
        findings.append({"code": "DUPLICATE_OBLIGATION_ID", "obligationId": oid})
    for source in plan.get("sourceRequirements") or []:
        if source.get("classification") == "REQUIRED" and source.get("requirementId") not in required_covered:
            findings.append({"code": "UNACCOUNTED_REQUIRED_REQUIREMENT", "requirementId": source.get("requirementId")})
    for ambiguity in plan.get("ambiguities") or []:
        if ambiguity.get("blocking"):
            findings.append({"code": "BLOCKING_AMBIGUITY", "ambiguityId": ambiguity.get("ambiguityId"), "sourceRequirementId": ambiguity.get("sourceRequirementId")})
    findings.extend(find_forbidden_fields(plan))
    status = STATUS_PASS
    if any(item["code"] == "BLOCKING_AMBIGUITY" for item in findings):
        status = STATUS_NEEDS_CLARIFICATION
    elif findings:
        status = STATUS_FAIL
    return {"status": status, "findings": findings}

