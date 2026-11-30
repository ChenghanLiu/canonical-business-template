"""Single deterministic judgment authority for fixed-host behavior receipts.

The host owns observations/correlation; frozen callbacks own business assertions.
Legacy command receipts are read by their version-1 consumers, never upgraded to
this contract by guessing evidence from status codes or arbitrary nested JSON.
"""

from freeze import data_hash
from actor_contract import actor_members
from browser_diagnostics import critical_console_errors, critical_network_errors, unavailable_image_diagnostic
from artifact_compatibility import contract_hash, PROOF_FILES

VERSION = "behavior-first-case-v1"


def judge(result, obligation, modality, identity, trusted_contexts, unavailable_resources=None):
    receipt = result.get("caseReceipt") or {}
    reasons = []
    owner = "BROWSER_ADAPTER" if modality == "browser" else "ACCEPTANCE_ADAPTER"
    execution = receipt.get("execution", "FRAMEWORK_ERROR")
    observations = receipt.get("observations", [])
    assertions = receipt.get("assertions", [])
    claims = receipt.get("claims", [])
    by_id = {o.get("id"): o for o in observations}
    checks = {a.get("id"): a for a in assertions}
    contexts = receipt.get("contexts", [])
    valid = (receipt.get("version") == VERSION and receipt.get("identity") == identity
             and receipt.get("caseId") == obligation.get("obligationId")
             and {"backend": "BACKEND_API", "browser": "BROWSER"}.get(modality) in obligation.get("evidenceRequirements", [])
             and execution in {"EXECUTED", "BLOCKED_DEPENDENCY", "FRAMEWORK_ERROR"}
             and len(by_id) == len(observations) and len(checks) == len(assertions)
             and bool(contexts))
    valid = valid and all(o.get("context") in contexts for o in observations)
    valid = valid and all(a.get("observationIds") and all(i in by_id for i in a["observationIds"]) for a in assertions)
    valid = valid and all(context in trusted_contexts for context in contexts)
    if not valid:
        reasons.append("Invalid or foreign scoped case receipt.")
        execution, owner = "FRAMEWORK_ERROR", "FRAMEWORK"
    try:
        required_actors = actor_members(obligation.get("actor"))
    except ValueError as exc:
        required_actors = ()
        valid = False
        execution, owner = "FRAMEWORK_ERROR", "FRAMEWORK"
        reasons.append(str(exc))

    def proved(refs, observation_ids=()):
        return bool(refs) and all(ref in checks and checks[ref].get("passed") is True
                                 and checks[ref].get("purpose") != "PRECONDITION" for ref in refs) and all(
            any(oid in checks[ref]["observationIds"] for ref in refs) for oid in observation_ids)

    def paired(claim):
        pairs = claim.get("pairs", [])
        return bool(pairs) and all(
            p.get("before") in by_id and p.get("after") in by_id
            and p["before"] != p["after"] and proved(p.get("assertions"), [p["before"], p["after"]]) for p in pairs)

    def state_proved(claim, kind):
        return paired(claim) if claim.get("kind") == "PRESERVATION" else (
            claim.get("kind") == kind and bool(claim.get("observations"))
            and proved(claim.get("assertions"), claim["observations"]))

    def identified(target):
        principal = target.get("principal") or {}
        login = by_id.get(principal.get("observationId"), {})
        return (principal.get("subject") is not None and principal.get("role") and principal.get("actor")
                and principal.get("sessionId") == target.get("sessionId") == login.get("sessionId")
                and login.get("context") == target.get("context")
                and 200 <= login.get("status", 0) < 300
                and proved(principal.get("assertions"), [login.get("id")]))

    def target_exists(claim, target):
        witness = claim.get("targetWitness") or {}
        observation = by_id.get(witness.get("observation"), {})
        return (identified(observation) and observation.get("context") == target.get("context")
                and observation.get("method") in {"GET", "HEAD", "OPTIONS"}
                and 200 <= observation.get("status", 0) < 300
                and proved(witness.get("assertions"), [observation.get("id"), target.get("id")]))

    def actor_scoped(claim, actor):
        if not isinstance(obligation.get("actor"), dict):
            return True
        targets = ([claim["target"]] if claim.get("target") else
                   claim.get("operations") if claim.get("kind") == "PRESERVATION" else claim.get("observations"))
        targets = [by_id.get(ref, {}) for ref in targets or []]
        targets = [target for target in targets if not target.get("authentication")]
        return bool(targets) and all(identified(target) and target["principal"]["actor"] == actor
                                     for target in targets)

    def authorized(claim, actor=None):
        target = by_id.get(claim.get("target"), {})
        principal = target.get("principal") or {}
        anonymous = (claim.get("decision") == "DENY" and principal.get("kind") == "ANONYMOUS"
                     and target.get("credentialFree") is True and bool(target.get("sessionId"))
                     and principal.get("sessionId") == target.get("sessionId"))
        if not ((identified(target) or anonymous) and (not actor or actor == principal.get("actor"))
                and proved(claim.get("assertions"), [target.get("id")])):
            return False
        if modality == "browser" and not (claim.get("uiObservations") and proved(claim.get("uiAssertions"), claim["uiObservations"])
                and all(by_id[i].get("sessionId") == target.get("sessionId") and by_id[i].get("principal") == principal
                        and by_id[i].get("context") == target.get("context") for i in claim["uiObservations"])):
            return False
        if claim.get("decision") == "ALLOW":
            return 200 <= target.get("status", 0) < 300
        if claim.get("decision") == "DENY":
            return ((target.get("status") in {401, 403} or (target.get("status") == 404 and target_exists(claim, target)))
                    and proved(claim.get("disclosureAssertions"), [target.get("id")])
                    and (target.get("method") in {"GET", "HEAD", "OPTIONS"} or paired(claim)))
        return False

    def negative_property_proved(claim, actor):
        observation = obligation.get("observableBehavior") or {}
        if (modality != "backend" or observation.get("behavior") != "PROPERTY"
                or observation.get("negativeCaseType") != "NEGATIVE_BEHAVIOR"):
            return False
        if claim.get("kind") == "READ_BACK":
            targets = claim.get("observations") or []
        elif claim.get("kind") == "AUTHORIZATION" and claim.get("decision") == "ALLOW" and authorized(claim, actor):
            targets = [claim.get("target")]
        else:
            return False
        # Absence in a successful read model is a predicate, not a rejected
        # operation. Identity-only, error, mutation and unasserted reads cannot prove it.
        return bool(targets) and proved(claim.get("assertions"), targets) and all(
            by_id.get(target, {}).get("kind") == "HTTP"
            and not by_id[target].get("authentication")
            and by_id[target].get("method") in {"GET", "HEAD", "OPTIONS"}
            and 200 <= by_id[target].get("status", 0) < 300
            and any(checks[ref].get("purpose") == "BUSINESS" and target in checks[ref]["observationIds"]
                    for ref in claim["assertions"])
            for target in targets)

    requirements = set(obligation.get("evidenceRequirements") or [])
    # An executed counterexample remains a FAIL even if secondary captures are
    # missing. Invalid identity, however, cannot become a customer repair oracle.
    unavailable_diagnostics, customer_diagnostics = [], []
    if valid and modality == "browser":
        for event in critical_console_errors(result):
            attributed = unavailable_image_diagnostic(event, result, unavailable_resources or {})
            if attributed:
                unavailable_diagnostics.append(attributed)
            else:
                customer_diagnostics.append(event)
        customer_diagnostics.extend(critical_network_errors(result))
    diagnostic_failure = bool(customer_diagnostics)
    counterexample = valid and (any(a.get("passed") is False and a.get("purpose") != "PRECONDITION" for a in assertions)
                               or receipt.get("customerFailure") or diagnostic_failure)
    if valid and not counterexample:
        if any(a.get("purpose") == "PRECONDITION" and a.get("passed") is False for a in assertions):
            reasons.append("Required context precondition was not established.")
        if unavailable_diagnostics:
            reasons.append("Critical browser diagnostics depend on unavailable external image inputs; customer causality unproven.")
        if execution != "EXECUTED":
            reasons.append(result.get("actualResult") or "Execution prerequisite unavailable.")
        if not any(a.get("purpose") not in {"IDENTITY", "PRECONDITION"} and a.get("passed") and any(not by_id[i].get("authentication") for i in a["observationIds"]) for a in assertions):
            reasons.append("Missing observed business assertion.")
        if modality == "backend" and not any(o.get("kind") == "HTTP" and not o.get("authentication") for o in observations):
            reasons.append("Missing real target HTTP observation.")
        if modality == "browser":
            for key in ("pageLoads", "screenshotRefs", "networkEvidenceRefs", "consoleEvidenceRefs"):
                if not result.get(key):
                    reasons.append("Missing browser evidence: " + key)
        if "PERSISTENCE" in requirements and not all(any(state_proved(c, "READ_BACK") and actor_scoped(c, actor)
                for c in claims) for actor in required_actors):
            reasons.append("Missing asserted persisted state readback.")
        if obligation.get("sideEffects") and not all(any(state_proved(c, "SIDE_EFFECT") and actor_scoped(c, actor)
                for c in claims) for actor in required_actors):
            reasons.append("Missing asserted side-effect observation.")
        if "AUTHORIZATION" in requirements and not all(
                any(c.get("kind") == "AUTHORIZATION" and authorized(c, actor) for c in claims)
                for actor in required_actors):
            reasons.append("Missing correlated intended-principal/target authorization proof.")
        if "NEGATIVE_BEHAVIOR" in requirements or obligation.get("negativeCase"):
            negative = all(any(
                (c.get("kind") == "AUTHORIZATION" and c.get("decision") == "DENY" and authorized(c, actor))
                or (actor_scoped(c, actor) and (
                (c.get("kind") == "PRESERVATION" and paired(c))
                or (c.get("kind") == "REJECTION" and proved(c.get("assertions"), [c.get("target")])
                    and 400 <= by_id.get(c.get("target"), {}).get("status", 0) < 500
                    and by_id.get(c.get("target"), {}).get("status") not in {401, 403})
                or (modality == "browser" and c.get("kind") == "UI_NEGATIVE" and proved(c.get("assertions"), c.get("observations", [])))
                or negative_property_proved(c, actor)))
                for c in claims) for actor in required_actors)
            if obligation.get("negativeCaseType") == "UNAUTHORIZED_ACTION":
                negative = all(any(c.get("kind") == "AUTHORIZATION" and c.get("decision") == "DENY"
                                   and authorized(c, actor) for c in claims) for actor in required_actors)
            if not negative:
                reasons.append("Missing target rejection, denial, before/after preservation, or asserted negative-property read proof.")
    judgment = "FAIL" if counterexample else "UNVERIFIED" if reasons else "PASS"
    status = {"UNVERIFIED": "BLOCKED"}.get(judgment, judgment)
    value = dict({k: v for k, v in result.items() if k != "judgmentSeal"}, executionState=execution, judgmentState=judgment, status=status,
                 failureOwner=owner if not valid else "CUSTOMER_CODE" if counterexample else "ENVIRONMENT" if unavailable_diagnostics else (result.get("failureOwner") or owner) if reasons else "",
                 findings=reasons, expectedResult=obligation.get("expectedResult"),
                 sourceRequirementIds=obligation.get("sourceRequirementIds") or [])
    if unavailable_diagnostics:
        value["diagnosticAttribution"] = {"failureOwner": "ENVIRONMENT", "repairable": False,
            "unavailableInputs": list({item["url"]: item["dependency"] for item in unavailable_diagnostics}.values()),
            "observations": unavailable_diagnostics}
    if reasons:
        value["actualResult"] = "; ".join(reasons)
    elif diagnostic_failure and not receipt.get("customerFailure") and not any(a.get("passed") is False for a in assertions):
        value["actualResult"] = "Critical served-application network/console failure captured."
    value["judgmentSeal"] = {"obligationHash": data_hash(obligation), "resultHash": data_hash(value),
                             "proofContractHash": contract_hash(PROOF_FILES)}
    return value


def read_judgment(result, obligation):
    """Verify the host handoff, without a second completeness/verdict pass."""
    seal = result.get("judgmentSeal") or {}
    unsigned = {k: v for k, v in result.items() if k != "judgmentSeal"}
    if seal != {"obligationHash": data_hash(obligation), "resultHash": data_hash(unsigned),
                "proofContractHash": contract_hash(PROOF_FILES)}:
        return dict(unsigned, status="BLOCKED", judgmentState="UNVERIFIED", executionState="FRAMEWORK_ERROR",
                    failureOwner="FRAMEWORK", findings=["Judged receipt handoff identity changed."],
                    expectedResult=obligation.get("expectedResult"), actualResult="Judged receipt handoff identity changed.")
    return result
