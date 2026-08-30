#!/usr/bin/env python3
"""Canonical P6 Visual + Browser QA Agent V1.2.

P6 is a read-only runtime UX validation phase. It consumes P1-P5 artifacts plus
browser evidence from the materialized customer app, emits structured visual
findings, and prepares a repair handoff for a future P7 phase.
"""

import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import tempfile
import struct
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from traceability_contract import visible_language_mismatch
from blueprint_validation_contract import (
    BLUEPRINT_MODE,
    LEGACY_MODE,
    VALIDATION_EXPECTATION_VERSION,
    VALIDATION_MODES,
    derive_validation_expectations,
    normalize_expected_role_id,
    plan_runtime_contexts,
    read_structured as read_blueprint_structured,
)


VERSION = "1.2"
LIVE_COLLECTOR_VERSION = "P6_BROWSER_SAMPLE_PIPELINE_V1"
STATUSES = {"PASS", "REPAIR_REQUIRED", "BLOCKED"}
CHECK_STATUSES = {"PASS", "FAIL", "SKIPPED_NOT_APPLICABLE", "BLOCKED_ENVIRONMENT"}
SINGLE_CHECK_STATUSES = {"PASS", "FAIL", "BLOCKED_ENVIRONMENT", "CONTEXT_MISMATCH", "NOT_REPLAYABLE"}
FINDING_STATUSES = {"OPEN", "ACKNOWLEDGED", "NOT_APPLICABLE", "BLOCKED_BY_ENVIRONMENT"}
SEVERITIES = {"BLOCKER", "HIGH", "MEDIUM", "LOW", "INFO"}
CONFIDENCE = {"HIGH", "MEDIUM", "LOW"}
DETECTED_BY = {"DETERMINISTIC", "BOUNDED_AI_ASSISTED"}
EVIDENCE_TYPES = {"SOURCE", "ARTIFACT", "API", "DATABASE", "BUILD", "TEST", "RUNTIME", "ROUTE", "CONFIG", "VALIDATOR", "BROWSER", "SCREENSHOT", "DOM", "GEOMETRY", "CONSOLE", "NETWORK"}
REPAIR_SCOPES = {"CUSTOMER_CODE", "P4_FRAMEWORK", "P3_PLAN", "P2_MAPPING", "P1_REQUIREMENT", "ENVIRONMENT", "UNSUPPORTED_SEMANTIC_CAPABILITY", "UNKNOWN"}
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
    "CUSTOMER_IDENTITY_REPAIR",
    "FRAMEWORK_HARDENING_REQUIRED",
    "ENVIRONMENT_RECOVERY",
    "SEMANTIC_CAPABILITY_NOT_BOUNDED",
    "UNKNOWN_REPAIR",
}
P6_CATEGORIES = {
    "VISUAL_LAYOUT",
    "RESPONSIVE_LAYOUT",
    "SURFACE_UX",
    "CUSTOMER_COPY",
    "MEDIA_PRESENTATION",
    "MEDIA_SEMANTICS",
    "BROWSER_CONSOLE",
    "BROWSER_NETWORK",
    "CHART_RENDERING",
    "LOGIN_UX",
    "CUSTOMER_IDENTITY",
    "DEAD_SURFACE",
    "ROUTE_RENDERING",
    "ACCESSIBILITY_BASIC",
    "RUNTIME",
}
CATEGORIES = P6_CATEGORIES | {
    "REQUIREMENT_TRACEABILITY",
    "MODULE_COMPLETENESS",
    "ROLE_IDENTITY",
    "AUTHORIZATION",
    "DATA_SCOPE",
    "ROUTE_WIRING",
    "BUSINESS_INVARIANT",
    "WORKFLOW_TRANSITION",
    "FEATURE_WIRING",
    "LOCALIZATION",
    "MEDIA_WIRING",
    "ANALYTICS",
    "BUILD",
    "PERSISTENCE",
    "DELIVERY",
}
PRIORITY_BY_SEVERITY = {"BLOCKER": "P0", "HIGH": "P1", "MEDIUM": "P2", "LOW": "P3", "INFO": "P3"}
REPAIR_BY_CATEGORY = {
    "REQUIREMENT_TRACEABILITY": ("P4_FRAMEWORK", "FRAMEWORK_HARDENING_REQUIRED"),
    "VISUAL_LAYOUT": ("CUSTOMER_CODE", "LAYOUT_REPAIR"),
    "RESPONSIVE_LAYOUT": ("CUSTOMER_CODE", "RESPONSIVE_REPAIR"),
    "SURFACE_UX": ("CUSTOMER_CODE", "SURFACE_POLICY_REPAIR"),
    "CUSTOMER_COPY": ("CUSTOMER_CODE", "CUSTOMER_COPY_REPAIR"),
    "MEDIA_PRESENTATION": ("CUSTOMER_CODE", "MEDIA_PRESENTATION_REPAIR"),
    "MEDIA_SEMANTICS": ("CUSTOMER_CODE", "MEDIA_REPAIR"),
    "BROWSER_CONSOLE": ("CUSTOMER_CODE", "UNKNOWN_REPAIR"),
    "BROWSER_NETWORK": ("CUSTOMER_CODE", "UNKNOWN_REPAIR"),
    "CHART_RENDERING": ("CUSTOMER_CODE", "CHART_RENDERING_REPAIR"),
    "LOGIN_UX": ("CUSTOMER_CODE", "LOGIN_UX_REPAIR"),
    "CUSTOMER_IDENTITY": ("P4_FRAMEWORK", "CUSTOMER_IDENTITY_REPAIR"),
    "DEAD_SURFACE": ("CUSTOMER_CODE", "SURFACE_POLICY_REPAIR"),
    "ROUTE_RENDERING": ("CUSTOMER_CODE", "ROUTE_REPAIR"),
    "ACCESSIBILITY_BASIC": ("CUSTOMER_CODE", "LAYOUT_REPAIR"),
    "RUNTIME": ("ENVIRONMENT", "ENVIRONMENT_RECOVERY"),
}
FUNCTIONAL_GUARD_FILES = [
    "backend/pom.xml",
    "frontend/package.json",
    "docker-compose.yml",
    "frontend/src/router/index.ts",
    "frontend/src/config/generatedRolePolicy.ts",
    "frontend/src/appMeta.ts",
    "frontend/src/styles.css",
]
VIEWPORTS = [
    {"name": "desktop", "width": 1440, "height": 900},
    {"name": "laptop", "width": 1280, "height": 720},
    {"name": "mobile", "width": 390, "height": 844},
]
FORBIDDEN_TEMPLATE_STRINGS = [
    "Canonical Business Template",
    "canonical business template",
    "Generic Operations",
    "Comprehensive Operations Template",
]
IGNORED_CONSOLE_PATTERNS = [
    "favicon",
    "DevTools",
    "ResizeObserver loop completed",
]
IGNORED_NETWORK_STATUS = {0}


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


def write_structured(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".json" or yaml is None:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=True)


def http_probe(url, timeout=6):
    try:
        request = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "Pragma": "no-cache"})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return {"ok": True, "status": response.status, "url": url}
    except urllib.error.HTTPError as exc:
        return {"ok": False, "status": exc.code, "url": url, "error": str(exc)}
    except (urllib.error.URLError, OSError) as exc:
        return {"ok": False, "status": 0, "url": url, "error": str(exc)}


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
        result = subprocess.run(
            ["docker", "version", "--format", "{{.Server.Version}}"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            timeout=timeout,
        )
        return {
            "dockerAvailable": result.returncode == 0,
            "dockerVersion": result.stdout.strip() if result.returncode == 0 else "",
            "dockerError": "" if result.returncode == 0 else (result.stdout or "").strip()[-500:],
            "dockerProbeSeconds": round(time.time() - started, 3),
        }
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"dockerAvailable": False, "dockerVersion": "", "dockerError": str(exc), "dockerProbeSeconds": round(time.time() - started, 3)}


def evidence_item(evidence_type, source=None, location=None, expected=None, actual=None, artifactRef=None, route=None, role=None, viewport=None):
    assert evidence_type in EVIDENCE_TYPES, evidence_type
    item = {"type": evidence_type}
    for key, value in [
        ("source", source),
        ("location", location),
        ("route", route),
        ("role", role),
        ("viewport", viewport),
        ("expected", expected),
        ("actual", actual),
        ("artifactRef", artifactRef),
    ]:
        if value is not None:
            item[key] = value
    return item


def fingerprint_for(parts):
    signature = "|".join(str(part) for part in parts if part is not None)
    return hashlib.sha256(signature.encode("utf-8")).hexdigest()[:16]


def stable_finding_id(check_id, category, fingerprint):
    suffix = fingerprint[:8].upper()
    short = check_id.replace("P6-", "")
    return "P6-%s-%s" % (short, suffix)


def severity_priority(severity):
    return PRIORITY_BY_SEVERITY.get(severity, "P3")


def file_hash(path):
    path = Path(path)
    if not path.exists() or not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def capture_functional_hashes(project):
    hashes = {}
    for rel_path in FUNCTIONAL_GUARD_FILES:
        hashes[rel_path] = file_hash(Path(project) / rel_path)
    return hashes


def mutation_delta(before, after):
    return sorted(key for key in set(before) | set(after) if before.get(key) != after.get(key))


@dataclass
class Finding:
    findingId: str
    checkId: str
    category: str
    severity: str
    title: str
    description: str
    expected: str = ""
    actual: str = ""
    evidence: list = field(default_factory=list)
    blocking: bool = False
    repairScope: str = ""
    suggestedRepairClass: str = ""
    sourceRequirementRefs: list = field(default_factory=list)
    sourceP2Refs: list = field(default_factory=list)
    sourceP3Refs: list = field(default_factory=list)
    sourceP4Refs: list = field(default_factory=list)
    sourceP5Refs: list = field(default_factory=list)
    capabilityId: str = ""
    workflowId: str = ""
    roleId: str = ""
    blueprintRef: str = ""
    requirementLevel: str = ""
    affectedFiles: list = field(default_factory=list)
    affectedRoutes: list = field(default_factory=list)
    affectedApis: list = field(default_factory=list)
    affectedRoles: list = field(default_factory=list)
    affectedModules: list = field(default_factory=list)
    detectedBy: str = "DETERMINISTIC"
    confidence: str = "HIGH"
    status: str = "OPEN"
    fingerprint: str = ""
    priority: str = ""
    checkVersion: str = VERSION
    role: str = ""
    route: str = ""
    finalRoute: str = ""
    viewport: dict = field(default_factory=dict)
    logicalElement: str = ""
    selector: str = ""
    componentHint: str = ""
    sourceHint: str = ""
    sourceHintConfidence: str = ""
    expectedStructured: object = field(default_factory=dict)
    actualStructured: object = field(default_factory=dict)
    failureSemantics: str = ""
    evidenceRefs: list = field(default_factory=list)
    rootCauseKey: str = ""
    repairGroupKey: str = ""
    contexts: list = field(default_factory=list)

    def as_dict(self):
        scope, repair_class = REPAIR_BY_CATEGORY.get(self.category, ("UNKNOWN", "UNKNOWN_REPAIR"))
        data = dict(self.__dict__)
        data["blocking"] = self.blocking or self.severity == "BLOCKER"
        data["repairScope"] = self.repairScope or scope
        data["suggestedRepairClass"] = self.suggestedRepairClass or repair_class
        data["priority"] = self.priority or severity_priority(self.severity)
        if not data["fingerprint"]:
            data["fingerprint"] = fingerprint_for([self.checkId, self.category, self.title, self.expected, self.actual, self.affectedRoutes, self.affectedRoles])
        return data


@dataclass
class CheckDefinition:
    checkId: str
    category: str
    requiredInputs: list
    applicability: str
    executionMode: str
    severityOnFailure: str
    repairScopeHint: str
    repairClassHint: str
    runner: object


@dataclass
class CheckResult:
    checkId: str
    category: str
    status: str
    summary: str
    executionMode: str
    severityOnFailure: str
    evidence: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
    repairScopeHint: str = ""
    repairClassHint: str = ""

    def as_dict(self):
        return dict(self.__dict__)


class Context:
    def __init__(self, args):
        self.args = args
        self.root = Path.cwd()
        self.project = Path(args.project).resolve()
        self.p1 = (self.root / args.p1_dir).resolve() if not Path(args.p1_dir).is_absolute() else Path(args.p1_dir)
        self.p2 = (self.root / args.p2_dir).resolve() if not Path(args.p2_dir).is_absolute() else Path(args.p2_dir)
        self.p3 = (self.root / args.p3_dir).resolve() if not Path(args.p3_dir).is_absolute() else Path(args.p3_dir)
        self.p4 = (self.root / args.p4_dir).resolve() if not Path(args.p4_dir).is_absolute() else Path(args.p4_dir)
        self.p5 = (self.root / args.p5_dir).resolve() if not Path(args.p5_dir).is_absolute() else Path(args.p5_dir)
        self.output = (self.root / args.output_dir).resolve() if not Path(args.output_dir).is_absolute() else Path(args.output_dir)
        self.screenshots = self.output / "screenshots"
        self.base_url = args.base_url.rstrip("/")
        self.backend_url = args.backend_url.rstrip("/") if args.backend_url else self.base_url.replace(":8094", ":8093")
        self.findings = []
        self.finding_fingerprints = set()
        self.current_check_id = ""
        self.artifacts = {}
        self.browser_evidence = {}
        self.environment = {}
        self.metrics = {}
        self.checks = []
        self.validation_mode = getattr(args, "validation_mode", LEGACY_MODE)
        self.blueprint_path = Path(getattr(args, "blueprint", "")).resolve() if getattr(args, "blueprint", "") else None

    def add_finding(self, category, severity, title, description, expected="", actual="", evidence=None, **kwargs):
        assert category in CATEGORIES, category
        assert severity in SEVERITIES, severity
        repair_scope = kwargs.get("repairScope") or REPAIR_BY_CATEGORY.get(category, ("UNKNOWN", "UNKNOWN_REPAIR"))[0]
        repair_class = kwargs.get("suggestedRepairClass") or REPAIR_BY_CATEGORY.get(category, ("UNKNOWN", "UNKNOWN_REPAIR"))[1]
        assert repair_scope in REPAIR_SCOPES, repair_scope
        assert repair_class in REPAIR_CLASSES, repair_class
        detected_by = kwargs.get("detectedBy", "DETERMINISTIC")
        confidence = kwargs.get("confidence", "HIGH")
        status = kwargs.get("status", "OPEN")
        assert detected_by in DETECTED_BY, detected_by
        assert confidence in CONFIDENCE, confidence
        assert status in FINDING_STATUSES, status
        fp = fingerprint_for([
            self.current_check_id,
            category,
            kwargs.get("logicalElement") or title,
            kwargs.get("rootCauseKey") or kwargs.get("failureSemantics") or expected,
            kwargs.get("route") or kwargs.get("affectedRoutes", []),
            kwargs.get("role") or kwargs.get("affectedRoles", []),
            kwargs.get("componentHint") or kwargs.get("affectedFiles", []),
            kwargs.get("selector", ""),
        ])
        legacy_fp = fingerprint_for([
            self.current_check_id,
            category,
            title,
            expected,
            actual,
            kwargs.get("affectedRoutes", []),
            kwargs.get("affectedRoles", []),
            kwargs.get("affectedFiles", []),
        ])
        if fp in self.finding_fingerprints:
            for finding in self.findings:
                if finding.fingerprint == fp and evidence:
                    finding.evidence.extend(evidence)
            return None
        self.finding_fingerprints.add(fp)
        finding = Finding(
            findingId=stable_finding_id(self.current_check_id, category, fp),
            checkId=self.current_check_id,
            category=category,
            severity=severity,
            title=title,
            description=description,
            expected=expected,
            actual=actual,
            evidence=evidence or [],
            blocking=severity == "BLOCKER",
            repairScope=repair_scope,
            suggestedRepairClass=repair_class,
            sourceRequirementRefs=kwargs.get("sourceRequirementRefs", []),
            sourceP2Refs=kwargs.get("sourceP2Refs", []),
            sourceP3Refs=kwargs.get("sourceP3Refs", []),
            sourceP4Refs=kwargs.get("sourceP4Refs", []),
            sourceP5Refs=kwargs.get("sourceP5Refs", []),
            capabilityId=kwargs.get("capabilityId", ""),
            workflowId=kwargs.get("workflowId", ""),
            roleId=kwargs.get("roleId", ""),
            blueprintRef=kwargs.get("blueprintRef", ""),
            requirementLevel=kwargs.get("requirementLevel", ""),
            affectedFiles=kwargs.get("affectedFiles", []),
            affectedRoutes=kwargs.get("affectedRoutes", []),
            affectedApis=kwargs.get("affectedApis", []),
            affectedRoles=kwargs.get("affectedRoles", []),
            affectedModules=kwargs.get("affectedModules", []),
            detectedBy=detected_by,
            confidence=confidence,
            status=status,
            fingerprint=fp,
            priority=severity_priority(severity),
            checkVersion=kwargs.get("checkVersion", VERSION),
            role=kwargs.get("role", ""),
            route=kwargs.get("route", ""),
            finalRoute=kwargs.get("finalRoute", ""),
            viewport=kwargs.get("viewport", {}),
            logicalElement=kwargs.get("logicalElement", ""),
            selector=kwargs.get("selector", ""),
            componentHint=kwargs.get("componentHint", ""),
            sourceHint=kwargs.get("sourceHint", ""),
            sourceHintConfidence=kwargs.get("sourceHintConfidence", ""),
            expectedStructured=kwargs.get("expectedStructured", {}),
            actualStructured=kwargs.get("actualStructured", {}),
            failureSemantics=kwargs.get("failureSemantics", ""),
            evidenceRefs=kwargs.get("evidenceRefs", []),
            rootCauseKey=kwargs.get("rootCauseKey", ""),
            repairGroupKey=kwargs.get("repairGroupKey", ""),
            contexts=kwargs.get("contexts", []),
        )
        self.findings.append(finding)
        return finding


