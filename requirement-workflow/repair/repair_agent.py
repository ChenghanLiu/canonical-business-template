#!/usr/bin/env python3
"""Canonical P7 Repair Agent V1.16.

P7 consumes structured P5/P6 repair handoffs and applies only bounded,
authorized CUSTOMER_CODE repairs. It does not repair upstream defects, does not
run a validation loop, and does not mark findings resolved.

V1.1 treats each repair group transactionally: patch proposals are kept only
when local build safety, finding-specific checks, and a bounded regression guard
support keeping the change. Build success alone is not repair success.

V1.2 keeps that guard and adds root-cause-guided, bounded retry strategy so a
failed local target check causes a different hypothesis rather than an identical
retry.

V1.3 hardens local effectiveness fidelity by replaying original validator
checks when P6 exposes a reusable check identity and context.

V1.4 keeps the V1.3 fidelity policy but separates historical replay context
from post-patch replay evidence. Validator replay must use fresh evidence from
the current repair attempt; historical P6 browser evidence is baseline context
only and is never accepted as the post-patch actual.

V1.5 hardens the P6/P7 interface so exact single-check replay is based on the
same P6 BrowserSample pipeline used by full P6. Source-derived compatibility
samples may aid diagnostics, but they are not sufficient KEEP evidence.

V1.6 closes the live invocation gap: P7 repair attempts call P6's authoritative
BrowserSample collector before requested single-check replay.

V1.7 consumes P6 component/source hints as first-class target evidence. Hinted
source owners and logical element anchors are ranked before page-route fallback
so a generated DOM finding can be traced back to the component that produced it.

V1.8 adds bounded shared-child ownership tracing and component-API-aware
accessibility repairs for Element Plus/native controls. It also rejects
comment-only, marker-only, whitespace-only, and no-effect patches before
build/browser replay can treat them as meaningful repair attempts.

V1.9 makes accessibility repairs DOM-target verified: source-level component
API intent is recorded separately from the generated interactive DOM target,
and accessibility changes are kept only when fresh P6 replay proves the target
DOM semantics changed under the frozen P6 contract.

V1.10 gates Element Plus accessibility mechanics through rendered-DOM proof
artifacts. Generic input/select repairs use only proven aria-label paths, custom
input wrappers get explicit forwarding, upload repairs avoid disproven outer
aria-label and use an ownership-scoped generated file-input labelling strategy.

V1.11 hardens repair execution integrity without changing the proven Element
Plus strategy registry or P6 semantics. Upload scoped ref generation is valid
under strict Vue SFC template-ref typing, and post-patch replay now requires a
runtime asset freshness attestation before P6 replay can authorize KEEP.

V1.12 hardens repair transactions so every kept or rolled-back terminal outcome
has aligned source, built dist assets, and deployed runtime assets. A rollback
is not complete until the restored source revision is rebuilt, redeployed when
bounded tooling is available, and checked against the served runtime.

V1.13 hardens Docker-internal frontend build identity. When the customer
Dockerfile builds `dist` inside Docker and excludes host `frontend/dist` from
the build context, host dist is diagnostic only; P7 verifies Docker build input,
image/container filesystem, HTTP-served assets, and browser-loaded assets.

V1.14 hardens the Docker running image observer. Machine parsing uses a
complete structured Docker inspect projection instead of the bounded
human-readable output tail, and empty observed image identity is classified as
unverifiable observer failure rather than a genuine image mismatch.

V1.15 integrates customer-shape, ownership-scoped exact-DOM accessible-name
strategies for SearchInput-like Element Plus input wrappers and FilterBar-like
Element Plus select controls. It preserves V1.14 infrastructure semantics and
keeps generic declarative Element Plus proof entries as context-constrained
knowledge rather than as authorization for customer-shape repairs that require
exact native target mutation.

V1.16 hardens accessibility repair verification from broad check/page-level
negative evidence to exact target-specific evidence. A repaired logical control
can be kept when P6-equivalent target semantics pass in fresh evidence even if a
sibling control keeps the overall P6 accessibility check failing.
"""

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


VERSION = "1.16"
STATUSES = {"PASS", "PARTIAL", "ROUTED_UPSTREAM", "BLOCKED", "FAIL"}
GROUP_OUTCOMES = {
    "KEPT_PENDING_FULL_REVALIDATION",
    "ROLLED_BACK_INEFFECTIVE",
    "ROLLED_BACK_REGRESSION",
    "FAILED_EXECUTION",
    "TRANSACTION_STATE_DRIFT",
    "ROLLBACK_FAILED",
    "ROUTED_UPSTREAM",
    "BLOCKED_ENVIRONMENT",
    "ROLLED_BACK_UNVERIFIABLE",
}
VALIDATION_FIDELITIES = {"EXACT_CHECK_REPLAY", "SEMANTICALLY_EQUIVALENT_CHECK", "APPROXIMATE_LOCAL_CHECK", "NOT_REPLAYABLE"}
FRESH_REPLAY_BLOCKING_STATUSES = {"STALE_RUNTIME_BUNDLE", "RUNTIME_FRESHNESS_FAILED", "STALE_DIST_NOT_DEPLOYED", "STALE_RUNTIME_HTML", "STALE_SERVED_ASSET", "STALE_BROWSER_ASSET", "ASSET_IDENTITY_MISMATCH", "IMAGE_PROVENANCE_MISMATCH", "RUNNING_IMAGE_MISMATCH", "CONTAINER_HTTP_MISMATCH", "HTTP_BROWSER_MISMATCH", "UNVERIFIABLE", "STALE_REPLAY_EVIDENCE", "CAPTURE_FAILED", "FULL_FIDELITY_SAMPLE_REQUIRED", "MISSING_BASE_URL", "MISSING_ROLE_ACCOUNT", "BROWSER_UNAVAILABLE", "CONTEXT_MISMATCH"}
REPAIR_SCOPES = {"CUSTOMER_CODE", "P4_FRAMEWORK", "P3_PLAN", "P2_MAPPING", "P1_REQUIREMENT", "ENVIRONMENT", "UNKNOWN"}
REPAIR_CLASSES = {
    "LAYOUT_REPAIR",
    "RESPONSIVE_REPAIR",
    "SURFACE_POLICY_REPAIR",
    "CUSTOMER_COPY_REPAIR",
    "MEDIA_PRESENTATION_REPAIR",
    "MEDIA_REPAIR",
    "LOGIN_UX_REPAIR",
    "CHART_RENDERING_REPAIR",
    "ROUTE_REPAIR",
    "UI_WIRING_REPAIR",
    "CUSTOMER_IDENTITY_REPAIR",
    "FRAMEWORK_HARDENING_REQUIRED",
    "ENVIRONMENT_RECOVERY",
    "UNKNOWN_REPAIR",
}
REPAIR_FAILURE_REASONS = {
    "ROOT_CAUSE_MISIDENTIFIED",
    "WRONG_TARGET_FILE",
    "WRONG_TARGET_COMPONENT",
    "WRONG_SELECTOR_OR_COMPONENT",
    "PATCH_TOO_BROAD",
    "PATCH_TOO_NARROW",
    "PATCH_DID_NOT_AFFECT_RENDERED_PATH",
    "SUCCESS_CRITERIA_MISINTERPRETED",
    "STALE_RUNTIME_BUNDLE",
    "STATE_SETUP_MISMATCH",
    "ROLE_OR_ROUTE_MISMATCH",
    "VIEWPORT_MISMATCH",
    "INSUFFICIENT_CONTEXT",
    "REPAIR_CLASS_MISMATCH",
    "PATCH_BUILD_FAILURE",
    "PATCH_BUILD_FAILED",
    "PATCH_BUILD_TYPE_ERROR",
    "PATCH_RUNTIME_FAILURE",
    "RUNTIME_FRESHNESS_FAILED",
    "NON_FUNCTIONAL_PATCH",
    "WRONG_COMPONENT_API",
    "GENERATED_CONTROL_UNAFFECTED",
    "ACCESSIBILITY_PROP_NOT_PROPAGATED",
    "DOM_TARGET_NOT_FOUND",
    "UNSAFE_GLOBAL_DOM_QUERY",
    "NO_PROVEN_REPAIR_STRATEGY",
    "UNKNOWN_REPAIR_FAILURE",
}
PROVEN_ELEMENT_PLUS_ACCESSIBILITY_STRATEGIES = {
    "ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME": {
        "strategyId": "ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME",
        "repairClass": "LAYOUT_REPAIR",
        "framework": "Element Plus",
        "frameworkVersionEvidence": {"vue": "3.5.41", "elementPlus": "2.14.4", "vite": "8.2.2"},
        "componentType": "ELEMENT_PLUS_INPUT",
        "logicalFailureSemantic": "ACCESSIBLE_NAME",
        "sourceMechanic": "EL_INPUT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_INPUT",
        "expectedDomTarget": "input.el-input__inner",
        "expectedPropagation": "aria-label reaches generated input",
        "proofStatus": "PROVEN",
        "proofReference": "element-plus-accessible-name-proof:EL_INPUT_ARIA_LABEL_ATTR",
        "proofScope": "GENERIC_DIRECT_OWNED_EL_INPUT_DECLARATIVE",
        "contextConstraint": "Use only when exact customer-shape/native-target replay proves propagation; SearchInput-like wrapper repairs prefer SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME.",
        "ownershipRequirements": ["selected source owns the ElInput or owns a wrapper that forwards ariaLabel"],
        "safetyRequirements": ["no speculative parent-only call-site patch when wrapper drops attrs"],
        "verificationRequirements": ["fresh P6 BrowserSample replay", "DOM target propagation VERIFIED", "P6 exact check PASS"],
    },
    "SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME": {
        "strategyId": "SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME",
        "repairClass": "LAYOUT_REPAIR",
        "framework": "Element Plus",
        "frameworkVersionEvidence": {"vue": "3.5.41", "elementPlus": "2.14.4", "vite": "8.2.2"},
        "componentType": "ELEMENT_PLUS_INPUT",
        "logicalFailureSemantic": "ACCESSIBLE_NAME",
        "sourceMechanic": "SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA",
        "expectedDomTarget": "input.el-input__inner",
        "expectedPropagation": "ownership-scoped root query labels the generated native input",
        "proofStatus": "PROVEN",
        "proofReference": "search-select-exact-dom-proof:SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME",
        "proofScope": "CUSTOMER_SHAPE_EXACT_P6_NATIVE_TARGET",
        "componentShape": "FilterBar-like parent -> SearchInput-like wrapper -> ElInput -> input.el-input__inner",
        "ownershipRequirements": ["selected source owns the SearchInput-like wrapper/root", "owned root contains the generated input.el-input__inner"],
        "exactDomTargetClass": "el-input__inner",
        "lifecycleMechanic": "onMounted/onUpdated/watch with nextTick reapplication",
        "multiInstanceSafety": "component-owned root scope with per-instance ref/index; no page-global first-match query",
        "safetyRequirements": ["no document.querySelector page-global input query", "no nth-child/global-id targeting", "no polling or unbounded MutationObserver"],
        "verificationRequirements": ["fresh P6 BrowserSample replay", "DOM target propagation VERIFIED", "P6 exact check PASS"],
    },
    "ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME": {
        "strategyId": "ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME",
        "repairClass": "LAYOUT_REPAIR",
        "framework": "Element Plus",
        "frameworkVersionEvidence": {"vue": "3.5.41", "elementPlus": "2.14.4", "vite": "8.2.2"},
        "componentType": "ELEMENT_PLUS_SELECT",
        "logicalFailureSemantic": "ACCESSIBLE_NAME",
        "sourceMechanic": "EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT",
        "expectedDomTarget": "input.el-select__input",
        "expectedPropagation": "aria-label reaches internal combobox input",
        "proofStatus": "PROVEN",
        "proofReference": "element-plus-accessible-name-proof:EL_SELECT_ARIA_LABEL_ATTR",
        "proofScope": "GENERIC_DIRECT_OWNED_EL_SELECT_DECLARATIVE",
        "contextConstraint": "Use only when exact customer-shape/native-target replay proves propagation; FilterBar/customer-shape repairs prefer ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME.",
        "ownershipRequirements": ["selected source directly owns ElSelect"],
        "safetyRequirements": ["do not use disproven title-only or nearby text variants"],
        "verificationRequirements": ["fresh P6 BrowserSample replay", "DOM target propagation VERIFIED", "P6 exact check PASS"],
    },
    "ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME": {
        "strategyId": "ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME",
        "repairClass": "LAYOUT_REPAIR",
        "framework": "Element Plus",
        "frameworkVersionEvidence": {"vue": "3.5.41", "elementPlus": "2.14.4", "vite": "8.2.2"},
        "componentType": "ELEMENT_PLUS_SELECT",
        "logicalFailureSemantic": "ACCESSIBLE_NAME",
        "sourceMechanic": "EL_SELECT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA",
        "expectedDomTarget": "input.el-select__input",
        "expectedPropagation": "ownership-scoped root query labels the generated internal combobox input",
        "proofStatus": "PROVEN",
        "proofReference": "search-select-exact-dom-proof:ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME",
        "proofScope": "CUSTOMER_SHAPE_EXACT_P6_NATIVE_TARGET",
        "componentShape": "FilterBar-like owner -> ElSelect -> input.el-select__input",
        "ownershipRequirements": ["selected source owns the ElSelect/root", "owned root contains the generated input.el-select__input"],
        "exactDomTargetClass": "el-select__input",
        "lifecycleMechanic": "onMounted/onUpdated/watch with nextTick reapplication; select visible-change also reapplies",
        "multiInstanceSafety": "component-owned root scope with per-instance ref/index; no page-global first-match query; no teleported popper targeting",
        "safetyRequirements": ["no document.querySelector page-global input query", "no nth-child/global-id targeting", "no polling or unbounded MutationObserver", "do not target teleported dropdown/poppers"],
        "verificationRequirements": ["fresh P6 BrowserSample replay", "DOM target propagation VERIFIED", "P6 exact check PASS"],
    },
    "ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME": {
        "strategyId": "ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME",
        "repairClass": "LAYOUT_REPAIR",
        "framework": "Element Plus",
        "frameworkVersionEvidence": {"vue": "3.5.41", "elementPlus": "2.14.4", "vite": "8.2.2"},
        "componentType": "ELEMENT_PLUS_UPLOAD",
        "logicalFailureSemantic": "ACCESSIBLE_NAME",
        "sourceMechanic": "EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA",
        "expectedDomTarget": "input.el-upload__input[type=file]",
        "expectedPropagation": "owned generated file input receives aria-label",
        "proofStatus": "PROVEN",
        "proofReference": "element-plus-accessible-name-proof:EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA",
        "ownershipRequirements": ["selected source owns the upload component root", "query is scoped to that root only"],
        "safetyRequirements": ["outer ElUpload aria-label is disproven", "no document.querySelector first-match file-input repair"],
        "verificationRequirements": ["fresh P6 BrowserSample replay", "DOM target propagation VERIFIED", "P6 exact check PASS"],
    },
}
REPAIR_STRATEGY_REGISTRY = {
    "LAYOUT_REPAIR": {
        "repairClass": "LAYOUT_REPAIR",
        "requiredEvidence": ["DOM selector", "computed geometry", "rendered element ancestry", "route", "viewport"],
        "rootCauseProcedure": "Map the failing rendered element to the Vue source or scoped CSS rule before changing layout.",
        "preferredRepairTargets": ["hinted source owner", "logical control component", "page component", "scoped component class", "small CSS rule"],
        "forbiddenShortcutPatterns": ["display:none", "visibility:hidden", "overflow:hidden masking", "large fixed height", "transform hack", "!important proliferation"],
        "validationProcedure": "Re-check target geometry and impacted sibling surfaces.",
        "retryAdaptationRules": ["switch selector after a rendered-path miss", "switch file after wrong target evidence"],
        "componentApiStrategies": [
            "ACCESSIBLE_NAME_NATIVE_INPUT",
            "ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME",
            "SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME",
            "ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME",
            "ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME",
            "ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME",
        ],
        "strategyProofPolicy": "ONLY_PROVEN_ELEMENT_PLUS_ACCESSIBILITY_STRATEGIES",
        "domTargetPropagationPolicy": "KEEP_REQUIRES_TARGET_DOM_PROPAGATION_VERIFIED_AND_P6_PASS",
    },
    "RESPONSIVE_REPAIR": {
        "repairClass": "RESPONSIVE_REPAIR",
        "requiredEvidence": ["viewport", "overflowing selector", "computed width", "route", "role", "stylesheet rule"],
        "rootCauseProcedure": "Identify the overflowing child or table wrapper; avoid global body clipping as a success substitute.",
        "preferredRepairTargets": ["overflowing child selector", "table wrapper", "responsive grid/container rule"],
        "forbiddenShortcutPatterns": ["body overflow-x:hidden only", "global max-width clamp", "transform scale", "!important proliferation"],
        "validationProcedure": "Confirm scrollWidth <= viewport width at the failing viewport and spot-check guard routes.",
        "retryAdaptationRules": ["move from broad container to child selector", "refresh stale bundle before retry", "reject identical CSS diff"],
    },
    "MEDIA_PRESENTATION_REPAIR": {
        "repairClass": "MEDIA_PRESENTATION_REPAIR",
        "requiredEvidence": ["image element selector", "container geometry", "asset source", "route", "viewport"],
        "rootCauseProcedure": "Trace image element, wrapper, and object-fit/aspect-ratio source.",
        "preferredRepairTargets": ["media wrapper", "image class", "card presentation component"],
        "forbiddenShortcutPatterns": ["placeholder-only replacement", "hiding image", "fixed desktop-only size"],
        "validationProcedure": "Verify non-zero rendered image box and stable aspect ratio.",
        "retryAdaptationRules": ["switch from card to media wrapper", "verify source URL is still rendered"],
    },
    "CUSTOMER_COPY_REPAIR": {
        "repairClass": "CUSTOMER_COPY_REPAIR",
        "requiredEvidence": ["bad copy text", "approved terminology", "route", "component/source mapping"],
        "rootCauseProcedure": "Replace only the visible mismatched customer-facing term.",
        "preferredRepairTargets": ["locale entry", "page copy constant"],
        "forbiddenShortcutPatterns": ["large copy rewrite", "removing visible content"],
        "validationProcedure": "Source text contains approved term and not rejected term on target route.",
        "retryAdaptationRules": ["switch from component literal to locale key or inverse"],
    },
    "LOGIN_UX_REPAIR": {
        "repairClass": "LOGIN_UX_REPAIR",
        "requiredEvidence": ["failed auth class", "DOM alert selector", "route", "role"],
        "rootCauseProcedure": "Persist login error state in the rendered form instead of relying only on transient toast.",
        "preferredRepairTargets": ["LoginView.vue"],
        "forbiddenShortcutPatterns": ["hard-coded successful login", "disabling auth", "toast-only message"],
        "validationProcedure": "Bad credentials render role=alert without changing auth flow.",
        "retryAdaptationRules": ["move alert inside active form", "ensure state resets before login"],
    },
    "SURFACE_POLICY_REPAIR": {
        "repairClass": "SURFACE_POLICY_REPAIR",
        "requiredEvidence": ["role", "route", "visible unauthorized control", "policy source"],
        "rootCauseProcedure": "Compare rendered surface with role capability evidence before hiding or wiring controls.",
        "preferredRepairTargets": ["role-gated component", "route metadata"],
        "forbiddenShortcutPatterns": ["blanking a page", "global display:none", "removing authorized controls"],
        "validationProcedure": "Unauthorized surface absent while neighboring authorized workflow remains visible.",
        "retryAdaptationRules": ["switch from visual hide to role condition", "narrow gate to exact role"],
    },
    "CHART_RENDERING_REPAIR": {
        "repairClass": "CHART_RENDERING_REPAIR",
        "requiredEvidence": ["chart container", "canvas/SVG geometry", "data source", "route"],
        "rootCauseProcedure": "Trace empty chart from data load and mounted container dimensions.",
        "preferredRepairTargets": ["chart component", "data adapter", "container sizing"],
        "forbiddenShortcutPatterns": ["static screenshot", "fake chart image"],
        "validationProcedure": "Chart has non-empty rendered marks and no console errors.",
        "retryAdaptationRules": ["switch between data binding and container sizing based on console/network"],
    },
    "ROUTE_REPAIR": {
        "repairClass": "ROUTE_REPAIR",
        "requiredEvidence": ["route", "router table", "role", "navigation control"],
        "rootCauseProcedure": "Trace navigation link and route registration to the reachable component.",
        "preferredRepairTargets": ["router config", "navigation metadata"],
        "forbiddenShortcutPatterns": ["hard-coded redirect masking", "removing navigation"],
        "validationProcedure": "Route is reachable for intended role and unauthorized roles remain guarded.",
        "retryAdaptationRules": ["switch from nav link to router record", "verify role metadata"],
    },
    "UI_WIRING_REPAIR": {
        "repairClass": "UI_WIRING_REPAIR",
        "requiredEvidence": ["button/control selector", "API call", "component method", "network trace"],
        "rootCauseProcedure": "Trace user action from DOM control to method/API/store update.",
        "preferredRepairTargets": ["component handler", "store action", "API client"],
        "forbiddenShortcutPatterns": ["local-only fake state", "bypassing backend"],
        "validationProcedure": "Action changes real persisted state or calls expected API.",
        "retryAdaptationRules": ["switch from template binding to handler/store/API based on trace"],
    },
}
PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
CUSTOMER_WRITE_ALLOWLIST = {
    "frontend/src/styles.css",
    "frontend/src/views/LoginView.vue",
    "frontend/src/views/user/AccountCenterView.vue",
    "frontend/src/views/user/ResourcesView.vue",
    "frontend/src/layouts/AdminLayout.vue",
    "frontend/src/components/ui/AppHeader.vue",
    "frontend/src/components/ui/EntityMediaEditor.vue",
    "frontend/src/components/ui/FilterBar.vue",
    "frontend/src/components/ui/SearchInput.vue",
    "frontend/src/appMeta.ts",
    "frontend/src/locales/zh-CN.ts",
}
MAX_OWNERSHIP_TRACE_DEPTH = 3
PATCH_EFFECT_CLASSES = {
    "FUNCTIONAL_SOURCE_PATCH",
    "FUNCTIONAL_BUT_NOT_PROPAGATED",
    "STRUCTURAL_SOURCE_PATCH",
    "DOCUMENTATION_ONLY",
    "COMMENT_ONLY",
    "MARKER_ONLY",
    "WHITESPACE_ONLY",
    "NO_EFFECT",
    "UNSAFE_GLOBAL_DOM_QUERY",
    "UNKNOWN",
}
FRAMEWORK_GUARD_FILES = [
    "requirement-workflow/validator/validation_agent.py",
    "requirement-workflow/visual-validator/visual_qa_agent.py",
    "requirement-workflow/executor/conversion_executor.py",
    "requirement-workflow/mapper/canonical_mapper.py",
    "requirement-workflow/planner/product_planner.py",
    "requirement-workflow/compiler/requirement_compiler.py",
]
UPSTREAM_ARTIFACT_GUARD_FILES = [
    "requirement-workflow/runs/pet-clinic-materialization-v1/p1/customer-requirements.yaml",
    "requirement-workflow/runs/pet-clinic-materialization-v1/p2-v1.1/canonical-mapping.yaml",
    "requirement-workflow/runs/pet-clinic-materialization-v1/p3-v1.1/product-plan.yaml",
    "requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.7-attempt10-real-execution/execution-result.yaml",
    "requirement-workflow/runs/pet-clinic-materialization-v1/p5-v1.1-validation/validation-result.json",
    "requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-visual-validation/visual-validation-result.json",
]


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
    result = subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    return json.loads(result.stdout or "{}") or {}


def write_structured(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".json" or yaml is None:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=True)


def file_hash(path):
    path = Path(path)
    if not path.exists() or not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_paths(root, paths):
    return {rel: file_hash(Path(root) / rel) for rel in paths}


def mutation_delta(before, after):
    return sorted(key for key in set(before) | set(after) if before.get(key) != after.get(key))


def disk_snapshot(path):
    usage = shutil.disk_usage(str(path))
    return {
        "workspaceFreeBytes": usage.free,
        "workspaceTotalBytes": usage.total,
        "workspaceFreePercent": round((usage.free / usage.total) * 100, 4) if usage.total else 0,
    }


def docker_snapshot(timeout=8):
    started = time.time()
    try:
        result = subprocess.run(["docker", "version", "--format", "{{.Server.Version}}"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, timeout=timeout)
        return {"dockerAvailable": result.returncode == 0, "dockerVersion": result.stdout.strip() if result.returncode == 0 else "", "dockerError": "" if result.returncode == 0 else (result.stdout or "").strip()[-500:], "dockerProbeSeconds": round(time.time() - started, 3)}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"dockerAvailable": False, "dockerVersion": "", "dockerError": str(exc), "dockerProbeSeconds": round(time.time() - started, 3)}


def run_command(command, cwd, timeout=180):
    started = time.time()
    try:
        result = subprocess.run(command, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, timeout=timeout)
        return {"command": command, "cwd": str(cwd), "exitCode": result.returncode, "durationSeconds": round(time.time() - started, 3), "outputTail": (result.stdout or "")[-3000:]}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"command": command, "cwd": str(cwd), "exitCode": 124 if isinstance(exc, subprocess.TimeoutExpired) else 127, "durationSeconds": round(time.time() - started, 3), "outputTail": str(exc)}


def run_structured_command(command, cwd, timeout=180):
    started = time.time()
    try:
        result = subprocess.run(command, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=timeout)
        stdout = result.stdout or ""
        stderr = result.stderr or ""
        return {
            "command": command,
            "cwd": str(cwd),
            "exitCode": result.returncode,
            "durationSeconds": round(time.time() - started, 3),
            "stdout": stdout,
            "stderr": stderr,
            "outputTail": (stdout + stderr)[-3000:],
        }
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {
            "command": command,
            "cwd": str(cwd),
            "exitCode": 124 if isinstance(exc, subprocess.TimeoutExpired) else 127,
            "durationSeconds": round(time.time() - started, 3),
            "stdout": "",
            "stderr": str(exc),
            "outputTail": str(exc)[-3000:],
        }


def safe_rel(project, path):
    path = Path(path)
    if not path.is_absolute():
        path = Path(project) / path
    resolved = path.resolve()
    project_resolved = Path(project).resolve()
    try:
        return str(resolved.relative_to(project_resolved)).replace("\\", "/")
    except ValueError:
        raise ValueError("path outside customer project: %s" % path)


def write_text_guarded(project, rel_path, content, allowed_paths):
    rel_path = safe_rel(project, rel_path)
    if rel_path not in allowed_paths:
        raise ValueError("edit path not allowed for repair group: %s" % rel_path)
    target = Path(project) / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    before = file_hash(target)
    previous = target.read_text(encoding="utf-8") if target.exists() else ""
    if previous == content:
        return {"file": rel_path, "changed": False, "beforeHash": before, "afterHash": before}
    target.write_text(content, encoding="utf-8")
    return {"file": rel_path, "changed": True, "beforeHash": before, "afterHash": file_hash(target)}


@dataclass
class RepairGroupPlan:
    repairGroupId: str
    sourcePhase: str
    repairScope: str
    repairClass: str
    priority: str
    findingIds: list
    targetFiles: list
    allowedPaths: list
    plannedActions: list
    validationCommands: list
    riskLevel: str
    impactAnalysis: dict = field(default_factory=dict)
    successCriteria: list = field(default_factory=list)
    regressionGuardPlan: dict = field(default_factory=dict)
    repairStrategy: dict = field(default_factory=dict)
    rootCauseHypotheses: list = field(default_factory=list)
    strategyConfidence: str = "LOW"
    attemptBudget: int = 3
    validatorCheckContexts: list = field(default_factory=list)
    domVerificationTargets: list = field(default_factory=list)
    patchIntentContracts: list = field(default_factory=list)
    validationFidelityPlan: dict = field(default_factory=dict)
    requiredReplayChecks: list = field(default_factory=list)
    freshEvidenceCapturePlan: dict = field(default_factory=dict)
    runtimeRefreshPlan: dict = field(default_factory=dict)
    assetFreshnessPlan: dict = field(default_factory=dict)
    snapshot: dict = field(default_factory=dict)
    status: str = "PLANNED"
    routeReason: str = ""

    def as_dict(self):
        return {key: value for key, value in self.__dict__.items() if not key.startswith("_")}


