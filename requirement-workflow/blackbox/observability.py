"""Language-neutral pre-freeze observation schema, never a prose router."""

from actor_contract import actor_members

NEGATIVE_TYPES = {
    "NONE", "UNAUTHORIZED_ACTION", "INSUFFICIENT_RESOURCE", "DUPLICATE_OPERATION",
    "INVALID_INPUT_OR_TRANSITION", "NEGATIVE_BEHAVIOR",
}
OBSERVATION_FIELDS = {"kind", "trigger", "predicate", "persistence", "authorization", "negativeCaseType"}
BEHAVIOR_TYPES = ("ACTION", "PROPERTY")


def observation_errors(observation):
    if observation is None or observation == []:
        return ["OBSERVATION_MISSING: zero typed observations; one object is required."]
    if isinstance(observation, list):
        if len(observation) > 1:
            return ["OBSERVATION_CARDINALITY: received %s observations; one object per atom is required. "
                    "Independent outcomes must use separate atoms." % len(observation)]
        return ["OBSERVATION_CONTAINER: expected one object, not a single-element array."]
    if not isinstance(observation, dict):
        return ["OBSERVATION_TYPE: expected one typed object; received %s." % type(observation).__name__]
    errors = []
    missing = OBSERVATION_FIELDS - set(observation)
    extra = set(observation) - OBSERVATION_FIELDS - {"behavior"}
    if missing:
        errors.append("OBSERVATION_FIELDS_MISSING: " + ", ".join(sorted(missing)) + ".")
    if extra:
        errors.append("OBSERVATION_FIELDS_UNKNOWN: " + ", ".join(sorted(map(str, extra))) + ".")
    if errors:
        return errors
    if "behavior" in observation and observation["behavior"] not in BEHAVIOR_TYPES:
        errors.append("OBSERVATION_BEHAVIOR: unknown observable behavior type.")
    if observation["kind"] not in ("BACKEND_API", "BROWSER", "VISUAL"):
        errors.append("OBSERVATION_KIND: unsupported observation kind.")
    for key in ("trigger", "predicate"):
        if not isinstance(observation[key], str) or not observation[key].strip():
            errors.append("OBSERVATION_SCALAR: %s must be one nonempty scalar string." % key)
    for key in ("persistence", "authorization"):
        if type(observation[key]) is not bool:
            errors.append("OBSERVATION_BOOLEAN: %s must be boolean." % key)
    if observation["negativeCaseType"] not in tuple(NEGATIVE_TYPES):
        errors.append("OBSERVATION_NEGATIVE_TYPE: unsupported negative-case type.")
    if observation["kind"] == "VISUAL" and (observation["persistence"] or observation["authorization"]):
        errors.append("OBSERVATION_SEMANTIC_CARDINALITY: visual geometry and business mutations/authorization require separate observations.")
    if observation["kind"] == "VISUAL" and observation.get("behavior") == "ACTION":
        errors.append("OBSERVATION_SEMANTIC_CARDINALITY: visual observations describe properties, not participant actions.")
    return errors


def actor_errors(actor, observation, side_effects):
    """Validate participant context without inferring business roles from prose."""
    if observation_errors(observation):
        return ["Actor context requires a valid observation."]
    errors = []
    property_fact = observation.get("behavior") == "PROPERTY"
    actor_required = (not property_fact or observation["authorization"] or
                      observation["negativeCaseType"] == "UNAUTHORIZED_ACTION")
    if actor is None:
        if actor_required:
            errors.append("A participant actor is required for actions and authorization facts.")
    else:
        try:
            actor_members(actor)
        except ValueError as exc:
            errors.append(str(exc))
        if isinstance(actor, dict) and not observation["authorization"]:
            errors.append("EACH actor proof requires explicit authorization observations.")
    if property_fact and side_effects:
        errors.append("A property describes an outcome; transactional side effects require an action.")
    return errors


def observation_modalities(observation):
    if observation_errors(observation):
        return []
    return ["BROWSER", "VISUAL"] if observation["kind"] == "VISUAL" else [observation["kind"]]


def observation_evidence(observation):
    evidence = observation_modalities(observation)
    if not evidence:
        return []
    for key, code in [("persistence", "PERSISTENCE"), ("authorization", "AUTHORIZATION")]:
        if observation[key]:
            evidence.append(code)
    if observation["negativeCaseType"] != "NONE":
        evidence.append("NEGATIVE_BEHAVIOR")
    return evidence
