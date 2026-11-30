"""Canonical findings from existing independent acceptance results."""

from findings import combine_evidence_refs, make_finding, validate_findings
from freeze import data_hash


def host_findings(receipt, evidence_path):
    """Readiness observations remain findings, not a second acceptance score."""
    rows = receipt.get("checks", [])
    if not rows and receipt.get("status") == "BLOCKED":
        rows = [dict(receipt, obligationId="execution")]
    return validate_findings([make_finding(
        "host:" + str(row["obligationId"]), "HOST_READINESS", row["failureOwner"],
        "Declared served control is available.", row["actualResult"],
        evidence_refs=[evidence_path], evidence=row)
        for row in rows if row.get("status") in {"FAIL", "BLOCKED"}])


def collect_findings(stage3_result=None, stage4_result=None, stage5_result=None):
    """Keep native acceptance evidence; construct every repair item identically."""
    findings = []
    causes = {}
    for label, stage, result, default_owner in [
        ("stage3", "STAGE_3_BACKEND_API", stage3_result or {}, "ACCEPTANCE_ADAPTER"),
        ("stage4", "STAGE_4_BROWSER_E2E", stage4_result or {}, "BROWSER_ADAPTER"),
    ]:
        for item in result.get("obligationResults") or []:
            if item.get("status") == "PASS":
                continue
            refs = []
            for field in ["evidenceRefs", "browserEvidenceRefs", "screenshotRefs",
                          "networkEvidenceRefs", "consoleEvidenceRefs", "readBackEvidenceRefs"]:
                refs = combine_evidence_refs(refs, item.get(field, []))
            receipt = item.get("caseReceipt", {})
            primary = item.get("evidenceFailure", {}).get("primaryFailureId")
            cause = (label, data_hash(receipt.get("identity")), data_hash(receipt.get("contexts")), primary) if primary else None
            if cause in causes:
                existing = causes[cause]
                existing["evidence"].setdefault("affectedObligationIds", [existing["obligationId"]]).append(item["obligationId"])
                existing["evidenceRefs"] = combine_evidence_refs(existing["evidenceRefs"], refs)
                existing["sourceRequirementIds"] = list(dict.fromkeys(existing.get("sourceRequirementIds", []) + item.get("sourceRequirementIds", [])))
                continue
            findings.append(make_finding(
                "%s:%s" % (label, item.get("obligationId")), stage,
                item.get("failureOwner") or default_owner,
                item.get("expectedResult"), item.get("actualResult"),
                evidence_refs=refs, evidence=item,
                obligation_id=item.get("obligationId"),
                source_requirement_ids=item.get("sourceRequirementIds") or [],
            ))
            if cause:
                causes[cause] = findings[-1]
    stage5 = stage5_result or {}
    visual = stage5.get("visualQa") or stage5.get("visualQA") or stage5
    for item in visual.get("blockingFindings") or []:
        findings.append(make_finding(
            "stage5-visual:%s:%s" % (item.get("code"), len(findings) + 1),
            "STAGE_5_VISUAL_QA", item.get("failureOwner", "CUSTOMER_UI"),
            "Generated customer UI has no customer-blocking visual/layout defect.",
            item.get("message"),
            evidence_refs=combine_evidence_refs(visual.get("screenshotRefs", []), item.get("screenshotRefs", [])),
            evidence=item, obligation_id=item.get("obligationId"),
            source_requirement_ids=item.get("sourceRequirementIds") or [],
        ))
    for item in (stage5.get("uiDiversity") or {}).get("templateCollapseFindings") or []:
        findings.append(make_finding(
            "stage5-diversity:%s:%s" % (item.get("code"), len(findings) + 1),
            "STAGE_5_UI_DIVERSITY", item.get("failureOwner", "CUSTOMER_UI"),
            "Requirement-grounded UI structure does not collapse to a renamed generic template.",
            item.get("message"), evidence=item,
        ))
    return validate_findings(findings)