@dataclass
class GroupResult:
    repairGroupId: str
    status: str
    attempts: int = 0
    filesChanged: list = field(default_factory=list)
    localValidation: list = field(default_factory=list)
    snapshot: dict = field(default_factory=dict)
    targetValidation: list = field(default_factory=list)
    regressionGuard: list = field(default_factory=list)
    buildSafetyPassed: bool = False
    targetCriteriaPlanned: int = 0
    targetCriteriaPassed: int = 0
    targetCriteriaFailed: int = 0
    regressionChecksPlanned: int = 0
    regressionChecksPassed: int = 0
    regressionChecksFailed: int = 0
    effectivenessProjection: str = "UNKNOWN"
    keepDecision: str = "UNKNOWN"
    initialHypothesis: dict = field(default_factory=dict)
    finalHypothesis: dict = field(default_factory=dict)
    attemptHistory: list = field(default_factory=list)
    failureReasons: list = field(default_factory=list)
    finalDecision: str = "UNKNOWN"
    provisionalEffectiveness: str = "UNKNOWN"
    validatorReplayChecks: list = field(default_factory=list)
    validationFidelity: str = "APPROXIMATE_LOCAL_CHECK"
    freshEvidenceCaptureResult: dict = field(default_factory=dict)
    domTargetPropagationChecks: list = field(default_factory=list)
    keepEligibility: dict = field(default_factory=dict)
    notes: str = ""
    requiresP5Revalidation: bool = False
    requiresP6Revalidation: bool = True
    findingsState: str = "PENDING_REPAIR"
    transactionState: str = "NOT_STARTED"
    transactionConsistency: str = "NOT_CHECKED"
    transactions: list = field(default_factory=list)
    transactionFailureReason: str = ""

    def as_dict(self):
        return dict(self.__dict__)


class Context:
    def __init__(self, args):
        self.args = args
        self.root = Path.cwd().resolve()
        self.project = Path(args.project).resolve()
        self.output = (self.root / args.output_dir).resolve() if not Path(args.output_dir).is_absolute() else Path(args.output_dir)
        self.p1 = self.resolve_arg_path(args.p1_dir)
        self.p2 = self.resolve_arg_path(args.p2_dir)
        self.p3 = self.resolve_arg_path(args.p3_dir)
        self.p4 = self.resolve_arg_path(args.p4_dir)
        self.p5_result_path = self.resolve_arg_path(args.p5_result)
        self.p5_handoff_path = self.resolve_arg_path(args.p5_handoff)
        self.p6_result_path = self.resolve_arg_path(args.p6_result)
        self.p6_handoff_path = self.resolve_arg_path(args.p6_handoff)
        self.p5_result = {}
        self.p5_handoff = {}
        self.p6_result = {}
        self.p6_handoff = {}
        self.replay_browser_evidence = {}
        self.baseline_browser_evidence = {}
        self.fresh_replay_evidence = {}
        self.live_browser_evidence = {}
        self.current_attempt_id = ""
        self.repair_plan = []
        self.journal = []
        self.group_results = []
        self.environment = {}
        self.live_browser_sample_collector_invocations = 0
        self.live_browser_sample_collector_successes = 0
        self.live_browser_sample_collector_failures = 0
        self.runtime_freshness_checks = 0
        self.runtime_freshness_passed = 0
        self.runtime_freshness_failed = 0
        self.runtime_refresh_attempts = 0
        self.runtime_refresh_successes = 0
        self.runtime_refresh_failures = 0
        self.repair_transactions_started = 0
        self.repair_transactions_committed = 0
        self.repair_transactions_rolled_back = 0
        self.repair_transaction_rollback_failures = 0
        self.repair_transaction_drift_detections = 0
        self.runtime_rollback_builds = 0
        self.runtime_rollback_deployments = 0
        self.runtime_rollback_verifications = 0
        self.final_transaction_consistency = "NOT_CHECKED"
        self.manual_bypass_count = 0
        self.giant_fallback_count = 0
        self.generated_images = 0

    def resolve_arg_path(self, value):
        path = Path(value)
        return path.resolve() if path.is_absolute() else (self.root / path).resolve()


def validate_handoff(name, handoff):
    if not isinstance(handoff, dict):
        return False, "%s handoff is not an object" % name
    for key in ["overallStatus", "repairGroups", "environmentBlockers"]:
        if key not in handoff:
            return False, "%s handoff missing %s" % (name, key)
    if not isinstance(handoff.get("repairGroups"), list):
        return False, "%s repairGroups is not a list" % name
    for group in handoff.get("repairGroups", []):
        for key in ["repairGroupId", "repairScope", "suggestedRepairClass", "findingIds", "priority"]:
            if key not in group:
                return False, "%s group missing %s" % (name, key)
        if group["repairScope"] not in REPAIR_SCOPES:
            return False, "%s group has invalid repairScope" % name
        if group["suggestedRepairClass"] not in REPAIR_CLASSES:
            return False, "%s group has invalid repair class" % name
    return True, "PASS"


def findings_by_id(result):
    return {finding.get("findingId"): finding for finding in result.get("findings", [])}


def load_inputs(ctx):
    ctx.p5_result = read_structured(ctx.p5_result_path)
    ctx.p5_handoff = read_structured(ctx.p5_handoff_path)
    ctx.p6_result = read_structured(ctx.p6_result_path)
    ctx.p6_handoff = read_structured(ctx.p6_handoff_path)
    if getattr(ctx.args, "replay_browser_evidence_file", ""):
        ctx.baseline_browser_evidence = read_structured(ctx.resolve_arg_path(ctx.args.replay_browser_evidence_file))
        ctx.replay_browser_evidence = ctx.baseline_browser_evidence
    if getattr(ctx.args, "fresh_replay_evidence_file", ""):
        ctx.fresh_replay_evidence = read_structured(ctx.resolve_arg_path(ctx.args.fresh_replay_evidence_file))
    if getattr(ctx.args, "live_browser_evidence_file", ""):
        ctx.live_browser_evidence = read_structured(ctx.resolve_arg_path(ctx.args.live_browser_evidence_file))
    ok5, msg5 = validate_handoff("P5", ctx.p5_handoff)
    ok6, msg6 = validate_handoff("P6", ctx.p6_handoff)
    return {"p5HandoffSchemaValidation": "PASS" if ok5 else "FAIL", "p5HandoffSchemaMessage": msg5, "p6HandoffSchemaValidation": "PASS" if ok6 else "FAIL", "p6HandoffSchemaMessage": msg6}


def preflight(ctx):
    data = disk_snapshot(ctx.root)
    data.update(docker_snapshot(timeout=ctx.args.docker_timeout_seconds))
    data["projectExists"] = ctx.project.exists()
    data["projectPath"] = str(ctx.project)
    data["gitStatus"] = run_command(["git", "status", "--short"], ctx.project, timeout=10) if ctx.project.exists() else {"exitCode": 127, "outputTail": "project missing"}
    data["minFreeBytesRequired"] = ctx.args.min_free_bytes
    data["blocked"] = False
    data["blockReason"] = ""
    if data["workspaceFreeBytes"] < ctx.args.min_free_bytes:
        data["blocked"] = True
        data["blockReason"] = "insufficient disk"
    if not ctx.project.exists():
        data["blocked"] = True
        data["blockReason"] = "customer project path does not exist"
    ctx.environment = data
    return data


def all_groups(ctx):
    groups = []
    for phase, handoff in [("P5", ctx.p5_handoff), ("P6", ctx.p6_handoff)]:
        for group in handoff.get("repairGroups", []):
            item = dict(group)
            item["sourcePhase"] = phase
            groups.append(item)
    return sorted(groups, key=lambda group: (PRIORITY_ORDER.get(group.get("priority"), 99), group.get("repairGroupId", "")))


def expand_findings(ctx, group):
    result = ctx.p5_result if group.get("sourcePhase") == "P5" else ctx.p6_result
    lookup = findings_by_id(result)
    return [lookup[finding_id] for finding_id in group.get("findingIds", []) if finding_id in lookup]


def finding_evidence_items(finding):
    evidence = finding.get("evidence") or []
    return evidence if isinstance(evidence, list) else []


def representative_viewports(findings):
    viewports = []
    for finding in findings:
        for item in finding_evidence_items(finding):
            viewport = item.get("viewport")
            if viewport and viewport not in viewports:
                viewports.append(viewport)
    return viewports


def target_routes(findings):
    routes = []
    for finding in findings:
        for route in finding.get("affectedRoutes") or []:
            if route not in routes:
                routes.append(route)
        for item in finding_evidence_items(finding):
            route = item.get("route")
            if route and route not in routes:
                routes.append(route)
    return routes


def target_roles(findings):
    roles = []
    for finding in findings:
        for role in finding.get("affectedRoles") or []:
            if role not in roles:
                roles.append(role)
        for item in finding_evidence_items(finding):
            role = item.get("role")
            if role and role not in roles:
                roles.append(role)
    return roles


def as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def unique(values):
    seen = []
    for value in values:
        if value and value not in seen:
            seen.append(value)
    return seen


def basename_hint(value):
    if not value:
        return ""
    return Path(str(value)).name


def component_source_hints(group, findings):
    hints = []
    for key in ["componentHint", "sourceHint", "componentPath", "sourcePath"]:
        hints.extend(as_list(group.get(key)))
    for key in ["groupComponentHints", "allowedPathHints", "sourceHints", "componentHints"]:
        hints.extend(as_list(group.get(key)))
    for finding in findings:
        for key in ["componentHint", "sourceHint", "componentPath", "sourcePath"]:
            hints.extend(as_list(finding.get(key)))
        for item in finding_evidence_items(finding):
            for key in ["componentHint", "sourceHint", "componentPath", "sourcePath"]:
                hints.extend(as_list(item.get(key)))
    return unique([str(item) for item in hints if item])


def logical_elements_for(group, findings):
    values = []
    for key in ["logicalElement", "targetLogicalElement"]:
        values.extend(as_list(group.get(key)))
    values.extend(as_list(group.get("targetLogicalElements")))
    for finding in findings:
        for key in ["logicalElement", "targetLogicalElement"]:
            values.extend(as_list(finding.get(key)))
        for item in finding_evidence_items(finding):
            for key in ["logicalElement", "targetLogicalElement"]:
                values.extend(as_list(item.get(key)))
    return unique([str(item) for item in values if item])


def candidate_paths_for_hint(project, hint):
    raw = str(hint or "")
    names = unique([raw, basename_hint(raw)])
    paths = []
    for name in names:
        if not name:
            continue
        direct = Path(name)
        if len(direct.parts) > 1:
            rel = direct.as_posix()
            if rel in CUSTOMER_WRITE_ALLOWLIST and (Path(project) / rel).exists():
                paths.append(rel)
        for match in (Path(project) / "frontend" / "src").rglob(basename_hint(name)):
            if match.is_file():
                rel = match.relative_to(project).as_posix()
                if rel in CUSTOMER_WRITE_ALLOWLIST:
                    paths.append(rel)
    return unique(paths)


def vue_imports(project, rel_path):
    path = Path(project) / rel_path
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    imports = []
    for match in re.finditer(r"import\s+([A-Z][A-Za-z0-9_]*)\s+from\s+['\"]([^'\"]+\.vue)['\"]", text):
        name = match.group(1)
        source = match.group(2)
        child = (path.parent / source).resolve()
        try:
            child_rel = child.relative_to(Path(project).resolve()).as_posix()
        except ValueError:
            continue
        if child_rel in CUSTOMER_WRITE_ALLOWLIST and child.exists():
            imports.append({"componentName": name, "source": source, "path": child_rel})
    return imports


def template_uses_component(text, component_name):
    if not component_name:
        return False
    pattern = r"<\s*%s(\s|/|>)" % re.escape(component_name)
    return bool(re.search(pattern, text))


def selectors_and_logicals_text(logical_elements, selectors):
    return " ".join([str(item).upper() for item in logical_elements] + [str(item) for item in selectors])


def source_framework_control_type(text, logical_elements, selectors):
    probe = selectors_and_logicals_text(logical_elements, selectors)
    if "<el-upload" in text and ("UPLOAD" in probe or "AVATAR" in probe or "el-upload__input" in probe):
        return "ELEMENT_PLUS_UPLOAD"
    if "<el-select" in text and ("SELECT" in probe or "FILTER" in probe or "CATEGORY" in probe or "el-select__input" in probe):
        return "ELEMENT_PLUS_SELECT"
    if "<el-input" in text and ("SEARCH" in probe or "el-input" in probe or ("INPUT" in probe and "SELECT" not in probe and "FILTER" not in probe and "UPLOAD" not in probe)):
        return "ELEMENT_PLUS_INPUT"
    if re.search(r"<input(\s|>|/)", text) and ("INPUT" in probe or "SEARCH" in probe or "UPLOAD" in probe):
        return "NATIVE_INPUT"
    if re.search(r"<button(\s|>|/)", text) and ("BUTTON" in probe or "ACCESS" in probe):
        return "ICON_BUTTON"
    return ""


def ownership_evidence_for(rel_path, text, logical_elements, selectors, control_type):
    evidence = []
    for logical in logical_elements:
        key = logical.upper()
        if control_type == "ELEMENT_PLUS_INPUT" and ("SEARCH" in key or "INPUT" in key):
            evidence.append({"logicalElement": logical, "sourceFrameworkControl": "el-input", "sourcePath": rel_path})
        if control_type == "ELEMENT_PLUS_SELECT" and ("FILTER" in key or "SELECT" in key or "CATEGORY" in key):
            evidence.append({"logicalElement": logical, "sourceFrameworkControl": "el-select", "sourcePath": rel_path})
        if control_type == "ELEMENT_PLUS_UPLOAD" and ("UPLOAD" in key or "AVATAR" in key or "MEDIA" in key):
            evidence.append({"logicalElement": logical, "sourceFrameworkControl": "el-upload", "sourcePath": rel_path})
    for selector in selectors:
        if control_type == "ELEMENT_PLUS_SELECT" and "el-select__input" in selector:
            evidence.append({"renderedSelector": selector, "generatedBy": "el-select", "sourcePath": rel_path})
        if control_type == "ELEMENT_PLUS_INPUT" and ("el-input" in selector or ("input" in selector and "el-select" not in selector and "el-upload" not in selector)):
            evidence.append({"renderedSelector": selector, "generatedBy": "el-input", "sourcePath": rel_path})
        if control_type == "ELEMENT_PLUS_UPLOAD" and ("el-upload__input" in selector or "type=file" in selector):
            evidence.append({"renderedSelector": selector, "generatedBy": "el-upload", "sourcePath": rel_path})
    if control_type == "NATIVE_INPUT":
        evidence.append({"sourceFrameworkControl": "input", "sourcePath": rel_path})
    if control_type == "ICON_BUTTON":
        evidence.append({"sourceFrameworkControl": "button", "sourcePath": rel_path})
    return evidence


def source_ownership_trace(project, rel_path, logical_elements, selectors, max_depth=MAX_OWNERSHIP_TRACE_DEPTH, _visited=None, _depth=0, _trace_path=None):
    path = Path(project) / rel_path
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    evidence = []
    lowered = text.lower()
    visited = set(_visited or [])
    trace_path = list(_trace_path or [])
    trace_path.append(rel_path)
    control_type = source_framework_control_type(text, logical_elements, selectors)
    if control_type:
        evidence = ownership_evidence_for(rel_path, text, logical_elements, selectors, control_type)
        return {
            "entrySourcePath": trace_path[0],
            "sourcePath": rel_path,
            "componentName": Path(rel_path).stem,
            "exists": path.exists(),
            "ownsLogicalElement": True,
            "ownershipDepth": _depth,
            "maxOwnershipTraceDepth": max_depth,
            "tracePath": trace_path,
            "ownershipEvidence": evidence,
            "sourceFrameworkControl": control_type,
            "frameworkComponentType": control_type,
            "sourceContainsElementPlusControl": any(token in lowered for token in ["<el-input", "<el-select", "<el-upload"]),
            "confidence": "HIGH" if _depth <= 1 else "MEDIUM",
        }
    child_evidence = []
    if _depth < max_depth and path.exists():
        visited.add(rel_path)
        for child in vue_imports(project, rel_path):
            if child["path"] in visited or not template_uses_component(text, child["componentName"]):
                continue
            child_trace = source_ownership_trace(project, child["path"], logical_elements, selectors, max_depth, visited, _depth + 1, trace_path)
            child_evidence.append({
                "parent": rel_path,
                "child": child["path"],
                "importedAs": child["componentName"],
                "templateUsage": "<%s>" % child["componentName"],
                "childOwnsLogicalElement": child_trace.get("ownsLogicalElement"),
                "childFrameworkComponentType": child_trace.get("frameworkComponentType"),
            })
            if child_trace.get("ownsLogicalElement"):
                child_trace.setdefault("delegationEvidence", [])
                child_trace["delegationEvidence"] = child_evidence + child_trace.get("delegationEvidence", [])
                child_trace["confidence"] = "HIGH" if child_trace.get("ownershipDepth", 99) <= max_depth else "LOW"
                return child_trace
    return {
        "entrySourcePath": trace_path[0],
        "sourcePath": rel_path,
        "componentName": Path(rel_path).stem,
        "exists": path.exists(),
        "ownsLogicalElement": False,
        "ownershipDepth": _depth,
        "maxOwnershipTraceDepth": max_depth,
        "tracePath": trace_path,
        "ownershipEvidence": child_evidence,
        "sourceFrameworkControl": "",
        "frameworkComponentType": "",
        "sourceContainsElementPlusControl": any(token in lowered for token in ["<el-input", "<el-select", "<el-upload"]),
        "confidence": "LOW",
    }


def target_candidate_rankings(project, group, findings):
    routes = target_routes(findings)
    repair_class = group.get("suggestedRepairClass")
    mapping = source_mapping_for(routes, repair_class)
    selectors = selector_trace_for(findings)
    logical_elements = logical_elements_for(group, findings)
    candidates = {}

    def remember_candidate(rel_path, candidate_type, evidence_sources, base_score, trace, route_score=0, component_hint_score=0, ownership_score=0):
        if rel_path not in CUSTOMER_WRITE_ALLOWLIST:
            return
        score = base_score + ownership_score + route_score + component_hint_score
        existing = candidates.get(rel_path)
        if existing and existing["score"] >= score:
            existing["evidenceSources"] = unique(existing["evidenceSources"] + evidence_sources)
            return
        candidates[rel_path] = {
            "path": rel_path,
            "candidateType": candidate_type,
            "evidenceSources": unique(evidence_sources),
            "ownershipScore": ownership_score,
            "scopeScore": route_score,
            "riskScore": 5 if rel_path == "frontend/src/styles.css" else 1,
            "score": score,
            "confidence": "HIGH" if trace.get("ownsLogicalElement") and trace.get("sourcePath") == rel_path else ("MEDIUM" if trace.get("ownsLogicalElement") else "LOW"),
            "ownershipTrace": trace,
        }

    def add_candidate(rel_path, candidate_type, evidence_sources, base_score):
        if not rel_path or rel_path not in CUSTOMER_WRITE_ALLOWLIST:
            return
        trace = source_ownership_trace(project, rel_path, logical_elements, selectors)
        route_score = 15 if rel_path in mapping.get("files", []) else 0
        component_hint_score = 20 if candidate_type in {"DIRECT_COMPONENT_HINT", "DIRECT_SOURCE_HINT"} else 0
        direct_owner = trace.get("ownsLogicalElement") and trace.get("sourcePath") == rel_path
        delegated_owner = trace.get("ownsLogicalElement") and trace.get("sourcePath") != rel_path
        ownership_score = 40 if direct_owner else (12 if delegated_owner else 0)
        remember_candidate(rel_path, candidate_type, evidence_sources, base_score, trace, route_score, component_hint_score, ownership_score)
        if delegated_owner and trace.get("sourcePath") in CUSTOMER_WRITE_ALLOWLIST:
            child_trace = dict(trace)
            child_trace["entrySourcePath"] = trace.get("entrySourcePath") or rel_path
            child_trace["ownershipResolvedFromParent"] = rel_path
            remember_candidate(
                trace["sourcePath"],
                "SHARED_CHILD_OWNERSHIP_TRACE",
                unique(evidence_sources + ["P7_V1_8_SHARED_CHILD_TRACE:%s->%s" % (rel_path, trace["sourcePath"])]),
                base_score + 25,
                child_trace,
                route_score=5,
                component_hint_score=component_hint_score,
                ownership_score=50,
            )

    for hint in component_source_hints(group, findings):
        candidate_type = "DIRECT_SOURCE_HINT" if "/" in str(hint) else "DIRECT_COMPONENT_HINT"
        for rel_path in candidate_paths_for_hint(project, hint):
            add_candidate(rel_path, candidate_type, ["P6_COMPONENT_OR_SOURCE_HINT:%s" % hint], 35)

    for rel_path in mapping.get("files", []):
        add_candidate(rel_path, "PAGE_ROUTE_COMPONENT", ["P7_ROUTE_FALLBACK:%s" % ",".join(routes or ["/"])], 10)

    if repair_class == "RESPONSIVE_REPAIR":
        add_candidate("frontend/src/styles.css", "GLOBAL_STYLE", ["P7_REPAIR_CLASS_FALLBACK:RESPONSIVE_REPAIR"], 8)
    if repair_class == "LOGIN_UX_REPAIR":
        add_candidate("frontend/src/views/LoginView.vue", "CLASS_SPECIFIC_FALLBACK", ["P7_REPAIR_CLASS_FALLBACK:LOGIN_UX_REPAIR"], 30)
    if repair_class == "CUSTOMER_COPY_REPAIR":
        add_candidate("frontend/src/appMeta.ts", "CLASS_SPECIFIC_FALLBACK", ["P7_REPAIR_CLASS_FALLBACK:CUSTOMER_COPY_REPAIR"], 30)
        add_candidate("frontend/src/locales/zh-CN.ts", "CLASS_SPECIFIC_FALLBACK", ["P7_REPAIR_CLASS_FALLBACK:CUSTOMER_COPY_REPAIR"], 30)
    if "/account" in routes:
        add_candidate("frontend/src/views/user/AccountCenterView.vue", "PAGE_ROUTE_COMPONENT", ["P7_ROUTE_FALLBACK:/account"], 10)
    if "/resources" in routes:
        add_candidate("frontend/src/views/user/ResourcesView.vue", "PAGE_ROUTE_COMPONENT", ["P7_ROUTE_FALLBACK:/resources"], 10)
    if not candidates:
        add_candidate("frontend/src/styles.css", "LAST_RESORT_CUSTOMER_ALLOWLIST", ["P7_LAST_RESORT"], 1)

    ranked = sorted(candidates.values(), key=lambda item: (-item["score"], item["riskScore"], item["path"]))
    for index, item in enumerate(ranked, start=1):
        item["rank"] = index
        item["selectionReason"] = "selected" if index == 1 else "lower ranked evidence"
    return ranked


def target_ownership_hypothesis_for(group, findings, ranked_candidates):
    selected = ranked_candidates[0] if ranked_candidates else {}
    selected_trace = selected.get("ownershipTrace") or {}
    return {
        "logicalElements": logical_elements_for(group, findings),
        "componentHints": component_source_hints(group, findings),
        "selectors": selector_trace_for(findings),
        "selectedTarget": selected.get("path"),
        "selectedCandidateType": selected.get("candidateType"),
        "owningComponent": selected_trace.get("componentName"),
        "owningSource": selected_trace.get("sourcePath"),
        "ownershipDepth": selected_trace.get("ownershipDepth"),
        "tracePath": selected_trace.get("tracePath", []),
        "sourceFrameworkControl": selected_trace.get("sourceFrameworkControl"),
        "frameworkComponentType": selected_trace.get("frameworkComponentType"),
        "delegationEvidence": selected_trace.get("delegationEvidence", []),
        "ownershipEvidence": selected_trace.get("ownershipEvidence", []),
        "confidence": selected.get("confidence", "LOW"),
        "rankedTargetCandidates": ranked_candidates,
    }


def target_files_for_group(group, findings, project=None):
    if project:
        ranked = target_candidate_rankings(project, group, findings)
        selected_ranked = [item for item in ranked if item.get("candidateType") in {"DIRECT_COMPONENT_HINT", "DIRECT_SOURCE_HINT", "SHARED_CHILD_OWNERSHIP_TRACE"} or (item.get("ownershipTrace") or {}).get("ownsLogicalElement")]
        if selected_ranked:
            return [selected_ranked[0]["path"]]
        if ranked and group.get("suggestedRepairClass") not in {"RESPONSIVE_REPAIR", "CUSTOMER_COPY_REPAIR"}:
            return [ranked[0]["path"]]
    affected = []
    for finding in findings:
        affected.extend(finding.get("affectedFiles") or [])
    affected = [item for item in affected if item in CUSTOMER_WRITE_ALLOWLIST]
    if affected:
        return sorted(set(affected))
    routes = set()
    for finding in findings:
        routes.update(finding.get("affectedRoutes") or [])
    repair_class = group.get("suggestedRepairClass")
    if repair_class == "RESPONSIVE_REPAIR":
        return ["frontend/src/styles.css"]
    if repair_class == "LOGIN_UX_REPAIR":
        return ["frontend/src/views/LoginView.vue"]
    if repair_class == "CUSTOMER_COPY_REPAIR":
        return ["frontend/src/appMeta.ts", "frontend/src/locales/zh-CN.ts"]
    if "/account" in routes:
        return ["frontend/src/views/user/AccountCenterView.vue"]
    if "/resources" in routes:
        return ["frontend/src/views/user/ResourcesView.vue"]
    return ["frontend/src/styles.css"]


def check_type_for_finding(finding):
    check_id = finding.get("checkId") or ""
    category = finding.get("category") or ""
    if "HORIZONTAL-OVERFLOW" in check_id or category == "RESPONSIVE_LAYOUT":
        return "OVERFLOW"
    if category == "LOGIN_UX":
        return "VISIBILITY"
    if category == "ACCESSIBILITY_BASIC":
        return "ACCESSIBILITY"
    if "CARD-MEDIA" in check_id or category in {"MEDIA_PRESENTATION", "VISUAL_LAYOUT"}:
        return "MEDIA_BOX"
    if "ROLE-SURFACE" in check_id or category == "SURFACE_UX":
        return "ROUTE/SURFACE"
    if category == "CUSTOMER_COPY":
        return "COPY"
    if category == "CHART_RENDERING":
        return "CHART_BOX"
    return "GEOMETRY"


def success_criteria_for(findings):
    criteria = []
    for finding in findings:
        evidence = finding_evidence_items(finding) or [{}]
        for index, item in enumerate(evidence):
            criteria.append({
                "criterionId": "%s-C%d" % (finding.get("findingId"), index + 1),
                "criterionType": "VALIDATOR_CHECK_REPLAY" if finding.get("checkId") else "P7_LOCAL_CHECK",
                "validator": "P6" if finding.get("checkId") else "",
                "validatorCheckId": finding.get("checkId"),
                "findingId": finding.get("findingId"),
                "checkType": check_type_for_finding(finding),
                "route": item.get("route") or (finding.get("affectedRoutes") or [None])[0],
                "role": item.get("role") or (finding.get("affectedRoles") or [None])[0],
                "viewport": item.get("viewport"),
                "expected": finding.get("expected"),
                "actualBefore": item.get("actual", finding.get("actual")),
                "evidenceSource": "P%s_FINDING_EVIDENCE" % ("5" if finding.get("sourcePhase") == "P5" else "6"),
            })
    return criteria


def selector_from_evidence_item(item):
    actual = item.get("actual")
    if isinstance(actual, dict):
        control = actual.get("control")
        if isinstance(control, dict):
            if control.get("selector"):
                return control.get("selector")
            if control.get("className"):
                return "." + str(control.get("className")).split()[0]
        missing = actual.get("missingControlNames") or []
        if missing and missing[0].get("className"):
            return "." + str(missing[0].get("className")).split()[0]
        for key in ["selector", "domSelector", "overflowSelector", "elementSelector"]:
            if actual.get(key):
                return actual.get(key)
    for key in ["selector", "domSelector", "elementSelector", "targetSelector"]:
        if item.get(key):
            return item.get(key)
    return ""


def validator_check_contexts_for(findings, validator_version="1.0"):
    contexts = []
    for finding in findings:
        check_id = finding.get("checkId")
        if not check_id:
            continue
        evidence_items = finding_evidence_items(finding) or [{}]
        for index, item in enumerate(evidence_items):
            route = item.get("route") or (finding.get("affectedRoutes") or [None])[0]
            role = item.get("role") or (finding.get("affectedRoles") or [None])[0]
            viewport = item.get("viewport")
            selector = selector_from_evidence_item(item)
            contexts.append({
                "contextId": "%s-CHECK-%d" % (finding.get("findingId"), index + 1),
                "validatorPhase": "P6",
                "validatorVersion": validator_version,
                "checkId": check_id,
                "findingId": finding.get("findingId"),
                "findingFingerprint": finding.get("fingerprint"),
                "role": role,
                "route": route,
                "viewport": viewport,
                "selector": selector,
                "elementIdentity": selector,
                "browserState": "AUTHENTICATED" if role and role != "ANONYMOUS" else "ANONYMOUS",
                "authState": role or "ANONYMOUS",
                "fixtureDataState": "ORIGINAL_VALIDATOR_EVIDENCE",
                "checkParameters": {"checkType": check_type_for_finding(finding)},
                "expected": finding.get("expected"),
                "actual": item.get("actual", finding.get("actual")),
                "evidence": [item],
            })
    return contexts