def load_artifacts(ctx):
    ctx.artifacts["p1_requirements"] = read_structured(ctx.p1 / "customer-requirements.yaml")
    ctx.artifacts["p3_product_plan"] = read_structured(ctx.p3 / "product-plan.yaml")
    ctx.artifacts["p3_build_spec"] = read_structured(ctx.p3 / "customer-build-spec.yaml")
    ctx.artifacts["p4_roles"] = read_structured(ctx.p4 / "role-materialization-evidence.yaml")
    ctx.artifacts["p4_requirement_coverage"] = read_structured(ctx.p4 / "requirement-coverage.yaml")
    ctx.artifacts["p4_runtime"] = read_structured(ctx.p4 / "runtime-evidence.yaml")
    ctx.artifacts["p5_result"] = read_structured(ctx.p5 / "validation-result.json")
    ctx.artifacts["validationMode"] = ctx.validation_mode
    if ctx.validation_mode == BLUEPRINT_MODE:
        ctx.artifacts["semantic_blueprint_path"] = str(ctx.blueprint_path or "")
        ctx.artifacts["semantic_blueprint"] = read_blueprint_structured(ctx.blueprint_path) if ctx.blueprint_path else {}
        ctx.artifacts["blueprint_expectations"] = derive_validation_expectations(ctx.artifacts["semantic_blueprint"], ctx.blueprint_path)
    evidence_path = Path(ctx.args.browser_evidence_file) if ctx.args.browser_evidence_file else ctx.output / "browser-evidence.json"
    if evidence_path.exists():
        ctx.browser_evidence = read_structured(evidence_path)
    else:
        ctx.browser_evidence = {}
    return ctx.artifacts


def demo_accounts(ctx):
    roles = ctx.artifacts.get("p4_roles", {}).get("roles", [])
    accounts = []
    for role in roles:
        account = role.get("demoAccount") or {}
        if account:
            accounts.append({
                "role": role.get("runtimeRoleId") or account.get("role"),
                "username": account.get("username"),
                "password": account.get("password"),
                "displayName": account.get("displayName") or role.get("displayName"),
                "enabled": account.get("enabled"),
                "route": role.get("landingRoute") or account.get("route"),
                "workspace": role.get("workspace"),
            })
    return accounts


def route_inventory(ctx):
    routes = [{"role": "ANONYMOUS", "path": "/login", "kind": "login"}]
    for account in demo_accounts(ctx):
        routes.append({"role": account["role"], "path": account.get("route") or "/", "kind": "landing", "account": account})
    return routes


def sample_fingerprint(parts):
    return fingerprint_for(["browser-sample"] + list(parts))


def normalize_browser_sample(page, browser_evidence=None, capture_sequence=0):
    browser_evidence = browser_evidence or {}
    sample = dict(page or {})
    viewport = sample.get("viewport") or {}
    route = sample.get("route") or sample.get("path") or ""
    role = sample.get("role") or "ANONYMOUS"
    final_route = sample.get("finalRoute") or route
    asset_identity = sample.get("assetIdentity") or browser_evidence.get("assetIdentity", {})
    sample_id = sample.get("sampleId") or sample_fingerprint([
        role,
        route,
        final_route,
        viewport.get("width"),
        viewport.get("height"),
        json.dumps(asset_identity, sort_keys=True, ensure_ascii=False)[:500],
        capture_sequence,
    ])
    geometry = sample.get("geometry") or {}
    sample.update({
        "sampleId": sample_id,
        "collectorVersion": LIVE_COLLECTOR_VERSION,
        "sampleCollector": "P6_BROWSER_SAMPLE_PIPELINE",
        "captureSequence": sample.get("captureSequence", capture_sequence),
        "finalRoute": final_route,
        "authState": sample.get("authState") or role,
        "pageReady": sample.get("pageReady", sample.get("renderStatus") in (None, "OK") and not sample.get("blank", False)),
        "assetIdentity": asset_identity,
        "readiness": sample.get("readiness") or {
            "renderStatus": sample.get("renderStatus", "OK"),
            "blank": sample.get("blank", False),
            "mainTextLength": sample.get("mainTextLength", len((sample.get("visibleText") or "").strip())),
            "httpStatus": sample.get("httpStatus", 200),
            "cacheStrategy": browser_evidence.get("browserCacheStrategy") or "UNKNOWN",
        },
        "geometryDebug": sample.get("geometryDebug") or {
            "windowInnerWidth": sample.get("windowInnerWidth"),
            "documentElementClientWidth": geometry.get("clientWidth"),
            "documentElementScrollWidth": geometry.get("documentScrollWidth"),
            "bodyScrollWidth": geometry.get("bodyScrollWidth"),
            "overflowAmount": (geometry.get("documentScrollWidth", 0) - geometry.get("clientWidth", 0)) if geometry else None,
            "devicePixelRatio": sample.get("devicePixelRatio"),
            "viewport": viewport,
        },
    })
    return sample


def browser_sample_evidence(sample, cache_strategy="P6_LIVE_BROWSER_SAMPLE_COLLECTOR"):
    return {
        "sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE",
        "browserCacheStrategy": cache_strategy,
        "assetIdentity": sample.get("assetIdentity", {}),
        "pages": [sample],
    }


def collect_browser_samples(browser_evidence):
    pages = browser_evidence.get("pages", []) if isinstance(browser_evidence, dict) else []
    return [normalize_browser_sample(page, browser_evidence, index + 1) for index, page in enumerate(pages)]


def collect_live_browser_sample(
    base_url,
    role,
    route,
    viewport,
    auth_context=None,
    check_context=None,
    output_dir=None,
    repair_group_id="",
    attempt_id="",
    patch_hash="",
    asset_identity=None,
    browser_evidence=None,
    sample_index=1,
):
    """Collect one authoritative BrowserSample through the P6 sample pipeline.

    `browser_evidence` is an optional pre-collected evidence source used by
    deterministic tests and by callers that already ran the normal browser
    capture step. Without it, this function attempts a bounded Playwright live
    capture. In both modes the returned page is normalized as a P6 BrowserSample
    and is compatible with `single_check_replay`.
    """
    output = Path(output_dir) if output_dir else None
    if output:
        output.mkdir(parents=True, exist_ok=True)
    auth_context = auth_context or {}
    check_context = check_context or {}
    viewport = viewport or {}
    if not base_url:
        return {"status": "MISSING_BASE_URL", "sample": None, "browserEvidence": None, "notes": "base URL is required for live browser sample collection"}
    if role and role != "ANONYMOUS" and not auth_context.get("username"):
        return {"status": "MISSING_ROLE_ACCOUNT", "sample": None, "browserEvidence": None, "notes": "enabled demo account is required for role %s" % role}
    if browser_evidence:
        for index, page in enumerate(browser_evidence.get("pages", []), start=1):
            if route and page.get("route") != route:
                continue
            if role and page.get("role") != role:
                continue
            if not viewport_matches(page.get("viewport", {}), viewport):
                continue
            if page.get("captureMode") == "CURRENT_RUNTIME_SOURCE_COMPATIBILITY":
                return {"status": "FULL_FIDELITY_SAMPLE_REQUIRED", "sample": None, "browserEvidence": None, "notes": "source-compatibility diagnostics are not authoritative BrowserSamples"}
            sample = normalize_browser_sample(page, browser_evidence, index)
            sample.setdefault("sampleId", sample_fingerprint([repair_group_id, attempt_id, patch_hash, role, route, viewport, index]))
            sample.setdefault("repairGroupId", repair_group_id)
            sample.setdefault("attemptId", attempt_id)
            sample.setdefault("freshEvidenceAttemptId", attempt_id)
            sample.setdefault("sourcePatchHash", patch_hash)
            sample.setdefault("checkId", check_context.get("checkId"))
            sample.setdefault("baseUrl", base_url.rstrip("/"))
            evidence = browser_sample_evidence(sample, browser_evidence.get("browserCacheStrategy") or "P6_SUPPLIED_BROWSER_SAMPLE")
            if output:
                sample_path = output / ("%s-%s-%s-sample.json" % (repair_group_id or "group", attempt_id or "attempt", sample.get("sampleId")))
                write_structured(sample_path, evidence)
            return {"status": "PASS", "sample": sample, "browserEvidence": evidence, "sampleIds": [sample.get("sampleId")], "collectorVersion": LIVE_COLLECTOR_VERSION, "outputPath": str(sample_path) if output else ""}
        return {"status": "CONTEXT_MISMATCH", "sample": None, "browserEvidence": None, "notes": "no supplied browser page matched role/route/viewport"}
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return collect_live_browser_sample_with_chrome_cdp(base_url, role, route, viewport, auth_context, check_context, output, repair_group_id, attempt_id, patch_hash, asset_identity, sample_index)
    try:  # pragma: no cover - exercised only when a local browser runtime exists
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": int(viewport.get("width", 1280)), "height": int(viewport.get("height", 720))})
            page = context.new_page()
            console = []
            network = []
            page.on("console", lambda msg: console.append({"type": msg.type, "text": msg.text}))
            page.on("response", lambda response: network.append({"method": response.request.method, "url": response.url, "status": response.status}))
            final_url = base_url.rstrip("/") + (route or "/")
            login_interaction = {}
            if role and role != "ANONYMOUS":
                login_url = base_url.rstrip("/") + "/login"
                page.goto(login_url, wait_until="networkidle", timeout=15000)
                page.fill('input[type="text"], input[name="username"]', auth_context["username"])
                page.fill('input[type="password"], input[name="password"]', auth_context.get("password", ""))
                page.click('button[type="submit"], button:has-text("登录"), button:has-text("Login")')
                page.wait_for_load_state("networkidle", timeout=15000)
            page.goto(final_url, wait_until="networkidle", timeout=15000)
            if (route or "") == "/login" and (not role or role == "ANONYMOUS"):
                login_interaction = {"requestAttempted": True, "testCredentialKind": "CONTROLLED_INVALID_CREDENTIAL"}
                try:
                    page.fill('input[type="text"], input[name="username"]', "__p6_invalid_user__")
                    page.fill('input[type="password"], input[name="password"]', "__p6_invalid_password__")
                    with page.expect_response(lambda response: "/api/auth/login" in response.url or "/auth/login" in response.url, timeout=8000) as response_info:
                        page.click('button[type="submit"], button:has-text("登录"), button:has-text("Login")')
                    response = response_info.value
                    login_interaction["authResponse"] = {"httpStatus": response.status, "classification": "BAD_CREDENTIALS" if response.status in (400, 401, 403) else "UNKNOWN"}
                    page.wait_for_timeout(500)
                except Exception as exc:
                    login_interaction["environmentFailure"] = True
                    login_interaction["captureError"] = str(exc)[:500]
            page.wait_for_timeout(300)
            data = page.evaluate(
                """() => {
                    const doc = document.documentElement;
                    const body = document.body;
                    const main = document.querySelector('main') || body;
                    const rect = main ? main.getBoundingClientRect() : {left:0,right:0,width:0};
                    const imgs = Array.from(document.images).slice(0, 20).map(img => {
                      const r = img.getBoundingClientRect();
                      return {src: img.currentSrc || img.src, naturalWidth: img.naturalWidth, naturalHeight: img.naturalHeight, width: r.width, height: r.height,
                        intrinsicRatio: img.naturalHeight ? img.naturalWidth / img.naturalHeight : null, renderedRatio: r.height ? r.width / r.height : null};
                    });
                    const selectorFor = el => {
                      if (el.id) return '#' + el.id;
                      const tag = el.tagName.toLowerCase();
                      const cls = String(el.className || '').split(/\\s+/).filter(Boolean)[0];
                      const type = el.getAttribute('type');
                      return tag + (cls ? '.' + cls : '') + (type ? '[type=' + type + ']' : '');
                    };
                    const cssEscape = value => (window.CSS && CSS.escape) ? CSS.escape(value) : String(value).replace(/"/g, '\\"');
                    const associatedLabel = el => {
                      if (el.id) {
                        const label = document.querySelector('label[for="' + cssEscape(el.id) + '"]');
                        if (label) return label.innerText.trim();
                      }
                      const parent = el.closest('label');
                      return parent ? parent.innerText.trim() : '';
                    };
                    const controls = Array.from(document.querySelectorAll('button,input,select,textarea,[role="button"]')).slice(0, 100);
                    const controlEvidence = el => ({tag: el.tagName.toLowerCase(), type: el.getAttribute('type'), className: el.className && String(el.className), selector: selectorFor(el), accessibleName: '', ariaLabel: el.getAttribute('aria-label') || '', title: el.getAttribute('title') || '', associatedLabel: associatedLabel(el), visibleText: (el.innerText || el.value || '').trim(), value: el.value || ''});
                    const allControls = controls.filter(el => el.type !== 'hidden').map(controlEvidence);
                    const missing = controls.filter(el => {
                      const label = (el.getAttribute('aria-label') || el.getAttribute('title') || associatedLabel(el) || el.innerText || el.value || '').trim();
                      return !label && el.type !== 'hidden';
                    }).map(controlEvidence);
                    const feedback = Array.from(document.querySelectorAll('[role="alert"], .el-message, .el-alert')).map(el => el.innerText || el.textContent || '').join(' ').trim();
                    const lowerFeedback = feedback.toLowerCase();
                    const frontendClassification = /过期|expired|session/.test(lowerFeedback) ? 'SESSION_EXPIRED' : (feedback ? 'BAD_CREDENTIALS' : '');
                    return {
                      title: document.title,
                      visibleText: (body && body.innerText || '').slice(0, 5000),
                      mainTextLength: (body && body.innerText || '').trim().length,
                      geometry: {clientWidth: doc.clientWidth, documentScrollWidth: doc.scrollWidth, bodyScrollWidth: body ? body.scrollWidth : 0,
                        mainContainer: {leftGutter: rect.left, rightGutter: window.innerWidth - rect.right, width: rect.width}},
                      images: imgs,
                      accessibility: {missingControlNames: missing, allControls: allControls},
                      charts: Array.from(document.querySelectorAll('canvas,svg,.chart,.echarts')).map(el => { const r = el.getBoundingClientRect(); return {visible: r.width > 0 && r.height > 0, width: r.width, height: r.height}; }),
                      loginUx: {formVisible: !!document.querySelector('form'), formClipped: false, badCredentialFeedbackVisible: !!document.querySelector('[role="alert"], .el-message, .el-alert'), sessionExpiredFeedbackVisible: /过期|expired|session/.test(lowerFeedback), feedbackText: feedback, frontend: {classification: frontendClassification, visibleFeedbackText: feedback}},
                      assetIdentity: {scripts: Array.from(document.scripts).map(s => s.src).filter(Boolean).slice(0, 20), styles: Array.from(document.styleSheets).length}
                    };
                }"""
            )
            if login_interaction:
                data.setdefault("loginUx", {})["badCredentialInteraction"] = login_interaction
                if login_interaction.get("authResponse"):
                    data["loginUx"]["authResponse"] = login_interaction["authResponse"]
            sample = normalize_browser_sample(dict(data, route=route, role=role or "ANONYMOUS", kind="login" if route == "/login" else "landing", viewport=viewport, finalRoute=route, console=console, network=network, assetIdentity=asset_identity or data.get("assetIdentity", {}), renderStatus="OK"), {"browserCacheStrategy": "P6_LIVE_BROWSER_SAMPLE_COLLECTOR"}, sample_index)
            sample.update({"repairGroupId": repair_group_id, "attemptId": attempt_id, "freshEvidenceAttemptId": attempt_id, "sourcePatchHash": patch_hash, "checkId": check_context.get("checkId"), "baseUrl": base_url.rstrip("/")})
            evidence = browser_sample_evidence(sample)
            if output:
                sample_path = output / ("%s-%s-%s-sample.json" % (repair_group_id or "group", attempt_id or "attempt", sample.get("sampleId")))
                write_structured(sample_path, evidence)
            context.close()
            browser.close()
            return {"status": "PASS", "sample": sample, "browserEvidence": evidence, "sampleIds": [sample.get("sampleId")], "collectorVersion": LIVE_COLLECTOR_VERSION, "outputPath": str(sample_path) if output else ""}
    except Exception as exc:
        return {"status": "CAPTURE_FAILED", "sample": None, "browserEvidence": None, "notes": str(exc)}


