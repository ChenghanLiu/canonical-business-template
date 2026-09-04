"""Canonical findings from existing independent acceptance results."""

from findings import combine_evidence_refs, make_finding, validate_findings


def collect_findings(stage3_result=None, stage4_result=None, stage5_result=None):
    """Keep native acceptance evidence; construct every repair item identically."""
    findings = []
    for label, stage, result, default_owner in [
        ("stage3", "STAGE_3_BACKEND_API", stage3_result or {}, "CUSTOMER_CODE"),
        ("stage4", "STAGE_4_BROWSER_E2E", stage4_result or {}, "CUSTOMER_CODE"),
    ]:
        for item in result.get("obligationResults") or []:
            if item.get("status") == "PASS":
                continue
            refs = []
            for field in ["evidenceRefs", "browserEvidenceRefs", "screenshotRefs",
                          "networkEvidenceRefs", "consoleEvidenceRefs", "readBackEvidenceRefs"]:
                refs = combine_evidence_refs(refs, item.get(field, []))
            findings.append(make_finding(
                "%s:%s" % (label, item.get("obligationId")), stage,
                item.get("failureOwner", default_owner),
                item.get("expectedResult"), item.get("actualResult"),
                evidence_refs=refs, evidence=item,
                obligation_id=item.get("obligationId"),
                source_requirement_ids=item.get("sourceRequirementIds") or [],
            ))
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