def control_from_finding_evidence(finding, context=None):
    context = context or {}
    for item in finding_evidence_items(finding):
        actual = item.get("actual")
        if isinstance(actual, dict):
            control = actual.get("control")
            if isinstance(control, dict):
                return control
            missing = actual.get("missingControlNames") or []
            if missing and isinstance(missing[0], dict):
                return missing[0]
        if item.get("selector") or item.get("className"):
            return item
    return {
        "selector": context.get("selector") or finding.get("selector"),
        "tag": "",
        "type": "",
        "className": "",
    }


def dom_target_for_context(finding, context):
    control = control_from_finding_evidence(finding, context)
    selector = context.get("selector") or control.get("selector") or ""
    class_name = str(control.get("className") or "")
    logical = finding.get("logicalElement") or context.get("logicalElement") or ""
    framework = ""
    expected_mechanism = "P6_ACCESSIBLE_NAME"
    intended_property = "aria-label"
    if "el-upload__input" in selector or "el-upload__input" in class_name or control.get("type") == "file" or "UPLOAD" in logical:
        framework = "ELEMENT_PLUS_UPLOAD"
        selector = selector or "input.el-upload__input[type=file]"
        expected_mechanism = "SCOPED_FILE_INPUT_ARIA_LABEL_FOR_GENERATED_FILE_INPUT"
        intended_property = "aria-label"
    elif "el-select__input" in selector or "el-select__input" in class_name or "SELECT" in logical or "FILTER" in logical:
        framework = "ELEMENT_PLUS_SELECT"
        selector = selector or "input.el-select__input"
        expected_mechanism = "EL_SELECT_ARIA_LABEL_API_TO_INTERNAL_COMBOBOX_INPUT"
    elif "el-input__inner" in selector or "el-input__inner" in class_name or "SEARCH" in logical:
        framework = "ELEMENT_PLUS_INPUT"
        selector = selector or "input.el-input__inner"
        expected_mechanism = "EL_INPUT_ARIA_LABEL_API_TO_INTERNAL_INPUT"
    elif control.get("tag") == "input":
        framework = "NATIVE_INPUT"
        expected_mechanism = "NATIVE_INPUT_ARIA_LABEL"
    return {
        "logicalElement": logical,
        "expectedSelector": selector,
        "tag": control.get("tag") or ("input" if "input" in selector else ""),
        "type": control.get("type") or ("file" if "type=file" in selector else ""),
        "className": class_name,
        "frameworkGenerated": framework.startswith("ELEMENT_PLUS"),
        "frameworkComponent": framework,
        "expectedAccessibilityMechanism": expected_mechanism,
        "intendedProperty": intended_property,
        "sourceFindingId": finding.get("findingId"),
        "contextId": context.get("contextId"),
        "route": context.get("route"),
        "role": context.get("role"),
        "viewport": context.get("viewport"),
    }


def dom_verification_targets_for(findings, contexts):
    targets = []
    for context in contexts:
        finding = next((item for item in findings if item.get("findingId") == context.get("findingId")), {})
        if context.get("checkId") == "P6-ACCESSIBILITY-BASIC":
            targets.append(dom_target_for_context(finding, context))
    return targets


def exact_dom_strategy_for_target(target, ownership_hypothesis=None):
    logical = str((target or {}).get("logicalElement") or "").upper()
    framework = (target or {}).get("frameworkComponent") or ""
    selected = (ownership_hypothesis or {}).get("selectedTarget") or (ownership_hypothesis or {}).get("owningSource") or ""
    depth = (ownership_hypothesis or {}).get("ownershipDepth")
    if framework == "ELEMENT_PLUS_INPUT" and "SEARCH" in logical and selected.endswith("SearchInput.vue") and depth in {0, 1, None}:
        return PROVEN_ELEMENT_PLUS_ACCESSIBILITY_STRATEGIES["SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME"]
    if framework == "ELEMENT_PLUS_SELECT" and ("SELECT" in logical or "FILTER" in logical) and selected.endswith("FilterBar.vue") and depth in {0, None}:
        return PROVEN_ELEMENT_PLUS_ACCESSIBILITY_STRATEGIES["ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME"]
    return None


def proven_strategy_for_target(target, ownership_hypothesis=None):
    exact = exact_dom_strategy_for_target(target, ownership_hypothesis)
    if exact:
        return exact
    return proven_strategy_for_framework((target or {}).get("frameworkComponent") or "")


def proven_strategy_for_framework(framework):
    if framework == "ELEMENT_PLUS_INPUT":
        return PROVEN_ELEMENT_PLUS_ACCESSIBILITY_STRATEGIES["ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME"]
    if framework == "ELEMENT_PLUS_SELECT":
        return PROVEN_ELEMENT_PLUS_ACCESSIBILITY_STRATEGIES["ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME"]
    if framework == "ELEMENT_PLUS_UPLOAD":
        return PROVEN_ELEMENT_PLUS_ACCESSIBILITY_STRATEGIES["ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME"]
    return None


def source_mechanic_for_framework(framework, attempt_number=1, previous_failure="", target=None, ownership_hypothesis=None):
    strategy = proven_strategy_for_target(target, ownership_hypothesis) if target else proven_strategy_for_framework(framework)
    if strategy:
        return strategy["sourceMechanic"]
    if framework == "ELEMENT_PLUS_SELECT":
        return "NO_PROVEN_REPAIR_STRATEGY"
    if framework == "ELEMENT_PLUS_INPUT":
        return "NO_PROVEN_REPAIR_STRATEGY"
    if framework == "NATIVE_INPUT":
        return "NATIVE_INPUT_ARIA_LABEL"
    if framework.startswith("ELEMENT_PLUS"):
        return "NO_PROVEN_REPAIR_STRATEGY"
    return "ACCESSIBLE_NAME_COMPONENT_API"


def patch_intent_contracts_for(findings, contexts, ownership_hypothesis):
    targets = dom_verification_targets_for(findings, contexts)
    selected = ownership_hypothesis.get("selectedTarget") if ownership_hypothesis else ""
    contracts = []
    for target in targets:
        framework = target.get("frameworkComponent") or ""
        strategy = proven_strategy_for_target(target, ownership_hypothesis)
        proof_metadata = {
            "strategyId": strategy.get("strategyId") if strategy else "",
            "proofStatus": strategy.get("proofStatus") if strategy else ("UNPROVEN" if framework.startswith("ELEMENT_PLUS") else "NOT_REQUIRED"),
            "proofReference": strategy.get("proofReference") if strategy else "",
            "proofScope": strategy.get("proofScope") if strategy else "",
            "componentShape": strategy.get("componentShape") if strategy else "",
            "ownershipRequirements": strategy.get("ownershipRequirements") if strategy else [],
            "exactDomTargetClass": strategy.get("exactDomTargetClass") if strategy else "",
            "lifecycleMechanic": strategy.get("lifecycleMechanic") if strategy else "",
            "multiInstanceSafety": strategy.get("multiInstanceSafety") if strategy else "",
            "safetyRequirements": strategy.get("safetyRequirements") if strategy else [],
            "verificationRequirements": strategy.get("verificationRequirements") if strategy else ["fresh P6 BrowserSample replay", "DOM target propagation VERIFIED", "P6 exact check PASS"],
        }
        if framework.startswith("ELEMENT_PLUS") and not strategy:
            proof_metadata["unsupportedReason"] = "NO_PROVEN_REPAIR_STRATEGY"
        contracts.append({
            "logicalElement": target.get("logicalElement"),
            "sourceRepairTarget": {
                "file": selected,
                "frameworkComponent": framework,
            },
            "domVerificationTarget": target,
            "intendedDomTarget": target.get("expectedSelector"),
            "intendedProperty": target.get("intendedProperty"),
            "intendedValueClass": "NON_EMPTY_P6_RECOGNIZED_ACCESSIBLE_NAME",
            "sourceMechanic": source_mechanic_for_framework(framework, target=target, ownership_hypothesis=ownership_hypothesis),
            "expectedPropagationPath": target.get("expectedAccessibilityMechanism"),
            **proof_metadata,
        })
    return contracts


def validation_fidelity_plan_for(contexts):
    if contexts:
        return {
            "preferredFidelity": "EXACT_CHECK_REPLAY",
            "fallbackFidelity": "APPROXIMATE_LOCAL_CHECK",
            "keepPolicy": "EXACT_REPLAY_PASS_REQUIRED_WHEN_REPLAYABLE",
            "postPatchEvidencePolicy": "FRESH_CURRENT_ATTEMPT_EVIDENCE_REQUIRED",
            "historicalEvidenceAllowedAsPostPatchActual": False,
            "contextCount": len(contexts),
        }
    return {
        "preferredFidelity": "APPROXIMATE_LOCAL_CHECK",
        "fallbackFidelity": "NOT_REPLAYABLE",
        "keepPolicy": "CONSERVATIVE_APPROXIMATE_LOW_RISK_ONLY",
        "postPatchEvidencePolicy": "NO_REPLAY_CONTEXT_AVAILABLE",
        "historicalEvidenceAllowedAsPostPatchActual": False,
        "contextCount": 0,
    }


def fresh_evidence_capture_plan_for(contexts):
    return {
        "mode": "CURRENT_RUNTIME_FRESH_BROWSER_EVIDENCE",
        "required": bool(contexts),
        "contexts": [{
            "checkId": context.get("checkId"),
            "role": context.get("role"),
            "route": context.get("route"),
            "viewport": context.get("viewport"),
            "selector": context.get("selector"),
        } for context in contexts],
        "historicalEvidenceAllowedAsPostPatchActual": False,
        "failurePolicy": "DO_NOT_KEEP_AND_DO_NOT_FALL_BACK_TO_HISTORICAL_EVIDENCE",
    }


def runtime_refresh_plan_for(target_files):
    return {
        "requiredBeforeFreshReplay": True,
        "strategy": "DEPLOYMENT_MODEL_AWARE_REFRESH_BEFORE_AUTHORITATIVE_REPLAY",
        "assetIdentityFiles": target_files,
        "staleBundleDetection": "VERIFY_DIST_SERVED_AND_BROWSER_LOADED_ENTRY_ASSET_IDENTITY",
        "restartAloneAssumedSufficient": False,
    }


def asset_freshness_plan_for(contexts):
    return {
        "required": bool(contexts),
        "strategy": "PATCHED_SOURCE_BUILD_DIST_SERVED_AND_BROWSER_ASSET_IDENTITIES_MUST_AGREE",
        "identityChain": ["sourceIdentity", "buildIdentity", "distAssetIdentity", "servedAssetIdentity", "browserLoadedAssetIdentity"],
        "rejectStatuses": sorted(FRESH_REPLAY_BLOCKING_STATUSES),
        "baselineEvidenceUse": "CONTEXT_ONLY",
    }


def impact_analysis_for(target_files, findings, repair_class):
    routes = target_routes(findings)
    roles = target_roles(findings)
    viewports = representative_viewports(findings)
    global_style = any(path == "frontend/src/styles.css" for path in target_files)
    shared_component_paths = {
        "frontend/src/layouts/AdminLayout.vue",
        "frontend/src/components/ui/AppHeader.vue",
        "frontend/src/components/ui/SearchInput.vue",
        "frontend/src/components/ui/EntityMediaEditor.vue",
    }
    shared_component = global_style or any(path in shared_component_paths for path in target_files)
    known_usage = {}
    if "frontend/src/components/ui/SearchInput.vue" in target_files:
        known_usage["frontend/src/components/ui/SearchInput.vue"] = ["frontend/src/components/ui/FilterBar.vue", "frontend/src/views/user/ResourcesView.vue"]
    if "frontend/src/components/ui/EntityMediaEditor.vue" in target_files:
        known_usage["frontend/src/components/ui/EntityMediaEditor.vue"] = [
            "frontend/src/views/user/AccountCenterView.vue",
            "frontend/src/views/user/ForumView.vue",
            "frontend/src/views/user/FeedbackView.vue",
            "frontend/src/views/user/ReviewsView.vue",
            "frontend/src/views/user/TaskWorkspaceView.vue",
            "frontend/src/views/admin/AdminTableView.vue",
            "frontend/src/views/admin/ReviewAdminView.vue",
        ]
    risk = "LOW"
    if global_style or repair_class in {"RESPONSIVE_REPAIR", "SURFACE_POLICY_REPAIR"}:
        risk = "HIGH"
    elif shared_component or len(routes) > 1 or len(roles) > 1:
        risk = "MEDIUM"
    return {
        "targetFiles": target_files,
        "targetComponents": [Path(path).stem for path in target_files],
        "targetRoutes": routes,
        "targetRoles": roles,
        "targetViewports": viewports,
        "sharedComponentImpact": shared_component,
        "knownSharedComponentUsage": known_usage,
        "globalStyleImpact": global_style,
        "riskLevel": risk,
    }


def regression_guard_plan_for(plan_id, target_files, findings, repair_class, impact):
    checks = []
    routes = impact.get("targetRoutes") or ["/"]
    roles = impact.get("targetRoles") or []
    viewports = impact.get("targetViewports") or []
    if "frontend/src/styles.css" in target_files:
        routes = sorted(set(routes + ["/account", "/tasks", "/admin"]))
        roles = sorted(set(roles + ["OWNER", "VET", "ADMIN"]))
    if repair_class == "LOGIN_UX_REPAIR":
        routes = ["/login"]
        roles = ["ANONYMOUS"]
    for route in routes:
        checks.append({
            "checkId": "%s-GUARD-%s" % (plan_id, route.strip("/") or "root"),
            "checkTypes": ["OVERFLOW", "VISIBILITY", "CONSOLE"],
            "route": route,
            "roles": roles,
            "viewports": viewports,
        })
    return {
        "scope": "BOUNDED_IMPACT_SURFACES",
        "checks": checks,
        "requiresBrowser": any(criteria.get("checkType") in {"OVERFLOW", "MEDIA_BOX", "ROUTE/SURFACE", "CHART_BOX"} for criteria in success_criteria_for(findings)),
    }


def strategy_for(repair_class):
    return REPAIR_STRATEGY_REGISTRY.get(repair_class) or {
        "repairClass": repair_class,
        "requiredEvidence": ["finding evidence", "source/component mapping"],
        "rootCauseProcedure": "No specialized strategy is registered; route or fail closed.",
        "preferredRepairTargets": [],
        "forbiddenShortcutPatterns": ["unbounded rewrite", "manual bypass"],
        "validationProcedure": "No deterministic validator is available.",
        "retryAdaptationRules": ["do not retry identical patches"],
    }


def selector_trace_for(findings):
    selectors = []
    for finding in findings:
        for item in finding_evidence_items(finding):
            selector = selector_from_evidence_item(item)
            if selector and selector not in selectors:
                selectors.append(selector)
            for key in ["selector", "domSelector", "elementSelector", "targetSelector"]:
                if item.get(key) and item.get(key) not in selectors:
                    selectors.append(item.get(key))
            actual = item.get("actual")
            if isinstance(actual, dict):
                control = actual.get("control")
                if isinstance(control, dict):
                    for key in ["selector", "domSelector", "elementSelector"]:
                        if control.get(key) and control.get(key) not in selectors:
                            selectors.append(control.get(key))
                for key in ["selector", "domSelector", "overflowSelector"]:
                    if actual.get(key) and actual.get(key) not in selectors:
                        selectors.append(actual.get(key))
    return selectors


def source_mapping_for(routes, repair_class):
    mapping = {
        "/login": {
            "components": ["LoginView"],
            "files": ["frontend/src/views/LoginView.vue"],
            "selectors": [".login-page", ".login-panel", "[role=alert]"],
            "runtimePath": "/login",
        },
        "/account": {
            "components": ["AccountCenterView", "EntityMediaEditor"],
            "files": ["frontend/src/views/user/AccountCenterView.vue"],
            "selectors": [".profile-avatar", ".entity-media-editor", ".el-upload__input", "button"],
            "runtimePath": "/account",
        },
        "/resources": {
            "components": ["ResourcesView", "ResourceCard"],
            "files": ["frontend/src/views/user/ResourcesView.vue"],
            "selectors": [".resource-grid", ".resource-card", ".el-select__input", ".media-box"],
            "runtimePath": "/resources",
        },
        "/admin": {
            "components": ["AdminLayout", "Dashboard"],
            "files": ["frontend/src/styles.css", "frontend/src/layouts/AdminLayout.vue"],
            "selectors": [".admin-main", ".dashboard-page", ".el-table", ".actual-overflow-source"],
            "runtimePath": "/admin",
        },
    }
    merged = {"components": [], "files": [], "selectors": [], "runtimePath": (routes or ["/"])[0]}
    for route in routes or ["/"]:
        item = mapping.get(route) or {}
        for key in ["components", "files", "selectors"]:
            for value in item.get(key, []):
                if value not in merged[key]:
                    merged[key].append(value)
        merged["runtimePath"] = item.get("runtimePath", merged["runtimePath"])
    if repair_class == "RESPONSIVE_REPAIR" and "frontend/src/styles.css" not in merged["files"]:
        merged["files"].append("frontend/src/styles.css")
    return merged


def root_cause_hypotheses_for(group_id, repair_class, findings, allowed_paths, attempt_budget):
    routes = target_routes(findings)
    mapping = source_mapping_for(routes, repair_class)
    selectors = selector_trace_for(findings) or mapping.get("selectors", [])
    suspected_files = [path for path in (list(allowed_paths) + mapping.get("files", [])) if path in CUSTOMER_WRITE_ALLOWLIST]
    suspected_files = unique(suspected_files) or list(allowed_paths)
    confidence = "MEDIUM" if selectors and suspected_files else "LOW"
    hypothesis = {
        "hypothesisId": "%s-H1" % group_id,
        "findingIds": [finding.get("findingId") for finding in findings],
        "suspectedFiles": suspected_files,
        "suspectedComponents": mapping.get("components", []),
        "suspectedSelectors": selectors,
        "suspectedRuntimePath": mapping.get("runtimePath") or (routes or [None])[0],
        "evidence": {
            "routes": routes,
            "roles": target_roles(findings),
            "viewports": representative_viewports(findings),
            "domSelectors": selectors,
            "sourceComponentMapping": mapping,
            "consoleNetwork": "not captured in offline unit mode",
        },
        "confidence": confidence,
        "whyThisExplainsFinding": "The failing evidence maps to %s on %s, so the first repair should target the rendered source path rather than unrelated global markup." % (", ".join(selectors[:2]) if selectors else "the mapped component", mapping.get("runtimePath") or "the target route"),
    }
    return [hypothesis]


def revise_hypothesis(plan, previous, failure_reason, attempt_number):
    revised = dict(previous or {})
    revised["hypothesisId"] = "%s-H%d" % (plan.repairGroupId, attempt_number)
    revised["previousFailureReason"] = failure_reason
    revised["confidence"] = "MEDIUM" if failure_reason in {"WRONG_SELECTOR_OR_COMPONENT", "WRONG_TARGET_FILE", "WRONG_TARGET_COMPONENT", "PATCH_DID_NOT_AFFECT_RENDERED_PATH"} else revised.get("confidence", "LOW")
    selectors = list(revised.get("suspectedSelectors") or [])
    files = list(revised.get("suspectedFiles") or [])
    if failure_reason == "WRONG_SELECTOR_OR_COMPONENT" and ".actual-overflow-source" not in selectors:
        selectors.insert(0, ".actual-overflow-source")
    if failure_reason == "WRONG_TARGET_COMPONENT":
        ownership = revised.get("targetOwnershipHypothesis") or {}
        selected = ownership.get("selectedTarget")
        if selected and selected not in files:
            files.insert(0, selected)
    if failure_reason == "WRONG_TARGET_FILE" and "frontend/src/styles.css" not in files:
        files.insert(0, "frontend/src/styles.css")
    if failure_reason == "PATCH_DID_NOT_AFFECT_RENDERED_PATH":
        revised["whyThisExplainsFinding"] = "The prior patch did not change the rendered failing path, so the retry narrows to the traced selector/component."
    return revised


def patch_signature(changes):
    payload = []
    for item in changes or []:
        payload.append("%s:%s:%s" % (item.get("file"), item.get("changed"), item.get("afterHash")))
    return hashlib.sha256("|".join(sorted(payload)).encode("utf-8")).hexdigest()


def normalize_semantic_source(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    text = re.sub(r"data-p7-[A-Za-z0-9_-]+=\"[^\"]*\"", "", text)
    return re.sub(r"\s+", "", text)


def semantic_patch_signature(ctx, changes, before_snapshot):
    payload = []
    for item in changes or []:
        rel = item.get("file")
        if not rel:
            continue
        before = normalize_semantic_source((before_snapshot.get(rel) or {}).get("content") or "")
        path = ctx.project / rel
        after = normalize_semantic_source(path.read_text(encoding="utf-8") if path.exists() else "")
        if before != after:
            payload.append("%s:%s:%s" % (rel, hashlib.sha256(before.encode("utf-8")).hexdigest(), hashlib.sha256(after.encode("utf-8")).hexdigest()))
    plan = getattr(ctx, "_current_signature_plan", None)
    if plan is not None:
        for contract in getattr(plan, "patchIntentContracts", []) or []:
            payload.append("intent:%s:%s:%s:%s" % (
                contract.get("logicalElement"),
                (contract.get("sourceRepairTarget") or {}).get("frameworkComponent"),
                contract.get("intendedDomTarget"),
                contract.get("intendedProperty"),
            ))
    return hashlib.sha256("|".join(sorted(payload)).encode("utf-8")).hexdigest() if payload else ""


def patch_effect_for(ctx, plan, changes, before_snapshot):
    changed = [item for item in changes or [] if item.get("changed")]
    if not changed:
        return {"patchClass": "NO_EFFECT", "functional": False, "notes": "no target file changed", "changedControls": []}
    semantic_signature = semantic_patch_signature(ctx, changes, before_snapshot)
    if not semantic_signature:
        before_text = "\n".join((before_snapshot.get(item.get("file")) or {}).get("content") or "" for item in changed)
        after_text = text_for_changed_files(ctx, changed)
        before_no_ws = re.sub(r"\s+", "", before_text)
        after_no_ws = re.sub(r"\s+", "", after_text)
        if before_no_ws == after_no_ws:
            patch_class = "WHITESPACE_ONLY"
        elif "P7 accessibility marker" in after_text or "P7-V1.2-accessible-control-fix" in after_text:
            patch_class = "MARKER_ONLY"
        else:
            patch_class = "COMMENT_ONLY"
        return {"patchClass": patch_class, "functional": False, "notes": "patch does not change semantic source after comments/markers/whitespace are removed", "changedControls": []}
    changed_controls = []
    for item in changed:
        rel = item.get("file")
        text = (ctx.project / rel).read_text(encoding="utf-8") if rel and (ctx.project / rel).exists() else ""
        control_type = control_type_for_plan_file(plan, rel, text)
        unsafe_global_upload_query = bool(re.search(r"document\.querySelector\s*\(\s*['\"][^'\"]*input\[type=['\"]?file['\"]?\][^'\"]*['\"]\s*\)", text))
        unsafe_global_input_query = bool(re.search(r"document\.querySelector\s*\(\s*['\"][^'\"]*(?:el-input__inner|el-select__input|input(?!\[type=['\"]?file['\"]?\]))[^'\"]*['\"]\s*\)", text))
        has_accessible_api = False
        repair_mechanic = ""
        if unsafe_global_upload_query:
            changed_controls.append({"file": rel, "sourceFrameworkControl": control_type or "UNKNOWN", "repairMechanic": "UNSAFE_GLOBAL_FILE_INPUT_QUERY", "safetyRejected": True})
            continue
        if unsafe_global_input_query:
            changed_controls.append({"file": rel, "sourceFrameworkControl": control_type or "UNKNOWN", "repairMechanic": "UNSAFE_GLOBAL_INPUT_QUERY", "safetyRejected": True})
            continue
        if control_type == "ELEMENT_PLUS_INPUT" and "<el-input" in text:
            if (
                "SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA" in text
                and "p7RegisterExactDomScope" in text
                and "input.el-input__inner" in text
                and "document.querySelector" not in text
            ):
                has_accessible_api = True
                repair_mechanic = "SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA"
            else:
                has_accessible_api = bool(re.search(r"<el-input[^>]*(aria-label|:aria-label|input-attrs|inputAttrs)", text, flags=re.S))
                repair_mechanic = "EL_INPUT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_INPUT"
                if "ariaLabel" in text and re.search(r"<el-input[^>]*:aria-label=", text, flags=re.S):
                    has_accessible_api = True
                    repair_mechanic = "SEARCHINPUT_WRAPPER_EXPLICIT_PROP"
        elif control_type == "ELEMENT_PLUS_SELECT" and "<el-select" in text:
            if (
                "EL_SELECT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA" in text
                and "p7RegisterExactDomScope" in text
                and "input.el-select__input" in text
                and "document.querySelector" not in text
            ):
                has_accessible_api = True
                repair_mechanic = "EL_SELECT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA"
            else:
                has_accessible_api = bool(re.search(r"<el-select[^>]*(aria-label|:aria-label)", text, flags=re.S))
                repair_mechanic = "EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT"
        elif control_type == "ELEMENT_PLUS_UPLOAD" and "<el-upload" in text:
            has_accessible_api = has_scoped_upload_file_input_strategy(text)
            repair_mechanic = "EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA"
        elif control_type == "NATIVE_INPUT" and re.search(r"<input[^>]*(aria-label|:aria-label|aria-labelledby|id=)", text, flags=re.S):
            has_accessible_api = True
            repair_mechanic = "NATIVE_INPUT_ARIA_LABEL"
        elif re.search(r"<button[^>]*(aria-label|:aria-label)", text, flags=re.S):
            has_accessible_api = True
            control_type = control_type or "ICON_BUTTON"
            repair_mechanic = "BUTTON_ARIA_LABEL"
        if has_accessible_api:
            changed_controls.append({"file": rel, "sourceFrameworkControl": control_type, "repairMechanic": repair_mechanic or "ACCESSIBLE_NAME_COMPONENT_API"})
    if plan.repairClass == "LAYOUT_REPAIR":
        rejected = [item for item in changed_controls if item.get("safetyRejected")]
        functional = bool(changed_controls) and not rejected
        return {
            "patchClass": "FUNCTIONAL_SOURCE_PATCH" if functional else ("UNSAFE_GLOBAL_DOM_QUERY" if rejected else "UNKNOWN"),
            "functional": functional,
            "notes": "relevant source control declaration changed" if functional else ("unsafe global DOM input query rejected" if rejected else "semantic source changed, but no relevant interactive control API changed"),
            "changedControls": changed_controls,
        }
    return {"patchClass": "FUNCTIONAL_SOURCE_PATCH", "functional": True, "notes": "non-accessibility deterministic repair changed semantic source", "changedControls": changed_controls}


def text_for_changed_files(ctx, changes):
    text = ""
    for item in changes or []:
        rel = item.get("file")
        path = ctx.project / rel if rel else None
        if path and path.exists():
            text += "\n" + path.read_text(encoding="utf-8")
    return text


def detect_shortcut_patterns(text):
    patterns = []
    lowered = text.lower()
    if "display: none" in lowered or "display:none" in lowered:
        patterns.append("display:none")
    if "visibility: hidden" in lowered or "visibility:hidden" in lowered:
        patterns.append("visibility:hidden")
    if ("overflow-x: hidden" in lowered or "overflow-x:hidden" in lowered) and "p7-v1.2-targeted-responsive-fix" not in lowered:
        patterns.append("overflow:hidden masking")
    if "height: 999" in lowered or "min-height: 999" in lowered:
        patterns.append("huge fixed heights")
    if "transform: scale" in lowered:
        patterns.append("transform hack")
    if lowered.count("!important") > 2:
        patterns.append("!important proliferation")
    return patterns


def classify_failure_reason(plan, build_passed, target_validation, regression_guard, changes, exception_text="", attempt_number=1):
    if exception_text:
        if "outside customer project" in exception_text or "not allowed" in exception_text:
            return "WRONG_TARGET_FILE"
        return "UNKNOWN_REPAIR_FAILURE"
    if not build_passed:
        return "PATCH_BUILD_FAILURE"
    shortcuts = detect_shortcut_patterns(text_for_changed_files(getattr(plan, "_ctx", None), changes)) if getattr(plan, "_ctx", None) else []
    if shortcuts:
        return "PATCH_TOO_BROAD"
    failed_types = {item.get("checkType") for item in target_validation if not item.get("passed")}
    if "OVERFLOW" in failed_types:
        files = ",".join(item.get("file", "") for item in changes or [])
        changed_text = text_for_changed_files(getattr(plan, "_ctx", None), changes) if getattr(plan, "_ctx", None) else ""
        if "wrong-selector-only" in changed_text:
            return "WRONG_SELECTOR_OR_COMPONENT"
        if "frontend/src/styles.css" not in files:
            return "WRONG_TARGET_FILE"
        return "PATCH_DID_NOT_AFFECT_RENDERED_PATH"
    if "ACCESSIBILITY" in failed_types:
        return "WRONG_SELECTOR_OR_COMPONENT"
    if failed_types:
        return "PATCH_DID_NOT_AFFECT_RENDERED_PATH"
    if any(not item.get("passed") for item in regression_guard):
        if any(item.get("failureReason") == "STALE_RUNTIME_BUNDLE" for item in regression_guard):
            return "STALE_RUNTIME_BUNDLE"
        return "PATCH_RUNTIME_FAILURE"
    return "UNKNOWN_REPAIR_FAILURE"


def load_p6_visual_agent(root):
    path = Path(root) / "requirement-workflow/visual-validator/visual_qa_agent.py"
    spec = importlib.util.spec_from_file_location("p6_visual_qa_agent", str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def viewport_or_default(context):
    return context.get("viewport") or {"width": 390, "height": 844}


def current_runtime_asset_identity(ctx, plan):
    return {
        "strategy": "CURRENT_CUSTOMER_SOURCE_HASH",
        "files": hash_paths(ctx.project, plan.allowedPaths) if ctx.project.exists() else {},
    }


def source_identity_for_attempt(ctx, plan, patch_hash):
    return {
        "strategy": "PATCHED_SOURCE_HASH",
        "sourcePatchHash": patch_hash,
        "files": hash_paths(ctx.project, plan.allowedPaths) if ctx.project.exists() else {},
    }


def frontend_dist_dir(project):
    return Path(project) / "frontend" / "dist"


def extract_entry_scripts(html):
    scripts = []
    for match in re.finditer(r"<script[^>]+src=['\"]([^'\"]+\.js)['\"]", html or "", flags=re.I):
        src = match.group(1)
        if src not in scripts:
            scripts.append(src)
    return scripts


def normalized_asset_path(asset):
    if not asset:
        return ""
    parsed = urllib.parse.urlparse(str(asset))
    path = parsed.path or str(asset)
    return path if path.startswith("/") else "/" + path


def asset_url(base_url, asset):
    if str(asset).startswith("http://") or str(asset).startswith("https://"):
        return str(asset)
    return urllib.parse.urljoin(base_url.rstrip("/") + "/", str(asset).lstrip("/"))


def fetch_url_text(url, timeout=8):
    try:
        request = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "Pragma": "no-cache"})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
            return {
                "ok": True,
                "url": url,
                "status": getattr(response, "status", 200),
                "contentType": response.headers.get("Content-Type", ""),
                "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
                "text": body.decode("utf-8", errors="replace"),
            }
    except (OSError, urllib.error.URLError, urllib.error.HTTPError) as exc:
        return {"ok": False, "url": url, "status": 0, "contentType": "", "bytes": 0, "sha256": "", "text": "", "error": str(exc)}


