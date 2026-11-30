"""Frozen evidence vocabulary and stage selection, without text interpretation."""

EVIDENCE_MODALITIES = frozenset({"BACKEND_API", "BROWSER", "VISUAL"})
EVIDENCE_STRENGTHS = frozenset({"PERSISTENCE", "AUTHORIZATION", "NEGATIVE_BEHAVIOR"})


class EvidenceContractError(ValueError):
    pass


def evidence_errors(obligation):
    evidence = obligation.get("evidenceRequirements")
    if not isinstance(evidence, list) or any(not isinstance(item, str) for item in evidence):
        return ["evidenceRequirements must be a list of evidence tokens"]
    errors = []
    if set(evidence) - (EVIDENCE_MODALITIES | EVIDENCE_STRENGTHS):
        errors.append("unknown evidence requirement")
    if len(evidence) != len(set(evidence)):
        errors.append("duplicate evidence requirement")
    if not EVIDENCE_MODALITIES.intersection(evidence):
        errors.append("an explicit observation modality is required; strength is not routing")
    if "VISUAL" in evidence and "BROWSER" not in evidence:
        errors.append("VISUAL requires BROWSER obligation accounting as well as the stage-level visual gate")
    return errors


def select_obligations(plan, modality, required_only=True):
    if modality not in EVIDENCE_MODALITIES:
        raise EvidenceContractError("A stage must select an observation modality, not evidence strength.")
    selected = []
    for obligation in plan.get("acceptanceObligations") or []:
        criticality = obligation.get("criticality")
        if criticality not in {"REQUIRED", "OPTIONAL", "DOCUMENTARY"}:
            raise EvidenceContractError("Invalid obligation criticality.")
        if criticality == "DOCUMENTARY":
            continue
        errors = evidence_errors(obligation)
        if errors:
            raise EvidenceContractError("%s: %s" % (obligation.get("obligationId"), "; ".join(errors)))
        if (not required_only or criticality == "REQUIRED") and modality in obligation["evidenceRequirements"]:
            selected.append(obligation)
    return selected
