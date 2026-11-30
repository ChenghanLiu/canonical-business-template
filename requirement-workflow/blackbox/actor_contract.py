"""Explicit frozen actor identities; display prose is never parsed into roles."""


def actor_members(actor):
    if actor is None:
        return (None,)
    if isinstance(actor, str) and actor.strip():
        return (actor,)
    if not isinstance(actor, dict) or set(actor) not in (
            {"quantifier", "members"}, {"quantifier", "members", "display"}):
        raise ValueError("Actor must be a participant, explicit EACH set, or null.")
    members = actor.get("members")
    if (actor.get("quantifier") != "EACH" or not isinstance(members, list) or not members
            or any(not isinstance(item, str) or not item.strip() or item != item.strip() for item in members)
            or len(set(members)) != len(members)):
        raise ValueError("EACH requires unique exact nonempty actor identities.")
    if "display" in actor and not isinstance(actor["display"], str):
        raise ValueError("Actor display must be text and is not an identity.")
    return tuple(sorted(members))


def actor_identity(actor):
    members = actor_members(actor)
    return {"quantifier": "EACH", "members": list(members)} if isinstance(actor, dict) else actor
