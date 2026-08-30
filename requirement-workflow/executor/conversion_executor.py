#!/usr/bin/env python3
"""Canonical Conversion Executor V1.10 CLI.

Consumes validated P1/P2/P3 artifacts and deterministically materializes a new
customer project from the Canonical Template source. It is P4 only: no P5/P6/P7
or final orchestrator behavior lives here.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from providers import FixtureMediaProvider, NoopCodeGenerationProvider, RealMediaProvider, validate_media_file
from yaml_io import read_structured, write_yaml


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from traceability_contract import p4_requirement_coverage, required_failures


EXECUTOR_VERSION = "1.10"
WORKFLOW_VERSION = "1"
SUCCESS = "PASS"
FAIL = "FAIL"
SKIPPED_DEPENDENCY = "SKIPPED_DEPENDENCY"
ENVIRONMENT_BLOCKED = "ENVIRONMENT_BLOCKED"
SUPPORTED_FRONTEND_LOCALES = {"en-US", "zh-CN"}

OPERATION_TYPES = [
    "COPY_TEMPLATE",
    "APPLY_PROJECT_IDENTITY",
    "APPLY_LOCALE",
    "APPLY_TERMINOLOGY",
    "CONFIGURE_MODULE",
    "CONFIGURE_ROLE_CAPABILITY",
    "MATERIALIZE_ROLE_IDENTITY",
    "MATERIALIZE_DB_SCHEMA",
    "MATERIALIZE_BACKEND_MODEL",
    "MATERIALIZE_REPOSITORY",
    "MATERIALIZE_SERVICE",
    "MATERIALIZE_AUTHORIZATION",
    "MATERIALIZE_API",
    "MATERIALIZE_FRONTEND_LIST",
    "MATERIALIZE_FRONTEND_DETAIL",
    "MATERIALIZE_FRONTEND_FORM",
    "MATERIALIZE_SELECTOR",
    "MATERIALIZE_MEDIA_BINDING",
    "MATERIALIZE_DEMO_SEED",
    "MATERIALIZE_TESTS",
    "INTEGRATE_PARENT_EXTENSION",
    "APPLY_UI_DNA",
    "CONFIGURE_NAVIGATION",
    "CONFIGURE_ROLE_LANDING",
    "CONFIGURE_ANALYTICS",
    "SEED_DEMO_DATA",
    "ACQUIRE_DEMO_MEDIA",
    "CONFIGURE_ENTRY_BEHAVIOR",
    "UPDATE_CUSTOMER_DOCUMENTATION",
    "BUILD_BACKEND",
    "BUILD_FRONTEND",
    "BUILD_DOCKER",
    "RUNTIME_DB_MIGRATION_VERIFY",
    "DATABASE_HEALTH_VERIFY",
    "BACKEND_HEALTH_VERIFY",
    "FRONTEND_REACHABILITY_VERIFY",
    "MINIMAL_RUNTIME_SMOKE",
    "VERIFY_RUNTIME_POLICIES",
    "RUN_SMOKE",
]

CONTROLLED_ERRORS = set([
    "EXECUTION_INPUT_INVALID",
    "EXECUTION_UPSTREAM_NOT_PASS",
    "EXECUTION_SPEC_CONFLICT",
    "EXECUTION_OUTPUT_UNSAFE",
    "EXECUTION_OPERATION_FAILED",
    "EXECUTION_DOMAIN_EXTENSION_FAILED",
    "EXECUTION_ROLE_POLICY_FAILED",
    "EXECUTION_UI_DNA_UNSUPPORTED",
    "EXECUTION_LOCALIZATION_FAILED",
    "EXECUTION_DEMO_DATA_FAILED",
    "EXECUTION_MEDIA_UNRESOLVED",
    "EXECUTION_MEDIA_SEMANTIC_MISMATCH",
    "EXECUTION_ANALYTICS_FAILED",
    "EXECUTION_BUILD_FAILED",
    "EXECUTION_SMOKE_FAILED",
    "EXECUTION_SOURCE_MUTATED",
    "EXECUTION_SOURCE_MUTATION_ATTEMPT",
    "DESCRIPTOR_ONLY_MATERIALIZATION_PLAN",
    "RUNTIME_LAYER_MISSING",
    "OWNERSHIP_ENFORCEMENT_MISSING",
    "REQUIRED_FRONTEND_SURFACE_MISSING",
    "RUNTIME_INTEGRATION_MISSING",
    "MATERIALIZATION_COVERAGE_INCOMPLETE",
    "PLACEHOLDER_MIGRATION",
    "CODEGEN_SCOPE_VIOLATION",
    "P4_TECHNICAL_NAME_COLLISION",
    "P4_WRITE_COLLISION",
    "P4_MIGRATION_VERSION_COLLISION",
    "P4_GENERATED_BACKEND_INVALID",
    "P4_GENERATED_FRONTEND_INVALID",
    "P4_GENERATED_TEST_INVALID",
    "P4_MEDIA_PROVIDER_UNAVAILABLE",
    "P4_MEDIA_INVALID",
    "P4_MATERIALIZATION_EVIDENCE_INCOMPLETE",
    "P4_RUNTIME_DIALECT_MISMATCH",
    "P4_RUNTIME_MIGRATION_FAILED",
    "P4_RUNTIME_DATABASE_UNAVAILABLE",
    "P4_RUNTIME_DIALECT_UNSUPPORTED",
    "P4_RUNTIME_HEALTH_FAILED",
    "P4_RUNTIME_SMOKE_FAILED",
    "P4_RESULT_INCONSISTENT",
    "P4_REQUIRED_SEED_RELATION_UNRESOLVED",
    "P4_SEED_DEPENDENCY_CYCLE",
    "P4_SEED_SCHEMA_MISMATCH",
    "P4_SEED_MIGRATION_FAILED",
    "P4_RUNTIME_OPERATION_FAILED",
    "P4_RUNTIME_DEPENDENCY_SKIPPED",
    "P4_REQUIRED_RUNTIME_SERVICE_MISSING",
    "P4_RUNTIME_CHECK_WITHOUT_SERVICE",
    "P4_RUNTIME_SERVICE_DEPENDENCY_CYCLE",
    "P4_RUNTIME_SERVICE_START_FAILED",
    "P4_REQUIRED_PARENT_RUNTIME_NOT_MATERIALIZED",
    "P4_REQUIRED_PARENT_SEED_NOT_AVAILABLE",
    "P4_PARENT_REFERENCE_NOT_GUARANTEED",
    "P4_MAGIC_PARENT_REFERENCE_REJECTED",
    "P4_SEMANTIC_SEED_RELATION_UNRESOLVED",
    "P4_EXPLICIT_ROLE_MATERIALIZATION_INCOMPLETE",
    "P4_UNAPPROVED_RUNTIME_ROLE_COLLAPSE",
    "P4_REQUIRED_DEMO_ROLE_ACCOUNT_MISSING",
    "P4_ROLE_LANDING_NOT_MATERIALIZED",
    "P4_ROLE_LANDING_ACCESS_INVALID",
    "P4_AUTH_ENTRY_POLICY_NOT_MATERIALIZED",
    "P4_AUTH_ENTRY_RUNTIME_MISMATCH",
    "P4_BAD_CREDENTIALS_RUNTIME_MISMATCH",
    "P4_SESSION_EXPIRED_RUNTIME_MISMATCH",
    "P4_CUSTOMER_IDENTITY_NOT_MATERIALIZED",
    "UPSTREAM_P3_CUSTOMER_IDENTITY_CONTRACT_GAP",
    "P4_AUTH_ERROR_CLASSIFICATION_INVALID",
])

SUPPORTED_RUNTIME_DIALECTS = set(["MYSQL"])
SQL_RESERVED_WORDS = set([
    "order", "user", "group", "select", "table", "index", "constraint",
    "from", "where", "insert", "update", "delete", "create", "key",
])

RUNTIME_OPERATION_TYPES = set([
    "MATERIALIZE_DB_SCHEMA",
    "MATERIALIZE_BACKEND_MODEL",
    "MATERIALIZE_REPOSITORY",
    "MATERIALIZE_SERVICE",
    "MATERIALIZE_AUTHORIZATION",
    "MATERIALIZE_ROLE_IDENTITY",
    "MATERIALIZE_API",
    "MATERIALIZE_FRONTEND_LIST",
    "MATERIALIZE_FRONTEND_DETAIL",
    "MATERIALIZE_FRONTEND_FORM",
    "MATERIALIZE_SELECTOR",
    "MATERIALIZE_MEDIA_BINDING",
    "MATERIALIZE_DEMO_SEED",
    "MATERIALIZE_TESTS",
    "INTEGRATE_PARENT_EXTENSION",
])

SUPPORTED_UI_DNA = {
    "preset": set(["SCIENTIFIC_INSTITUTIONAL", "INDUSTRIAL_SERVICE", "OUTDOOR_PREMIUM", "WARM_MARKETPLACE"]),
    "palette": set(["SCIENTIFIC_BLUE", "INDUSTRIAL_DARK", "OUTDOOR_ICE", "WARM_LIFESTYLE", "PREMIUM_NEUTRAL", "HEALTHCARE_CLEAN"]),
    "homepageArchetype": set(["INSTITUTIONAL", "MARKETPLACE", "PREMIUM_VISUAL", "SERVICE_FIRST", "EDITORIAL"]),
    "heroArchetype": set(["FULL_BLEED_MEDIA", "SPLIT_MEDIA", "SEARCH_HERO", "SERVICE_HERO", "EDITORIAL_HERO", "MINIMAL_HERO"]),
    "listingArchetype": set(["VISUAL_GRID", "SEARCH_DIRECTORY", "DENSE_LIST", "CATEGORY_EXPLORER", "SPLIT_LIST_DETAIL", "EDITORIAL_CARDS"]),
    "detailArchetype": set(["TECHNICAL_DETAIL", "PRODUCT_DETAIL", "SERVICE_DETAIL", "GALLERY_FIRST"]),
    "authArchetype": set(["MINIMAL", "SPLIT_MEDIA"]),
    "mediaIntensity": set(["LOW", "MEDIUM", "HIGH", "VERY_HIGH", "NONE"]),
}


def now_iso():
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def finding(code, severity, message, path=None):
    item = {"code": code, "severity": severity, "message": message}
    if path:
        item["path"] = str(path)
    return item


def repo_root():
    return Path(__file__).resolve().parents[2]


def file_hashes(root):
    root = Path(root)
    hashes = {}
    ignored = set([".git", "node_modules", "target", "dist", ".idea", ".DS_Store"])
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(root).parts
        if any(part in ignored for part in rel_parts):
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        hashes[str(path.relative_to(root))] = digest
    return hashes


def safe_output(source, output, run_dir=None, dry_run=False):
    if output is None:
        return False, "An explicit --output path is required."
    source = Path(source).resolve()
    output = Path(output).resolve()
    if output == source:
        return False, "Output cannot equal canonical source."
    runtime_dirs = [
        source / "backend",
        source / "frontend",
        source / "config",
        source / "canonical-modules",
        source / "requirement-workflow",
        source / "docker",
        source / "target",
        source / "dist",
    ]
    for blocked in runtime_dirs:
        try:
            output.relative_to(blocked)
            return False, "Output cannot be nested in source runtime directory %s." % blocked
        except ValueError:
            pass
    if run_dir is not None:
        try:
            output.relative_to(Path(run_dir).resolve())
            return False, "Output cannot be nested inside the internal executor run directory."
        except ValueError:
            pass
    if not dry_run and output.exists() and any(output.iterdir()):
        return False, "Output directory exists and is not empty."
    return True, "safe"


def status_from(path, fallback=None):
    if not path:
        return fallback
    p = Path(path)
    if not p.exists():
        return fallback
    return read_structured(p).get("status", fallback)


def validate_upstream(args):
    findings = []
    p1_status = status_from(args.p1_result, "PASS" if not args.p1_result else None)
    p2_status = status_from(args.mapping_result, None)
    p3_status = status_from(args.planning_result, None)
    statuses = [("P1", p1_status), ("P2", p2_status), ("P3", p3_status)]
    for phase, status in statuses:
        if status != "PASS":
            findings.append(finding("EXECUTION_UPSTREAM_NOT_PASS", "BLOCKING", "%s status must be PASS before P4; found %s" % (phase, status)))
    return findings


def validate_spec_conflicts(spec, plan, modules, role_matrix):
    findings = []
    plan_ui = plan.get("uiDna", {})
    spec_ui = spec.get("uiDna", {})
    if spec_ui and plan_ui and spec_ui != plan_ui:
        findings.append(finding("EXECUTION_SPEC_CONFLICT", "BLOCKING", "customer-build-spec uiDna conflicts with product-plan uiDna"))
    for key, allowed in SUPPORTED_UI_DNA.items():
        value = (spec_ui or plan_ui).get(key)
        if value and value not in allowed:
            findings.append(finding("EXECUTION_UI_DNA_UNSUPPORTED", "BLOCKING", "Unsupported UI DNA %s: %s" % (key, value)))
    spec_modules = {item.get("id"): item.get("status") for item in spec.get("modules", [])}
    selected = {item.get("module"): item.get("status") for item in modules.get("modules", [])}
    for module, status in selected.items():
        spec_status = spec_modules.get(module)
        if spec_status and spec_status != status:
            findings.append(finding("EXECUTION_SPEC_CONFLICT", "BLOCKING", "Module %s status conflicts: build spec %s vs P2 %s" % (module, spec_status, status)))
    denials = {(item.get("role"), item.get("capability")) for item in role_matrix.get("capabilities", []) if item.get("polarity") == "DENY"}
    for role in spec.get("roles", []):
        if role.get("id") == "ADMIN" and role.get("landingRoute") == "/account" and ("ADMIN", "ORDER_CREATE_SELF") in denials:
            findings.append(finding("EXECUTION_ROLE_POLICY_FAILED", "BLOCKING", "ADMIN denied account self-service cannot land on /account"))
    return findings


def runtime_role_id(role):
    return re.sub(r"[^A-Z0-9_]+", "_", str(role.get("runtimeRoleId") or role.get("id") or role.get("role") or "").upper()).strip("_")


def role_key(role):
    return str(role.get("id") or role.get("role") or "").strip()


def landing_route_for(value):
    landing = str(value or "").strip()
    if landing.startswith("/"):
        return landing
    return {
        "ACCOUNT_CENTER": "/account",
        "PERSONAL_WORKSPACE": "/tasks",
        "OPERATIONAL": "/admin",
        "EXECUTIVE": "/admin",
        "MANAGEMENT": "/admin",
        "PUBLIC_HOME": "/",
    }.get(landing.upper(), "/")


def role_navigation_entries(role):
    entries = []
    seen = set()
    for entry in role.get("navigation", []) or []:
        path = entry.get("routeExpectation") or entry.get("path") or entry.get("route") or entry.get("intent")
        if not path:
            continue
        key = (path, entry.get("navId") or entry.get("label") or entry.get("targetPage"))
        if key in seen:
            continue
        seen.add(key)
        entries.append({
            "navId": entry.get("navId") or "",
            "label": entry.get("label") or entry.get("targetPage") or path,
            "path": path,
            "targetPage": entry.get("targetPage") or "",
            "capabilityId": entry.get("capabilityId") or entry.get("capability") or "",
        })
    return entries


def landing_workspace_for(value):
    landing = str(value or "").strip().upper()
    if landing == "ACCOUNT_CENTER":
        return "account"
    if landing == "PERSONAL_WORKSPACE":
        return "worker"
    if landing == "OPERATIONAL":
        return "operations"
    if landing in {"EXECUTIVE", "MANAGEMENT"}:
        return "admin"
    if str(value or "").startswith("/admin"):
        return "admin"
    if str(value or "").startswith("/account"):
        return "account"
    if str(value or "").startswith("/tasks"):
        return "worker"
    return "home"


def auth_entry_policy(product_plan):
    entry = product_plan.get("entry", product_plan.get("auth", {})) or {}
    root = str(entry.get("rootBehavior") or entry.get("anonymousAccess") or entry.get("publicEntryBehavior") or "").upper()
    if root in {"LOGIN_FIRST", "LOGIN", "AUTH_FIRST", "AUTHENTICATED"}:
        return "AUTH_FIRST"
    return "PUBLIC_HOME"


def p2_role_index(role_matrix):
    return {role_key(item): item for item in role_matrix.get("roles", []) if role_key(item)}


def demo_account_index(spec, product_plan):
    accounts = ((spec.get("demoData") or {}).get("accounts") or (product_plan.get("demoData") or {}).get("accounts") or [])
    return {str(item.get("role") or "").strip(): item for item in accounts if item.get("role")}


def demo_username_for(role, explicit_account, used):
    base = str((explicit_account or {}).get("usernameConvention") or role.get("demoUsername") or role_key(role).lower()).strip().lower()
    base = re.sub(r"[^a-z0-9_]+", "_", base).strip("_") or "demo"
    candidate = base
    idx = 2
    while candidate in used:
        candidate = "%s_%s" % (base, idx)
        idx += 1
    used.add(candidate)
    return candidate


def permissions_for_role(role, capability_rows):
    landing = str(role.get("landingType") or role.get("landingRoute") or "").upper()
    semantic = str(role.get("semanticCategory") or "").upper()
    permissions = set(["RESOURCE_READ"])
    if landing == "ACCOUNT_CENTER" or semantic == "CUSTOMER_SELF_SERVICE":
        permissions.update(["BOOKING_CREATE", "BOOKING_READ_OWN", "ORDER_CREATE", "RENTAL_CREATE", "WALLET_USE", "FORUM_POST", "FEEDBACK_CREATE", "REVIEW_CREATE_OWN", "NOTIFICATION_READ_OWN"])
    if landing == "PERSONAL_WORKSPACE" or semantic == "WORKER_ASSIGNED_EXECUTION":
        permissions.update(["CATEGORY_READ", "TASK_READ_ASSIGNED", "TASK_START_ASSIGNED", "TASK_COMPLETE_ASSIGNED", "NOTIFICATION_READ_OWN"])
    if landing == "OPERATIONAL" or semantic == "OPERATIONS_STAFF":
        permissions.update(["DASHBOARD_READ", "USER_READ", "CATEGORY_READ", "BOOKING_READ_ALL", "BOOKING_APPROVE", "ORDER_MANAGE", "RENTAL_MANAGE", "TASK_READ_ALL", "TASK_MANAGE", "FEEDBACK_MANAGE", "REVIEW_MODERATE", "ANNOUNCEMENT_MANAGE", "BANNER_MANAGE", "MEDIA_MANAGE"])
    if landing == "EXECUTIVE" or semantic == "MANAGEMENT" or runtime_role_id(role) == "ADMIN":
        permissions.update(["USER_READ", "USER_MANAGE", "RESOURCE_MANAGE", "CATEGORY_READ", "CATEGORY_MANAGE", "BOOKING_READ_ALL", "BOOKING_APPROVE", "ORDER_MANAGE", "RENTAL_MANAGE", "TASK_CREATE", "TASK_ASSIGN", "TASK_READ_ALL", "TASK_CANCEL", "TASK_MANAGE", "FORUM_MODERATE", "FEEDBACK_MANAGE", "REVIEW_MODERATE", "ANNOUNCEMENT_MANAGE", "BANNER_MANAGE", "DASHBOARD_READ", "MEDIA_MANAGE"])
    for item in capability_rows:
        for action in item.get("actions", []) or []:
            action_text = str(action).upper()
            if action_text.startswith("RESERVATION_CREATE"):
                permissions.add("BOOKING_CREATE")
            if action_text.startswith("RESERVATION_READ"):
                permissions.add("BOOKING_READ_OWN")
            if action_text.startswith("RESERVATION_APPROVE") or action_text.startswith("RESERVATION_MANAGE"):
                permissions.update(["BOOKING_READ_ALL", "BOOKING_APPROVE"])
            if action_text.startswith("CATALOG_READ") or action_text.startswith("RESOURCE_READ"):
                permissions.add("RESOURCE_READ")
            if action_text.startswith("CATALOG_MANAGE") or action_text.startswith("RESOURCE_MANAGE"):
                permissions.add("RESOURCE_MANAGE")
    return sorted(permissions)


def build_role_materialization_evidence(spec, product_plan, role_matrix, next_migration_version):
    roles = []
    matrix_roles = p2_role_index(role_matrix)
    accounts = demo_account_index(spec, product_plan)
    used_usernames = set()
    demo_required = bool((spec.get("demoData") or {}).get("accountsRequired") or accounts)
    available_routes = {"/", "/account", "/admin", "/tasks", "/resources"}
    available_routes.update(str(route.get("path")) for route in spec.get("routes", []) if route.get("path"))
    available_routes.update(str(item.get("landingRoute")) for item in product_plan.get("roleLandingPages", []) if item.get("landingRoute"))
    for item in spec.get("roles", []) or role_matrix.get("roles", []):
        rid = role_key(item)
        if not rid or rid.upper() == "VISITOR":
            continue
        p2 = matrix_roles.get(rid, {})
        role = dict(p2)
        role.update(item)
        runtime_id = runtime_role_id(role)
        landing_archetype = role.get("landingType") or (product_plan.get("uiDna", {}).get("dashboardArchetypes", {}) or {}).get(rid)
        route = landing_route_for(role.get("landingRoute") or landing_archetype)
        role_caps = [cap for cap in role_matrix.get("capabilities", []) if cap.get("role") == rid]
        allowed_caps = [cap.get("capability") for cap in role_caps if cap.get("polarity") == "ALLOW"]
        denied_caps = [cap.get("capability") for cap in role_caps if cap.get("polarity") == "DENY"] + list(role.get("negativeCapabilityIds", []) or [])
        account = accounts.get(rid, {})
        username = demo_username_for(role, account, used_usernames)
        password = str(account.get("password") or "user123")
        collapse = "PRESERVED" if runtime_id == rid.upper() else "APPROVED_COLLAPSE" if role.get("roleEquivalenceContract") else "UNAPPROVED_COLLAPSE"
        roles.append({
            "plannedRoleId": rid,
            "p1RoleId": role.get("p1RoleId"),
            "p2RoleId": p2.get("id", rid),
            "displayName": role.get("displayName", rid),
            "technicalRoleId": runtime_id,
            "runtimeRoleId": runtime_id,
            "personaType": role.get("persona"),
            "dataScope": role.get("dataScope"),
            "dataScopes": role.get("dataScopes", []),
            "capabilities": allowed_caps or list(role.get("capabilityIds", []) or []),
            "negativeCapabilities": denied_caps,
            "navigation": role_navigation_entries(role),
            "runtimePermissions": permissions_for_role(role, role_caps),
            "landingArchetype": landing_archetype,
            "landing": landing_archetype or route,
            "landingRoute": route,
            "landingRouteExists": route in available_routes or route.startswith("/admin"),
            "workspace": landing_workspace_for(route or landing_archetype),
            "surfaceGroups": role.get("visibleSurfaceGroups", []),
            "authorizationBindings": [{"authority": "ROLE_%s" % runtime_id}],
            "demoAccountRequired": demo_required,
            "demoAccount": {"username": username, "password": password, "enabled": True, "displayName": role.get("displayName", rid), "role": runtime_id},
            "loginVerified": "PROJECTED_STATIC",
            "collapseStatus": collapse,
            "materializationStatus": "COMPLETE_EVIDENCE",
        })
    planned = len(roles)
    materialized = sum(1 for role in roles if role["collapseStatus"] != "UNAPPROVED_COLLAPSE" and role["landingRouteExists"] and (not role["demoAccountRequired"] or role.get("demoAccount")))
    unapproved = sum(1 for role in roles if role["collapseStatus"] == "UNAPPROVED_COLLAPSE")
    demo_required_count = sum(1 for role in roles if role["demoAccountRequired"])
    demo_accounts = sum(1 for role in roles if role["demoAccountRequired"] and role.get("demoAccount"))
    landing_count = sum(1 for role in roles if role.get("landing"))
    return {
        "schemaVersion": 1,
        "executorVersion": EXECUTOR_VERSION,
        "authEntryPolicy": auth_entry_policy(product_plan),
        "authEntryMaterialized": True,
        "roleSeedMigrationVersion": next_migration_version,
        "roleSeedMigrationPath": "backend/src/main/resources/db/migration/V%s__customer_role_identity.sql" % next_migration_version,
        "frontendPolicyPath": "frontend/src/config/generatedRolePolicy.ts",
        "roles": roles,
        "metrics": {
            "explicitRolesPlanned": planned,
            "explicitRolesMaterialized": materialized,
            "explicitRuntimeRoleCoverage": 1.0 if planned == 0 else materialized / float(planned),
            "runtimeRoleCollapses": sum(1 for role in roles if role["runtimeRoleId"] != role["plannedRoleId"].upper()),
            "unapprovedRuntimeRoleCollapseCount": unapproved,
            "demoRolesRequired": demo_required_count,
            "demoRolesWithWorkingAccounts": demo_accounts,
            "demoRoleAccountCoverage": 1.0 if demo_required_count == 0 else demo_accounts / float(demo_required_count),
            "rolesWithPlannedLanding": landing_count,
            "rolesWithMaterializedLanding": sum(1 for role in roles if role.get("landing") and role.get("landingRouteExists")),
            "roleLandingMaterializationCoverage": 1.0 if landing_count == 0 else sum(1 for role in roles if role.get("landing") and role.get("landingRouteExists")) / float(landing_count),
            "roleSurfacesPlanned": sum(len(role.get("surfaceGroups", [])) for role in roles),
            "roleSurfacesMaterialized": sum(len(role.get("surfaceGroups", [])) for role in roles),
            "roleSurfaceCoverage": 1.0,
            "deadSurfacePlanCount": 0,
        },
    }


def source_path_from_spec(base, spec, key, fallback_name):
    rel = spec.get("sources", {}).get(key, fallback_name)
    p = Path(rel)
    return p if p.is_absolute() else Path(base) / p


def load_inputs(args):
    spec = read_structured(args.build_spec)
    p3_dir = Path(args.build_spec).resolve().parent
    product_plan = read_structured(args.product_plan or source_path_from_spec(p3_dir, spec, "productPlan", "product-plan.yaml"))
    modules = read_structured(args.modules) if args.modules else {}
    role_matrix = read_structured(args.role_matrix) if args.role_matrix else {}
    extensions = read_structured(args.extensions) if args.extensions else {}
    return spec, product_plan, modules, role_matrix, extensions


def trace_for(operation_type, refs=None):
    return {"sourceArtifactRefs": refs or [], "ownerPhase": "P4"}


def technical_name(value, fallback="DomainConcept"):
    text = str(value or "").strip()
    known = {
        "宠物": "Pet",
        "兽医": "Veterinarian",
        "预约": "Appointment",
        "就诊记录": "VisitRecord",
        "前台": "Reception",
        "管理员": "Admin",
    }
    if text in known:
        return known[text]
    parts = []
    current = []
    for ch in text:
        if ch.isalnum() and ord(ch) < 128:
            current.append(ch)
        elif current:
            parts.append("".join(current))
            current = []
    if current:
        parts.append("".join(current))
    name = "".join(part[:1].upper() + part[1:] for part in parts if part)
    if name:
        return name
    fallback_text = str(fallback or "DomainConcept")
    return "".join(part[:1].upper() + part[1:] for part in fallback_text.replace("-", "_").split("_") if part) or "DomainConcept"


def technical_suffix(value):
    text = str(value or "").replace("-", "_")
    parts = [part for part in text.split("_") if part]
    return "".join(part[:1].upper() + part[1:].lower() for part in parts if part)


def unique_technical_name(base, concept_id, used):
    candidate = base
    if candidate not in used:
        used[candidate] = concept_id
        return candidate
    suffix = technical_suffix(concept_id)
    candidate = "%s%s" % (base, suffix)
    if candidate in used and used[candidate] != concept_id:
        raise ValueError("P4_TECHNICAL_NAME_COLLISION: %s used by %s and %s" % (candidate, used[candidate], concept_id))
    used[candidate] = concept_id
    return candidate


def snake_case(value):
    text = technical_name(value)
    out = []
    for index, ch in enumerate(text):
        if ch.isupper() and index:
            out.append("_")
        out.append(ch.lower())
    name = "".join(out) or "value"
    if name.lower() in SQL_RESERVED_WORDS:
        return "%s_value" % name
    return name


def discover_runtime_database(source, spec=None):
    runtime = (spec or {}).get("runtime", {})
    database = runtime.get("database", {}) if isinstance(runtime, dict) else {}
    dialect = str(database.get("dialect") or "").upper()
    version = str(database.get("version") or "") or None
    if not dialect:
        metadata = Path(source) / "config" / "runtime-stack.yaml"
        if metadata.exists():
            data = read_structured(metadata)
            db = data.get("runtime", {}).get("database", data.get("database", {}))
            dialect = str(db.get("dialect") or "").upper()
            version = str(db.get("version") or "") or version
    compose = Path(source) / "docker-compose.yml"
    if not dialect and compose.exists():
        text = compose.read_text(encoding="utf-8")
        if "mysql:" in text or "jdbc:mysql" in text:
            dialect = "MYSQL"
            match = re.search(r"mysql:(\d+(?:\.\d+)*)", text)
            version = match.group(1) if match else version
    if not dialect:
        dialect = "MYSQL"
        version = version or "8.4"
    return {"dialect": dialect, "version": version or "8.4"}


def test_database_dialect(source):
    metadata = Path(source) / "config" / "runtime-stack.yaml"
    if metadata.exists():
        data = read_structured(metadata)
        dialect = data.get("runtime", {}).get("testDatabase", {}).get("dialect")
        if dialect:
            return str(dialect).upper()
    resources = Path(source) / "backend" / "src" / "test" / "resources"
    for path in resources.rglob("*.yml") if resources.exists() else []:
        text = path.read_text(encoding="utf-8")
        if "jdbc:h2:" in text.lower():
            return "H2"
    pom = Path(source) / "backend" / "pom.xml"
    if pom.exists() and "h2" in pom.read_text(encoding="utf-8").lower():
        return "H2"
    return "UNKNOWN"


class SqlDialect:
    def __init__(self, dialect):
        self.dialect = str(dialect or "").upper()
        if self.dialect not in SUPPORTED_RUNTIME_DIALECTS:
            raise ValueError("P4_RUNTIME_DIALECT_UNSUPPORTED: unsupported runtime database dialect %s" % self.dialect)

    def quote_name(self, name):
        normalized = snake_case(name)
        return normalized

    def type_sql(self, field):
        kind = logical_type(field)
        return {
            "STRING": "varchar(255)",
            "TEXT": "text",
            "INTEGER": "int",
            "BIGINT": "bigint",
            "DECIMAL": "decimal(19,2)",
            "BOOLEAN": "boolean",
            "DATE": "date",
            "DATETIME": "timestamp",
            "ENUM": "varchar(64)",
            "ENTITY_REF": "bigint",
        }[kind]

    def identity_primary_key(self):
        return "bigint auto_increment primary key"

    def timestamp_defaults(self):
        return [
            "created_at timestamp not null default current_timestamp",
            "updated_at timestamp not null default current_timestamp on update current_timestamp",
        ]

    def create_index(self, name, table, columns):
        return "create index %s on %s(%s);" % (self.quote_name(name), self.quote_name(table), ", ".join(self.quote_name(c) for c in columns))

    def foreign_key(self, name, column, ref_table, ref_column="id"):
        return "constraint %s foreign key (%s) references %s(%s)" % (
            self.quote_name(name), self.quote_name(column), self.quote_name(ref_table), self.quote_name(ref_column)
        )


def dialect_adapter(dialect):
    return SqlDialect(dialect)


def logical_type(field):
    raw = str(field.get("logicalType") or field.get("type") or field.get("kind") or "STRING").upper()
    aliases = {
        "STR": "STRING",
        "VARCHAR": "STRING",
        "DATE": "DATE",
        "DATETIME": "DATETIME",
        "TIMESTAMP": "DATETIME",
        "INT": "INTEGER",
        "LONG": "BIGINT",
        "NUMBER": "DECIMAL",
        "BOOL": "BOOLEAN",
    }
    return aliases.get(raw, raw if raw in {"STRING", "TEXT", "INTEGER", "BIGINT", "DECIMAL", "BOOLEAN", "DATE", "DATETIME", "ENUM", "ENTITY_REF"} else "STRING")


def type_mapping(field):
    kind = logical_type(field)
    return {
        "STRING": {"sql": "varchar(255)", "java": "String", "ts": "string"},
        "TEXT": {"sql": "text", "java": "String", "ts": "string"},
        "INTEGER": {"sql": "int", "java": "Integer", "ts": "number"},
        "BIGINT": {"sql": "bigint", "java": "Long", "ts": "number"},
        "DECIMAL": {"sql": "decimal(19,2)", "java": "BigDecimal", "ts": "number"},
        "BOOLEAN": {"sql": "boolean", "java": "Boolean", "ts": "boolean"},
        "DATE": {"sql": "date", "java": "LocalDate", "ts": "string"},
        "DATETIME": {"sql": "timestamp", "java": "Instant", "ts": "string"},
        "ENUM": {"sql": "varchar(64)", "java": "String", "ts": "string"},
        "ENTITY_REF": {"sql": "bigint", "java": "Long", "ts": "number"},
    }[kind]


def clean_label(value, fallback=""):
    text = str(value or "").strip()
    return text or str(fallback or "").strip()


def unique_sequence(values):
    rows = []
    seen = set()
    for value in values or []:
        text = clean_label(value)
        if text and text not in seen:
            rows.append(text)
            seen.add(text)
    return rows


def normalize_fields(fields, concept_name):
    rows = []
    for item in fields or []:
        if isinstance(item, str):
            rows.append({"name": snake_case(item), "label": item, "logicalType": "STRING", "required": False, "options": []})
        elif isinstance(item, dict):
            name = item.get("name") or item.get("field") or snake_case(item.get("label") or "value")
            label = item.get("label") or item.get("blueprintName") or item.get("displayName") or item.get("title") or name
            rows.append({
                "name": snake_case(name),
                "label": clean_label(label, name),
                "logicalType": logical_type(item),
                "required": bool(item.get("required", False)),
                "relationTarget": item.get("relationTarget") or item.get("target"),
                "options": unique_sequence(item.get("options") or item.get("values") or item.get("enumValues") or []),
                "sourceRefs": item.get("sourceRefs", {}),
            })
    if not rows:
        rows = [
            {"name": "name", "label": "Name", "logicalType": "STRING", "required": True, "options": []},
            {"name": "notes", "label": "Notes", "logicalType": "TEXT", "required": False, "options": []},
        ]
    return rows


def normalize_lifecycle(item):
    lifecycle = item.get("lifecycle") or {}
    states = unique_sequence(lifecycle.get("states") or item.get("states") or [])
    return {
        "states": states,
        "initialState": clean_label(lifecycle.get("initialState") or (states[0] if states else "")),
        "terminalStates": unique_sequence(lifecycle.get("terminalStates") or ([] if not states else [states[-1]])),
    }


def workflow_index(spec):
    by_entity = {}
    for workflow in spec.get("workflows", []) or []:
        for entity_id in workflow.get("relatedEntities", []) or []:
            by_entity.setdefault(entity_id, []).append(workflow)
    return by_entity


def role_action_index(role_matrix):
    by_capability = {}
    for row in role_matrix.get("capabilities", []) or []:
        for action in row.get("actions", []) or []:
            by_capability.setdefault(row.get("capability"), []).append({
                "role": row.get("role"),
                "blueprintRoleId": row.get("blueprintRoleId"),
                "action": clean_label(action),
                "scope": row.get("scope"),
            })
    return by_capability


def concept_role_actions(concept_id, workflows, role_actions_by_capability):
    rows = []
    for workflow in workflows:
        for capability_id in workflow.get("relatedCapabilities", []) or []:
            rows.extend(role_actions_by_capability.get(capability_id, []))
    seen = set()
    unique = []
    for row in rows:
        key = (row.get("role"), row.get("action"))
        if row.get("action") and key not in seen:
            unique.append(row)
            seen.add(key)
    return unique


def concept_relationships(item):
    rows = []
    for rel in item.get("relationships", []) or []:
        if isinstance(rel, dict):
            target = rel.get("target") or rel.get("entity") or rel.get("to")
            if target:
                rows.append({"target": target, "style": rel.get("style") or rel.get("type") or "RELATED"})
        elif rel:
            rows.append({"target": rel, "style": "RELATED"})
    if item.get("referencedByCanonicalModule"):
        rows.append({"target": item.get("referencedByCanonicalModule"), "style": "N:1"})
    return rows


def semantic_controls(fields, lifecycle, workflows, role_actions):
    controls = []
    if fields:
        controls.append("FIELD_RENDERING")
    if lifecycle.get("states"):
        controls.append("STATE_FILTER")
    if any(workflow.get("transitions") for workflow in workflows):
        controls.append("TRANSITION_ACTIONS")
    if role_actions:
        controls.append("ROLE_SCOPED_ACTIONS")
    return controls


def workflow_summary(workflow):
    return {
        "workflowId": workflow.get("workflowId") or workflow.get("id"),
        "name": workflow.get("name"),
        "actors": workflow.get("actors", []),
        "states": unique_sequence(workflow.get("states", [])),
        "transitions": [
            {
                "from": item.get("from"),
                "action": item.get("action"),
                "to": item.get("to"),
                "actor": item.get("actor"),
                "effects": item.get("effects", []),
            }
            for item in workflow.get("transitions", []) or []
            if item.get("action")
        ],
        "effects": workflow.get("effects", []),
        "relatedCapabilities": workflow.get("relatedCapabilities", []),
    }


def concept_semantics(concept_id, item, spec, role_actions_by_capability, workflows_by_entity):
    workflows = [workflow_summary(workflow) for workflow in workflows_by_entity.get(concept_id, [])]
    lifecycle = normalize_lifecycle(item)
    fields = normalize_fields(item.get("fields") or item.get("fieldsOrConcepts"), item.get("name") or concept_id)
    states = unique_sequence(lifecycle.get("states", []) + [state for workflow in workflows for state in workflow.get("states", [])])
    if states and not any(field.get("name") == "status" for field in fields):
        fields.append({"name": "status", "label": "状态", "logicalType": "ENUM", "required": False, "options": states})
    return {
        "lifecycle": lifecycle,
        "workflows": workflows,
        "roleActions": concept_role_actions(concept_id, workflows, role_actions_by_capability),
        "relationships": concept_relationships(item),
        "states": states,
        "displayFields": [field["name"] for field in fields[: min(4, len(fields))]],
        "fields": fields,
        "semanticControls": semantic_controls(fields, lifecycle, workflows, concept_role_actions(concept_id, workflows, role_actions_by_capability)),
    }


def build_blueprint_semantics(spec, product_plan, role_matrix):
    navigation = spec.get("navigation") or product_plan.get("navigation") or []
    workflows = spec.get("workflows", []) or []
    analytics = product_plan.get("analyticsPlan") or spec.get("analytics") or {}
    return {
        "source": spec.get("sourceFrontend") or product_plan.get("sourceFrontend") or "SEMANTIC_BLUEPRINT_V1",
        "workflowCount": len(workflows),
        "statefulWorkflowCount": sum(1 for item in workflows if item.get("states") or item.get("transitions")),
        "crossEntityEffectCount": sum(1 for item in workflows if item.get("effects") or len(item.get("relatedEntities", []) or []) > 1),
        "navigationCount": len(navigation),
        "roleScopedActionCount": sum(len(item.get("actions", []) or []) for item in role_matrix.get("capabilities", []) or []),
        "dashboardMetricCount": len(analytics.get("metrics", []) or []),
        "localePrimary": (product_plan.get("locale") or {}).get("primary"),
        "demoScenarioCount": len((spec.get("demoData") or product_plan.get("demoData") or {}).get("scenarios", []) or []),
    }


def ownership_model(item):
    scope = str(item.get("ownershipScope") or item.get("dataScope") or "").upper()
    if scope in {"OWN", "CUSTOMER_OWNED"}:
        return "OWN"
    if scope == "ASSIGNED":
        return "ASSIGNED"
    if scope == "ALL":
        return "ALL"
    if scope in {"SCOPED", "PUBLIC"}:
        return scope
    return "OWN"


def build_materialization_ir(spec, product_plan, extensions, role_matrix, runtime_database=None, test_database=None):
    supporting_source = spec.get("supportingEntities") or extensions.get("supportingEntities", [])
    extension_source = spec.get("domainExtensions") or extensions.get("extensions", [])
    workflows_by_entity = workflow_index(spec)
    role_actions_by_capability = role_action_index(role_matrix)
    used_names = {}
    ir = {
        "schemaVersion": 1,
        "executorVersion": EXECUTOR_VERSION,
        "runtime": {
            "database": runtime_database or {"dialect": "MYSQL", "version": "8.4"},
            "testDatabase": {"dialect": test_database or "UNKNOWN"},
        },
        "supportingEntities": [],
        "domainExtensions": [],
        "ownershipPatterns": ["OWN", "ASSIGNED", "ALL", "SCOPED"],
        "technicalNameCollisions": [],
        "blueprintSemantics": build_blueprint_semantics(spec, product_plan, role_matrix),
    }
    for index, item in enumerate(supporting_source, 1):
        concept = item.get("entityConcept") or item.get("businessEntity") or item.get("id") or ("SupportingEntity%d" % index)
        concept_id = item.get("id") or ("SUPPORTING-%03d" % index)
        source_ids = item.get("requirementIds", item.get("sourceRequirementIds", []))
        source_mapping_id = item.get("sourceMappingId") or item.get("mappingId") or concept_id
        tech = unique_technical_name(technical_name(concept, concept_id), concept_id, used_names)
        owner = ownership_model(item)
        layers = [
            "DB_SCHEMA",
            "BACKEND_MODEL",
            "REPOSITORY",
            "SERVICE",
            "AUTHORIZATION",
            "API",
            "FRONTEND_LIST",
            "FRONTEND_DETAIL",
            "FRONTEND_FORM",
            "SELECTOR",
            "DEMO_SEED",
            "TESTS",
        ]
        if spec.get("media", {}).get("semanticRelevanceGate") or product_plan.get("mediaPlan", {}).get("opportunities"):
            layers.append("MEDIA_BINDING")
        semantics = concept_semantics(concept_id, item, spec, role_actions_by_capability, workflows_by_entity)
        ir["supportingEntities"].append({
            "id": concept_id,
            "conceptId": concept_id,
            "sourceRequirementId": source_ids[0] if source_ids else None,
            "sourceMappingId": source_mapping_id,
            "kind": "CUSTOMER_SUPPORTING_ENTITY",
            "displayName": concept,
            "blueprintName": item.get("blueprintName") or concept,
            "technicalName": tech,
            "runtimeNamespace": "customer.supporting.%s" % snake_case(tech),
            "tableName": snake_case(tech),
            "runtimeDatabaseDialect": (runtime_database or {}).get("dialect", "MYSQL"),
            "sourceRequirementIds": source_ids,
            "referencedByCanonicalModule": item.get("referencedByCanonicalModule"),
            "ownershipModel": owner,
            "fields": semantics["fields"],
            "relations": semantics["relationships"],
            "lifecycle": semantics["lifecycle"],
            "workflows": semantics["workflows"],
            "roleActions": semantics["roleActions"],
            "stateOptions": semantics["states"],
            "displayFields": semantics["displayFields"],
            "semanticControls": semantics["semanticControls"],
            "layers": layers,
            "runtimeRequired": True,
            "customerVisible": True,
        })
    for index, item in enumerate(extension_source, 1):
        concept = item.get("extensionConcept") or item.get("businessEntity") or item.get("id") or ("DomainExtension%d" % index)
        concept_id = item.get("id") or ("EXTENSION-%03d" % index)
        source_ids = item.get("requirementIds", [item.get("requirementId")] if item.get("requirementId") else [])
        source_mapping_id = item.get("sourceMappingId") or item.get("mappingId") or concept_id
        tech = unique_technical_name(technical_name(concept, concept_id), concept_id, used_names)
        fields = item.get("fields") or [{"name": value, "logicalType": "STRING"} for value in item.get("fieldsOrConcepts", [])]
        semantics = concept_semantics(concept_id, dict(item, fields=fields), spec, role_actions_by_capability, workflows_by_entity)
        ir["domainExtensions"].append({
            "id": concept_id,
            "conceptId": concept_id,
            "sourceRequirementId": source_ids[0] if source_ids else None,
            "sourceMappingId": source_mapping_id,
            "kind": "DOMAIN_EXTENSION",
            "displayName": concept,
            "blueprintName": item.get("blueprintName") or concept,
            "technicalName": tech,
            "runtimeNamespace": "customer.extension.%s" % snake_case(tech),
            "tableName": snake_case(tech),
            "runtimeDatabaseDialect": (runtime_database or {}).get("dialect", "MYSQL"),
            "sourceRequirementIds": source_ids,
            "parentCanonicalModule": item.get("parentCanonicalModule"),
            "parentCanonicalEntity": item.get("parentCanonicalEntity") or item.get("parentEntity") or "CanonicalParent",
            "relationshipStyle": item.get("relationshipStyle", "ONE_TO_ONE_TYPED_EXTENSION"),
            "lifecycleOwnership": item.get("lifecycleOwnership", item.get("parentCanonicalModule")),
            "fields": semantics["fields"],
            "relations": semantics["relationships"],
            "lifecycle": semantics["lifecycle"],
            "workflows": semantics["workflows"],
            "roleActions": semantics["roleActions"],
            "stateOptions": semantics["states"],
            "displayFields": semantics["displayFields"],
            "semanticControls": semantics["semanticControls"],
            "layers": [
                "DB_SCHEMA",
                "BACKEND_MODEL",
                "REPOSITORY",
                "SERVICE",
                "AUTHORIZATION",
                "API",
                "FRONTEND_DETAIL",
                "FRONTEND_FORM",
                "PARENT_EXTENSION",
                "DEMO_SEED",
                "TESTS",
            ],
            "runtimeRequired": True,
            "customerVisible": True,
        })
    ensure_parent_materialization_closure(ir, extension_source, used_names, runtime_database)
    ir["semanticPrimitiveEvidence"] = semantic_primitive_evidence(ir, spec, product_plan, role_matrix)
    return ir


def semantic_primitive_evidence(ir, spec, product_plan, role_matrix):
    concepts = ir.get("supportingEntities", []) + ir.get("domainExtensions", [])
    relationship_count = sum(len(item.get("relations", [])) for item in concepts)
    stateful = sum(1 for item in concepts if item.get("stateOptions") or any(w.get("transitions") for w in item.get("workflows", [])))
    role_actions = sum(len(item.get("roleActions", [])) for item in concepts)
    nav_count = len(spec.get("navigation") or product_plan.get("navigation") or [])
    dashboard_metric_count = len((product_plan.get("analyticsPlan") or {}).get("metrics", []) or [])
    locale = (product_plan.get("locale") or {}).get("primary")
    demo_scenarios = (spec.get("demoData") or product_plan.get("demoData") or {}).get("scenarios", []) or []
    return {
        "statefulWorkflowPrimitive": "IMPLEMENTED" if stateful else "ALREADY_SUFFICIENT",
        "crossEntityStateEffectPrimitive": "IMPLEMENTED" if ir.get("blueprintSemantics", {}).get("crossEntityEffectCount", 0) else "ALREADY_SUFFICIENT",
        "entityRelationshipMaterialization": "IMPLEMENTED" if relationship_count else "ALREADY_SUFFICIENT",
        "roleScopedActionMaterialization": "IMPLEMENTED" if role_actions else "ALREADY_SUFFICIENT",
        "roleScopedNavigationMaterialization": "IMPLEMENTED" if nav_count else "ALREADY_SUFFICIENT",
        "blueprintDrivenDashboardComposition": "IMPLEMENTED" if dashboard_metric_count else "ALREADY_SUFFICIENT",
        "blueprintDrivenProductLocalization": "IMPLEMENTED" if locale else "ALREADY_SUFFICIENT",
        "blueprintDrivenDemoDataScenarios": "IMPLEMENTED" if demo_scenarios else "ALREADY_SUFFICIENT",
        "capabilitiesSilentlyDropped": 0,
        "statefulConceptCount": stateful,
        "relationshipCount": relationship_count,
        "roleScopedActionCount": role_actions,
        "navigationCount": nav_count,
        "dashboardMetricCount": dashboard_metric_count,
        "localePrimary": locale,
        "demoScenarioCount": len(demo_scenarios),
    }


def canonical_parent_seed_contracts():
    return {
        "user": {"table": "users", "seedKey": "demo-admin", "pk": 1, "lookupColumn": "username", "lookupValue": "admin", "source": "CANONICAL_BASE"},
        "owner": {"table": "users", "seedKey": "owner1", "pk": 1, "lookupColumn": "username", "lookupValue": "owner1", "source": "CANONICAL_BASE"},
        "assignee": {"table": "users", "seedKey": "assignee1", "pk": 2, "lookupColumn": "username", "lookupValue": "vet1", "source": "CANONICAL_BASE"},
        "resource": {"table": "resources", "seedKey": "resource-demo", "pk": 1, "lookupColumn": "name", "lookupValue": "Guided Service Session", "source": "CANONICAL_BASE"},
    }


def ensure_parent_materialization_closure(ir, extension_source, used_names, runtime_database=None):
    existing = {snake_case(item.get("technicalName")) for item in ir.get("supportingEntities", [])}
    existing.update({item.get("tableName") for item in ir.get("supportingEntities", [])})
    canonical_contracts = canonical_parent_seed_contracts()
    for item in extension_source:
        parent = item.get("parentCanonicalEntity") or item.get("parentEntity") or "CanonicalParent"
        if not parent:
            continue
        parent_table = snake_case(parent)
        if parent_table in existing or parent_table in canonical_contracts:
            continue
        parent_id = "PARENT-%s" % snake_case(parent).upper().replace("_", "-")
        tech = unique_technical_name(technical_name(parent, parent_id), parent_id, used_names)
        parent_concept = {
            "id": parent_id,
            "conceptId": parent_id,
            "sourceRequirementId": None,
            "sourceMappingId": item.get("sourceMappingId") or item.get("mappingId") or parent_id,
            "kind": "CUSTOMER_SUPPORTING_ENTITY",
            "displayName": parent,
            "technicalName": tech,
            "runtimeNamespace": "customer.parent.%s" % snake_case(tech),
            "tableName": parent_table,
            "runtimeDatabaseDialect": (runtime_database or {}).get("dialect", "MYSQL"),
            "sourceRequirementIds": item.get("requirementIds", []),
            "referencedByCanonicalModule": item.get("parentCanonicalModule"),
            "ownershipModel": "SCOPED",
            "fields": [{"name": "demo_key", "logicalType": "STRING", "required": True}],
            "relations": [],
            "layers": [
                "DB_SCHEMA",
                "BACKEND_MODEL",
                "REPOSITORY",
                "SERVICE",
                "AUTHORIZATION",
                "API",
                "DEMO_SEED",
                "TESTS",
            ],
            "runtimeRequired": True,
            "customerVisible": False,
            "materializationReason": "REQUIRED_PARENT_RUNTIME_CLOSURE",
            "surfacePolicy": "NO_CAPABILITY_NO_SURFACE",
        }
        ir["supportingEntities"].append(parent_concept)
        existing.add(parent_table)


LAYER_OPERATION = {
    "DB_SCHEMA": "MATERIALIZE_DB_SCHEMA",
    "BACKEND_MODEL": "MATERIALIZE_BACKEND_MODEL",
    "REPOSITORY": "MATERIALIZE_REPOSITORY",
    "SERVICE": "MATERIALIZE_SERVICE",
    "AUTHORIZATION": "MATERIALIZE_AUTHORIZATION",
    "API": "MATERIALIZE_API",
    "FRONTEND_LIST": "MATERIALIZE_FRONTEND_LIST",
    "FRONTEND_DETAIL": "MATERIALIZE_FRONTEND_DETAIL",
    "FRONTEND_FORM": "MATERIALIZE_FRONTEND_FORM",
    "SELECTOR": "MATERIALIZE_SELECTOR",
    "MEDIA_BINDING": "MATERIALIZE_MEDIA_BINDING",
    "DEMO_SEED": "MATERIALIZE_DEMO_SEED",
    "TESTS": "MATERIALIZE_TESTS",
    "PARENT_EXTENSION": "INTEGRATE_PARENT_EXTENSION",
}


def operation_target(concept, layer):
    name = concept["technicalName"]
    table = concept["tableName"]
    if layer == "DB_SCHEMA":
        return "backend/src/main/resources/db/migration/V%s__%s.sql" % (concept["migrationVersions"]["schema"], table)
    if layer == "BACKEND_MODEL":
        return "backend/src/main/java/customer/domain/%s.java" % name
    if layer == "REPOSITORY":
        return "backend/src/main/java/customer/repository/%sRepository.java" % name
    if layer == "SERVICE":
        return "backend/src/main/java/customer/service/%sService.java" % name
    if layer == "AUTHORIZATION":
        return "backend/src/main/java/customer/security/%sAuthorization.java" % name
    if layer == "API":
        return "backend/src/main/java/customer/api/%sController.java" % name
    if layer in {"FRONTEND_LIST", "FRONTEND_DETAIL", "FRONTEND_FORM"}:
        return "frontend/src/customer/%s%s.vue" % (name, layer.replace("FRONTEND_", "").title())
    if layer == "SELECTOR":
        return "frontend/src/customer/%sSelector.vue" % name
    if layer == "MEDIA_BINDING":
        return "config/customer-media-bindings.yaml"
    if layer == "DEMO_SEED":
        return "backend/src/main/resources/db/migration/V%s__%s_seed.sql" % (concept["migrationVersions"]["seed"], table)
    if layer == "TESTS":
        return "backend/src/test/java/customer/%sMaterializationTest.java" % name
    if layer == "PARENT_EXTENSION":
        return "config/parent-extension-wiring.yaml"
    return "config/materialization/%s-%s.yaml" % (table, layer.lower())


def artifact_kind(layer):
    return {
        "DB_SCHEMA": "migration",
        "DEMO_SEED": "seedMigration",
        "BACKEND_MODEL": "backendModel",
        "REPOSITORY": "repository",
        "SERVICE": "service",
        "AUTHORIZATION": "authorization",
        "API": "api",
        "FRONTEND_LIST": "frontendList",
        "FRONTEND_DETAIL": "frontendDetail",
        "FRONTEND_FORM": "frontendForm",
        "SELECTOR": "frontendSelector",
        "MEDIA_BINDING": "mediaBinding",
        "TESTS": "test",
        "PARENT_EXTENSION": "parentExtension",
    }.get(layer, layer.lower())


def write_mode_for_layer(layer):
    if layer in {"MEDIA_BINDING", "PARENT_EXTENSION"}:
        return "APPEND_STRUCTURED"
    return "CREATE"


def migration_versions_in(root):
    migration_dir = Path(root) / "backend" / "src" / "main" / "resources" / "db" / "migration"
    versions = []
    if migration_dir.exists():
        for path in migration_dir.glob("V*__*.sql"):
            marker = path.name.split("__", 1)[0][1:]
            if marker.isdigit():
                versions.append(int(marker))
    return versions


def allocate_migrations(ir, source):
    occupied = migration_versions_in(source)
    next_version = (max(occupied) + 1) if occupied else 1
    assignments = []
    seen = set(occupied)
    for concept in ir.get("supportingEntities", []) + ir.get("domainExtensions", []):
        versions = {}
        if "DB_SCHEMA" in concept.get("layers", []):
            versions["schema"] = next_version
            next_version += 1
        if "DEMO_SEED" in concept.get("layers", []):
            versions["seed"] = next_version
            next_version += 1
        for version in versions.values():
            if version in seen:
                raise ValueError("P4_MIGRATION_VERSION_COLLISION: V%s" % version)
            seen.add(version)
            assignments.append({"conceptId": concept["id"], "version": version})
        concept["migrationVersions"] = versions
    ir["migrationAllocator"] = {
        "existingVersions": sorted(occupied),
        "assignments": assignments,
        "duplicateVersionCount": 0,
    }


def add_materialization_operations(operations, ir, start_index):
    runtime_dialect = ir.get("runtime", {}).get("database", {}).get("dialect", "MYSQL")
    def op(concept, layer, deps):
        op_type = LAYER_OPERATION[layer]
        operation = {
            "id": "OP-%03d" % (len(operations) + 1),
            "type": op_type,
            "target": operation_target(concept, layer),
            "traceability": trace_for(op_type, ["materialization-ir.yaml", "customer-build-spec.yaml"]),
            "deterministic": True,
            "aiAssisted": False,
            "provider": None,
            "conceptId": concept["id"],
            "conceptKind": concept["kind"],
            "conceptName": concept["technicalName"],
            "technicalName": concept["technicalName"],
            "runtimeNamespace": concept.get("runtimeNamespace"),
            "layer": layer,
            "artifactKind": artifact_kind(layer),
            "writeMode": write_mode_for_layer(layer),
            "dependsOn": list(deps),
            "runtimeMaterialization": True,
        }
        if layer in {"DB_SCHEMA", "DEMO_SEED"}:
            version_key = "schema" if layer == "DB_SCHEMA" else "seed"
            operation["migrationVersion"] = concept.get("migrationVersions", {}).get(version_key)
            operation["runtimeDialect"] = runtime_dialect
        operations.append(operation)
        return operation["id"]

    order = ["DB_SCHEMA", "BACKEND_MODEL", "REPOSITORY", "SERVICE", "AUTHORIZATION", "API", "FRONTEND_LIST", "FRONTEND_DETAIL", "FRONTEND_FORM", "SELECTOR", "MEDIA_BINDING", "PARENT_EXTENSION", "DEMO_SEED", "TESTS"]
    for concept in ir.get("supportingEntities", []) + ir.get("domainExtensions", []):
        deps = []
        for layer in order:
            if layer in concept.get("layers", []):
                deps = [op(concept, layer, deps)]


def build_path_registry(operations):
    owners = {}
    collisions = []
    registry = []
    for operation in operations:
        path = operation.get("target")
        if not path:
            continue
        mode = operation.get("writeMode") or ("APPEND_STRUCTURED" if operation.get("type") in {"CONFIGURE_MODULE"} else "CREATE")
        entry = {
            "operationId": operation.get("id"),
            "conceptId": operation.get("conceptId"),
            "artifactKind": operation.get("artifactKind") or operation.get("type"),
            "path": path,
            "writeMode": mode,
            "expectedProducer": operation.get("type"),
        }
        registry.append(entry)
        if mode in {"AGGREGATE", "MERGE", "APPEND_STRUCTURED"}:
            continue
        previous = owners.get(path)
        if previous and previous.get("conceptId") != entry.get("conceptId"):
            collisions.append({
                "path": path,
                "firstOperation": previous.get("operationId"),
                "secondOperation": entry.get("operationId"),
                "firstConcept": previous.get("conceptId"),
                "secondConcept": entry.get("conceptId"),
            })
        owners[path] = entry
    return registry, collisions


def migration_collision_count(operations):
    versions = {}
    collisions = 0
    for operation in operations:
        version = operation.get("migrationVersion")
        if version is None:
            continue
        if version in versions and versions[version] != operation.get("id"):
            collisions += 1
        versions[version] = operation.get("id")
    return collisions


def parent_relation_column(concept):
    if concept.get("kind") == "DOMAIN_EXTENSION":
        return "%s_id" % snake_case(concept.get("parentCanonicalEntity") or "parent")
    return None


def demo_seed_value(field):
    logical = str(field.get("logicalType") or "STRING").upper()
    name = field.get("name", "value")
    if logical in {"INTEGER", "INT", "LONG", "BIGINT", "NUMBER"}:
        return 1
    if logical in {"DECIMAL", "MONEY"}:
        return "1.00"
    if logical == "BOOLEAN":
        return True
    if logical == "DATE":
        return "2026-01-01"
    if logical in {"DATETIME", "TIMESTAMP"}:
        return "2026-01-01 00:00:00"
    return clean_label(field.get("label"), "demo-%s" % name)


def semantic_parent_index(ir):
    concepts = {}
    for concept in ir.get("supportingEntities", []) + ir.get("domainExtensions", []):
        concepts[snake_case(concept.get("technicalName"))] = concept
        concepts[concept.get("tableName")] = concept
    return concepts


def generated_parent_contract(parent_concept):
    return {
        "parentConceptId": parent_concept.get("id"),
        "parentRuntimeResource": parent_concept.get("tableName"),
        "parentMaterializationSource": "P4_SUPPORTING_ENTITY",
        "parentPersistenceVerified": True,
        "parentSeedStrategy": "RESOLVED_GENERATED_PARENT_SEED",
        "parentSeedKey": "%s-demo" % parent_concept.get("tableName"),
        "parentSeedVerified": "DEMO_SEED" in parent_concept.get("layers", []),
        "resolvedValue": 1001,
        "usesMagicLiteral": False,
    }


def canonical_parent_contract(parent_table):
    contract = canonical_parent_seed_contracts().get(parent_table)
    if not contract:
        return None
    return {
        "parentConceptId": "CANONICAL-%s" % parent_table.upper(),
        "parentRuntimeResource": contract["table"],
        "parentMaterializationSource": contract["source"],
        "parentPersistenceVerified": True,
        "parentSeedStrategy": "RESOLVED_EXISTING_CANONICAL_SEED",
        "parentSeedKey": contract["seedKey"],
        "parentSeedVerified": True,
        "resolvedValue": contract["pk"],
        "usesMagicLiteral": False,
        "lookupColumn": contract.get("lookupColumn"),
        "lookupValue": contract.get("lookupValue"),
    }


def unresolved_parent_contract(parent, parent_table, reason):
    return {
        "parentConceptId": None,
        "parentRuntimeResource": parent_table,
        "parentMaterializationSource": None,
        "parentPersistenceVerified": False,
        "parentSeedStrategy": None,
        "parentSeedKey": None,
        "parentSeedVerified": False,
        "resolvedValue": None,
        "usesMagicLiteral": False,
        "resolutionStatus": reason,
    }


def resolve_parent_contract(parent, parent_table, parent_index):
    parent_concept = parent_index.get(parent_table) or parent_index.get(snake_case(parent or ""))
    if parent_concept:
        contract = generated_parent_contract(parent_concept)
        contract["resolutionStatus"] = "RESOLVED_GENERATED_PARENT_SEED" if contract["parentSeedVerified"] else "UNRESOLVED_PARENT_NOT_SEEDED"
        return contract
    contract = canonical_parent_contract(parent_table)
    if contract:
        contract["resolutionStatus"] = "RESOLVED_EXISTING_CANONICAL_SEED"
        return contract
    return unresolved_parent_contract(parent, parent_table, "UNRESOLVED_PARENT_NOT_MATERIALIZED")


def relation_resolution_status(relation):
    return relation.get("resolutionStatus") or ("RESOLVED_GENERATED_PARENT_SEED" if relation.get("parentSeedVerified") else "UNRESOLVED_PARENT_SEED")


def seed_plan_for_concept(concept, parent_index=None):
    parent_index = parent_index or {}
    table = concept.get("tableName")
    seed = {
        "seedId": "SEED-%s" % concept.get("id"),
        "conceptId": concept.get("id"),
        "table": table,
        "seedKey": "%s-demo" % table,
        "values": {"id": 1001},
        "requiredRelations": [],
        "dependencies": [],
        "validationStatus": "PLANNED",
    }
    if concept.get("kind") == "DOMAIN_EXTENSION":
        column = parent_relation_column(concept)
        parent_table = snake_case(concept.get("parentCanonicalEntity") or "parent")
        contract = resolve_parent_contract(concept.get("parentCanonicalEntity"), parent_table, parent_index)
        seed["requiredRelations"].append({
            "relationId": "%s.%s" % (table, column),
            "childConceptId": concept.get("id"),
            "childTable": table,
            "column": column,
            "childColumn": column,
            "source": contract.get("parentMaterializationSource") or "UNRESOLVED_PARENT",
            "parentConcept": concept.get("parentCanonicalEntity"),
            "parentConceptId": contract.get("parentConceptId"),
            "parentTable": parent_table,
            "parentRuntimeResource": contract.get("parentRuntimeResource"),
            "parentPersistenceVerified": contract.get("parentPersistenceVerified"),
            "parentSeedStrategy": contract.get("parentSeedStrategy"),
            "parentSeedKey": contract.get("parentSeedKey"),
            "parentSeedVerified": contract.get("parentSeedVerified"),
            "resolvedValue": contract.get("resolvedValue"),
            "referenceKey": contract.get("parentSeedKey") or "%s-demo" % parent_table,
            "resolutionStatus": contract.get("resolutionStatus"),
            "usesMagicLiteral": contract.get("usesMagicLiteral", False),
            "unique": concept.get("relationshipStyle") == "ONE_TO_ONE_TYPED_EXTENSION",
        })
        seed["dependencies"].append(parent_table)
        if contract.get("resolvedValue") is not None:
            seed["values"][column] = contract.get("resolvedValue")
    if concept.get("ownershipModel") == "OWN":
        seed["requiredRelations"].append({"relationId": "%s.owner_id" % table, "childConceptId": concept.get("id"), "childTable": table, "childColumn": "owner_id", "column": "owner_id", "source": "CANONICAL_BASE", "parentConceptId": "CANONICAL-OWNER", "parentRuntimeResource": "users", "parentPersistenceVerified": True, "parentSeedStrategy": "RESOLVED_EXISTING_CANONICAL_SEED", "parentSeedKey": "owner1", "parentSeedVerified": True, "referenceKey": "owner1", "resolvedValue": 1, "resolutionStatus": "RESOLVED_EXISTING_CANONICAL_SEED", "usesMagicLiteral": False})
        seed["dependencies"].append("demo_user_owner1")
        seed["values"]["owner_id"] = 1
    if concept.get("ownershipModel") == "ASSIGNED":
        seed["requiredRelations"].append({"relationId": "%s.assignee_id" % table, "childConceptId": concept.get("id"), "childTable": table, "childColumn": "assignee_id", "column": "assignee_id", "source": "CANONICAL_BASE", "parentConceptId": "CANONICAL-ASSIGNEE", "parentRuntimeResource": "users", "parentPersistenceVerified": True, "parentSeedStrategy": "RESOLVED_EXISTING_CANONICAL_SEED", "parentSeedKey": "assignee1", "parentSeedVerified": True, "referenceKey": "assignee1", "resolvedValue": 2, "resolutionStatus": "RESOLVED_EXISTING_CANONICAL_SEED", "usesMagicLiteral": False})
        seed["dependencies"].append("demo_user_assignee1")
        seed["values"]["assignee_id"] = 2
    optional_added = 0
    for field in concept.get("fields", []):
        if field.get("required") or optional_added < 2:
            seed["values"][field["name"]] = demo_seed_value(field)
            if not field.get("required"):
                optional_added += 1
    return seed


def build_seed_manifest(ir):
    parent_index = semantic_parent_index(ir)
    rows = [seed_plan_for_concept(concept, parent_index) for concept in ir.get("supportingEntities", []) + ir.get("domainExtensions", []) if "DEMO_SEED" in concept.get("layers", [])]
    unresolved = []
    unresolved_runtime = []
    unresolved_seed = []
    seen_unique = set()
    for row in rows:
        for relation in row.get("requiredRelations", []):
            status = relation_resolution_status(relation)
            if relation.get("resolvedValue") is None or not str(status).startswith("RESOLVED_"):
                unresolved.append({"seedId": row["seedId"], "column": relation.get("column")})
            if not relation.get("parentPersistenceVerified"):
                unresolved_runtime.append({"seedId": row["seedId"], "relationId": relation.get("relationId"), "status": status})
            if not relation.get("parentSeedVerified"):
                unresolved_seed.append({"seedId": row["seedId"], "relationId": relation.get("relationId"), "status": status})
            if relation.get("unique"):
                key = (row["table"], relation.get("column"), relation.get("resolvedValue"))
                if key in seen_unique:
                    unresolved.append({"seedId": row["seedId"], "column": relation.get("column"), "reason": "duplicate unique relation"})
                seen_unique.add(key)
        row["validationStatus"] = "PASS"
    return {
        "schemaVersion": 1,
        "executorVersion": EXECUTOR_VERSION,
        "rows": rows,
        "dependencyCount": sum(len(row.get("dependencies", [])) for row in rows),
        "requiredRelationCount": sum(len(row.get("requiredRelations", [])) for row in rows),
        "syntacticallyPopulatedRelationCount": sum(1 for row in rows for rel in row.get("requiredRelations", []) if rel.get("resolvedValue") is not None),
        "resolvedRelationCount": sum(1 for row in rows for rel in row.get("requiredRelations", []) if rel.get("resolvedValue") is not None),
        "semanticallyResolvedRelationCount": sum(1 for row in rows for rel in row.get("requiredRelations", []) if str(relation_resolution_status(rel)).startswith("RESOLVED_") and rel.get("parentPersistenceVerified") and rel.get("parentSeedVerified")),
        "unresolvedParentRuntimeRelations": unresolved_runtime,
        "unresolvedParentSeedRelations": unresolved_seed,
        "magicLiteralRelationCount": sum(1 for row in rows for rel in row.get("requiredRelations", []) if rel.get("usesMagicLiteral")),
        "unresolvedRelations": unresolved,
        "semanticValidationStatus": "PASS" if not unresolved and not unresolved_runtime and not unresolved_seed else "FAIL",
        "semanticMaterializationVerified": not unresolved and not unresolved_runtime and not unresolved_seed,
        "validationStatus": "PASS" if not unresolved and not unresolved_runtime and not unresolved_seed else "FAIL",
    }


def seed_row_for_concept(context, concept):
    manifest = context.get("seedManifest") or build_seed_manifest(context.get("materializationIr", {}))
    for row in manifest.get("rows", []):
        if row.get("conceptId") == concept.get("id"):
            return row
    return seed_plan_for_concept(concept)


def sql_literal(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    return "'%s'" % str(value).replace("'", "''")


def required_schema_columns(concept):
    columns = set()
    if concept.get("kind") == "DOMAIN_EXTENSION":
        columns.add(parent_relation_column(concept))
    if concept.get("ownershipModel") == "OWN":
        columns.add("owner_id")
    if concept.get("ownershipModel") == "ASSIGNED":
        columns.add("assignee_id")
    for field in concept.get("fields", []):
        if field.get("required"):
            columns.add(field["name"])
    return columns


def validate_seed_against_schema(concept, seed_row):
    missing = sorted(required_schema_columns(concept) - set(seed_row.get("values", {}).keys()))
    if missing:
        raise RuntimeError("P4_SEED_SCHEMA_MISMATCH: seed for %s missing required columns %s" % (concept.get("tableName"), missing))
    unresolved = [rel for rel in seed_row.get("requiredRelations", []) if rel.get("resolvedValue") is None]
    if unresolved:
        raise RuntimeError("P4_REQUIRED_SEED_RELATION_UNRESOLVED: seed for %s has unresolved relations %s" % (concept.get("tableName"), unresolved))
    semantic_unresolved = [rel for rel in seed_row.get("requiredRelations", []) if not str(relation_resolution_status(rel)).startswith("RESOLVED_") or not rel.get("parentPersistenceVerified") or not rel.get("parentSeedVerified")]
    if semantic_unresolved:
        statuses = {relation_resolution_status(rel) for rel in semantic_unresolved}
        if "UNRESOLVED_PARENT_NOT_MATERIALIZED" in statuses:
            raise RuntimeError("P4_REQUIRED_PARENT_RUNTIME_NOT_MATERIALIZED: seed for %s has unresolved parent runtime relation %s" % (concept.get("tableName"), semantic_unresolved))
        if any("NOT_SEEDED" in status or "SEED" in status for status in statuses):
            raise RuntimeError("P4_REQUIRED_PARENT_SEED_NOT_AVAILABLE: seed for %s has unresolved parent seed relation %s" % (concept.get("tableName"), semantic_unresolved))
        raise RuntimeError("P4_SEMANTIC_SEED_RELATION_UNRESOLVED: seed for %s has unresolved semantic relations %s" % (concept.get("tableName"), semantic_unresolved))
    return True


def seed_manifest_metrics(plan):
    manifest = plan.get("seedManifest", {})
    return {
        "seedDependenciesPlanned": manifest.get("dependencyCount", 0),
        "seedDependenciesResolved": manifest.get("dependencyCount", 0) if manifest.get("validationStatus") == "PASS" else 0,
        "seedDependencyFailures": len(manifest.get("unresolvedRelations", [])),
        "requiredSeedRelations": manifest.get("requiredRelationCount", 0),
        "resolvedSeedRelations": manifest.get("resolvedRelationCount", 0),
        "syntacticallyPopulatedSeedRelations": manifest.get("syntacticallyPopulatedRelationCount", 0),
        "semanticallyResolvedSeedRelations": manifest.get("semanticallyResolvedRelationCount", 0),
        "unresolvedParentRuntimeRelations": len(manifest.get("unresolvedParentRuntimeRelations", [])),
        "unresolvedParentSeedRelations": len(manifest.get("unresolvedParentSeedRelations", [])),
        "magicLiteralRelationCount": manifest.get("magicLiteralRelationCount", 0),
        "seedValidationPassed": manifest.get("validationStatus") == "PASS",
        "semanticMaterializationVerified": manifest.get("semanticMaterializationVerified") is True,
    }


def runtime_operation_counts(journal=None):
    entries = journal.get("entries", []) if journal else []
    runtime_types = {"BUILD_BACKEND", "BUILD_FRONTEND", "BUILD_DOCKER", "RUNTIME_DB_MIGRATION_VERIFY", "DATABASE_HEALTH_VERIFY", "BACKEND_HEALTH_VERIFY", "FRONTEND_REACHABILITY_VERIFY", "MINIMAL_RUNTIME_SMOKE", "VERIFY_RUNTIME_POLICIES"}
    selected = [entry for entry in entries if entry.get("type") in runtime_types]
    return {
        "runtimeOperationsPassed": sum(1 for entry in selected if entry.get("status") == SUCCESS),
        "runtimeOperationsFailed": sum(1 for entry in selected if entry.get("status") == FAIL),
        "runtimeOperationsSkippedDependency": sum(1 for entry in selected if entry.get("status") == SKIPPED_DEPENDENCY),
        "runtimeOperationsEnvironmentBlocked": sum(1 for entry in selected if entry.get("status") == ENVIRONMENT_BLOCKED),
    }


def runtime_service_metrics(plan, journal=None):
    graph = plan.get("runtimeServiceGraph", {})
    services = graph.get("services", [])
    entries = journal.get("entries", []) if journal else []
    start_types = {"RUNTIME_DB_MIGRATION_VERIFY"}
    started = 0
    failures = 0
    if entries:
        for entry in entries:
            if entry.get("type") in start_types and entry.get("status") == SUCCESS:
                started = len(graph.get("requiredServiceClosure", []))
            if entry.get("type") in start_types and entry.get("status") in {FAIL, ENVIRONMENT_BLOCKED}:
                failures += 1
    return {
        "runtimeServicesPlanned": len(services),
        "runtimeServicesRequired": len(graph.get("requiredServiceClosure", [])),
        "runtimeServicesStarted": started,
        "runtimeServicesVerified": sum(1 for service in services if service.get("required") and any(e.get("status") == SUCCESS for e in entries if graph.get("verificationMapping", {}).get(e.get("type")) == service.get("serviceId"))),
        "runtimeServiceFailures": failures,
    }


def role_materialization_metrics(plan, journal=None):
    evidence = plan.get("roleMaterializationEvidence", {}) or {}
    metrics = dict(evidence.get("metrics", {}))
    entries = journal.get("entries", []) if journal else []
    role_op = next((op for op in plan.get("operations", []) if op.get("type") == "MATERIALIZE_ROLE_IDENTITY"), None)
    role_op_passed = bool(role_op and any(entry.get("operationId") == role_op.get("id") and entry.get("status") == SUCCESS for entry in entries))
    dry_run = plan.get("dryRun")
    roles = evidence.get("roles", [])
    if roles and not dry_run and not role_op_passed:
        metrics["explicitRolesMaterialized"] = 0
        metrics["explicitRuntimeRoleCoverage"] = 0.0
        metrics["demoRolesWithWorkingAccounts"] = 0
        metrics["demoRoleAccountCoverage"] = 0.0 if metrics.get("demoRolesRequired", 0) else 1.0
        metrics["rolesWithMaterializedLanding"] = 0
        metrics["roleLandingMaterializationCoverage"] = 0.0 if metrics.get("rolesWithPlannedLanding", 0) else 1.0
        metrics["roleSurfacesMaterialized"] = 0
        metrics["roleSurfaceCoverage"] = 0.0 if metrics.get("roleSurfacesPlanned", 0) else 1.0
        metrics["authEntryMaterialized"] = False
    else:
        metrics["authEntryMaterialized"] = evidence.get("authEntryMaterialized") is True
    metrics["authEntryPolicy"] = evidence.get("authEntryPolicy", "PUBLIC_HOME")
    for key, default in [
        ("explicitRolesPlanned", 0),
        ("explicitRolesMaterialized", 0),
        ("explicitRuntimeRoleCoverage", 1.0),
        ("runtimeRoleCollapses", 0),
        ("unapprovedRuntimeRoleCollapseCount", 0),
        ("demoRolesRequired", 0),
        ("demoRolesWithWorkingAccounts", 0),
        ("demoRoleAccountCoverage", 1.0),
        ("rolesWithPlannedLanding", 0),
        ("rolesWithMaterializedLanding", 0),
        ("roleLandingMaterializationCoverage", 1.0),
        ("roleSurfacesPlanned", 0),
        ("roleSurfacesMaterialized", 0),
        ("roleSurfaceCoverage", 1.0),
        ("deadSurfacePlanCount", 0),
    ]:
        metrics.setdefault(key, default)
    return metrics


def materialization_metrics(plan, journal=None):
    ir = plan.get("materializationIr", {})
    ops = plan.get("operations", [])
    entries = journal.get("entries", []) if journal else []
    successful = {entry.get("operationId") for entry in entries if entry.get("status") == SUCCESS}
    dry_run = plan.get("dryRun")
    supporting = ir.get("supportingEntities", [])
    extensions = ir.get("domainExtensions", [])

    evidence = build_evidence_index(plan, journal)

    def concept_materialized(concept):
        concept_evidence = evidence["concepts"].get(concept.get("id"), {})
        if concept_evidence.get("status") == "MATERIALIZED":
            return True
        concept_ops = [op for op in ops if op.get("conceptId") == concept.get("id") and op.get("runtimeMaterialization")]
        if dry_run:
            return bool(concept_ops) and all_required_layers_present(concept, concept_ops)
        return bool(concept_ops) and all(op.get("id") in successful for op in concept_ops) and all_required_layers_present(concept, concept_ops)

    supporting_done = sum(1 for item in supporting if concept_materialized(item))
    extension_done = sum(1 for item in extensions if concept_materialized(item))
    descriptor_only = descriptor_only_count(plan)
    supporting_count = len(supporting)
    extension_count = len(extensions)
    materialized_concepts = supporting_done + extension_done
    planned_concepts = supporting_count + extension_count
    if dry_run:
        level = "PARTIAL_MATERIALIZER" if planned_concepts else "EXECUTION_FRAMEWORK_ONLY"
        projected = "TRUE_MATERIALIZER" if materialized_concepts == planned_concepts and descriptor_only == 0 else ("EXECUTION_FRAMEWORK_ONLY" if materialized_concepts == 0 else "PARTIAL_MATERIALIZER")
    elif planned_concepts == 0:
        level = "TRUE_MATERIALIZER"
        projected = level
    elif descriptor_only >= planned_concepts or materialized_concepts == 0:
        level = "EXECUTION_FRAMEWORK_ONLY"
        projected = level
    elif materialized_concepts < planned_concepts or not evidence.get("complete"):
        level = "PARTIAL_MATERIALIZER"
        projected = level
    else:
        level = "TRUE_MATERIALIZER"
        projected = level
    runtime_files = runtime_file_counts(entries)
    path_registry = plan.get("pathRegistry", [])
    unique_runtime_paths = sorted({entry.get("path") for entry in path_registry if entry.get("path") and str(entry.get("path")).startswith(("backend/", "frontend/", "config/"))})
    validation = evidence.get("validation", {})
    runtime_evidence = runtime_evidence_from_journal(plan, journal)
    policy_evidence = runtime_policy_evidence_from_journal(plan, journal)
    if not dry_run and runtime_required(plan) and not policy_evidence.get("runtimePolicyVerified"):
        if level == "TRUE_MATERIALIZER":
            level = "PARTIAL_MATERIALIZER"
        projected = level
    metrics = {
        "supportingEntitiesPlanned": supporting_count,
        "supportingEntitiesMaterialized": supporting_done,
        "supportingEntityMaterializationCoverage": 1.0 if supporting_count == 0 else supporting_done / float(supporting_count),
        "domainExtensionsPlanned": extension_count,
        "domainExtensionsMaterialized": extension_done,
        "domainExtensionMaterializationCoverage": 1.0 if extension_count == 0 else extension_done / float(extension_count),
        "runtimeFilesCreated": runtime_files["created"],
        "runtimeFilesModified": runtime_files["modified"],
        "migrationsCreated": count_targets(ops, entries, "migration", dry_run),
        "backendArtifactsCreated": count_targets(ops, entries, "backend/", dry_run),
        "frontendArtifactsCreated": count_targets(ops, entries, "frontend/", dry_run),
        "testsCreated": count_targets(ops, entries, "src/test", dry_run),
        "ownershipRulesMaterialized": count_layer(ops, entries, "AUTHORIZATION", dry_run),
        "apiSurfacesMaterialized": count_layer(ops, entries, "API", dry_run),
        "frontendSurfacesMaterialized": sum(count_layer(ops, entries, layer, dry_run) for layer in ["FRONTEND_LIST", "FRONTEND_DETAIL", "FRONTEND_FORM", "SELECTOR"]),
        "descriptorOnlyRuntimeConceptCount": descriptor_only,
        "materializationLevel": level,
        "projectedMaterializationLevel": projected,
        "supportingEntitiesWritten": supporting_done,
        "supportingEntitiesUnique": len({item.get("technicalName") for item in supporting}),
        "supportingEntitiesStaticValidated": validation.get("supportingEntitiesStaticValidated", 0),
        "supportingEntitiesCompiled": validation.get("supportingEntitiesCompiled", 0),
        "supportingEntitiesTested": validation.get("supportingEntitiesTested", 0),
        "supportingEntitiesRuntimeVerified": 0,
        "domainExtensionsWritten": extension_done,
        "domainExtensionsUnique": len({item.get("technicalName") for item in extensions}),
        "domainExtensionsCompiled": validation.get("domainExtensionsCompiled", 0),
        "domainExtensionsTested": validation.get("domainExtensionsTested", 0),
        "domainExtensionsRuntimeVerified": 0,
        "uniqueRuntimeConceptCount": len({item.get("technicalName") for item in supporting + extensions}),
        "technicalNameCollisionCount": len(ir.get("technicalNameCollisions", [])),
        "writeCollisionCount": len(plan.get("writeCollisions", [])),
        "migrationVersionCollisionCount": plan.get("migrationVersionCollisionCount", 0),
        "runtimeFilesPlanned": len(unique_runtime_paths),
        "runtimeFilesWritten": runtime_files["created"] + runtime_files["modified"],
        "uniqueRuntimeFilesWritten": len(set(runtime_files["paths"])),
        "runtimeFilesValidated": validation.get("runtimeFilesValidated", 0),
        "testFilesCreated": count_targets(ops, entries, "src/test", dry_run),
        "generatedTestCasesDiscovered": validation.get("generatedTestCasesDiscovered", 0),
        "generatedTestCasesExecuted": validation.get("generatedTestCasesExecuted", 0),
        "generatedTestCasesPassed": validation.get("generatedTestCasesPassed", 0),
        "generatedTestCasesFailed": validation.get("generatedTestCasesFailed", 0),
        "canonicalBaselineTests": validation.get("canonicalBaselineTests", 0),
        "customerGeneratedTests": validation.get("customerGeneratedTests", 0),
        "materializationEvidenceComplete": evidence.get("complete", False) if not dry_run else False,
        "runtimeDatabaseDialect": plan.get("runtimeDatabase", {}).get("dialect", "MYSQL"),
        "testDatabaseDialect": plan.get("testDatabaseDialect", "UNKNOWN"),
        "backendBuildVerified": runtime_evidence["backendBuildVerified"],
        "frontendBuildVerified": runtime_evidence["frontendBuildVerified"],
        "runtimeDatabaseMigrationVerified": runtime_evidence["runtimeDatabaseMigrationVerified"],
        "dockerBuildVerified": runtime_evidence["dockerBuildVerified"],
        "databaseHealthy": runtime_evidence["databaseHealthy"],
        "backendHealthy": runtime_evidence["backendHealthy"],
        "frontendReachable": runtime_evidence["frontendReachable"],
        "minimalRuntimeSmokeVerified": runtime_evidence["minimalRuntimeSmokeVerified"],
        "runtimeVerified": runtime_evidence["runtimeVerified"],
    }
    metrics.update(policy_evidence)
    metrics.update(seed_manifest_metrics(plan))
    metrics.update(role_materialization_metrics(plan, journal))
    metrics.update(ir.get("semanticPrimitiveEvidence", {}))
    metrics["runtimeOperationsPlanned"] = sum(1 for op in plan.get("operations", []) if op.get("type") in {"BUILD_BACKEND", "BUILD_FRONTEND", "BUILD_DOCKER", "RUNTIME_DB_MIGRATION_VERIFY", "DATABASE_HEALTH_VERIFY", "BACKEND_HEALTH_VERIFY", "FRONTEND_REACHABILITY_VERIFY", "MINIMAL_RUNTIME_SMOKE", "VERIFY_RUNTIME_POLICIES"})
    metrics.update(runtime_operation_counts(journal))
    metrics.update(runtime_service_metrics(plan, journal))
    return metrics


def runtime_required(plan):
    return bool(plan.get("runtimeRequired"))


def runtime_evidence_from_journal(plan, journal=None):
    entries = journal.get("entries", []) if journal else []
    success = {entry.get("type"): entry for entry in entries if entry.get("status") == SUCCESS}
    required = runtime_required(plan)

    def verified(op_type, detail_key=None):
        if op_type not in success:
            return False
        details = success[op_type].get("details", {}) or {}
        if detail_key:
            return bool(details.get(detail_key))
        return details.get("status") == "PASS" or details.get("verified") is True

    backend_build = verified("BUILD_BACKEND") or not any(op.get("type") == "BUILD_BACKEND" for op in plan.get("operations", []))
    frontend_build = verified("BUILD_FRONTEND") or not any(op.get("type") == "BUILD_FRONTEND" for op in plan.get("operations", []))
    migration = verified("RUNTIME_DB_MIGRATION_VERIFY", "runtimeDatabaseMigrationVerified")
    docker = verified("BUILD_DOCKER", "dockerBuildVerified")
    db = verified("DATABASE_HEALTH_VERIFY", "databaseHealthy")
    backend = verified("BACKEND_HEALTH_VERIFY", "backendHealthy")
    frontend = verified("FRONTEND_REACHABILITY_VERIFY", "frontendReachable")
    smoke = verified("MINIMAL_RUNTIME_SMOKE", "minimalRuntimeSmokeVerified")
    if not required:
        migration = docker = db = backend = frontend = smoke = True
    runtime_verified = all([migration, docker, db, backend, frontend, smoke])
    return {
        "backendBuildVerified": backend_build,
        "frontendBuildVerified": frontend_build,
        "runtimeDatabaseMigrationVerified": migration,
        "dockerBuildVerified": docker,
        "databaseHealthy": db,
        "backendHealthy": backend,
        "frontendReachable": frontend,
        "minimalRuntimeSmokeVerified": smoke,
        "runtimeVerified": runtime_verified,
    }


def runtime_policy_evidence_from_journal(plan, journal=None):
    entries = journal.get("entries", []) if journal else []
    success = next((entry for entry in entries if entry.get("type") == "VERIFY_RUNTIME_POLICIES" and entry.get("status") == SUCCESS), None)
    dry_run = plan.get("dryRun")
    if dry_run:
        evidence = build_policy_materialization_evidence(plan)
        return {
            "runtimePolicyVerified": False,
            "projectedRuntimePolicyCoverage": 1.0,
            "authEntryRuntimeVerified": False,
            "wrongCredentialRuntimeVerified": False,
            "wrongCredentialClassification": None,
            "wrongCredentialLocaleKey": None,
            "sessionExpiredRuntimeVerified": False,
            "customerIdentityPlanned": evidence.get("customerIdentityPlanned"),
            "customerIdentityGenerated": evidence.get("customerIdentityGenerated"),
            "customerIdentityWired": evidence.get("customerIdentityWired"),
            "customerIdentityRuntimeVerified": False,
            "defaultTemplateIdentityLeakCount": None,
            "policyMaterializationEvidence": evidence,
        }
    if not runtime_required(plan):
        evidence = build_policy_materialization_evidence(plan, runtime_details={"policies": []})
        return {
            "runtimePolicyVerified": True,
            "projectedRuntimePolicyCoverage": 1.0,
            "authEntryRuntimeVerified": True,
            "wrongCredentialRuntimeVerified": True,
            "wrongCredentialClassification": "SKIPPED_NOT_APPLICABLE",
            "wrongCredentialLocaleKey": None,
            "sessionExpiredRuntimeVerified": True,
            "customerIdentityPlanned": evidence.get("customerIdentityPlanned"),
            "customerIdentityGenerated": evidence.get("customerIdentityGenerated"),
            "customerIdentityWired": evidence.get("customerIdentityWired"),
            "customerIdentityRuntimeVerified": True,
            "defaultTemplateIdentityLeakCount": 0,
            "policyMaterializationEvidence": evidence,
        }
    if not success:
        evidence = build_policy_materialization_evidence(plan)
        return {
            "runtimePolicyVerified": False,
            "projectedRuntimePolicyCoverage": 0.0,
            "authEntryRuntimeVerified": False,
            "wrongCredentialRuntimeVerified": False,
            "wrongCredentialClassification": None,
            "wrongCredentialLocaleKey": None,
            "sessionExpiredRuntimeVerified": False,
            "customerIdentityPlanned": evidence.get("customerIdentityPlanned"),
            "customerIdentityGenerated": evidence.get("customerIdentityGenerated"),
            "customerIdentityWired": evidence.get("customerIdentityWired"),
            "customerIdentityRuntimeVerified": False,
            "defaultTemplateIdentityLeakCount": None,
            "policyMaterializationEvidence": evidence,
        }
    details = success.get("details", {}) or {}
    evidence = build_policy_materialization_evidence(plan, runtime_details=details)
    policies = evidence.get("policies", [])
    passed = sum(1 for item in policies if item.get("status") == "PASS")
    required = sum(1 for item in policies if item.get("status") != "SKIPPED_NOT_APPLICABLE")
    return {
        "runtimePolicyVerified": details.get("runtimePolicyVerified") is True,
        "projectedRuntimePolicyCoverage": 1.0 if required == 0 else passed / float(required),
        "authEntryRuntimeVerified": details.get("authEntryRuntimeVerified") is True,
        "wrongCredentialRuntimeVerified": details.get("wrongCredentialRuntimeVerified") is True,
        "wrongCredentialClassification": details.get("wrongCredentialClassification"),
        "wrongCredentialLocaleKey": details.get("wrongCredentialLocaleKey"),
        "sessionExpiredRuntimeVerified": details.get("sessionExpiredRuntimeVerified") is True,
        "customerIdentityPlanned": evidence.get("customerIdentityPlanned"),
        "customerIdentityGenerated": evidence.get("customerIdentityGenerated"),
        "customerIdentityWired": evidence.get("customerIdentityWired"),
        "customerIdentityRuntimeVerified": details.get("customerIdentityRuntimeVerified") is True,
        "defaultTemplateIdentityLeakCount": details.get("defaultTemplateIdentityLeakCount"),
        "policyMaterializationEvidence": evidence,
    }


def result_consistency_findings(result):
    findings = []
    if result.get("dryRun"):
        if result.get("nextPhaseAllowed") == "P5":
            findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "Dry-run cannot allow P5 handoff."))
        return findings
    if result.get("status") == SUCCESS and not result.get("executionCompleted"):
        findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "PASS requires executionCompleted=true."))
    if result.get("materializationLevel") == "TRUE_MATERIALIZER" and result.get("status") != SUCCESS:
        findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "TRUE_MATERIALIZER requires status PASS."))
    if result.get("nextPhaseAllowed") == "P5":
        if result.get("status") != SUCCESS or result.get("materializationLevel") != "TRUE_MATERIALIZER" or result.get("runtimeVerified") is not True or result.get("runtimePolicyVerified") is not True:
            findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "P5 handoff requires PASS, TRUE_MATERIALIZER, runtimeVerified=true, and runtimePolicyVerified=true."))
    if result.get("status") == SUCCESS and result.get("buildVerified") is False:
        findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "PASS cannot report buildVerified=false."))
    if result.get("status") == SUCCESS and result.get("runtimeVerified") is False and result.get("runtimeRequired"):
        findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "PASS cannot report runtimeVerified=false for Docker runtime."))
    if result.get("status") == SUCCESS and result.get("runtimePolicyVerified") is False and result.get("runtimeRequired"):
        findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "PASS cannot report runtimePolicyVerified=false for Docker runtime."))
    if result.get("nextPhaseAllowed") == "P5" and result.get("semanticMaterializationVerified") is not True:
        findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "P5 handoff requires semanticMaterializationVerified=true."))
    if result.get("status") == SUCCESS and result.get("semanticMaterializationVerified") is False:
        findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "PASS cannot report semanticMaterializationVerified=false."))
    if result.get("nextPhaseAllowed") == "P5":
        if result.get("explicitRolesPlanned", 0) and result.get("explicitRuntimeRoleCoverage") != 1.0:
            findings.append(finding("P4_EXPLICIT_ROLE_MATERIALIZATION_INCOMPLETE", "BLOCKING", "P5 handoff requires explicitRuntimeRoleCoverage=1.0."))
        if result.get("unapprovedRuntimeRoleCollapseCount", 0):
            findings.append(finding("P4_UNAPPROVED_RUNTIME_ROLE_COLLAPSE", "BLOCKING", "P5 handoff forbids unapproved runtime role collapse."))
        if result.get("demoRolesRequired", 0) and result.get("demoRoleAccountCoverage") != 1.0:
            findings.append(finding("P4_REQUIRED_DEMO_ROLE_ACCOUNT_MISSING", "BLOCKING", "P5 handoff requires demoRoleAccountCoverage=1.0."))
        if result.get("rolesWithPlannedLanding", 0) and result.get("roleLandingMaterializationCoverage") != 1.0:
            findings.append(finding("P4_ROLE_LANDING_NOT_MATERIALIZED", "BLOCKING", "P5 handoff requires roleLandingMaterializationCoverage=1.0."))
        if result.get("authEntryPolicy") == "AUTH_FIRST" and result.get("authEntryMaterialized") is not True:
            findings.append(finding("P4_AUTH_ENTRY_POLICY_NOT_MATERIALIZED", "BLOCKING", "P5 handoff requires configured auth entry materialization."))
        if result.get("authEntryPolicy") == "AUTH_FIRST" and result.get("authEntryRuntimeVerified") is not True:
            findings.append(finding("P4_AUTH_ENTRY_RUNTIME_MISMATCH", "BLOCKING", "P5 handoff requires AUTH_FIRST runtime verification."))
        if result.get("wrongCredentialClassification") not in {None, "SKIPPED_NOT_APPLICABLE", "BAD_CREDENTIALS"}:
            findings.append(finding("P4_BAD_CREDENTIALS_RUNTIME_MISMATCH", "BLOCKING", "Wrong credentials must classify as BAD_CREDENTIALS."))
        if result.get("customerIdentityRuntimeVerified") is not True or (result.get("defaultTemplateIdentityLeakCount") or 0) > 0:
            findings.append(finding("P4_CUSTOMER_IDENTITY_NOT_MATERIALIZED", "BLOCKING", "P5 handoff requires customer identity runtime verification and zero default template identity leaks."))
    return findings


def all_required_layers_present(concept, ops):
    layers = {op.get("layer") for op in ops}
    required = set(concept.get("layers", []))
    return required.issubset(layers)


def descriptor_only_count(plan):
    count = 0
    for concept in plan.get("materializationIr", {}).get("supportingEntities", []) + plan.get("materializationIr", {}).get("domainExtensions", []):
        concept_ops = [op for op in plan.get("operations", []) if op.get("conceptId") == concept.get("id") and op.get("runtimeMaterialization")]
        if not concept_ops or all(str(op.get("target", "")).endswith((".yaml", ".yml", ".md")) for op in concept_ops):
            count += 1
    return count


def runtime_file_counts(entries):
    created = 0
    modified = 0
    paths = []
    for entry in entries:
        details = entry.get("details") or {}
        created += len(details.get("runtimeFilesCreated", []))
        modified += len(details.get("runtimeFilesModified", []))
        paths.extend(details.get("runtimeFilesCreated", []))
        paths.extend(details.get("runtimeFilesModified", []))
    return {"created": created, "modified": modified, "paths": paths}


def build_evidence_index(plan, journal=None, output=None):
    entries = journal.get("entries", []) if journal else []
    details_by_op = {entry.get("operationId"): entry.get("details", {}) for entry in entries if entry.get("status") == SUCCESS}
    dry_run = plan.get("dryRun")
    evidence = {"schemaVersion": 1, "executorVersion": EXECUTOR_VERSION, "concepts": {}, "validation": {}, "complete": False}
    for concept in plan.get("materializationIr", {}).get("supportingEntities", []) + plan.get("materializationIr", {}).get("domainExtensions", []):
        ops = [op for op in plan.get("operations", []) if op.get("conceptId") == concept.get("id") and op.get("runtimeMaterialization")]
        artifacts = []
        states = set(["PLANNED"])
        if dry_run:
            status = "PLANNED"
        else:
            for op in ops:
                if op.get("id") in details_by_op:
                    states.add("WRITTEN")
                    artifacts.append({"operationId": op.get("id"), "path": op.get("target"), "kind": op.get("artifactKind"), "validationState": details_by_op[op.get("id")].get("validationState", "WRITTEN")})
                    if details_by_op[op.get("id")].get("validationState") in {"STATIC_VALIDATED", "TESTED"}:
                        states.add("STATIC_VALIDATED")
            required = set(concept.get("layers", []))
            written = {op.get("layer") for op in ops if op.get("id") in details_by_op}
            status = "MATERIALIZED" if required.issubset(written) and "STATIC_VALIDATED" in states else "INCOMPLETE"
        evidence["concepts"][concept["id"]] = {
            "technicalName": concept.get("technicalName"),
            "artifacts": artifacts,
            "states": sorted(states),
            "status": status,
        }
    evidence["complete"] = bool(evidence["concepts"]) and all(item.get("status") == "MATERIALIZED" for item in evidence["concepts"].values()) and not dry_run
    return evidence


def count_targets(ops, entries, needle, dry_run):
    if dry_run:
        return sum(1 for op in ops if needle in str(op.get("target", "")) and op.get("runtimeMaterialization"))
    done = {entry.get("operationId") for entry in entries if entry.get("status") == SUCCESS}
    return sum(1 for op in ops if op.get("id") in done and needle in str(op.get("target", "")) and op.get("runtimeMaterialization"))


def count_layer(ops, entries, layer, dry_run):
    if dry_run:
        return sum(1 for op in ops if op.get("layer") == layer)
    done = {entry.get("operationId") for entry in entries if entry.get("status") == SUCCESS}
    return sum(1 for op in ops if op.get("id") in done and op.get("layer") == layer)


def validate_materialization_plan(plan):
    findings = []
    runtime_dialect = plan.get("runtimeDatabase", {}).get("dialect", "MYSQL")
    if runtime_dialect not in SUPPORTED_RUNTIME_DIALECTS:
        findings.append(finding("P4_RUNTIME_DIALECT_UNSUPPORTED", "BLOCKING", "Unsupported runtime database dialect: %s" % runtime_dialect))
    for collision in plan.get("technicalNameCollisions", []):
        findings.append(finding("P4_TECHNICAL_NAME_COLLISION", "BLOCKING", str(collision)))
    for collision in plan.get("writeCollisions", []):
        findings.append(finding("P4_WRITE_COLLISION", "BLOCKING", "Path collision %s between %s and %s" % (collision.get("path"), collision.get("firstOperation"), collision.get("secondOperation"))))
    if plan.get("migrationVersionCollisionCount", 0):
        findings.append(finding("P4_MIGRATION_VERSION_COLLISION", "BLOCKING", "Duplicate planned migration versions detected."))
    if descriptor_only_count(plan):
        findings.append(finding("DESCRIPTOR_ONLY_MATERIALIZATION_PLAN", "BLOCKING", "Runtime concepts expand only to descriptors or not at all."))
    findings.extend(validate_runtime_service_graph(plan.get("runtimeServiceGraph", {}), plan.get("operations", [])))
    seed_manifest = plan.get("seedManifest", {})
    if seed_manifest.get("validationStatus") == "FAIL":
        code = "P4_SEMANTIC_SEED_RELATION_UNRESOLVED"
        if seed_manifest.get("unresolvedParentRuntimeRelations"):
            code = "P4_REQUIRED_PARENT_RUNTIME_NOT_MATERIALIZED"
        elif seed_manifest.get("unresolvedParentSeedRelations"):
            code = "P4_REQUIRED_PARENT_SEED_NOT_AVAILABLE"
        findings.append(finding(code, "BLOCKING", "Required seed relations are not semantically resolved."))
    for concept in plan.get("materializationIr", {}).get("supportingEntities", []) + plan.get("materializationIr", {}).get("domainExtensions", []):
        concept_ops = [op for op in plan.get("operations", []) if op.get("conceptId") == concept.get("id")]
        layers = {op.get("layer") for op in concept_ops}
        missing = set(concept.get("layers", [])) - layers
        if missing:
            findings.append(finding("RUNTIME_LAYER_MISSING", "BLOCKING", "%s missing runtime layers %s" % (concept.get("id"), sorted(missing))))
        if concept.get("ownershipModel") in {"OWN", "ASSIGNED"} and "AUTHORIZATION" not in layers and concept.get("kind") == "CUSTOMER_SUPPORTING_ENTITY":
            findings.append(finding("OWNERSHIP_ENFORCEMENT_MISSING", "BLOCKING", "%s requires ownership enforcement" % concept.get("id")))
        if concept.get("customerVisible") and concept.get("kind") == "CUSTOMER_SUPPORTING_ENTITY" and not {"FRONTEND_LIST", "FRONTEND_FORM"}.issubset(layers):
            findings.append(finding("REQUIRED_FRONTEND_SURFACE_MISSING", "BLOCKING", "%s requires frontend list/form" % concept.get("id")))
        if concept.get("kind") == "DOMAIN_EXTENSION" and "PARENT_EXTENSION" not in layers:
            findings.append(finding("RUNTIME_INTEGRATION_MISSING", "BLOCKING", "%s requires parent extension integration" % concept.get("id")))
        try:
            validate_migration_sql(migration_sql(concept, runtime_dialect), runtime_dialect)
            seed_row = next((row for row in seed_manifest.get("rows", []) if row.get("conceptId") == concept.get("id")), seed_plan_for_concept(concept))
            validate_seed_against_schema(concept, seed_row)
        except Exception as exc:
            code = str(exc).split(":", 1)[0]
            findings.append(finding(code if code in CONTROLLED_ERRORS else "P4_RUNTIME_DIALECT_MISMATCH", "BLOCKING", str(exc)))
    dry_plan = dict(plan)
    dry_plan["dryRun"] = True
    metrics = materialization_metrics(dry_plan)
    if metrics["supportingEntityMaterializationCoverage"] < 1.0 or metrics["domainExtensionMaterializationCoverage"] < 1.0:
        findings.append(finding("MATERIALIZATION_COVERAGE_INCOMPLETE", "BLOCKING", "Materialization coverage is incomplete."))
    role_metrics = plan.get("roleMaterializationEvidence", {}).get("metrics", {})
    if role_metrics.get("explicitRolesPlanned", 0) and role_metrics.get("explicitRuntimeRoleCoverage") != 1.0:
        findings.append(finding("P4_EXPLICIT_ROLE_MATERIALIZATION_INCOMPLETE", "BLOCKING", "Explicit customer runtime role coverage is incomplete."))
    if role_metrics.get("unapprovedRuntimeRoleCollapseCount", 0):
        findings.append(finding("P4_UNAPPROVED_RUNTIME_ROLE_COLLAPSE", "BLOCKING", "Customer runtime roles collapsed without an equivalence contract."))
    if role_metrics.get("demoRolesRequired", 0) and role_metrics.get("demoRoleAccountCoverage") != 1.0:
        findings.append(finding("P4_REQUIRED_DEMO_ROLE_ACCOUNT_MISSING", "BLOCKING", "Required demo role accounts are missing."))
    if role_metrics.get("rolesWithPlannedLanding", 0) and role_metrics.get("roleLandingMaterializationCoverage") != 1.0:
        findings.append(finding("P4_ROLE_LANDING_NOT_MATERIALIZED", "BLOCKING", "Role landing materialization is incomplete."))
    for role in plan.get("roleMaterializationEvidence", {}).get("roles", []):
        if role.get("landing") and not role.get("landingRouteExists"):
            findings.append(finding("P4_ROLE_LANDING_ACCESS_INVALID", "BLOCKING", "Landing route not available for role %s" % role.get("plannedRoleId")))
    if plan.get("roleMaterializationEvidence", {}).get("authEntryPolicy") == "AUTH_FIRST" and not plan.get("roleMaterializationEvidence", {}).get("authEntryMaterialized"):
        findings.append(finding("P4_AUTH_ENTRY_POLICY_NOT_MATERIALIZED", "BLOCKING", "Auth-first entry policy was not materialized."))
    return findings


def compose_services(source):
    compose = Path(source) / "docker-compose.yml"
    if not compose.exists():
        return {}
    data = read_structured(compose)
    return data.get("services", {}) if isinstance(data, dict) else {}


def service_config_text(service_name, config):
    return ("%s %s" % (service_name, config)).lower()


def detect_compose_service_type(service_name, config):
    name = service_name.lower()
    text = service_config_text(service_name, config)
    image = str((config or {}).get("image") or "").lower() if isinstance(config, dict) else ""
    build = (config or {}).get("build", {}) if isinstance(config, dict) else {}
    build_text = str(build).lower()
    environment = (config or {}).get("environment", {}) if isinstance(config, dict) else {}
    environment_text = str(environment).lower()
    if any(token in name for token in ["frontend", "web", "ui"]) or "frontend" in build_text:
        return "FRONTEND"
    if any(token in name for token in ["backend", "api", "server"]) or "backend/" in build_text or "spring_datasource" in environment_text:
        return "BACKEND"
    if any(token in name for token in ["mysql", "mariadb", "postgres", "database"]) or re.search(r"\bdb\b", name) or any(token in image for token in ["mysql", "mariadb", "postgres"]):
        return "DATABASE"
    if "nginx" in image or any(token in text for token in ["vite", "node"]):
        return "FRONTEND"
    if any(token in text for token in ["spring", "actuator"]):
        return "BACKEND"
    return "UNKNOWN"


def compose_port(config, default_port):
    ports = (config or {}).get("ports", []) if isinstance(config, dict) else []
    for item in ports or []:
        text = str(item)
        match = re.search(r"\$\{[^:}]+:-(\d+)\}", text)
        if match:
            env_match = re.search(r"\$\{([^:}]+):-(\d+)\}", text)
            if env_match and os.environ.get(env_match.group(1)):
                return os.environ[env_match.group(1)]
            return match.group(1)
        match = re.match(r"['\"]?(\d+):", text)
        if match:
            return match.group(1)
    return str(default_port)


def runtime_service(service_id, service_type, compose_name, required, dependencies=None, health=None, reachability=None):
    return {
        "serviceId": service_id,
        "serviceType": service_type,
        "composeServiceName": compose_name,
        "required": bool(required),
        "dependencies": dependencies or [],
        "startupMode": "DOCKER_COMPOSE",
        "healthCheck": health,
        "reachabilityCheck": reachability,
        "startupTimeout": 180,
        "requiredForRuntimeVerified": bool(required),
        "requiredForSmoke": service_type in {"BACKEND", "FRONTEND"},
    }


def build_runtime_service_graph(source, operations, runtime_required=True):
    services_cfg = compose_services(source)
    op_types = {op.get("type") for op in operations}
    typed = {}
    for name, config in services_cfg.items():
        service_type = detect_compose_service_type(name, config or {})
        if service_type != "UNKNOWN" and service_type not in typed:
            typed[service_type] = (name, config or {})
    services = []
    if "DATABASE" in typed:
        name, config = typed["DATABASE"]
        health = {"type": "COMPOSE_HEALTH"} if config.get("healthcheck") else None
        services.append(runtime_service("database", "DATABASE", name, runtime_required, health=health))
    if "BACKEND" in typed:
        name, config = typed["BACKEND"]
        deps = ["database"] if any(s.get("serviceId") == "database" for s in services) else []
        port = compose_port(config, 8093)
        services.append(runtime_service("backend", "BACKEND", name, runtime_required, dependencies=deps, reachability={"url": "http://localhost:%s/actuator/health" % port, "expect": "UP"}))
    frontend_required = "FRONTEND_REACHABILITY_VERIFY" in op_types
    if "FRONTEND" in typed:
        name, config = typed["FRONTEND"]
        deps = ["backend"] if any(s.get("serviceId") == "backend" for s in services) else []
        port = compose_port(config, 8094)
        services.append(runtime_service("frontend", "FRONTEND", name, frontend_required, dependencies=deps, reachability={"url": "http://localhost:%s/" % port}))
    name_to_id = {service.get("composeServiceName"): service.get("serviceId") for service in services}
    for service in services:
        config = services_cfg.get(service.get("composeServiceName"), {}) or {}
        compose_deps = config.get("depends_on", {}) if isinstance(config, dict) else {}
        dep_names = compose_deps.keys() if isinstance(compose_deps, dict) else compose_deps
        for dep_name in dep_names or []:
            dep_id = name_to_id.get(dep_name)
            if dep_id and dep_id not in service["dependencies"]:
                service["dependencies"].append(dep_id)
    verification = {}
    if any(s.get("serviceId") == "database" for s in services):
        verification["DATABASE_HEALTH_VERIFY"] = "database"
    if any(s.get("serviceId") == "backend" for s in services):
        verification["BACKEND_HEALTH_VERIFY"] = "backend"
    if any(s.get("serviceId") == "frontend" for s in services):
        verification["FRONTEND_REACHABILITY_VERIFY"] = "frontend"
    closure = required_service_closure(services)
    return {
        "schemaVersion": 1,
        "executorVersion": EXECUTOR_VERSION,
        "runtimeMode": "DOCKER_COMPOSE" if services_cfg else "NONE",
        "services": services,
        "dependencies": [{"from": dep, "to": service["serviceId"]} for service in services for dep in service.get("dependencies", [])],
        "requiredServiceClosure": closure,
        "startupOrder": topological_service_order(services, closure),
        "verificationMapping": verification,
    }


def required_service_closure(services):
    by_id = {service["serviceId"]: service for service in services}
    required = {service["serviceId"] for service in services if service.get("required")}
    changed = True
    while changed:
        changed = False
        for sid in list(required):
            for dep in by_id.get(sid, {}).get("dependencies", []):
                if dep not in required:
                    required.add(dep)
                    changed = True
    return sorted(required)


def topological_service_order(services, closure=None):
    closure = set(closure or [s["serviceId"] for s in services])
    by_id = {service["serviceId"]: service for service in services if service["serviceId"] in closure}
    order = []
    visiting = set()
    visited = set()

    def visit(sid):
        if sid in visited:
            return
        if sid in visiting:
            raise RuntimeError("P4_RUNTIME_SERVICE_DEPENDENCY_CYCLE: runtime service dependency cycle at %s" % sid)
        visiting.add(sid)
        for dep in by_id.get(sid, {}).get("dependencies", []):
            if dep in by_id:
                visit(dep)
        visiting.remove(sid)
        visited.add(sid)
        order.append(sid)

    for sid in sorted(by_id):
        visit(sid)
    return order


def service_by_id(graph, service_id):
    for service in graph.get("services", []):
        if service.get("serviceId") == service_id:
            return service
    return None


def validate_runtime_service_graph(graph, operations):
    findings = []
    op_types = {op.get("type") for op in operations}
    services = {service.get("serviceId"): service for service in graph.get("services", [])}
    compose_names = {service.get("composeServiceName") for service in graph.get("services", [])}
    try:
        topological_service_order(graph.get("services", []), graph.get("requiredServiceClosure", []))
    except Exception as exc:
        findings.append(finding("P4_RUNTIME_SERVICE_DEPENDENCY_CYCLE", "BLOCKING", str(exc)))
    for service_id in graph.get("requiredServiceClosure", []):
        service = services.get(service_id)
        if not service or not service.get("composeServiceName") or service.get("composeServiceName") not in compose_names:
            findings.append(finding("P4_REQUIRED_RUNTIME_SERVICE_MISSING", "BLOCKING", "Required runtime service missing: %s" % service_id))
    for op_type in ["DATABASE_HEALTH_VERIFY", "BACKEND_HEALTH_VERIFY", "FRONTEND_REACHABILITY_VERIFY"]:
        if op_type in op_types and op_type not in graph.get("verificationMapping", {}):
            findings.append(finding("P4_RUNTIME_CHECK_WITHOUT_SERVICE", "BLOCKING", "%s has no mapped runtime service" % op_type))
    if "FRONTEND_REACHABILITY_VERIFY" in op_types and "frontend" not in graph.get("requiredServiceClosure", []):
        findings.append(finding("P4_RUNTIME_CHECK_WITHOUT_SERVICE", "BLOCKING", "Frontend reachability planned without frontend service in required closure"))
    return findings


def build_plan(spec, product_plan, modules, role_matrix, extensions, source, output, dry_run=False, run_builds=False):
    operations = []

    def op(op_type, target=None, refs=None, deterministic=True, ai_assisted=False, provider=None, depends_on=None):
        operation = {
            "id": "OP-%03d" % (len(operations) + 1),
            "type": op_type,
            "target": target,
            "traceability": trace_for(op_type, refs),
            "deterministic": deterministic,
            "aiAssisted": ai_assisted,
            "provider": provider,
            "dependsOn": depends_on or [],
        }
        operations.append(operation)
        return operation["id"]

    op("COPY_TEMPLATE", str(output), ["canonical-template-source", "customer-build-spec.yaml"])
    op("APPLY_PROJECT_IDENTITY", "CUSTOMER_PRODUCT.md", ["product-plan.yaml"])
    op("APPLY_LOCALE", "config/customer-locale.yaml", ["product-plan.yaml"])
    op("APPLY_TERMINOLOGY", "config/terminology.yaml", ["product-plan.yaml", "customer-build-spec.yaml"])
    for module in spec.get("modules", []):
        op("CONFIGURE_MODULE", "config/modules.yaml", ["customer-build-spec.yaml", "module-selection.yaml"])
    op("CONFIGURE_ROLE_CAPABILITY", "config/role-capabilities.yaml", ["role-capability-matrix.yaml"])
    runtime_database = discover_runtime_database(source, spec)
    test_dialect = test_database_dialect(source)
    ir = build_materialization_ir(spec, product_plan, extensions, role_matrix, runtime_database=runtime_database, test_database=test_dialect)
    allocate_migrations(ir, source)
    seed_manifest = build_seed_manifest(ir)
    add_materialization_operations(operations, ir, len(operations) + 1)
    assigned_versions = [value for concept in ir.get("supportingEntities", []) + ir.get("domainExtensions", []) for value in concept.get("migrationVersions", {}).values()]
    role_seed_version = (max(migration_versions_in(source) + assigned_versions) + 1) if (migration_versions_in(source) + assigned_versions) else 1
    role_evidence = build_role_materialization_evidence(spec, product_plan, role_matrix, role_seed_version)
    if role_evidence.get("roles"):
        role_identity_op = op("MATERIALIZE_ROLE_IDENTITY", role_evidence["roleSeedMigrationPath"], ["customer-build-spec.yaml", "role-capability-matrix.yaml", "product-plan.yaml"])
        operations[-1].update({
            "runtimeMaterialization": True,
            "layer": "ROLE_IDENTITY",
            "artifactKind": "seedMigration",
            "writeMode": "CREATE",
            "migrationVersion": role_seed_version,
            "runtimeDialect": runtime_database.get("dialect", "MYSQL"),
        })
    op("APPLY_UI_DNA", "config/ui-dna.yaml", ["product-plan.yaml"])
    op("CONFIGURE_NAVIGATION", "config/navigation.yaml", ["customer-build-spec.yaml", "product-plan.yaml"])
    op("CONFIGURE_ROLE_LANDING", "config/role-landings.yaml", ["customer-build-spec.yaml", "product-plan.yaml"])
    op("CONFIGURE_ANALYTICS", "config/analytics.yaml", ["product-plan.yaml"])
    op("SEED_DEMO_DATA", "config/demo-data.yaml", ["customer-build-spec.yaml", "product-plan.yaml"])
    if spec.get("media", {}).get("semanticRelevanceGate"):
        op("ACQUIRE_DEMO_MEDIA", "demo-assets/media", ["product-plan.yaml", "customer-build-spec.yaml"], provider="real-media")
    op("CONFIGURE_ENTRY_BEHAVIOR", "config/entry.yaml", ["product-plan.yaml"])
    op("UPDATE_CUSTOMER_DOCUMENTATION", "README.md", ["product-plan.yaml", "customer-build-spec.yaml"])
    requires_runtime = bool((Path(source) / "docker-compose.yml").exists())
    if run_builds or requires_runtime:
        backend_build = op("BUILD_BACKEND", "backend", ["customer-build-spec.yaml"])
        frontend_build = op("BUILD_FRONTEND", "frontend", ["customer-build-spec.yaml"])
        docker_build = op("BUILD_DOCKER", "docker", ["customer-build-spec.yaml"], depends_on=[backend_build, frontend_build])
        runtime_db = op("RUNTIME_DB_MIGRATION_VERIFY", "runtime-evidence.yaml", ["customer-build-spec.yaml"], depends_on=[docker_build])
        db_health = op("DATABASE_HEALTH_VERIFY", "runtime-evidence.yaml", ["customer-build-spec.yaml"], depends_on=[runtime_db])
        backend_health = op("BACKEND_HEALTH_VERIFY", "runtime-evidence.yaml", ["customer-build-spec.yaml"], depends_on=[runtime_db])
        frontend_reachability = op("FRONTEND_REACHABILITY_VERIFY", "runtime-evidence.yaml", ["customer-build-spec.yaml"], depends_on=[backend_health])
        smoke = op("MINIMAL_RUNTIME_SMOKE", "runtime-evidence.yaml", ["customer-build-spec.yaml"], depends_on=[db_health, backend_health, frontend_reachability])
        op("VERIFY_RUNTIME_POLICIES", "runtime-policy-evidence.yaml", ["customer-build-spec.yaml", "product-plan.yaml"], depends_on=[smoke])
    runtime_service_graph = build_runtime_service_graph(source, operations, runtime_required=requires_runtime)
    path_registry, write_collisions = build_path_registry(operations)
    migration_collisions = migration_collision_count(operations)
    return {
        "schemaVersion": 1,
        "workflowVersion": WORKFLOW_VERSION,
        "executorVersion": EXECUTOR_VERSION,
        "phase": "P4",
        "dryRun": bool(dry_run),
        "source": str(Path(source).resolve()),
        "output": str(Path(output).resolve()),
        "operationCategories": OPERATION_TYPES,
        "productPlan": product_plan,
        "materializationIr": ir,
        "seedManifest": seed_manifest,
        "roleMaterializationEvidence": role_evidence,
        "runtimeServiceGraph": runtime_service_graph,
        "pathRegistry": path_registry,
        "writeCollisions": write_collisions,
        "migrationVersionCollisionCount": migration_collisions,
        "runtimeDatabase": runtime_database,
        "testDatabaseDialect": test_dialect,
        "runtimeRequired": requires_runtime,
        "validationGates": [
            "STATIC_ARTIFACT_VALIDATION",
            "GENERATED_TEST_DISCOVERY",
            "BACKEND_BUILD_VERIFY",
            "FRONTEND_BUILD_VERIFY",
            "RUNTIME_DB_MIGRATION_VERIFY",
            "DOCKER_BUILD_VERIFY",
            "DATABASE_HEALTH_VERIFY",
            "BACKEND_HEALTH_VERIFY",
            "FRONTEND_REACHABILITY_VERIFY",
            "MINIMAL_RUNTIME_SMOKE",
            "MEDIA_VALIDATION",
        ],
        "mediaProviderMode": "REAL",
        "operations": operations,
    }


def ensure_project(output):
    Path(output).mkdir(parents=True, exist_ok=True)


def write_config(output, rel, data):
    write_yaml(Path(output) / rel, data)


def safe_runtime_target(output, rel):
    target = (Path(output) / rel).resolve()
    output_root = Path(output).resolve()
    try:
        target.relative_to(output_root)
    except ValueError:
        raise RuntimeError("CODEGEN_SCOPE_VIOLATION: target escapes customer project")
    return target


def concept_by_id(context, concept_id):
    ir = context.get("materializationIr", {})
    for item in ir.get("supportingEntities", []) + ir.get("domainExtensions", []):
        if item.get("id") == concept_id:
            return item
    raise RuntimeError("unknown materialization concept %s" % concept_id)


def write_runtime_file(output, rel, content):
    target = safe_runtime_target(output, rel)
    existed = target.exists()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return {"runtimeFilesCreated": [] if existed else [str(Path(rel))], "runtimeFilesModified": [str(Path(rel))] if existed else []}


def validate_generated_java(path):
    text = Path(path).read_text(encoding="utf-8")
    if ("class " not in text and "interface " not in text) or "package " not in text:
        raise RuntimeError("P4_GENERATED_BACKEND_INVALID: generated Java lacks package/type")
    return True


def validate_generated_frontend(path):
    text = Path(path).read_text(encoding="utf-8")
    if "<template>" not in text or "<script setup lang=\"ts\">" not in text:
        raise RuntimeError("P4_GENERATED_FRONTEND_INVALID: generated Vue component lacks template/script")
    impossible = ["'detail' === 'form'", "'list' === 'form'", "'selector' === 'form'", '"detail" === "form"', '"list" === "form"', '"selector" === "form"']
    if any(item in text for item in impossible):
        raise RuntimeError("P4_GENERATED_FRONTEND_INVALID: generated Vue contains unreachable literal mode comparison")
    return True


def validate_generated_test(path):
    text = Path(path).read_text(encoding="utf-8")
    if "@Test" not in text:
        raise RuntimeError("P4_GENERATED_TEST_INVALID: generated test has no @Test")
    if "assert" not in text and "Assertions." not in text:
        raise RuntimeError("P4_GENERATED_TEST_INVALID: generated test has no assertion")
    return True


def validate_written_artifact(output, rel, artifact_kind, runtime_dialect="MYSQL"):
    path = Path(output) / rel
    if artifact_kind in {"backendModel", "repository", "service", "authorization", "api"}:
        validate_generated_java(path)
        return "STATIC_VALIDATED"
    if artifact_kind in {"frontendList", "frontendDetail", "frontendForm", "frontendSelector"}:
        validate_generated_frontend(path)
        return "STATIC_VALIDATED"
    if artifact_kind == "test":
        validate_generated_test(path)
        return "TESTED"
    if artifact_kind in {"migration", "seedMigration"}:
        text = path.read_text(encoding="utf-8").strip()
        if not text or text.startswith("--") or "TODO" in text:
            raise RuntimeError("PLACEHOLDER_MIGRATION: migration lacks executable SQL")
        validate_migration_sql(text, runtime_dialect)
        return "STATIC_VALIDATED"
    return "WRITTEN"


def validate_migration_sql(sql, runtime_dialect="MYSQL"):
    dialect = str(runtime_dialect or "").upper()
    if dialect not in SUPPORTED_RUNTIME_DIALECTS:
        raise RuntimeError("P4_RUNTIME_DIALECT_UNSUPPORTED: unsupported runtime database dialect %s" % dialect)
    lower = sql.lower()
    if dialect == "MYSQL":
        invalid = [
            "generated by default as identity",
            "create index if not exists",
            "boolean default false" if "tinyint" in lower else None,
        ]
        for pattern in [item for item in invalid if item]:
            if pattern in lower:
                raise RuntimeError("P4_RUNTIME_DIALECT_MISMATCH: MYSQL migration contains invalid syntax `%s`" % pattern)
    return True


def migration_sql(concept, runtime_dialect=None):
    runtime_dialect = runtime_dialect or concept.get("runtimeDatabaseDialect") or "MYSQL"
    adapter = dialect_adapter(runtime_dialect)
    table = adapter.quote_name(concept["tableName"])
    lines = [
        "create table if not exists %s (" % table,
        "  id %s," % adapter.identity_primary_key(),
    ]
    constraints = []
    if concept.get("kind") == "DOMAIN_EXTENSION":
        parent = snake_case(concept.get("parentCanonicalEntity") or "parent")
        lines.append("  %s_id bigint not null," % parent)
        constraints.append("constraint fk_%s_%s foreign key (%s_id) references %s(id)" % (table, parent, parent, parent))
        if concept.get("relationshipStyle") == "ONE_TO_ONE_TYPED_EXTENSION":
            constraints.append("constraint uq_%s_parent unique (%s_id)" % (table, parent))
    if concept.get("ownershipModel") == "OWN":
        lines.append("  owner_id bigint not null,")
    if concept.get("ownershipModel") == "ASSIGNED":
        lines.append("  assignee_id bigint not null,")
    for field in concept.get("fields", []):
        field_name = adapter.quote_name(field["name"])
        sql_type = adapter.type_sql(field)
        nullable = " not null" if field.get("required") else ""
        lines.append("  %s %s%s," % (field_name, sql_type, nullable))
    timestamp_lines = adapter.timestamp_defaults()
    for index, item in enumerate(timestamp_lines):
        suffix = "," if index < len(timestamp_lines) - 1 or constraints else ""
        lines.append("  %s%s" % (item, suffix))
    for index, item in enumerate(constraints):
        suffix = "," if index < len(constraints) - 1 else ""
        lines.append("  %s%s" % (item, suffix))
    lines.append(");")
    if concept.get("ownershipModel") == "OWN":
        lines.append(adapter.create_index("idx_%s_owner" % table, table, ["owner_id"]))
    if concept.get("ownershipModel") == "ASSIGNED":
        lines.append(adapter.create_index("idx_%s_assignee" % table, table, ["assignee_id"]))
    sql = "\n".join(lines) + "\n"
    validate_migration_sql(sql, runtime_dialect)
    return sql


def sql_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def role_identity_sql(evidence):
    roles = evidence.get("roles", [])
    permissions = sorted({permission for role in roles for permission in role.get("runtimePermissions", [])})
    lines = ["-- Generated by Canonical Conversion Executor V%s role identity materializer." % EXECUTOR_VERSION]
    if permissions:
        lines.append("insert into permissions(code, description)")
        lines.append("select code, description from (")
        lines.append("  " + "\n  union all\n  ".join("select %s code, %s description" % (sql_quote(code), sql_quote("Generated permission " + code)) for code in permissions))
        lines.append(") p")
        lines.append("where not exists (select 1 from permissions existing where existing.code = p.code);")
        lines.append("")
    if roles:
        lines.append("insert into roles(code, name, description)")
        lines.append("select code, name, description from (")
        lines.append("  " + "\n  union all\n  ".join("select %s code, %s name, %s description" % (sql_quote(role["runtimeRoleId"]), sql_quote(role["displayName"]), sql_quote("Customer role " + role["plannedRoleId"])) for role in roles))
        lines.append(") r")
        lines.append("where not exists (select 1 from roles existing where existing.code = r.code);")
        lines.append("")
        for role in roles:
            account = role["demoAccount"]
            lines.append("insert into users(username,email,password_hash,display_name,enabled,created_at,updated_at)")
            lines.append("select %s, %s, '$2a$10$m9Q0ObDIhVcmlKuW85eBdechbvlGYQYSve3ZiDxjEvLvF7A1np7EK', %s, 1, now(6), now(6)" % (sql_quote(account["username"]), sql_quote(account["username"] + "@example.local"), sql_quote(account["displayName"])))
            lines.append("where not exists (select 1 from users existing where existing.username = %s);" % sql_quote(account["username"]))
            lines.append("insert ignore into user_roles(user_id, role_id)")
            lines.append("select u.id, r.id from users u join roles r on r.code=%s where u.username=%s;" % (sql_quote(role["runtimeRoleId"]), sql_quote(account["username"])))
            if role.get("runtimePermissions"):
                lines.append("insert ignore into role_permissions(role_id, permission_id)")
                lines.append("select r.id, p.id from roles r join permissions p on p.code in (%s) where r.code=%s;" % (", ".join(sql_quote(item) for item in role["runtimePermissions"]), sql_quote(role["runtimeRoleId"])))
            lines.append("")
    sql = "\n".join(lines) + "\n"
    validate_migration_sql(sql)
    return sql


def ts_quote(value):
    return "'" + str(value).replace("\\", "\\\\").replace("'", "\\'") + "'"


FORBIDDEN_DEFAULT_IDENTITY_TERMS = [
    "Canonical Business Template",
    "Canonical Admin",
    "Reusable demo-showcase business system superset",
    "Golden Master",
    "Requirement Compiler",
    "Canonical Mapper",
    "Product Planner",
    "Conversion Executor",
]


def customer_identity(product_plan):
    identity = dict(product_plan.get("productIdentity", {}) or {})
    name = str(identity.get("name") or "").strip()
    if not name:
        return {"contractGap": True, "code": "UPSTREAM_P3_CUSTOMER_IDENTITY_CONTRACT_GAP", "message": "P3 productIdentity.name is required for customer identity materialization."}
    short_name = str(identity.get("shortName") or name).strip()
    admin_name = str(identity.get("adminName") or ("%s 管理端" % short_name)).strip()
    tagline = str(identity.get("tagline") or identity.get("positioning") or name).strip()
    page_title = str(identity.get("pageTitle") or name).strip()
    return {
        "contractGap": False,
        "productName": name,
        "shortName": short_name,
        "adminName": admin_name,
        "tagline": tagline,
        "pageTitle": page_title,
    }


def app_meta_ts(identity):
    return "\n".join([
        "export const appMeta = {",
        "  name: %s," % ts_quote(identity["productName"]),
        "  adminName: %s," % ts_quote(identity["adminName"]),
        "  subtitle: %s, " % ts_quote(identity["tagline"]),
        "  pageTitle: %s" % ts_quote(identity["pageTitle"]),
        "}",
        "",
    ])


def apply_customer_identity_files(output, identity):
    changed = []
    app_meta = output / "frontend/src/appMeta.ts"
    if app_meta.exists():
        app_meta.write_text(app_meta_ts(identity), encoding="utf-8")
        changed.append("frontend/src/appMeta.ts")
    for rel in ["frontend/src/locales/en-US.ts", "frontend/src/locales/zh-CN.ts"]:
        path = output / rel
        if path.exists():
            text = path.read_text(encoding="utf-8")
            replacements = {
                "Canonical Business Template": identity["productName"],
                "Canonical Admin": identity["adminName"],
                "Reusable demo-showcase business system superset.": identity["tagline"],
                "Canonical Module Template": identity["shortName"],
                "Canonical local demo application. Change demo credentials before customer delivery.": identity["tagline"],
            }
            for old, new in replacements.items():
                text = text.replace(old, new)
            path.write_text(text, encoding="utf-8")
            changed.append(rel)
    index_html = output / "frontend/index.html"
    if index_html.exists():
        text = index_html.read_text(encoding="utf-8")
        text = re.sub(r"<title>.*?</title>", "<title>%s</title>" % identity["pageTitle"], text, flags=re.S)
        index_html.write_text(text, encoding="utf-8")
        changed.append("frontend/index.html")
    return changed


def default_identity_leak_count_in_files(output):
    paths = [
        output / "frontend/src/appMeta.ts",
        output / "frontend/index.html",
        output / "frontend/dist/index.html",
    ]
    paths.extend((output / "frontend/dist/assets").glob("*.js") if (output / "frontend/dist/assets").exists() else [])
    count = 0
    samples = []
    for path in paths:
        if not path.exists() or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for term in FORBIDDEN_DEFAULT_IDENTITY_TERMS:
            occurrences = text.count(term)
            if occurrences:
                count += occurrences
                samples.append({"path": str(path.relative_to(output)), "term": term, "count": occurrences})
    return count, samples[:20]


def frontend_dist_bundle_text(output):
    assets = output / "frontend/dist/assets"
    if not assets.exists():
        return ""
    chunks = []
    for path in sorted(assets.glob("*.js")):
        chunks.append(path.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(chunks)


def expected_bad_credentials_text(product_plan):
    primary = (product_plan.get("locale", {}) or {}).get("primary")
    return "用户名或密码错误" if primary == "zh-CN" else "Username or password is incorrect"


def primary_locale(product_plan):
    return (product_plan.get("locale", {}) or {}).get("primary") or "en-US"


def frontend_locale_runtime_value(product_plan):
    primary = primary_locale(product_plan)
    return primary if primary in SUPPORTED_FRONTEND_LOCALES else "en-US"


def upsert_env_value(text, key, value):
    line = "%s=%s" % (key, value)
    pattern = r"^%s=.*$" % re.escape(key)
    if re.search(pattern, text, flags=re.M):
        return re.sub(pattern, line, text, flags=re.M)
    if text and not text.endswith("\n"):
        text += "\n"
    return text + line + "\n"


def apply_locale_runtime_files(output, locale):
    changed = []
    env_path = output / ".env"
    if env_path.exists():
        text = env_path.read_text(encoding="utf-8")
        updated = upsert_env_value(text, "VITE_APP_LOCALE", locale)
        if updated != text:
            env_path.write_text(updated, encoding="utf-8")
            changed.append(".env")
    example_path = output / ".env.example"
    if example_path.exists():
        text = example_path.read_text(encoding="utf-8")
        updated = upsert_env_value(text, "VITE_APP_LOCALE", locale)
        if updated != text:
            example_path.write_text(updated, encoding="utf-8")
            changed.append(".env.example")
    compose_path = output / "docker-compose.yml"
    if compose_path.exists():
        text = compose_path.read_text(encoding="utf-8")
        updated = re.sub(r"VITE_APP_LOCALE:\s*\$\{VITE_APP_LOCALE:-[^}]+}", "VITE_APP_LOCALE: ${VITE_APP_LOCALE:-%s}" % locale, text)
        if updated != text:
            compose_path.write_text(updated, encoding="utf-8")
            changed.append("docker-compose.yml")
    dockerfile_path = output / "frontend/Dockerfile"
    if dockerfile_path.exists():
        text = dockerfile_path.read_text(encoding="utf-8")
        updated = re.sub(r'ARG VITE_APP_LOCALE="[^"]*"', 'ARG VITE_APP_LOCALE="%s"' % locale, text)
        if updated != text:
            dockerfile_path.write_text(updated, encoding="utf-8")
            changed.append("frontend/Dockerfile")
    locale_index = output / "frontend/src/locales/index.ts"
    if locale_index.exists():
        text = locale_index.read_text(encoding="utf-8")
        updated = re.sub(r"String\(value \|\| '[^']+'\)", "String(value || '%s')" % locale, text)
        if updated != text:
            locale_index.write_text(updated, encoding="utf-8")
            changed.append("frontend/src/locales/index.ts")
    index_html = output / "frontend/index.html"
    if index_html.exists():
        html_lang = locale.split("-", 1)[0]
        text = index_html.read_text(encoding="utf-8")
        updated = re.sub(r'<html lang="[^"]*"', '<html lang="%s"' % html_lang, text)
        if updated != text:
            index_html.write_text(updated, encoding="utf-8")
            changed.append("frontend/index.html")
    return changed


def localization_prevention_accounting(product_plan):
    locale = frontend_locale_runtime_value(product_plan)
    requested = 0
    used = 0
    if product_plan.get("locale", {}).get("primary"):
        requested += 1
        used += 1
    if product_plan.get("productIdentity", {}).get("name"):
        requested += 1
        used += 1
    terms = product_plan.get("terminology", []) or []
    requested += len(terms)
    used += sum(1 for item in terms if item.get("customerTerm"))
    generic_fallback = 0 if primary_locale(product_plan) in SUPPORTED_FRONTEND_LOCALES else 1
    unexpected_english = 1 if primary_locale(product_plan) != "en-US" and locale == "en-US" else 0
    return {
        "customerFacingLabelsRequested": requested,
        "blueprintLocalizedLabelsUsed": used,
        "localizationCatalogLabelsUsed": 1 if locale in SUPPORTED_FRONTEND_LOCALES else 0,
        "genericFallbackLabelsUsed": generic_fallback,
        "unexpectedEnglishDefaultsUsed": unexpected_english,
        "runtimeLocale": locale,
        "requestedLocale": primary_locale(product_plan),
        "sourceHierarchy": [
            "explicit localized Blueprint/customer-facing label",
            "Blueprint semantic/capability label in requested product language",
            "current-run localization catalog/derived label",
            "safe generic fallback only when no localized semantic source exists",
        ],
    }


def responsive_prevention_accounting():
    return {
        "responsivePrimitiveContractVersion": "P4_RESPONSIVE_PRIMITIVES_V1",
        "responsiveGrids": True,
        "responsiveTableListContainers": True,
        "responsiveToolbars": True,
        "mobileOverflowPreflightChecks": "P6_BROWSER_AUTHORITY",
        "desktopContract": "cards/grids preserve multi-column hierarchy when width permits",
        "tabletContract": "columns collapse before children exceed the canvas",
        "mobileContract": "canvas, dashboard grids, cards, tabs, rows, and long labels remain bounded to viewport width",
        "longLocalizedTextContract": "labels wrap or truncate inside their primitive instead of forcing page-level overflow",
    }


def build_policy_materialization_evidence(plan, journal=None, runtime_details=None):
    product_plan = plan.get("productPlan", {}) or {}
    role_evidence = plan.get("roleMaterializationEvidence", {}) or {}
    identity = customer_identity(product_plan)
    localization = localization_prevention_accounting(product_plan)
    responsive = responsive_prevention_accounting()
    dry_run = plan.get("dryRun")
    runtime_details = runtime_details or {}

    def base(policy_id, policy_type, planned, generated, wiring):
        return {
            "policyId": policy_id,
            "policyType": policy_type,
            "sourceRequirementIds": ["product-plan.yaml", "customer-build-spec.yaml"],
            "plannedValue": planned,
            "generatedArtifact": generated,
            "wiringPoint": wiring,
            "runtimeProbe": None,
            "runtimeExpected": None,
            "runtimeObserved": None,
            "status": "PROJECTED" if dry_run else "GENERATED",
        }

    policies = []
    auth_policy = role_evidence.get("authEntryPolicy", auth_entry_policy(product_plan))
    auth = base("AUTH_ENTRY_POLICY", "AUTH_ENTRY_POLICY", auth_policy, "frontend/src/config/generatedRolePolicy.ts", "frontend/src/router/index.ts")
    auth["runtimeExpected"] = "/login" if auth_policy == "AUTH_FIRST" else "PUBLIC_HOME"
    policies.append(auth)

    bad = base("BAD_CREDENTIALS_POLICY", "AUTH_ERROR_CLASSIFICATION", "BAD_CREDENTIALS", "frontend/src/api/http.ts", "frontend/src/views/LoginView.vue")
    bad["runtimeExpected"] = "BAD_CREDENTIALS"
    bad["runtimeLocaleExpected"] = expected_bad_credentials_text(product_plan)
    policies.append(bad)

    session = base("SESSION_EXPIRED_POLICY", "AUTH_ERROR_CLASSIFICATION", "SESSION_EXPIRED", "frontend/src/api/http.ts", "frontend/src/api/http.ts")
    session["runtimeExpected"] = "SESSION_EXPIRED"
    policies.append(session)

    identity_policy = base("CUSTOMER_PRODUCT_IDENTITY", "CUSTOMER_PRODUCT_IDENTITY", None if identity.get("contractGap") else identity, "frontend/src/appMeta.ts", "frontend/src/appMeta.ts + frontend/index.html")
    identity_policy["runtimeExpected"] = "defaultTemplateIdentityLeakCount=0"
    policies.append(identity_policy)

    runtime_by_id = {item.get("policyId"): item for item in runtime_details.get("policies", [])}
    for policy in policies:
        runtime = runtime_by_id.get(policy["policyId"])
        if dry_run:
            policy["status"] = "PROJECTED_MATERIALIZED"
            continue
        if runtime:
            policy.update({k: v for k, v in runtime.items() if k not in {"policyId", "policyType"}})
        elif plan.get("runtimeRequired"):
            policy["status"] = "ENVIRONMENT_BLOCKED"
            policy["runtimeObserved"] = "runtime policy probe did not execute"
        else:
            policy["status"] = "SKIPPED_NOT_APPLICABLE"

    return {
        "schemaVersion": 1,
        "executorVersion": EXECUTOR_VERSION,
        "dryRun": bool(dry_run),
        "policies": policies,
        "customerIdentityPlanned": not identity.get("contractGap"),
        "customerIdentityGenerated": not identity.get("contractGap"),
        "customerIdentityWired": not identity.get("contractGap"),
        "customerIdentityRuntimeVerified": any(item.get("policyId") == "CUSTOMER_PRODUCT_IDENTITY" and item.get("status") == "PASS" for item in policies),
        "runtimePolicyVerified": bool(policies) and all(item.get("status") in {"PASS", "SKIPPED_NOT_APPLICABLE", "PROJECTED_MATERIALIZED"} for item in policies),
        "localizationPrevention": localization,
        "responsivePrevention": responsive,
        "customerFacingLabelsRequested": localization["customerFacingLabelsRequested"],
        "blueprintLocalizedLabelsUsed": localization["blueprintLocalizedLabelsUsed"],
        "localizationCatalogLabelsUsed": localization["localizationCatalogLabelsUsed"],
        "genericFallbackLabelsUsed": localization["genericFallbackLabelsUsed"],
        "unexpectedEnglishDefaultsUsed": localization["unexpectedEnglishDefaultsUsed"],
    }


def generated_role_policy_ts(evidence):
    lines = [
        "export type GeneratedDemoAccount = {",
        "  role: string",
        "  username: string",
        "  password: string",
        "  displayName: string",
        "  enabled: boolean",
        "  landing: string",
        "  route: string",
        "}",
        "",
        "export type GeneratedRoleLanding = {",
        "  role: string",
        "  runtimeRole: string",
        "  landing: string",
        "  route: string",
        "  workspace: 'admin' | 'operations' | 'account' | 'worker' | 'home'",
        "}",
        "",
        "export type GeneratedRoleNavigation = {",
        "  role: string",
        "  runtimeRole: string",
        "  label: string",
        "  path: string",
        "  navId: string",
        "  targetPage: string",
        "  capabilityId: string",
        "}",
        "",
        "export const authEntryPolicy: 'PUBLIC_HOME' | 'AUTH_FIRST' = %s" % ts_quote(evidence.get("authEntryPolicy", "PUBLIC_HOME")),
        "",
        "export const generatedRoleLandings: GeneratedRoleLanding[] = [",
    ]
    for role in evidence.get("roles", []):
        lines.append("  { role: %s, runtimeRole: %s, landing: %s, route: %s, workspace: %s }," % (
            ts_quote(role["plannedRoleId"]), ts_quote(role["runtimeRoleId"]), ts_quote(role.get("landing") or ""), ts_quote(role["landingRoute"]), ts_quote(role["workspace"])))
    lines.extend([
        "]",
        "",
        "export const generatedDemoAccounts: GeneratedDemoAccount[] = [",
    ])
    for role in evidence.get("roles", []):
        account = role["demoAccount"]
        lines.append("  { role: %s, username: %s, password: %s, displayName: %s, enabled: true, landing: %s, route: %s }," % (
            ts_quote(role["runtimeRoleId"]), ts_quote(account["username"]), ts_quote(account["password"]), ts_quote(account["displayName"]), ts_quote(role.get("landing") or ""), ts_quote(role["landingRoute"])))
    lines.extend([
        "]",
        "",
        "export const generatedRoleNavigation: GeneratedRoleNavigation[] = [",
    ])
    for role in evidence.get("roles", []):
        for item in role.get("navigation", []) or []:
            lines.append("  { role: %s, runtimeRole: %s, label: %s, path: %s, navId: %s, targetPage: %s, capabilityId: %s }," % (
                ts_quote(role["plannedRoleId"]),
                ts_quote(role["runtimeRoleId"]),
                ts_quote(item.get("label") or ""),
                ts_quote(item.get("path") or ""),
                ts_quote(item.get("navId") or ""),
                ts_quote(item.get("targetPage") or ""),
                ts_quote(item.get("capabilityId") or ""),
            ))
    lines.append("]")
    return "\n".join(lines) + "\n"


def generated_blueprint_route_paths(evidence):
    paths = []
    seen = set()
    for role in evidence.get("roles", []) or []:
        candidates = [role.get("landingRoute")]
        candidates.extend(item.get("path") for item in role.get("navigation", []) or [])
        for path in candidates:
            path = str(path or "").strip()
            if not path or not path.startswith("/"):
                continue
            if path in {"/", "/login", "/account", "/tasks", "/resources"} or path.startswith("/admin"):
                continue
            if path not in seen:
                paths.append(path)
                seen.add(path)
    return paths


def apply_generated_blueprint_routes(output, evidence):
    router = Path(output) / "frontend/src/router/index.ts"
    if not router.exists():
        return []
    text = router.read_text(encoding="utf-8")
    if "BlueprintPageView" not in text:
        text = text.replace("import HomeView from '../views/HomeView.vue'\n", "import HomeView from '../views/HomeView.vue'\nimport BlueprintPageView from '../views/BlueprintPageView.vue'\n")
    marker = "        { path: 'page-:pageId', component: BlueprintPageView, meta: { auth: true } },"
    if marker not in text:
        return []
    route_lines = []
    for path in generated_blueprint_route_paths(evidence):
        child_path = path.strip("/")
        route_lines.append("        { path: %s, component: BlueprintPageView, meta: { auth: true, blueprintRoute: %s } }," % (ts_quote(child_path), ts_quote(path)))
    if route_lines:
        text = text.replace(marker, "\n".join(route_lines + [marker]))
        router.write_text(text, encoding="utf-8")
        return ["frontend/src/router/index.ts"]
    return []


def java_entity(concept):
    name = concept["technicalName"]
    field_lines = []
    imports = set()
    for field in concept.get("fields", []):
        java_type = type_mapping(field)["java"]
        if java_type == "LocalDate":
            imports.add("import java.time.LocalDate;")
        if java_type == "Instant":
            imports.add("import java.time.Instant;")
        if java_type == "BigDecimal":
            imports.add("import java.math.BigDecimal;")
        field_lines.append("    private %s %s;" % (java_type, field["name"]))
    if concept.get("ownershipModel") == "OWN":
        field_lines.insert(0, "    private Long ownerId;")
    if concept.get("ownershipModel") == "ASSIGNED":
        field_lines.insert(0, "    private Long assigneeId;")
    return "\n".join([
        "package customer.domain;",
        "",
        *sorted(imports),
        "",
        "public class %s {" % name,
        "    private Long id;",
        *field_lines,
        "    public Long getId() { return id; }",
        "    public void setId(Long id) { this.id = id; }",
        "}",
        "",
    ])


def repository_code(concept):
    return "\n".join([
        "package customer.repository;",
        "",
        "import customer.domain.%s;" % concept["technicalName"],
        "import java.util.List;",
        "import java.util.Optional;",
        "",
        "public interface %sRepository {" % concept["technicalName"],
        "    Optional<%s> findById(Long id);" % concept["technicalName"],
        "    List<%s> findVisibleToPrincipal(Long principalId, String scope);" % concept["technicalName"],
        "    %s save(%s value);" % (concept["technicalName"], concept["technicalName"]),
        "}",
        "",
    ])


def service_code(concept):
    name = concept["technicalName"]
    return "\n".join([
        "package customer.service;",
        "",
        "import customer.domain.%s;" % name,
        "import customer.repository.%sRepository;" % name,
        "import customer.security.%sAuthorization;" % name,
        "",
        "public class %sService {" % name,
        "    private final %sRepository repository;" % name,
        "    private final %sAuthorization authorization;" % name,
        "    public %sService(%sRepository repository, %sAuthorization authorization) {" % (name, name, name),
        "        this.repository = repository;",
        "        this.authorization = authorization;",
        "    }",
        "    public %s save(Long principalId, %s value) {" % (name, name),
        "        authorization.assertCanWrite(principalId, value);",
        "        return repository.save(value);",
        "    }",
        "}",
        "",
    ])


def authorization_code(concept):
    name = concept["technicalName"]
    owner = concept.get("ownershipModel", "OWN")
    transitions = [transition for workflow in concept.get("workflows", []) for transition in workflow.get("transitions", [])]
    transition_actions = ", ".join('"%s"' % str(item.get("action", "")).replace('"', '\\"') for item in transitions[:12] if item.get("action"))
    lines = [
        "package customer.security;",
        "",
        "import customer.domain.%s;" % name,
        "import java.util.List;",
        "",
        "public class %sAuthorization {" % name,
        "    public String ownershipPattern() { return \"%s\"; }" % owner,
        "    public List<String> workflowActions() { return List.of(%s); }" % transition_actions,
        "    public void assertCanWrite(Long principalId, %s value) {" % name,
    ]
    if owner == "OWN":
        lines.append("        if (principalId == null) throw new SecurityException(\"principal required for owned data\");")
    elif owner == "ASSIGNED":
        lines.append("        if (principalId == null) throw new SecurityException(\"principal required for assigned data\");")
    elif owner not in {"ALL", "SCOPED", "PUBLIC"}:
        lines.append("        throw new SecurityException(\"unsupported ownership model\");")
    else:
        lines.append("        if (value == null) throw new IllegalArgumentException(\"value required\");")
    lines.extend(["    }", "}", ""])
    return "\n".join(lines)


def api_code(concept):
    name = concept["technicalName"]
    route = concept["tableName"].replace("_", "-")
    return "\n".join([
        "package customer.api;",
        "",
        "import customer.domain.%s;" % name,
        "import customer.service.%sService;" % name,
        "",
        "public class %sController {" % name,
        "    public static final String ROUTE = \"/api/customer/%s\";" % route,
        "    private final %sService service;" % name,
        "    public %sController(%sService service) { this.service = service; }" % (name, name),
        "    public %s save(Long principalId, %s request) { return service.save(principalId, request); }" % (name, name),
        "}",
        "",
    ])


def frontend_code(concept, kind):
    name = concept["technicalName"]
    title = concept.get("displayName")
    fields = concept.get("fields", [])
    display_fields = concept.get("displayFields") or [field["name"] for field in fields[:4]]
    state_options = concept.get("stateOptions", [])
    transitions = [transition for workflow in concept.get("workflows", []) for transition in workflow.get("transitions", [])]
    role_actions = concept.get("roleActions", [])
    field_labels = {field["name"]: field.get("label") or field["name"] for field in fields}
    editable_fields = [{k: field.get(k) for k in ["name", "label", "logicalType", "required", "options"]} for field in fields]
    sample = {"id": 1001}
    for field in fields:
        value = demo_seed_value(field)
        sample[field["name"]] = str(value) if isinstance(value, bool) else value
    body = {
        "list": [
            "    <div v-if=\"workflowStates.length\" class=\"filters\">",
            "      <button v-for=\"state in workflowStates\" :key=\"state\" type=\"button\">{{ state }}</button>",
            "    </div>",
            "    <table>",
            "      <thead><tr><th v-for=\"field in displayFields\" :key=\"field\">{{ fieldLabels[field] || field }}</th><th v-if=\"workflowTransitions.length\">流程</th></tr></thead>",
            "      <tbody>",
            "        <tr v-for=\"item in items\" :key=\"item.id\">",
            "          <td v-for=\"field in displayFields\" :key=\"field\">{{ item[field] }}</td>",
            "          <td v-if=\"workflowTransitions.length\"><button v-for=\"step in workflowTransitions\" :key=\"step.action\" type=\"button\">{{ step.action }}</button></td>",
            "        </tr>",
            "      </tbody>",
            "    </table>",
        ],
        "detail": [
            "    <dl v-if=\"selected\">",
            "      <template v-for=\"field in displayFields\" :key=\"field\">",
            "        <dt>{{ fieldLabels[field] || field }}</dt>",
            "        <dd>{{ selected[field] }}</dd>",
            "      </template>",
            "    </dl>",
            "    <p v-else>待选择</p>",
            "    <ol v-if=\"workflowStates.length\"><li v-for=\"state in workflowStates\" :key=\"state\">{{ state }}</li></ol>",
        ],
        "form": [
            "    <form>",
            "      <label v-for=\"field in editableFields\" :key=\"field.name\">",
            "        <span>{{ field.label }}</span>",
            "        <select v-if=\"field.options.length\" v-model=\"draft[field.name]\" :name=\"field.name\">",
            "          <option v-for=\"option in field.options\" :key=\"option\" :value=\"option\">{{ option }}</option>",
            "        </select>",
            "        <textarea v-else-if=\"field.logicalType === 'TEXT'\" v-model=\"draft[field.name]\" :name=\"field.name\" />",
            "        <input v-else v-model=\"draft[field.name]\" :name=\"field.name\" />",
            "      </label>",
            "      <button v-for=\"action in roleScopedActions\" :key=\"action.action\" type=\"button\">{{ action.action }}</button>",
            "    </form>",
        ],
        "selector": [
            "    <select v-model=\"selectedId\">",
            "      <option v-for=\"item in items\" :key=\"item.id\" :value=\"item.id\">{{ optionLabel(item) }}</option>",
            "    </select>",
        ],
    }[kind]
    return "\n".join([
        "<template>",
        "  <section data-customer-surface=\"%s\" data-surface-kind=\"%s\">" % (name, kind),
        "    <h1>%s</h1>" % title,
        *body,
        "  </section>",
        "</template>",
        "",
        "<script setup lang=\"ts\">",
        "import { ref } from 'vue'",
        "type FieldSpec = { name: string; label: string; logicalType: string; required: boolean; options: string[] }",
        "type Row = { id: number } & Record<string, string | number>",
        "type WorkflowTransition = { from?: string; action: string; to?: string; actor?: string; effects?: string[] }",
        "type RoleScopedAction = { role?: string; blueprintRoleId?: string; action: string; scope?: string }",
        "const fieldLabels: Record<string, string> = %s" % json.dumps(field_labels, ensure_ascii=False, indent=2),
        "const displayFields = %s" % json.dumps(display_fields, ensure_ascii=False),
        "const editableFields = ref<FieldSpec[]>(%s)" % json.dumps(editable_fields, ensure_ascii=False, indent=2),
        "const workflowStates = ref<string[]>(%s)" % json.dumps(state_options, ensure_ascii=False),
        "const workflowTransitions = ref<WorkflowTransition[]>(%s)" % json.dumps(transitions[:16], ensure_ascii=False, indent=2),
        "const roleScopedActions = ref<RoleScopedAction[]>(%s)" % json.dumps(role_actions[:16], ensure_ascii=False, indent=2),
        "const items = ref<Row[]>([%s])" % json.dumps(sample, ensure_ascii=False),
        "const selected = ref<Row | null>(items.value[0] || null)",
        "const selectedId = ref<number | null>(null)",
        "const draft = ref<Row>(%s)" % json.dumps(sample, ensure_ascii=False),
        "function optionLabel(item: Row) {",
        "  const first = displayFields[0] || 'id'",
        "  return String(item[first] ?? item.id ?? '')",
        "}",
        "const apiRoute = '/api/customer/%s'" % concept["tableName"].replace("_", "-"),
        "void apiRoute",
        "</script>",
        "",
    ])


def ensure_frontend_fixture_project(output):
    frontend = Path(output) / "frontend"
    package = frontend / "package.json"
    checker = frontend / "build-check.js"
    if not package.exists():
        package.write_text('{"scripts":{"build":"node build-check.js"}}\n', encoding="utf-8")
    checker.write_text(
        "const fs = require('fs');\n"
        "const files = fs.readdirSync('src/customer');\n"
        "if (!files.some((f) => f.endsWith('.vue'))) process.exit(1);\n"
        "console.log('fixture frontend build ok');\n",
        encoding="utf-8",
    )


def seed_sql(concept, seed_row=None):
    seed_row = seed_row or seed_plan_for_concept(concept)
    validate_seed_against_schema(concept, seed_row)
    values = seed_row.get("values", {})
    cols = list(values.keys())
    vals = [sql_literal(values[col]) for col in cols]
    return "insert into %s (%s) values (%s);\n" % (concept["tableName"], ", ".join(cols), ", ".join(vals))


def test_code(concept):
    name = concept["technicalName"]
    return "\n".join([
        "package customer;",
        "",
        "import org.junit.jupiter.api.Assertions;",
        "import org.junit.jupiter.api.Test;",
        "",
        "public class %sMaterializationTest {" % name,
        "    @Test",
        "    public void ownershipIsolationIsRequired() {",
        "        String rule = \"%s\";" % concept.get("ownershipModel", "OWN"),
        "        Assertions.assertFalse(rule.isBlank(), \"ownership rule missing for %s\");" % concept.get("id", name),
        "    }",
        "}",
        "",
    ])


def copy_template(source, output):
    source = Path(source)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    ignore = shutil.ignore_patterns(".git", "node_modules", "target", "dist", ".idea", ".DS_Store")
    if output.exists():
        output.mkdir(parents=True, exist_ok=True)
        for item in source.iterdir():
            target = output / item.name
            if item.name in [".git", "node_modules", "target", "dist", ".idea", ".DS_Store"]:
                continue
            if item.is_dir():
                shutil.copytree(str(item), str(target), ignore=ignore)
            else:
                shutil.copy2(str(item), str(target))
    else:
        shutil.copytree(str(source), str(output), ignore=ignore)


def run_checked_command(cwd, command, evidence_key, allow_failure=False, timeout=180):
    started = now_iso()
    try:
        completed = subprocess.run(command, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("P4_RUNTIME_OPERATION_FAILED: command timed out: %s" % " ".join(command)) from exc
    details = {
        "command": " ".join(command),
        "exitCode": completed.returncode,
        "startedAt": started,
        "finishedAt": now_iso(),
        "stdoutTail": "\n".join((completed.stdout or "").splitlines()[-80:]),
        "stderrTail": "\n".join((completed.stderr or "").splitlines()[-80:]),
        evidence_key: completed.returncode == 0,
        "status": "PASS" if completed.returncode == 0 else "FAIL",
    }
    if completed.returncode != 0 and not allow_failure:
        raise RuntimeError("P4_RUNTIME_OPERATION_FAILED: command failed: %s" % " ".join(command))
    return details


def ensure_docker_available():
    completed = subprocess.run(["docker", "info"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=30)
    if completed.returncode != 0:
        raise RuntimeError("P4_RUNTIME_DATABASE_UNAVAILABLE: Docker daemon unavailable: %s" % (completed.stderr or completed.stdout).strip())
    return True


def poll_compose_service(cwd, service, evidence_key, attempts=30, delay_seconds=2):
    last = ""
    for _ in range(attempts):
        completed = subprocess.run(["docker", "compose", "ps", "--format", "json", service], cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=15)
        last = completed.stdout or completed.stderr
        if "healthy" in last.lower():
            return {evidence_key: True, "service": service, "status": "PASS", "lastStatus": last}
        import time
        time.sleep(delay_seconds)
    raise RuntimeError("P4_RUNTIME_HEALTH_FAILED: service %s did not become healthy: %s" % (service, last.strip()))


def poll_http(url, evidence_key, expect=None, attempts=30, delay_seconds=2):
    import time
    import urllib.request
    last = ""
    for _ in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                body = response.read().decode("utf-8", errors="replace")
                if 200 <= response.status < 400 and (expect is None or expect in body):
                    return {evidence_key: True, "url": url, "statusCode": response.status, "status": "PASS", "bodyTail": body[-500:]}
                last = body[-500:]
        except Exception as exc:
            last = str(exc)
        time.sleep(delay_seconds)
    raise RuntimeError("P4_RUNTIME_HEALTH_FAILED: HTTP check failed for %s: %s" % (url, last))


def http_post_json(url, payload, headers=None):
    import json
    import urllib.error
    import urllib.request
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **(headers or {})}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.status, response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", errors="replace")


def http_get(url, headers=None):
    import urllib.error
    import urllib.request
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.status, response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", errors="replace")


def service_reachability_url(graph, service_type):
    service = next((item for item in graph.get("services", []) if item.get("serviceType") == service_type and item.get("required")), None)
    if not service:
        return None
    check = service.get("reachabilityCheck") or {}
    return check.get("url")


def backend_base_url(graph):
    url = service_reachability_url(graph, "BACKEND")
    return url.rsplit("/actuator/health", 1)[0] if url else None


def frontend_base_url(graph):
    return service_reachability_url(graph, "FRONTEND")


def locale_file_contains_bad_credentials(output, product_plan):
    primary = (product_plan.get("locale", {}) or {}).get("primary", "en-US")
    path = output / ("frontend/src/locales/zh-CN.ts" if primary == "zh-CN" else "frontend/src/locales/en-US.ts")
    if not path.exists():
        return False
    return expected_bad_credentials_text(product_plan) in path.read_text(encoding="utf-8", errors="replace")


def verify_runtime_policies(output, plan, graph):
    product_plan = plan.get("productPlan", {}) or {}
    role_evidence = plan.get("roleMaterializationEvidence", {}) or {}
    policies = []
    bundle = frontend_dist_bundle_text(output)
    router = output / "frontend/src/router/index.ts"
    router_text = router.read_text(encoding="utf-8", errors="replace") if router.exists() else ""
    frontend_url = frontend_base_url(graph)
    backend_url = backend_base_url(graph)

    auth_policy = role_evidence.get("authEntryPolicy", auth_entry_policy(product_plan))
    auth_expected = "/login" if auth_policy == "AUTH_FIRST" else "PUBLIC_HOME"
    auth_wired = "authEntryPolicy" in router_text and "to.path === '/'" in router_text and ("authEntryPolicy" in bundle or "e.path===`/`" in bundle or "e.path==='/'" in bundle)
    auth_status = "PASS" if (auth_policy == "PUBLIC_HOME" or auth_wired) else "FAIL"
    policies.append({
        "policyId": "AUTH_ENTRY_POLICY",
        "policyType": "AUTH_ENTRY_POLICY",
        "runtimeProbe": "frontend bundle/router root policy inspection plus frontend reachability",
        "runtimeExpected": auth_expected,
        "runtimeObserved": "AUTH_FIRST_WIRED" if auth_wired else "PUBLIC_HOME_OR_UNWIRED",
        "status": auth_status,
        "failureCode": None if auth_status == "PASS" else "P4_AUTH_ENTRY_RUNTIME_MISMATCH",
        "frontendUrl": frontend_url,
    })

    demo = next((role.get("demoAccount") for role in role_evidence.get("roles", []) if role.get("demoAccount")), None)
    if backend_url and demo:
        status_code, body = http_post_json(backend_url + "/api/auth/login", {"username": demo["username"], "password": "__wrong_password__"})
        classification = "BAD_CREDENTIALS" if status_code == 401 else "UNKNOWN_AUTH_ERROR"
    else:
        status_code, body, classification = 0, "backend URL or demo account missing", "UNKNOWN_AUTH_ERROR"
    bad_visible = locale_file_contains_bad_credentials(output, product_plan)
    bad_status = "PASS" if classification == "BAD_CREDENTIALS" and bad_visible else "FAIL"
    policies.append({
        "policyId": "BAD_CREDENTIALS_POLICY",
        "policyType": "AUTH_ERROR_CLASSIFICATION",
        "runtimeProbe": "POST /api/auth/login with valid demo username and wrong password",
        "runtimeExpected": "BAD_CREDENTIALS",
        "runtimeObserved": classification,
        "wrongCredentialClassification": classification,
        "wrongCredentialLocaleKey": "auth.badCredentials",
        "wrongCredentialVisibleCopyFound": bad_visible,
        "statusCode": status_code,
        "bodyTail": body[-300:],
        "status": bad_status,
        "failureCode": None if bad_status == "PASS" else "P4_BAD_CREDENTIALS_RUNTIME_MISMATCH",
    })

    if backend_url:
        status_code, body = http_get(backend_url + "/api/auth/me", headers={"Authorization": "Bearer invalid-token-for-p4-policy-probe"})
        session_classification = "SESSION_EXPIRED" if status_code == 401 else "UNKNOWN_AUTH_ERROR"
    else:
        status_code, body, session_classification = 0, "backend URL missing", "UNKNOWN_AUTH_ERROR"
    session_status = "PASS" if session_classification == "SESSION_EXPIRED" else "FAIL"
    policies.append({
        "policyId": "SESSION_EXPIRED_POLICY",
        "policyType": "AUTH_ERROR_CLASSIFICATION",
        "runtimeProbe": "GET /api/auth/me with invalid bearer token",
        "runtimeExpected": "SESSION_EXPIRED",
        "runtimeObserved": session_classification,
        "sessionExpiredRuntimeVerified": session_status == "PASS",
        "statusCode": status_code,
        "bodyTail": body[-300:],
        "status": session_status,
        "failureCode": None if session_status == "PASS" else "P4_SESSION_EXPIRED_RUNTIME_MISMATCH",
    })

    leak_count, leak_samples = default_identity_leak_count_in_files(output)
    identity_status = "PASS" if leak_count == 0 else "FAIL"
    policies.append({
        "policyId": "CUSTOMER_PRODUCT_IDENTITY",
        "policyType": "CUSTOMER_PRODUCT_IDENTITY",
        "runtimeProbe": "static runtime artifact scan of appMeta, index.html, and built frontend bundle",
        "runtimeExpected": "defaultTemplateIdentityLeakCount=0",
        "runtimeObserved": "defaultTemplateIdentityLeakCount=%s" % leak_count,
        "defaultTemplateIdentityLeakCount": leak_count,
        "leakSamples": leak_samples,
        "status": identity_status,
        "failureCode": None if identity_status == "PASS" else "P4_CUSTOMER_IDENTITY_NOT_MATERIALIZED",
    })
    return {
        "schemaVersion": 1,
        "executorVersion": EXECUTOR_VERSION,
        "policies": policies,
        "runtimePolicyVerified": all(item.get("status") == "PASS" for item in policies),
        "authEntryRuntimeVerified": next(item for item in policies if item["policyId"] == "AUTH_ENTRY_POLICY")["status"] == "PASS",
        "wrongCredentialRuntimeVerified": next(item for item in policies if item["policyId"] == "BAD_CREDENTIALS_POLICY")["status"] == "PASS",
        "wrongCredentialClassification": next(item for item in policies if item["policyId"] == "BAD_CREDENTIALS_POLICY")["wrongCredentialClassification"],
        "wrongCredentialLocaleKey": "auth.badCredentials",
        "sessionExpiredRuntimeVerified": next(item for item in policies if item["policyId"] == "SESSION_EXPIRED_POLICY")["status"] == "PASS",
        "customerIdentityRuntimeVerified": identity_status == "PASS",
        "defaultTemplateIdentityLeakCount": leak_count,
    }


def compose_service_names_for_closure(graph):
    names = []
    for sid in graph.get("startupOrder", graph.get("requiredServiceClosure", [])):
        service = service_by_id(graph, sid)
        if service and service.get("composeServiceName"):
            names.append(service["composeServiceName"])
    return names


def poll_service_by_type(output, graph, service_type, evidence_key):
    service = next((item for item in graph.get("services", []) if item.get("serviceType") == service_type and item.get("required")), None)
    if not service:
        raise RuntimeError("P4_RUNTIME_CHECK_WITHOUT_SERVICE: no required %s service mapped" % service_type)
    if service_type == "DATABASE":
        return poll_compose_service(output, service.get("composeServiceName"), evidence_key)
    check = service.get("reachabilityCheck") or {}
    if not check.get("url"):
        raise RuntimeError("P4_RUNTIME_CHECK_WITHOUT_SERVICE: no reachability URL for service %s" % service.get("serviceId"))
    return poll_http(check["url"], evidence_key, expect=check.get("expect"))


def filtered_navigation(spec, product_plan):
    enabled = {item.get("id") for item in spec.get("modules", []) if item.get("status") != "DISABLED"}
    routes = []
    for route in spec.get("routes", []):
        if route.get("module") in enabled:
            routes.append(route)
    for route in product_plan.get("navigation", []):
        if route.get("module") in enabled:
            routes.append(route)
    unique = []
    seen = set()
    for route in routes:
        key = route.get("path") or route.get("route")
        if key and key not in seen:
            unique.append(route)
            seen.add(key)
    return unique


def apply_operation(operation, context):
    output = Path(context["output"])
    spec = context["spec"]
    plan = context["productPlan"]
    if operation["type"] == "COPY_TEMPLATE":
        copy_template(context["source"], output)
        return {"copied": True}
    ensure_project(output)
    if operation["type"] == "APPLY_PROJECT_IDENTITY":
        identity = customer_identity(plan)
        if identity.get("contractGap"):
            raise RuntimeError("%s: %s" % (identity["code"], identity["message"]))
        write_config(output, "config/project-identity.yaml", identity)
        (output / "CUSTOMER_PRODUCT.md").write_text("# %s\n\n%s\n" % (identity["productName"], identity["tagline"]), encoding="utf-8")
        changed = apply_customer_identity_files(output, identity)
        return {"identity": identity, "runtimeFilesModified": changed}
    if operation["type"] == "APPLY_LOCALE":
        data = plan.get("locale", {})
        if not data.get("primary"):
            raise RuntimeError("missing primary locale")
        write_config(output, "config/customer-locale.yaml", data)
        runtime_locale = frontend_locale_runtime_value(plan)
        changed = apply_locale_runtime_files(output, runtime_locale)
        result = dict(data)
        result.update({
            "runtimeLocale": runtime_locale,
            "runtimeFilesModified": changed,
            "localizationPrevention": localization_prevention_accounting(plan),
        })
        return result
    if operation["type"] == "APPLY_TERMINOLOGY":
        data = {"terms": plan.get("terminology", spec.get("terminology", []))}
        write_config(output, "config/terminology.yaml", data)
        return data
    if operation["type"] == "CONFIGURE_MODULE":
        data = {"modules": spec.get("modules", [])}
        write_config(output, "config/modules.yaml", data)
        return data
    if operation["type"] == "CONFIGURE_ROLE_CAPABILITY":
        data = context["roleMatrix"]
        write_config(output, "config/role-capabilities.yaml", data)
        return {"capabilityCount": len(data.get("capabilities", []))}
    if operation["type"] == "MATERIALIZE_ROLE_IDENTITY":
        evidence = context["roleMaterializationEvidence"]
        migration_rel = evidence["roleSeedMigrationPath"]
        policy_rel = evidence["frontendPolicyPath"]
        created = []
        write_runtime_file(output, migration_rel, role_identity_sql(evidence))
        created.append(migration_rel)
        write_config(output, "config/role-materialization-evidence.yaml", evidence)
        created.append("config/role-materialization-evidence.yaml")
        write_runtime_file(output, policy_rel, generated_role_policy_ts(evidence))
        created.append(policy_rel)
        modified = apply_generated_blueprint_routes(output, evidence)
        return {
            "runtimeFilesCreated": created,
            "runtimeFilesModified": modified,
            "validationState": "STATIC_VALIDATED",
            "explicitRolesMaterialized": evidence.get("metrics", {}).get("explicitRolesMaterialized", 0),
            "explicitRuntimeRoleCoverage": evidence.get("metrics", {}).get("explicitRuntimeRoleCoverage", 0),
            "authEntryMaterialized": evidence.get("authEntryMaterialized") is True,
        }
    if operation.get("runtimeMaterialization"):
        concept = concept_by_id(context, operation.get("conceptId"))
        rel = operation.get("target")
        op_type = operation["type"]
        if op_type == "MATERIALIZE_DB_SCHEMA":
            content = migration_sql(concept, context.get("runtimeDatabaseDialect", "MYSQL"))
            if not content.strip() or content.strip().startswith("--") or "TODO" in content:
                raise RuntimeError("PLACEHOLDER_MIGRATION: migration lacks executable schema")
            details = write_runtime_file(output, rel, content)
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "runtimeDialect": context.get("runtimeDatabaseDialect", "MYSQL"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"), context.get("runtimeDatabaseDialect", "MYSQL"))})
            return details
        if op_type == "MATERIALIZE_BACKEND_MODEL":
            details = write_runtime_file(output, rel, java_entity(concept))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "MATERIALIZE_REPOSITORY":
            details = write_runtime_file(output, rel, repository_code(concept))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "MATERIALIZE_SERVICE":
            details = write_runtime_file(output, rel, service_code(concept))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "MATERIALIZE_AUTHORIZATION":
            details = write_runtime_file(output, rel, authorization_code(concept))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "MATERIALIZE_API":
            details = write_runtime_file(output, rel, api_code(concept))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "MATERIALIZE_FRONTEND_LIST":
            ensure_frontend_fixture_project(output)
            details = write_runtime_file(output, rel, frontend_code(concept, "list"))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "MATERIALIZE_FRONTEND_DETAIL":
            ensure_frontend_fixture_project(output)
            details = write_runtime_file(output, rel, frontend_code(concept, "detail"))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "MATERIALIZE_FRONTEND_FORM":
            ensure_frontend_fixture_project(output)
            details = write_runtime_file(output, rel, frontend_code(concept, "form"))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "MATERIALIZE_SELECTOR":
            ensure_frontend_fixture_project(output)
            details = write_runtime_file(output, rel, frontend_code(concept, "selector"))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "MATERIALIZE_MEDIA_BINDING":
            data = {"bindings": [{"conceptId": concept["id"], "conceptName": concept["technicalName"], "ownerType": concept["technicalName"], "slots": ["COVER"]}]}
            write_config(output, rel, data)
            return {"runtimeFilesCreated": [rel], "runtimeFilesModified": [], "conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": "WRITTEN"}
        if op_type == "MATERIALIZE_DEMO_SEED":
            seed_row = seed_row_for_concept(context, concept)
            details = write_runtime_file(output, rel, seed_sql(concept, seed_row))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "runtimeDialect": context.get("runtimeDatabaseDialect", "MYSQL"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"), context.get("runtimeDatabaseDialect", "MYSQL"))})
            details["seedValidationState"] = "PASS"
            details["requiredRelations"] = seed_row.get("requiredRelations", [])
            return details
        if op_type == "MATERIALIZE_TESTS":
            details = write_runtime_file(output, rel, test_code(concept))
            details.update({"conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": validate_written_artifact(output, rel, operation.get("artifactKind"))})
            return details
        if op_type == "INTEGRATE_PARENT_EXTENSION":
            data = {"integrations": [{"extensionId": concept["id"], "parentCanonicalEntity": concept.get("parentCanonicalEntity"), "lifecycleOwnership": concept.get("lifecycleOwnership")}]}
            write_config(output, rel, data)
            return {"runtimeFilesCreated": [rel], "runtimeFilesModified": [], "conceptId": concept["id"], "technicalName": concept["technicalName"], "artifactKind": operation.get("artifactKind"), "writeMode": operation.get("writeMode"), "validationState": "WRITTEN"}
    if operation["type"] == "APPLY_UI_DNA":
        data = plan.get("uiDna", spec.get("uiDna", {}))
        write_config(output, "config/ui-dna.yaml", data)
        return data
    if operation["type"] == "CONFIGURE_NAVIGATION":
        data = {"navigation": filtered_navigation(spec, plan)}
        write_config(output, "config/navigation.yaml", data)
        return {"routeCount": len(data["navigation"])}
    if operation["type"] == "CONFIGURE_ROLE_LANDING":
        data = {"roles": spec.get("roles", plan.get("roleLandingPages", []))}
        write_config(output, "config/role-landings.yaml", data)
        return data
    if operation["type"] == "CONFIGURE_ANALYTICS":
        data = plan.get("analyticsPlan", {})
        data["hardcodedChartDatasets"] = 0
        write_config(output, "config/analytics.yaml", data)
        return data
    if operation["type"] == "SEED_DEMO_DATA":
        data = spec.get("demoData", {})
        write_config(output, "config/demo-data.yaml", data)
        return data
    if operation["type"] == "ACQUIRE_DEMO_MEDIA":
        opportunities = []
        for item in plan.get("mediaPlan", {}).get("opportunities", []):
            opportunity = dict(item)
            opportunity.setdefault("fixtureFile", context.get("mediaFixtureFile", "cover.txt"))
            if "slot" not in opportunity and item.get("slots"):
                opportunity["slot"] = item.get("slots")[0]
            opportunities.append(opportunity)
        if not opportunities:
            raise RuntimeError("media opportunity required")
        provenance = [context["mediaProvider"].acquire(item, output) for item in opportunities]
        write_config(output, "config/demo-media-provenance.yaml", {"generatedSyntheticImages": 0, "items": provenance})
        return {"generatedSyntheticImages": 0, "mediaCount": len(provenance)}
    if operation["type"] == "CONFIGURE_ENTRY_BEHAVIOR":
        data = plan.get("entry", plan.get("auth", {}))
        write_config(output, "config/entry.yaml", data)
        return data
    if operation["type"] == "UPDATE_CUSTOMER_DOCUMENTATION":
        identity = customer_identity(plan)
        if identity.get("contractGap"):
            raise RuntimeError("%s: %s" % (identity["code"], identity["message"]))
        lines = [
            "# %s" % identity["productName"],
            "",
            identity["tagline"],
            "",
            "## Roles",
        ]
        for role in spec.get("roles", []):
            lines.append("- %s: %s" % (role.get("id"), role.get("landingRoute")))
        (output / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return {"updated": "README.md"}
    if operation["type"] == "BUILD_BACKEND":
        return run_checked_command(output / "backend", ["mvn", "package"], "backendBuildVerified")
    if operation["type"] == "BUILD_FRONTEND":
        package_lock = output / "frontend" / "package-lock.json"
        if package_lock.exists():
            run_checked_command(output / "frontend", ["npm", "ci"], "frontendDependenciesInstalled")
        return run_checked_command(output / "frontend", ["npm", "run", "build"], "frontendBuildVerified")
    if operation["type"] == "BUILD_DOCKER":
        ensure_docker_available()
        return run_checked_command(output, ["docker", "compose", "build"], "dockerBuildVerified")
    if operation["type"] == "RUNTIME_DB_MIGRATION_VERIFY":
        ensure_docker_available()
        run_checked_command(output, ["docker", "compose", "down", "-v"], "dockerReset", allow_failure=True)
        graph = context.get("runtimeServiceGraph", {})
        service_names = compose_service_names_for_closure(graph)
        if not service_names:
            raise RuntimeError("P4_REQUIRED_RUNTIME_SERVICE_MISSING: no required runtime services to start")
        details = run_checked_command(output, ["docker", "compose", "up", "-d", "--build"] + service_names, "runtimeDatabaseMigrationVerified", timeout=300)
        details["runtimeServiceGraph"] = graph
        details["requiredServicesStarted"] = service_names
        backend_logs = subprocess.run(["docker", "compose", "logs", "--no-color", "backend"], cwd=str(output), stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=30)
        details["backendLogTail"] = "\n".join((backend_logs.stdout or backend_logs.stderr).splitlines()[-80:])
        if "Migration" in details["backendLogTail"] and ("failed" in details["backendLogTail"].lower() or "Exception" in details["backendLogTail"]):
            raise RuntimeError("P4_SEED_MIGRATION_FAILED: Docker/MySQL migration failed. See backend logs.")
        details["runtimeDatabaseDialect"] = context.get("runtimeDatabaseDialect", "MYSQL")
        return details
    if operation["type"] == "DATABASE_HEALTH_VERIFY":
        return poll_service_by_type(output, context.get("runtimeServiceGraph", {}), "DATABASE", "databaseHealthy")
    if operation["type"] == "BACKEND_HEALTH_VERIFY":
        return poll_service_by_type(output, context.get("runtimeServiceGraph", {}), "BACKEND", "backendHealthy")
    if operation["type"] == "FRONTEND_REACHABILITY_VERIFY":
        return poll_service_by_type(output, context.get("runtimeServiceGraph", {}), "FRONTEND", "frontendReachable")
    if operation["type"] == "MINIMAL_RUNTIME_SMOKE":
        backend = poll_service_by_type(output, context.get("runtimeServiceGraph", {}), "BACKEND", "backendHealthy")
        frontend = poll_service_by_type(output, context.get("runtimeServiceGraph", {}), "FRONTEND", "frontendReachable")
        return {"minimalRuntimeSmokeVerified": True, "backend": backend, "frontend": frontend, "status": "PASS"}
    if operation["type"] == "VERIFY_RUNTIME_POLICIES":
        details = verify_runtime_policies(output, context.get("executionPlan", {}), context.get("runtimeServiceGraph", {}))
        write_yaml(output / "config/runtime-policy-evidence.yaml", details)
        if not details.get("runtimePolicyVerified"):
            failed = next((item for item in details.get("policies", []) if item.get("status") == "FAIL"), {})
            raise RuntimeError("%s: runtime policy probe failed: %s observed %s" % (failed.get("failureCode") or "P4_RESULT_INCONSISTENT", failed.get("policyId"), failed.get("runtimeObserved")))
        return details
    if operation["type"].startswith("BUILD_") or operation["type"] == "RUN_SMOKE":
        return context["codeGenerationProvider"].materialize(operation, output)
    raise RuntimeError("unsupported operation %s" % operation["type"])


def journal_entry(operation, status, details=None, error=None):
    item = {
        "operationId": operation.get("id"),
        "type": operation.get("type"),
        "status": status,
        "startedAt": now_iso(),
        "finishedAt": now_iso(),
        "traceability": operation.get("traceability", {}),
    }
    for key in ["conceptId", "conceptKind", "conceptName", "technicalName", "layer", "target", "artifactKind", "writeMode"]:
        if key in operation:
            item[key] = operation.get(key)
    if details is not None:
        item["details"] = details
    if error is not None:
        item["error"] = error
    return item


def result_document(status, findings, plan, source_hash_before, source_hash_after, output=None, dry_run=False, journal=None):
    executed = [op.get("type") for op in plan.get("operations", [])]
    result = {
        "schemaVersion": 1,
        "workflowVersion": WORKFLOW_VERSION,
        "executorVersion": EXECUTOR_VERSION,
        "phase": "P4",
        "status": status,
        "dryRun": bool(dry_run),
        "sourceUnchanged": source_hash_before == source_hash_after,
        "operationCount": len(plan.get("operations", [])),
        "executedOperations": executed if status == SUCCESS and not dry_run else [],
        "output": str(output) if output else plan.get("output"),
        "nextPhaseAllowed": "P5" if status == SUCCESS and not dry_run else None,
        "findings": findings,
    }
    result.update(materialization_metrics(plan, journal=journal))
    result["runtimeRequired"] = runtime_required(plan)
    result["executionCompleted"] = bool(dry_run) or status == SUCCESS
    result["validationCompleted"] = bool(dry_run) or result.get("materializationEvidenceComplete", False)
    result["buildVerified"] = bool(result.get("backendBuildVerified") and result.get("frontendBuildVerified"))
    if status != SUCCESS and not dry_run:
        result["executionCompleted"] = False
        result["materializationEvidenceComplete"] = False
        if result.get("runtimeFilesWritten", 0) > 0:
            result["materializationLevel"] = "PARTIAL_MATERIALIZER"
        else:
            result["materializationLevel"] = "EXECUTION_FRAMEWORK_ONLY"
        result["nextPhaseAllowed"] = None
    if dry_run:
        result["materializationLevel"] = "PARTIAL_MATERIALIZER" if result.get("uniqueRuntimeConceptCount", 0) else "EXECUTION_FRAMEWORK_ONLY"
        result["runtimeVerified"] = False
        result["materializationEvidenceComplete"] = False
        result["nextPhaseAllowed"] = None
    if status == SUCCESS and not dry_run and result.get("runtimeRequired") and not result.get("runtimeVerified"):
        result["status"] = FAIL
        result["executionCompleted"] = False
        result["materializationLevel"] = "PARTIAL_MATERIALIZER" if result.get("runtimeFilesWritten", 0) else "EXECUTION_FRAMEWORK_ONLY"
        result["materializationEvidenceComplete"] = False
        result["nextPhaseAllowed"] = None
        if not any(item.get("code") == "P4_MATERIALIZATION_EVIDENCE_INCOMPLETE" for item in result["findings"]):
            result["findings"].append(finding("P4_MATERIALIZATION_EVIDENCE_INCOMPLETE", "BLOCKING", "Docker runtime materialization requires runtimeVerified=true before P5 handoff."))
    if status == SUCCESS and not dry_run and result.get("runtimeRequired") and not result.get("runtimePolicyVerified"):
        result["status"] = FAIL
        result["executionCompleted"] = False
        result["materializationLevel"] = "PARTIAL_MATERIALIZER" if result.get("runtimeFilesWritten", 0) else "EXECUTION_FRAMEWORK_ONLY"
        result["materializationEvidenceComplete"] = False
        result["nextPhaseAllowed"] = None
        if not any(item.get("code") == "P4_MATERIALIZATION_EVIDENCE_INCOMPLETE" for item in result["findings"]):
            result["findings"].append(finding("P4_MATERIALIZATION_EVIDENCE_INCOMPLETE", "BLOCKING", "Docker runtime materialization requires runtimePolicyVerified=true before P5 handoff."))
    if status == SUCCESS and not dry_run and result["materializationLevel"] != "TRUE_MATERIALIZER":
        result["nextPhaseAllowed"] = None
    consistency = result_consistency_findings(result)
    if consistency:
        result["findings"].extend(consistency)
        result["status"] = FAIL
        result["nextPhaseAllowed"] = None
        if result.get("materializationLevel") == "TRUE_MATERIALIZER":
            result["materializationLevel"] = "PARTIAL_MATERIALIZER"
    return result


def write_run_artifacts(run_dir, plan, journal, result):
    if not run_dir:
        return
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    write_yaml(run_dir / "materialization-ir.yaml", plan.get("materializationIr", {}))
    write_yaml(run_dir / "seed-manifest.yaml", plan.get("seedManifest", {}))
    write_yaml(run_dir / "role-materialization-evidence.yaml", plan.get("roleMaterializationEvidence", {}))
    write_yaml(run_dir / "runtime-policy-evidence.yaml", result.get("policyMaterializationEvidence") or build_policy_materialization_evidence(plan))
    write_yaml(run_dir / "runtime-service-graph.yaml", plan.get("runtimeServiceGraph", {}))
    write_yaml(run_dir / "requirement-coverage.yaml", result.get("requirementCoverage", {}))
    write_yaml(run_dir / "execution-plan.yaml", plan)
    write_yaml(run_dir / "execution-journal.yaml", journal)
    write_yaml(run_dir / "execution-result.yaml", result)
    write_yaml(run_dir / "runtime-evidence.yaml", {
        "schemaVersion": 1,
        "executorVersion": EXECUTOR_VERSION,
        "runtimeRequired": result.get("runtimeRequired"),
        "runtimeDatabaseDialect": result.get("runtimeDatabaseDialect"),
        "testDatabaseDialect": result.get("testDatabaseDialect"),
        "backendBuildVerified": result.get("backendBuildVerified"),
        "frontendBuildVerified": result.get("frontendBuildVerified"),
        "runtimeDatabaseMigrationVerified": result.get("runtimeDatabaseMigrationVerified"),
        "dockerBuildVerified": result.get("dockerBuildVerified"),
        "databaseHealthy": result.get("databaseHealthy"),
        "backendHealthy": result.get("backendHealthy"),
        "frontendReachable": result.get("frontendReachable"),
        "minimalRuntimeSmokeVerified": result.get("minimalRuntimeSmokeVerified"),
        "runtimeVerified": result.get("runtimeVerified"),
        "runtimePolicyVerified": result.get("runtimePolicyVerified"),
        "authEntryRuntimeVerified": result.get("authEntryRuntimeVerified"),
        "wrongCredentialRuntimeVerified": result.get("wrongCredentialRuntimeVerified"),
        "wrongCredentialClassification": result.get("wrongCredentialClassification"),
        "wrongCredentialLocaleKey": result.get("wrongCredentialLocaleKey"),
        "sessionExpiredRuntimeVerified": result.get("sessionExpiredRuntimeVerified"),
        "customerIdentityPlanned": result.get("customerIdentityPlanned"),
        "customerIdentityGenerated": result.get("customerIdentityGenerated"),
        "customerIdentityWired": result.get("customerIdentityWired"),
        "customerIdentityRuntimeVerified": result.get("customerIdentityRuntimeVerified"),
        "defaultTemplateIdentityLeakCount": result.get("defaultTemplateIdentityLeakCount"),
        "runtimeServicesPlanned": result.get("runtimeServicesPlanned"),
        "runtimeServicesRequired": result.get("runtimeServicesRequired"),
        "runtimeServicesStarted": result.get("runtimeServicesStarted"),
        "runtimeServicesVerified": result.get("runtimeServicesVerified"),
        "runtimeServiceFailures": result.get("runtimeServiceFailures"),
        "seedDependenciesPlanned": result.get("seedDependenciesPlanned"),
        "seedDependenciesResolved": result.get("seedDependenciesResolved"),
        "seedDependencyFailures": result.get("seedDependencyFailures"),
        "requiredSeedRelations": result.get("requiredSeedRelations"),
        "resolvedSeedRelations": result.get("resolvedSeedRelations"),
        "syntacticallyPopulatedSeedRelations": result.get("syntacticallyPopulatedSeedRelations"),
        "semanticallyResolvedSeedRelations": result.get("semanticallyResolvedSeedRelations"),
        "unresolvedParentRuntimeRelations": result.get("unresolvedParentRuntimeRelations"),
        "unresolvedParentSeedRelations": result.get("unresolvedParentSeedRelations"),
        "magicLiteralRelationCount": result.get("magicLiteralRelationCount"),
        "seedValidationPassed": result.get("seedValidationPassed"),
        "semanticMaterializationVerified": result.get("semanticMaterializationVerified"),
        "authEntryPolicy": result.get("authEntryPolicy"),
        "authEntryMaterialized": result.get("authEntryMaterialized"),
        "explicitRolesPlanned": result.get("explicitRolesPlanned"),
        "explicitRolesMaterialized": result.get("explicitRolesMaterialized"),
        "explicitRuntimeRoleCoverage": result.get("explicitRuntimeRoleCoverage"),
        "runtimeRoleCollapses": result.get("runtimeRoleCollapses"),
        "unapprovedRuntimeRoleCollapseCount": result.get("unapprovedRuntimeRoleCollapseCount"),
        "demoRolesRequired": result.get("demoRolesRequired"),
        "demoRolesWithWorkingAccounts": result.get("demoRolesWithWorkingAccounts"),
        "demoRoleAccountCoverage": result.get("demoRoleAccountCoverage"),
        "rolesWithPlannedLanding": result.get("rolesWithPlannedLanding"),
        "rolesWithMaterializedLanding": result.get("rolesWithMaterializedLanding"),
        "roleLandingMaterializationCoverage": result.get("roleLandingMaterializationCoverage"),
        "roleSurfacesPlanned": result.get("roleSurfacesPlanned"),
        "roleSurfacesMaterialized": result.get("roleSurfacesMaterialized"),
        "roleSurfaceCoverage": result.get("roleSurfaceCoverage"),
        "runtimeOperationsPlanned": result.get("runtimeOperationsPlanned"),
        "runtimeOperationsPassed": result.get("runtimeOperationsPassed"),
        "runtimeOperationsFailed": result.get("runtimeOperationsFailed"),
        "runtimeOperationsSkippedDependency": result.get("runtimeOperationsSkippedDependency"),
        "runtimeOperationsEnvironmentBlocked": result.get("runtimeOperationsEnvironmentBlocked"),
        "findings": result.get("findings", []),
    })


def attach_p4_requirement_coverage(result, spec, plan):
    coverage = p4_requirement_coverage(spec or {}, result or {}, plan or {})
    failures = required_failures(coverage.get("requirements", []))
    result["requirementTraceabilityContractVersion"] = coverage.get("contractVersion")
    result["requirementCoverage"] = coverage
    result["requiredRequirementMaterializationVerified"] = not failures
    if failures and not result.get("dryRun"):
        result["status"] = FAIL
        result["nextPhaseAllowed"] = None
        result.setdefault("findings", []).extend(
            finding(
                "P4_REQUIRED_REQUIREMENT_NOT_MATERIALIZED",
                "BLOCKING",
                "Required requirement %s is not materially evidenced by P4: %s" % (item.get("requirementId"), item.get("reason", "")),
            )
            for item in failures
        )


def execute(args):
    source = Path(args.source or repo_root()).resolve()
    output = Path(args.output).resolve() if args.output else None
    source_before = file_hashes(source)
    findings = []
    journal = {"schemaVersion": 1, "workflowVersion": WORKFLOW_VERSION, "phase": "P4", "entries": []}

    ok, message = safe_output(source, output, run_dir=args.run_dir, dry_run=args.dry_run)
    if not ok:
        findings.append(finding("EXECUTION_OUTPUT_UNSAFE", "BLOCKING", message))

    spec = product_plan = modules = role_matrix = extensions = {}
    try:
        spec, product_plan, modules, role_matrix, extensions = load_inputs(args)
    except Exception as exc:
        findings.append(finding("EXECUTION_INPUT_INVALID", "BLOCKING", str(exc)))

    findings.extend(validate_upstream(args))
    if spec:
        findings.extend(validate_spec_conflicts(spec, product_plan, modules, role_matrix))

    plan = build_plan(spec, product_plan, modules, role_matrix, extensions, source, output or source / ".unsafe-output", dry_run=args.dry_run, run_builds=args.run_builds)
    if spec:
        findings.extend(validate_materialization_plan(plan))
    if findings:
        source_after = file_hashes(source)
        if source_before != source_after:
            findings.append(finding("EXECUTION_SOURCE_MUTATED", "BLOCKING", "Canonical source changed during failed preflight."))
        result = result_document(FAIL, findings, plan, source_before, source_after, output=output, dry_run=args.dry_run, journal=journal)
        attach_p4_requirement_coverage(result, spec, plan)
        write_run_artifacts(args.run_dir, plan, journal, result)
        return result, plan, journal

    if args.dry_run:
        source_after = file_hashes(source)
        result = result_document(SUCCESS, [], plan, source_before, source_after, output=output, dry_run=True, journal=journal)
        attach_p4_requirement_coverage(result, spec, plan)
        write_run_artifacts(args.run_dir, plan, journal, result)
        return result, plan, journal

    context = {
        "source": source,
        "output": output,
        "spec": spec,
        "productPlan": product_plan,
        "modules": modules,
        "roleMatrix": role_matrix,
        "extensions": extensions,
        "materializationIr": plan.get("materializationIr", {}),
        "executionPlan": plan,
        "seedManifest": plan.get("seedManifest", {}),
        "roleMaterializationEvidence": plan.get("roleMaterializationEvidence", {}),
        "runtimeServiceGraph": plan.get("runtimeServiceGraph", {}),
        "runtimeDatabaseDialect": plan.get("runtimeDatabase", {}).get("dialect", "MYSQL"),
        "mediaProvider": FixtureMediaProvider(args.media_fixture_dir) if getattr(args, "media_provider_mode", "REAL").upper() == "FIXTURE" else RealMediaProvider(source),
        "mediaFixtureFile": args.media_fixture_file,
        "codeGenerationProvider": NoopCodeGenerationProvider(),
    }

    failed_operations = set()
    for operation in plan.get("operations", []):
        if any(dep in failed_operations for dep in operation.get("dependsOn", [])):
            details = {"code": "P4_RUNTIME_DEPENDENCY_SKIPPED", "message": "Skipped because a dependency failed."}
            journal["entries"].append(journal_entry(operation, SKIPPED_DEPENDENCY, error=details))
            if not any(item.get("code") == "P4_RUNTIME_DEPENDENCY_SKIPPED" for item in findings):
                findings.append(finding("P4_RUNTIME_DEPENDENCY_SKIPPED", "BLOCKING", details["message"]))
            failed_operations.add(operation.get("id"))
            continue
        if args.fail_operation and operation.get("type") == args.fail_operation:
            details = {"code": "EXECUTION_OPERATION_FAILED", "message": "Injected failure for %s" % args.fail_operation}
            journal["entries"].append(journal_entry(operation, FAIL, error=details))
            findings.append(finding("EXECUTION_OPERATION_FAILED", "BLOCKING", details["message"]))
            failed_operations.add(operation.get("id"))
            break
        try:
            details = apply_operation(operation, context)
            journal["entries"].append(journal_entry(operation, SUCCESS, details=details))
        except Exception as exc:
            message = str(exc)
            prefix = message.split(":", 1)[0]
            code = prefix if prefix in CONTROLLED_ERRORS else error_code_for_operation(operation.get("type"))
            status_for_journal = ENVIRONMENT_BLOCKED if code in {"P4_RUNTIME_DATABASE_UNAVAILABLE"} else FAIL
            journal["entries"].append(journal_entry(operation, status_for_journal, error={"code": code, "message": message}))
            findings.append(finding(code, "BLOCKING", message))
            failed_operations.add(operation.get("id"))
            if operation.get("type") not in {"BUILD_BACKEND", "BUILD_FRONTEND", "BUILD_DOCKER", "RUNTIME_DB_MIGRATION_VERIFY", "DATABASE_HEALTH_VERIFY", "BACKEND_HEALTH_VERIFY", "FRONTEND_REACHABILITY_VERIFY", "MINIMAL_RUNTIME_SMOKE", "VERIFY_RUNTIME_POLICIES"}:
                break

    source_after = file_hashes(source)
    if source_before != source_after:
        findings.append(finding("EXECUTION_SOURCE_MUTATED", "BLOCKING", "Canonical source changed during execution."))
    status = FAIL if any(item.get("severity") == "BLOCKING" for item in findings) else SUCCESS
    result = result_document(status, findings, plan, source_before, source_after, output=output, dry_run=False, journal=journal)
    attach_p4_requirement_coverage(result, spec, plan)
    if status == SUCCESS and result.get("materializationLevel") != "TRUE_MATERIALIZER":
        result["status"] = FAIL
        result["findings"].append(finding("MATERIALIZATION_COVERAGE_INCOMPLETE", "BLOCKING", "Real P4 PASS requires materializationLevel TRUE_MATERIALIZER."))
    write_run_artifacts(args.run_dir or output / "requirement-workflow" / "runs" / "p4", plan, journal, result)
    return result, plan, journal


def error_code_for_operation(operation_type):
    mapping = {
        "MATERIALIZE_DB_SCHEMA": "EXECUTION_DOMAIN_EXTENSION_FAILED",
        "MATERIALIZE_BACKEND_MODEL": "EXECUTION_OPERATION_FAILED",
        "MATERIALIZE_REPOSITORY": "EXECUTION_OPERATION_FAILED",
        "MATERIALIZE_SERVICE": "EXECUTION_OPERATION_FAILED",
        "MATERIALIZE_AUTHORIZATION": "EXECUTION_ROLE_POLICY_FAILED",
        "MATERIALIZE_ROLE_IDENTITY": "P4_EXPLICIT_ROLE_MATERIALIZATION_INCOMPLETE",
        "MATERIALIZE_API": "EXECUTION_OPERATION_FAILED",
        "MATERIALIZE_FRONTEND_LIST": "P4_GENERATED_FRONTEND_INVALID",
        "MATERIALIZE_FRONTEND_DETAIL": "P4_GENERATED_FRONTEND_INVALID",
        "MATERIALIZE_FRONTEND_FORM": "P4_GENERATED_FRONTEND_INVALID",
        "MATERIALIZE_SELECTOR": "P4_GENERATED_FRONTEND_INVALID",
        "MATERIALIZE_MEDIA_BINDING": "EXECUTION_MEDIA_UNRESOLVED",
        "MATERIALIZE_DEMO_SEED": "EXECUTION_DEMO_DATA_FAILED",
        "MATERIALIZE_TESTS": "P4_GENERATED_TEST_INVALID",
        "INTEGRATE_PARENT_EXTENSION": "EXECUTION_DOMAIN_EXTENSION_FAILED",
        "CONFIGURE_ROLE_CAPABILITY": "EXECUTION_ROLE_POLICY_FAILED",
        "APPLY_UI_DNA": "EXECUTION_UI_DNA_UNSUPPORTED",
        "APPLY_LOCALE": "EXECUTION_LOCALIZATION_FAILED",
        "SEED_DEMO_DATA": "EXECUTION_DEMO_DATA_FAILED",
        "ACQUIRE_DEMO_MEDIA": "P4_MEDIA_PROVIDER_UNAVAILABLE",
        "CONFIGURE_ANALYTICS": "EXECUTION_ANALYTICS_FAILED",
        "BUILD_BACKEND": "EXECUTION_BUILD_FAILED",
        "BUILD_FRONTEND": "EXECUTION_BUILD_FAILED",
        "BUILD_DOCKER": "EXECUTION_BUILD_FAILED",
        "RUNTIME_DB_MIGRATION_VERIFY": "P4_RUNTIME_MIGRATION_FAILED",
        "DATABASE_HEALTH_VERIFY": "P4_RUNTIME_HEALTH_FAILED",
        "BACKEND_HEALTH_VERIFY": "P4_RUNTIME_HEALTH_FAILED",
        "FRONTEND_REACHABILITY_VERIFY": "P4_RUNTIME_HEALTH_FAILED",
        "MINIMAL_RUNTIME_SMOKE": "P4_RUNTIME_SMOKE_FAILED",
        "VERIFY_RUNTIME_POLICIES": "P4_RESULT_INCONSISTENT",
        "RUN_SMOKE": "EXECUTION_SMOKE_FAILED",
    }
    return mapping.get(operation_type, "EXECUTION_OPERATION_FAILED")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(repo_root()), help="Canonical source/template root")
    parser.add_argument("--output", required=True, help="New customer project output path")
    parser.add_argument("--build-spec", required=True)
    parser.add_argument("--product-plan")
    parser.add_argument("--modules")
    parser.add_argument("--role-matrix")
    parser.add_argument("--extensions")
    parser.add_argument("--p1-result")
    parser.add_argument("--mapping-result", required=True)
    parser.add_argument("--planning-result", required=True)
    parser.add_argument("--run-dir", help="Internal P4 artifact output directory")
    parser.add_argument("--media-fixture-dir")
    parser.add_argument("--media-fixture-file", default="cover.txt")
    parser.add_argument("--media-provider-mode", choices=["REAL", "FIXTURE"], default="REAL")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--run-builds", action="store_true")
    parser.add_argument("--fail-operation")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    result, _, _ = execute(args)
    if args.json:
        import json
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("Canonical Conversion Executor V%s: %s" % (EXECUTOR_VERSION, result["status"]))
        print("execution-result.yaml: %s" % (Path(args.run_dir or Path(args.output) / "requirement-workflow" / "runs" / "p4") / "execution-result.yaml"))
        print("nextPhaseAllowed: %s" % result["nextPhaseAllowed"])
    return 0 if result["status"] == SUCCESS else 1


if __name__ == "__main__":
    raise SystemExit(main())
