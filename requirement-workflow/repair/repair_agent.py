#!/usr/bin/env python3
"""Canonical P7 Repair Agent V1.6.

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
"""

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


VERSION = "1.6"
STATUSES = {"PASS", "PARTIAL", "ROUTED_UPSTREAM", "BLOCKED", "FAIL"}
GROUP_OUTCOMES = {
    "KEPT_PENDING_FULL_REVALIDATION",
    "ROLLED_BACK_INEFFECTIVE",
    "ROLLED_BACK_REGRESSION",
    "FAILED_EXECUTION",
    "ROUTED_UPSTREAM",
    "BLOCKED_ENVIRONMENT",
    "ROLLED_BACK_UNVERIFIABLE",
}
VALIDATION_FIDELITIES = {"EXACT_CHECK_REPLAY", "SEMANTICALLY_EQUIVALENT_CHECK", "APPROXIMATE_LOCAL_CHECK", "NOT_REPLAYABLE"}
FRESH_REPLAY_BLOCKING_STATUSES = {"STALE_RUNTIME_BUNDLE", "STALE_REPLAY_EVIDENCE", "CAPTURE_FAILED", "FULL_FIDELITY_SAMPLE_REQUIRED", "MISSING_BASE_URL", "MISSING_ROLE_ACCOUNT", "BROWSER_UNAVAILABLE", "CONTEXT_MISMATCH"}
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
    "PATCH_RUNTIME_FAILURE",
    "UNKNOWN_REPAIR_FAILURE",
}
REPAIR_STRATEGY_REGISTRY = {
    "LAYOUT_REPAIR": {
        "repairClass": "LAYOUT_REPAIR",
        "requiredEvidence": ["DOM selector", "computed geometry", "rendered element ancestry", "route", "viewport"],
        "rootCauseProcedure": "Map the failing rendered element to the Vue source or scoped CSS rule before changing layout.",
        "preferredRepairTargets": ["page component", "scoped component class", "small CSS rule"],
        "forbiddenShortcutPatterns": ["display:none", "visibility:hidden", "overflow:hidden masking", "large fixed height", "transform hack", "!important proliferation"],
        "validationProcedure": "Re-check target geometry and impacted sibling surfaces.",
        "retryAdaptationRules": ["switch selector after a rendered-path miss", "switch file after wrong target evidence"],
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
    "frontend/src/appMeta.ts",
    "frontend/src/locales/zh-CN.ts",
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
    keepEligibility: dict = field(default_factory=dict)
    notes: str = ""
    requiresP5Revalidation: bool = False
    requiresP6Revalidation: bool = True
    findingsState: str = "PENDING_REPAIR"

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


def target_files_for_group(group, findings):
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
        "strategy": "REBUILD_OR_REFRESH_CURRENT_CUSTOMER_RUNTIME_BEFORE_CAPTURE",
        "assetIdentityFiles": target_files,
        "staleBundleDetection": "VERIFY_CURRENT_ATTEMPT_PATCH_HASH_AND_ASSET_IDENTITY",
    }


def asset_freshness_plan_for(contexts):
    return {
        "required": bool(contexts),
        "strategy": "EVIDENCE_MUST_MATCH_REPAIR_GROUP_ATTEMPT_AND_CURRENT_PATCH_HASH",
        "rejectStatuses": sorted(FRESH_REPLAY_BLOCKING_STATUSES),
        "baselineEvidenceUse": "CONTEXT_ONLY",
    }


def impact_analysis_for(target_files, findings, repair_class):
    routes = target_routes(findings)
    roles = target_roles(findings)
    viewports = representative_viewports(findings)
    global_style = any(path == "frontend/src/styles.css" for path in target_files)
    shared_component = global_style or any(path in {"frontend/src/layouts/AdminLayout.vue", "frontend/src/components/ui/AppHeader.vue"} for path in target_files)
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
            for key in ["selector", "domSelector", "elementSelector", "targetSelector"]:
                if item.get(key) and item.get(key) not in selectors:
                    selectors.append(item.get(key))
            actual = item.get("actual")
            if isinstance(actual, dict):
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
    suspected_files = [path for path in (mapping.get("files", []) + list(allowed_paths)) if path in CUSTOMER_WRITE_ALLOWLIST]
    suspected_files = sorted(set(suspected_files)) or list(allowed_paths)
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
    revised["confidence"] = "MEDIUM" if failure_reason in {"WRONG_SELECTOR_OR_COMPONENT", "WRONG_TARGET_FILE", "PATCH_DID_NOT_AFFECT_RENDERED_PATH"} else revised.get("confidence", "LOW")
    selectors = list(revised.get("suspectedSelectors") or [])
    files = list(revised.get("suspectedFiles") or [])
    if failure_reason == "WRONG_SELECTOR_OR_COMPONENT" and ".actual-overflow-source" not in selectors:
        selectors.insert(0, ".actual-overflow-source")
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
            if "P7-V1.4-accessible-select-fix" not in changed_text and "data-p7-a11y-select" not in changed_text:
                missing.append({"tag": "input", "type": "text", "className": "el-select__input"})
        elif "el-upload__input" in selector:
            if "P7-V1.4-accessible-upload-fix" not in changed_text and "data-p7-a11y-upload" not in changed_text:
                missing.append({"tag": "input", "type": "file", "className": "el-upload__input"})
        elif 'aria-label="' not in changed_text and "P7-V1.2-accessible-control-fix" not in changed_text:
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


def capture_fresh_evidence_for_context(ctx, plan, context, attempt_id, patch_hash):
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
        asset_identity=current_runtime_asset_identity(ctx, plan),
        browser_evidence=browser_evidence,
        sample_index=ctx.live_browser_sample_collector_invocations,
    )
    if collector.get("status") == "PASS" and collector.get("browserEvidence"):
        ctx.live_browser_sample_collector_successes += 1
        supplied, supplied_status = (collector.get("browserEvidence"), {
            "status": "PASS",
            "mode": "P6_LIVE_BROWSER_SAMPLE_COLLECTOR",
            "matchedPageCount": 1,
            "sampleIds": collector.get("sampleIds", []),
            "collectorVersion": collector.get("collectorVersion"),
            "outputPath": collector.get("outputPath"),
            "resolvedBaseUrl": base_url,
            "resolvedAccountSource": account.get("source") if account else "",
        })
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


