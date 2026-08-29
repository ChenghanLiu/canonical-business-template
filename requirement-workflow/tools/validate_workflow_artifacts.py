#!/usr/bin/env python3
"""Validate Canonical Conversion Workflow V1 artifacts.

This is a contract validator, not an orchestrator. It validates schema shape,
cross-artifact consistency, phase transitions, and repair routing for the V1
workflow artifacts.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - exercised when PyYAML is absent
    yaml = None


PHASE_ORDER = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
ARTIFACT_SCHEMAS = {
    "customer-requirements.yaml": "customer-requirements.schema.yaml",
    "canonical-mapping.yaml": "canonical-mapping.schema.yaml",
    "role-capability-matrix.yaml": "role-capability-matrix.schema.yaml",
    "module-selection.yaml": "module-selection.schema.yaml",
    "domain-extension-plan.yaml": "domain-extension-plan.schema.yaml",
    "canonical-escape-plan.yaml": "canonical-escape-plan.schema.yaml",
    "mapping-result.yaml": "mapping-result.schema.yaml",
    "product-plan.yaml": "product-plan.schema.yaml",
    "customer-build-spec.yaml": "customer-build-spec.schema.yaml",
    "planning-result.yaml": "planning-result.schema.yaml",
    "execution-plan.yaml": "execution-plan.schema.yaml",
    "execution-journal.yaml": "execution-journal.schema.yaml",
    "execution-result.yaml": "execution-result.schema.yaml",
    "validation-static.yaml": "validation-result.schema.yaml",
    "validation-runtime.yaml": "validation-result.schema.yaml",
    "human-acceptance.yaml": "human-acceptance.schema.yaml",
    "delivery-manifest.yaml": "delivery-manifest.schema.yaml",
    "invalid-manifest.yaml": "delivery-manifest.schema.yaml",
    "customer-requirements-invalid.yaml": "customer-requirements.schema.yaml",
    "role-capability-matrix-invalid.yaml": "role-capability-matrix.schema.yaml",
    "product-plan-disabled-surface.yaml": "product-plan.schema.yaml",
}
REQUIRED_COMPLETE_ARTIFACTS = [
    "customer-requirements.yaml",
    "canonical-mapping.yaml",
    "role-capability-matrix.yaml",
    "product-plan.yaml",
    "customer-build-spec.yaml",
    "validation-static.yaml",
    "validation-runtime.yaml",
    "human-acceptance.yaml",
]
CONTROLLED_STATUSES = {
    "NOT_STARTED",
    "READY",
    "IN_PROGRESS",
    "PASS",
    "FAIL",
    "MANUAL_REVIEW_REQUIRED",
    "BLOCKED",
    "WARNING",
    "SKIPPED",
    "SKIPPED_NOT_APPLICABLE",
    "PROJECTED",
    "PROJECTED_MATERIALIZED",
    "GENERATED",
    "SKIPPED_DEPENDENCY",
    "ENVIRONMENT_BLOCKED",
    "APPROVED",
    "APPROVED_WITH_NOTES",
    "REJECTED",
    "ENABLED",
    "DISABLED",
    "DOMAIN_ADAPTED",
    "NEW_STANDARD_BUSINESS_CODE",
    "ENABLED_CONFIGURED",
    "REQUIRED",
    "ASSUMED",
    "ASSUMED_BY_POLICY",
    "OPTIONAL",
    "UNRESOLVED",
    "HUMAN_DECISION_REQUIRED",
    "CONFLICT",
    "IMPLEMENTATION_DEVIATION_BY_POLICY",
    "CUSTOMER_DELIVERY_READY",
    "DEMO_SHOWCASE",
    "CUSTOMER_SOURCE",
    "PUBLIC_REPOSITORY",
    "NOT_APPLICABLE",
    "P4",
    "P5",
}
CONTROLLED_SEVERITIES = {"INFO", "WARNING", "BLOCKING", "HUMAN_REQUIRED"}


def load_yaml(path):
    path = Path(path)
    if yaml is not None:
        with path.open("r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
        return data or {}
    command = [
        "ruby",
        "-ryaml",
        "-rjson",
        "-e",
        "puts JSON.generate(YAML.load_file(ARGV[0]))",
        str(path),
    ]
    try:
        result = subprocess.run(command, check=True, universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit("PyYAML is not installed and Ruby YAML fallback failed for %s" % path) from exc
    return json.loads(result.stdout or "{}") or {}


def finding(code, severity, message, path=None):
    item = {"code": code, "severity": severity, "message": message}
    if path:
        item["path"] = str(path)
    return item


def repo_root_from_tool():
    return Path(__file__).resolve().parents[2]


def schema_dir(root):
    return root / "requirement-workflow" / "schemas"


def workflow_manifest(root):
    return root / "requirement-workflow" / "workflow" / "canonical-conversion-v1.yaml"


def validate_required_top_level(data, schema_data, path):
    findings = []
    required = schema_data.get("schema", {}).get("requiredTopLevel", [])
    for key in required:
        if key not in data:
            findings.append(finding("SCHEMA_REQUIRED_FIELD_MISSING", "BLOCKING", f"Missing top-level field: {key}", path))
    return findings


def validate_item_required(data, schema_data, path):
    findings = []
    fields = schema_data.get("schema", {}).get("fields", {})
    for key, spec in fields.items():
        if not isinstance(spec, dict) or "itemRequired" not in spec or key not in data:
            continue
        if not isinstance(data[key], list):
            findings.append(finding("SCHEMA_LIST_EXPECTED", "BLOCKING", f"{key} must be a list", path))
            continue
        for index, item in enumerate(data[key]):
            if not isinstance(item, dict):
                findings.append(finding("SCHEMA_ITEM_MAP_EXPECTED", "BLOCKING", f"{key}[{index}] must be a map", path))
                continue
            for required_key in spec["itemRequired"]:
                if required_key not in item:
                    findings.append(finding("SCHEMA_ITEM_FIELD_MISSING", "BLOCKING", f"{key}[{index}] missing {required_key}", path))
    return findings


def contains_forbidden_value(value, forbidden):
    if isinstance(value, dict):
        return any(contains_forbidden_value(v, forbidden) for v in value.values())
    if isinstance(value, list):
        return any(contains_forbidden_value(v, forbidden) for v in value)
    if isinstance(value, str):
        return any(term in value for term in forbidden)
    return False


def validate_controlled_values(data, path):
    findings = []

    def is_business_seed_value(trail):
        return len(trail) >= 2 and trail[-2] == "values" and "seedManifest" in trail

    def walk(value, trail):
        if isinstance(value, dict):
            for key, child in value.items():
                child_trail = trail + [str(key)]
                if key == "status" and isinstance(child, str) and not is_business_seed_value(child_trail) and child not in CONTROLLED_STATUSES:
                    findings.append(finding("UNKNOWN_STATUS", "BLOCKING", f"Unknown status: {child} at {'.'.join(child_trail)}", path))
                if key == "severity" and isinstance(child, str) and child not in CONTROLLED_SEVERITIES:
                    findings.append(finding("UNKNOWN_SEVERITY", "BLOCKING", f"Unknown severity: {child} at {'.'.join(child_trail)}", path))
                walk(child, child_trail)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, trail + [str(index)])

    walk(data, [])
    return findings


def validate_artifact(root, artifact_path):
    path = Path(artifact_path)
    schema_name = ARTIFACT_SCHEMAS.get(path.name)
    if not schema_name:
        return [finding("UNKNOWN_ARTIFACT_TYPE", "BLOCKING", f"No V1 schema mapping for {path.name}", path)]
    data = load_yaml(path)
    schema_data = load_yaml(schema_dir(root) / schema_name)
    findings = []
    if schema_name == "delivery-manifest.schema.yaml" and data.get("deliveryManifestVersion") == 2:
        findings.extend(validate_portable_delivery_manifest_values(data, schema_data, path))
        findings.extend(validate_controlled_values(data, path))
        return findings
    findings.extend(validate_required_top_level(data, schema_data, path))
    findings.extend(validate_item_required(data, schema_data, path))
    forbidden = schema_data.get("schema", {}).get("forbiddenValues", [])
    if forbidden and contains_forbidden_value(data, set(forbidden)):
        findings.append(finding("FORBIDDEN_PHASE_VALUE", "BLOCKING", f"Artifact contains value forbidden in {schema_name}", path))
    findings.extend(validate_controlled_values(data, path))
    if schema_name == "delivery-manifest.schema.yaml":
        findings.extend(validate_delivery_manifest_values(data, schema_data, path))
    if schema_name in {"canonical-mapping.schema.yaml", "role-capability-matrix.schema.yaml", "module-selection.schema.yaml", "domain-extension-plan.schema.yaml", "canonical-escape-plan.schema.yaml", "mapping-result.schema.yaml"}:
        findings.extend(validate_p2_artifact_values(data, schema_name, path, root))
    if schema_name in {"product-plan.schema.yaml", "customer-build-spec.schema.yaml", "planning-result.schema.yaml"}:
        findings.extend(validate_p3_artifact_values(data, schema_name, path, root))
    if schema_name in {"execution-plan.schema.yaml", "execution-journal.schema.yaml", "execution-result.schema.yaml"}:
        findings.extend(validate_p4_artifact_values(data, schema_name, path))
    return findings


def validate_p4_artifact_values(data, schema_name, path):
    findings = []
    allowed_ops = {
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
    }
    allowed_errors = {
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
    }
    if schema_name == "execution-plan.schema.yaml":
        for item in data.get("operations", []):
            if item.get("type") not in allowed_ops:
                findings.append(finding("EXECUTION_PLAN_INVALID", "BLOCKING", f"Unknown P4 operation: {item.get('type')}", path))
            trace = item.get("traceability", {})
            if not trace.get("sourceArtifactRefs"):
                findings.append(finding("EXECUTION_TRACEABILITY_MISSING", "BLOCKING", f"Operation {item.get('id')} lacks sourceArtifactRefs", path))
            if item.get("deterministic") is False and item.get("provider") is None:
                findings.append(finding("EXECUTION_PROVIDER_BOUNDARY_MISSING", "BLOCKING", f"Operation {item.get('id')} lacks provider boundary", path))
    if schema_name == "execution-journal.schema.yaml":
        for item in data.get("entries", []):
            if item.get("type") not in allowed_ops:
                findings.append(finding("EXECUTION_JOURNAL_INVALID", "BLOCKING", f"Unknown P4 journal operation: {item.get('type')}", path))
    if schema_name == "execution-result.schema.yaml":
        if data.get("status") not in {"PASS", "FAIL"}:
            findings.append(finding("UNKNOWN_STATUS", "BLOCKING", f"Invalid execution status: {data.get('status')}", path))
        if data.get("nextPhaseAllowed") not in {"P5", None}:
            findings.append(finding("PHASE_TRANSITION_INVALID", "BLOCKING", f"Invalid P4 nextPhaseAllowed: {data.get('nextPhaseAllowed')}", path))
        if data.get("materializationLevel") not in {"TRUE_MATERIALIZER", "PARTIAL_MATERIALIZER", "EXECUTION_FRAMEWORK_ONLY"}:
            findings.append(finding("EXECUTION_ERROR_UNCONTROLLED", "BLOCKING", f"Invalid materializationLevel: {data.get('materializationLevel')}", path))
        if data.get("projectedMaterializationLevel") and data.get("projectedMaterializationLevel") not in {"TRUE_MATERIALIZER", "PARTIAL_MATERIALIZER", "EXECUTION_FRAMEWORK_ONLY"}:
            findings.append(finding("EXECUTION_ERROR_UNCONTROLLED", "BLOCKING", f"Invalid projectedMaterializationLevel: {data.get('projectedMaterializationLevel')}", path))
        if data.get("status") == "FAIL" and data.get("dryRun") is False and data.get("materializationLevel") == "TRUE_MATERIALIZER":
            findings.append(finding("P4_MATERIALIZATION_EVIDENCE_INCOMPLETE", "BLOCKING", "Failed real execution cannot report TRUE_MATERIALIZER", path))
        if data.get("nextPhaseAllowed") == "P5" and data.get("runtimeVerified") is not True:
            findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "P5 handoff requires runtimeVerified=true", path))
        if data.get("nextPhaseAllowed") == "P5" and data.get("runtimePolicyVerified") is not True:
            findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "P5 handoff requires runtimePolicyVerified=true", path))
        if data.get("nextPhaseAllowed") == "P5" and data.get("semanticMaterializationVerified") is not True:
            findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "P5 handoff requires semanticMaterializationVerified=true", path))
        if data.get("nextPhaseAllowed") == "P5" and data.get("buildVerified") is not True:
            findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "P5 handoff requires buildVerified=true", path))
        if data.get("runtimeRequired") and data.get("dryRun") is False and data.get("status") == "PASS" and data.get("runtimeVerified") is not True:
            findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "Docker-backed P4 PASS requires runtimeVerified=true", path))
        if data.get("runtimeRequired") and data.get("dryRun") is False and data.get("status") == "PASS" and data.get("runtimePolicyVerified") is not True:
            findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "Docker-backed P4 PASS requires runtimePolicyVerified=true", path))
        if data.get("dryRun") is False and data.get("status") == "PASS":
            if data.get("authEntryPolicy") == "AUTH_FIRST" and data.get("authEntryRuntimeVerified") is not True:
                findings.append(finding("P4_AUTH_ENTRY_RUNTIME_MISMATCH", "BLOCKING", "AUTH_FIRST requires authEntryRuntimeVerified=true for real P4 PASS", path))
            if data.get("wrongCredentialClassification") not in {None, "SKIPPED_NOT_APPLICABLE", "BAD_CREDENTIALS"}:
                findings.append(finding("P4_BAD_CREDENTIALS_RUNTIME_MISMATCH", "BLOCKING", "Wrong credentials must classify as BAD_CREDENTIALS", path))
            if data.get("wrongCredentialClassification") == "SESSION_EXPIRED":
                findings.append(finding("P4_BAD_CREDENTIALS_RUNTIME_MISMATCH", "BLOCKING", "Wrong credential 401 cannot be reported as SESSION_EXPIRED", path))
            if data.get("sessionExpiredRuntimeVerified") is False and data.get("runtimeRequired"):
                findings.append(finding("P4_SESSION_EXPIRED_RUNTIME_MISMATCH", "BLOCKING", "Runtime session-expired classification evidence is required", path))
            if data.get("customerIdentityRuntimeVerified") is not True:
                findings.append(finding("P4_CUSTOMER_IDENTITY_NOT_MATERIALIZED", "BLOCKING", "Customer identity runtime verification is required", path))
            if (data.get("defaultTemplateIdentityLeakCount") or 0) > 0:
                findings.append(finding("P4_CUSTOMER_IDENTITY_NOT_MATERIALIZED", "BLOCKING", "Default template identity leaks must be zero", path))
        if data.get("status") == "PASS" and data.get("semanticMaterializationVerified") is False:
            findings.append(finding("P4_RESULT_INCONSISTENT", "BLOCKING", "P4 PASS requires semanticMaterializationVerified=true", path))
        if data.get("status") == "PASS":
            if data.get("descriptorOnlyRuntimeConceptCount") != 0:
                findings.append(finding("DESCRIPTOR_ONLY_MATERIALIZATION_PLAN", "BLOCKING", "P4 PASS requires descriptorOnlyRuntimeConceptCount=0", path))
            if data.get("supportingEntityMaterializationCoverage") != 1.0:
                findings.append(finding("MATERIALIZATION_COVERAGE_INCOMPLETE", "BLOCKING", "P4 PASS requires supportingEntityMaterializationCoverage=1.0", path))
            if data.get("domainExtensionMaterializationCoverage") != 1.0:
                findings.append(finding("MATERIALIZATION_COVERAGE_INCOMPLETE", "BLOCKING", "P4 PASS requires domainExtensionMaterializationCoverage=1.0", path))
            if data.get("explicitRolesPlanned", 0) and data.get("explicitRuntimeRoleCoverage") != 1.0:
                findings.append(finding("P4_EXPLICIT_ROLE_MATERIALIZATION_INCOMPLETE", "BLOCKING", "P4 PASS requires explicitRuntimeRoleCoverage=1.0", path))
            if data.get("unapprovedRuntimeRoleCollapseCount", 0):
                findings.append(finding("P4_UNAPPROVED_RUNTIME_ROLE_COLLAPSE", "BLOCKING", "P4 PASS forbids unapproved runtime role collapse", path))
            if data.get("demoRolesRequired", 0) and data.get("demoRoleAccountCoverage") != 1.0:
                findings.append(finding("P4_REQUIRED_DEMO_ROLE_ACCOUNT_MISSING", "BLOCKING", "P4 PASS requires demoRoleAccountCoverage=1.0", path))
            if data.get("rolesWithPlannedLanding", 0) and data.get("roleLandingMaterializationCoverage") != 1.0:
                findings.append(finding("P4_ROLE_LANDING_NOT_MATERIALIZED", "BLOCKING", "P4 PASS requires roleLandingMaterializationCoverage=1.0", path))
            if data.get("authEntryPolicy") == "AUTH_FIRST" and data.get("authEntryMaterialized") is not True:
                findings.append(finding("P4_AUTH_ENTRY_POLICY_NOT_MATERIALIZED", "BLOCKING", "P4 PASS requires authEntryMaterialized=true for AUTH_FIRST", path))
            if data.get("dryRun") is False and data.get("materializationLevel") != "TRUE_MATERIALIZER":
                findings.append(finding("MATERIALIZATION_COVERAGE_INCOMPLETE", "BLOCKING", "Real P4 PASS requires TRUE_MATERIALIZER", path))
        for item in data.get("findings", []):
            if item.get("code") not in allowed_errors:
                findings.append(finding("EXECUTION_ERROR_UNCONTROLLED", "BLOCKING", f"Uncontrolled P4 error code: {item.get('code')}", path))
    return findings


def validate_p3_artifact_values(data, schema_name, path, root):
    findings = []
    if schema_name == "product-plan.schema.yaml":
        ui = data.get("uiDna", {})
        enums = {
            "preset": {"SCIENTIFIC_INSTITUTIONAL", "INDUSTRIAL_SERVICE", "OUTDOOR_PREMIUM", "WARM_MARKETPLACE"},
            "palette": {"SCIENTIFIC_BLUE", "INDUSTRIAL_DARK", "OUTDOOR_ICE", "WARM_LIFESTYLE", "PREMIUM_NEUTRAL", "HEALTHCARE_CLEAN"},
            "homepageArchetype": {"INSTITUTIONAL", "MARKETPLACE", "PREMIUM_VISUAL", "SERVICE_FIRST", "EDITORIAL"},
            "heroArchetype": {"FULL_BLEED_MEDIA", "SPLIT_MEDIA", "SEARCH_HERO", "SERVICE_HERO", "EDITORIAL_HERO", "MINIMAL_HERO"},
            "listingArchetype": {"VISUAL_GRID", "SEARCH_DIRECTORY", "DENSE_LIST", "CATEGORY_EXPLORER", "SPLIT_LIST_DETAIL", "EDITORIAL_CARDS"},
            "detailArchetype": {"TECHNICAL_DETAIL", "PRODUCT_DETAIL", "SERVICE_DETAIL", "GALLERY_FIRST"},
            "authArchetype": {"MINIMAL", "SPLIT_MEDIA"},
            "mediaIntensity": {"LOW", "MEDIUM", "HIGH", "VERY_HIGH", "NONE"},
        }
        for key, allowed in enums.items():
            if ui.get(key) not in allowed:
                findings.append(finding("UI_DNA_INVALID", "BLOCKING", f"Invalid UI DNA {key}: {ui.get(key)}", path))
        media = data.get("mediaPlan", {})
        if media.get("generatedSyntheticImages") != 0:
            findings.append(finding("GENERATED_MEDIA_PLANNED", "BLOCKING", "generatedSyntheticImages must be 0", path))
        if ui.get("authArchetype") == "SPLIT_MEDIA" and not any(item.get("slot") == "AUTH_LOGIN_HERO" for item in media.get("opportunities", [])):
            findings.append(finding("MEDIA_PLAN_INSUFFICIENT", "BLOCKING", "SPLIT_MEDIA auth requires AUTH_LOGIN_HERO", path))
        text = json.dumps(data, ensure_ascii=False)
        for term in ["Controller.java", "Repository.java", "Vue component", "JPA query", "CSS grid", ".vue", ".java"]:
            if term in text:
                findings.append(finding("IMPLEMENTATION_LEAK", "BLOCKING", f"P4 leakage in P3 artifact: {term}", path))
    if schema_name == "planning-result.schema.yaml":
        if data.get("status") not in {"PASS", "MANUAL_REVIEW_REQUIRED", "FAIL"}:
            findings.append(finding("UNKNOWN_STATUS", "BLOCKING", f"Invalid planning status: {data.get('status')}", path))
        if data.get("nextPhaseAllowed") not in {"P4", None}:
            findings.append(finding("PHASE_TRANSITION_INVALID", "BLOCKING", f"Invalid P3 nextPhaseAllowed: {data.get('nextPhaseAllowed')}", path))
        if data.get("status") == "PASS":
            required_zero = [
                "roleLandingSemanticConflictCount",
                "terminologyDomainConflictCount",
                "mediaSemanticSpecificityIssueCount",
                "analyticsDomainConflictCount",
                "buildSpecLossCount",
                "deadSurfacePlanCount",
                "generatedMediaPlannedCount",
            ]
            for key in required_zero:
                if data.get(key) != 0:
                    findings.append(finding("P3_PASS_GATE_INVALID", "BLOCKING", f"P3 PASS requires {key}=0", path))
            for key in ["supportingEntityPreservationCoverage", "domainExtensionPreservationCoverage", "explicitRolePreservationCoverage"]:
                if data.get(key) != 1.0:
                    findings.append(finding("P3_PASS_GATE_INVALID", "BLOCKING", f"P3 PASS requires {key}=1.0", path))
    return findings


def validate_p2_artifact_values(data, schema_name, path, root):
    findings = []
    module_ids = known_module_ids(root)
    if schema_name == "canonical-mapping.schema.yaml":
        strategies = {"DIRECT_REUSE", "CONFIGURATION_RELABEL", "DOMAIN_EXTENSION", "CUSTOMER_SUPPORTING_ENTITY", "CANONICAL_ESCAPE_REQUIRED"}
        for item in data.get("requirementMappings", []):
            if item.get("classification") not in strategies:
                findings.append(finding("UNKNOWN_MAPPING_STRATEGY", "BLOCKING", f"Unknown mapping strategy: {item.get('classification')}", path))
            module = item.get("canonicalModule")
            if module and module not in module_ids:
                findings.append(finding("MODULE_REFERENCE_INVALID", "BLOCKING", f"Unknown Canonical module: {module}", path))
        text = json.dumps(data, ensure_ascii=False)
        for term in ["WARM_MARKETPLACE", "SCIENTIFIC_BLUE", "VISUAL_GRID", "SPLIT_MEDIA"]:
            if term in text:
                findings.append(finding("PRODUCT_PLANNING_LEAK", "BLOCKING", f"P3 vocabulary leak: {term}", path))
        for term in ["Controller.java", "Repository.java", "Vue component", "JPA query", ".vue", ".java"]:
            if term in text:
                findings.append(finding("IMPLEMENTATION_LEAK", "BLOCKING", f"P4 vocabulary leak: {term}", path))
    if schema_name == "role-capability-matrix.schema.yaml":
        for item in data.get("capabilities", []):
            if item.get("polarity") not in {"ALLOW", "DENY"}:
                findings.append(finding("ROLE_CAPABILITY_AMBIGUOUS", "BLOCKING", f"Invalid polarity: {item.get('polarity')}", path))
            if item.get("dataScope") not in {"OWN", "ASSIGNED", "ALL", "PUBLIC", "SCOPED"}:
                findings.append(finding("DATA_SCOPE_UNRESOLVED", "BLOCKING", f"Invalid data scope: {item.get('dataScope')}", path))
            if item.get("polarity") == "DENY" and item.get("visibleSurfaces"):
                findings.append(finding("DEAD_SURFACE", "BLOCKING", f"Denied capability exposes surface: {item.get('id')}", path))
    if schema_name == "module-selection.schema.yaml":
        for item in data.get("modules", []):
            if item.get("module") not in module_ids:
                findings.append(finding("MODULE_REFERENCE_INVALID", "BLOCKING", f"Unknown module in selection: {item.get('module')}", path))
            if item.get("status") not in {"ENABLED", "DISABLED", "NOT_APPLICABLE"}:
                findings.append(finding("UNKNOWN_STATUS", "BLOCKING", f"Invalid module selection status: {item.get('status')}", path))
    if schema_name == "domain-extension-plan.schema.yaml":
        for item in data.get("extensions", []):
            if item.get("parentCanonicalModule") not in module_ids:
                findings.append(finding("DOMAIN_EXTENSION_PARENT_INVALID", "BLOCKING", f"Unknown extension parent: {item.get('parentCanonicalModule')}", path))
        for item in data.get("supportingEntities", []):
            if item.get("referencedByCanonicalModule") not in module_ids:
                findings.append(finding("SUPPORTING_ENTITY_PARENT_INVALID", "BLOCKING", f"Unknown supporting entity parent: {item.get('referencedByCanonicalModule')}", path))
    if schema_name == "canonical-escape-plan.schema.yaml":
        for item in data.get("escapes", []):
            if not isinstance(item.get("blocking"), bool):
                findings.append(finding("CANONICAL_ESCAPE_REQUIRED", "BLOCKING", f"Escape blocking must be boolean: {item.get('requirementId')}", path))
    if schema_name == "mapping-result.schema.yaml":
        if data.get("status") not in {"PASS", "MANUAL_REVIEW_REQUIRED", "FAIL"}:
            findings.append(finding("UNKNOWN_STATUS", "BLOCKING", f"Invalid mapping-result status: {data.get('status')}", path))
        if data.get("nextPhaseAllowed") not in {"P3", None}:
            findings.append(finding("PHASE_TRANSITION_INVALID", "BLOCKING", f"Invalid P2 nextPhaseAllowed: {data.get('nextPhaseAllowed')}", path))
        if data.get("status") == "PASS" and data.get("explicitRoleCoverage") != 1.0:
            findings.append(finding("ROLE_COVERAGE_INCOMPLETE", "BLOCKING", "P2 PASS requires explicitRoleCoverage 1.0", path))
        if data.get("status") == "PASS" and data.get("moduleMappingConflictCount") != 0:
            findings.append(finding("MAPPED_REQUIREMENT_USES_DISABLED_MODULE", "BLOCKING", "P2 PASS requires moduleMappingConflictCount 0", path))
    return findings


def known_module_ids(root):
    module_dir = Path(root) / "canonical-modules"
    ids = set()
    for path in module_dir.glob("*/module.yaml"):
        data = load_yaml(path)
        if data.get("moduleId"):
            ids.add(data["moduleId"])
    return ids


def validate_delivery_manifest_values(data, schema_data, path):
    findings = []
    vocab = set(schema_data.get("schema", {}).get("classificationVocabulary", []))
    modes = set(schema_data.get("schema", {}).get("deliveryModes", []))
    mode = data.get("delivery", {}).get("mode")
    if mode and mode not in modes:
        findings.append(finding("INVALID_DELIVERY_MANIFEST", "BLOCKING", f"Invalid delivery mode: {mode}", path))
    for index, item in enumerate(data.get("artifacts", [])):
        classification = item.get("classification")
        if classification not in vocab:
            findings.append(finding("INVALID_DELIVERY_MANIFEST", "BLOCKING", f"Invalid artifact classification at {index}: {classification}", path))
        if not isinstance(item.get("include"), bool):
            findings.append(finding("INVALID_DELIVERY_MANIFEST", "BLOCKING", f"Artifact {index} include must be boolean", path))
        if item.get("runtimeDependency") is True and item.get("include") is False:
            findings.append(finding("DELIVERY_RUNTIME_DEPENDENCY_MISSING", "BLOCKING", f"Runtime dependency excluded: {item.get('path')}", path))
    return findings


def validate_portable_delivery_manifest_values(data, schema_data, path):
    findings = []
    portable = schema_data.get("schema", {}).get("portableManifestV2", {})
    for key in portable.get("requiredTopLevel", []):
        if key not in data:
            findings.append(finding("SCHEMA_REQUIRED_FIELD_MISSING", "BLOCKING", f"Missing top-level field: {key}", path))
    artifacts = data.get("artifacts")
    if not isinstance(artifacts, list):
        findings.append(finding("SCHEMA_LIST_EXPECTED", "BLOCKING", "artifacts must be a list", path))
        return findings
    required = portable.get("artifactItemRequired", [])
    for index, item in enumerate(artifacts):
        if not isinstance(item, dict):
            findings.append(finding("SCHEMA_ITEM_MAP_EXPECTED", "BLOCKING", f"artifacts[{index}] must be a map", path))
            continue
        for key in required:
            if key not in item:
                findings.append(finding("SCHEMA_ITEM_FIELD_MISSING", "BLOCKING", f"artifacts[{index}] missing {key}", path))
        rel_path = item.get("relativePath")
        if isinstance(rel_path, str):
            if rel_path.startswith("/") or re_windows_absolute_path(rel_path):
                findings.append(finding("PORTABLE_MANIFEST_ABSOLUTE_PATH", "BLOCKING", f"Artifact path must be relative: {rel_path}", path))
            if ".." in Path(rel_path).parts:
                findings.append(finding("PORTABLE_MANIFEST_PARENT_TRAVERSAL", "BLOCKING", f"Artifact path must not traverse parents: {rel_path}", path))
        sha = item.get("sha256")
        if isinstance(sha, str) and not re_sha256(sha):
            findings.append(finding("PORTABLE_MANIFEST_INVALID_HASH", "BLOCKING", f"Artifact {index} has invalid sha256", path))
    if contains_forbidden_value(data, set(portable.get("forbiddenValues", []))):
        findings.append(finding("PORTABLE_MANIFEST_INTERNAL_REFERENCE", "BLOCKING", "Portable manifest contains forbidden internal/local reference", path))
    return findings


def re_windows_absolute_path(value):
    return len(value) > 2 and value[1:3] in {":\\", ":/"} and value[0].isalpha()


def re_sha256(value):
    if len(value) != 64:
        return False
    return all(char in "0123456789abcdefABCDEF" for char in value)


def validate_manifest(root):
    path = workflow_manifest(root)
    data = load_yaml(path)
    findings = []
    phase_ids = [phase.get("id") for phase in data.get("phases", [])]
    if phase_ids != PHASE_ORDER:
        findings.append(finding("PHASE_ORDER_INVALID", "BLOCKING", f"Expected {PHASE_ORDER}, found {phase_ids}", path))
    required_phase_fields = [
        "id",
        "name",
        "purpose",
        "inputs",
        "outputs",
        "entryConditions",
        "exitGates",
        "failureClasses",
        "repairOwner",
        "allowedNextPhases",
    ]
    for phase in data.get("phases", []):
        for key in required_phase_fields:
            if key not in phase:
                findings.append(finding("PHASE_FIELD_MISSING", "BLOCKING", f"{phase.get('id')} missing {key}", path))
    retry = data.get("workflow", {}).get("retryPolicy", {})
    if retry.get("maxAutomaticRepairIterations") != 3:
        findings.append(finding("RETRY_POLICY_INVALID", "BLOCKING", "maxAutomaticRepairIterations must be 3", path))
    return findings


def validate_cross_artifacts(fixture_dir):
    fixture = Path(fixture_dir)
    findings = []
    customer_path = fixture / "customer-requirements.yaml"
    mapping_path = fixture / "canonical-mapping.yaml"
    role_path = fixture / "role-capability-matrix.yaml"
    product_path = fixture / "product-plan.yaml"
    build_path = fixture / "customer-build-spec.yaml"

    customer = load_yaml(customer_path) if customer_path.exists() else {}
    mapping = load_yaml(mapping_path) if mapping_path.exists() else {}
    role_matrix = load_yaml(role_path) if role_path.exists() else {}
    product = load_yaml(product_path) if product_path.exists() else {}
    build = load_yaml(build_path) if build_path.exists() else {}

    customer_roles = {role.get("id") for role in customer.get("actors", [])}
    matrix_roles = {role.get("id") for role in role_matrix.get("roles", [])}
    for capability in role_matrix.get("capabilities", []):
        role = capability.get("role")
        if role not in customer_roles or role not in matrix_roles:
            findings.append(finding("ROLE_REFERENCE_MISMATCH", "BLOCKING", f"Capability {capability.get('id')} references unknown role {role}", role_path))

    requirement_ids = set()
    for capability in customer.get("capabilities", []):
        requirement_ids.update(capability.get("requirementIds", []))
    for workflow in customer.get("workflows", []):
        requirement_ids.update(workflow.get("requirementIds", []))
    mapped_ids = {item.get("requirementId") for item in mapping.get("requirementMappings", [])}
    trace_requirements = mapping.get("traceabilityContract", {}).get("requirements", [])
    mapping_ids = {item.get("mappingId") for item in mapping.get("requirementMappings", []) if item.get("mappingId")}
    accounted_ids = p2_accounted_requirement_ids(trace_requirements, mapped_ids, mapping_ids)
    missing = sorted(req for req in requirement_ids if req and req not in mapped_ids and req not in accounted_ids)
    for req in missing:
        findings.append(finding("UNMAPPED_REQUIREMENT", "BLOCKING", f"Requirement {req} is not mapped", mapping_path))

    disabled_modules = {module.get("id") for module in mapping.get("modules", []) if module.get("status") == "DISABLED"}
    for nav in product.get("navigation", []):
        if nav.get("module") in disabled_modules:
            findings.append(finding("DISABLED_MODULE_SURFACE", "BLOCKING", f"Navigation route {nav.get('route')} uses disabled module {nav.get('module')}", product_path))
    for chart in product.get("analyticsPlan", {}).get("charts", []):
        if chart.get("sourceModule") in disabled_modules:
            findings.append(finding("DISABLED_MODULE_CHART", "BLOCKING", f"Chart {chart.get('id')} uses disabled module {chart.get('sourceModule')}", product_path))

    if product.get("uiDna", {}).get("mediaIntensity") == "HIGH":
        opportunities = product.get("mediaPlan", {}).get("opportunities", [])
        if not opportunities:
            findings.append(finding("HIGH_MEDIA_WITHOUT_OPPORTUNITIES", "BLOCKING", "HIGH media intensity requires media opportunities", product_path))
    generated = product.get("mediaPlan", {}).get("generatedSyntheticImages")
    if generated not in (0, None):
        findings.append(finding("GENERATED_DEMO_IMAGE", "BLOCKING", "generatedSyntheticImages must be 0", product_path))

    build_sources = build.get("sources", {})
    for key in ["customerRequirements", "canonicalMapping", "roleCapabilityMatrix", "productPlan"]:
        if build and key not in build_sources:
            findings.append(finding("BUILD_SPEC_SOURCE_MISSING", "BLOCKING", f"customer-build-spec missing source {key}", build_path))
    return findings


def validate_p2_directory(root, p2_dir, p1_path=None):
    p2 = Path(p2_dir)
    findings = validate_manifest(root)
    required = [
        "canonical-mapping.yaml",
        "role-capability-matrix.yaml",
        "module-selection.yaml",
        "domain-extension-plan.yaml",
        "canonical-escape-plan.yaml",
        "mapping-result.yaml",
    ]
    for name in required:
        path = p2 / name
        if not path.exists():
            findings.append(finding("ARTIFACT_MISSING", "BLOCKING", f"Missing P2 artifact {name}", path))
        else:
            findings.extend(validate_artifact(root, path))
    if p1_path and Path(p1_path).exists():
        customer = load_yaml(p1_path)
        mapping = load_yaml(p2 / "canonical-mapping.yaml") if (p2 / "canonical-mapping.yaml").exists() else {}
        role_matrix = load_yaml(p2 / "role-capability-matrix.yaml") if (p2 / "role-capability-matrix.yaml").exists() else {}
        module_selection = load_yaml(p2 / "module-selection.yaml") if (p2 / "module-selection.yaml").exists() else {}
        extension_plan = load_yaml(p2 / "domain-extension-plan.yaml") if (p2 / "domain-extension-plan.yaml").exists() else {}
        escape_plan = load_yaml(p2 / "canonical-escape-plan.yaml") if (p2 / "canonical-escape-plan.yaml").exists() else {}
        findings.extend(validate_p2_cross_artifacts(root, customer, mapping, role_matrix, module_selection, extension_plan, escape_plan, p2))
    return findings


def validate_p3_directory(root, p3_dir, p2_modules=None, p2_role_matrix=None):
    p3 = Path(p3_dir)
    findings = validate_manifest(root)
    required = ["product-plan.yaml", "customer-build-spec.yaml", "planning-result.yaml"]
    for name in required:
        path = p3 / name
        if not path.exists():
            findings.append(finding("ARTIFACT_MISSING", "BLOCKING", f"Missing P3 artifact {name}", path))
        else:
            findings.extend(validate_artifact(root, path))
    if (p3 / "product-plan.yaml").exists() and p2_modules and Path(p2_modules).exists():
        plan = load_yaml(p3 / "product-plan.yaml")
        modules = load_yaml(p2_modules)
        disabled = {item.get("module") for item in modules.get("modules", []) if item.get("status") == "DISABLED"}
        for nav in plan.get("navigation", []):
            if nav.get("module") in disabled:
                findings.append(finding("DISABLED_MODULE_SURFACE", "BLOCKING", f"P3 navigation uses disabled module {nav.get('module')}", p3 / "product-plan.yaml"))
        for chart in plan.get("analyticsPlan", {}).get("charts", []):
            if chart.get("sourceModule") in disabled:
                findings.append(finding("DISABLED_MODULE_SURFACE", "BLOCKING", f"P3 analytics uses disabled module {chart.get('sourceModule')}", p3 / "product-plan.yaml"))
    if (p3 / "product-plan.yaml").exists() and p2_role_matrix and Path(p2_role_matrix).exists():
        plan = load_yaml(p3 / "product-plan.yaml")
        role_matrix = load_yaml(p2_role_matrix)
        denials = {(item.get("role"), item.get("capability")) for item in role_matrix.get("capabilities", []) if item.get("polarity") == "DENY"}
        for landing in plan.get("roleLandingPages", []):
            if landing.get("role") == "ADMIN" and landing.get("landingType") == "ACCOUNT_CENTER" and ("ADMIN", "ORDER_CREATE_SELF") in denials:
                findings.append(finding("ROLE_LANDING_CONFLICT", "BLOCKING", "ADMIN denied customer order cannot land in Account Center", p3 / "product-plan.yaml"))
        p2_roles = {item.get("id") for item in role_matrix.get("roles", [])}
        p3_roles = {item.get("role") for item in plan.get("roleLandingPages", [])}
        if p2_roles - p3_roles:
            findings.append(finding("BUILD_SPEC_SEMANTIC_LOSS", "BLOCKING", f"P3 product plan dropped roles: {sorted(p2_roles - p3_roles)}", p3 / "product-plan.yaml"))
    return findings


def validate_p4_directory(root, p4_dir):
    p4 = Path(p4_dir)
    findings = validate_manifest(root)
    required = ["execution-plan.yaml", "execution-journal.yaml", "execution-result.yaml"]
    artifacts = {}
    for name in required:
        path = p4 / name
        if not path.exists():
            findings.append(finding("ARTIFACT_MISSING", "BLOCKING", f"Missing P4 artifact {name}", path))
        else:
            artifacts[name] = load_yaml(path)
            findings.extend(validate_artifact(root, path))
    plan_ops = [item.get("id") for item in artifacts.get("execution-plan.yaml", {}).get("operations", [])]
    journal_ops = [item.get("operationId") for item in artifacts.get("execution-journal.yaml", {}).get("entries", [])]
    for operation_id in journal_ops:
        if operation_id not in plan_ops:
            findings.append(finding("EXECUTION_JOURNAL_PLAN_MISMATCH", "BLOCKING", f"Journal references unknown operation {operation_id}", p4 / "execution-journal.yaml"))
    result = artifacts.get("execution-result.yaml", {})
    if result.get("dryRun") is False and result.get("runtimeRequired"):
        policy_path = p4 / "runtime-policy-evidence.yaml"
        if not policy_path.exists():
            findings.append(finding("ARTIFACT_MISSING", "BLOCKING", "Missing P4 runtime-policy-evidence.yaml for real runtime execution", policy_path))
    if result.get("status") == "PASS" and result.get("sourceUnchanged") is not True:
        findings.append(finding("EXECUTION_SOURCE_MUTATED", "BLOCKING", "P4 PASS requires sourceUnchanged true", p4 / "execution-result.yaml"))
    return findings


def validate_p2_cross_artifacts(root, customer, mapping, role_matrix, module_selection, extension_plan, escape_plan, p2):
    findings = []
    requirement_ids = set()
    for capability in customer.get("capabilities", []):
        requirement_ids.update(capability.get("requirementIds", []))
    for workflow in customer.get("workflows", []):
        requirement_ids.update(workflow.get("requirementIds", []))
    for item in customer.get("businessInvariants", []):
        if not isinstance(item, dict):
            continue
        if item.get("id"):
            requirement_ids.add(item["id"])
    mapped_ids = {item.get("requirementId") for item in mapping.get("requirementMappings", [])}
    trace_requirements = mapping.get("traceabilityContract", {}).get("requirements", [])
    mapping_ids = {item.get("mappingId") for item in mapping.get("requirementMappings", []) if item.get("mappingId")}
    accounted_ids = p2_accounted_requirement_ids(trace_requirements, mapped_ids, mapping_ids)
    for req in sorted(req for req in requirement_ids if req and req not in mapped_ids and req not in accounted_ids):
        findings.append(finding("UNMAPPED_REQUIREMENT", "BLOCKING", f"Requirement {req} is not mapped", p2 / "canonical-mapping.yaml"))
    selected = {item.get("module"): item.get("status") for item in module_selection.get("modules", [])}
    disabled = {module for module, status in selected.items() if status == "DISABLED"}
    for item in mapping.get("requirementMappings", []):
        if item.get("canonicalModule") in disabled:
            findings.append(finding("MAPPED_REQUIREMENT_USES_DISABLED_MODULE", "BLOCKING", f"Disabled module {item.get('canonicalModule')} is mapped", p2 / "canonical-mapping.yaml"))
    granted = {(item.get("role"), item.get("capability")) for item in role_matrix.get("capabilities", []) if item.get("polarity") == "ALLOW"}
    denied = {(item.get("role"), item.get("capability")) for item in role_matrix.get("capabilities", []) if item.get("polarity") == "DENY"}
    for role, capability in sorted(granted & denied):
        findings.append(finding("ROLE_CAPABILITY_CONFLICT", "BLOCKING", f"Role {role} both grants and denies {capability}", p2 / "role-capability-matrix.yaml"))
    escape_ids = {item.get("requirementId") for item in escape_plan.get("escapes", [])}
    for item in mapping.get("requirementMappings", []):
        if item.get("classification") == "CANONICAL_ESCAPE_REQUIRED" and item.get("requirementId") not in escape_ids:
            findings.append(finding("CANONICAL_ESCAPE_REQUIRED", "BLOCKING", f"Escape mapping lacks escape plan: {item.get('requirementId')}", p2 / "canonical-escape-plan.yaml"))
    module_ids = known_module_ids(root)
    for item in extension_plan.get("extensions", []):
        if item.get("parentCanonicalModule") not in module_ids:
            findings.append(finding("DOMAIN_EXTENSION_PARENT_INVALID", "BLOCKING", f"Unknown extension parent {item.get('parentCanonicalModule')}", p2 / "domain-extension-plan.yaml"))
    for item in extension_plan.get("supportingEntities", []):
        if item.get("referencedByCanonicalModule") not in module_ids:
            findings.append(finding("SUPPORTING_ENTITY_PARENT_INVALID", "BLOCKING", f"Unknown supporting entity parent {item.get('referencedByCanonicalModule')}", p2 / "domain-extension-plan.yaml"))
    return findings


def p2_accounted_requirement_ids(trace_requirements, mapped_ids, mapping_ids):
    accounted = set()
    for item in trace_requirements:
        if item.get("criticality") != "REQUIRED":
            continue
        state = item.get("state")
        rid = item.get("requirementId")
        if state in {"MAPPED", "DIRECTLY_MAPPED"} and rid in mapped_ids:
            accounted.add(rid)
        elif state == "ACCOUNTED_BY_PARENT_MAPPING" and (item.get("mappingId") in mapping_ids or item.get("parentRequirementId") in accounted):
            accounted.add(rid)
        elif state in {"CROSS_CUTTING_PASSTHROUGH", "NOT_APPLICABLE"}:
            accounted.add(rid)
    return accounted


def transition_allowed(root, current, next_phase):
    data = load_yaml(workflow_manifest(root))
    phases = {phase["id"]: phase for phase in data.get("phases", [])}
    if current not in phases:
        return False, f"Unknown current phase {current}"
    allowed = phases[current].get("allowedNextPhases", [])
    if next_phase not in allowed:
        return False, f"{current} cannot transition to {next_phase}; allowed: {allowed}"
    return True, f"{current} can transition to {next_phase}"


def repair_route(root, failure_class):
    data = load_yaml(workflow_manifest(root))
    routes = data.get("repairRouting", {})
    registry = data.get("failureClassRegistry", {})
    if failure_class in routes:
        return routes[failure_class]
    if failure_class in registry:
        return [registry[failure_class].get("defaultOwner")]
    return []


def validate_fixture(root, fixture_dir, require_complete=True):
    findings = validate_manifest(root)
    fixture = Path(fixture_dir)
    expected = REQUIRED_COMPLETE_ARTIFACTS if require_complete else [path.name for path in fixture.glob("*.yaml")]
    for name in expected:
        path = fixture / name
        if not path.exists():
            findings.append(finding("ARTIFACT_MISSING", "BLOCKING", f"Missing artifact {name}", path))
            continue
        findings.extend(validate_artifact(root, path))
    if require_complete:
        findings.extend(validate_cross_artifacts(fixture))
    return findings


def summarize(findings, extra=None):
    status = "FAIL" if any(item["severity"] in {"BLOCKING", "HUMAN_REQUIRED"} for item in findings) else "PASS"
    return {"status": status, "findings": findings, "extra": extra or {}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=str(repo_root_from_tool()), help="Canonical repository root")
    parser.add_argument("--fixture", help="Validate a complete fixture directory")
    parser.add_argument("--p2-dir", help="Validate a generated P2 output directory")
    parser.add_argument("--p3-dir", help="Validate a generated P3 output directory")
    parser.add_argument("--p4-dir", help="Validate a generated P4 output directory")
    parser.add_argument("--p1", help="Optional P1 customer-requirements.yaml for --p2-dir cross validation")
    parser.add_argument("--p2-modules", help="Optional P2 module-selection.yaml for --p3-dir cross validation")
    parser.add_argument("--p2-role-matrix", help="Optional P2 role-capability-matrix.yaml for --p3-dir cross validation")
    parser.add_argument("--artifact", help="Validate one artifact by filename/schema mapping")
    parser.add_argument("--transition", nargs=2, metavar=("CURRENT", "NEXT"), help="Validate phase transition")
    parser.add_argument("--repair", help="Return repair owner phase(s) for a failure class")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    args = parser.parse_args(argv)

    root = Path(args.repo).resolve()
    findings = []
    extra = {}

    if args.fixture:
        findings.extend(validate_fixture(root, Path(args.fixture), require_complete=True))
        extra["nextAllowablePhase"] = "P2"
    elif args.p2_dir:
        findings.extend(validate_p2_directory(root, Path(args.p2_dir), p1_path=args.p1))
        extra["nextAllowablePhase"] = "P3"
    elif args.p3_dir:
        findings.extend(validate_p3_directory(root, Path(args.p3_dir), p2_modules=args.p2_modules, p2_role_matrix=args.p2_role_matrix))
        extra["nextAllowablePhase"] = "P4"
    elif args.p4_dir:
        findings.extend(validate_p4_directory(root, Path(args.p4_dir)))
        extra["nextAllowablePhase"] = "P5"
    elif args.artifact:
        findings.extend(validate_manifest(root))
        findings.extend(validate_artifact(root, Path(args.artifact)))
    elif args.transition:
        ok, message = transition_allowed(root, args.transition[0], args.transition[1])
        if not ok:
            findings.append(finding("PHASE_TRANSITION_INVALID", "BLOCKING", message))
        extra["transition"] = message
    elif args.repair:
        route = repair_route(root, args.repair)
        if not route:
            findings.append(finding("REPAIR_ROUTE_UNKNOWN", "BLOCKING", f"No repair route for {args.repair}"))
        extra["repairRoute"] = route
    else:
        findings.extend(validate_manifest(root))

    result = summarize(findings, extra)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"Workflow artifact validation: {result['status']}")
        for item in findings:
            location = f" [{item['path']}]" if "path" in item else ""
            print(f"- {item['severity']} {item['code']}: {item['message']}{location}")
        for key, value in extra.items():
            print(f"{key}: {value}")
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
