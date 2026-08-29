#!/usr/bin/env python3
"""Shared Semantic Blueprint validation helpers for P5/P6.

The helpers in this module intentionally operate on generic Blueprint ids,
entities, workflows, roles, navigation entries, and runtime evidence. They do
not encode any customer domain vocabulary.
"""

import hashlib
import json
import re
import subprocess
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


VALIDATION_EXPECTATION_VERSION = "SEMANTIC_BLUEPRINT_VALIDATION_EXPECTATION_V1"
BLUEPRINT_MODE = "SEMANTIC_BLUEPRINT_V1"
LEGACY_MODE = "LEGACY"
VALIDATION_MODES = {LEGACY_MODE, BLUEPRINT_MODE}


def read_structured(path):
    path = Path(path)
    if not path.exists():
        return {}
    if path.suffix.lower() == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    if yaml is not None:
        with path.open("r", encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}
    command = ["ruby", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.load_file(ARGV[0]))", str(path)]
    result = subprocess.run(command, check=True, universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads(result.stdout or "{}") or {}


def stable_json(data):
    return json.dumps(data or {}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def content_hash(data):
    return hashlib.sha256(stable_json(data).encode("utf-8")).hexdigest()


def normalize_id(value):
    return re.sub(r"[^A-Za-z0-9]+", "_", str(value or "")).strip("_").upper()


def product_language(blueprint):
    product = blueprint.get("product") or {}
    for key in ["language", "locale", "productLanguage", "runtimeLanguage"]:
        value = product.get(key) or blueprint.get(key)
        if value:
            return str(value)
    ui = blueprint.get("ui") or {}
    for key in ["language", "locale", "defaultLanguage"]:
        if ui.get(key):
            return str(ui[key])
    return ""


def blueprint_identity(blueprint, path=None):
    product = blueprint.get("product") or {}
    return {
        "path": str(path) if path else "",
        "blueprintVersion": blueprint.get("blueprintVersion") or blueprint.get("version") or "",
        "hash": content_hash(blueprint)[:16],
        "productName": product.get("name") or product.get("title") or "",
        "productLanguage": product_language(blueprint),
        "capabilityCount": len(blueprint.get("capabilities") or []),
        "entityCount": len(blueprint.get("entities") or []),
        "workflowCount": len(blueprint.get("workflows") or []),
        "roleCount": len(blueprint.get("roles") or []),
    }


def capability_map(blueprint):
    return {item.get("capabilityId"): item for item in blueprint.get("capabilities") or [] if item.get("capabilityId")}


def entity_map(blueprint):
    return {item.get("entityId"): item for item in blueprint.get("entities") or [] if item.get("entityId")}


def workflow_map(blueprint):
    return {item.get("workflowId"): item for item in blueprint.get("workflows") or [] if item.get("workflowId")}


def role_map(blueprint):
    return {item.get("roleId"): item for item in blueprint.get("roles") or [] if item.get("roleId")}


def navigation_entries(blueprint):
    entries = []
    for group in blueprint.get("navigation") or []:
        role_id = group.get("roleId")
        for entry in group.get("entries") or []:
            item = dict(entry)
            item["roleId"] = role_id
            entries.append(item)
    return entries


def normalize_expected_role_id(role_id):
    return normalize_id(role_id)


def derive_validation_expectations(blueprint, path=None):
    capabilities = []
    workflows = workflow_map(blueprint)
    entities = entity_map(blueprint)
    for cap in blueprint.get("capabilities") or []:
        cap_workflows = cap.get("workflows") or []
        cap_entities = sorted(set((cap.get("entities") or []) + sum((workflows.get(wf, {}).get("relatedEntities") or [] for wf in cap_workflows), [])))
        capabilities.append({
            "capabilityId": cap.get("capabilityId"),
            "name": cap.get("name") or "",
            "required": bool(cap.get("required", True)),
            "type": cap.get("type") or "",
            "entities": cap_entities,
            "workflows": cap_workflows,
            "roles": cap.get("roles") or [],
            "actions": cap.get("actions") or [],
            "navigation": cap.get("navigation") or [],
            "atomicDetailCount": len(cap.get("includedAtomicDetails") or []),
            "sourceRefs": cap.get("sourceRefs") or {},
        })
    return {
        "schemaVersion": 1,
        "mode": BLUEPRINT_MODE,
        "validationExpectationVersion": VALIDATION_EXPECTATION_VERSION,
        "blueprintIdentity": blueprint_identity(blueprint, path),
        "capabilities": capabilities,
        "entities": list(entities.values()),
        "workflows": list(workflows.values()),
        "roles": list(role_map(blueprint).values()),
        "navigation": navigation_entries(blueprint),
        "productLanguage": product_language(blueprint),
    }


def index_materialized_entities(materialization_ir):
    indexed = {}
    for entity in materialization_ir.get("supportingEntities") or materialization_ir.get("entities") or []:
        for key in [entity.get("id"), entity.get("conceptId"), entity.get("sourceMappingId")]:
            if key:
                indexed[key] = entity
    return indexed


def source_text_for_project(project):
    project = Path(project)
    chunks = []
    suffixes = {".java", ".vue", ".ts", ".js", ".sql", ".yaml", ".yml", ".json"}
    skip = {".git", "node_modules", "target", "dist", "build", "coverage"}
    for path in project.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in suffixes:
            continue
        if any(part in skip for part in path.parts):
            continue
        try:
            chunks.append(path.read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            continue
    return "\n".join(chunks)


def materialized_role_ids(role_evidence):
    ids = set()
    for role in role_evidence.get("roles") or []:
        for key in ["runtimeRoleId", "technicalRoleId", "p1RoleId", "plannedRoleId", "p2RoleId"]:
            if role.get(key):
                ids.add(normalize_expected_role_id(role[key]))
    return ids


def classify_repair_scope_for_capability(capability_result):
    if capability_result.get("status") == "MISSING_CAPABILITY":
        return "UNSUPPORTED_SEMANTIC_CAPABILITY"
    if capability_result.get("status") in {"CRUD_WITH_STATUS_ONLY", "PARTIAL"}:
        return "CUSTOMER_CODE"
    return "CUSTOMER_CODE"


def is_stateful_workflow(workflow):
    states = workflow.get("states") or []
    transitions = workflow.get("transitions") or []
    effects = workflow.get("effects") or []
    return len(states) > 1 or bool(transitions) or bool(effects)


def workflow_implemented_statefully(workflow, entity, project_text):
    states = [str(item) for item in workflow.get("states") or [] if str(item)]
    transitions = [str(item) for item in workflow.get("transitions") or [] if str(item)]
    role_actions = entity.get("roleActions") or []
    entity_workflows = entity.get("workflows") or []
    if transitions and any(token in project_text for token in transitions):
        return True
    if role_actions:
        return True
    if entity_workflows and any(wf.get("workflowId") == workflow.get("workflowId") for wf in entity_workflows):
        return True
    if states and all(token in project_text for token in states[:4]):
        return True
    return False


def plan_runtime_contexts(expectations, role_evidence=None, max_required=8, max_optional=8):
    role_evidence = role_evidence or {}
    runtime_roles = role_evidence.get("roles") or []
    route_by_role = {
        normalize_expected_role_id(role.get("p1RoleId") or role.get("runtimeRoleId")): role.get("landingRoute") or "/"
        for role in runtime_roles
    }
    contexts = [{
        "contextId": "BPCTX-LOGIN",
        "requirementLevel": "REQUIRED",
        "kind": "LOGIN",
        "roleId": "ANONYMOUS",
        "runtimeRoleId": "ANONYMOUS",
        "route": "/login",
        "reason": "Authentication entry must render in blueprint validation mode.",
    }]
    for role in expectations.get("roles") or []:
        normalized = normalize_expected_role_id(role.get("roleId"))
        contexts.append({
            "contextId": "BPCTX-ROLE-%s" % normalized,
            "requirementLevel": "REQUIRED",
            "kind": "ROLE_LANDING",
            "roleId": role.get("roleId"),
            "runtimeRoleId": normalized,
            "route": route_by_role.get(normalized) or "/",
            "reason": "Each blueprint role requires a current-run landing context.",
        })
        if len([c for c in contexts if c["requirementLevel"] == "REQUIRED"]) >= max_required:
            break
    nav_seen = set()
    for entry in expectations.get("navigation") or []:
        route = entry.get("routeExpectation")
        if not route or route in nav_seen:
            continue
        nav_seen.add(route)
        contexts.append({
            "contextId": "BPCTX-NAV-%s" % normalize_id(entry.get("navId") or route),
            "requirementLevel": "OPTIONAL",
            "kind": "NAVIGATION",
            "roleId": entry.get("roleId"),
            "runtimeRoleId": normalize_expected_role_id(entry.get("roleId")),
            "route": route,
            "reason": "Representative blueprint navigation route.",
        })
        if len([c for c in contexts if c["requirementLevel"] == "OPTIONAL"]) >= max_optional:
            break
    contexts.extend([
        {"contextId": "BPCTX-DIAG-CONSOLE", "requirementLevel": "DIAGNOSTIC", "kind": "CONSOLE", "route": "/", "reason": "Console/network diagnostics do not change required denominator."},
        {"contextId": "BPCTX-DIAG-A11Y", "requirementLevel": "DIAGNOSTIC", "kind": "ACCESSIBILITY", "route": "/", "reason": "Accessibility diagnostics are reported separately."},
    ])
    return contexts

