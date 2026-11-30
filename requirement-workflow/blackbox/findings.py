"""Shared internal finding contract for black-box verification and repair."""

import json


FINDING_CONTRACT_VERSION = "black-box-finding-v1"
REPAIRABLE_OWNERS = frozenset({"CUSTOMER_CODE", "CUSTOMER_UI"})
FAILURE_OWNERS = REPAIRABLE_OWNERS | frozenset({
    "ACCEPTANCE_ADAPTER", "BROWSER_ADAPTER", "FRAMEWORK", "ENVIRONMENT",
    "CUSTOMER_RUNTIME", "DELIVERY", "PROVIDER", "ACCEPTANCE_BINDING",
})
CORE_FIELDS = frozenset({
    "findingId", "stage", "failureOwner", "expectedResult", "actualResult",
    "evidenceRefs",
})
CONTEXT_FIELDS = frozenset({"obligationId", "sourceRequirementIds", "evidence", "repairable"})


class FindingContractError(ValueError):
    failureOwner = "FRAMEWORK"


def _invalid(message):
    raise FindingContractError("FRAMEWORK_FINDING_CONTRACT_ERROR: %s" % message)


def _string_list(value, field):
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        _invalid("%s must be a list of non-empty strings" % field)


def combine_evidence_refs(*groups):
    refs = []
    for group in groups:
        _string_list(group, "evidenceRefs")
        refs.extend(group)
    return list(dict.fromkeys(refs))


def validate_finding(finding):
    if not isinstance(finding, dict):
        _invalid("finding must be an object")
    missing = CORE_FIELDS.difference(finding)
    unknown = set(finding).difference(CORE_FIELDS | CONTEXT_FIELDS)
    if missing:
        _invalid("missing core fields: %s" % ", ".join(sorted(missing)))
    if unknown:
        _invalid("unknown fields: %s" % ", ".join(sorted(unknown)))
    for field in CORE_FIELDS.difference({"evidenceRefs"}):
        if not isinstance(finding[field], str) or not finding[field].strip():
            _invalid("%s must be a non-empty string" % field)
    if finding["failureOwner"] not in FAILURE_OWNERS:
        _invalid("unknown failureOwner: %s" % finding["failureOwner"])
    if "repairable" in finding and type(finding["repairable"]) is not bool:
        _invalid("repairable must be a boolean")
    _string_list(finding["evidenceRefs"], "evidenceRefs")
    if "obligationId" in finding and finding["obligationId"] is not None:
        if not isinstance(finding["obligationId"], str) or not finding["obligationId"].strip():
            _invalid("obligationId must be null or a non-empty string")
    if "sourceRequirementIds" in finding:
        _string_list(finding["sourceRequirementIds"], "sourceRequirementIds")
    if "evidence" in finding and not isinstance(finding["evidence"], dict):
        _invalid("evidence must be an object")
    if not finding["evidenceRefs"] and not finding.get("evidence"):
        _invalid("finding must reference or include failure evidence")
    try:
        json.dumps(finding, allow_nan=False)
    except (TypeError, ValueError):
        _invalid("finding must contain JSON-serializable evidence")
    return finding


def validate_findings(findings):
    if not isinstance(findings, list):
        _invalid("findings must be a list")
    ids = set()
    for finding in findings:
        validate_finding(finding)
        if finding["findingId"] in ids:
            _invalid("duplicate findingId: %s" % finding["findingId"])
        ids.add(finding["findingId"])
    return findings


def make_finding(finding_id, stage, failure_owner, expected_result, actual_result,
                 evidence_refs=None, evidence=None, obligation_id=None,
                 source_requirement_ids=None, repairable=None):
    finding = {
        "findingId": finding_id,
        "stage": stage,
        "failureOwner": failure_owner,
        "expectedResult": expected_result,
        "actualResult": actual_result,
        "evidenceRefs": [] if evidence_refs is None else evidence_refs,
    }
    if evidence is not None:
        finding["evidence"] = evidence
    if repairable is not None:
        finding["repairable"] = repairable
    if obligation_id is not None:
        finding["obligationId"] = obligation_id
    if source_requirement_ids is not None:
        finding["sourceRequirementIds"] = source_requirement_ids
    validate_finding(finding)
    return json.loads(json.dumps(finding))


def is_repairable(finding):
    validate_finding(finding)
    return finding["failureOwner"] in REPAIRABLE_OWNERS and finding.get("repairable", True)