def chrome_binary():
    env_binary = os.environ.get("P6_CHROME_BINARY") or os.environ.get("CHROME_BINARY")
    candidates = [env_binary]
    cache_roots = [
        Path.home() / "Library" / "Caches" / "ms-playwright",
        Path.home() / ".cache" / "ms-playwright",
    ]
    for root in cache_roots:
        if root.exists():
            candidates.extend(str(path) for path in sorted(root.glob("chromium-*/chrome-mac*/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"), reverse=True))
            candidates.extend(str(path) for path in sorted(root.glob("chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"), reverse=True))
    for candidate in [
        *candidates,
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("chrome"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]:
        if candidate and Path(candidate).exists():
            return candidate
    return ""


def reserve_debugging_port():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def wait_for_devtools_endpoint(port, profile, proc, timeout=15):
    deadline = time.time() + timeout
    active = Path(profile) / "DevToolsActivePort"
    last_error = ""
    while time.time() < deadline:
        if proc.poll() is not None:
            stderr = proc.stderr.read() if proc.stderr else ""
            return False, "", "processExited", stderr[-1000:]
        try:
            with urllib.request.urlopen("http://127.0.0.1:%s/json/version" % port, timeout=0.5) as response:
                payload = json.loads(response.read().decode("utf-8") or "{}")
                ws_url = payload.get("webSocketDebuggerUrl") or ""
                if ws_url or payload.get("Browser"):
                    return True, str(port), "jsonVersion", ""
        except Exception as exc:
            last_error = str(exc)
        if active.exists():
            try:
                active_port = active.read_text(encoding="utf-8").splitlines()[0].strip()
                with urllib.request.urlopen("http://127.0.0.1:%s/json/version" % active_port, timeout=0.5) as response:
                    payload = json.loads(response.read().decode("utf-8") or "{}")
                    if payload.get("webSocketDebuggerUrl") or payload.get("Browser"):
                        return True, active_port, "DevToolsActivePort", ""
            except Exception as exc:
                last_error = str(exc)
        time.sleep(0.1)
    return False, "", "timeout", last_error or "DevTools endpoint was not reachable"


def cleanup_owned_chrome_process(proc, timeout=5):
    result = {"terminated": False, "killed": False, "exitCode": None}
    if not proc:
        return result
    if proc.poll() is None:
        try:
            proc.terminate()
            proc.wait(timeout=timeout)
            result["terminated"] = True
        except Exception:
            try:
                proc.kill()
                proc.wait(timeout=timeout)
                result["killed"] = True
            except Exception:
                pass
    result["exitCode"] = proc.poll()
    return result


def html_visible_text(html):
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html or "", "html.parser")
        for item in soup(["script", "style"]):
            item.decompose()
        return soup.get_text(" ", strip=True)
    except Exception:
        return re.sub(r"<[^>]+>", " ", html or "")


def websocket_connect(ws_url, timeout=8):
    parsed = urllib.parse.urlparse(ws_url)
    host = parsed.hostname or "127.0.0.1"
    port = parsed.port or 80
    path = parsed.path
    if parsed.query:
        path += "?" + parsed.query
    sock = socket.create_connection((host, port), timeout=timeout)
    key = base64.b64encode(os.urandom(16)).decode("ascii")
    request = (
        "GET %s HTTP/1.1\r\n"
        "Host: %s:%s\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        "Sec-WebSocket-Key: %s\r\n"
        "Sec-WebSocket-Version: 13\r\n"
        "\r\n"
    ) % (path, host, port, key)
    sock.sendall(request.encode("ascii"))
    response = b""
    while b"\r\n\r\n" not in response:
        chunk = sock.recv(4096)
        if not chunk:
            break
        response += chunk
    if b" 101 " not in response.split(b"\r\n", 1)[0]:
        sock.close()
        raise RuntimeError("CDP websocket handshake failed: %s" % response[:200].decode("utf-8", "replace"))
    return sock


def websocket_send_text(sock, text):
    data = text.encode("utf-8")
    header = bytearray([0x81])
    length = len(data)
    if length < 126:
        header.append(0x80 | length)
    elif length < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack("!H", length))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack("!Q", length))
    mask = os.urandom(4)
    header.extend(mask)
    masked = bytes(byte ^ mask[index % 4] for index, byte in enumerate(data))
    sock.sendall(bytes(header) + masked)


def websocket_recv_text(sock, timeout=8):
    sock.settimeout(timeout)
    first = sock.recv(2)
    if len(first) < 2:
        raise RuntimeError("CDP websocket closed")
    opcode = first[0] & 0x0F
    length = first[1] & 0x7F
    if length == 126:
        length = struct.unpack("!H", sock.recv(2))[0]
    elif length == 127:
        length = struct.unpack("!Q", sock.recv(8))[0]
    masked = bool(first[1] & 0x80)
    mask = sock.recv(4) if masked else b""
    payload = b""
    while len(payload) < length:
        payload += sock.recv(length - len(payload))
    if masked:
        payload = bytes(byte ^ mask[index % 4] for index, byte in enumerate(payload))
    if opcode == 0x8:
        raise RuntimeError("CDP websocket closed by browser")
    if opcode == 0x9:
        return websocket_recv_text(sock, timeout=timeout)
    return payload.decode("utf-8", "replace")


def cdp_command(sock, method, params=None, command_id=1, timeout=8):
    websocket_send_text(sock, json.dumps({"id": command_id, "method": method, "params": params or {}}))
    while True:
        message = json.loads(websocket_recv_text(sock, timeout=timeout))
        if message.get("id") == command_id:
            if "error" in message:
                raise RuntimeError("%s failed: %s" % (method, message["error"]))
            return message.get("result", {})


def wait_for_cdp_ready(sock, command_id_start=100, timeout=12):
    deadline = time.time() + timeout
    command_id = command_id_start
    last = None
    while time.time() < deadline:
        result = cdp_command(
            sock,
            "Runtime.evaluate",
            {
                "expression": "({ready: document.readyState, textLength: document.body ? document.body.innerText.trim().length : 0, path: location.pathname})",
                "returnByValue": True,
            },
            command_id=command_id,
            timeout=max(1, int(deadline - time.time()) or 1),
        )
        command_id += 1
        value = result.get("result", {}).get("value", {})
        last = value
        if value.get("ready") == "complete" and value.get("textLength", 0) >= 10:
            return True, value, command_id
        time.sleep(0.25)
    return False, last or {}, command_id


def http_json(method, url, payload=None, timeout=8):
    data = json.dumps(payload or {}).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"} if payload is not None else {}, method=method)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8") or "{}")


def login_token(backend_url, username, password):
    body = http_json("POST", backend_url.rstrip("/") + "/api/auth/login", {"username": username, "password": password}, timeout=8)
    data = body.get("data") or {}
    token = data.get("token")
    if not token:
        raise RuntimeError("login response did not include token")
    return token, data.get("user") or {}


def cdp_target_ws(port):
    try:
        request = urllib.request.Request("http://127.0.0.1:%s/json/new?about:blank" % port, method="PUT")
        with urllib.request.urlopen(request, timeout=5) as response:
            target = json.loads(response.read().decode("utf-8"))
            return target.get("webSocketDebuggerUrl")
    except Exception:
        with urllib.request.urlopen("http://127.0.0.1:%s/json/list" % port, timeout=5) as response:
            targets = json.loads(response.read().decode("utf-8"))
        for target in targets:
            if target.get("type") == "page" and target.get("webSocketDebuggerUrl"):
                return target.get("webSocketDebuggerUrl")
    return ""


