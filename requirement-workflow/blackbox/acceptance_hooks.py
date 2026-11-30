"""Implementation selector identity, derived without interpreting business prose."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from freeze import data_hash

VERSION = "frozen-semantic-hooks-v1"
KINDS = {"action", "field", "observable"}


def assign_hooks(plan):
    groups = defaultdict(list)
    seen = set()
    for item in plan.get("acceptanceObligations", []):
        observation = item.get("observableBehavior") or {}
        evidence = item.get("evidenceRequirements", [])
        if (item.get("criticality") != "REQUIRED" or "BROWSER" not in evidence or
                "VISUAL" in evidence or observation.get("behavior") != "ACTION" or item.get("negativeCase")):
            continue
        identifier = item["obligationId"]
        if identifier in seen:
            raise ValueError("Duplicate frozen hook obligation identity")
        seen.add(identifier)
        prefix = hashlib.sha256(identifier.encode("utf-8")).hexdigest()[:16]
        groups[prefix].append(item)
    hooks = []
    for prefix, items in sorted(groups.items()):
        for index, item in enumerate(sorted(items, key=lambda x: x["obligationId"])):
            root = "hk-" + prefix + ("-%d" % index if len(items) > 1 else "")
            hooks.append({"obligationId": item["obligationId"], "hookId": root, "actor": item.get("actor")})
    return {"version": VERSION, "acceptancePlanHash": data_hash(plan), "hooks": hooks}


def surface_id(root, kind="action", key="primary"):
    if kind not in KINDS or not isinstance(key, str) or not key or len(key.encode("utf-8")) > 120:
        raise ValueError("Invalid implementation surface key")
    return root if (kind, key) == ("action", "primary") else root + "--" + kind + "--" + key.encode("utf-8").hex()


def validate_declarations(contract, declaration):
    if (not isinstance(declaration, dict) or set(declaration) != {"contractHash", "surfaces"} or
            declaration["contractHash"] != data_hash(contract) or not isinstance(declaration["surfaces"], list)):
        raise ValueError("Generation hook declaration does not match frozen hook contract")
    roots = {row["obligationId"]: row for row in contract["hooks"]}
    seen = set()
    for row in declaration["surfaces"]:
        if not isinstance(row, dict) or set(row) != {"obligationId", "kind", "key", "hookId", "pathPrefix", "actor", "repeated"}:
            raise ValueError("Invalid hook implementation declaration fields")
        if any(not isinstance(row[key], str) for key in ("obligationId", "kind", "key", "hookId", "pathPrefix")):
            raise ValueError("Hook identity and context fields must be strings")
        root = roots.get(row["obligationId"])
        if not root or row["actor"] != root["actor"] or type(row["repeated"]) is not bool:
            raise ValueError("Hook declaration has unknown obligation or actor")
        if row["hookId"] != surface_id(root["hookId"], row["kind"], row["key"]) or row["hookId"] in seen:
            raise ValueError("Hook ID is not authoritative or unique")
        seen.add(row["hookId"])
        path = row["pathPrefix"]
        if not isinstance(path, str) or not path.startswith("/") or path.startswith("//") or any(c in path for c in "?#\\"):
            raise ValueError("Hook page context must be a local pathname prefix")
    if any(row["hookId"] not in seen for row in contract["hooks"]):
        raise ValueError("Required primary action hook declaration is missing")
    return declaration


def check_generation_hooks(workspace, contract):
    """Missing generated metadata is an early customer defect, not a new router."""
    if not contract or not contract.get("hooks"):
        return {"status": "NOT_PRESENT"}
    path = Path(workspace) / "acceptance-hooks.json"
    try:
        if path.is_symlink() or path.stat().st_size > 2 * 1024 * 1024:
            raise ValueError("Unsafe hook declaration")
        validate_declarations(contract, json.loads(path.read_text(encoding="utf-8")))
        return {"status": "PASS", "contractHash": data_hash(contract)}
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return {"status": "FAIL", "failureOwner": "CUSTOMER_CODE", "repairable": True,
                "reason": "Generated hook contract materialization failed: " + str(exc)}


GENERATION_RULES = '''The following immutable implementation hook contract is derived
from the already-frozen Acceptance Plan. Do not change that plan or its denominator.
For each entry materialize its hookId on the actual primary action using data-testid.
Do not independently invent hook IDs. Keep accessible names/labels and UI layout free.
Hooks are not copy and must survive translations, component IDs, responsive DOM and
repairs. No test IDs on decorative nodes. API-only, pure visual, aggregate/property
and negative-absence observations retain their ordinary acceptance logic.

For supporting action/field/observable surfaces in a covered workflow, choose stable
implementation keys (native form field names where suitable), then use exactly:
root + "--" + kind + "--" + lowercaseHex(UTF8(key)). The primary action uses root
unchanged (kind=action,key=primary). Declare keys once; the binding author imports
them, never guesses IDs. Give acceptance-relevant inputs these hooks, not random
component IDs, placeholder identity, DOM paths or classes.

Write customer-root acceptance-hooks.json with exactly {"contractHash": "the hash
given below", "surfaces": [{"obligationId":"frozen ID","kind":"action|field|observable",
"key":"stable implementation key","hookId":"derived ID","pathPrefix":"local page
pathname prefix","actor":"same frozen actor value","repeated":false}]}.
Declare every primary hook and each supporting hook used by the covered workflow.
This is implementation metadata, not business assertions or a workflow program.
For repeated surfaces set repeated=true and wrap each record with
data-testid=root+"--row--"+lowercaseHex(UTF8(String(stableRuntimeBusinessKey))).
Child hook IDs stay the same inside each row; acceptance scopes by the real key.
Never substitute list indices or hard-code unguaranteed seed database IDs.
For shared controls supporting several obligations, use whitespace-separated
data-acceptance-hooks aliases in addition to data-testid; the host matches exact
tokens. Never create duplicate interactive controls just to attach more hooks.
Page/actor contexts are implementation bindings. They do not replace real login,
authorization assertions, ordered workflows, API readback or visual geometry checks.
'''