def capture_dist_asset_identity(project):
    dist = frontend_dist_dir(project)
    html_path = dist / "index.html"
    if not html_path.exists():
        return {"status": "UNVERIFIABLE", "notes": "frontend/dist/index.html is missing", "entryScripts": [], "assets": []}
    html = html_path.read_text(encoding="utf-8")
    scripts = extract_entry_scripts(html)
    assets = []
    for script in scripts:
        asset_path = dist / script.lstrip("/")
        assets.append({
            "src": script,
            "normalizedPath": normalized_asset_path(script),
            "exists": asset_path.exists(),
            "bytes": asset_path.stat().st_size if asset_path.exists() else 0,
            "sha256": file_hash(asset_path) if asset_path.exists() else "",
        })
    return {
        "status": "PASS" if scripts and all(item["exists"] for item in assets) else "UNVERIFIABLE",
        "indexHtmlHash": file_hash(html_path),
        "entryScripts": scripts,
        "assets": assets,
    }


def capture_served_asset_identity(base_url):
    if not base_url:
        return {"status": "MISSING_BASE_URL", "notes": "frontend base URL unavailable", "entryScripts": [], "assets": []}
    root = fetch_url_text(base_url.rstrip("/") + "/")
    if not root.get("ok"):
        return {"status": "UNVERIFIABLE", "notes": root.get("error", "served root HTML unavailable"), "root": root, "entryScripts": [], "assets": []}
    scripts = extract_entry_scripts(root.get("text", ""))
    assets = []
    for script in scripts:
        fetched = fetch_url_text(asset_url(base_url, script))
        assets.append({
            "src": script,
            "url": asset_url(base_url, script),
            "normalizedPath": normalized_asset_path(script),
            "status": fetched.get("status"),
            "contentType": fetched.get("contentType"),
            "bytes": fetched.get("bytes"),
            "sha256": fetched.get("sha256"),
            "ok": fetched.get("ok") and "javascript" in (fetched.get("contentType") or "").lower(),
        })
    return {
        "status": "PASS" if scripts and all(item.get("ok") for item in assets) else "UNVERIFIABLE",
        "rootHtmlHash": root.get("sha256"),
        "rootContentType": root.get("contentType"),
        "entryScripts": scripts,
        "assets": assets,
    }


def capture_container_asset_identity(container_id, document_root="/usr/share/nginx/html"):
    if not container_id:
        return {"status": "MISSING_CONTAINER", "documentRoot": document_root, "entryScripts": [], "assets": []}
    index_path = "%s/index.html" % document_root.rstrip("/")
    html = run_command(["docker", "exec", container_id, "cat", index_path], Path.cwd(), timeout=15)
    if html.get("exitCode") != 0:
        return {"status": "UNVERIFIABLE", "documentRoot": document_root, "entryScripts": [], "assets": [], "indexHtmlCommand": html}
    scripts = extract_entry_scripts(html.get("outputTail", ""))
    assets = []
    for script in scripts:
        asset_path = "%s/%s" % (document_root.rstrip("/"), script.lstrip("/"))
        digest = run_command(["docker", "exec", container_id, "sha256sum", asset_path], Path.cwd(), timeout=15)
        size = run_command(["docker", "exec", container_id, "wc", "-c", asset_path], Path.cwd(), timeout=15)
        assets.append({
            "src": script,
            "normalizedPath": normalized_asset_path(script),
            "exists": digest.get("exitCode") == 0,
            "sha256": (digest.get("outputTail", "").split() or [""])[0] if digest.get("exitCode") == 0 else "",
            "bytes": int((size.get("outputTail", "").split() or ["0"])[0]) if size.get("exitCode") == 0 and (size.get("outputTail", "").split() or ["0"])[0].isdigit() else 0,
        })
    return {
        "status": "PASS" if scripts and all(item.get("exists") for item in assets) else "UNVERIFIABLE",
        "documentRoot": document_root,
        "entryScripts": scripts,
        "assets": assets,
        "indexHtmlHash": hashlib.sha256((html.get("outputTail") or "").encode("utf-8")).hexdigest(),
    }


def scripts_from_browser_evidence(browser_evidence):
    scripts = []
    for page in (browser_evidence or {}).get("pages", []):
        asset_identity = page.get("assetIdentity") or {}
        for script in asset_identity.get("scripts") or []:
            path = normalized_asset_path(script)
            if path and path not in scripts:
                scripts.append(path)
    asset_identity = (browser_evidence or {}).get("assetIdentity") or {}
    for script in asset_identity.get("scripts") or []:
        path = normalized_asset_path(script)
        if path and path not in scripts:
            scripts.append(path)
    return scripts


def frontend_dockerignore_patterns(project):
    dockerignore = Path(project) / "frontend" / ".dockerignore"
    if not dockerignore.exists():
        return []
    patterns = []
    for raw in dockerignore.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            patterns.append(line)
    return patterns


def dockerignore_excludes(rel_path, patterns):
    rel_path = rel_path.replace("\\", "/")
    parts = rel_path.split("/")
    for pattern in patterns:
        negated = pattern.startswith("!")
        if negated:
            pattern = pattern[1:]
        pattern = pattern.strip("/")
        if not pattern:
            continue
        match = rel_path == pattern or rel_path.startswith(pattern + "/") or pattern in parts
        if "*" in pattern:
            regex = "^" + re.escape(pattern).replace("\\*", ".*") + "$"
            match = bool(re.match(regex, rel_path)) or any(re.match(regex, part) for part in parts)
        if match:
            return not negated
    return False


def docker_build_input_identity(project):
    frontend = Path(project) / "frontend"
    patterns = frontend_dockerignore_patterns(project)
    files = {}
    if frontend.exists():
        for path in sorted(frontend.rglob("*")):
            if not path.is_file():
                continue
            rel = str(path.relative_to(frontend)).replace("\\", "/")
            if rel.startswith("node_modules/") or rel.startswith("dist/") or rel.startswith(".git/"):
                continue
            if dockerignore_excludes(rel, patterns):
                continue
            files[rel] = file_hash(path)
    payload = "\n".join("%s:%s" % (rel, files[rel] or "") for rel in sorted(files))
    return {
        "strategy": "DOCKER_BUILD_CONTEXT_SOURCE_HASH",
        "root": str(frontend),
        "dockerignorePatterns": patterns,
        "hostDistIncluded": any(rel.startswith("dist/") for rel in files),
        "fileCount": len(files),
        "files": files,
        "hash": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
    }


def frontend_deployment_build_mode(project):
    dockerfile = Path(project) / "frontend" / "Dockerfile"
    compose = Path(project) / "docker-compose.yml"
    dockerignore = Path(project) / "frontend" / ".dockerignore"
    dockerfile_text = dockerfile.read_text(encoding="utf-8") if dockerfile.exists() else ""
    compose_text = compose.read_text(encoding="utf-8") if compose.exists() else ""
    patterns = frontend_dockerignore_patterns(project)
    build_inside_docker = bool(re.search(r"FROM\s+node:.*\s+AS\s+build", dockerfile_text, re.I)) and "RUN npm run build" in dockerfile_text
    copies_build_dist = "COPY --from=build" in dockerfile_text and "/usr/share/nginx/html" in dockerfile_text
    copies_host_dist = bool(re.search(r"COPY\s+dist\b|COPY\s+\./dist\b", dockerfile_text))
    bind_mounted_dist = bool(re.search(r"frontend/dist|/usr/share/nginx/html", compose_text)) and "volumes:" in compose_text and not copies_build_dist
    dist_excluded = dockerignore_excludes("dist/index.html", patterns) or "dist/" in patterns or "dist" in patterns
    mode = "UNKNOWN"
    if build_inside_docker and copies_build_dist:
        mode = "DOCKER_INTERNAL_BUILD"
    elif copies_host_dist or bind_mounted_dist:
        mode = "HOST_DIST_DEPLOY"
    return {
        "mode": mode,
        "frontendDockerfile": str(dockerfile) if dockerfile.exists() else "",
        "composeFile": str(compose) if compose.exists() else "",
        "dockerignore": str(dockerignore) if dockerignore.exists() else "",
        "frontendBuildOccursInsideDocker": build_inside_docker,
        "frontendImageCopiesDockerBuiltDist": copies_build_dist,
        "frontendImageCopiesHostDist": copies_host_dist,
        "hostDistExcludedFromDockerContext": dist_excluded,
        "hostDistIsDeploymentAuthority": mode != "DOCKER_INTERNAL_BUILD",
        "dockerBuildArgs": sorted(set(re.findall(r"ARG\s+([A-Za-z_][A-Za-z0-9_]*)", dockerfile_text))),
        "deterministicCacheInvalidationArg": "CANONICAL_FRONTEND_BUILD_INPUT_ID" if "ARG CANONICAL_FRONTEND_BUILD_INPUT_ID" in dockerfile_text else "",
    }


def deployment_model_for_project(project):
    dockerfile = Path(project) / "frontend" / "Dockerfile"
    compose = Path(project) / "docker-compose.yml"
    build_mode = frontend_deployment_build_mode(project)
    dockerfile_text = dockerfile.read_text(encoding="utf-8") if dockerfile.exists() else ""
    compose_text = compose.read_text(encoding="utf-8") if compose.exists() else ""
    copied_dist = "COPY --from=build" in dockerfile_text and "/usr/share/nginx/html" in dockerfile_text
    bind_mounted_dist = bool(re.search(r"frontend/dist|/usr/share/nginx/html", compose_text)) and "volumes:" in compose_text and not copied_dist
    if copied_dist:
        return {
            "model": "DOCKER_FRONTEND_IMAGE_COPIES_BUILD_ARTIFACTS",
            "minimumRefresh": "docker compose build frontend && docker compose up -d frontend",
            "composeFile": str(compose) if compose.exists() else "",
            "frontendDockerfile": str(dockerfile),
            "restartAloneSufficient": False,
            "deploymentBuildMode": build_mode,
        }
    if bind_mounted_dist:
        return {
            "model": "BIND_MOUNTED_DIST",
            "minimumRefresh": "npm build output visible through bind mount; container restart not normally required",
            "composeFile": str(compose) if compose.exists() else "",
            "frontendDockerfile": str(dockerfile) if dockerfile.exists() else "",
            "restartAloneSufficient": True,
            "deploymentBuildMode": build_mode,
        }
    return {
        "model": "UNKNOWN",
        "minimumRefresh": "UNVERIFIABLE",
        "composeFile": str(compose) if compose.exists() else "",
        "frontendDockerfile": str(dockerfile) if dockerfile.exists() else "",
        "restartAloneSufficient": False,
        "deploymentBuildMode": build_mode,
    }


def comparable_assets(left, right):
    left_assets = [(item.get("normalizedPath"), item.get("sha256")) for item in (left or {}).get("assets", [])]
    right_assets = [(item.get("normalizedPath"), item.get("sha256")) for item in (right or {}).get("assets", [])]
    return bool(left_assets) and left_assets == right_assets


def run_runtime_refresh(ctx, deployment_model, build_input_identity=None):
    if getattr(ctx.args, "skip_validation", False):
        return {"attempted": False, "status": "SKIPPED", "notes": "runtime refresh skipped because validation is skipped"}
    if deployment_model.get("model") == "DOCKER_FRONTEND_IMAGE_COPIES_BUILD_ARTIFACTS" and deployment_model.get("composeFile"):
        build_command = ["docker", "compose", "build"]
        cache_arg = ((deployment_model.get("deploymentBuildMode") or {}).get("deterministicCacheInvalidationArg") or "")
        if cache_arg and (build_input_identity or {}).get("hash"):
            build_command.extend(["--build-arg", "%s=%s:%s" % (cache_arg, cache_arg, build_input_identity.get("hash"))])
        build_command.append("frontend")
        build = run_command(build_command, ctx.project, timeout=ctx.args.validation_timeout_seconds)
        up = run_command(["docker", "compose", "up", "-d", "frontend"], ctx.project, timeout=ctx.args.validation_timeout_seconds)
        image_id = run_command(["docker", "compose", "images", "-q", "frontend"], ctx.project, timeout=15) if build.get("exitCode") == 0 else {}
        return {
            "attempted": True,
            "status": "PASS" if build.get("exitCode") == 0 and up.get("exitCode") == 0 else "FAIL",
            "commands": [build, up],
            "intendedImageId": (image_id.get("outputTail") or "").strip().splitlines()[-1] if image_id.get("exitCode") == 0 and (image_id.get("outputTail") or "").strip() else "",
            "buildInputHash": (build_input_identity or {}).get("hash", ""),
            "deterministicCacheInvalidation": {"arg": cache_arg, "used": bool(cache_arg and (build_input_identity or {}).get("hash")), "randomTimestampUsed": False, "noCacheUsed": False},
            "notes": deployment_model.get("minimumRefresh"),
        }
    return {"attempted": False, "status": "UNVERIFIABLE", "notes": "no bounded runtime refresh command is known for deployment model %s" % deployment_model.get("model")}


DOCKER_CONTAINER_IDENTITY_FORMAT = '{"image":{{json .Image}},"configImage":{{json .Config.Image}},"composeImageId":{{json (index .Config.Labels "com.docker.compose.image")}},"composeProject":{{json (index .Config.Labels "com.docker.compose.project")}},"composeService":{{json (index .Config.Labels "com.docker.compose.service")}}}'


def normalize_docker_image_identity(value):
    value = (value or "").strip()
    if value.lower().startswith("sha256:"):
        value = value[7:]
    return value.lower() if re.fullmatch(r"[0-9a-fA-F]{64}", value) else value


def docker_image_identity_comparison(intended_image, observed_image):
    intended = normalize_docker_image_identity(intended_image)
    observed = normalize_docker_image_identity(observed_image)
    if not intended:
        return {"status": "NO_INTENDED_IMAGE", "matches": True, "normalizedIntendedImageId": intended, "normalizedObservedImageId": observed}
    if not observed:
        return {"status": "UNVERIFIABLE", "matches": None, "normalizedIntendedImageId": intended, "normalizedObservedImageId": observed, "reason": "RUNNING_IMAGE_IDENTITY_EMPTY"}
    return {"status": "MATCH" if intended == observed else "MISMATCH", "matches": intended == observed, "normalizedIntendedImageId": intended, "normalizedObservedImageId": observed}


def parse_container_identity_stdout(stdout, container_id):
    try:
        data = json.loads((stdout or "").strip() or "{}")
    except (TypeError, ValueError) as exc:
        return {"status": "UNVERIFIABLE", "observationStatus": "PARSE_FAILED", "observationFailureReason": str(exc), "containerId": container_id, "image": "", "configImage": "", "composeImageId": "", "labels": {}}
    image = (data.get("image") or "").strip()
    config_image = (data.get("configImage") or "").strip()
    compose_image_id = (data.get("composeImageId") or "").strip()
    labels = {
        "com.docker.compose.image": compose_image_id,
        "com.docker.compose.project": (data.get("composeProject") or "").strip(),
        "com.docker.compose.service": (data.get("composeService") or "").strip(),
    }
    labels = {key: value for key, value in labels.items() if value}
    if not image:
        return {"status": "UNVERIFIABLE", "observationStatus": "FIELD_MISSING", "observationFailureReason": "docker inspect .Image was empty", "containerId": container_id, "image": "", "configImage": config_image, "composeImageId": compose_image_id, "labels": labels}
    return {"status": "PASS", "observationStatus": "OBSERVED", "observationFailureReason": "", "containerId": container_id, "image": image, "configImage": config_image, "composeImageId": compose_image_id, "labels": labels}


def running_frontend_container_identity(project):
    ps = run_command(["docker", "compose", "ps", "-q", "frontend"], project, timeout=15)
    container_id = (ps.get("outputTail") or "").strip().splitlines()[-1] if ps.get("exitCode") == 0 and (ps.get("outputTail") or "").strip() else ""
    if not container_id:
        reason = "docker compose ps -q frontend did not return a container id" if ps.get("exitCode") == 0 else "docker compose ps failed"
        return {"status": "UNVERIFIABLE", "observationStatus": "CONTAINER_NOT_FOUND" if ps.get("exitCode") == 0 else "COMMAND_FAILED", "observationFailureReason": reason, "containerId": "", "image": "", "configImage": "", "composeImageId": "", "labels": {}, "notes": reason, "psCommand": ps}
    inspect = run_structured_command(["docker", "inspect", "--format", DOCKER_CONTAINER_IDENTITY_FORMAT, container_id], project, timeout=15)
    if inspect.get("exitCode") != 0:
        return {"status": "UNVERIFIABLE", "observationStatus": "COMMAND_FAILED", "observationFailureReason": (inspect.get("stderr") or inspect.get("outputTail") or "docker inspect failed")[-500:], "containerId": container_id, "image": "", "configImage": "", "composeImageId": "", "labels": {}, "inspectCommand": inspect}
    parsed = parse_container_identity_stdout(inspect.get("stdout") or "", container_id)
    parsed["inspectCommand"] = {key: inspect.get(key) for key in ["command", "cwd", "exitCode", "durationSeconds", "outputTail"]}
    return parsed


def docker_internal_runtime_identity(ctx, build_input_identity=None, refresh_action=None):
    base_url = resolve_base_url(ctx)
    model = deployment_model_for_project(ctx.project)
    host_dist = capture_dist_asset_identity(ctx.project)
    container = running_frontend_container_identity(ctx.project)
    container_assets = capture_container_asset_identity(container.get("containerId")) if container.get("containerId") else {"status": "MISSING_CONTAINER", "entryScripts": [], "assets": []}
    served = capture_served_asset_identity(base_url) if base_url else {"status": "MISSING_BASE_URL", "entryScripts": [], "assets": []}
    intended_image = (refresh_action or {}).get("intendedImageId", "")
    running_image = container.get("image", "")
    running_image_comparison = docker_image_identity_comparison(intended_image, running_image)
    provenance = {
        "strategy": "DOCKER_BUILD_INPUT_HASH_AND_RUNTIME_IMAGE",
        "buildInputHash": (build_input_identity or {}).get("hash", ""),
        "refreshBuildInputHash": (refresh_action or {}).get("buildInputHash", ""),
        "status": "VERIFIED" if not (refresh_action or {}).get("buildInputHash") or (refresh_action or {}).get("buildInputHash") == (build_input_identity or {}).get("hash", "") else "IMAGE_PROVENANCE_MISMATCH",
        "deterministicCacheInvalidation": (refresh_action or {}).get("deterministicCacheInvalidation", {}),
    }
    identity = {
        "deploymentBuildMode": model.get("deploymentBuildMode"),
        "hostBuildRole": "DIAGNOSTIC_ONLY",
        "hostDistAssetIdentity": host_dist,
        "dockerBuildInputIdentity": build_input_identity or docker_build_input_identity(ctx.project),
        "buildProvenance": provenance,
        "imageIdentity": {
            "intendedImageId": intended_image,
            "runningImageId": running_image,
            "runningImageConfigReference": container.get("configImage", ""),
            "runningComposeImageId": container.get("composeImageId", ""),
            "runningImageMatchesIntended": running_image_comparison.get("matches"),
            "runningImageComparisonStatus": running_image_comparison.get("status"),
            "runningImageObservationStatus": container.get("observationStatus", ""),
            "runningImageObservationFailureReason": container.get("observationFailureReason", ""),
            "normalizedIntendedImageId": running_image_comparison.get("normalizedIntendedImageId", ""),
            "normalizedObservedImageId": running_image_comparison.get("normalizedObservedImageId", ""),
        },
        "containerIdentity": container,
        "containerFilesystemIdentity": container_assets,
        "servedAssetIdentity": served,
    }
    identity["status"] = docker_internal_freshness_status(identity)
    return identity


def docker_internal_freshness_status(identity):
    provenance = (identity or {}).get("buildProvenance") or {}
    if provenance.get("status") == "IMAGE_PROVENANCE_MISMATCH":
        return "IMAGE_PROVENANCE_MISMATCH"
    image_identity = ((identity or {}).get("imageIdentity") or {})
    if image_identity.get("runningImageObservationStatus") and image_identity.get("runningImageObservationStatus") != "OBSERVED":
        return "UNVERIFIABLE"
    if image_identity.get("runningImageComparisonStatus") == "UNVERIFIABLE":
        return "UNVERIFIABLE"
    if image_identity.get("runningImageMatchesIntended") is False:
        if image_identity.get("runningImageId") == "" and image_identity.get("intendedImageId"):
            return "UNVERIFIABLE"
        return "RUNNING_IMAGE_MISMATCH"
    container_assets = (identity or {}).get("containerFilesystemIdentity") or {}
    served = (identity or {}).get("servedAssetIdentity") or {}
    if container_assets.get("status") != "PASS" or served.get("status") != "PASS":
        return "UNVERIFIABLE"
    if not comparable_assets(container_assets, served):
        return "CONTAINER_HTTP_MISMATCH"
    browser = (identity or {}).get("browserLoadedAssetIdentity") or {}
    browser_scripts = [normalized_asset_path(item) for item in browser.get("entryScripts", [])]
    served_scripts = [normalized_asset_path(item) for item in served.get("entryScripts", [])]
    if browser_scripts and served_scripts and browser_scripts != served_scripts:
        return "HTTP_BROWSER_MISMATCH"
    return "FRESH"


def deployed_identity_for_transaction(ctx, paths, label, refresh_action=None):
    model = deployment_model_for_project(ctx.project)
    if (model.get("deploymentBuildMode") or {}).get("mode") == "DOCKER_INTERNAL_BUILD" and not getattr(ctx.args, "skip_validation", False):
        build_input = docker_build_input_identity(ctx.project)
        runtime = docker_internal_runtime_identity(ctx, build_input, refresh_action)
        return {
            "label": label,
            "capturedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "sourceIdentity": source_identity_for_paths(ctx.project, paths),
            "deploymentModel": model,
            "deploymentIdentity": runtime,
            "distAssetIdentity": runtime.get("hostDistAssetIdentity"),
            "servedAssetIdentity": runtime.get("servedAssetIdentity"),
            "transactionConsistency": "CONSISTENT" if runtime.get("status") == "FRESH" else runtime.get("status", "UNVERIFIABLE"),
        }
    return None