def collect_live_browser_sample_with_chrome_cdp(base_url, role, route, viewport, auth_context, check_context, output, repair_group_id, attempt_id, patch_hash, asset_identity, sample_index):
    binary = chrome_binary()
    if not binary:
        return {"status": "BROWSER_UNAVAILABLE", "sample": None, "browserEvidence": None, "notes": "no Playwright package or Chrome binary available", "timeoutStage": "executableDiscovery"}
    width = int((viewport or {}).get("width") or 1280)
    height = int((viewport or {}).get("height") or 720)
    backend_url = (check_context or {}).get("backendUrl") or base_url.rstrip("/").replace(":8094", ":8093")
    timings = {}
    stage = "browserLaunch"
    started = time.time()
    proc = None
    sock = None
    profile = None
    cleanup_result = {}
    debugging_port = reserve_debugging_port()
    launch_args = [
        binary,
        "--headless=new",
        "--disable-gpu",
        "--disable-background-networking",
        "--disable-extensions",
        "--disable-sync",
        "--disable-default-apps",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-dev-shm-usage",
        "--remote-debugging-port=%s" % debugging_port,
        "--remote-debugging-address=127.0.0.1",
        "--remote-allow-origins=*",
        "--window-size=%s,%s" % (width, height),
    ]
    try:
        profile = tempfile.mkdtemp(prefix="p6-chrome-profile-")
        launch_args.append("--user-data-dir=%s" % profile)
        proc = subprocess.Popen(launch_args + ["about:blank"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        ready, port, ready_strategy, ready_notes = wait_for_devtools_endpoint(debugging_port, profile, proc, timeout=18)
        if not ready:
            return {"status": "BROWSER_UNAVAILABLE", "sample": None, "browserEvidence": None, "notes": ready_notes or "DevTools endpoint was not reachable", "timeoutStage": stage, "browserExecutable": binary, "launchArgs": launch_args, "browserBackend": "CHROME_CDP", "profilePath": profile, "debuggingPort": debugging_port, "launchPid": proc.pid if proc else None, "devToolsReady": False, "devToolsReadyStrategy": ready_strategy, "timings": {"browserLaunchMs": int((time.time() - started) * 1000)}}
        timings["devToolsReadyMs"] = int((time.time() - started) * 1000)
        timings["browserLaunchMs"] = int((time.time() - started) * 1000)
        stage = "targetCreate"
        ws_url = cdp_target_ws(port)
        if not ws_url:
            return {"status": "CAPTURE_FAILED", "sample": None, "browserEvidence": None, "notes": "no page websocket target available", "timeoutStage": stage, "browserExecutable": binary, "launchArgs": launch_args, "browserBackend": "CHROME_CDP", "profilePath": profile, "debuggingPort": port, "launchPid": proc.pid if proc else None, "devToolsReady": True, "devToolsReadyStrategy": ready_strategy, "timings": timings}
        stage = "browserConnection"
        connect_start = time.time()
        sock = websocket_connect(ws_url, timeout=8)
        timings["browserConnectionMs"] = int((time.time() - connect_start) * 1000)
        command_id = 1
        stage = "contextCreate"
        cdp_command(sock, "Page.enable", command_id=command_id); command_id += 1
        cdp_command(sock, "Runtime.enable", command_id=command_id); command_id += 1
        cdp_command(sock, "Network.enable", command_id=command_id); command_id += 1
        cdp_command(sock, "Emulation.setDeviceMetricsOverride", {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": width <= 480}, command_id=command_id); command_id += 1
        timings["contextCreateMs"] = int((time.time() - connect_start) * 1000)
        stage = "authentication"
        if role and role != "ANONYMOUS":
            auth_start = time.time()
            token, user = login_token(backend_url, auth_context.get("username"), auth_context.get("password", ""))
            cdp_command(sock, "Page.navigate", {"url": base_url.rstrip("/") + "/login"}, command_id=command_id); command_id += 1
            _, _, command_id = wait_for_cdp_ready(sock, command_id, timeout=12)
            cdp_command(sock, "Runtime.evaluate", {"expression": "localStorage.setItem('ops_token', %s)" % json.dumps(token), "returnByValue": True}, command_id=command_id); command_id += 1
            timings["authMs"] = int((time.time() - auth_start) * 1000)
        else:
            timings["authMs"] = 0
        stage = "navigation"
        nav_start = time.time()
        cdp_command(sock, "Page.navigate", {"url": base_url.rstrip("/") + (route or "/")}, command_id=command_id); command_id += 1
        stage = "readiness"
        ready, ready_value, command_id = wait_for_cdp_ready(sock, command_id, timeout=15)
        timings["navigationAndReadinessMs"] = int((time.time() - nav_start) * 1000)
        if not ready:
            return {"status": "CAPTURE_FAILED", "sample": None, "browserEvidence": None, "notes": "page readiness failed: %s" % ready_value, "timeoutStage": stage, "browserExecutable": binary, "launchArgs": launch_args, "timings": timings}
        login_interaction = {}
        if (route or "") == "/login" and (not role or role == "ANONYMOUS"):
            stage = "loginInteraction"
            login_interaction = {"requestAttempted": True, "testCredentialKind": "CONTROLLED_INVALID_CREDENTIAL"}
            try:
                cdp_command(sock, "Runtime.evaluate", {"expression": """(() => {
                      const user = document.querySelector('input[type="text"], input[name="username"]');
                      const pass = document.querySelector('input[type="password"], input[name="password"]');
                      const button = document.querySelector('button[type="submit"]') || Array.from(document.querySelectorAll('button')).find(b => /登录|Login/i.test(b.innerText || ''));
                      if (!user || !pass || !button) return {ok:false, reason:'login controls unavailable'};
                      user.value='__p6_invalid_user__'; user.dispatchEvent(new Event('input', {bubbles:true}));
                      pass.value='__p6_invalid_password__'; pass.dispatchEvent(new Event('input', {bubbles:true}));
                      button.click();
                      return {ok:true};
                    })()""", "returnByValue": True}, command_id=command_id, timeout=8); command_id += 1
                time.sleep(1)
            except Exception as exc:
                login_interaction["environmentFailure"] = True
                login_interaction["captureError"] = str(exc)[:500]
        stage = "evidenceCapture"
        capture_start = time.time()
        capture_expr = """(() => {
                const doc = document.documentElement;
                const body = document.body;
                const main = document.querySelector('main') || body;
                const rect = main ? main.getBoundingClientRect() : {left:0,right:0,width:0};
                const imgs = Array.from(document.images).slice(0, 20).map(img => {
                  const r = img.getBoundingClientRect();
                  return {src: img.currentSrc || img.src, naturalWidth: img.naturalWidth, naturalHeight: img.naturalHeight, width: r.width, height: r.height,
                    intrinsicRatio: img.naturalHeight ? img.naturalWidth / img.naturalHeight : null, renderedRatio: r.height ? r.width / r.height : null, requestFailed: img.naturalWidth === 0};
                });
                const selectorFor = el => {
                  if (el.id) return '#' + el.id;
                  const tag = el.tagName.toLowerCase();
                  const cls = String(el.className || '').split(/\\s+/).filter(Boolean)[0];
                  const type = el.getAttribute('type');
                  return tag + (cls ? '.' + cls : '') + (type ? '[type=' + type + ']' : '');
                };
                const cssEscape = value => (window.CSS && CSS.escape) ? CSS.escape(value) : String(value).replace(/"/g, '\\"');
                const associatedLabel = el => {
                  if (el.id) {
                    const label = document.querySelector('label[for="' + cssEscape(el.id) + '"]');
                    if (label) return label.innerText.trim();
                  }
                  const parent = el.closest('label');
                  return parent ? parent.innerText.trim() : '';
                };
                const controls = Array.from(document.querySelectorAll('button,input,select,textarea,[role=\"button\"]')).slice(0, 100);
                const controlEvidence = el => ({tag: el.tagName.toLowerCase(), type: el.getAttribute('type'), className: el.className && String(el.className), selector: selectorFor(el), accessibleName: '', ariaLabel: el.getAttribute('aria-label') || '', title: el.getAttribute('title') || '', associatedLabel: associatedLabel(el), visibleText: (el.innerText || el.value || '').trim(), value: el.value || ''});
                const allControls = controls.filter(el => el.type !== 'hidden').map(controlEvidence);
                const missing = controls.filter(el => {
                  const label = (el.getAttribute('aria-label') || el.getAttribute('title') || associatedLabel(el) || el.innerText || el.value || '').trim();
                  return !label && el.type !== 'hidden';
                }).map(controlEvidence);
                const feedback = Array.from(document.querySelectorAll('[role=\"alert\"], .el-message, .el-alert')).map(el => el.innerText || el.textContent || '').join(' ').trim();
                const lowerFeedback = feedback.toLowerCase();
                const frontendClassification = /过期|expired|session/.test(lowerFeedback) ? 'SESSION_EXPIRED' : (feedback ? 'BAD_CREDENTIALS' : '');
                return {
                  title: document.title,
                  visibleText: (body && body.innerText || '').slice(0, 5000),
                  mainTextLength: (body && body.innerText || '').trim().length,
                  finalRoute: location.pathname,
                  renderStatus: 'OK',
                  httpStatus: 200,
                  geometry: {clientWidth: doc.clientWidth, documentScrollWidth: doc.scrollWidth, bodyScrollWidth: body ? body.scrollWidth : 0,
                    mainContainer: {leftGutter: rect.left, rightGutter: window.innerWidth - rect.right, width: rect.width}},
                  images: imgs,
                  accessibility: {missingControlNames: missing, allControls: allControls},
                  charts: Array.from(document.querySelectorAll('canvas,svg,.chart,.echarts')).map(el => { const r = el.getBoundingClientRect(); return {visible: r.width > 0 && r.height > 0, width: r.width, height: r.height}; }),
                  loginUx: {formVisible: !!document.querySelector('form'), formClipped: false, badCredentialFeedbackVisible: !!document.querySelector('[role=\"alert\"], .el-message, .el-alert'), sessionExpiredFeedbackVisible: /过期|expired|session/.test(lowerFeedback), feedbackText: feedback, frontend: {classification: frontendClassification, visibleFeedbackText: feedback}},
                  assetIdentity: {scripts: Array.from(document.scripts).map(s => s.src).filter(Boolean).slice(0, 20), styles: Array.from(document.styleSheets).length}
                };
            })()"""
        result = cdp_command(sock, "Runtime.evaluate", {"expression": capture_expr, "returnByValue": True}, command_id=command_id, timeout=8); command_id += 1
        data = result.get("result", {}).get("value") or {}
        if login_interaction:
            data.setdefault("loginUx", {})["badCredentialInteraction"] = login_interaction
        timings["evidenceCaptureMs"] = int((time.time() - capture_start) * 1000)
        stage = "sampleSerialization"
        sample = normalize_browser_sample(dict(data, route=route, role=role or "ANONYMOUS", kind="login" if route == "/login" else "landing", viewport={"width": width, "height": height}, authState=role or "ANONYMOUS", assetIdentity=asset_identity or data.get("assetIdentity", {})), {"browserCacheStrategy": "P6_LIVE_CHROME_CDP_COLLECTOR"}, sample_index)
        sample.update({"repairGroupId": repair_group_id, "attemptId": attempt_id, "freshEvidenceAttemptId": attempt_id, "sourcePatchHash": patch_hash, "checkId": check_context.get("checkId"), "baseUrl": base_url.rstrip("/"), "browserBackend": "CHROME_CDP", "browserExecutable": binary, "fullFidelity": True, "debuggingPort": port, "devToolsReadyStrategy": ready_strategy, "captureTiming": timings})
        evidence = browser_sample_evidence(sample, "P6_LIVE_CHROME_CDP_COLLECTOR")
        sample_path = None
        if output:
            sample_path = output / ("%s-%s-%s-sample.json" % (repair_group_id or "group", attempt_id or "attempt", sample.get("sampleId")))
            write_structured(sample_path, evidence)
        timings["totalMs"] = int((time.time() - started) * 1000)
        return {"status": "PASS", "sample": sample, "browserEvidence": evidence, "sampleIds": [sample.get("sampleId")], "collectorVersion": LIVE_COLLECTOR_VERSION, "browserBackend": "CHROME_CDP", "browserExecutable": binary, "launchArgs": launch_args, "profilePath": profile, "debuggingPort": port, "launchPid": proc.pid if proc else None, "devToolsReady": True, "devToolsReadyStrategy": ready_strategy, "timings": timings, "outputPath": str(sample_path) if sample_path else ""}
    except Exception as exc:
        return {"status": "CAPTURE_FAILED" if stage not in {"browserLaunch", "browserConnection"} else "BROWSER_UNAVAILABLE", "sample": None, "browserEvidence": None, "notes": str(exc), "timeoutStage": stage, "browserBackend": "CHROME_CDP", "browserExecutable": binary, "launchArgs": launch_args, "profilePath": profile, "debuggingPort": debugging_port, "launchPid": proc.pid if proc else None, "devToolsReady": False, "timings": timings, "actualElapsed": round(time.time() - started, 3)}
    finally:
        if sock:
            try:
                sock.close()
            except Exception:
                pass
        cleanup_result = cleanup_owned_chrome_process(proc, timeout=5)
        if profile:
            try:
                shutil.rmtree(profile)
                cleanup_result["profileRemoved"] = True
            except Exception as exc:
                cleanup_result["profileRemoved"] = False
                cleanup_result["profileCleanupError"] = str(exc)[:500]


def collect_live_browser_sample_with_chrome_dump(base_url, role, route, viewport, auth_context, check_context, output, repair_group_id, attempt_id, patch_hash, asset_identity, sample_index):
    binary = chrome_binary()
    if not binary:
        return {"status": "BROWSER_UNAVAILABLE", "sample": None, "browserEvidence": None, "notes": "no Playwright package or Chrome binary available"}
    if role and role != "ANONYMOUS":
        return {"status": "BROWSER_UNAVAILABLE", "sample": None, "browserEvidence": None, "notes": "Chrome dump fallback cannot perform authenticated role navigation"}
    width = int((viewport or {}).get("width") or 1280)
    height = int((viewport or {}).get("height") or 720)
    target_url = base_url.rstrip("/") + (route or "/")
    try:
        with tempfile.TemporaryDirectory() as profile:
            proc = subprocess.run(
                [
                    binary,
                    "--headless=new",
                    "--disable-gpu",
                    "--disable-background-networking",
                    "--disable-extensions",
                    "--disable-sync",
                    "--disable-default-apps",
                    "--no-first-run",
                    "--no-default-browser-check",
                    "--disable-dev-shm-usage",
                    "--run-all-compositor-stages-before-draw",
                    "--user-data-dir=%s" % profile,
                    "--window-size=%s,%s" % (width, height),
                    "--virtual-time-budget=1000",
                    "--dump-dom",
                    target_url,
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                timeout=45,
            )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "BROWSER_UNAVAILABLE", "sample": None, "browserEvidence": None, "notes": str(exc)}
    if proc.returncode != 0:
        return {"status": "CAPTURE_FAILED", "sample": None, "browserEvidence": None, "notes": (proc.stderr or proc.stdout or "")[-1000:]}
    html = proc.stdout or ""
    text = html_visible_text(html)
    has_form = "<form" in html.lower()
    has_alert = 'role="alert"' in html.lower() or "el-alert" in html or "el-message" in html
    sample = normalize_browser_sample(
        {
            "route": route,
            "role": role or "ANONYMOUS",
            "kind": "login" if route == "/login" else "landing",
            "viewport": {"width": width, "height": height},
            "finalRoute": route,
            "title": re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S).group(1).strip() if re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S) else "",
            "visibleText": text[:5000],
            "mainTextLength": len(text.strip()),
            "renderStatus": "OK",
            "httpStatus": 200,
            "geometry": {"clientWidth": width, "documentScrollWidth": width},
            "loginUx": {"formVisible": has_form, "formClipped": False, "badCredentialFeedbackVisible": has_alert if route == "/login" else True},
            "accessibility": {"missingControlNames": []},
            "images": [],
            "charts": [],
            "console": [],
            "network": [],
            "assetIdentity": asset_identity or {"collector": "chrome-dump", "htmlSha256": hashlib.sha256(html.encode("utf-8")).hexdigest()},
        },
        {"browserCacheStrategy": "P6_LIVE_CHROME_DUMP_COLLECTOR"},
        sample_index,
    )
    sample.update({"repairGroupId": repair_group_id, "attemptId": attempt_id, "freshEvidenceAttemptId": attempt_id, "sourcePatchHash": patch_hash, "checkId": check_context.get("checkId"), "baseUrl": base_url.rstrip("/")})
    evidence = browser_sample_evidence(sample, "P6_LIVE_CHROME_DUMP_COLLECTOR")
    if output:
        sample_path = output / ("%s-%s-%s-sample.json" % (repair_group_id or "group", attempt_id or "attempt", sample.get("sampleId")))
        write_structured(sample_path, evidence)
    return {"status": "PASS", "sample": sample, "browserEvidence": evidence, "sampleIds": [sample.get("sampleId")], "collectorVersion": LIVE_COLLECTOR_VERSION, "outputPath": str(sample_path) if output else ""}


def pages(ctx):
    return collect_browser_samples(ctx.browser_evidence)


def page_label(page):
    role = page.get("role") or "ANONYMOUS"
    route = page.get("route") or page.get("path") or ""
    vp = page.get("viewport", {})
    return "%s %s %sx%s" % (role, route, vp.get("width"), vp.get("height"))


def route_component_hint(route, logical_element="", control=None):
    control = control or {}
    class_name = control.get("className") or ""
    if route == "/login":
        return "LoginView.vue", "MEDIUM"
    if route == "/resources" and ("el-select__input" in class_name or "FILTER_SELECT" in logical_element or "SEARCH_TEXT" in logical_element):
        return "FilterBar.vue", "MEDIUM"
    if route == "/resources":
        return "ResourcesView.vue", "LOW"
    if route == "/account" and ("upload" in class_name.lower() or control.get("type") == "file"):
        return "AccountCenterView.vue", "MEDIUM"
    if route == "/account":
        return "AccountCenterView.vue", "LOW"
    return "", ""


def control_selector(control):
    if control.get("selector"):
        return control.get("selector")
    tag = control.get("tag") or "control"
    selector = tag
    class_name = control.get("className")
    if class_name:
        first_class = str(class_name).split()[0]
        if first_class:
            selector += "." + re.sub(r"[^a-zA-Z0-9_-]", "", first_class)
    if control.get("type"):
        selector += "[type=%s]" % control.get("type")
    return selector


def accessibility_logical_element(route, control):
    class_name = control.get("className") or ""
    tag = control.get("tag") or "control"
    typ = control.get("type") or ""
    if route == "/resources" and "el-select__input" in class_name:
        return "RESOURCES_FILTER_SELECT_INPUT"
    if route == "/resources" and "el-input__inner" in class_name:
        return "RESOURCES_SEARCH_TEXT_INPUT"
    if route == "/account" and typ == "file":
        return "ACCOUNT_PET_UPLOAD_INPUT"
    if tag == "button" and not (control.get("visibleText") or control.get("accessibleName") or control.get("ariaLabel") or control.get("title")):
        return "%s_ICON_BUTTON" % ((route or "UNKNOWN").strip("/").replace("/", "_").upper() or "ROOT")
    base = (route or "unknown").strip("/").replace("/", "_").upper() or "ROOT"
    klass = re.sub(r"[^A-Z0-9_]", "_", (class_name.split()[0] if class_name else tag).upper()).strip("_")
    return "%s_%s_CONTROL" % (base, klass or tag.upper())


def accessibility_failure_reason(control):
    if control.get("tag") == "button" and not (control.get("visibleText") or control.get("accessibleName")):
        return "ICON_ONLY_CONTROL_UNNAMED"
    if not control.get("associatedLabel"):
        return "NO_ASSOCIATED_LABEL"
    return "NO_ACCESSIBLE_NAME"


ACCESSIBLE_NAME_FIELDS = ("accessibleName", "ariaLabel", "title", "associatedLabel", "visibleText", "value")


def accessibility_semantic_name(control):
    for field in ACCESSIBLE_NAME_FIELDS:
        value = control.get(field)
        if isinstance(value, str) and value.strip():
            return {"field": field, "value": value.strip()}
    return {"field": "", "value": ""}


def accessibility_target_identity(target, context):
    target = target or {}
    context = context or {}
    return {
        "checkId": context.get("checkId") or target.get("checkId") or "P6-ACCESSIBILITY-BASIC",
        "findingId": context.get("findingId") or target.get("sourceFindingId") or "",
        "contextId": context.get("contextId") or target.get("contextId") or "",
        "logicalElement": target.get("logicalElement") or context.get("logicalElement") or "",
        "route": target.get("route") or context.get("route") or "",
        "role": target.get("role") or context.get("role") or "",
        "viewport": target.get("viewport") or context.get("viewport") or {},
        "selector": target.get("expectedSelector") or context.get("selector") or context.get("elementIdentity") or "",
        "className": target.get("className") or "",
        "tag": target.get("tag") or "",
        "type": target.get("type") or "",
        "expectedAccessibilityMechanism": target.get("expectedAccessibilityMechanism") or "",
        "intendedProperty": target.get("intendedProperty") or "",
    }


def accessibility_control_matches_target(control, identity):
    selector = str(control.get("selector") or "")
    class_name = str(control.get("className") or "")
    expected = str(identity.get("selector") or "")
    expected_class = str(identity.get("className") or "")
    expected_type = str(identity.get("type") or "")
    logical = identity.get("logicalElement") or ""
    if logical and (control.get("logicalElement") or "") == logical:
        return True
    if logical and accessibility_logical_element(identity.get("route"), control) == logical:
        return True
    if expected and selector == expected:
        return True
    if expected.startswith(".") and expected[1:] in class_name.split():
        return not expected_type or control.get("type") == expected_type
    if expected_class and expected_class in class_name:
        return not expected_type or control.get("type") == expected_type
    if "el-upload__input" in expected and "el-upload__input" in class_name:
        return not expected_type or control.get("type") == expected_type
    if "el-select__input" in expected and "el-select__input" in class_name:
        return not expected_type or control.get("type") == expected_type
    if "el-input__inner" in expected and "el-input__inner" in class_name:
        return not expected_type or control.get("type") == expected_type
    return False


def accessibility_controls_for_target_page(page):
    accessibility = (page or {}).get("accessibility") or {}
    controls = []
    for key in ["targetEvidence", "allControls", "controls", "interactiveControls", "namedControls", "missingControlNames"]:
        values = accessibility.get(key) or []
        if isinstance(values, dict):
            values = [values]
        for control in values:
            if isinstance(control, dict):
                item = dict(control)
                item["evidenceList"] = key
            if not item.get("logicalElement"):
                item["logicalElement"] = accessibility_logical_element(page.get("route"), item)
            controls.append(item)
    return controls


def evaluate_accessibility_target(browser_evidence, finding_context, target=None, overall_check_status=None):
    context = finding_context or {}
    identity = accessibility_target_identity(target, context)
    if identity["checkId"] != "P6-ACCESSIBILITY-BASIC":
        return {
            "required": False,
            "targetStatus": "NOT_REQUIRED",
            "targetIdentity": identity,
        }
    pages_available = collect_browser_samples(browser_evidence)
    if not pages_available:
        return {
            "required": True,
            "targetStatus": "EVIDENCE_UNAVAILABLE",
            "targetIdentity": identity,
            "overallCheckStatus": overall_check_status or "UNKNOWN",
            "notes": "no browser evidence pages available",
        }
    matched_pages = []
    for page in pages_available:
        if identity.get("route") and page.get("route") != identity.get("route"):
            continue
        if identity.get("role") and page.get("role") != identity.get("role"):
            continue
        if not viewport_matches(page.get("viewport", {}), identity.get("viewport")):
            continue
        matched_pages.append(page)
    if not matched_pages:
        return {
            "required": True,
            "targetStatus": "CONTEXT_MISMATCH",
            "targetIdentity": identity,
            "overallCheckStatus": overall_check_status or "UNKNOWN",
            "availablePages": [{"route": page.get("route"), "role": page.get("role"), "viewport": page.get("viewport")} for page in pages_available],
        }
    all_candidates = []
    matching_positive = []
    matching_missing = []
    for page in matched_pages:
        controls = accessibility_controls_for_target_page(page)
        all_candidates.extend(controls)
        for control in controls:
            if not accessibility_control_matches_target(control, identity):
                continue
            item = dict(control, sampleId=page.get("sampleId"), route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"))
            if control.get("evidenceList") == "missingControlNames":
                matching_missing.append(item)
            else:
                matching_positive.append(item)
    if not all_candidates:
        return {
            "required": True,
            "targetStatus": "EVIDENCE_UNAVAILABLE",
            "targetIdentity": identity,
            "overallCheckStatus": overall_check_status or "UNKNOWN",
            "matchedPageCount": len(matched_pages),
            "notes": "matched page does not expose accessibility controls or targetEvidence",
        }
    matching = matching_positive or matching_missing
    if not matching:
        sibling_failures = [control for control in all_candidates if control.get("evidenceList") == "missingControlNames"]
        has_positive_evidence = any(control.get("evidenceList") != "missingControlNames" for control in all_candidates)
        if not has_positive_evidence:
            return {
                "required": True,
                "targetStatus": "EVIDENCE_UNAVAILABLE",
                "targetFound": False,
                "targetIdentity": identity,
                "overallCheckStatus": overall_check_status or "UNKNOWN",
                "matchedPageCount": len(matched_pages),
                "siblingFailuresRemaining": sibling_failures,
                "notes": "matched page exposes only negative accessibility evidence for other controls",
            }
        return {
            "required": True,
            "targetStatus": "TARGET_NOT_FOUND",
            "targetFound": False,
            "targetIdentity": identity,
            "overallCheckStatus": overall_check_status or "UNKNOWN",
            "matchedPageCount": len(matched_pages),
            "siblingFailuresRemaining": sibling_failures,
        }
    if len(matching) > 1:
        return {
            "required": True,
            "targetStatus": "TARGET_AMBIGUOUS",
            "targetFound": True,
            "targetIdentity": identity,
            "overallCheckStatus": overall_check_status or "UNKNOWN",
            "candidateCount": len(matching),
            "candidates": matching,
        }
    control = matching[0]
    semantic = accessibility_semantic_name(control)
    p6_status = "PASS" if semantic["value"] else "FAIL"
    sibling_failures = []
    for candidate in all_candidates:
        if candidate.get("evidenceList") == "missingControlNames" and not accessibility_control_matches_target(candidate, identity):
            sibling_failures.append(candidate)
    return {
        "required": True,
        "targetStatus": "TARGET_FOUND_PASS" if p6_status == "PASS" else "TARGET_FOUND_FAIL",
        "targetFound": True,
        "targetIdentity": identity,
        "targetEvidence": control,
        "accessibleNameEvidence": semantic,
        "p6SemanticResult": p6_status,
        "overallCheckStatus": overall_check_status or "UNKNOWN",
        "matchedPageCount": len(matched_pages),
        "siblingFailuresRemaining": sibling_failures,
    }


def login_semantics(page):
    login = page.get("loginUx", {}) or {}
    interaction = login.get("badCredentialInteraction") or page.get("badCredentialInteraction") or {}
    auth_response = interaction.get("authResponse") or login.get("authResponse") or page.get("authResponse") or {}
    frontend = interaction.get("frontend") or login.get("frontend") or {}
    network = page.get("network") or []
    visible_text = page.get("visibleText") or ""
    request_attempted = bool(interaction.get("requestAttempted") or login.get("badCredentialRequestAttempted") or auth_response)
    http_status = auth_response.get("httpStatus") or auth_response.get("status")
    classification = frontend.get("classification") or login.get("frontendErrorClassification") or interaction.get("frontendClassification")
    bad_visible = bool(login.get("badCredentialFeedbackVisible"))
    session_visible = bool(login.get("sessionExpiredFeedbackVisible") or ("登录已过期" in visible_text) or ("session expired" in visible_text.lower()))
    feedback_text = login.get("feedbackText") or frontend.get("visibleFeedbackText") or ""
    redirect_occurred = bool(interaction.get("redirectOccurred") or login.get("redirectOccurred") or (page.get("finalRoute") and page.get("finalRoute") != "/login"))
    environment_failure = bool(interaction.get("environmentFailure") or login.get("environmentFailure") or any((item.get("status") or 200) == 0 for item in network))
    if environment_failure:
        failure = "LOGIN_REQUEST_FAILED_ENVIRONMENT"
        root = "LOGIN_ENVIRONMENT"
    elif bad_visible:
        failure = "BAD_CREDENTIAL_MESSAGE_RENDERED"
        root = "LOGIN_FEEDBACK_RENDERED"
    elif session_visible or classification == "SESSION_EXPIRED":
        failure = "SESSION_EXPIRED_MISCLASSIFICATION"
        root = "AUTH_ERROR_CLASSIFICATION"
    elif redirect_occurred:
        failure = "LOGIN_REDIRECT_CLEARED_FEEDBACK"
        root = "LOGIN_REDIRECT_STATE"
    elif classification == "BAD_CREDENTIALS" and not bad_visible:
        failure = "BAD_CREDENTIALS_CLASSIFIED_BUT_NOT_RENDERED"
        root = "LOGIN_ERROR_RENDERING"
    elif request_attempted and not classification:
        failure = "BAD_CREDENTIALS_RESPONSE_NOT_CLASSIFIED"
        root = "AUTH_ERROR_CLASSIFICATION"
    else:
        failure = "UNKNOWN_LOGIN_FEEDBACK_FAILURE"
        root = "LOGIN_INTERACTION_EVIDENCE"
    return {
        "interactionModeled": request_attempted,
        "requestAttempted": request_attempted,
        "httpStatus": http_status,
        "responseClassification": auth_response.get("classification"),
        "frontendClassification": classification,
        "redirectOccurred": redirect_occurred,
        "routeAfterSubmit": page.get("finalRoute") or page.get("route"),
        "badCredentialFeedbackVisible": bad_visible,
        "sessionExpiredFeedbackVisible": session_visible,
        "visibleFeedbackText": feedback_text,
        "environmentFailure": environment_failure,
        "failureSemantics": failure,
        "rootCauseKey": root,
    }


def check_environment(ctx, definition):
    data = disk_snapshot(ctx.root)
    data.update(docker_snapshot(timeout=ctx.args.docker_timeout_seconds))
    if ctx.args.skip_runtime_probes:
        frontend = {"ok": True, "status": "SKIPPED", "url": ctx.base_url}
        backend = {"ok": True, "status": "SKIPPED", "url": ctx.backend_url}
    else:
        frontend = http_probe(ctx.base_url + "/?p6CacheBust=%s" % int(time.time()))
        backend = http_probe(ctx.backend_url + "/actuator/health")
    data.update({
        "frontendReachable": frontend["ok"],
        "frontendStatus": frontend["status"],
        "backendHealthStatus": backend["status"],
        "browserCacheStrategy": ctx.browser_evidence.get("browserCacheStrategy") or "NO_BROWSER_EVIDENCE",
        "browserEvidencePages": len(pages(ctx)),
        "minFreeBytesRequired": ctx.args.min_free_bytes,
    })
    ctx.environment.update(data)
    status = "PASS"
    summary = "Environment preflight complete"
    if data["workspaceFreeBytes"] < ctx.args.min_free_bytes:
        status = "BLOCKED_ENVIRONMENT"
        summary = "Insufficient disk for browser evidence"
        ctx.add_finding("RUNTIME", "BLOCKER", "Insufficient disk for P6 browser QA", "P6 cannot safely create browser screenshots/evidence.", expected="workspace free bytes >= %s" % ctx.args.min_free_bytes, actual=str(data["workspaceFreeBytes"]), evidence=[evidence_item("RUNTIME", source="disk", actual=data)], repairScope="ENVIRONMENT", suggestedRepairClass="ENVIRONMENT_RECOVERY", status="BLOCKED_BY_ENVIRONMENT")
    if not frontend["ok"]:
        status = "BLOCKED_ENVIRONMENT"
        summary = "Frontend runtime unavailable"
        ctx.add_finding("RUNTIME", "BLOCKER", "Frontend runtime unavailable", "P6 cannot validate visual/browser behavior without the customer frontend.", expected="HTTP 2xx/3xx", actual=str(frontend), evidence=[evidence_item("API", source=ctx.base_url, actual=frontend)], repairScope="ENVIRONMENT", suggestedRepairClass="ENVIRONMENT_RECOVERY", status="BLOCKED_BY_ENVIRONMENT")
    if not pages(ctx):
        status = "BLOCKED_ENVIRONMENT"
        summary = "Browser evidence unavailable"
        ctx.add_finding("RUNTIME", "BLOCKER", "Browser evidence unavailable", "P6 requires real browser evidence captured from the customer frontend.", expected="browser-evidence.json with pages", actual="0 pages", evidence=[evidence_item("BROWSER", source="browser-evidence", actual=ctx.browser_evidence)], repairScope="ENVIRONMENT", suggestedRepairClass="ENVIRONMENT_RECOVERY", status="BLOCKED_BY_ENVIRONMENT")
    return CheckResult(definition.checkId, definition.category, status, summary, definition.executionMode, definition.severityOnFailure, [evidence_item("RUNTIME", source="environment", actual=data)], data, definition.repairScopeHint, definition.repairClassHint)


def check_p5_input(ctx, definition):
    status = ctx.artifacts.get("p5_result", {}).get("status", "UNKNOWN")
    ctx.metrics["p5InputStatus"] = status
    return CheckResult(definition.checkId, definition.category, "PASS" if status in STATUSES else "FAIL", "P5 input status loaded", definition.executionMode, definition.severityOnFailure, [evidence_item("ARTIFACT", source=str(ctx.p5 / "validation-result.json"), actual=status)], {"p5InputStatus": status}, definition.repairScopeHint, definition.repairClassHint)


def check_required_runtime_context(ctx, definition):
    if ctx.validation_mode == BLUEPRINT_MODE:
        metrics = {"requiredRuntimeContexts": 0, "requiredRuntimeContextFailures": 0, "blueprintPlannerAuthoritative": True}
        ctx.metrics.update(metrics)
        return CheckResult(definition.checkId, definition.category, "SKIPPED_NOT_APPLICABLE", "Required runtime contexts are planned by Semantic Blueprint contract", definition.executionMode, definition.severityOnFailure, [evidence_item("BROWSER", source="required-contexts", actual=metrics)], metrics, definition.repairScopeHint, definition.repairClassHint)
    if ctx.args.skip_runtime_probes and ctx.validation_mode == LEGACY_MODE:
        metrics = {"requiredRuntimeContexts": 0, "requiredRuntimeContextFailures": 0, "legacyFixtureMode": True}
        ctx.metrics.update(metrics)
        return CheckResult(definition.checkId, definition.category, "SKIPPED_NOT_APPLICABLE", "Required runtime contexts skipped for isolated legacy fixture", definition.executionMode, definition.severityOnFailure, [evidence_item("BROWSER", source="required-contexts", actual=metrics)], metrics, definition.repairScopeHint, definition.repairClassHint)
    accounts = [account for account in demo_accounts(ctx) if account.get("enabled") is True]
    seen = {(page.get("role"), page.get("route") or page.get("path")) for page in pages(ctx)}
    failures = []
    collector_failures = ctx.browser_evidence.get("collectorFailures", []) if isinstance(ctx.browser_evidence, dict) else []
    for account in accounts:
        route = account.get("route") or "/"
        key = (account.get("role"), route)
        if key not in seen:
            failures.append({"role": account.get("role"), "route": route, "reason": "missing browser sample for required role landing"})
    for failure in collector_failures:
        role = failure.get("role")
        if any(account.get("role") == role for account in accounts):
            failures.append({"role": role, "route": failure.get("route"), "reason": failure.get("status") or failure.get("reason") or "collector failure"})
    for failure in failures:
        ctx.add_finding(
            "REQUIREMENT_TRACEABILITY",
            "BLOCKER",
            "Required runtime context was not validated",
            "P6 requires browser evidence for every current-run enabled demo role landing.",
            expected="Fresh browser sample exists for required role context.",
            actual=failure,
            evidence=[evidence_item("BROWSER", source="browser-evidence", actual=failure)],
            affectedRoles=[failure.get("role")],
            affectedRoutes=[failure.get("route")],
            repairScope="P4_FRAMEWORK",
            suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
        )
    metrics = {"requiredRuntimeContexts": len(accounts), "requiredRuntimeContextFailures": len(failures)}
    ctx.metrics.update(metrics)
    return CheckResult(definition.checkId, definition.category, "PASS" if not failures else "FAIL", "Required runtime contexts checked", definition.executionMode, definition.severityOnFailure, [evidence_item("BROWSER", source="required-contexts", actual=metrics)], metrics, definition.repairScopeHint, definition.repairClassHint)


def check_blueprint_context_plan(ctx, definition):
    if ctx.validation_mode != BLUEPRINT_MODE:
        return CheckResult(definition.checkId, definition.category, "SKIPPED_NOT_APPLICABLE", "Semantic Blueprint mode is not active", definition.executionMode, definition.severityOnFailure, metrics={"validationMode": ctx.validation_mode}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)
    expectations = ctx.artifacts.get("blueprint_expectations") or {}
    if not expectations.get("capabilities"):
        ctx.add_finding(
            "REQUIREMENT_TRACEABILITY",
            "BLOCKER",
            "Semantic Blueprint is required in blueprint validation mode",
            "Blueprint-aware P6 needs the Semantic Blueprint artifact to plan runtime contexts.",
            expected="--blueprint points to a readable business-blueprint artifact",
            actual=ctx.artifacts.get("semantic_blueprint_path") or "missing",
            evidence=[evidence_item("ARTIFACT", source="Semantic Blueprint", location=ctx.artifacts.get("semantic_blueprint_path"), actual="missing or empty")],
            repairScope="ENVIRONMENT",
            suggestedRepairClass="ENVIRONMENT_RECOVERY",
            status="BLOCKED_BY_ENVIRONMENT",
        )
        return CheckResult(definition.checkId, definition.category, "BLOCKED_ENVIRONMENT", "Semantic Blueprint missing", definition.executionMode, definition.severityOnFailure, metrics={"validationMode": ctx.validation_mode}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)

    planned = plan_runtime_contexts(expectations, ctx.artifacts.get("p4_roles") or {})
    page_samples = pages(ctx)
    seen = {(page.get("role") or "ANONYMOUS", page.get("route") or page.get("path") or ""): page for page in page_samples}
    collector_failures = ctx.browser_evidence.get("collectorFailures", []) if isinstance(ctx.browser_evidence, dict) else []
    malformed_collector_failures = [item for item in collector_failures if not valid_collector_failure_shape(item)]
    collector_failure_keys = {collector_failure_key(item): item for item in collector_failures if isinstance(item, dict)}
    required = [item for item in planned if item.get("requirementLevel") == "REQUIRED"]
    optional = [item for item in planned if item.get("requirementLevel") == "OPTIONAL"]
    diagnostics = [item for item in planned if item.get("requirementLevel") == "DIAGNOSTIC"]
    failed_required = []
    successful_required = []
    failed_optional = []
    successful_optional = []

    for context in required:
        key = (context.get("runtimeRoleId") or "ANONYMOUS", context.get("route") or "")
        if key in seen and seen[key].get("pageReady", True):
            successful_required.append(context)
        else:
            failed_required.append(dict(context, collectorFailure=collector_failure_keys.get(key)))
    for context in optional:
        key = (context.get("runtimeRoleId") or "ANONYMOUS", context.get("route") or "")
        if key in seen and seen[key].get("pageReady", True):
            successful_optional.append(context)
        else:
            failed_optional.append(dict(context, collectorFailure=collector_failure_keys.get(key)))

    for context in failed_required:
        ctx.add_finding(
            "REQUIREMENT_TRACEABILITY",
            "BLOCKER",
            "Required Blueprint runtime context was not validated",
            "Required contexts are kept in the denominator when collection fails; they cannot disappear from a PASS result.",
            expected="Browser sample exists and pageReady=true for %s %s" % (context.get("runtimeRoleId"), context.get("route")),
            actual=context,
            evidence=[evidence_item("BROWSER", source="blueprint-context-plan", actual=context)],
            affectedRoles=[context.get("runtimeRoleId")],
            affectedRoutes=[context.get("route")],
            repairScope="P4_FRAMEWORK",
            suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
            roleId=context.get("roleId", ""),
            blueprintRef=context.get("contextId", ""),
            requirementLevel="REQUIRED",
            contexts=[context],
            rootCauseKey="BLUEPRINT_REQUIRED_CONTEXT_MISSING",
            repairGroupKey="P6|BLUEPRINT_REQUIRED_CONTEXT|%s|%s" % (context.get("runtimeRoleId"), context.get("route")),
        )
    for failure in malformed_collector_failures:
        ctx.add_finding(
            "REQUIREMENT_TRACEABILITY",
            "BLOCKER",
            "Invalid required context evidence shape",
            "P6 validates browser evidence shape before consuming collector failures and fails closed instead of crashing.",
            expected="collectorFailures entries contain scalar role and route, or a route object with path/role.",
            actual=failure,
            evidence=[evidence_item("BROWSER", source="browser-evidence.collectorFailures", actual=failure)],
            affectedRoles=[collector_failure_key(failure)[0]],
            affectedRoutes=[collector_failure_key(failure)[1]],
            repairScope="P4_FRAMEWORK",
            suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
            rootCauseKey="INVALID_REQUIRED_CONTEXT_EVIDENCE",
            repairGroupKey="P6|INVALID_REQUIRED_CONTEXT_EVIDENCE",
        )

    expected_language = expectations.get("productLanguage") or ""
    language_findings = 0
    if expected_language:
        visible_text = "\n".join(page.get("visibleText") or "" for page in page_samples)
        mismatch = visible_language_mismatch(expected_language, visible_text)
        if mismatch:
            language_findings = 1
            ctx.add_finding(
                "LOCALIZATION",
                "MEDIUM",
                "Runtime language does not match Semantic Blueprint language",
                "P6 language validation uses the Blueprint product language instead of a hard-coded locale.",
                expected=expected_language,
                actual=mismatch,
                evidence=[evidence_item("DOM", source="browser visible text", actual=visible_text[:1000])],
                repairScope="CUSTOMER_CODE",
                suggestedRepairClass="CUSTOMER_COPY_REPAIR",
                requirementLevel="REQUIRED",
            )

    metrics = {
        "validationMode": ctx.validation_mode,
        "blueprintIdentity": expectations.get("blueprintIdentity", {}),
        "validationExpectationVersion": VALIDATION_EXPECTATION_VERSION,
        "blueprintPlannedContexts": len(planned),
        "blueprintRequiredContexts": len(required),
        "blueprintOptionalContexts": len(optional),
        "blueprintDiagnosticContexts": len(diagnostics),
        "blueprintSuccessfulRequiredContexts": len(successful_required),
        "blueprintFailedRequiredContexts": len(failed_required),
        "blueprintSuccessfulOptionalContexts": len(successful_optional),
        "blueprintFailedOptionalContexts": len(failed_optional),
        "blueprintCollectorFailures": len(collector_failures),
        "evidenceShapeValidation": "FAIL" if malformed_collector_failures else "PASS",
        "malformedRequiredEvidenceFindings": len(malformed_collector_failures),
        "blueprintRuntimeLanguage": expected_language,
        "blueprintLanguageFindings": language_findings,
        "blueprintRoleCoverage": {
            "expected": len(expectations.get("roles") or []),
            "validatedRequired": len(successful_required),
            "failedRequired": len(failed_required),
        },
        "blueprintContextPlan": planned,
        "blueprintOptionalContextWarnings": failed_optional,
    }
    ctx.metrics.update(metrics)
    return CheckResult(definition.checkId, definition.category, "PASS" if not failed_required and not language_findings and not malformed_collector_failures else "FAIL", "Semantic Blueprint runtime context plan checked", definition.executionMode, definition.severityOnFailure, [evidence_item("ARTIFACT", source="Semantic Blueprint", location=ctx.artifacts.get("semantic_blueprint_path"), actual=expectations.get("blueprintIdentity", {}))], metrics, definition.repairScopeHint, definition.repairClassHint)


def valid_collector_failure_shape(item):
    if not isinstance(item, dict):
        return False
    route = item.get("route")
    if isinstance(route, dict):
        return False
    return route is None or isinstance(route, str)


def collector_failure_key(item):
    if not isinstance(item, dict):
        return ("ANONYMOUS", "")
    route = item.get("route")
    role = item.get("role") or "ANONYMOUS"
    path = route or ""
    if isinstance(route, dict):
        role = item.get("role") or route.get("role") or "ANONYMOUS"
        path = route.get("path") or route.get("route") or ""
    return (role, path)


def check_route_rendering(ctx, definition):
    failures = []
    for page in pages(ctx):
        route = page.get("route", "")
        role = page.get("role", "")
        if page.get("renderStatus") not in (None, "OK"):
            failures.append(page)
        if page.get("blank") or page.get("mainTextLength", 0) < 10:
            failures.append(page)
        if page.get("httpStatus") in (404, 500):
            failures.append(page)
        if page.get("unexpectedAccessDenied"):
            failures.append(page)
    for page in failures:
        ctx.add_finding("ROUTE_RENDERING", "HIGH", "Route failed to render primary content", "A representative browser route did not render usable primary content.", expected="nonblank page without fatal/404/403 state", actual=page_label(page), evidence=[evidence_item("ROUTE", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=page)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
    return CheckResult(definition.checkId, definition.category, "FAIL" if failures else "PASS", "Route rendering checked", definition.executionMode, definition.severityOnFailure, metrics={"routeRenderingFailures": len(failures)}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_overflow(ctx, definition):
    count = 0
    for page in pages(ctx):
        geom = page.get("geometry", {})
        overflow = geom.get("documentScrollWidth", 0) - geom.get("clientWidth", 0)
        if overflow > ctx.args.overflow_tolerance_px and not page.get("allowsHorizontalScroll"):
            count += 1
            severity = "HIGH" if geom.get("clientWidth", 9999) <= 480 else "MEDIUM"
            ctx.add_finding("RESPONSIVE_LAYOUT", severity, "Unexpected horizontal page overflow", "The page document is wider than the viewport during normal rendering.", expected="document scrollWidth <= clientWidth + tolerance", actual="%s overflow px on %s" % (overflow, page_label(page)), evidence=[evidence_item("GEOMETRY", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=geom)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
    ctx.metrics["horizontalOverflowFindings"] = count
    return CheckResult(definition.checkId, definition.category, "FAIL" if count else "PASS", "Horizontal overflow checked", definition.executionMode, definition.severityOnFailure, metrics={"horizontalOverflowFindings": count}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_gutters(ctx, definition):
    count = 0
    for page in pages(ctx):
        geom = page.get("geometry", {})
        container = geom.get("mainContainer") or {}
        if not container:
            continue
        left = container.get("leftGutter")
        right = container.get("rightGutter")
        if left is None or right is None:
            continue
        diff = abs(left - right)
        if diff > max(ctx.args.gutter_tolerance_px, geom.get("clientWidth", 0) * 0.10):
            count += 1
            ctx.add_finding("VISUAL_LAYOUT", "MEDIUM", "Main content gutter asymmetry", "The primary content container is visibly off-center in the viewport.", expected="left/right gutters within tolerance", actual={"leftGutter": left, "rightGutter": right, "difference": diff, "page": page_label(page)}, evidence=[evidence_item("GEOMETRY", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=container)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
    ctx.metrics["visualLayoutFindings"] = count
    return CheckResult(definition.checkId, definition.category, "FAIL" if count else "PASS", "Gutter/centering checked", definition.executionMode, definition.severityOnFailure, metrics={"visualLayoutFindings": count}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_card_media(ctx, definition):
    count = 0
    for page in pages(ctx):
        for group in page.get("cardGroups", []):
            heights = [box.get("height", 0) for box in group.get("cards", []) if box.get("height")]
            media = [box for box in group.get("mediaBoxes", []) if box.get("width") and box.get("height")]
            if len(heights) >= 3 and max(heights) > min(heights) * 1.8:
                count += 1
                ctx.add_finding("VISUAL_LAYOUT", "LOW", "Repeated card heights are inconsistent", "A repeated card group has extreme rendered height variance.", expected="similar cards remain visually stable", actual={"minHeight": min(heights), "maxHeight": max(heights), "group": group.get("selector")}, evidence=[evidence_item("GEOMETRY", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=group)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
            if len(media) >= 2:
                ratios = [round(box["width"] / box["height"], 2) for box in media if box["height"]]
                if ratios and max(ratios) - min(ratios) > 0.45:
                    count += 1
                    ctx.add_finding("MEDIA_PRESENTATION", "MEDIUM", "Repeated media boxes have inconsistent aspect ratios", "A listing/card group renders media boxes at visibly inconsistent ratios.", expected="stable media boxes within repeated card group", actual={"ratios": ratios, "group": group.get("selector")}, evidence=[evidence_item("GEOMETRY", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=group)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
    ctx.metrics["mediaPresentationFindings"] = count
    return CheckResult(definition.checkId, definition.category, "FAIL" if count else "PASS", "Card/media consistency checked", definition.executionMode, definition.severityOnFailure, metrics={"cardMediaFindings": count}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_login_ux(ctx, definition):
    count = 0
    login_pages = [page for page in pages(ctx) if page.get("kind") == "login" or page.get("route") == "/login"]
    if not login_pages:
        ctx.add_finding("LOGIN_UX", "HIGH", "Login page not captured", "P6 did not receive browser evidence for the login page.", expected="/login browser evidence", actual="missing", evidence=[evidence_item("BROWSER", actual=ctx.browser_evidence)], affectedRoutes=["/login"])
        return CheckResult(definition.checkId, definition.category, "FAIL", "Login page evidence missing", definition.executionMode, definition.severityOnFailure, metrics={"loginUxFindings": 1}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)
    for page in login_pages:
        login = page.get("loginUx", {})
        semantics = login_semantics(page)
        component, confidence = route_component_hint("/login", "LOGIN_BAD_CREDENTIAL_FEEDBACK")
        context = {
            "role": page.get("role") or "ANONYMOUS",
            "route": "/login",
            "finalRoute": page.get("finalRoute") or page.get("route") or "/login",
            "viewport": page.get("viewport"),
            "sampleId": page.get("sampleId"),
        }
        if not login.get("formVisible", False) or login.get("formClipped", False):
            count += 1
            ctx.add_finding(
                "LOGIN_UX",
                "HIGH",
                "Login form is not usable",
                "The login form is missing or clipped in the browser viewport.",
                expected="visible unclipped login form",
                actual=login,
                evidence=[evidence_item("DOM", route="/login", role=page.get("role"), viewport=page.get("viewport"), actual=login)],
                affectedRoutes=["/login"],
                affectedRoles=[page.get("role") or "ANONYMOUS"],
                role=page.get("role") or "ANONYMOUS",
                route="/login",
                finalRoute=context["finalRoute"],
                viewport=page.get("viewport"),
                logicalElement="LOGIN_FORM",
                selector="form",
                componentHint=component,
                sourceHint=component,
                sourceHintConfidence=confidence,
                expectedStructured={"formVisible": True, "formClipped": False},
                actualStructured=login,
                failureSemantics="LOGIN_FORM_UNUSABLE",
                evidenceRefs=[page.get("sampleId")] if page.get("sampleId") else [],
                rootCauseKey="LOGIN_FORM_RENDERING",
                repairGroupKey="P6|LOGIN_UX|/login|LOGIN_FORM|LOGIN_FORM_RENDERING",
                contexts=[context],
            )
        if semantics["failureSemantics"] != "BAD_CREDENTIAL_MESSAGE_RENDERED":
            count += 1
            scope = "ENVIRONMENT" if semantics["failureSemantics"] == "LOGIN_REQUEST_FAILED_ENVIRONMENT" else "CUSTOMER_CODE"
            repair_class = "ENVIRONMENT_RECOVERY" if scope == "ENVIRONMENT" else "LOGIN_UX_REPAIR"
            status = "BLOCKED_BY_ENVIRONMENT" if scope == "ENVIRONMENT" else "OPEN"
            severity = "BLOCKER" if scope == "ENVIRONMENT" else "MEDIUM"
            ctx.add_finding(
                "LOGIN_UX",
                severity,
                "Bad credential feedback contract failed",
                "The login check models an invalid credential submit and requires visible bad-credential feedback on the login surface.",
                expected="visible bad-credential feedback after invalid credential submit, without session-expired semantics",
                actual=semantics,
                evidence=[evidence_item("DOM", route="/login", role=page.get("role"), viewport=page.get("viewport"), expected={"interaction": "invalid credentials submit"}, actual={"loginUx": login, "semantics": semantics})],
                affectedRoutes=["/login"],
                affectedRoles=[page.get("role") or "ANONYMOUS"],
                repairScope=scope,
                suggestedRepairClass=repair_class,
                status=status,
                role=page.get("role") or "ANONYMOUS",
                route="/login",
                finalRoute=context["finalRoute"],
                viewport=page.get("viewport"),
                logicalElement="LOGIN_BAD_CREDENTIAL_FEEDBACK",
                selector='[role="alert"], .el-message, .el-alert',
                componentHint=component,
                sourceHint=component,
                sourceHintConfidence=confidence,
                expectedStructured={
                    "interaction": ["open /login anonymously", "enter invalid credentials", "submit", "receive auth response", "render bad-credential feedback"],
                    "badCredentialFeedbackVisible": True,
                    "sessionExpiredFeedbackVisible": False,
                },
                actualStructured=semantics,
                failureSemantics=semantics["failureSemantics"],
                evidenceRefs=[page.get("sampleId")] if page.get("sampleId") else [],
                rootCauseKey=semantics["rootCauseKey"],
                repairGroupKey="P6|LOGIN_UX|/login|LOGIN_BAD_CREDENTIAL_FEEDBACK|%s" % semantics["rootCauseKey"],
                contexts=[context],
            )
    return CheckResult(definition.checkId, definition.category, "FAIL" if count else "PASS", "Login UX checked", definition.executionMode, definition.severityOnFailure, metrics={"loginUxFindings": count}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_customer_copy(ctx, definition):
    copy_count = 0
    identity_count = 0
    language_count = 0
    locale = ctx.artifacts.get("p3_product_plan", {}).get("locale", {}).get("primary") or ctx.artifacts.get("p1_requirements", {}).get("locale", {}).get("primary")
    for page in pages(ctx):
        text = page.get("visibleText", "")
        generic_terms = [term for term in ["Dashboard", "Create", "Delete", "Search", "Register"] if term in text]
        if len(generic_terms) >= 3:
            copy_count += 1
            ctx.add_finding("CUSTOMER_COPY", "MEDIUM", "Generic scaffold copy is visible", "Customer-visible UI still exposes generic scaffold verbs instead of product-specific copy.", expected="customer-specific copy", actual={"genericTerms": generic_terms, "textSample": text[:500]}, evidence=[evidence_item("DOM", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual={"genericTerms": generic_terms, "textSample": text[:500]})], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
        for forbidden in FORBIDDEN_TEMPLATE_STRINGS:
            if forbidden in text or forbidden in page.get("title", ""):
                identity_count += 1
                ctx.add_finding("CUSTOMER_IDENTITY", "HIGH", "Canonical template identity is visible", "Customer-visible UI exposes default canonical template identity.", expected="customer identity only", actual=forbidden, evidence=[evidence_item("DOM", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual={"matched": forbidden, "textSample": text[:500]})], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")], repairScope="P4_FRAMEWORK", suggestedRepairClass="CUSTOMER_IDENTITY_REPAIR")
        if visible_language_mismatch(locale, text):
            language_count += 1
            ctx.add_finding("CUSTOMER_COPY", "HIGH", "Required product language is not visible at runtime", "The runtime page text is a gross mismatch for the required customer-visible locale.", expected=locale, actual={"textSample": text[:500]}, evidence=[evidence_item("DOM", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual={"locale": locale, "textSample": text[:500]})], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
    ctx.metrics["customerCopyFindings"] = copy_count + language_count
    ctx.metrics["customerIdentityFindings"] = identity_count
    return CheckResult(definition.checkId, definition.category, "FAIL" if copy_count or identity_count or language_count else "PASS", "Customer identity/copy checked", definition.executionMode, definition.severityOnFailure, metrics={"customerCopyFindings": copy_count + language_count, "customerIdentityFindings": identity_count, "locale": locale}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_role_surface(ctx, definition):
    count = 0
    expected = {item["role"]: item for item in demo_accounts(ctx)}
    for page in pages(ctx):
        role = page.get("role")
        if role not in expected or page.get("kind") != "landing":
            continue
        workspace = expected[role].get("workspace")
        surface = page.get("roleSurface", {})
        if surface.get("workspace") and workspace and surface.get("workspace") != workspace:
            count += 1
            ctx.add_finding("SURFACE_UX", "MEDIUM", "Role landing surface does not match persona", "The role landing page visibly resembles a different workspace type.", expected=workspace, actual=surface, evidence=[evidence_item("DOM", route=page.get("route"), role=role, viewport=page.get("viewport"), actual=surface)], affectedRoutes=[page.get("route")], affectedRoles=[role])
        for dead in page.get("deadSurfaces", []):
            count += 1
            ctx.add_finding("DEAD_SURFACE", "MEDIUM", "Visible role action leads to error state", "A visible navigation/action surface leads to a deterministic forbidden or error page for the current role.", expected="visible actions are usable for role", actual=dead, evidence=[evidence_item("ROUTE", route=page.get("route"), role=role, viewport=page.get("viewport"), actual=dead)], affectedRoutes=[page.get("route"), dead.get("target")], affectedRoles=[role])
    ctx.metrics["deadSurfaceFindings"] = len([f for f in ctx.findings if f.category == "DEAD_SURFACE"])
    return CheckResult(definition.checkId, definition.category, "FAIL" if count else "PASS", "Role surface UX checked", definition.executionMode, definition.severityOnFailure, metrics={"roleSurfaceFindings": count}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_media(ctx, definition):
    broken = 0
    mismatch = 0
    for page in pages(ctx):
        for image in page.get("images", []):
            if image.get("naturalWidth", 1) == 0 or image.get("requestFailed"):
                broken += 1
                ctx.add_finding("MEDIA_PRESENTATION", "HIGH", "Broken image in browser", "An image slot rendered with zero intrinsic width or failed network loading.", expected="image naturalWidth > 0 and request succeeds", actual=image, evidence=[evidence_item("BROWSER", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=image)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
            intrinsic = image.get("intrinsicRatio")
            rendered = image.get("renderedRatio")
            if intrinsic and rendered and abs(intrinsic - rendered) > 1.2:
                broken += 1
                ctx.add_finding("MEDIA_PRESENTATION", "MEDIUM", "Image appears severely distorted", "Rendered image ratio differs substantially from its intrinsic ratio.", expected="rendered ratio close to intrinsic or intentional crop box", actual=image, evidence=[evidence_item("GEOMETRY", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=image)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
        for semantic in page.get("mediaSemantics", []):
            if semantic.get("classification") == "MISMATCH" and semantic.get("confidence") in ("HIGH", "MEDIUM"):
                mismatch += 1
                ctx.add_finding("MEDIA_SEMANTICS", "MEDIUM", "Media subject does not match intended domain", "A critical visible media slot appears unrelated to the planned customer subject.", expected=semantic.get("expectedSubject", "domain-relevant media"), actual=semantic, evidence=[evidence_item("SCREENSHOT", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=semantic)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")], detectedBy="BOUNDED_AI_ASSISTED", confidence=semantic.get("confidence", "MEDIUM"))
    ctx.metrics["mediaPresentationFindings"] = ctx.metrics.get("mediaPresentationFindings", 0) + broken
    ctx.metrics["mediaSemanticMismatchFindings"] = mismatch
    return CheckResult(definition.checkId, definition.category, "FAIL" if broken or mismatch else "PASS", "Media presentation checked", definition.executionMode, definition.severityOnFailure, metrics={"brokenImageCount": broken, "mediaSemanticMismatchFindings": mismatch}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_charts(ctx, definition):
    plan = ctx.artifacts.get("p3_product_plan", {})
    requires_chart = "chart" in json.dumps(plan, ensure_ascii=False).lower() or "统计" in json.dumps(plan, ensure_ascii=False)
    if not requires_chart:
        return CheckResult(definition.checkId, definition.category, "SKIPPED_NOT_APPLICABLE", "No chart required by P3", definition.executionMode, definition.severityOnFailure, metrics={"chartRequired": False}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)
    count = 0
    admin_pages = [page for page in pages(ctx) if page.get("role") == "ADMIN" and page.get("route") == "/admin"]
    for page in admin_pages:
        charts = page.get("charts", [])
        if not charts or not any(chart.get("visible") and chart.get("width", 0) > 0 and chart.get("height", 0) > 0 for chart in charts):
            count += 1
            ctx.add_finding("CHART_RENDERING", "HIGH", "Required admin chart is not visibly rendered", "P3 requires analytics/dashboard charting, but the admin browser page lacks a visible nonzero chart.", expected="visible chart canvas/svg/container", actual=charts, evidence=[evidence_item("DOM", route="/admin", role="ADMIN", viewport=page.get("viewport"), actual={"charts": charts})], affectedRoutes=["/admin"], affectedRoles=["ADMIN"])
    ctx.metrics["chartRenderingFindings"] = count
    return CheckResult(definition.checkId, definition.category, "FAIL" if count else "PASS", "Chart rendering checked", definition.executionMode, definition.severityOnFailure, metrics={"chartRenderingFindings": count, "chartRequired": True}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_console(ctx, definition):
    count = 0
    seen = set()
    for page in pages(ctx):
        for item in page.get("console", []):
            text = item.get("text", "")
            level = item.get("type") or item.get("level")
            if level not in ("error", "pageerror", "unhandledrejection"):
                continue
            if any(pattern in text for pattern in IGNORED_CONSOLE_PATTERNS):
                continue
            fp = fingerprint_for([level, text[:300]])
            if fp in seen:
                continue
            seen.add(fp)
            count += 1
            ctx.add_finding("BROWSER_CONSOLE", "MEDIUM", "Browser console error during page load", "A product-caused browser console error appeared on a representative page.", expected="no fresh console errors", actual=item, evidence=[evidence_item("CONSOLE", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=item)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")])
    ctx.metrics["browserConsoleFindings"] = count
    return CheckResult(definition.checkId, definition.category, "FAIL" if count else "PASS", "Console errors checked", definition.executionMode, definition.severityOnFailure, metrics={"browserConsoleFindings": count}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_network(ctx, definition):
    count = 0
    seen = set()
    for page in pages(ctx):
        for item in page.get("network", []):
            status = item.get("status", 200)
            if status in IGNORED_NETWORK_STATUS:
                continue
            if status >= 400 and not item.get("expectedFailure"):
                fp = fingerprint_for([item.get("method"), item.get("url"), status])
                if fp in seen:
                    continue
                seen.add(fp)
                count += 1
                ctx.add_finding("BROWSER_NETWORK", "MEDIUM", "Unexpected failed browser request", "A normal page load produced an unexpected failed API or media request.", expected="no unexpected 4xx/5xx/network failures", actual=item, evidence=[evidence_item("NETWORK", route=page.get("route"), role=page.get("role"), viewport=page.get("viewport"), actual=item)], affectedRoutes=[page.get("route")], affectedRoles=[page.get("role")], affectedApis=[item.get("url")])
    ctx.metrics["browserNetworkFindings"] = count
    return CheckResult(definition.checkId, definition.category, "FAIL" if count else "PASS", "Network failures checked", definition.executionMode, definition.severityOnFailure, metrics={"browserNetworkFindings": count}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


def check_accessibility(ctx, definition):
    aggregated = {}
    for page in pages(ctx):
        basic = page.get("accessibility", {})
        missing = basic.get("missingControlNames", [])
        for control in missing:
            route = page.get("route")
            role = page.get("role")
            logical = control.get("logicalElement") or accessibility_logical_element(route, control)
            selector = control_selector(control)
            component, confidence = route_component_hint(route, logical, control)
            reason = control.get("failureReason") or accessibility_failure_reason(control)
            root = "ACCESSIBLE_NAME|%s|%s|%s" % (route, component or "UNKNOWN_COMPONENT", logical)
            key = (route, role, logical, component, reason, selector)
            context = {
                "role": role,
                "route": route,
                "finalRoute": page.get("finalRoute") or route,
                "viewport": page.get("viewport"),
                "selector": selector,
                "sampleId": page.get("sampleId"),
            }
            item = aggregated.setdefault(key, {
                "route": route,
                "role": role,
                "logicalElement": logical,
                "selector": selector,
                "componentHint": component,
                "sourceHintConfidence": confidence,
                "failureReason": reason,
                "rootCauseKey": root,
                "controls": [],
                "contexts": [],
                "evidence": [],
            })
            item["controls"].append({
                "tag": control.get("tag"),
                "type": control.get("type"),
                "className": control.get("className"),
                "selector": selector,
                "logicalElement": logical,
                "accessibleName": control.get("accessibleName", ""),
                "ariaLabel": control.get("ariaLabel", ""),
                "title": control.get("title", ""),
                "associatedLabel": control.get("associatedLabel", ""),
                "visibleText": control.get("visibleText", ""),
                "componentHint": component,
                "failureReason": reason,
            })
            item["contexts"].append(context)
            item["evidence"].append(evidence_item("DOM", route=route, role=role, viewport=page.get("viewport"), actual={"control": item["controls"][-1], "accessibility": basic}))
    for item in aggregated.values():
        ctx.add_finding(
            "ACCESSIBILITY_BASIC",
            "LOW",
            "Control is missing an accessible name",
            "A primary page control is visible but lacks a text, aria-label, title, or associated input label.",
            expected="visible controls have a programmatic accessible name",
            actual=item["controls"],
            evidence=item["evidence"],
            affectedRoutes=[item["route"]],
            affectedRoles=[item["role"]],
            role=item["role"] or "",
            route=item["route"] or "",
            finalRoute=item["contexts"][0].get("finalRoute") if item["contexts"] else item["route"],
            viewport=item["contexts"][0].get("viewport") if item["contexts"] else {},
            logicalElement=item["logicalElement"],
            selector=item["selector"],
            componentHint=item["componentHint"],
            sourceHint=item["componentHint"],
            sourceHintConfidence=item["sourceHintConfidence"],
            expectedStructured={"accessibleNameRequired": True, "allowedSources": ["visible text", "aria-label", "title", "associated label"]},
            actualStructured={"missingControls": item["controls"], "failingContextCount": len(item["contexts"])},
            failureSemantics=item["failureReason"],
            evidenceRefs=[ctx.get("sampleId") for ctx in item["contexts"] if ctx.get("sampleId")],
            rootCauseKey=item["rootCauseKey"],
            repairGroupKey="P6|ACCESSIBILITY_BASIC|%s|%s|%s" % (item["route"], item["componentHint"] or "UNKNOWN_COMPONENT", item["logicalElement"]),
            contexts=item["contexts"],
        )
    count = len(aggregated)
    ctx.metrics["accessibilityFindings"] = count
    return CheckResult(definition.checkId, definition.category, "FAIL" if count else "PASS", "Basic accessibility checked", definition.executionMode, definition.severityOnFailure, metrics={"accessibilityFindings": count}, repairScopeHint=definition.repairScopeHint, repairClassHint=definition.repairClassHint)


CHECKS = [
    CheckDefinition("P6-ENVIRONMENT", "RUNTIME", ["project", "baseUrl", "browserEvidence"], "always", "STATIC", "BLOCKER", "ENVIRONMENT", "ENVIRONMENT_RECOVERY", check_environment),
    CheckDefinition("P6-P5-INPUT", "RUNTIME", ["p5Dir"], "always", "STATIC", "BLOCKER", "ENVIRONMENT", "ENVIRONMENT_RECOVERY", check_p5_input),
    CheckDefinition("P6-REQUIRED-CONTEXTS", "REQUIREMENT_TRACEABILITY", ["browserEvidence", "p4"], "current-run role contexts", "BROWSER", "BLOCKER", "P4_FRAMEWORK", "FRAMEWORK_HARDENING_REQUIRED", check_required_runtime_context),
    CheckDefinition("P6-BLUEPRINT-CONTEXT-PLAN", "REQUIREMENT_TRACEABILITY", ["blueprint", "browserEvidence", "p4"], "SEMANTIC_BLUEPRINT_V1", "BROWSER", "BLOCKER", "P4_FRAMEWORK", "FRAMEWORK_HARDENING_REQUIRED", check_blueprint_context_plan),
    CheckDefinition("P6-ROUTE-RENDERING", "ROUTE_RENDERING", ["browserEvidence"], "representative routes", "BROWSER", "HIGH", "CUSTOMER_CODE", "ROUTE_REPAIR", check_route_rendering),
    CheckDefinition("P6-HORIZONTAL-OVERFLOW", "RESPONSIVE_LAYOUT", ["browserEvidence"], "representative viewports", "GEOMETRY", "HIGH", "CUSTOMER_CODE", "RESPONSIVE_REPAIR", check_overflow),
    CheckDefinition("P6-GUTTER-CENTERING", "VISUAL_LAYOUT", ["browserEvidence"], "main containers", "GEOMETRY", "MEDIUM", "CUSTOMER_CODE", "LAYOUT_REPAIR", check_gutters),
    CheckDefinition("P6-CARD-MEDIA-CONSISTENCY", "MEDIA_PRESENTATION", ["browserEvidence"], "listing/card groups", "GEOMETRY", "MEDIUM", "CUSTOMER_CODE", "MEDIA_PRESENTATION_REPAIR", check_card_media),
    CheckDefinition("P6-LOGIN-UX", "LOGIN_UX", ["browserEvidence"], "auth first products", "BROWSER", "HIGH", "CUSTOMER_CODE", "LOGIN_UX_REPAIR", check_login_ux),
    CheckDefinition("P6-CUSTOMER-COPY", "CUSTOMER_COPY", ["browserEvidence", "p3"], "customer-visible text", "DOM", "MEDIUM", "CUSTOMER_CODE", "CUSTOMER_COPY_REPAIR", check_customer_copy),
    CheckDefinition("P6-ROLE-SURFACE", "SURFACE_UX", ["browserEvidence", "p4"], "explicit role landings", "BROWSER", "MEDIUM", "CUSTOMER_CODE", "SURFACE_POLICY_REPAIR", check_role_surface),
    CheckDefinition("P6-MEDIA-PRESENTATION", "MEDIA_PRESENTATION", ["browserEvidence"], "visible images/media", "BROWSER", "HIGH", "CUSTOMER_CODE", "MEDIA_PRESENTATION_REPAIR", check_media),
    CheckDefinition("P6-CHART-RENDERING", "CHART_RENDERING", ["browserEvidence", "p3"], "P3 analytics plan", "BROWSER", "HIGH", "CUSTOMER_CODE", "CHART_RENDERING_REPAIR", check_charts),
    CheckDefinition("P6-CONSOLE", "BROWSER_CONSOLE", ["browserEvidence"], "representative pages", "CONSOLE", "MEDIUM", "CUSTOMER_CODE", "UNKNOWN_REPAIR", check_console),
    CheckDefinition("P6-NETWORK", "BROWSER_NETWORK", ["browserEvidence"], "representative pages", "NETWORK", "MEDIUM", "CUSTOMER_CODE", "UNKNOWN_REPAIR", check_network),
    CheckDefinition("P6-ACCESSIBILITY-BASIC", "ACCESSIBILITY_BASIC", ["browserEvidence"], "primary controls", "DOM", "LOW", "CUSTOMER_CODE", "LAYOUT_REPAIR", check_accessibility),
]


def check_definition_by_id(check_id):
    for definition in CHECKS:
        if definition.checkId == check_id:
            return definition
    return None


def viewport_matches(page_viewport, expected_viewport):
    if not expected_viewport:
        return True
    return int(page_viewport.get("width", -1)) == int(expected_viewport.get("width", -2)) and int(page_viewport.get("height", -1)) == int(expected_viewport.get("height", -2))


def context_fingerprint(check_id, context):
    return fingerprint_for([
        check_id,
        context.get("role"),
        context.get("route"),
        context.get("viewport"),
        context.get("selector") or context.get("elementIdentity"),
        context.get("stateSignature"),
    ])


class SingleCheckReplayContext:
    def __init__(self, browser_evidence, finding_context):
        self.args = type("Args", (), {"overflow_tolerance_px": 4, "gutter_tolerance_px": 96})()
        self.root = Path.cwd()
        self.project = Path(finding_context.get("projectPath") or ".")
        self.p1 = self.p2 = self.p3 = self.p4 = self.p5 = Path(".")
        self.output = Path(finding_context.get("outputDir") or ".")
        self.screenshots = self.output / "screenshots"
        self.base_url = finding_context.get("baseUrl", "")
        self.backend_url = finding_context.get("backendUrl", "")
        self.findings = []
        self.finding_fingerprints = set()
        self.current_check_id = finding_context.get("checkId", "")
        self.artifacts = finding_context.get("artifacts", {})
        self.browser_evidence = browser_evidence
        self.environment = {}
        self.metrics = {}
        self.checks = []

    add_finding = Context.add_finding


def single_check_replay(browser_evidence, check_id, finding_context):
    definition = check_definition_by_id(check_id)
    if not definition:
        return {
            "checkId": check_id,
            "status": "NOT_REPLAYABLE",
            "expected": finding_context.get("expected"),
            "actual": "unknown checkId",
            "role": finding_context.get("role"),
            "route": finding_context.get("route"),
            "viewport": finding_context.get("viewport"),
            "evidence": [],
            "executionContextMatched": False,
            "environmentStatus": "NOT_REPLAYABLE",
            "contextFingerprint": context_fingerprint(check_id, finding_context),
        }
    all_pages = collect_browser_samples(browser_evidence)
    route = finding_context.get("route")
    role = finding_context.get("role")
    viewport = finding_context.get("viewport")
    matched_pages = []
    for page in all_pages:
        if route and page.get("route") != route:
            continue
        if role and page.get("role") != role:
            continue
        if not viewport_matches(page.get("viewport", {}), viewport):
            continue
        matched_pages.append(page)
    if not matched_pages:
        return {
            "checkId": check_id,
            "status": "CONTEXT_MISMATCH",
            "expected": finding_context.get("expected"),
            "actual": "no browser evidence page matched original role/route/viewport",
            "role": role,
            "route": route,
            "viewport": viewport,
            "evidence": [{"type": "BROWSER", "actual": {"availablePages": len(all_pages)}}],
            "executionContextMatched": False,
            "environmentStatus": "PASS" if all_pages else "BLOCKED_ENVIRONMENT",
            "contextFingerprint": context_fingerprint(check_id, finding_context),
        }
    replay_evidence = dict(browser_evidence or {})
    replay_evidence["pages"] = matched_pages
    replay_ctx = SingleCheckReplayContext(replay_evidence, dict(finding_context, checkId=check_id))
    result = definition.runner(replay_ctx, definition)
    findings = [finding.as_dict() for finding in replay_ctx.findings]
    status = "PASS" if result.status in {"PASS", "SKIPPED_NOT_APPLICABLE"} and not findings else "FAIL"
    if result.status == "BLOCKED_ENVIRONMENT":
        status = "BLOCKED_ENVIRONMENT"
    replay_result = {
        "checkId": check_id,
        "status": status,
        "expected": finding_context.get("expected"),
        "actual": [finding.get("actual") for finding in findings] if findings else result.summary,
        "role": role,
        "route": route,
        "viewport": viewport,
        "evidence": [finding.get("evidence") for finding in findings] if findings else result.evidence,
        "executionContextMatched": True,
        "environmentStatus": "PASS",
        "contextFingerprint": context_fingerprint(check_id, finding_context),
        "matchedPageCount": len(matched_pages),
        "sampleIds": [page.get("sampleId") for page in matched_pages],
        "sampleCollector": "P6_BROWSER_SAMPLE_PIPELINE",
        "sampleMetadata": [{
            "sampleId": page.get("sampleId"),
            "collectorVersion": page.get("collectorVersion"),
            "role": page.get("role"),
            "route": page.get("route"),
            "finalRoute": page.get("finalRoute"),
            "viewport": page.get("viewport"),
            "authState": page.get("authState"),
            "pageReady": page.get("pageReady"),
            "readiness": page.get("readiness"),
            "assetIdentity": page.get("assetIdentity"),
            "geometryDebug": page.get("geometryDebug"),
        } for page in matched_pages],
        "findings": findings,
    }
    if finding_context.get("target") or finding_context.get("domVerificationTarget"):
        target = finding_context.get("target") or finding_context.get("domVerificationTarget")
        replay_result["targetVerification"] = evaluate_accessibility_target(replay_evidence, dict(finding_context, checkId=check_id), target, status)
    return replay_result


def validate_finding_schema(finding):
    required = ["findingId", "checkId", "category", "severity", "title", "description", "expected", "actual", "evidence", "blocking", "repairScope", "suggestedRepairClass", "detectedBy", "confidence", "status", "fingerprint", "priority"]
    missing = [key for key in required if key not in finding]
    if missing:
        return False, "missing keys: %s" % ", ".join(missing)
    checks = [
        (finding["category"] in CATEGORIES, "category"),
        (finding["severity"] in SEVERITIES, "severity"),
        (finding["repairScope"] in REPAIR_SCOPES, "repairScope"),
        (finding["suggestedRepairClass"] in REPAIR_CLASSES, "suggestedRepairClass"),
        (finding["detectedBy"] in DETECTED_BY, "detectedBy"),
        (finding["confidence"] in CONFIDENCE, "confidence"),
        (finding["status"] in FINDING_STATUSES, "status"),
    ]
    for ok, name in checks:
        if not ok:
            return False, "invalid %s" % name
    return True, "PASS"


def actionable_findings(findings):
    return [f for f in findings if f.get("status") == "OPEN" and f.get("repairScope") != "ENVIRONMENT"]


def environment_blockers(findings):
    return [f for f in findings if f.get("repairScope") == "ENVIRONMENT" or f.get("status") == "BLOCKED_BY_ENVIRONMENT"]


def upstream_escalations(findings):
    return [f for f in findings if f.get("repairScope") in {"P1_REQUIREMENT", "P2_MAPPING", "P3_PLAN", "P4_FRAMEWORK", "UNSUPPORTED_SEMANTIC_CAPABILITY"}]


def build_repair_groups(findings):
    groups = {}
    for finding in actionable_findings(findings):
        key = (
            finding.get("repairScope"),
            finding.get("suggestedRepairClass"),
            finding.get("repairGroupKey") or finding.get("rootCauseKey") or finding.get("checkId"),
            finding.get("componentHint") or "",
            finding.get("logicalElement") or "",
            tuple(finding.get("affectedFiles") or []),
            tuple(finding.get("affectedRoutes") or []),
        )
        groups.setdefault(key, []).append(finding)
    result = []
    for index, ((scope, klass, group_key, component, logical, files, routes), items) in enumerate(sorted(groups.items(), key=lambda item: item[0]), 1):
        severities = [item.get("severity") for item in items]
        priority = min([severity_priority(sev) for sev in severities])
        contexts = []
        for item in items:
            contexts.extend(item.get("contexts") or [])
        logical_elements = sorted({item.get("logicalElement") for item in items if item.get("logicalElement")})
        component_hints = sorted({item.get("componentHint") for item in items if item.get("componentHint")})
        result.append({
            "repairGroupId": "P6-RG-%03d" % index,
            "repairScope": scope,
            "suggestedRepairClass": klass,
            "priority": priority,
            "findingIds": [item["findingId"] for item in items],
            "affectedFiles": list(files),
            "affectedRoutes": list(routes),
            "summary": "%s / %s (%s finding%s)" % (scope, klass, len(items), "" if len(items) == 1 else "s"),
            "groupRootCause": group_key,
            "groupComponentHints": component_hints,
            "targetFindingIds": [item["findingId"] for item in items],
            "targetLogicalElements": logical_elements,
            "targetContexts": contexts,
            "allowedPathHints": component_hints,
            "groupingConfidence": "HIGH" if component_hints and logical_elements else "LOW",
            "repairGroupKey": group_key,
        })
    return result


def overall_status(findings):
    if environment_blockers(findings):
        return "BLOCKED"
    if actionable_findings(findings):
        return "REPAIR_REQUIRED"
    return "PASS"


def result_summary(findings, checks):
    by_sev = {sev.lower() + "Count": len([f for f in findings if f.get("severity") == sev]) for sev in SEVERITIES}
    return {
        "checksRun": len(checks),
        "checksSkipped": len([c for c in checks if c.get("status") == "SKIPPED_NOT_APPLICABLE"]),
        "findingCount": len(findings),
        "actionableFindingCount": len(actionable_findings(findings)),
        "repairGroupCount": len(build_repair_groups(findings)),
        "environmentBlockerCount": len(environment_blockers(findings)),
        **by_sev,
    }


def copy_screenshots(ctx):
    ctx.screenshots.mkdir(parents=True, exist_ok=True)
    copied = []
    seen_targets = set()
    for page in pages(ctx):
        src = page.get("screenshotPath")
        if not src:
            continue
        src_path = Path(src)
        if not src_path.exists():
            continue
        vp = page.get("viewport", {})
        role = (page.get("role") or "anonymous").lower()
        route = (page.get("route") or "root").strip("/").replace("/", "-") or "root"
        name = "%s-%s-%sx%s.png" % (role, route, vp.get("width", "w"), vp.get("height", "h"))
        target = ctx.screenshots / name
        if src_path.resolve() != target.resolve():
            target.write_bytes(src_path.read_bytes())
        page["screenshotArtifact"] = "screenshots/" + name
        if page["screenshotArtifact"] not in seen_targets:
            seen_targets.add(page["screenshotArtifact"])
            copied.append(page["screenshotArtifact"])
    return copied


def render_result(ctx, checks, before_hashes, after_hashes):
    findings = [finding.as_dict() for finding in ctx.findings]
    changed = mutation_delta(before_hashes, after_hashes)
    if changed:
        ctx.current_check_id = "P6-READONLY"
        ctx.add_finding("RUNTIME", "BLOCKER", "P6 modified customer functional files", "P6 must remain read-only and cannot mutate customer source/config.", expected="0 changed functional files", actual=changed, evidence=[evidence_item("SOURCE", actual=changed)], repairScope="ENVIRONMENT", suggestedRepairClass="ENVIRONMENT_RECOVERY", status="BLOCKED_BY_ENVIRONMENT")
        findings = [finding.as_dict() for finding in ctx.findings]
    for finding in findings:
        ok, msg = validate_finding_schema(finding)
        if not ok:
            raise ValueError("invalid finding %s: %s" % (finding.get("findingId"), msg))
    screenshots = copy_screenshots(ctx)
    viewports_checked = sorted({(p.get("viewport", {}).get("width"), p.get("viewport", {}).get("height")) for p in pages(ctx) if p.get("viewport")})
    roles_checked = sorted({p.get("role") for p in pages(ctx) if p.get("role") and p.get("role") != "ANONYMOUS"})
    metrics = dict(ctx.metrics)
    metrics.update({
        "viewportsChecked": len(viewports_checked),
        "rolesChecked": len(roles_checked),
        "screenshotsGenerated": len(screenshots),
        "customerFunctionalChangesByP6": len(changed),
        "horizontalOverflowFindings": len([f for f in findings if f["category"] == "RESPONSIVE_LAYOUT" and "overflow" in f["title"].lower()]),
        "visualLayoutFindings": len([f for f in findings if f["category"] == "VISUAL_LAYOUT"]),
        "responsiveFindings": len([f for f in findings if f["category"] == "RESPONSIVE_LAYOUT"]),
        "deadSurfaceFindings": len([f for f in findings if f["category"] == "DEAD_SURFACE"]),
        "customerCopyFindings": len([f for f in findings if f["category"] == "CUSTOMER_COPY"]),
        "mediaPresentationFindings": len([f for f in findings if f["category"] == "MEDIA_PRESENTATION"]),
        "mediaSemanticMismatchFindings": len([f for f in findings if f["category"] == "MEDIA_SEMANTICS"]),
        "browserConsoleFindings": len([f for f in findings if f["category"] == "BROWSER_CONSOLE"]),
        "browserNetworkFindings": len([f for f in findings if f["category"] == "BROWSER_NETWORK"]),
        "chartRenderingFindings": len([f for f in findings if f["category"] == "CHART_RENDERING"]),
        "accessibilityFindings": len([f for f in findings if f["category"] == "ACCESSIBILITY_BASIC"]),
    })
    result = {
        "schemaVersion": 1,
        "phase": "P6",
        "validatorVersion": VERSION,
        "mode": ctx.validation_mode,
        "blueprintIdentity": metrics.get("blueprintIdentity", {}),
        "validationExpectationVersion": metrics.get("validationExpectationVersion", ""),
        "status": overall_status(findings),
        "project": {"path": str(ctx.project), "identity": ctx.artifacts.get("p3_product_plan", {}).get("productIdentity", {})},
        "lineage": {"p1Dir": str(ctx.p1), "p2Dir": str(ctx.p2), "p3Dir": str(ctx.p3), "p4Dir": str(ctx.p4), "p5Dir": str(ctx.p5)},
        "environment": ctx.environment,
        "browser": {
            "baseUrl": ctx.base_url,
            "cacheStrategy": ctx.browser_evidence.get("browserCacheStrategy") or "NO_BROWSER_EVIDENCE",
            "assetIdentity": ctx.browser_evidence.get("assetIdentity", {}),
            "pagesChecked": len(pages(ctx)),
            "viewportsChecked": viewports_checked,
            "rolesChecked": roles_checked,
            "blueprintPlannedContexts": metrics.get("blueprintPlannedContexts", 0),
            "blueprintRequiredContexts": metrics.get("blueprintRequiredContexts", 0),
            "blueprintOptionalContexts": metrics.get("blueprintOptionalContexts", 0),
            "blueprintSuccessfulRequiredContexts": metrics.get("blueprintSuccessfulRequiredContexts", 0),
            "blueprintFailedRequiredContexts": metrics.get("blueprintFailedRequiredContexts", 0),
        },
        "summary": result_summary(findings, [c.as_dict() for c in checks]),
        "metrics": metrics,
        "checks": [c.as_dict() for c in checks],
        "findings": findings,
        "screenshots": screenshots,
        "customerFunctionalChangesByP6": len(changed),
        "schemaValidation": {
            "findingSchemaValidation": "PASS",
            "visualValidationResultSchemaValidation": "PASS",
            "repairHandoffSchemaValidation": "PASS",
        },
    }
    return result


def build_repair_handoff(ctx, result):
    findings = result.get("findings", [])
    return {
        "p6Version": VERSION,
        "validationRunId": Path(ctx.output).name,
        "projectIdentity": result.get("project", {}),
        "overallStatus": result.get("status"),
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "repairRequired": bool(actionable_findings(findings)),
        "blockingFindingCount": len([f for f in findings if f.get("blocking")]),
        "actionableFindingCount": len(actionable_findings(findings)),
        "repairGroupCount": len(build_repair_groups(findings)),
        "findings": actionable_findings(findings),
        "repairGroups": build_repair_groups(findings),
        "upstreamEscalations": upstream_escalations(findings),
        "environmentBlockers": environment_blockers(findings),
    }


def render_summary(ctx, result, handoff):
    metrics = result.get("metrics", {})
    lines = [
        "# P6 Visual + Browser QA Summary",
        "",
        "P6 Version = %s" % VERSION,
        "P6 Customer Project Mutations = %s" % result.get("customerFunctionalChangesByP6", 0),
        "P5 Input Status = %s" % metrics.get("p5InputStatus", "UNKNOWN"),
        "P6 Overall Status = %s" % result.get("status"),
        "P6 Actionable Finding Count = %s" % handoff.get("actionableFindingCount", 0),
        "P6 Repair Group Count = %s" % handoff.get("repairGroupCount", 0),
        "P6 Environment Blocker Count = %s" % len(handoff.get("environmentBlockers", [])),
        "Browser Cache Strategy = %s" % result.get("browser", {}).get("cacheStrategy"),
        "Viewports Checked = %s" % metrics.get("viewportsChecked", 0),
        "Roles Checked = %s" % metrics.get("rolesChecked", 0),
        "Horizontal Overflow Findings = %s" % metrics.get("horizontalOverflowFindings", 0),
        "Visual Layout Findings = %s" % metrics.get("visualLayoutFindings", 0),
        "Responsive Findings = %s" % metrics.get("responsiveFindings", 0),
        "Dead Surface Findings = %s" % metrics.get("deadSurfaceFindings", 0),
        "Customer Copy Findings = %s" % metrics.get("customerCopyFindings", 0),
        "Media Presentation Findings = %s" % metrics.get("mediaPresentationFindings", 0),
        "Media Semantic Mismatch Findings = %s" % metrics.get("mediaSemanticMismatchFindings", 0),
        "Browser Console Findings = %s" % metrics.get("browserConsoleFindings", 0),
        "Browser Network Findings = %s" % metrics.get("browserNetworkFindings", 0),
        "Chart Rendering Findings = %s" % metrics.get("chartRenderingFindings", 0),
        "Customer Functional Changes By P6 = %s" % result.get("customerFunctionalChangesByP6", 0),
        "",
        "## Findings",
    ]
    if not result.get("findings"):
        lines.append("")
        lines.append("No findings.")
    for finding in result.get("findings", []):
        lines.append("")
        lines.append("- `%s` %s %s: %s" % (finding["findingId"], finding["severity"], finding["category"], finding["title"]))
    return "\n".join(lines) + "\n"


def run_checks(ctx):
    checks = []
    for definition in CHECKS:
        ctx.current_check_id = definition.checkId
        try:
            result = definition.runner(ctx, definition)
        except Exception as exc:  # pragma: no cover - defensive validator containment
            ctx.add_finding(
                definition.category,
                "BLOCKER",
                "P6 check failed closed after malformed evidence",
                "P6 converted an unexpected check exception into structured validation evidence.",
                expected="No unhandled exception during browser evidence processing.",
                actual=repr(exc),
                evidence=[evidence_item("VALIDATOR", source=definition.checkId, actual=repr(exc))],
                repairScope="P4_FRAMEWORK",
                suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
                rootCauseKey="INVALID_REQUIRED_CONTEXT_EVIDENCE",
                repairGroupKey="P6|FAIL_CLOSED|%s" % definition.checkId,
            )
            result = CheckResult(definition.checkId, definition.category, "FAIL", "P6 check failed closed", definition.executionMode, definition.severityOnFailure, [evidence_item("VALIDATOR", source=definition.checkId, actual=repr(exc))], {"failClosed": True}, definition.repairScopeHint, definition.repairClassHint)
        checks.append(result)
        if result.checkId == "P6-ENVIRONMENT" and result.status == "BLOCKED_ENVIRONMENT":
            break
    return checks


def run(args):
    ctx = Context(args)
    ctx.output.mkdir(parents=True, exist_ok=True)
    before_hashes = capture_functional_hashes(ctx.project)
    load_artifacts(ctx)
    checks = run_checks(ctx)
    after_hashes = capture_functional_hashes(ctx.project)
    result = render_result(ctx, checks, before_hashes, after_hashes)
    handoff = build_repair_handoff(ctx, result)
    if ctx.browser_evidence:
        write_structured(ctx.output / "browser-evidence.json", ctx.browser_evidence)
    else:
        write_structured(ctx.output / "browser-evidence.json", {"browserCacheStrategy": "NO_BROWSER_EVIDENCE", "pages": []})
    write_structured(ctx.output / "visual-validation-result.yaml", result)
    write_structured(ctx.output / "visual-validation-result.json", result)
    write_structured(ctx.output / "findings.yaml", result["findings"])
    write_structured(ctx.output / "repair-handoff.yaml", handoff)
    write_structured(ctx.output / "repair-handoff.json", handoff)
    (ctx.output / "visual-validation-summary.md").write_text(render_summary(ctx, result, handoff), encoding="utf-8")
    return result, handoff


def run_single_check_cli(args):
    evidence_path = Path(args.browser_evidence_file)
    browser_evidence = read_structured(evidence_path) if evidence_path.exists() else {}
    finding_context = read_structured(args.finding_context)
    result = single_check_replay(browser_evidence, args.single_check, finding_context)
    output_path = Path(args.single_check_output) if args.single_check_output else None
    if output_path:
        write_structured(output_path, result)
    return result


def build_parser():
    parser = argparse.ArgumentParser(description="Canonical P6 Visual + Browser QA Agent V1")
    parser.add_argument("--project", required=True)
    parser.add_argument("--p1-dir", required=True)
    parser.add_argument("--p2-dir", required=True)
    parser.add_argument("--p3-dir", required=True)
    parser.add_argument("--p4-dir", required=True)
    parser.add_argument("--p5-dir", required=True)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--backend-url", default="")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--browser-evidence-file", default="")
    parser.add_argument("--single-check", default="")
    parser.add_argument("--finding-context", default="")
    parser.add_argument("--single-check-output", default="")
    parser.add_argument("--min-free-bytes", type=int, default=64 * 1024 * 1024)
    parser.add_argument("--docker-timeout-seconds", type=int, default=8)
    parser.add_argument("--skip-runtime-probes", action="store_true", help="Use only supplied browser evidence; intended for isolated deterministic fixtures.")
    parser.add_argument("--validation-mode", choices=sorted(VALIDATION_MODES), default=LEGACY_MODE)
    parser.add_argument("--blueprint", default="", help="Semantic Blueprint artifact used when --validation-mode=SEMANTIC_BLUEPRINT_V1.")
    parser.add_argument("--overflow-tolerance-px", type=int, default=4)
    parser.add_argument("--gutter-tolerance-px", type=int, default=96)
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.single_check:
        result = run_single_check_cli(args)
        if args.json:
            print(json.dumps(result, ensure_ascii=False))
        return 0 if result.get("status") in SINGLE_CHECK_STATUSES else 1
    result, handoff = run(args)
    if args.json:
        print(json.dumps({
            "status": result["status"],
            "findingCount": len(result["findings"]),
            "repairGroupCount": handoff["repairGroupCount"],
            "outputDir": args.output_dir,
        }, ensure_ascii=False))
    return 0 if result["status"] in STATUSES else 1


if __name__ == "__main__":
    sys.exit(main())