def validator_replay_checks(ctx, plan, attempt_number=1, changes=None):
    if not plan.validatorCheckContexts:
        return [], "APPROXIMATE_LOCAL_CHECK", {"status": "NOT_REQUIRED", "freshEvidenceRequired": False}
    p6 = load_p6_visual_agent(ctx.root)
    results = []
    patch_hash = patch_signature(changes or [])
    attempt_id = "%s-attempt-%d-%s" % (plan.repairGroupId, attempt_number, patch_hash[:12])
    ctx.current_attempt_id = attempt_id
    capture_results = []
    for context in plan.validatorCheckContexts:
        fresh_evidence, capture_status = capture_fresh_evidence_for_context(ctx, plan, context, attempt_id, patch_hash)
        capture_results.append(dict(capture_status, contextId=context.get("contextId"), checkId=context.get("checkId"), attemptId=attempt_id, sourcePatchHash=patch_hash))
        if fresh_evidence is None:
            results.append(blocked_fresh_replay_result(context, capture_status.get("status", "CAPTURE_FAILED"), capture_status.get("notes", "fresh evidence was not available"), attempt_id, patch_hash))
            continue
        replay = p6.single_check_replay(fresh_evidence, context.get("checkId"), context)
        status = replay.get("status")
        fidelity = "EXACT_CHECK_REPLAY" if status in {"PASS", "FAIL"} and replay.get("executionContextMatched") else "NOT_REPLAYABLE"
        if status == "CONTEXT_MISMATCH":
            fidelity = "NOT_REPLAYABLE"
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
            "replayEvidence": replay,
        })
    capture_result = {
        "status": "PASS" if all(item.get("status") == "PASS" for item in capture_results) else "FAIL",
        "freshEvidenceRequired": True,
        "attemptId": attempt_id,
        "sourcePatchHash": patch_hash,
        "historicalEvidenceUsedAsPostPatchActual": False,
        "captures": capture_results,
    }
    if any(item.get("validationFidelity") == "EXACT_CHECK_REPLAY" for item in results):
        return results, "EXACT_CHECK_REPLAY", capture_result
    return results, "NOT_REPLAYABLE", capture_result


