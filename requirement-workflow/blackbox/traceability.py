"""Traceability helpers for source requirements and acceptance obligations."""


def build_coverage_matrix(source_requirements, obligations, source_accounting=None):
    by_requirement = {item["requirementId"]: [] for item in source_requirements}
    by_obligation = {}
    for obligation in obligations:
        oid = obligation["obligationId"]
        by_obligation[oid] = list(obligation.get("sourceRequirementIds") or [])
        for req_id in obligation.get("sourceRequirementIds") or []:
            by_requirement.setdefault(req_id, []).append(
                {
                    "obligationId": oid,
                    "evidenceRequirements": list(obligation.get("evidenceRequirements") or []),
                    "criticality": obligation.get("criticality"),
                }
            )
    unaccounted = [
        req["requirementId"]
        for req in source_requirements
        if req.get("classification") == "REQUIRED" and not by_requirement.get(req["requirementId"]) and not (
            source_accounting and source_accounting.get(req["requirementId"], {}).get("classification") == "NON_BUSINESS_CONTEXT")
    ]
    return {
        "schemaVersion": 1,
        "sourceToObligations": by_requirement,
        "obligationToSources": by_obligation,
        "unaccountedRequiredRequirementIds": unaccounted,
    }
