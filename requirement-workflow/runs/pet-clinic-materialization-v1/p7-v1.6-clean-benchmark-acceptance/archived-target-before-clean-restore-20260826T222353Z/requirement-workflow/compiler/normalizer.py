"""Normalize model output into the P1 customer-requirements artifact."""

import copy
import re


LEAK_TERMS = [
    "DIRECT_REUSE",
    "CONFIGURATION_RELABEL",
    "DOMAIN_EXTENSION",
    "CANONICAL_ESCAPE_REQUIRED",
    "WARM_MARKETPLACE",
    "VISUAL_GRID",
    "SPLIT_MEDIA",
    "Canonical ORDER",
    "Canonical TASK",
    "Chart.js",
]


def normalize_model_output(model_output, raw_text, clarifications=None):
    data = copy.deepcopy(model_output or {})
    artifact = {
        "schemaVersion": 1,
        "system": normalize_system(data.get("system"), raw_text),
        "locale": normalize_locale(data.get("locale"), raw_text),
        "actors": ensure_list(data.get("actors"), default_actor()),
        "capabilities": ensure_list(data.get("capabilities"), []),
        "negativeCapabilities": ensure_list(data.get("negativeCapabilities"), []),
        "entities": ensure_list(data.get("entities"), default_entity()),
        "workflows": ensure_list(data.get("workflows"), default_workflow(data)),
        "lifecycleExpectations": ensure_list(data.get("lifecycleExpectations"), []),
        "businessInvariants": ensure_list(data.get("businessInvariants"), []),
        "nonFunctionalRequirements": ensure_list(data.get("nonFunctionalRequirements"), []),
        "technicalConstraints": ensure_list(data.get("technicalConstraints"), []),
        "presentationRequirements": ensure_list(data.get("presentationRequirements"), []),
        "integrations": ensure_list(data.get("integrations"), []),
        "mediaNeeds": ensure_list(data.get("mediaNeeds"), []),
        "reportingAnalytics": ensure_list(data.get("reportingAnalytics"), []),
        "explicitExclusions": ensure_list(data.get("explicitExclusions"), []),
        "traceability": ensure_list(data.get("traceability"), []),
        "unresolvedItems": ensure_list(data.get("unresolvedItems"), []),
        "conflicts": ensure_list(data.get("conflicts"), []),
        "assumptions": ensure_list(data.get("assumptions"), []),
    }
    apply_clarifications(artifact, clarifications or {})
    stabilize_ids(artifact)
    return artifact


def normalize_system(system, raw_text):
    system = system if isinstance(system, dict) else {}
    first = next((line.strip("#：: ") for line in raw_text.splitlines() if line.strip()), "Customer System")
    return {
        "id": system.get("id") or slug(first),
        "name": system.get("name") or first[:80],
        "domain": system.get("domain") or "customer requirements",
        "businessPurpose": system.get("businessPurpose") or first[:160],
    }


def normalize_locale(locale, raw_text):
    locale = locale if isinstance(locale, dict) else {}
    primary = locale.get("primary")
    if not primary:
        primary = "zh-CN" if re.search(r"中文|Chinese|zh-CN", raw_text, re.I) else "en-US"
    return {"primary": primary, "customerVisibleLanguages": locale.get("customerVisibleLanguages") or [primary]}


def ensure_list(value, fallback):
    if isinstance(value, list):
        return value
    if value:
        return [value]
    return fallback


def default_actor():
    return [{"id": "USER", "name": "User", "goals": ["Use the requested system."]}]


def default_entity():
    return [{"id": "BusinessItem", "name": "Business item", "purpose": "Primary customer business concept."}]


def default_workflow(data):
    actors = data.get("actors") if isinstance(data.get("actors"), list) else default_actor()
    first_actor = actors[0] if actors else {}
    actor = first_actor.get("id", "USER") if isinstance(first_actor, dict) else "USER"
    return [{"id": "WF-001", "name": "Primary workflow", "actors": [actor], "states": ["requested", "completed"], "requirementIds": ["REQ-WF-001"]}]


def stabilize_ids(artifact):
    for i, actor in enumerate(artifact["actors"], 1):
        if not isinstance(actor, dict):
            continue
        actor.setdefault("id", "ACTOR-%03d" % i)
        actor.setdefault("name", actor["id"])
        actor.setdefault("goals", ["Use the requested system."])
    for i, entity in enumerate(artifact["entities"], 1):
        if not isinstance(entity, dict):
            continue
        entity.setdefault("id", "Entity%03d" % i)
        entity.setdefault("name", entity["id"])
        entity.setdefault("purpose", "Customer-stated business concept.")
    for i, cap in enumerate(artifact["capabilities"], 1):
        if not isinstance(cap, dict):
            continue
        cap.setdefault("id", "CAP-FUNC-%03d" % i)
        first_actor = artifact["actors"][0] if artifact["actors"] else {}
        cap.setdefault("actor", first_actor.get("id", "USER") if isinstance(first_actor, dict) else "USER")
        cap.setdefault("action", "use requested capability")
        cap.setdefault("object", "business object")
        cap.setdefault("requirementIds", ["REQ-FUNC-%03d" % i])
    for i, workflow in enumerate(artifact["workflows"], 1):
        if not isinstance(workflow, dict):
            continue
        workflow.setdefault("id", "WF-%03d" % i)
        workflow.setdefault("name", "Workflow %03d" % i)
        first_actor = artifact["actors"][0] if artifact["actors"] else {}
        workflow.setdefault("actors", [first_actor.get("id", "USER") if isinstance(first_actor, dict) else "USER"])
        workflow.setdefault("states", ["requested", "completed"])
        workflow.setdefault("requirementIds", ["REQ-WF-%03d" % i])


def apply_clarifications(artifact, clarifications):
    resolved = set(clarifications.get("resolveUnresolved", []) if isinstance(clarifications, dict) else [])
    if resolved:
        artifact["unresolvedItems"] = [item for item in artifact["unresolvedItems"] if item.get("id") not in resolved]
    for actor in clarifications.get("actors", []) if isinstance(clarifications, dict) else []:
        if actor.get("id") and not any(existing.get("id") == actor["id"] for existing in artifact["actors"]):
            artifact["actors"].append(actor)


def find_implementation_leaks(value):
    text = stringify(value)
    return [term for term in LEAK_TERMS if term in text]


def stringify(value):
    if isinstance(value, dict):
        return "\n".join(stringify(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(stringify(v) for v in value)
    return str(value)


def slug(text):
    value = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return value[:48] or "customer-system"