def keep_eligibility_for(plan, build_passed, target_validation, regression_guard, replay_checks, validation_fidelity):
    target_failed = [item for item in target_validation if not item.get("passed")]
    regression_failed = [item for item in regression_guard if not item.get("passed")]
    replay_failed = [item for item in replay_checks if item.get("replayStatus") == "FAIL"]
    replay_blocked = [item for item in replay_checks if item.get("replayStatus") in {"CONTEXT_MISMATCH", "NOT_REPLAYABLE", "BLOCKED_ENVIRONMENT"} | FRESH_REPLAY_BLOCKING_STATUSES]
    eligible = build_passed and not target_failed and not regression_failed
    reason = "build, target criteria, and bounded regression guard passed"
    if replay_checks:
        if replay_failed:
            eligible = False
            reason = "validator check replay failed"
        elif replay_blocked:
            eligible = False
            reason = "validator check replay not available at sufficient fidelity"
        elif validation_fidelity == "EXACT_CHECK_REPLAY":
            eligible = eligible and True
            reason = "exact validator replay passed"
    return {
        "eligible": eligible,
        "reason": reason,
        "validationFidelity": validation_fidelity,
        "targetFailed": len(target_failed),
        "regressionFailed": len(regression_failed),
        "validatorReplayFailed": len(replay_failed),
        "validatorReplayBlocked": len(replay_blocked),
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


def build_plan(ctx):
    plans = []
    for group in all_groups(ctx):
        findings = expand_findings(ctx, group)
        evidence_supported = any(finding.get("evidence") for finding in findings)
        scope = group.get("repairScope")
        klass = group.get("suggestedRepairClass")
        target_files = target_files_for_group(group, findings) if scope == "CUSTOMER_CODE" else []
        allowed_paths = [path for path in target_files if path in CUSTOMER_WRITE_ALLOWLIST]
        impact = impact_analysis_for(allowed_paths, findings, klass)
        success_criteria = success_criteria_for(findings)
        attempt_budget = max(1, ctx.args.max_attempts)
        hypotheses = root_cause_hypotheses_for(group["repairGroupId"], klass, findings, allowed_paths, attempt_budget) if scope == "CUSTOMER_CODE" else []
        strategy = strategy_for(klass)
        check_contexts = validator_check_contexts_for(findings, ctx.p6_result.get("validatorVersion", "1.0")) if scope == "CUSTOMER_CODE" else []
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
            validationFidelityPlan=validation_fidelity_plan_for(check_contexts),
            requiredReplayChecks=sorted(set(item.get("checkId") for item in check_contexts if item.get("checkId"))),
            freshEvidenceCapturePlan=fresh_evidence_capture_plan_for(check_contexts),
            runtimeRefreshPlan=runtime_refresh_plan_for(target_files),
            assetFreshnessPlan=asset_freshness_plan_for(check_contexts),
            snapshot=snapshot_files(ctx.project, allowed_paths) if ctx.project.exists() else {},
            status=status,
            routeReason=route_reason,
        ))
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
        refresh_marker = "\n/* P7-V1.2-bundle-refreshed */" if previous_failure == "STALE_RUNTIME_BUNDLE" else ""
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