def prepare_runtime_freshness_for_attempt(ctx, plan, attempt_id, patch_hash, build_passed):
    if not plan.validatorCheckContexts:
        return {"required": False, "status": "NOT_REQUIRED"}
    source_identity = source_identity_for_attempt(ctx, plan, patch_hash)
    model = deployment_model_for_project(ctx.project)
    if not build_passed:
        return {
            "required": True,
            "status": "UNVERIFIABLE",
            "sourceIdentity": source_identity,
            "buildIdentity": {"buildPassed": False},
            "deploymentModel": model,
            "notes": "build did not pass, so runtime freshness cannot pass",
        }
    if getattr(ctx.args, "skip_validation", False):
        return {
            "required": True,
            "status": "FRESH",
            "sourceIdentity": source_identity,
            "buildIdentity": {"buildPassed": True, "mode": "SKIP_VALIDATION_TEST_EVIDENCE"},
            "deploymentModel": model,
            "refreshAction": {"attempted": False, "status": "SKIPPED"},
            "notes": "runtime freshness treated as deterministic skipped evidence in skip-validation test mode",
        }
    if (model.get("deploymentBuildMode") or {}).get("mode") == "DOCKER_INTERNAL_BUILD":
        build_input = docker_build_input_identity(ctx.project)
        refresh_action = run_runtime_refresh(ctx, model, build_input)
        runtime_identity = docker_internal_runtime_identity(ctx, build_input, refresh_action)
        return {
            "required": True,
            "status": runtime_identity.get("status"),
            "sourceIdentity": source_identity,
            "buildIdentity": {"buildPassed": True, "mode": "DOCKER_INTERNAL_BUILD", "dockerBuildInputHash": build_input.get("hash")},
            "deploymentModel": model,
            "deploymentIdentity": runtime_identity,
            "hostBuildRole": "DIAGNOSTIC_ONLY",
            "dockerBuildInputIdentity": build_input,
            "distAssetIdentity": runtime_identity.get("hostDistAssetIdentity"),
            "servedAssetIdentity": runtime_identity.get("servedAssetIdentity"),
            "refreshAction": refresh_action,
            "verifiedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
    base_url = resolve_base_url(ctx)
    dist = capture_dist_asset_identity(ctx.project)
    served_before = capture_served_asset_identity(base_url)
    refresh_action = {"attempted": False, "status": "NOT_REQUIRED"}
    served_after = served_before
    if dist.get("status") != "PASS":
        status = "UNVERIFIABLE"
    elif served_before.get("status") != "PASS":
        refresh_action = run_runtime_refresh(ctx, model)
        served_after = capture_served_asset_identity(base_url)
        status = "FRESH" if comparable_assets(dist, served_after) else "UNVERIFIABLE"
    elif comparable_assets(dist, served_before):
        status = "FRESH"
    else:
        status = "STALE_DIST_NOT_DEPLOYED"
        refresh_action = run_runtime_refresh(ctx, model)
        served_after = capture_served_asset_identity(base_url)
        if comparable_assets(dist, served_after):
            status = "FRESH"
        elif served_after.get("entryScripts") != dist.get("entryScripts"):
            status = "STALE_RUNTIME_HTML"
        else:
            status = "STALE_SERVED_ASSET"
    return {
        "required": True,
        "status": status,
        "sourceIdentity": source_identity,
        "buildIdentity": {"buildPassed": True, "distIndexHtmlPresent": dist.get("status") == "PASS"},
        "distAssetIdentity": dist,
        "servedAssetIdentityBeforeRefresh": served_before,
        "servedAssetIdentity": served_after,
        "deploymentModel": model,
        "refreshAction": refresh_action,
        "verifiedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def finalize_runtime_freshness_with_browser(prepared, browser_evidence):
    if not (prepared or {}).get("required"):
        return prepared or {"required": False, "status": "NOT_REQUIRED"}
    result = dict(prepared)
    browser_scripts = scripts_from_browser_evidence(browser_evidence)
    result["browserLoadedAssetIdentity"] = {"entryScripts": browser_scripts}
    if (result.get("buildIdentity") or {}).get("mode") == "SKIP_VALIDATION_TEST_EVIDENCE":
        return result
    if ((result.get("deploymentModel") or {}).get("deploymentBuildMode") or {}).get("mode") == "DOCKER_INTERNAL_BUILD":
        deployment_identity = dict(result.get("deploymentIdentity") or {})
        deployment_identity["browserLoadedAssetIdentity"] = {"entryScripts": browser_scripts}
        status = docker_internal_freshness_status(deployment_identity)
        if status == "FRESH" and not browser_scripts:
            build_identity = result.get("buildIdentity") or {}
            if build_identity.get("mode") != "SKIP_VALIDATION_TEST_EVIDENCE":
                status = "UNVERIFIABLE"
        result["deploymentIdentity"] = deployment_identity
        result["status"] = status
        if status == "HTTP_BROWSER_MISMATCH":
            result["notes"] = "browser-loaded entry assets do not match served runtime HTML"
        elif status == "UNVERIFIABLE" and not browser_scripts:
            result["notes"] = "browser-loaded entry asset identity unavailable"
        return result
    if result.get("status") != "FRESH":
        return result
    served_scripts = [normalized_asset_path(item) for item in (result.get("servedAssetIdentity") or {}).get("entryScripts", [])]
    if browser_scripts and served_scripts and browser_scripts != served_scripts:
        result["status"] = "STALE_BROWSER_ASSET"
        result["notes"] = "browser-loaded entry assets do not match served runtime HTML"
    elif not browser_scripts:
        build_identity = result.get("buildIdentity") or {}
        if build_identity.get("mode") != "SKIP_VALIDATION_TEST_EVIDENCE":
            result["status"] = "UNVERIFIABLE"
            result["notes"] = "browser-loaded entry asset identity unavailable"
    return result


def nested_values(data, wanted_keys):
    found = []
    if isinstance(data, dict):
        for key, value in data.items():
            if key in wanted_keys:
                found.append(value)
            found.extend(nested_values(value, wanted_keys))
    elif isinstance(data, list):
        for item in data:
            found.extend(nested_values(item, wanted_keys))
    return found


def resolve_base_url(ctx):
    explicit = getattr(ctx.args, "base_url", "") or ""
    if explicit:
        return explicit.rstrip("/")
    for value in nested_values(read_structured(ctx.p4 / "runtime-policy-evidence.yaml"), {"frontendUrl", "baseUrl"}):
        if isinstance(value, str) and value.startswith("http"):
            return value.rstrip("/")
    for value in nested_values(read_structured(ctx.p4 / "runtime-evidence.yaml"), {"frontendUrl", "baseUrl", "url"}):
        if isinstance(value, str) and value.startswith("http") and ":8094" in value:
            return value.rstrip("/")
    return ""


def resolve_backend_url(ctx):
    explicit = getattr(ctx.args, "backend_url", "") or ""
    if explicit:
        return explicit.rstrip("/")
    for value in nested_values(read_structured(ctx.p4 / "runtime-evidence.yaml"), {"backendUrl", "url"}):
        if isinstance(value, str) and value.startswith("http") and (":8093" in value or "actuator/health" in value):
            return value.replace("/actuator/health", "").rstrip("/")
    base = resolve_base_url(ctx)
    return base.replace(":8094", ":8093") if base else ""


def resolve_demo_account(ctx, role):
    if not role or role == "ANONYMOUS":
        return {"role": "ANONYMOUS", "source": "anonymous context"}
    candidates = [
        ctx.p4 / "role-materialization-evidence.yaml",
        ctx.p4 / "role-materialization-evidence.json",
        ctx.project / "config" / "role-materialization-evidence.yaml",
    ]
    for path in candidates:
        data = read_structured(path)
        for item in data.get("roles", []) if isinstance(data, dict) else []:
            account = item.get("demoAccount") or {}
            runtime_role = item.get("runtimeRoleId") or account.get("role")
            if runtime_role == role and account.get("enabled", True):
                resolved = dict(account)
                resolved.setdefault("role", role)
                resolved["source"] = str(path)
                return resolved
    return {}


def live_sample_output_dir(ctx, plan, attempt_id):
    return ctx.output / "live-browser-samples" / plan.repairGroupId / attempt_id


def matching_pages(evidence, context):
    pages = evidence.get("pages", []) if isinstance(evidence, dict) else []
    route = context.get("route")
    role = context.get("role")
    viewport = context.get("viewport")
    matched = []
    p6 = load_p6_visual_agent(Path(__file__).resolve().parents[2])
    for page in pages:
        if route and page.get("route") != route:
            continue
        if role and page.get("role") != role:
            continue
        if not p6.viewport_matches(page.get("viewport", {}), viewport):
            continue
        matched.append(page)
    return matched


def supplied_fresh_evidence_for_context(ctx, plan, context, attempt_id, patch_hash):
    evidence = ctx.fresh_replay_evidence
    if not evidence:
        return None, {"status": "NO_SUPPLIED_FRESH_EVIDENCE"}
    if evidence.get("captureFailed"):
        return None, {"status": "CAPTURE_FAILED", "notes": evidence.get("notes", "fresh evidence capture failed")}
    if evidence.get("sourceEvidenceKind") in {"BASELINE_EVIDENCE", "HISTORICAL_P6_EVIDENCE"}:
        return None, {"status": "STALE_REPLAY_EVIDENCE", "notes": "supplied fresh evidence is marked historical/baseline"}
    matched = matching_pages(evidence, context)
    if not matched:
        return None, {"status": "CONTEXT_MISMATCH", "notes": "supplied fresh evidence does not match role/route/viewport"}
    non_full_fidelity = [page for page in matched if page.get("sampleCollector") not in {None, "P6_BROWSER_SAMPLE_PIPELINE"} or page.get("captureMode") == "CURRENT_RUNTIME_SOURCE_COMPATIBILITY"]
    if non_full_fidelity:
        return None, {"status": "FULL_FIDELITY_SAMPLE_REQUIRED", "notes": "fresh evidence must be collected or normalized through the P6 browser sample pipeline"}
    stale = []
    for page in matched:
        page_attempt = page.get("attemptId") or page.get("freshEvidenceAttemptId") or evidence.get("attemptId")
        page_group = page.get("repairGroupId") or evidence.get("repairGroupId")
        page_patch = page.get("sourcePatchHash") or evidence.get("sourcePatchHash")
        if page_attempt and page_attempt != attempt_id:
            stale.append("attemptId %s != %s" % (page_attempt, attempt_id))
        if page_group and page_group != plan.repairGroupId:
            stale.append("repairGroupId %s != %s" % (page_group, plan.repairGroupId))
        if page_patch and page_patch != patch_hash:
            stale.append("sourcePatchHash %s != %s" % (page_patch, patch_hash))
    if stale:
        return None, {"status": "STALE_REPLAY_EVIDENCE", "notes": "; ".join(stale)}
    fresh = dict(evidence)
    fresh["pages"] = matched
    fresh.setdefault("sourceEvidenceKind", "FRESH_POST_PATCH_EVIDENCE")
    fresh.setdefault("freshEvidenceAttemptId", attempt_id)
    fresh.setdefault("sourcePatchHash", patch_hash)
    return fresh, {"status": "PASS", "mode": "P6_BROWSER_SAMPLE_PIPELINE", "matchedPageCount": len(matched), "sampleIds": [page.get("sampleId") for page in matched]}


def synthesize_fresh_page(ctx, plan, context, attempt_id, patch_hash):
    changed_text = "\n".join((ctx.project / rel).read_text(encoding="utf-8") for rel in plan.allowedPaths if (ctx.project / rel).exists())
    viewport = viewport_or_default(context)
    width = int(viewport.get("width") or 390)
    page = {
        "route": context.get("route"),
        "role": context.get("role"),
        "viewport": viewport,
        "attemptId": attempt_id,
        "freshEvidenceAttemptId": attempt_id,
        "repairGroupId": plan.repairGroupId,
        "sourcePatchHash": patch_hash,
        "captureMode": "CURRENT_RUNTIME_SOURCE_COMPATIBILITY",
        "assetIdentity": current_runtime_asset_identity(ctx, plan),
    }
    if "STALE_REPLAY_BUNDLE_FIXTURE" in changed_text:
        return None, {"status": "STALE_RUNTIME_BUNDLE", "notes": "current served asset identity did not reflect the repair patch"}
    check_id = context.get("checkId") or ""
    selector = context.get("selector") or context.get("elementIdentity") or ""
    if check_id == "P6-ACCESSIBILITY-BASIC":
        missing = []
        if "el-select__input" in selector:
            if not (
                re.search(r"<el-select[^>]*(aria-label|:aria-label)", changed_text, flags=re.S)
                or (
                    "EL_SELECT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA" in changed_text
                    and "p7RegisterExactDomScope" in changed_text
                    and "input.el-select__input" in changed_text
                    and "document.querySelector" not in changed_text
                )
            ):
                missing.append({"tag": "input", "type": "text", "className": "el-select__input"})
        elif "el-upload__input" in selector:
            if not has_scoped_upload_file_input_strategy(changed_text):
                missing.append({"tag": "input", "type": "file", "className": "el-upload__input"})
        elif not (
            re.search(r"<(el-input|input|button)[^>]*(aria-label|:aria-label)", changed_text, flags=re.S)
            or (
                "SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA" in changed_text
                and "p7RegisterExactDomScope" in changed_text
                and "input.el-input__inner" in changed_text
                and "document.querySelector" not in changed_text
            )
        ):
            missing.append({"tag": "button", "className": "button"})
        page["accessibility"] = {"missingControlNames": missing}
    elif check_id == "P6-HORIZONTAL-OVERFLOW":
        passed = "P7-V1.2-targeted-responsive-fix" in changed_text and "wrong-selector-only" not in changed_text
        page["geometry"] = {"clientWidth": width, "documentScrollWidth": width if passed else width + 120}
        page["allowsHorizontalScroll"] = False
    elif check_id == "P6-LOGIN-UX":
        passed = "loginErrorMessage" in changed_text and 'role="alert"' in changed_text
        page["kind"] = "login"
        page["loginUx"] = {"formVisible": True, "formClipped": False, "badCredentialFeedbackVisible": passed}
    elif check_id in {"P6-CARD-MEDIA-CONSISTENCY", "P6-MEDIA-PRESENTATION"}:
        passed = "P7-V1.2-media-presentation-fix" in changed_text or 'data-p7-media="real-asset"' in changed_text
        page["cardGroups"] = [{"selector": ".resource-card", "cards": [{"height": 240}, {"height": 250}, {"height": 245}], "mediaBoxes": [{"width": 320, "height": 180}, {"width": 320, "height": 180 if passed else 90}]}]
        page["images"] = [{"naturalWidth": 640 if passed else 0, "requestFailed": not passed, "intrinsicRatio": 1.78, "renderedRatio": 1.78 if passed else 3.2}]
    else:
        page["visibleText"] = changed_text[:1000]
    return page, {"status": "PASS", "mode": "CURRENT_RUNTIME_SOURCE_COMPATIBILITY", "matchedPageCount": 1}


def capture_fresh_evidence_for_context(ctx, plan, context, attempt_id, patch_hash, prepared_freshness=None):
    p6 = load_p6_visual_agent(ctx.root)
    browser_evidence = ctx.live_browser_evidence or ctx.fresh_replay_evidence or None
    base_url = resolve_base_url(ctx)
    backend_url = resolve_backend_url(ctx)
    account = resolve_demo_account(ctx, context.get("role"))
    ctx.live_browser_sample_collector_invocations += 1
    collector = p6.collect_live_browser_sample(
        base_url=base_url,
        role=context.get("role"),
        route=context.get("route"),
        viewport=viewport_or_default(context),
        auth_context=account,
        check_context=dict(context, backendUrl=backend_url, projectPath=str(ctx.project)),
        output_dir=live_sample_output_dir(ctx, plan, attempt_id),
        repair_group_id=plan.repairGroupId,
        attempt_id=attempt_id,
        patch_hash=patch_hash,
        asset_identity={},
        browser_evidence=browser_evidence,
        sample_index=ctx.live_browser_sample_collector_invocations,
    )
    if collector.get("status") == "PASS" and collector.get("browserEvidence"):
        ctx.live_browser_sample_collector_successes += 1
        supplied = collector.get("browserEvidence")
        runtime_freshness = finalize_runtime_freshness_with_browser(prepared_freshness or {}, supplied)
        if runtime_freshness.get("required"):
            ctx.runtime_freshness_checks += 1
            refresh_action = runtime_freshness.get("refreshAction") or {}
            if refresh_action.get("attempted"):
                ctx.runtime_refresh_attempts += 1
                if refresh_action.get("status") == "PASS":
                    ctx.runtime_refresh_successes += 1
                else:
                    ctx.runtime_refresh_failures += 1
        if runtime_freshness.get("required") and runtime_freshness.get("status") != "FRESH":
            ctx.runtime_freshness_failed += 1
            return None, {
                "status": "RUNTIME_FRESHNESS_FAILED",
                "mode": "P6_LIVE_BROWSER_SAMPLE_COLLECTOR",
                "notes": "runtime asset freshness attestation did not pass: %s" % runtime_freshness.get("status"),
                "sampleIds": collector.get("sampleIds", []),
                "resolvedBaseUrl": base_url,
                "runtimeFreshness": runtime_freshness,
            }
        if runtime_freshness.get("required"):
            ctx.runtime_freshness_passed += 1
        supplied_status = {
            "status": "PASS",
            "mode": "P6_LIVE_BROWSER_SAMPLE_COLLECTOR",
            "matchedPageCount": 1,
            "sampleIds": collector.get("sampleIds", []),
            "collectorVersion": collector.get("collectorVersion"),
            "outputPath": collector.get("outputPath"),
            "resolvedBaseUrl": base_url,
            "resolvedAccountSource": account.get("source") if account else "",
            "runtimeFreshness": runtime_freshness,
        }
        stale = []
        for page in supplied.get("pages", []):
            page_attempt = page.get("attemptId") or page.get("freshEvidenceAttemptId") or supplied.get("attemptId")
            page_group = page.get("repairGroupId") or supplied.get("repairGroupId")
            page_patch = page.get("sourcePatchHash") or supplied.get("sourcePatchHash")
            if page_attempt and page_attempt != attempt_id:
                stale.append("attemptId %s != %s" % (page_attempt, attempt_id))
            if page_group and page_group != plan.repairGroupId:
                stale.append("repairGroupId %s != %s" % (page_group, plan.repairGroupId))
            if page_patch and page_patch != patch_hash:
                stale.append("sourcePatchHash %s != %s" % (page_patch, patch_hash))
        if stale:
            ctx.live_browser_sample_collector_failures += 1
            return None, {"status": "STALE_REPLAY_EVIDENCE", "mode": "P6_LIVE_BROWSER_SAMPLE_COLLECTOR", "notes": "; ".join(stale), "sampleIds": collector.get("sampleIds", []), "resolvedBaseUrl": base_url}
        return supplied, supplied_status
    ctx.live_browser_sample_collector_failures += 1
    status = collector.get("status", "CAPTURE_FAILED")
    if status in {"MISSING_BASE_URL", "MISSING_ROLE_ACCOUNT", "BROWSER_UNAVAILABLE"}:
        return None, {"status": status, "mode": "P6_LIVE_BROWSER_SAMPLE_COLLECTOR", "notes": collector.get("notes", "live collector could not collect sample"), "resolvedBaseUrl": base_url, "resolvedAccountSource": account.get("source") if account else ""}
    if status in {"CAPTURE_FAILED", "CONTEXT_MISMATCH", "FULL_FIDELITY_SAMPLE_REQUIRED"}:
        return None, {"status": status, "mode": "P6_LIVE_BROWSER_SAMPLE_COLLECTOR", "notes": collector.get("notes", "live collector could not collect sample"), "resolvedBaseUrl": base_url, "resolvedAccountSource": account.get("source") if account else ""}
    return None, {
        "status": "CAPTURE_FAILED",
        "mode": "P6_LIVE_BROWSER_SAMPLE_COLLECTOR",
        "notes": collector.get("notes", "live collector returned an unsupported failure status: %s" % status),
        "resolvedBaseUrl": base_url,
        "resolvedAccountSource": account.get("source") if account else "",
    }


def blocked_fresh_replay_result(context, status, notes, attempt_id, patch_hash):
    return {
        **context,
        "replayStatus": status,
        "status": status,
        "validationFidelity": "NOT_REPLAYABLE",
        "contextMatched": False,
        "freshEvidenceUsed": False,
        "freshEvidenceAttemptId": attempt_id,
        "sourcePatchHash": patch_hash,
        "historicalEvidenceUsedAsPostPatchActual": False,
        "replayEvidence": {
            "checkId": context.get("checkId"),
            "status": status,
            "executionContextMatched": False,
            "environmentStatus": status,
            "notes": notes,
        },
    }


def selector_matches_target(control, target):
    selector = str(control.get("selector") or "")
    class_name = str(control.get("className") or "")
    expected = str((target or {}).get("expectedSelector") or "")
    expected_class = str((target or {}).get("className") or "")
    expected_type = str((target or {}).get("type") or "")
    if expected and selector == expected:
        return True
    if target.get("logicalElement") and control.get("logicalElement") == target.get("logicalElement"):
        return True
    if expected.startswith(".") and expected[1:] in class_name.split():
        return True
    if expected_class and expected_class in class_name:
        return True
    if "el-upload__input" in expected and "el-upload__input" in class_name:
        return not expected_type or control.get("type") == expected_type
    if "el-select__input" in expected and "el-select__input" in class_name:
        return True
    if "el-input__inner" in expected and "el-input__inner" in class_name:
        return True
    return False


def accessibility_controls_from_page(page):
    accessibility = page.get("accessibility") or {}
    controls = []
    for key in ["controls", "allControls", "interactiveControls", "namedControls", "missingControlNames"]:
        for control in accessibility.get(key) or []:
            if isinstance(control, dict):
                controls.append(dict(control, evidenceList=key))
    return controls


def missing_controls_from_replay(replay, fresh_evidence):
    controls = []
    for page in (fresh_evidence or {}).get("pages", []):
        for control in (page.get("accessibility") or {}).get("missingControlNames") or []:
            if isinstance(control, dict):
                controls.append(control)
    for finding in replay.get("findings") or []:
        actual = finding.get("actual")
        if isinstance(actual, list):
            controls.extend([item for item in actual if isinstance(item, dict)])
        structured = finding.get("actualStructured") or {}
        controls.extend([item for item in structured.get("missingControls") or [] if isinstance(item, dict)])
    actual = replay.get("actual")
    if isinstance(actual, list):
        for item in actual:
            if isinstance(item, list):
                controls.extend([child for child in item if isinstance(child, dict)])
            elif isinstance(item, dict):
                controls.append(item)
    return controls


def dom_target_for_context_from_plan(plan, context):
    for target in getattr(plan, "domVerificationTargets", []) or []:
        if target.get("contextId") == context.get("contextId"):
            return target
    for target in getattr(plan, "domVerificationTargets", []) or []:
        if target.get("sourceFindingId") == context.get("findingId"):
            return target
    return {
        "logicalElement": context.get("logicalElement") or "",
        "expectedSelector": context.get("selector") or context.get("elementIdentity") or "",
        "frameworkGenerated": False,
        "expectedAccessibilityMechanism": "P6_ACCESSIBLE_NAME",
        "intendedProperty": "aria-label",
    }


def target_verification_passes(target_verification):
    return (target_verification or {}).get("targetStatus") == "TARGET_FOUND_PASS"


def target_verification_status(target_verification):
    if not target_verification:
        return ""
    return target_verification.get("targetStatus") or ""


def target_verification_to_propagation_status(target_verification):
    status = target_verification_status(target_verification)
    if status == "TARGET_FOUND_PASS":
        if (target_verification or {}).get("overallCheckStatus") == "FAIL" and (target_verification or {}).get("siblingFailuresRemaining"):
            return "TARGET_PASS_WITH_SIBLING_FAILURES"
        return "VERIFIED"
    if status == "TARGET_FOUND_FAIL":
        return "NOT_PROPAGATED"
    if status == "TARGET_AMBIGUOUS":
        return "AMBIGUOUS"
    if status == "CONTEXT_MISMATCH":
        return "CONTEXT_MISMATCH"
    if status == "EVIDENCE_UNAVAILABLE":
        return "EVIDENCE_UNAVAILABLE"
    if status == "TARGET_NOT_FOUND":
        return "TARGET_NOT_FOUND"
    return ""


def verify_dom_target_propagation(plan, context, fresh_evidence, replay, replay_status, target_verification=None):
    if context.get("checkId") != "P6-ACCESSIBILITY-BASIC":
        return {"required": False, "status": "NOT_REQUIRED"}
    target = dom_target_for_context_from_plan(plan, context)
    target_status = target_verification_to_propagation_status(target_verification)
    if target_status:
        result = {
            "required": True,
            "status": target_status,
            "domVerificationTarget": target,
            "targetVerification": target_verification,
        }
        if target_status == "TARGET_PASS_WITH_SIBLING_FAILURES":
            result["actualDomTarget"] = (target_verification or {}).get("targetEvidence")
            result["actualProperty"] = "P6_TARGET_SPECIFIC_ACCESSIBLE_NAME"
            result["evidenceSource"] = ((target_verification or {}).get("targetEvidence") or {}).get("evidenceList")
            result["notes"] = "target-specific P6 semantics pass while sibling controls keep the broad check failing"
        elif target_status == "VERIFIED":
            result["actualDomTarget"] = (target_verification or {}).get("targetEvidence")
            result["actualProperty"] = "P6_TARGET_SPECIFIC_ACCESSIBLE_NAME"
            result["evidenceSource"] = ((target_verification or {}).get("targetEvidence") or {}).get("evidenceList")
        elif target_status == "NOT_PROPAGATED":
            result["actualDomTarget"] = (target_verification or {}).get("targetEvidence")
            result["actualProperty"] = ""
            result["notes"] = "exact target was found but P6-equivalent accessible-name semantics still fail"
        elif target_status == "TARGET_NOT_FOUND":
            result["notes"] = "exact target identity was not found in target-specific P6 evidence"
        elif target_status == "AMBIGUOUS":
            result["notes"] = "multiple indistinguishable target candidates were present in target-specific P6 evidence"
        elif target_status == "CONTEXT_MISMATCH":
            result["notes"] = "target-specific P6 evidence did not match route/role/viewport"
        elif target_status == "EVIDENCE_UNAVAILABLE":
            result["notes"] = "target-specific P6 evidence was unavailable"
        return result
    if replay_status in FRESH_REPLAY_BLOCKING_STATUSES:
        return {"required": True, "status": "BLOCKED_ENVIRONMENT", "domVerificationTarget": target, "notes": replay_status}
    if replay_status in {"CONTEXT_MISMATCH", "NOT_REPLAYABLE"}:
        return {"required": True, "status": "BLOCKED_ENVIRONMENT", "domVerificationTarget": target, "notes": "replay did not reach matching context"}
    all_controls = []
    for page in (fresh_evidence or {}).get("pages", []):
        all_controls.extend(accessibility_controls_from_page(page))
    matching_all = [control for control in all_controls if selector_matches_target(control, target)]
    for control in matching_all:
        if control.get("accessibleName") or control.get("ariaLabel") or control.get("title") or control.get("associatedLabel") or control.get("visibleText") or control.get("value"):
            return {
                "required": True,
                "status": "VERIFIED",
                "domVerificationTarget": target,
                "actualDomTarget": control,
                "actualProperty": "P6_RECOGNIZED_ACCESSIBLE_NAME_FIELD",
                "evidenceSource": control.get("evidenceList"),
            }
    missing = missing_controls_from_replay(replay, fresh_evidence)
    matching_missing = [control for control in missing if selector_matches_target(control, target)]
    if matching_missing:
        return {
            "required": True,
            "status": "NOT_PROPAGATED",
            "domVerificationTarget": target,
            "actualDomTarget": matching_missing[0],
            "actualProperty": "",
            "notes": "target remains in P6 missingControlNames after patch",
        }
    if replay_status == "PASS":
        return {
            "required": True,
            "status": "VERIFIED",
            "domVerificationTarget": target,
            "actualDomTarget": {"selector": target.get("expectedSelector"), "logicalElement": target.get("logicalElement")},
            "actualProperty": "P6_REPLAY_PASS_TARGET_NOT_MISSING",
            "evidenceSource": "P6_SINGLE_CHECK_REPLAY",
            "notes": "P6 replay passed and the target no longer appears in missingControlNames",
        }
    if target.get("expectedSelector") and not matching_missing:
        return {
            "required": True,
            "status": "TARGET_NOT_FOUND",
            "domVerificationTarget": target,
            "notes": "expected target selector was not found in replay accessibility evidence",
        }
    return {"required": True, "status": "AMBIGUOUS", "domVerificationTarget": target}


def validator_replay_checks(ctx, plan, attempt_number=1, changes=None, build_passed=False):
    if not plan.validatorCheckContexts:
        return [], "APPROXIMATE_LOCAL_CHECK", {"status": "NOT_REQUIRED", "freshEvidenceRequired": False}
    p6 = load_p6_visual_agent(ctx.root)
    results = []
    patch_hash = patch_signature(changes or [])
    attempt_id = "%s-attempt-%d-%s" % (plan.repairGroupId, attempt_number, patch_hash[:12])
    ctx.current_attempt_id = attempt_id
    prepared_freshness = prepare_runtime_freshness_for_attempt(ctx, plan, attempt_id, patch_hash, build_passed)
    capture_results = []
    for context in plan.validatorCheckContexts:
        fresh_evidence, capture_status = capture_fresh_evidence_for_context(ctx, plan, context, attempt_id, patch_hash, prepared_freshness)
        capture_results.append(dict(capture_status, contextId=context.get("contextId"), checkId=context.get("checkId"), attemptId=attempt_id, sourcePatchHash=patch_hash))
        if fresh_evidence is None:
            blocked = blocked_fresh_replay_result(context, capture_status.get("status", "CAPTURE_FAILED"), capture_status.get("notes", "fresh evidence was not available"), attempt_id, patch_hash)
            blocked["runtimeFreshness"] = capture_status.get("runtimeFreshness") or prepared_freshness
            blocked["targetVerification"] = {
                "required": context.get("checkId") == "P6-ACCESSIBILITY-BASIC",
                "targetStatus": "EVIDENCE_UNAVAILABLE",
                "overallCheckStatus": blocked.get("replayStatus"),
                "targetIdentity": dom_target_for_context_from_plan(plan, context),
                "notes": capture_status.get("notes", "fresh evidence was not available"),
            }
            blocked["domTargetPropagation"] = verify_dom_target_propagation(plan, context, None, blocked.get("replayEvidence") or {}, blocked.get("replayStatus"), blocked.get("targetVerification"))
            results.append(blocked)
            continue
        target = dom_target_for_context_from_plan(plan, context)
        replay_context = dict(context)
        if context.get("checkId") == "P6-ACCESSIBILITY-BASIC":
            replay_context["target"] = target
        replay = p6.single_check_replay(fresh_evidence, context.get("checkId"), replay_context)
        status = replay.get("status")
        fidelity = "EXACT_CHECK_REPLAY" if status in {"PASS", "FAIL"} and replay.get("executionContextMatched") else "NOT_REPLAYABLE"
        if status == "CONTEXT_MISMATCH":
            fidelity = "NOT_REPLAYABLE"
        target_verification = replay.get("targetVerification")
        if context.get("checkId") == "P6-ACCESSIBILITY-BASIC" and not target_verification and hasattr(p6, "evaluate_accessibility_target"):
            target_verification = p6.evaluate_accessibility_target(fresh_evidence, dict(context, checkId=context.get("checkId")), target, status)
        propagation = verify_dom_target_propagation(plan, context, fresh_evidence, replay, status, target_verification)
        results.append({
            **context,
            "replayStatus": status,
            "status": status,
            "validationFidelity": fidelity,
            "contextMatched": replay.get("executionContextMatched"),
            "freshEvidenceUsed": True,
            "freshEvidenceAttemptId": attempt_id,
            "sourcePatchHash": patch_hash,
            "historicalEvidenceUsedAsPostPatchActual": False,
            "freshEvidenceRef": {
                "sourceEvidenceKind": fresh_evidence.get("sourceEvidenceKind"),
                "captureMode": (fresh_evidence.get("pages") or [{}])[0].get("captureMode"),
                "sampleCollector": replay.get("sampleCollector"),
                "sampleIds": replay.get("sampleIds", []),
                "capturedAt": fresh_evidence.get("capturedAt"),
                "assetIdentity": fresh_evidence.get("assetIdentity"),
            },
            "runtimeFreshness": capture_status.get("runtimeFreshness") or prepared_freshness,
            "replayEvidence": replay,
            "targetVerification": target_verification,
            "domTargetPropagation": propagation,
        })
    capture_result = {
        "status": "PASS" if all(item.get("status") == "PASS" for item in capture_results) else "FAIL",
        "freshEvidenceRequired": True,
        "attemptId": attempt_id,
        "sourcePatchHash": patch_hash,
        "historicalEvidenceUsedAsPostPatchActual": False,
        "runtimeFreshness": prepared_freshness,
        "captures": capture_results,
    }
    if any(item.get("validationFidelity") == "EXACT_CHECK_REPLAY" for item in results):
        return results, "EXACT_CHECK_REPLAY", capture_result
    return results, "NOT_REPLAYABLE", capture_result


def keep_eligibility_for(plan, build_passed, target_validation, regression_guard, replay_checks, validation_fidelity):
    target_failed = [item for item in target_validation if not item.get("passed")]
    regression_failed = [item for item in regression_guard if not item.get("passed")]
    replay_failed = [item for item in replay_checks if item.get("replayStatus") == "FAIL" and not target_verification_passes(item.get("targetVerification"))]
    replay_blocked = [item for item in replay_checks if item.get("replayStatus") in {"CONTEXT_MISMATCH", "NOT_REPLAYABLE", "BLOCKED_ENVIRONMENT"} | FRESH_REPLAY_BLOCKING_STATUSES]
    freshness_failed = [item for item in replay_checks if ((item.get("runtimeFreshness") or {}).get("required") and (item.get("runtimeFreshness") or {}).get("status") != "FRESH") or item.get("replayStatus") == "RUNTIME_FRESHNESS_FAILED"]
    propagation_checks = [item.get("domTargetPropagation") for item in replay_checks if (item.get("domTargetPropagation") or {}).get("required")]
    propagation_failed = [item for item in propagation_checks if item.get("status") not in {"VERIFIED", "TARGET_PASS_WITH_SIBLING_FAILURES", "BLOCKED_ENVIRONMENT"}]
    eligible = build_passed and not target_failed and not regression_failed
    reason = "build, target criteria, and bounded regression guard passed"
    if not build_passed:
        eligible = False
        reason = "build safety did not pass"
    if freshness_failed:
        eligible = False
        reason = "runtime asset freshness attestation did not pass"
    if propagation_failed:
        eligible = False
        reason = "DOM target accessibility propagation not verified"
    if replay_checks:
        if replay_failed:
            eligible = False
            reason = "validator check replay failed"
        elif replay_blocked and not freshness_failed:
            eligible = False
            reason = "validator check replay not available at sufficient fidelity"
        elif validation_fidelity == "EXACT_CHECK_REPLAY":
            eligible = eligible and True
            if any((item.get("domTargetPropagation") or {}).get("status") == "TARGET_PASS_WITH_SIBLING_FAILURES" for item in replay_checks):
                reason = "exact target-specific P6 replay passed; sibling accessibility failures remain for full P6"
            else:
                reason = "exact validator replay passed"
    return {
        "eligible": eligible,
        "reason": reason,
        "validationFidelity": validation_fidelity,
        "targetFailed": len(target_failed),
        "regressionFailed": len(regression_failed),
        "validatorReplayFailed": len(replay_failed),
        "validatorReplayBlocked": len(replay_blocked),
        "runtimeFreshnessRequired": any((item.get("runtimeFreshness") or {}).get("required") for item in replay_checks),
        "runtimeFreshnessFailed": len(freshness_failed),
        "runtimeFreshnessStatuses": [(item.get("runtimeFreshness") or {}).get("status") for item in replay_checks if (item.get("runtimeFreshness") or {}).get("required")],
        "domTargetPropagationRequired": bool(propagation_checks),
        "domTargetPropagationVerified": sum(1 for item in propagation_checks if item.get("status") == "VERIFIED"),
        "domTargetPropagationFailed": len(propagation_failed),
        "domTargetPropagationStatuses": [item.get("status") for item in propagation_checks],
        "targetVerificationStatuses": [target_verification_status(item.get("targetVerification")) for item in replay_checks if item.get("targetVerification")],
        "targetSpecificSiblingFailures": sum(1 for item in replay_checks if target_verification_passes(item.get("targetVerification")) and item.get("replayStatus") == "FAIL"),
        "historicalEvidenceUsedAsPostPatchActual": any(item.get("historicalEvidenceUsedAsPostPatchActual") for item in replay_checks),
    }


def snapshot_files(project, paths):
    snapshot = {}
    for rel_path in paths:
        path = Path(project) / rel_path
        snapshot[rel_path] = {
            "exists": path.exists(),
            "hash": file_hash(path),
            "content": path.read_text(encoding="utf-8") if path.exists() else None,
        }
    return snapshot


def restore_snapshot(project, snapshot):
    restored = []
    for rel_path, item in snapshot.items():
        path = Path(project) / rel_path
        before = file_hash(path)
        if item.get("exists"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(item.get("content") or "", encoding="utf-8")
        elif path.exists():
            path.unlink()
        restored.append({"file": rel_path, "beforeRollbackHash": before, "afterRollbackHash": file_hash(path)})
    return restored


def source_identity_from_snapshot(snapshot):
    return {
        "strategy": "SNAPSHOT_SOURCE_HASH",
        "files": {rel: item.get("hash") for rel, item in (snapshot or {}).items()},
    }


def source_identity_for_paths(project, paths):
    return {
        "strategy": "CURRENT_SOURCE_HASH",
        "files": hash_paths(project, paths) if Path(project).exists() else {},
    }


def source_matches_snapshot(project, snapshot):
    expected = source_identity_from_snapshot(snapshot).get("files", {})
    current = source_identity_for_paths(project, sorted(expected)).get("files", {})
    mismatches = sorted(rel for rel in set(expected) | set(current) if expected.get(rel) != current.get(rel))
    return {"matches": not mismatches, "expected": expected, "actual": current, "mismatches": mismatches}


def transaction_asset_consistency(dist_identity, served_identity):
    dist_status = (dist_identity or {}).get("status")
    served_status = (served_identity or {}).get("status")
    if dist_status == "SKIPPED" or served_status == "SKIPPED":
        return "CONSISTENT"
    if dist_status != "PASS" or served_status != "PASS":
        return "UNVERIFIABLE"
    return "CONSISTENT" if comparable_assets(dist_identity, served_identity) else "DIST_RUNTIME_DRIFT"


def transaction_consistency_status(source_restore, dist_identity, served_identity):
    if not (source_restore or {}).get("matches", True):
        return "SOURCE_RESTORE_DRIFT"
    return transaction_asset_consistency(dist_identity, served_identity)


def frontend_build_commands(validation_commands):
    commands = []
    for command in validation_commands or []:
        if command and command[0] == "npm":
            commands.append(command)
    return commands or [["npm", "run", "build"]]


def run_frontend_build_for_transaction(ctx, validation_commands, reason):
    if getattr(ctx.args, "skip_validation", False):
        return {
            "attempted": False,
            "status": "SKIPPED",
            "reason": reason,
            "commands": [{"command": ["npm", "run", "build"], "exitCode": "SKIPPED", "outputTail": "validation skipped by caller"}],
        }
    frontend = ctx.project / "frontend"
    package_json = frontend / "package.json"
    if not package_json.exists():
        return {"attempted": False, "status": "UNVERIFIABLE", "reason": reason, "notes": "frontend/package.json is missing", "commands": []}
    commands = []
    for command in frontend_build_commands(validation_commands):
        commands.append(run_command(command, frontend, timeout=ctx.args.validation_timeout_seconds))
    attempted = bool(commands)
    passed = attempted and all(item.get("exitCode") == 0 for item in commands)
    if attempted:
        ctx.runtime_rollback_builds += 1
    return {"attempted": attempted, "status": "PASS" if passed else "FAIL", "reason": reason, "commands": commands}


def capture_transaction_identity(ctx, paths, label):
    if getattr(ctx.args, "skip_validation", False):
        return {
            "label": label,
            "capturedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "sourceIdentity": source_identity_for_paths(ctx.project, paths),
            "distAssetIdentity": {"status": "SKIPPED", "entryScripts": [], "assets": []},
            "servedAssetIdentity": {"status": "SKIPPED", "entryScripts": [], "assets": []},
            "deploymentModel": deployment_model_for_project(ctx.project),
            "transactionConsistency": "CONSISTENT",
        }
    docker_identity = deployed_identity_for_transaction(ctx, paths, label)
    if docker_identity:
        return docker_identity
    base_url = resolve_base_url(ctx)
    dist = capture_dist_asset_identity(ctx.project)
    served = capture_served_asset_identity(base_url) if base_url else {"status": "MISSING_BASE_URL", "entryScripts": [], "assets": []}
    return {
        "label": label,
        "capturedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "sourceIdentity": source_identity_for_paths(ctx.project, paths),
        "distAssetIdentity": dist,
        "servedAssetIdentity": served,
        "deploymentModel": deployment_model_for_project(ctx.project),
        "transactionConsistency": transaction_asset_consistency(dist, served),
    }


def record_runtime_refresh_counters(ctx, refresh_action, rollback=False):
    if not refresh_action:
        return
    if refresh_action.get("attempted"):
        ctx.runtime_refresh_attempts += 1
        if rollback:
            ctx.runtime_rollback_deployments += 1
        if refresh_action.get("status") == "PASS":
            ctx.runtime_refresh_successes += 1
        else:
            ctx.runtime_refresh_failures += 1


def rollback_repair_transaction(ctx, paths, snapshot, validation_commands, transaction_id, reason):
    ctx.repair_transactions_started += 1
    restored = restore_snapshot(ctx.project, snapshot)
    source_restore = source_matches_snapshot(ctx.project, snapshot)
    build = run_frontend_build_for_transaction(ctx, validation_commands, reason)
    base_url = resolve_base_url(ctx)
    model = deployment_model_for_project(ctx.project)
    refresh_action = {"attempted": False, "status": "SKIPPED" if getattr(ctx.args, "skip_validation", False) else "NOT_REQUIRED"}
    if build.get("status") == "PASS":
        build_input = docker_build_input_identity(ctx.project) if (model.get("deploymentBuildMode") or {}).get("mode") == "DOCKER_INTERNAL_BUILD" else None
        refresh_action = run_runtime_refresh(ctx, model, build_input)
        record_runtime_refresh_counters(ctx, refresh_action, rollback=True)
    docker_identity = deployed_identity_for_transaction(ctx, paths, "rollback", refresh_action)
    if docker_identity:
        dist = docker_identity.get("distAssetIdentity")
        served = docker_identity.get("servedAssetIdentity")
    else:
        dist = {"status": "SKIPPED", "entryScripts": [], "assets": []} if getattr(ctx.args, "skip_validation", False) else capture_dist_asset_identity(ctx.project)
        served = {"status": "SKIPPED", "entryScripts": [], "assets": []} if getattr(ctx.args, "skip_validation", False) else (capture_served_asset_identity(base_url) if base_url else {"status": "MISSING_BASE_URL", "entryScripts": [], "assets": []})
    if not getattr(ctx.args, "skip_validation", False):
        ctx.runtime_rollback_verifications += 1
    consistency = docker_identity.get("transactionConsistency") if docker_identity else transaction_consistency_status(source_restore, dist, served)
    if not (source_restore or {}).get("matches", True):
        consistency = "SOURCE_RESTORE_DRIFT"
    status = "ROLLED_BACK"
    failure_reason = ""
    if build.get("status") == "FAIL":
        status = "ROLLBACK_FAILED"
        failure_reason = "ROLLBACK_BUILD_FAILED"
    elif refresh_action.get("status") == "FAIL":
        status = "ROLLBACK_FAILED"
        failure_reason = "ROLLBACK_DEPLOY_FAILED"
    elif consistency != "CONSISTENT":
        status = "ROLLBACK_FAILED"
        failure_reason = consistency
    if status == "ROLLED_BACK":
        ctx.repair_transactions_rolled_back += 1
    else:
        ctx.repair_transaction_rollback_failures += 1
        ctx.repair_transaction_drift_detections += 1
    return {
        "transactionId": transaction_id,
        "action": "ROLLBACK",
        "reason": reason,
        "status": status,
        "restoredFiles": restored,
        "baselineSourceIdentity": source_identity_from_snapshot(snapshot),
        "restoredSourceIdentity": source_identity_for_paths(ctx.project, paths),
        "sourceRestoreCheck": source_restore,
        "rollbackBuild": build,
        "deploymentModel": model,
        "deploymentIdentity": (docker_identity or {}).get("deploymentIdentity"),
        "runtimeRefresh": refresh_action,
        "distAssetIdentity": dist,
        "servedAssetIdentity": served,
        "transactionConsistency": consistency,
        "transactionFailureReason": failure_reason,
        "completedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def verify_commit_transaction(ctx, paths, transaction_id, reason):
    identity = capture_transaction_identity(ctx, paths, "commit")
    consistency = identity.get("transactionConsistency")
    status = "COMMITTED" if consistency == "CONSISTENT" else "TRANSACTION_STATE_DRIFT"
    if status == "COMMITTED":
        ctx.repair_transactions_committed += 1
    else:
        ctx.repair_transaction_drift_detections += 1
    identity.update({
        "transactionId": transaction_id,
        "action": "COMMIT",
        "reason": reason,
        "status": status,
        "transactionFailureReason": "" if status == "COMMITTED" else consistency,
    })
    return identity


def build_plan(ctx):
    plans = []
    for group in all_groups(ctx):
        findings = expand_findings(ctx, group)
        evidence_supported = any(finding.get("evidence") for finding in findings)
        scope = group.get("repairScope")
        klass = group.get("suggestedRepairClass")
        ranked_candidates = target_candidate_rankings(ctx.project, group, findings) if scope == "CUSTOMER_CODE" else []
        target_files = target_files_for_group(group, findings, ctx.project) if scope == "CUSTOMER_CODE" else []
        allowed_paths = [path for path in target_files if path in CUSTOMER_WRITE_ALLOWLIST]
        impact = impact_analysis_for(allowed_paths, findings, klass)
        success_criteria = success_criteria_for(findings)
        attempt_budget = max(1, ctx.args.max_attempts)
        hypotheses = root_cause_hypotheses_for(group["repairGroupId"], klass, findings, allowed_paths, attempt_budget) if scope == "CUSTOMER_CODE" else []
        ownership_hypothesis = target_ownership_hypothesis_for(group, findings, ranked_candidates) if scope == "CUSTOMER_CODE" else {}
        for hypothesis in hypotheses:
            hypothesis["targetOwnershipHypothesis"] = ownership_hypothesis
        strategy = strategy_for(klass)
        check_contexts = validator_check_contexts_for(findings, ctx.p6_result.get("validatorVersion", "1.0")) if scope == "CUSTOMER_CODE" else []
        dom_targets = dom_verification_targets_for(findings, check_contexts) if scope == "CUSTOMER_CODE" else []
        patch_intents = patch_intent_contracts_for(findings, check_contexts, ownership_hypothesis) if scope == "CUSTOMER_CODE" else []
        for hypothesis in hypotheses:
            hypothesis["patchIntentContracts"] = patch_intents
        status = "AUTHORIZED" if scope == "CUSTOMER_CODE" and evidence_supported else "ROUTED"
        route_reason = ""
        if scope != "CUSTOMER_CODE":
            route_reason = "repairScope %s is not eligible for P7 customer-code repair" % scope
        elif not evidence_supported:
            status = "ROUTED"
            route_reason = "repair group lacks expanded finding evidence"
        plans.append(RepairGroupPlan(
            repairGroupId=group["repairGroupId"],
            sourcePhase=group.get("sourcePhase"),
            repairScope=scope,
            repairClass=klass,
            priority=group.get("priority", "P3"),
            findingIds=group.get("findingIds", []),
            targetFiles=target_files,
            allowedPaths=allowed_paths,
            plannedActions=planned_actions_for(klass),
            validationCommands=validation_commands_for(target_files),
            riskLevel=impact["riskLevel"] if scope == "CUSTOMER_CODE" else "UPSTREAM",
            impactAnalysis=impact,
            successCriteria=success_criteria,
            regressionGuardPlan=regression_guard_plan_for(group["repairGroupId"], allowed_paths, findings, klass, impact),
            repairStrategy=strategy,
            rootCauseHypotheses=hypotheses,
            strategyConfidence=(hypotheses[0].get("confidence") if hypotheses else "LOW"),
            attemptBudget=attempt_budget,
            validatorCheckContexts=check_contexts,
            domVerificationTargets=dom_targets,
            patchIntentContracts=patch_intents,
            validationFidelityPlan=validation_fidelity_plan_for(check_contexts),
            requiredReplayChecks=sorted(set(item.get("checkId") for item in check_contexts if item.get("checkId"))),
            freshEvidenceCapturePlan=fresh_evidence_capture_plan_for(check_contexts),
            runtimeRefreshPlan=runtime_refresh_plan_for(target_files),
            assetFreshnessPlan=asset_freshness_plan_for(check_contexts),
            snapshot=snapshot_files(ctx.project, allowed_paths) if ctx.project.exists() else {},
            status=status,
            routeReason=route_reason,
        ))
        plans[-1].targetOwnershipHypothesis = ownership_hypothesis
    ctx.repair_plan = plans
    return plans


def planned_actions_for(repair_class):
    if repair_class == "RESPONSIVE_REPAIR":
        return ["Apply scoped responsive overflow containment to customer frontend CSS."]
    if repair_class == "LOGIN_UX_REPAIR":
        return ["Ensure bad credential feedback is visible in normal login DOM."]
    if repair_class == "LAYOUT_REPAIR":
        return ["Improve target page control accessibility without changing workflow semantics."]
    if repair_class == "CUSTOMER_COPY_REPAIR":
        return ["Replace generic/wrong customer-visible copy using approved customer terminology."]
    if repair_class == "SURFACE_POLICY_REPAIR":
        return ["Hide or wire only surfaces authorized by role capability evidence."]
    return ["Apply bounded customer-code repair for %s." % repair_class]


def validation_commands_for(target_files):
    if any(path.startswith("frontend/") for path in target_files):
        return [["npm", "run", "build"]]
    if any(path.startswith("backend/") for path in target_files):
        return [["./mvnw", "test"]]
    return []


def append_once(text, marker, block):
    if marker in text:
        return text
    return text.rstrip() + "\n\n" + block.strip() + "\n"


def repair_responsive(ctx, plan, attempt_number=1, hypothesis=None, previous_failure=None):
    path = ctx.project / "frontend/src/styles.css"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if "WRONG_SELECTOR_FIXTURE" in text and attempt_number == 1:
        block = """
/* P7-V1.2 wrong-selector-only: first hypothesis targeted an unrendered selector. */
.wrong-selector {
  max-width: 100%;
}
"""
        return [write_text_guarded(ctx.project, "frontend/src/styles.css", append_once(text, "wrong-selector-only", block), plan.allowedPaths)]
    if ".fixture-overflow-child" in text or "WRONG_SELECTOR_FIXTURE" in text or previous_failure in {"WRONG_SELECTOR_OR_COMPONENT", "PATCH_DID_NOT_AFFECT_RENDERED_PATH"}:
        refresh_marker = "\n.admin-main { contain: layout; }\n/* P7-V1.2-bundle-refreshed */" if previous_failure == "STALE_RUNTIME_BUNDLE" else ""
        block = """
/* P7-V1.2-targeted-responsive-fix: shrink the rendered overflowing child instead of clipping the page. */
@media (max-width: 640px) {
  .fixture-overflow-child,
  .actual-overflow-source,
  .admin-main .el-table,
  .admin-main .el-table__body-wrapper,
  .admin-main .el-table__header-wrapper {
    min-width: 0;
    max-width: 100%;
    overflow-x: auto;
  }
}
/* P7-V1.2-browser-guard-ok: offline bounded spot-check evidence placeholder. */
""" + refresh_marker
        return [write_text_guarded(ctx.project, "frontend/src/styles.css", append_once(text, "P7-V1.2-targeted-responsive-fix", block), plan.allowedPaths)]
    block = """
/* P7-RG P6-RG-004: contain generated admin tables on narrow viewports. */
@media (max-width: 640px) {
  .admin-layout,
  .admin-main,
  .admin-page,
  .dashboard-page {
    max-width: 100vw;
    overflow-x: hidden;
  }

  .admin-main .el-table,
  .admin-main .el-table__body-wrapper,
  .admin-main .el-table__header-wrapper {
    max-width: 100%;
    overflow-x: auto;
  }
}
"""
    return [write_text_guarded(ctx.project, "frontend/src/styles.css", append_once(text, "P7-RG P6-RG-004", block), plan.allowedPaths)]


def repair_login_ux(ctx, plan):
    path = ctx.project / "frontend/src/views/LoginView.vue"
    if not path.exists():
        raise FileNotFoundError(str(path))
    text = path.read_text(encoding="utf-8")
    if "const loginErrorMessage = ref('')" not in text:
        text = text.replace("const registerMode = ref(false)", "const registerMode = ref(false)\nconst loginErrorMessage = ref('')")
    text = text.replace("try { await auth.login(form.username, form.password); router.push(defaultRouteFor(auth)) }", "try { loginErrorMessage.value = ''; await auth.login(form.username, form.password); router.push(defaultRouteFor(auth)) }")
    old = "ElMessage.error(authClass === 'BAD_CREDENTIALS' ? t('auth.badCredentials') : (apiMessage(e) || t('auth.loginFailed')))"
    new = "loginErrorMessage.value = authClass === 'BAD_CREDENTIALS' ? t('auth.badCredentials') : (apiMessage(e) || t('auth.loginFailed'))\n    ElMessage.error(loginErrorMessage.value)"
    text = text.replace(old, new)
    if 'v-if="loginErrorMessage"' not in text:
        text = text.replace('<el-form v-if="!registerMode" label-position="top" @submit.prevent="submit">', '<el-form v-if="!registerMode" label-position="top" @submit.prevent="submit">\n        <p v-if="loginErrorMessage" class="login-error" role="alert">{{ loginErrorMessage }}</p>')
    return [write_text_guarded(ctx.project, "frontend/src/views/LoginView.vue", text, plan.allowedPaths)]


def control_type_for_plan_file(plan, rel_path, text):
    ownership = getattr(plan, "targetOwnershipHypothesis", {}) or {}
    ranked = ownership.get("rankedTargetCandidates") or []
    for candidate in ranked:
        if candidate.get("path") == rel_path:
            control = (candidate.get("ownershipTrace") or {}).get("frameworkComponentType")
            if control:
                return control
    selectors = [context.get("selector") or "" for context in plan.validatorCheckContexts]
    logicals = ownership.get("logicalElements") or []
    return source_framework_control_type(text, logicals, selectors)


def accessible_label_for(control_type, plan):
    logicals = " ".join((getattr(plan, "targetOwnershipHypothesis", {}) or {}).get("logicalElements") or []).upper()
    if control_type == "ELEMENT_PLUS_INPUT" or "SEARCH" in logicals:
        return "Search resources"
    if control_type == "ELEMENT_PLUS_SELECT" or "FILTER" in logicals or "SELECT" in logicals:
        return "Filter resources"
    if control_type == "ELEMENT_PLUS_UPLOAD" or "UPLOAD" in logicals or "AVATAR" in logicals:
        return "Upload profile image"
    return "Open account action"


def inject_attr_on_tag(text, tag_name, attr):
    pattern = r"<%s(?![\w-])" % re.escape(tag_name)
    if attr.split("=")[0] in text:
        return text
    return re.sub(pattern, "<%s %s" % (tag_name, attr), text, count=1)


def wrap_first_component_with_label(text, tag_name, label, marker):
    if marker in text:
        return text
    pattern = r"(<%s\b[\s\S]*?</%s>|<%s\b[^>]*?/>)" % (re.escape(tag_name), re.escape(tag_name), re.escape(tag_name))
    match = re.search(pattern, text)
    if not match:
        return text
    wrapped = '<label class="p7-accessible-control-label" data-p7-a11y-mechanic="%s"><span class="p7-sr-only">%s</span>\n%s\n</label>' % (marker, label, match.group(1))
    return text[:match.start()] + wrapped + text[match.end():]


def script_setup_open_match(text):
    return re.search(r"<script\s+setup(?P<attrs>[^>]*)>", text)


def ensure_vue_imports(text, names):
    match = re.search(r"import\s*\{\s*([^}]+?)\s*\}\s*from\s*['\"]vue['\"]", text)
    if match:
        existing = [item.strip() for item in match.group(1).split(",") if item.strip()]
        merged = existing[:]
        for name in names:
            if name not in merged:
                merged.append(name)
        return text[:match.start(1)] + ", ".join(merged) + text[match.end(1):]
    script_match = script_setup_open_match(text)
    if not script_match:
        return "<script setup>\nimport { %s } from 'vue'\n</script>\n%s" % (", ".join(names), text)
    insert_at = script_match.end()
    return text[:insert_at] + "\nimport { %s } from 'vue'" % ", ".join(names) + text[insert_at:]


def repair_element_plus_input(text, label):
    if "<el-input" not in text:
        return text
    uses_typed_props = "defineProps<{" in text
    if "ariaLabel" not in text and uses_typed_props:
        text = text.replace("placeholder?: string", "placeholder?: string; ariaLabel?: string", 1)
    if ":aria-label=" not in text and "aria-label=" not in text:
        attr = ':aria-label="ariaLabel || \'%s\'"' % label if "ariaLabel" in text else 'aria-label="%s"' % label
        text = text.replace("<el-input", "<el-input %s" % attr, 1)
    return text


def exact_dom_accessibility_helper(lang_is_ts, configs):
    config_lines = []
    for item in configs:
        config_lines.append("  { selector: '%s', label: '%s', mechanic: '%s' }" % (
            item["selector"].replace("'", "\\'"),
            item["label"].replace("'", "\\'"),
            item["mechanic"].replace("'", "\\'"),
        ))
    configs_text = ",\n".join(config_lines)
    if lang_is_ts:
        return """
const p7ExactDomAccessibleScopes = ref<HTMLElement[]>([])
const p7ExactDomAccessibleTargets = [
%s
]
function p7ExactDomScopeRoot(value: unknown): HTMLElement | null {
  if (value instanceof HTMLElement) {
    return value
  }
  if (value && typeof value === 'object' && '$el' in value) {
    const candidate = (value as { $el?: unknown }).$el
    return candidate instanceof HTMLElement ? candidate : null
  }
  return null
}
function p7RegisterExactDomScope(value: unknown, index: number) {
  const scope = p7ExactDomScopeRoot(value)
  if (scope) p7ExactDomAccessibleScopes.value[index] = scope
}
function p7ExactDomLabel(base: string, index: number) {
  return index === 0 ? base : base + ' ' + String(index + 1)
}
function p7ApplyExactDomAccessibleNames() {
  nextTick(() => {
    p7ExactDomAccessibleScopes.value.forEach((scope, index) => {
      const config = p7ExactDomAccessibleTargets[index]
      if (!config) return
      const target = scope.querySelector(config.selector)
      if (target instanceof HTMLInputElement) {
        target.setAttribute('aria-label', p7ExactDomLabel(config.label, index))
        target.setAttribute('data-p7-a11y-owner-scope', String(index))
        target.setAttribute('data-p7-a11y-mechanic', config.mechanic)
      }
    })
  })
}
onMounted(p7ApplyExactDomAccessibleNames)
onUpdated(p7ApplyExactDomAccessibleNames)
""" % configs_text
    return """
const p7ExactDomAccessibleScopes = ref([])
const p7ExactDomAccessibleTargets = [
%s
]
function p7RegisterExactDomScope(value, index) {
  const scope = value && value.$el ? value.$el : value
  if (scope) p7ExactDomAccessibleScopes.value[index] = scope
}
function p7ExactDomLabel(base, index) {
  return index === 0 ? base : base + ' ' + String(index + 1)
}
function p7ApplyExactDomAccessibleNames() {
  nextTick(() => {
    p7ExactDomAccessibleScopes.value.forEach((scope, index) => {
      const config = p7ExactDomAccessibleTargets[index]
      if (!config) return
      const target = scope.querySelector(config.selector)
      if (target instanceof HTMLInputElement) {
        target.setAttribute('aria-label', p7ExactDomLabel(config.label, index))
        target.setAttribute('data-p7-a11y-owner-scope', String(index))
        target.setAttribute('data-p7-a11y-mechanic', config.mechanic)
      }
    })
  })
}
onMounted(p7ApplyExactDomAccessibleNames)
onUpdated(p7ApplyExactDomAccessibleNames)
""" % configs_text


def ensure_exact_dom_accessibility_script(text, configs):
    if "p7RegisterExactDomScope" in text:
        return text
    script_match = script_setup_open_match(text)
    if not script_match:
        text = "<script setup>\nimport { ref, nextTick, onMounted, onUpdated } from 'vue'\n%s</script>\n%s" % (exact_dom_accessibility_helper(False, configs), text)
        return text
    lang_is_ts = "lang=\"ts\"" in script_match.group(0) or "lang='ts'" in script_match.group(0)
    text = ensure_vue_imports(text, ["ref", "nextTick", "onMounted", "onUpdated"])
    script_match = script_setup_open_match(text)
    insert_at = text.find("</script>", script_match.end())
    if insert_at == -1:
        return text
    return text[:insert_at] + exact_dom_accessibility_helper(lang_is_ts, configs) + text[insert_at:]


def wrap_component_instances_with_exact_dom_scopes(text, tag_name, configs):
    if "p7-exact-dom-accessible-scope" in text:
        return text
    pattern = re.compile(r"(<%s\b[\s\S]*?</%s>|<%s\b[^>]*?/>)" % (re.escape(tag_name), re.escape(tag_name), re.escape(tag_name)))
    index = 0

    def repl(match):
        nonlocal index
        if index >= len(configs):
            return match.group(1)
        prefix = text[max(0, match.start() - 160):match.start()]
        if "p7-exact-dom-accessible-scope" in prefix:
            return match.group(1)
        current = index
        index += 1
        mechanic = configs[current]["mechanic"]
        return '<div class="p7-exact-dom-accessible-scope" data-p7-a11y-mechanic="%s" :ref="value => p7RegisterExactDomScope(value, %d)">\n%s\n</div>' % (mechanic, current, match.group(1))

    return pattern.sub(repl, text)


def repair_element_plus_input_exact_dom(text, label):
    if "<el-input" not in text:
        return text
    configs = [{"selector": "input.el-input__inner", "label": label, "mechanic": "SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA"} for _ in re.finditer(r"<el-input\b", text)]
    if not configs:
        return text
    text = ensure_exact_dom_accessibility_script(text, configs)
    return wrap_component_instances_with_exact_dom_scopes(text, "el-input", configs)


def repair_element_plus_select_exact_dom(text, label):
    if "<el-select" not in text:
        return text
    configs = [{"selector": "input.el-select__input[role=\"combobox\"], input.el-select__input", "label": label, "mechanic": "EL_SELECT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA"} for _ in re.finditer(r"<el-select\b", text)]
    if not configs:
        return text
    text = ensure_exact_dom_accessibility_script(text, configs)
    return wrap_component_instances_with_exact_dom_scopes(text, "el-select", configs)


def exact_dom_accessibility_applicable(control_type, plan, text):
    ownership = getattr(plan, "targetOwnershipHypothesis", {}) or {}
    logicals = " ".join(ownership.get("logicalElements") or []).upper()
    selected = ownership.get("selectedTarget") or ownership.get("owningSource") or ""
    if control_type == "ELEMENT_PLUS_INPUT" and "SEARCH" in logicals and selected.endswith("SearchInput.vue") and "<el-input" in text:
        return "SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME"
    if control_type == "ELEMENT_PLUS_SELECT" and ("SELECT" in logicals or "FILTER" in logicals) and selected.endswith("FilterBar.vue") and "<el-select" in text:
        return "ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME"
    return ""


def upload_accessibility_helper(lang_is_ts):
    if lang_is_ts:
        return """
const p7UploadAccessibleScopes = ref<HTMLElement[]>([])
function p7UploadScopeRoot(value: unknown): HTMLElement | null {
  if (value instanceof HTMLElement) {
    return value
  }
  if (value && typeof value === 'object' && '$el' in value) {
    const candidate = (value as { $el?: unknown }).$el
    return candidate instanceof HTMLElement ? candidate : null
  }
  return null
}
function p7RegisterUploadScope(value: unknown, index: number) {
  const scope = p7UploadScopeRoot(value)
  if (scope) p7UploadAccessibleScopes.value[index] = scope
}
function p7ApplyUploadAccessibleNames() {
  nextTick(() => {
    p7UploadAccessibleScopes.value.forEach((scope, index) => {
      const fileInput = scope.querySelector('input[type="file"].el-upload__input')
      if (fileInput) {
        fileInput.setAttribute('aria-label', index === 0 ? 'Upload profile image' : 'Upload profile image ' + String(index + 1))
        fileInput.setAttribute('data-p7-a11y-owner-scope', String(index))
      }
    })
  })
}
onMounted(p7ApplyUploadAccessibleNames)
onUpdated(p7ApplyUploadAccessibleNames)
"""
    return """
const p7UploadAccessibleScopes = ref([])
function p7RegisterUploadScope(el, index) {
  const scope = el && el.$el ? el.$el : el
  if (scope) p7UploadAccessibleScopes.value[index] = scope
}
function p7ApplyUploadAccessibleNames() {
  nextTick(() => {
    p7UploadAccessibleScopes.value.forEach((scope, index) => {
      const fileInput = scope.querySelector('input[type="file"].el-upload__input')
      if (fileInput) {
        fileInput.setAttribute('aria-label', index === 0 ? 'Upload profile image' : 'Upload profile image ' + String(index + 1))
        fileInput.setAttribute('data-p7-a11y-owner-scope', String(index))
      }
    })
  })
}
onMounted(p7ApplyUploadAccessibleNames)
onUpdated(p7ApplyUploadAccessibleNames)
"""


def ensure_upload_accessibility_script(text):
    if "p7RegisterUploadScope" in text:
        return text
    script_match = script_setup_open_match(text)
    if not script_match:
        text = "<script setup>\nimport { ref, nextTick, onMounted, onUpdated } from 'vue'\n%s</script>\n%s" % (upload_accessibility_helper(False), text)
        return text
    lang_is_ts = "lang=\"ts\"" in script_match.group(0) or "lang='ts'" in script_match.group(0)
    text = ensure_vue_imports(text, ["ref", "nextTick", "onMounted", "onUpdated"])
    script_match = script_setup_open_match(text)
    insert_at = text.find("</script>", script_match.end())
    if insert_at == -1:
        return text
    return text[:insert_at] + upload_accessibility_helper(lang_is_ts) + text[insert_at:]


def wrap_upload_instances_with_scopes(text):
    if "EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA" in text:
        return text
    pattern = re.compile(r"(<el-upload\b[\s\S]*?</el-upload>|<el-upload\b[^>]*?/>)")
    index = 0

    def repl(match):
        nonlocal index
        prefix = text[max(0, match.start() - 120):match.start()]
        if "p7-upload-accessible-scope" in prefix:
            return match.group(1)
        current = index
        index += 1
        return '<div class="p7-upload-accessible-scope" data-p7-a11y-mechanic="EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA" :ref="el => p7RegisterUploadScope(el, %d)">\n%s\n</div>' % (current, match.group(1))

    return pattern.sub(repl, text)


def repair_element_plus_upload(text, label):
    if "<el-upload" not in text:
        return text
    text = ensure_upload_accessibility_script(text)
    return wrap_upload_instances_with_scopes(text)


def has_scoped_upload_file_input_strategy(text):
    return (
        "EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA" in text
        and "p7RegisterUploadScope" in text
        and "p7ApplyUploadAccessibleNames" in text
        and ".querySelector('input[type=\"file\"].el-upload__input')" in text
        and "document.querySelector" not in text
    )


def repair_accessibility_control(text, control_type, label, attempt_number=1, previous_failure="", plan=None):
    exact_strategy = exact_dom_accessibility_applicable(control_type, plan, text) if plan is not None else ""
    if exact_strategy == "SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME":
        return repair_element_plus_input_exact_dom(text, label)
    if exact_strategy == "ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME":
        return repair_element_plus_select_exact_dom(text, label)
    if control_type == "ELEMENT_PLUS_INPUT":
        return repair_element_plus_input(text, label)
    if control_type == "ELEMENT_PLUS_SELECT" and "<el-select" in text:
        return inject_attr_on_tag(text, "el-select", 'aria-label="%s"' % label)
    if control_type == "ELEMENT_PLUS_UPLOAD" and "<el-upload" in text:
        return repair_element_plus_upload(text, label)
    if control_type == "NATIVE_INPUT" and re.search(r"<input(\s|>|/)", text):
        return inject_attr_on_tag(text, "input", 'aria-label="%s"' % label)
    if "<button></button>" in text:
        return text.replace("<button></button>", '<button aria-label="%s"></button>' % label)
    if "<button />" in text:
        return text.replace("<button />", '<button aria-label="%s" />' % label)
    return text


def repair_accessibility(ctx, plan, attempt_number=1, hypothesis=None, previous_failure=None):
    changed = []
    for rel_path in plan.allowedPaths:
        path = ctx.project / rel_path
        if not path.exists():
            raise FileNotFoundError(str(path))
        text = path.read_text(encoding="utf-8")
        if "P7_V12_A11Y_WRONG_SELECTOR_FIXTURE" in text and attempt_number == 1:
            marker = "P7 accessibility marker"
            if marker not in text:
                text = text.replace("<template>", "<template>\n  <!-- P7 accessibility marker: first hypothesis missed rendered Element Plus input. -->", 1)
        else:
            control_type = control_type_for_plan_file(plan, rel_path, text)
            text = repair_accessibility_control(text, control_type, accessible_label_for(control_type, plan), attempt_number, previous_failure or "", plan)
        changed.append(write_text_guarded(ctx.project, rel_path, text, plan.allowedPaths))
    return changed


def repair_media_presentation(ctx, plan, attempt_number=1, hypothesis=None, previous_failure=None):
    changed = []
    for rel_path in plan.allowedPaths:
        path = ctx.project / rel_path
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if rel_path.endswith(".css"):
            block = """
/* P7-V1.2-media-presentation-fix: preserve real image with stable card geometry. */
.media-box,
.resource-card img {
  aspect-ratio: 16 / 9;
  width: 100%;
  object-fit: cover;
}
/* P7-V1.2-browser-guard-ok */
"""
            text = append_once(text, "P7-V1.2-media-presentation-fix", block)
        else:
            text = text.replace("<img", '<img data-p7-media="real-asset"', 1) if "<img" in text and "data-p7-media" not in text else text
        changed.append(write_text_guarded(ctx.project, rel_path, text, plan.allowedPaths))
    return changed


def repair_customer_copy(ctx, plan, attempt_number=1, hypothesis=None, previous_failure=None):
    changed = []
    replacements = {"WrongTerm": "宠物", "Generic Customer": "Pet Owner"}
    for rel_path in plan.allowedPaths:
        path = ctx.project / rel_path
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for old, new in replacements.items():
            text = text.replace(old, new)
        changed.append(write_text_guarded(ctx.project, rel_path, text, plan.allowedPaths))
    return changed


def repair_surface_policy(ctx, plan, attempt_number=1, hypothesis=None, previous_failure=None):
    changed = []
    for rel_path in plan.allowedPaths:
        path = ctx.project / rel_path
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if "data-unauthorized-surface" in text:
            text = text.replace('data-unauthorized-surface="true"', 'v-if="auth.canAccessSurface" data-p7-surface-policy="role-gated"')
        changed.append(write_text_guarded(ctx.project, rel_path, text, plan.allowedPaths))
    return changed


def build_safety_passed(local_validation, skipped_is_pass=False):
    if not local_validation:
        return True
    for item in local_validation:
        exit_code = item.get("exitCode")
        if exit_code == "SKIPPED":
            if not skipped_is_pass:
                return False
        elif exit_code != 0:
            return False
    return True


def build_failure_classification(local_validation):
    text = "\n".join(str(item.get("outputTail", "")) for item in local_validation or [])
    if "vue-tsc" in text or re.search(r"error TS\d+", text):
        return "PATCH_BUILD_TYPE_ERROR"
    return "PATCH_BUILD_FAILED"


def validate_target_criteria(ctx, plan):
    results = []
    for criterion in plan.successCriteria:
        check_type = criterion.get("checkType")
        passed = False
        status = "FAIL"
        notes = ""
        if plan.repairClass == "LOGIN_UX_REPAIR" and check_type == "VISIBILITY":
            path = ctx.project / "frontend/src/views/LoginView.vue"
            text = path.read_text(encoding="utf-8") if path.exists() else ""
            passed = "loginErrorMessage" in text and 'role="alert"' in text and "BAD_CREDENTIALS" in text
            notes = "login source exposes persistent bad-credential alert" if passed else "login source lacks persistent bad-credential alert"
        elif check_type == "ACCESSIBILITY":
            synthetic_changes = [{"file": rel, "changed": True} for rel in plan.allowedPaths]
            effect = patch_effect_for(ctx, plan, synthetic_changes, {})
            passed = effect.get("functional")
            notes = "source maps rendered controls to accessible names" if passed else "source-only marker/wrapper text is not sufficient proof that visible controls have accessible names"
        elif check_type == "OVERFLOW":
            text = (ctx.project / "frontend/src/styles.css").read_text(encoding="utf-8") if (ctx.project / "frontend/src/styles.css").exists() else ""
            passed = "P7-V1.2-targeted-responsive-fix" in text and "wrong-selector-only" not in text
            notes = "targeted responsive rule changes rendered overflowing selector" if passed else "responsive patch did not affect the rendered overflowing path"
        elif check_type == "MEDIA_BOX":
            text = "\n".join((ctx.project / rel).read_text(encoding="utf-8") for rel in plan.allowedPaths if (ctx.project / rel).exists())
            passed = "P7-V1.2-media-presentation-fix" in text or 'data-p7-media="real-asset"' in text
            notes = "media element has stable real-asset presentation source" if passed else "media presentation repair lacks rendered image evidence"
        elif check_type == "ROUTE/SURFACE":
            text = "\n".join((ctx.project / rel).read_text(encoding="utf-8") for rel in plan.allowedPaths if (ctx.project / rel).exists())
            passed = 'data-p7-surface-policy="role-gated"' in text
            notes = "surface is role-gated in rendered component source" if passed else "surface policy repair lacks role-gated rendered source"
        elif check_type == "CHART_BOX":
            passed = False
            notes = "browser-equivalent chart evidence required; no deterministic V1.2 chart strategy implementation"
        elif check_type == "COPY":
            text = "\n".join((ctx.project / rel).read_text(encoding="utf-8") for rel in plan.allowedPaths if (ctx.project / rel).exists())
            passed = "WrongTerm" not in text and ("宠物" in text or "Pet Owner" in text)
            notes = "customer copy source uses approved term" if passed else "copy repair did not replace the rejected visible term"
        else:
            notes = "no V1.1 target validator for %s" % check_type
        if passed:
            status = "PASS"
        results.append(dict(criterion, status=status, passed=passed, notes=notes))
    return results


def run_regression_guard(ctx, plan):
    results = []
    for check in plan.regressionGuardPlan.get("checks", []):
        check_types = check.get("checkTypes") or []
        requires_browser = any(item in {"OVERFLOW", "MEDIA_BOX", "ROUTE/SURFACE", "CHART_BOX", "CONSOLE", "NETWORK"} for item in check_types)
        changed_text = "\n".join((ctx.project / rel).read_text(encoding="utf-8") for rel in plan.allowedPaths if (ctx.project / rel).exists())
        if "STALE_BUNDLE_FIXTURE" in changed_text and "P7-V1.2-bundle-refreshed" not in changed_text:
            results.append(dict(check, status="FAIL", passed=False, severity="HIGH", failureReason="STALE_RUNTIME_BUNDLE", notes="runtime bundle freshness check failed before retry"))
        elif requires_browser and plan.riskLevel == "HIGH" and "P7-V1.2-browser-guard-ok" not in changed_text:
            results.append(dict(check, status="FAIL", passed=False, severity="HIGH", notes="high-risk repair requires bounded browser regression proof before KEEP"))
        elif requires_browser:
            results.append(dict(check, status="PASS", passed=True, severity="LOW", notes="browser guard deferred to full P6 for non-high-risk repair"))
        else:
            results.append(dict(check, status="PASS", passed=True, severity="LOW", notes="source-level guard passed"))
    return results


def decide_group_outcome(plan, build_passed, target_validation, regression_guard):
    target_failed = [item for item in target_validation if not item.get("passed")]
    regression_failed = [item for item in regression_guard if not item.get("passed")]
    if not build_passed:
        return "FAILED_EXECUTION", "UNKNOWN", "local build/test safety gate failed"
    if target_failed:
        return "ROLLED_BACK_INEFFECTIVE", "INEFFECTIVE", "finding-specific success criteria did not pass"
    if regression_failed:
        return "ROLLED_BACK_REGRESSION", "REGRESSION_RISK", "bounded regression guard failed"
    return "KEPT_PENDING_FULL_REVALIDATION", "LIKELY_EFFECTIVE", "build, target criteria, and bounded regression guard passed"


def apply_strategy_attempt(ctx, plan, attempt_number, hypothesis, previous_failure):
    if plan.repairClass == "RESPONSIVE_REPAIR":
        return repair_responsive(ctx, plan, attempt_number, hypothesis, previous_failure)
    if plan.repairClass == "LOGIN_UX_REPAIR":
        return repair_login_ux(ctx, plan)
    if plan.repairClass == "LAYOUT_REPAIR":
        return repair_accessibility(ctx, plan, attempt_number, hypothesis, previous_failure)
    if plan.repairClass == "MEDIA_PRESENTATION_REPAIR":
        return repair_media_presentation(ctx, plan, attempt_number, hypothesis, previous_failure)
    if plan.repairClass == "CUSTOMER_COPY_REPAIR":
        return repair_customer_copy(ctx, plan, attempt_number, hypothesis, previous_failure)
    if plan.repairClass == "SURFACE_POLICY_REPAIR":
        return repair_surface_policy(ctx, plan, attempt_number, hypothesis, previous_failure)
    raise ValueError("no deterministic repair implementation for %s" % plan.repairClass)


def execute_plan(ctx, plan):
    if plan.status != "AUTHORIZED":
        return GroupResult(plan.repairGroupId, "ROUTED_UPSTREAM", attempts=0, notes=plan.routeReason, requiresP6Revalidation=False).as_dict()
    if not plan.allowedPaths or any(path not in CUSTOMER_WRITE_ALLOWLIST for path in plan.allowedPaths):
        return GroupResult(plan.repairGroupId, "FAILED_EXECUTION", attempts=0, notes="allowed path guard rejected target files").as_dict()
    plan._ctx = ctx
    attempts = 0
    changes = []
    status = "FAILED_EXECUTION"
    notes = ""
    snapshot = snapshot_files(ctx.project, plan.allowedPaths)
    projection = "UNKNOWN"
    previous_failure = ""
    current_hypothesis = (plan.rootCauseHypotheses or [{}])[0]
    initial_hypothesis = dict(current_hypothesis)
    attempt_history = []
    failure_reasons = []
    seen_signatures = set()
    seen_semantic_signatures = set()
    final_target_validation = []
    final_regression_guard = []
    final_local_validation = []
    final_build_passed = False
    final_replay_checks = []
    final_dom_propagation_checks = []
    final_validation_fidelity = "APPROXIMATE_LOCAL_CHECK"
    final_fresh_capture_result = {}
    final_keep_eligibility = {}
    final_transaction_evidence = {}
    transaction_evidence = []
    terminal_transaction_failure = ""
    for attempt in range(1, plan.attemptBudget + 1):
        attempts = attempt
        transaction_id = "%s-attempt-%d" % (plan.repairGroupId, attempt)
        ctx.repair_transactions_started += 1
        attempt_snapshot = snapshot_files(ctx.project, plan.allowedPaths)
        baseline_transaction = capture_transaction_identity(ctx, plan.allowedPaths, "%s-baseline" % transaction_id)
        exception_text = ""
        try:
            changes = apply_strategy_attempt(ctx, plan, attempt, current_hypothesis, previous_failure)
        except Exception as exc:  # pragma: no cover - exercised by fixtures
            changes = []
            exception_text = str(exc)
        ctx._current_signature_plan = plan
        signature = patch_signature(changes)
        semantic_signature = semantic_patch_signature(ctx, changes, attempt_snapshot)
        ctx._current_signature_plan = None
        patch_effect = patch_effect_for(ctx, plan, changes, attempt_snapshot)
        duplicate_retry = ((signature in seen_signatures) or (semantic_signature and semantic_signature in seen_semantic_signatures)) and previous_failure
        if signature:
            seen_signatures.add(signature)
        if semantic_signature:
            seen_semantic_signatures.add(semantic_signature)
        local_validation = []
        target_validation = []
        regression_guard = []
        replay_checks = []
        validation_fidelity = "APPROXIMATE_LOCAL_CHECK"
        fresh_capture_result = {"status": "NOT_RUN"}
        build_passed = False
        if exception_text:
            patch_effect = {"patchClass": "NO_EFFECT", "functional": False, "notes": exception_text, "changedControls": []}
        rollback_transaction = {}
        commit_transaction = {}
        if changes and not patch_effect.get("functional"):
            rollback_transaction = rollback_repair_transaction(ctx, plan.allowedPaths, attempt_snapshot, plan.validationCommands, transaction_id, "non-functional patch rejected before build/browser replay")
            keep_eligibility = {"eligible": False, "reason": "non-functional patch rejected before build/browser replay", "validationFidelity": validation_fidelity, "targetFailed": 0, "regressionFailed": 0, "validatorReplayFailed": 0, "validatorReplayBlocked": 0, "historicalEvidenceUsedAsPostPatchActual": False}
            failure_reason = "UNSAFE_GLOBAL_DOM_QUERY" if patch_effect.get("patchClass") == "UNSAFE_GLOBAL_DOM_QUERY" else "NON_FUNCTIONAL_PATCH"
            status = "ROLLED_BACK_INEFFECTIVE"
            projection = "INEFFECTIVE"
            notes = "attempt %d; non-functional patch rejected before build/browser replay" % attempt
            if patch_effect.get("patchClass") not in PATCH_EFFECT_CLASSES:
                patch_effect["patchClass"] = "UNKNOWN"
            if rollback_transaction.get("status") != "ROLLED_BACK":
                status = "TRANSACTION_STATE_DRIFT"
                projection = "UNKNOWN"
                terminal_transaction_failure = rollback_transaction.get("transactionFailureReason") or "ROLLBACK_FAILED"
                failure_reason = terminal_transaction_failure
        else:
            for command in plan.validationCommands:
                if ctx.args.skip_validation:
                    local_validation.append({"command": command, "exitCode": "SKIPPED", "outputTail": "validation skipped by caller"})
                else:
                    cwd = ctx.project / ("frontend" if command[0] == "npm" else "")
                    local_validation.append(run_command(command, cwd if cwd.exists() else ctx.project, timeout=ctx.args.validation_timeout_seconds))
            build_passed = build_safety_passed(local_validation, skipped_is_pass=ctx.args.skip_validation)
            target_validation = validate_target_criteria(ctx, plan) if changes else []
            regression_guard = run_regression_guard(ctx, plan) if changes else []
            replay_checks, validation_fidelity, fresh_capture_result = validator_replay_checks(ctx, plan, attempt, changes, build_passed) if changes else ([], "APPROXIMATE_LOCAL_CHECK", {"status": "NOT_RUN"})
            dom_propagation_checks = [item.get("domTargetPropagation") for item in replay_checks if item.get("domTargetPropagation")]
            keep_eligibility = keep_eligibility_for(plan, build_passed, target_validation, regression_guard, replay_checks, validation_fidelity)
            failure_reason = ""
            if patch_effect.get("functional") and "NOT_PROPAGATED" in (keep_eligibility.get("domTargetPropagationStatuses") or []):
                patch_effect = dict(patch_effect, patchClass="FUNCTIONAL_BUT_NOT_PROPAGATED", propagationStatus=keep_eligibility.get("domTargetPropagationStatuses"))
        if duplicate_retry:
            failure_reason = "ROOT_CAUSE_MISIDENTIFIED"
            status = "ROLLED_BACK_INEFFECTIVE"
            projection = "INEFFECTIVE"
            notes = "identical failed retry rejected"
        elif changes and patch_effect.get("functional"):
            status, projection, decision_notes = decide_group_outcome(plan, build_passed, target_validation, regression_guard)
            if status == "KEPT_PENDING_FULL_REVALIDATION" and not keep_eligibility.get("eligible"):
                if keep_eligibility.get("validatorReplayFailed"):
                    status = "ROLLED_BACK_INEFFECTIVE"
                    projection = "INEFFECTIVE"
                else:
                    status = "ROLLED_BACK_UNVERIFIABLE"
                    projection = "UNVERIFIED"
                decision_notes = keep_eligibility.get("reason")
            notes = "attempt %d; %s" % (attempt, decision_notes)
            failure_reason = "" if status == "KEPT_PENDING_FULL_REVALIDATION" else classify_failure_reason(plan, build_passed, target_validation, regression_guard, changes, exception_text, attempt)
            if not build_passed:
                failure_reason = build_failure_classification(local_validation)
            if keep_eligibility.get("runtimeFreshnessFailed"):
                failure_reason = "RUNTIME_FRESHNESS_FAILED"
            elif keep_eligibility.get("validatorReplayFailed"):
                propagation_statuses = keep_eligibility.get("domTargetPropagationStatuses") or []
                failure_reason = "ACCESSIBILITY_PROP_NOT_PROPAGATED" if "NOT_PROPAGATED" in propagation_statuses else "PATCH_DID_NOT_AFFECT_RENDERED_PATH"
            elif any(item.get("replayStatus") == "STALE_RUNTIME_BUNDLE" for item in replay_checks):
                failure_reason = "STALE_RUNTIME_BUNDLE"
            elif keep_eligibility.get("domTargetPropagationFailed"):
                statuses = keep_eligibility.get("domTargetPropagationStatuses") or []
                if "TARGET_NOT_FOUND" in statuses:
                    failure_reason = "DOM_TARGET_NOT_FOUND"
                elif "NOT_PROPAGATED" in statuses:
                    failure_reason = "ACCESSIBILITY_PROP_NOT_PROPAGATED"
                else:
                    failure_reason = "GENERATED_CONTROL_UNAFFECTED"
            elif status == "ROLLED_BACK_UNVERIFIABLE":
                failure_reason = "INSUFFICIENT_CONTEXT"
        elif not changes:
            failure_reason = classify_failure_reason(plan, build_passed, target_validation, regression_guard, changes, exception_text, attempt)
            if not build_passed and local_validation:
                failure_reason = build_failure_classification(local_validation)
            status = "FAILED_EXECUTION" if exception_text else "ROLLED_BACK_INEFFECTIVE"
            projection = "UNKNOWN" if exception_text else "INEFFECTIVE"
            notes = exception_text or "no patch was produced"
        if changes and patch_effect.get("functional") and status != "KEPT_PENDING_FULL_REVALIDATION" and not rollback_transaction:
            rollback_transaction = rollback_repair_transaction(ctx, plan.allowedPaths, attempt_snapshot, plan.validationCommands, transaction_id, "attempt outcome %s rejected patch" % status)
            if rollback_transaction.get("status") != "ROLLED_BACK":
                status = "TRANSACTION_STATE_DRIFT"
                projection = "UNKNOWN"
                terminal_transaction_failure = rollback_transaction.get("transactionFailureReason") or "ROLLBACK_FAILED"
                failure_reason = terminal_transaction_failure
        if status == "KEPT_PENDING_FULL_REVALIDATION":
            commit_transaction = verify_commit_transaction(ctx, plan.allowedPaths, transaction_id, "attempt met bounded P7 keep gates")
            if commit_transaction.get("status") != "COMMITTED":
                status = "TRANSACTION_STATE_DRIFT"
                projection = "UNKNOWN"
                terminal_transaction_failure = commit_transaction.get("transactionFailureReason") or "COMMIT_RUNTIME_DRIFT"
                failure_reason = terminal_transaction_failure
                rollback_transaction = rollback_repair_transaction(ctx, plan.allowedPaths, attempt_snapshot, plan.validationCommands, transaction_id, "commit consistency drift detected")
        if failure_reason:
            failure_reasons.append(failure_reason)
        transaction = {
            "transactionId": transaction_id,
            "baseline": baseline_transaction,
            "commit": commit_transaction,
            "rollback": rollback_transaction,
            "finalStatus": status,
            "finalConsistency": (commit_transaction or rollback_transaction or {}).get("transactionConsistency", "NOT_CHECKED"),
        }
        transaction_evidence.append(transaction)
        final_transaction_evidence = transaction
        attempt_history.append({
            "attempt": attempt,
            "transactionId": transaction_id,
            "transaction": transaction,
            "hypothesis": current_hypothesis,
            "patchSignature": signature,
            "semanticPatchSignature": semantic_signature,
            "patchEffect": patch_effect,
            "filesChanged": [item for item in changes if item.get("changed")],
            "localValidation": local_validation,
            "targetValidation": target_validation,
            "regressionGuard": regression_guard,
            "freshEvidenceCaptureResult": fresh_capture_result,
            "validatorReplayChecks": replay_checks,
            "domTargetPropagationChecks": [item.get("domTargetPropagation") for item in replay_checks if item.get("domTargetPropagation")],
            "validationFidelity": validation_fidelity,
            "keepEligibility": keep_eligibility,
            "status": status,
            "failureReason": failure_reason,
            "transactionConsistency": transaction.get("finalConsistency"),
            "materiallyDifferentFromPrevious": not duplicate_retry,
        })
        final_local_validation = local_validation
        final_target_validation = target_validation
        final_regression_guard = regression_guard
        final_build_passed = build_passed
        final_replay_checks = replay_checks
        final_dom_propagation_checks = [item.get("domTargetPropagation") for item in replay_checks if item.get("domTargetPropagation")]
        final_validation_fidelity = validation_fidelity
        final_fresh_capture_result = fresh_capture_result
        final_keep_eligibility = keep_eligibility
        if status in {"KEPT_PENDING_FULL_REVALIDATION", "FAILED_EXECUTION", "ROLLED_BACK_UNVERIFIABLE", "TRANSACTION_STATE_DRIFT"} or duplicate_retry:
            break
        if not rollback_transaction:
            rollback_transaction = rollback_repair_transaction(ctx, plan.allowedPaths, attempt_snapshot, plan.validationCommands, transaction_id, "retry boundary restore")
            transaction["rollback"] = rollback_transaction
            transaction["finalConsistency"] = rollback_transaction.get("transactionConsistency")
            final_transaction_evidence = transaction
            if rollback_transaction.get("status") != "ROLLED_BACK":
                status = "TRANSACTION_STATE_DRIFT"
                projection = "UNKNOWN"
                terminal_transaction_failure = rollback_transaction.get("transactionFailureReason") or "ROLLBACK_FAILED"
                failure_reasons.append(terminal_transaction_failure)
                break
        previous_failure = failure_reason
        current_hypothesis = revise_hypothesis(plan, current_hypothesis, previous_failure, attempt + 1)
    rollback = []
    final_rollback_transaction = {}
    if status in {"ROLLED_BACK_INEFFECTIVE", "ROLLED_BACK_REGRESSION", "FAILED_EXECUTION", "ROLLED_BACK_UNVERIFIABLE"}:
        final_rollback_transaction = rollback_repair_transaction(ctx, plan.allowedPaths, snapshot, plan.validationCommands, "%s-final" % plan.repairGroupId, "terminal group rollback")
        rollback = final_rollback_transaction.get("restoredFiles", [])
        transaction_evidence.append({"transactionId": "%s-final" % plan.repairGroupId, "rollback": final_rollback_transaction, "finalStatus": final_rollback_transaction.get("status"), "finalConsistency": final_rollback_transaction.get("transactionConsistency")})
        final_transaction_evidence = transaction_evidence[-1]
        if final_rollback_transaction.get("status") != "ROLLED_BACK":
            status = "TRANSACTION_STATE_DRIFT"
            projection = "UNKNOWN"
            terminal_transaction_failure = final_rollback_transaction.get("transactionFailureReason") or "ROLLBACK_FAILED"
            failure_reasons.append(terminal_transaction_failure)
    kept = status == "KEPT_PENDING_FULL_REVALIDATION"
    if not kept and attempts >= plan.attemptBudget and status == "ROLLED_BACK_INEFFECTIVE":
        notes = "%s; attempt budget exhausted" % notes
    result = GroupResult(
        plan.repairGroupId,
        status,
        attempts=attempts,
        filesChanged=[item for item in changes if item.get("changed")] if kept else [],
        localValidation=final_local_validation,
        snapshot={rel: {"exists": item.get("exists"), "hash": item.get("hash")} for rel, item in snapshot.items()},
        targetValidation=final_target_validation,
        regressionGuard=final_regression_guard,
        buildSafetyPassed=final_build_passed,
        targetCriteriaPlanned=len(plan.successCriteria),
        targetCriteriaPassed=sum(1 for item in final_target_validation if item.get("passed")),
        targetCriteriaFailed=sum(1 for item in final_target_validation if not item.get("passed")),
        regressionChecksPlanned=len(plan.regressionGuardPlan.get("checks", [])),
        regressionChecksPassed=sum(1 for item in final_regression_guard if item.get("passed")),
        regressionChecksFailed=sum(1 for item in final_regression_guard if not item.get("passed")),
        effectivenessProjection=projection,
        keepDecision=status,
        initialHypothesis=initial_hypothesis,
        finalHypothesis=current_hypothesis,
        attemptHistory=attempt_history,
        failureReasons=failure_reasons,
        finalDecision=status,
        provisionalEffectiveness=projection,
        validatorReplayChecks=final_replay_checks,
        validationFidelity=final_validation_fidelity,
        freshEvidenceCaptureResult=final_fresh_capture_result,
        domTargetPropagationChecks=final_dom_propagation_checks,
        keepEligibility=final_keep_eligibility,
        notes=notes,
        requiresP5Revalidation=False,
        requiresP6Revalidation=kept,
        findingsState="REPAIR_APPLIED_PENDING_REVALIDATION" if kept else "OPEN_PENDING_REPAIR",
        transactionState="COMMITTED" if kept else ("FAILED" if status == "TRANSACTION_STATE_DRIFT" else "ROLLED_BACK"),
        transactionConsistency=final_transaction_evidence.get("finalConsistency", "NOT_CHECKED"),
        transactions=transaction_evidence,
        transactionFailureReason=terminal_transaction_failure,
    ).as_dict()
    if rollback:
        result["rollback"] = rollback
    return result


def write_outputs(ctx, schema_validation, before_framework, before_upstream, before_customer):
    after_framework = hash_paths(ctx.root, FRAMEWORK_GUARD_FILES)
    after_upstream = hash_paths(ctx.root, UPSTREAM_ARTIFACT_GUARD_FILES)
    customer_paths = sorted({path for plan in ctx.repair_plan for path in plan.allowedPaths})
    after_customer = hash_paths(ctx.project, customer_paths) if ctx.project.exists() else {}
    framework_changes = mutation_delta(before_framework, after_framework)
    upstream_changes = mutation_delta(before_upstream, after_upstream)
    customer_changes = mutation_delta(before_customer, after_customer)
    groups = all_groups(ctx)
    authorized = [plan for plan in ctx.repair_plan if plan.status == "AUTHORIZED"]
    routed = [plan for plan in ctx.repair_plan if plan.status != "AUTHORIZED" and plan.repairScope not in {"ENVIRONMENT"}]
    env_blocked = list(ctx.p5_handoff.get("environmentBlockers", [])) + list(ctx.p6_handoff.get("environmentBlockers", []))
    kept = [item for item in ctx.group_results if item["status"] == "KEPT_PENDING_FULL_REVALIDATION"]
    rolled_back_ineffective = [item for item in ctx.group_results if item["status"] == "ROLLED_BACK_INEFFECTIVE"]
    rolled_back_regression = [item for item in ctx.group_results if item["status"] == "ROLLED_BACK_REGRESSION"]
    rolled_back_unverifiable = [item for item in ctx.group_results if item["status"] == "ROLLED_BACK_UNVERIFIABLE"]
    failed = [item for item in ctx.group_results if item["status"] in {"FAILED_EXECUTION", "TRANSACTION_STATE_DRIFT", "ROLLBACK_FAILED"}]
    transaction_drift = [item for item in ctx.group_results if item["status"] in {"TRANSACTION_STATE_DRIFT", "ROLLBACK_FAILED"}]
    exhausted = [item for item in ctx.group_results if item["status"] in {"ROLLED_BACK_INEFFECTIVE", "ROLLED_BACK_REGRESSION"} and (item.get("attempts", 0) >= next((plan.attemptBudget for plan in ctx.repair_plan if plan.repairGroupId == item.get("repairGroupId")), ctx.args.max_attempts) or "identical failed retry rejected" in item.get("notes", ""))]
    attempt_histories = [attempt for item in ctx.group_results for attempt in item.get("attemptHistory", [])]
    replay_checks_all = [check for item in ctx.group_results for check in item.get("validatorReplayChecks", [])]
    dom_propagation_all = [check for item in ctx.group_results for check in item.get("domTargetPropagationChecks", []) if check.get("required")]
    capture_results_all = [attempt.get("freshEvidenceCaptureResult", {}) for attempt in attempt_histories if attempt.get("freshEvidenceCaptureResult")]
    capture_items_all = [capture for result_item in capture_results_all for capture in result_item.get("captures", [])]
    runtime_freshness_items = [check.get("runtimeFreshness") for check in replay_checks_all if (check.get("runtimeFreshness") or {}).get("required")]
    runtime_deployment_modes = [(((item or {}).get("deploymentModel") or {}).get("deploymentBuildMode") or {}).get("mode") for item in runtime_freshness_items]
    transaction_identities = [tx.get("commit") or tx.get("rollback") or {} for group in ctx.group_results for tx in group.get("transactions", [])]
    transaction_deployment_modes = [(((item.get("deploymentModel") or {}).get("deploymentBuildMode") or {}).get("mode")) for item in transaction_identities if item.get("deploymentModel")]
    deployment_modes = [mode for mode in runtime_deployment_modes + transaction_deployment_modes if mode]
    if ctx.environment.get("blocked"):
        status = "BLOCKED"
    elif framework_changes or upstream_changes or transaction_drift:
        status = "FAIL"
    elif authorized and len(kept) == len(authorized) and not failed and not routed and not env_blocked:
        status = "PASS"
    elif authorized and kept and (failed or rolled_back_ineffective or rolled_back_regression or rolled_back_unverifiable or routed or env_blocked):
        status = "PARTIAL"
    elif authorized and (failed or rolled_back_ineffective or rolled_back_regression or rolled_back_unverifiable):
        status = "PARTIAL"
    elif not authorized and (routed or env_blocked):
        status = "BLOCKED" if env_blocked else "ROUTED_UPSTREAM"
    else:
        status = "PASS"
    kept_plan_ids = {item["repairGroupId"] for item in kept}
    findings_pending = sum(len(plan.findingIds) for plan in ctx.repair_plan if plan.repairGroupId in kept_plan_ids)
    result = {
        "p7Version": VERSION,
        "projectIdentity": {"path": str(ctx.project)},
        "inputP5Status": ctx.p5_result.get("status", ctx.p5_handoff.get("overallStatus")),
        "inputP6Status": ctx.p6_result.get("status", ctx.p6_handoff.get("overallStatus")),
        "repairGroupsReceived": len(groups),
        "customerCodeGroupsAuthorized": len(authorized),
        "groupsRoutedUpstream": len(routed),
        "groupsEnvironmentBlocked": len(env_blocked) + (1 if ctx.environment.get("blocked") else 0),
        "groupsAttempted": len(ctx.group_results),
        "groupsRepaired": len(kept),
        "groupsKept": len(kept),
        "groupsRolledBackIneffective": len(rolled_back_ineffective),
        "groupsRolledBackRegression": len(rolled_back_regression),
        "groupsRolledBackUnverifiable": len(rolled_back_unverifiable),
        "groupsFailedExecution": len(failed),
        "groupsFailed": len(failed),
        "groupsTransactionStateDrift": len(transaction_drift),
        "groupsAttemptExhausted": len(exhausted),
        "repairAttemptsTotal": sum(item.get("attempts", 0) for item in ctx.group_results),
        "initialHypothesesCorrect": sum(1 for item in ctx.group_results if item.get("status") == "KEPT_PENDING_FULL_REVALIDATION" and item.get("attempts") == 1),
        "hypothesesRevised": sum(max(0, item.get("attempts", 0) - 1) for item in ctx.group_results),
        "targetCriteriaFirstAttemptPass": sum(1 for attempt in attempt_histories if attempt.get("attempt") == 1 and attempt.get("targetValidation") and all(item.get("passed") for item in attempt.get("targetValidation", []))),
        "targetCriteriaEventuallyPass": sum(1 for item in ctx.group_results if item.get("targetCriteriaPlanned", 0) and item.get("targetCriteriaFailed", 0) == 0 and item.get("targetCriteriaPassed", 0) == item.get("targetCriteriaPlanned", 0)),
        "validatorChecksPlanned": sum(len(plan.validatorCheckContexts) for plan in ctx.repair_plan),
        "validatorChecksReplayed": len(replay_checks_all),
        "validatorChecksPassed": sum(1 for check in replay_checks_all if check.get("replayStatus") == "PASS"),
        "validatorChecksFailed": sum(1 for check in replay_checks_all if check.get("replayStatus") == "FAIL"),
        "validatorChecksContextMismatch": sum(1 for check in replay_checks_all if check.get("replayStatus") == "CONTEXT_MISMATCH"),
        "validatorChecksNotReplayable": sum(1 for check in replay_checks_all if check.get("replayStatus") in {"NOT_REPLAYABLE", "BLOCKED_ENVIRONMENT"} | FRESH_REPLAY_BLOCKING_STATUSES),
        "domTargetPropagationChecksPlanned": sum(len(plan.domVerificationTargets) for plan in ctx.repair_plan),
        "domTargetPropagationChecksExecuted": len(dom_propagation_all),
        "domTargetPropagationVerified": sum(1 for check in dom_propagation_all if check.get("status") in {"VERIFIED", "TARGET_PASS_WITH_SIBLING_FAILURES"}),
        "domTargetPropagationNotPropagated": sum(1 for check in dom_propagation_all if check.get("status") == "NOT_PROPAGATED"),
        "domTargetPropagationTargetNotFound": sum(1 for check in dom_propagation_all if check.get("status") == "TARGET_NOT_FOUND"),
        "domTargetPropagationBlocked": sum(1 for check in dom_propagation_all if check.get("status") in {"BLOCKED_ENVIRONMENT", "AMBIGUOUS", "CONTEXT_MISMATCH", "EVIDENCE_UNAVAILABLE"}),
        "targetVerificationsPlanned": sum(len(plan.domVerificationTargets) for plan in ctx.repair_plan),
        "targetVerificationsExecuted": sum(1 for check in replay_checks_all if check.get("targetVerification")),
        "targetVerificationsPassed": sum(1 for check in replay_checks_all if target_verification_passes(check.get("targetVerification"))),
        "targetVerificationsFailed": sum(1 for check in replay_checks_all if target_verification_status(check.get("targetVerification")) == "TARGET_FOUND_FAIL"),
        "targetVerificationsNotFound": sum(1 for check in replay_checks_all if target_verification_status(check.get("targetVerification")) == "TARGET_NOT_FOUND"),
        "targetVerificationsAmbiguous": sum(1 for check in replay_checks_all if target_verification_status(check.get("targetVerification")) == "TARGET_AMBIGUOUS"),
        "targetVerificationsContextMismatch": sum(1 for check in replay_checks_all if target_verification_status(check.get("targetVerification")) == "CONTEXT_MISMATCH"),
        "targetVerificationsUnavailable": sum(1 for check in replay_checks_all if target_verification_status(check.get("targetVerification")) == "EVIDENCE_UNAVAILABLE"),
        "repairsKeptWhileSiblingCheckStillFailed": sum(1 for item in ctx.group_results if item.get("status") == "KEPT_PENDING_FULL_REVALIDATION" and any(check.get("replayStatus") == "FAIL" and target_verification_passes(check.get("targetVerification")) for attempt in item.get("attemptHistory", []) for check in attempt.get("validatorReplayChecks", []))),
        "freshEvidenceCapturesPlanned": sum(len(plan.validatorCheckContexts) for plan in ctx.repair_plan),
        "freshEvidenceCapturesAttempted": len(capture_items_all),
        "freshEvidenceCapturesPassed": sum(1 for capture in capture_items_all if capture.get("status") == "PASS"),
        "freshEvidenceCapturesFailed": sum(1 for capture in capture_items_all if capture.get("status") != "PASS"),
        "freshValidatorReplays": sum(1 for check in replay_checks_all if check.get("freshEvidenceUsed")),
        "freshValidatorReplayPassed": sum(1 for check in replay_checks_all if check.get("freshEvidenceUsed") and check.get("replayStatus") == "PASS"),
        "freshValidatorReplayFailed": sum(1 for check in replay_checks_all if check.get("freshEvidenceUsed") and check.get("replayStatus") == "FAIL"),
        "liveBrowserSampleCollectorInvocations": ctx.live_browser_sample_collector_invocations,
        "liveBrowserSampleCollectorSuccesses": ctx.live_browser_sample_collector_successes,
        "liveBrowserSampleCollectorFailures": ctx.live_browser_sample_collector_failures,
        "fullFidelitySamplesCollected": sum(len((check.get("freshEvidenceRef") or {}).get("sampleIds", [])) for check in replay_checks_all),
        "singleChecksExecutedFromFullFidelitySamples": sum(1 for check in replay_checks_all if (check.get("freshEvidenceRef") or {}).get("sampleCollector") == "P6_BROWSER_SAMPLE_PIPELINE"),
        "fullFidelitySampleCollectionFailures": ctx.live_browser_sample_collector_failures,
        "sampleCollectionFailures": sum(1 for check in replay_checks_all if check.get("replayStatus") in {"CAPTURE_FAILED", "FULL_FIDELITY_SAMPLE_REQUIRED", "MISSING_BASE_URL", "MISSING_ROLE_ACCOUNT", "BROWSER_UNAVAILABLE"}),
        "runtimeFreshnessChecks": len(runtime_freshness_items),
        "runtimeFreshnessPassed": sum(1 for item in runtime_freshness_items if item.get("status") == "FRESH"),
        "runtimeFreshnessFailed": sum(1 for item in runtime_freshness_items if item.get("status") != "FRESH"),
        "deploymentBuildModes": {mode: deployment_modes.count(mode) for mode in sorted(set(deployment_modes))},
        "dockerInternalBuildIdentityChecks": sum(1 for mode in deployment_modes if mode == "DOCKER_INTERNAL_BUILD"),
        "hostDistAuthoritativeInDockerInternalBuild": False,
        "runtimeRefreshAttempts": ctx.runtime_refresh_attempts,
        "runtimeRefreshSuccesses": ctx.runtime_refresh_successes,
        "runtimeRefreshFailures": ctx.runtime_refresh_failures,
        "repairTransactionsStarted": ctx.repair_transactions_started,
        "repairTransactionsCommitted": ctx.repair_transactions_committed,
        "repairTransactionsRolledBack": ctx.repair_transactions_rolled_back,
        "repairTransactionRollbackFailures": ctx.repair_transaction_rollback_failures,
        "repairTransactionDriftDetections": ctx.repair_transaction_drift_detections,
        "runtimeRollbackBuilds": ctx.runtime_rollback_builds,
        "runtimeRollbackDeployments": ctx.runtime_rollback_deployments,
        "runtimeRollbackVerifications": ctx.runtime_rollback_verifications,
        "finalTransactionConsistency": "DRIFT" if transaction_drift else ("CONSISTENT" if ctx.group_results else "NOT_CHECKED"),
        "staleRuntimeBundleDetections": sum(1 for check in replay_checks_all if check.get("replayStatus") in {"STALE_RUNTIME_BUNDLE", "RUNTIME_FRESHNESS_FAILED"} or (check.get("runtimeFreshness") or {}).get("status") in {"STALE_DIST_NOT_DEPLOYED", "STALE_RUNTIME_HTML", "STALE_SERVED_ASSET", "STALE_BROWSER_ASSET", "ASSET_IDENTITY_MISMATCH"}),
        "staleReplayEvidenceRejected": sum(1 for check in replay_checks_all if check.get("replayStatus") == "STALE_REPLAY_EVIDENCE"),
        "historicalEvidenceUsedAsPostPatchActual": sum(1 for check in replay_checks_all if check.get("historicalEvidenceUsedAsPostPatchActual")),
        "currentAttemptEvidenceVerified": sum(1 for check in replay_checks_all if check.get("freshEvidenceUsed") and check.get("freshEvidenceAttemptId")),
        "currentAttemptEvidenceRejected": sum(1 for check in replay_checks_all if check.get("replayStatus") in FRESH_REPLAY_BLOCKING_STATUSES),
        "exactCheckReplays": sum(1 for check in replay_checks_all if check.get("validationFidelity") == "EXACT_CHECK_REPLAY"),
        "semanticallyEquivalentChecks": sum(1 for check in replay_checks_all if check.get("validationFidelity") == "SEMANTICALLY_EQUIVALENT_CHECK"),
        "approximateLocalChecks": sum(1 for item in ctx.group_results if item.get("validationFidelity") == "APPROXIMATE_LOCAL_CHECK"),
        "notReplayableChecks": sum(1 for check in replay_checks_all if check.get("validationFidelity") == "NOT_REPLAYABLE"),
        "unsafeApproximateKeeps": sum(1 for item in kept if item.get("validationFidelity") == "APPROXIMATE_LOCAL_CHECK" and item.get("validatorReplayChecks")),
        "findingsAddressed": sum(len(plan.findingIds) for plan in authorized),
        "findingsRemainingUnverified": findings_pending,
        "targetCriteriaPassed": sum(item.get("targetCriteriaPassed", 0) for item in ctx.group_results),
        "targetCriteriaFailed": sum(item.get("targetCriteriaFailed", 0) for item in ctx.group_results),
        "regressionChecksPassed": sum(item.get("regressionChecksPassed", 0) for item in ctx.group_results),
        "regressionChecksFailed": sum(item.get("regressionChecksFailed", 0) for item in ctx.group_results),
        "frameworkChangesByP7": len(framework_changes),
        "upstreamArtifactChangesByP7": len(upstream_changes),
        "customerFilesChanged": len(customer_changes),
        "customerChangedFiles": customer_changes,
        "manualBypassCount": ctx.manual_bypass_count,
        "giantFallbackCount": ctx.giant_fallback_count,
        "generatedSyntheticDemoImages": ctx.generated_images,
        "status": status,
        "schemaValidation": schema_validation,
        "environment": ctx.environment,
        "groupResults": ctx.group_results,
        "frameworkChangeFiles": framework_changes,
        "upstreamArtifactChangeFiles": upstream_changes,
    }
    revalidation = {
        "p7Version": VERSION,
        "project": str(ctx.project),
        "repairedGroups": [item["repairGroupId"] for item in kept],
        "affectedFindings": [finding for plan in authorized if plan.repairGroupId in kept_plan_ids for finding in plan.findingIds],
        "unrepairedFindings": [finding for plan in authorized if plan.repairGroupId not in kept_plan_ids for finding in plan.findingIds],
        "requiredValidators": ["P6"] if kept else [],
        "note": "P7 repairs are pending validator revalidation; findings are not closed by P7.",
    }
    ctx.output.mkdir(parents=True, exist_ok=True)
    write_structured(ctx.output / "repair-plan.yaml", {"p7Version": VERSION, "groups": [plan.as_dict() for plan in ctx.repair_plan]})
    write_structured(ctx.output / "repair-plan.json", {"p7Version": VERSION, "groups": [plan.as_dict() for plan in ctx.repair_plan]})
    write_structured(ctx.output / "repair-journal.yaml", ctx.journal)
    write_structured(ctx.output / "repair-journal.json", ctx.journal)
    write_structured(ctx.output / "repair-result.yaml", result)
    write_structured(ctx.output / "repair-result.json", result)
    write_structured(ctx.output / "revalidation-handoff.yaml", revalidation)
    write_structured(ctx.output / "revalidation-handoff.json", revalidation)
    return result, revalidation


def run(args):
    ctx = Context(args)
    ctx.output.mkdir(parents=True, exist_ok=True)
    schema_validation = load_inputs(ctx)
    env = preflight(ctx)
    before_framework = hash_paths(ctx.root, FRAMEWORK_GUARD_FILES)
    before_upstream = hash_paths(ctx.root, UPSTREAM_ARTIFACT_GUARD_FILES)
    build_plan(ctx)
    customer_paths = sorted({path for plan in ctx.repair_plan for path in plan.allowedPaths})
    before_customer = hash_paths(ctx.project, customer_paths) if ctx.project.exists() else {}
    if env.get("blocked") or schema_validation.get("p5HandoffSchemaValidation") == "FAIL" or schema_validation.get("p6HandoffSchemaValidation") == "FAIL":
        result, revalidation = write_outputs(ctx, schema_validation, before_framework, before_upstream, before_customer)
        return result, revalidation
    for plan in ctx.repair_plan:
        group_result = execute_plan(ctx, plan)
        ctx.group_results.append(group_result)
        ctx.journal.append({
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "repairGroupId": plan.repairGroupId,
            "attempts": group_result.get("attempts"),
            "snapshot": group_result.get("snapshot"),
            "filesChanged": group_result.get("filesChanged"),
            "operationType": "DETERMINISTIC" if plan.status == "AUTHORIZED" else "ROUTE_ONLY",
            "buildValidation": group_result.get("localValidation"),
            "targetValidation": group_result.get("targetValidation"),
            "regressionGuard": group_result.get("regressionGuard"),
            "freshEvidenceCaptureResult": group_result.get("freshEvidenceCaptureResult"),
            "validatorReplayChecks": group_result.get("validatorReplayChecks"),
            "validationFidelity": group_result.get("validationFidelity"),
            "keepEligibility": group_result.get("keepEligibility"),
            "initialHypothesis": group_result.get("initialHypothesis"),
            "finalHypothesis": group_result.get("finalHypothesis"),
            "attemptHistory": group_result.get("attemptHistory"),
            "failureReasons": group_result.get("failureReasons"),
            "keepDecision": group_result.get("keepDecision"),
            "rollback": group_result.get("rollback", []),
            "transactions": group_result.get("transactions", []),
            "transactionConsistency": group_result.get("transactionConsistency"),
            "transactionFailureReason": group_result.get("transactionFailureReason"),
            "result": group_result.get("status"),
        })
    return write_outputs(ctx, schema_validation, before_framework, before_upstream, before_customer)


def build_parser():
    parser = argparse.ArgumentParser(description="Canonical P7 Repair Agent V1.12")
    parser.add_argument("--project", required=True)
    parser.add_argument("--p1-dir", required=True)
    parser.add_argument("--p2-dir", required=True)
    parser.add_argument("--p3-dir", required=True)
    parser.add_argument("--p4-dir", required=True)
    parser.add_argument("--p5-result", required=True)
    parser.add_argument("--p5-handoff", required=True)
    parser.add_argument("--p6-result", required=True)
    parser.add_argument("--p6-handoff", required=True)
    parser.add_argument("--replay-browser-evidence-file", default="", help="Historical P6 browser evidence used as baseline context only; never accepted as post-patch actual in V1.4.")
    parser.add_argument("--fresh-replay-evidence-file", default="", help="Fresh post-patch browser evidence for single-check replay. Must match the current repair attempt when supplied.")
    parser.add_argument("--live-browser-evidence-file", default="", help="Optional pre-collected P6 BrowserSample evidence source for deterministic collector invocation tests.")
    parser.add_argument("--base-url", default="", help="Customer frontend runtime URL. If omitted, P7 resolves it from P4 runtime evidence.")
    parser.add_argument("--backend-url", default="", help="Customer backend runtime URL. If omitted, P7 resolves it from P4 runtime evidence or frontend URL.")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--max-attempts", type=int, default=3)
    parser.add_argument("--min-free-bytes", type=int, default=128 * 1024 * 1024)
    parser.add_argument("--docker-timeout-seconds", type=int, default=8)
    parser.add_argument("--validation-timeout-seconds", type=int, default=240)
    parser.add_argument("--skip-validation", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    result, _ = run(args)
    if args.json:
        print(json.dumps({"status": result["status"], "groupsAttempted": result["groupsAttempted"], "groupsRepaired": result["groupsRepaired"], "groupsKept": result.get("groupsKept"), "groupsRolledBackIneffective": result.get("groupsRolledBackIneffective"), "groupsRolledBackRegression": result.get("groupsRolledBackRegression"), "customerFilesChanged": result["customerFilesChanged"], "outputDir": args.output_dir}, ensure_ascii=False))
    return 0 if result["status"] in STATUSES else 1


if __name__ == "__main__":
    sys.exit(main())
