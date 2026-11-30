"""Fail-closed quality gates for Black-Box Acceptance Plans."""

from evidence import EVIDENCE_MODALITIES, evidence_errors
from observability import observation_modalities, observation_errors, observation_evidence
from semantic_compiler import METHOD, SemanticCompilationError, validate_semantic_result
from freeze import data_hash
from requirement_resolution import RequirementResolutionError, resolved_requirements_artifact, validate_resolution_result

from models import (
    CRITICALITIES,
    EVIDENCE_REQUIREMENTS,
    FORBIDDEN_PLAN_FIELDS,
    STATUS_FAIL,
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
    if plan.get("compilationMethod") != METHOD:
        findings.append({"code": "INVALID_COMPILATION_METHOD"})
    sources = plan.get("sourceRequirements") or []
    try:
        for source in sources:
            if source["provenance"]["textHash"] != data_hash({"text": source["text"]})[:16]:
                raise SemanticCompilationError("Original source text hash mismatch.")
        resolution = plan.get("requirementsResolution")
        if resolution:
            raw_sources = []
            for source in sources:
                value = dict(source)
                value["text"] = source["text"]
                raw_sources.append(value)
            raw_result = {"schemaVersion": 1, "rawRequirementsHash": plan["source"]["requirementsHash"],
                          "resolutions": resolution["resolutions"]}
            validate_resolution_result(raw_result, raw_sources, plan["source"]["requirementsHash"])
            expected_resolution = resolved_requirements_artifact(raw_sources, raw_result)
            if resolution != expected_resolution:
                raise SemanticCompilationError("Frozen requirements resolution artifact mismatch.")
            if plan["source"].get("resolvedRequirementsHash") != resolution["resolvedRequirementsHash"] or \
                    plan["source"].get("requirementsResolutionHash") != resolution["requirementsResolutionHash"]:
                raise SemanticCompilationError("Frozen requirements resolution hash mismatch.")
            semantic_sources = []
            for source in sources:
                resolved = next(item for item in resolution["requirements"] if item["requirementId"] == source["requirementId"])
                if source.get("resolvedText") != resolved["resolvedText"] or source.get("resolutionIds") != resolved["resolutionIds"]:
                    raise SemanticCompilationError("Plan source requirement resolution mismatch.")
                value = dict(source)
                value["text"] = source["resolvedText"]
                semantic_sources.append(value)
            requirements_hash = resolution["resolvedRequirementsHash"]
        else:
            semantic_sources = sources
            requirements_hash = plan["source"]["requirementsHash"]
        semantic = {
            "schemaVersion": 1, "requirementsHash": requirements_hash,
            "obligations": [{
                "obligationId": o["obligationId"], "sourceRequirementIds": o["sourceRequirementIds"],
                "sourceQuotes": o.get("sourceQuotes") or {o["sourceRequirementIds"][0]: o["sourceQuote"]},
                "actor": o["actor"], "preconditions": o["preconditions"],
                "observation": o["observableBehavior"], "sideEffects": o["sideEffects"],
                "semanticKey": o.get("semanticKey"), "factKind": "BUSINESS_OBSERVABLE",
            } for o in plan.get("acceptanceObligations") or []],
            "ambiguities": [{key: a[key] for key in ("ambiguityId", "sourceRequirementId", "sourceQuote", "issue", "impact")}
                            for a in plan.get("ambiguities") or []],
        }
        if plan.get("sourceAccounting") is not None:
            semantic["sourceAccounting"] = plan["sourceAccounting"]
        validate_semantic_result(semantic, semantic_sources, requirements_hash, require_observations=True)
    except (SemanticCompilationError, RequirementResolutionError, KeyError, TypeError, IndexError) as exc:
        findings.append({"code": "INVALID_SEMANTIC_CONTRACT", "message": str(exc)})
    if plan.get("acceptancePlanVersion") != "black-box-acceptance-plan-v1":
        findings.append({"code": "INVALID_PLAN_VERSION", "message": "Unexpected acceptance plan version."})
    source_ids = {item.get("requirementId") for item in plan.get("sourceRequirements") or []}
    obligation_ids = []
    required_covered = set()
    source_accounting = plan.get("sourceAccounting") or {}
    for obligation in plan.get("acceptanceObligations") or []:
        oid = obligation.get("obligationId")
        if not oid:
            findings.append({"code": "MISSING_OBLIGATION_ID", "message": "Obligation is missing obligationId."})
        obligation_ids.append(oid)
        refs = obligation.get("sourceRequirementIds") or []
        source_map = {s.get("requirementId"): s for s in sources}
        if not refs or any(ref not in source_map for ref in refs) or any(obligation.get("criticality") != source_map[ref].get("classification") for ref in refs):
            findings.append({"code": "SOURCE_CLASSIFICATION_OR_ATOMICITY_MISMATCH", "obligationId": oid})
        quotes = obligation.get("sourceQuotes") or {}
        if refs and quotes and obligation.get("sourceQuote") != quotes.get(refs[0]):
            findings.append({"code": "SOURCE_PRIMARY_QUOTE_MISMATCH", "obligationId": oid})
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
        if obligation.get("criticality") != "DOCUMENTARY":
            for message in evidence_errors(obligation):
                findings.append({"code": "INVALID_EVIDENCE_CONTRACT", "obligationId": oid, "message": message})
            observation = obligation.get("observableBehavior")
            expected_modalities = observation_modalities(observation)
            if observation_errors(observation):
                findings.append({"code": "UNRESOLVED_OBSERVATION", "obligationId": oid})
            elif set(evidence).intersection(EVIDENCE_MODALITIES) != set(expected_modalities):
                findings.append({"code": "IMPOSSIBLE_EVIDENCE_MODALITY", "obligationId": oid, "expectedModalities": expected_modalities})
            elif set(evidence) != set(observation_evidence(observation)):
                findings.append({"code": "EVIDENCE_STRENGTH_MISMATCH", "obligationId": oid})
            if not isinstance(observation, dict) or obligation.get("expectedResult") != observation.get("predicate"):
                findings.append({"code": "EXPECTED_RESULT_OBSERVATION_MISMATCH", "obligationId": oid})
            if not isinstance(observation, dict) or obligation.get("action") != observation.get("trigger"):
                findings.append({"code": "ACTION_OBSERVATION_MISMATCH", "obligationId": oid})
            if isinstance(observation, dict):
                negative_type = observation.get("negativeCaseType")
                if obligation.get("negativeCase") != (negative_type != "NONE") or obligation.get("negativeCaseType") != (negative_type if negative_type != "NONE" else ""):
                    findings.append({"code": "NEGATIVE_SEMANTICS_MISMATCH", "obligationId": oid})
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
        if source.get("classification") == "REQUIRED" and source.get("requirementId") not in required_covered and not (
            source_accounting.get(source.get("requirementId"), {}).get("classification") == "NON_BUSINESS_CONTEXT"):
            findings.append({"code": "UNACCOUNTED_REQUIRED_REQUIREMENT", "requirementId": source.get("requirementId")})
    findings.extend(find_forbidden_fields(plan))
    status = STATUS_PASS
    if findings:
        status = STATUS_FAIL
    return {"status": status, "findings": findings}