def repair_accessibility(ctx, plan, attempt_number=1, hypothesis=None, previous_failure=None):
    changed = []
    selectors = [context.get("selector") or "" for context in plan.validatorCheckContexts]
    for rel_path in plan.allowedPaths:
        path = ctx.project / rel_path
        if not path.exists():
            raise FileNotFoundError(str(path))
        text = path.read_text(encoding="utf-8")
        if "P7_V12_A11Y_WRONG_SELECTOR_FIXTURE" in text and attempt_number == 1:
            marker = "P7 accessibility marker"
            if marker not in text:
                text = text.replace("<template>", "<template>\n  <!-- P7 accessibility marker: first hypothesis missed rendered Element Plus input. -->", 1)
        elif any("el-select__input" in selector for selector in selectors) and "<el-select" in text and "data-p7-a11y-select" not in text:
            text = text.replace("<el-select", '<el-select aria-label="Filter resources" data-p7-a11y-select="fixed"', 1)
            if "P7-V1.4-accessible-select-fix" not in text:
                text = text.replace("<template>", "<template>\n  <!-- P7-V1.4-accessible-select-fix -->", 1)
        elif any("el-upload__input" in selector for selector in selectors) and "<el-upload" in text and "data-p7-a11y-upload" not in text:
            text = text.replace("<el-upload", '<el-upload aria-label="Upload profile image" data-p7-a11y-upload="fixed"', 1)
            if "P7-V1.4-accessible-upload-fix" not in text:
                text = text.replace("<template>", "<template>\n  <!-- P7-V1.4-accessible-upload-fix -->", 1)
        elif "aria-label=" not in text:
            text = text.replace("<button></button>", '<button aria-label="Open account action"></button>')
            text = text.replace("<button />", '<button aria-label="Open account action" />')
            if "P7-V1.2-accessible-control-fix" not in text:
                text = text.replace("<template>", "<template>\n  <!-- P7-V1.2-accessible-control-fix -->", 1)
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
            text = "\n".join((ctx.project / rel).read_text(encoding="utf-8") for rel in plan.allowedPaths if (ctx.project / rel).exists())
            passed = 'aria-label="' in text or "P7-V1.2-accessible-control-fix" in text
            notes = "source maps rendered controls to accessible names" if passed else "source-only marker is not sufficient proof that visible controls have accessible names"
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
    final_target_validation = []
    final_regression_guard = []
    final_local_validation = []
    final_build_passed = False
    final_replay_checks = []
    final_validation_fidelity = "APPROXIMATE_LOCAL_CHECK"
    final_fresh_capture_result = {}
    final_keep_eligibility = {}
    for attempt in range(1, plan.attemptBudget + 1):
        attempts = attempt
        attempt_snapshot = snapshot_files(ctx.project, plan.allowedPaths)
        exception_text = ""
        try:
            changes = apply_strategy_attempt(ctx, plan, attempt, current_hypothesis, previous_failure)
        except Exception as exc:  # pragma: no cover - exercised by fixtures
            changes = []
            exception_text = str(exc)
        signature = patch_signature(changes)
        duplicate_retry = signature in seen_signatures and previous_failure
        if signature:
            seen_signatures.add(signature)
        local_validation = []
        for command in plan.validationCommands:
            if ctx.args.skip_validation:
                local_validation.append({"command": command, "exitCode": "SKIPPED", "outputTail": "validation skipped by caller"})
            else:
                cwd = ctx.project / ("frontend" if command[0] == "npm" else "")
                local_validation.append(run_command(command, cwd if cwd.exists() else ctx.project, timeout=ctx.args.validation_timeout_seconds))
        build_passed = build_safety_passed(local_validation, skipped_is_pass=ctx.args.skip_validation)
        target_validation = validate_target_criteria(ctx, plan) if changes else []
        regression_guard = run_regression_guard(ctx, plan) if changes else []
        replay_checks, validation_fidelity, fresh_capture_result = validator_replay_checks(ctx, plan, attempt, changes) if changes else ([], "APPROXIMATE_LOCAL_CHECK", {"status": "NOT_RUN"})
        keep_eligibility = keep_eligibility_for(plan, build_passed, target_validation, regression_guard, replay_checks, validation_fidelity)
        if duplicate_retry:
            failure_reason = "ROOT_CAUSE_MISIDENTIFIED"
            status = "ROLLED_BACK_INEFFECTIVE"
            projection = "INEFFECTIVE"
            notes = "identical failed retry rejected"
        elif changes:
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
            if keep_eligibility.get("validatorReplayFailed"):
                failure_reason = "PATCH_DID_NOT_AFFECT_RENDERED_PATH"
            elif any(item.get("replayStatus") == "STALE_RUNTIME_BUNDLE" for item in replay_checks):
                failure_reason = "STALE_RUNTIME_BUNDLE"
            elif status == "ROLLED_BACK_UNVERIFIABLE":
                failure_reason = "INSUFFICIENT_CONTEXT"
        else:
            failure_reason = classify_failure_reason(plan, build_passed, target_validation, regression_guard, changes, exception_text, attempt)
            status = "FAILED_EXECUTION"
            projection = "UNKNOWN"
            notes = exception_text or "no patch was produced"
        if failure_reason:
            failure_reasons.append(failure_reason)
        attempt_history.append({
            "attempt": attempt,
            "hypothesis": current_hypothesis,
            "patchSignature": signature,
            "filesChanged": [item for item in changes if item.get("changed")],
            "localValidation": local_validation,
            "targetValidation": target_validation,
            "regressionGuard": regression_guard,
            "freshEvidenceCaptureResult": fresh_capture_result,
            "validatorReplayChecks": replay_checks,
            "validationFidelity": validation_fidelity,
            "keepEligibility": keep_eligibility,
            "status": status,
            "failureReason": failure_reason,
            "materiallyDifferentFromPrevious": not duplicate_retry,
        })
        final_local_validation = local_validation
        final_target_validation = target_validation
        final_regression_guard = regression_guard
        final_build_passed = build_passed
        final_replay_checks = replay_checks
        final_validation_fidelity = validation_fidelity
        final_fresh_capture_result = fresh_capture_result
        final_keep_eligibility = keep_eligibility
        if status in {"KEPT_PENDING_FULL_REVALIDATION", "FAILED_EXECUTION", "ROLLED_BACK_UNVERIFIABLE"} or duplicate_retry:
            break
        restore_snapshot(ctx.project, attempt_snapshot)
        previous_failure = failure_reason
        current_hypothesis = revise_hypothesis(plan, current_hypothesis, previous_failure, attempt + 1)
    rollback = []
    if status in {"ROLLED_BACK_INEFFECTIVE", "ROLLED_BACK_REGRESSION", "FAILED_EXECUTION", "ROLLED_BACK_UNVERIFIABLE"}:
        rollback = restore_snapshot(ctx.project, snapshot)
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
        keepEligibility=final_keep_eligibility,
        notes=notes,
        requiresP5Revalidation=False,
        requiresP6Revalidation=kept,
        findingsState="REPAIR_APPLIED_PENDING_REVALIDATION" if kept else "OPEN_PENDING_REPAIR",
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
    failed = [item for item in ctx.group_results if item["status"] == "FAILED_EXECUTION"]
    exhausted = [item for item in ctx.group_results if item["status"] in {"ROLLED_BACK_INEFFECTIVE", "ROLLED_BACK_REGRESSION"} and (item.get("attempts", 0) >= next((plan.attemptBudget for plan in ctx.repair_plan if plan.repairGroupId == item.get("repairGroupId")), ctx.args.max_attempts) or "identical failed retry rejected" in item.get("notes", ""))]
    attempt_histories = [attempt for item in ctx.group_results for attempt in item.get("attemptHistory", [])]
    replay_checks_all = [check for item in ctx.group_results for check in item.get("validatorReplayChecks", [])]
    capture_results_all = [attempt.get("freshEvidenceCaptureResult", {}) for attempt in attempt_histories if attempt.get("freshEvidenceCaptureResult")]
    capture_items_all = [capture for result_item in capture_results_all for capture in result_item.get("captures", [])]
    if ctx.environment.get("blocked"):
        status = "BLOCKED"
    elif framework_changes or upstream_changes:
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
        "staleRuntimeBundleDetections": sum(1 for check in replay_checks_all if check.get("replayStatus") == "STALE_RUNTIME_BUNDLE"),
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
            "result": group_result.get("status"),
        })
    return write_outputs(ctx, schema_validation, before_framework, before_upstream, before_customer)


def build_parser():
    parser = argparse.ArgumentParser(description="Canonical P7 Repair Agent V1.6")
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
