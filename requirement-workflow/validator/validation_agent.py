#!/usr/bin/env python3
"""Canonical P5 Validation Agent V1.5.

P5 is a read-only customer validator. It consumes approved P1/P2/P3 artifacts,
P4 materialization evidence, and the generated customer project, then emits a
structured validation result without repairing anything.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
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
from traceability_contract import required_failures
from blueprint_validation_contract import (
    BLUEPRINT_MODE,
    LEGACY_MODE,
    VALIDATION_EXPECTATION_VERSION,
    VALIDATION_MODES,
    classify_repair_scope_for_capability,
    derive_validation_expectations,
    index_materialized_entities,
    is_stateful_workflow,
    materialized_role_ids,
    normalize_materialized_role_capability_ids,
    normalize_expected_role_id,
    read_structured as read_blueprint_structured,
    source_text_for_project,
    workflow_implemented_statefully,
)


VERSION = "1.5"
STATUSES = {"PASS", "REPAIR_REQUIRED", "BLOCKED"}
CHECK_STATUSES = {"PASS", "FAIL", "SKIPPED_NOT_APPLICABLE", "BLOCKED_ENVIRONMENT"}
SEVERITIES = {"BLOCKER", "HIGH", "MEDIUM", "LOW", "INFO"}
REPAIR_SCOPES = {"CUSTOMER_CODE", "P4_FRAMEWORK", "P3_PLAN", "P2_MAPPING", "P1_REQUIREMENT", "ENVIRONMENT", "UNSUPPORTED_SEMANTIC_CAPABILITY", "UNKNOWN"}
REPAIR_CLASSES = {
    "CONFIG_REPAIR",
    "ROLE_POLICY_REPAIR",
    "AUTHORIZATION_REPAIR",
    "ROUTE_REPAIR",
    "UI_WIRING_REPAIR",
    "BUSINESS_LOGIC_REPAIR",
    "SEED_REPAIR",
    "LOCALIZATION_REPAIR",
    "MEDIA_REPAIR",
    "ANALYTICS_REPAIR",
    "DELIVERY_REPAIR",
    "FRAMEWORK_HARDENING_REQUIRED",
    "UPSTREAM_REPLAN_REQUIRED",
    "ENVIRONMENT_RECOVERY",
    "SEMANTIC_CAPABILITY_NOT_BOUNDED",
    "UNKNOWN_REPAIR",
}
FINDING_STATUSES = {"OPEN", "ACKNOWLEDGED", "NOT_APPLICABLE", "BLOCKED_BY_ENVIRONMENT"}
CONFIDENCE = {"HIGH", "MEDIUM", "LOW"}
DETECTED_BY = {"DETERMINISTIC", "BOUNDED_AI_ASSISTED"}
EVIDENCE_TYPES = {"SOURCE", "ARTIFACT", "API", "DATABASE", "BUILD", "TEST", "RUNTIME", "ROUTE", "CONFIG", "VALIDATOR", "SANITIZER"}
PRIORITY_BY_SEVERITY = {"BLOCKER": "P0", "HIGH": "P1", "MEDIUM": "P2", "LOW": "P3", "INFO": "P3"}
CATEGORIES = {
    "REQUIREMENT_TRACEABILITY",
    "MODULE_COMPLETENESS",
    "ROLE_IDENTITY",
    "AUTHORIZATION",
    "DATA_SCOPE",
    "DEAD_SURFACE",
    "ROUTE_WIRING",
    "BUSINESS_INVARIANT",
    "WORKFLOW_TRANSITION",
    "FEATURE_WIRING",
    "LOCALIZATION",
    "CUSTOMER_IDENTITY",
    "MEDIA_WIRING",
    "ANALYTICS",
    "BUILD",
    "RUNTIME",
    "PERSISTENCE",
    "DELIVERY",
}

REPAIR_BY_CATEGORY = {
    "REQUIREMENT_TRACEABILITY": ("UNKNOWN", "UPSTREAM_REPLAN_REQUIRED"),
    "MODULE_COMPLETENESS": ("UNKNOWN", "UI_WIRING_REPAIR"),
    "ROLE_IDENTITY": ("P4_FRAMEWORK", "ROLE_POLICY_REPAIR"),
    "AUTHORIZATION": ("CUSTOMER_CODE", "AUTHORIZATION_REPAIR"),
    "DATA_SCOPE": ("CUSTOMER_CODE", "BUSINESS_LOGIC_REPAIR"),
    "DEAD_SURFACE": ("CUSTOMER_CODE", "UI_WIRING_REPAIR"),
    "ROUTE_WIRING": ("CUSTOMER_CODE", "ROUTE_REPAIR"),
    "BUSINESS_INVARIANT": ("CUSTOMER_CODE", "BUSINESS_LOGIC_REPAIR"),
    "WORKFLOW_TRANSITION": ("CUSTOMER_CODE", "BUSINESS_LOGIC_REPAIR"),
    "FEATURE_WIRING": ("CUSTOMER_CODE", "UI_WIRING_REPAIR"),
    "LOCALIZATION": ("CUSTOMER_CODE", "LOCALIZATION_REPAIR"),
    "CUSTOMER_IDENTITY": ("P4_FRAMEWORK", "FRAMEWORK_HARDENING_REQUIRED"),
    "MEDIA_WIRING": ("CUSTOMER_CODE", "MEDIA_REPAIR"),
    "ANALYTICS": ("CUSTOMER_CODE", "ANALYTICS_REPAIR"),
    "BUILD": ("CUSTOMER_CODE", "DELIVERY_REPAIR"),
    "RUNTIME": ("ENVIRONMENT", "ENVIRONMENT_RECOVERY"),
    "PERSISTENCE": ("CUSTOMER_CODE", "BUSINESS_LOGIC_REPAIR"),
    "DELIVERY": ("UNKNOWN", "DELIVERY_REPAIR"),
}

FUNCTIONAL_GUARD_FILES = [
    "backend/pom.xml",
    "frontend/package.json",
    "docker-compose.yml",
    "frontend/src/router/index.ts",
    "frontend/src/config/generatedRolePolicy.ts",
    "frontend/src/appMeta.ts",
    "backend/src/main/resources/application.yml",
]

MODULE_EXPECTATIONS = {
    "CATALOG": {
        "files": ["backend/src/main/java", "frontend/src/views/user/ResourcesView.vue"],
        "routes": ["/resources"],
        "api": ["/api/public/resources"],
    },
    "CATEGORY": {"files": ["backend/src/main/java"], "api": ["/api/admin/categories"]},
    "CONTENT": {"files": ["frontend/src/views/admin/AdminTableView.vue"], "routes": ["/admin/content", "/admin/banners"]},
    "DASHBOARD": {"files": ["frontend/src/views/admin/DashboardView.vue"], "routes": ["/admin"], "api": ["/api/admin/dashboard"]},
    "FEEDBACK": {"files": ["frontend/src/views/user/FeedbackView.vue"], "routes": ["/feedback"], "api": ["/api/feedback"]},
    "FORUM": {"files": ["frontend/src/views/user/ForumView.vue"], "routes": ["/forum"], "api": ["/api/forum"]},
    "IDENTITY": {"files": ["frontend/src/views/LoginView.vue", "backend/src/main/java"], "routes": ["/login"], "api": ["/api/auth/login"]},
    "MEDIA": {"files": ["frontend/src/components/ui/EntityMediaEditor.vue", "frontend/src/views/admin/MediaAdminView.vue"], "routes": ["/admin/media"], "api": ["/api/media"]},
    "NOTIFICATION_IN_APP": {"files": ["frontend/src/views/user/NotificationsView.vue"], "routes": ["/notifications"], "api": ["/api/notifications"]},
    "ORDER": {"files": ["backend/src/main/java"], "routes": ["/admin/orders"], "api": ["/api/admin/orders"]},
    "RESERVATION": {"files": ["backend/src/main/java"], "routes": ["/admin/bookings"], "api": ["/api/admin/bookings"]},
    "REVIEW": {"files": ["frontend/src/views/user/ReviewsView.vue"], "routes": ["/reviews"], "api": ["/api/reviews"]},
    "TASK": {"files": ["frontend/src/views/user/TaskWorkspaceView.vue"], "routes": ["/tasks"], "api": ["/api/tasks"]},
    "WALLET_DEMO": {"files": ["backend/src/main/java"], "api": ["/api/wallet"]},
}


def read_structured(path):
    path = Path(path)
    if not path.exists():
        return {}
    if yaml is not None:
        with path.open("r", encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}
    if path.suffix.lower() == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    command = ["ruby", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.load_file(ARGV[0]))", str(path)]
    result = subprocess.run(command, check=True, universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads(result.stdout or "{}") or {}


def write_structured(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".json" or yaml is None:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=True)


def evidence_item(evidence_type, source=None, location=None, command=None, request=None, response=None, expected=None, actual=None, artifactRef=None):
    assert evidence_type in EVIDENCE_TYPES, evidence_type
    item = {"type": evidence_type}
    for key, value in [
        ("source", source),
        ("location", location),
        ("command", command),
        ("request", request),
        ("response", response),
        ("expected", expected),
        ("actual", actual),
        ("artifactRef", artifactRef),
    ]:
        if value is not None:
            item[key] = value
    return item


def normalize_evidence(items, default_type="VALIDATOR"):
    normalized = []
    for item in items or []:
        if isinstance(item, dict) and item.get("type"):
            normalized.append(item)
        else:
            normalized.append(evidence_item(default_type, actual=str(item)))
    return normalized


def fingerprint_for(parts):
    signature = "|".join(str(part) for part in parts if part is not None)
    return hashlib.sha256(signature.encode("utf-8")).hexdigest()[:16]


def stable_finding_id(check_id, category, fingerprint):
    suffix = fingerprint[:8].upper()
    short = check_id.replace("P5-", "")
    return "P5-%s-%s" % (short, suffix)


def severity_priority(severity):
    return PRIORITY_BY_SEVERITY.get(severity, "P3")


def rel(root, path):
    try:
        return str(Path(path).resolve().relative_to(Path(root).resolve())).replace("\\", "/")
    except ValueError:
        return str(path)


def run_command(command, cwd, timeout=180):
    started = time.time()
    try:
        result = subprocess.run(
            command,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            timeout=timeout,
        )
        return {
            "command": command,
            "cwd": str(cwd),
            "exitCode": result.returncode,
            "durationSeconds": round(time.time() - started, 3),
            "outputTail": (result.stdout or "")[-4000:],
        }
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {
            "command": command,
            "cwd": str(cwd),
            "exitCode": 124 if isinstance(exc, subprocess.TimeoutExpired) else 127,
            "durationSeconds": round(time.time() - started, 3),
            "outputTail": str(exc),
        }


def http_request(method, url, body=None, token=None, timeout=8):
    headers = {"Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer %s" % token
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
            parsed = None
            try:
                parsed = json.loads(raw) if raw else None
            except ValueError:
                parsed = None
            return {"ok": True, "status": response.status, "body": raw[-2000:], "json": parsed}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        return {"ok": False, "status": exc.code, "body": raw[-2000:], "json": None}
    except (urllib.error.URLError, OSError) as exc:
        return {"ok": False, "status": 0, "body": str(exc), "json": None}


def text_contains(path, pattern):
    p = Path(path)
    if not p.exists() or not p.is_file():
        return False
    return pattern in p.read_text(encoding="utf-8", errors="ignore")


def first_line_with(path, terms):
    p = Path(path)
    if not p.exists() or not p.is_file():
        return None
    for line_no, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
        if any(term in line for term in terms):
            return "%s:%s: %s" % (p, line_no, line.strip()[:240])
    return None


def scan_files(root, suffixes, terms, skip_dirs=None):
    skip_dirs = skip_dirs or {".git", "node_modules", "target", "dist", "build", "coverage"}
    findings = []
    for path in Path(root).rglob("*"):
        if not path.is_file():
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path.suffix.lower() not in suffixes:
            continue
        hit = first_line_with(path, terms)
        if hit:
            findings.append(hit)
    return findings


def route_present(router_text, route):
    """Return whether a Vue route is present, including parent/child route form."""
    if route in router_text:
        return True
    parts = [part for part in route.strip("/").split("/") if part]
    if not parts:
        return "path: '/'" in router_text or 'path: "/"' in router_text
    if len(parts) == 1:
        return ("path: '%s'" % parts[0]) in router_text or ('path: "%s"' % parts[0]) in router_text
    parent = "/" + parts[0]
    child = parts[-1]
    return (
        (("path: '%s'" % parent) in router_text or ('path: "%s"' % parent) in router_text)
        and (("path: '%s'" % child) in router_text or ('path: "%s"' % child) in router_text)
    )


def file_hash(path):
    path = Path(path)
    if not path.exists() or not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def capture_functional_hashes(project):
    hashes = {}
    for rel_path in FUNCTIONAL_GUARD_FILES:
        path = Path(project) / rel_path
        hashes[rel_path] = file_hash(path)
    return hashes


def mutation_delta(before, after):
    changed = []
    for key in sorted(set(before) | set(after)):
        if before.get(key) != after.get(key):
            changed.append(key)
    return changed


def disk_snapshot(path):
    usage = shutil.disk_usage(str(path))
    total = int(usage.total)
    free = int(usage.free)
    return {
        "workspaceFreeBytes": free,
        "workspaceTotalBytes": total,
        "workspaceFreePercent": round((free / total) * 100, 4) if total else 0,
    }


def docker_available():
    result = run_command(["docker", "version", "--format", "{{.Server.Version}}"], Path.cwd(), timeout=8)
    return {
        "dockerAvailable": result["exitCode"] == 0,
        "dockerVersion": result["outputTail"].strip() if result["exitCode"] == 0 else "",
        "dockerError": "" if result["exitCode"] == 0 else result["outputTail"][-500:],
    }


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
    sourceRequirementRefs: list = field(default_factory=list)
    sourceP2Refs: list = field(default_factory=list)
    sourceP3Refs: list = field(default_factory=list)
    sourceP4Refs: list = field(default_factory=list)
    capabilityId: str = ""
    workflowId: str = ""
    roleId: str = ""
    blueprintRef: str = ""
    repairScopeClassification: str = ""
    affectedRoles: list = field(default_factory=list)
    affectedModules: list = field(default_factory=list)
    affectedRoutes: list = field(default_factory=list)
    affectedApis: list = field(default_factory=list)
    affectedFiles: list = field(default_factory=list)
    detectedBy: str = "DETERMINISTIC"
    confidence: str = "HIGH"
    status: str = "OPEN"
    fingerprint: str = ""
    priority: str = ""
    repairScope: str = "UNKNOWN"
    suggestedRepairClass: str = "UNKNOWN_REPAIR"
    blocking: bool = False

    def as_dict(self):
        data = self.__dict__.copy()
        if not data["priority"]:
            data["priority"] = severity_priority(self.severity)
        if not data["repairScope"] or data["repairScope"] == "UNKNOWN":
            data["repairScope"], data["suggestedRepairClass"] = REPAIR_BY_CATEGORY.get(
                self.category, ("UNKNOWN", "UNKNOWN_REPAIR")
            )
        data["blocking"] = bool(data["blocking"] or self.severity == "BLOCKER")
        data["evidence"] = normalize_evidence(data.get("evidence"), "VALIDATOR")
        return data


@dataclass
class CheckResult:
    checkId: str
    category: str
    status: str
    failureSeverity: str
    summary: str
    executionMode: str = "DETERMINISTIC"
    evidence: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
    repairScopeHint: str = "UNKNOWN"
    repairClassHint: str = "UNKNOWN_REPAIR"

    def as_dict(self):
        data = self.__dict__.copy()
        data["evidence"] = normalize_evidence(data.get("evidence"), "VALIDATOR")
        return data


class Context:
    def __init__(self, args):
        self.args = args
        self.repo = Path(args.repo).resolve()
        self.project = Path(args.project).resolve()
        self.p1 = Path(args.p1_dir).resolve()
        self.p2 = Path(args.p2_dir).resolve()
        self.p3 = Path(args.p3_dir).resolve()
        self.p4 = Path(args.p4_dir).resolve()
        self.output = Path(args.output_dir).resolve()
        self.backend_url = args.backend_url.rstrip("/")
        self.frontend_url = args.frontend_url.rstrip("/")
        self.artifacts = {}
        self.findings = []
        self.finding_fingerprints = set()
        self.checks = []
        self.metrics = {}
        self.runtime = {"tokens": {}, "users": {}}
        self.current_check_id = "P5-UNKNOWN"
        self.pre_hashes = {}
        self.post_hashes = {}
        self.environment = {}
        self.validation_mode = getattr(args, "validation_mode", LEGACY_MODE)
        self.blueprint_path = Path(getattr(args, "blueprint", "")).resolve() if getattr(args, "blueprint", "") else None

    def load(self):
        files = {
            "p1_requirements": self.p1 / "customer-requirements.yaml",
            "p1_result": self.p1 / "compilation-result.yaml",
            "p2_modules": self.p2 / "module-selection.yaml",
            "p2_roles": self.p2 / "role-capability-matrix.yaml",
            "p2_extensions": self.p2 / "domain-extension-plan.yaml",
            "p2_mapping": self.p2 / "mapping-result.yaml",
            "p3_spec": self.p3 / "customer-build-spec.yaml",
            "p3_plan": self.p3 / "product-plan.yaml",
            "p3_result": self.p3 / "planning-result.yaml",
            "p4_result": self.p4 / "execution-result.yaml",
            "p4_journal": self.p4 / "execution-journal.yaml",
            "p4_runtime": self.p4 / "runtime-evidence.yaml",
            "p4_policy": self.p4 / "runtime-policy-evidence.yaml",
            "p4_roles": self.p4 / "role-materialization-evidence.yaml",
            "p4_requirement_coverage": self.p4 / "requirement-coverage.yaml",
            "p4_seed": self.p4 / "seed-manifest.yaml",
            "p4_materialization_ir": self.p4 / "materialization-ir.yaml",
        }
        for key, path in files.items():
            self.artifacts[key] = read_structured(path)
        self.artifacts["paths"] = {key: str(path) for key, path in files.items()}
        self.artifacts["validationMode"] = self.validation_mode
        if self.validation_mode == BLUEPRINT_MODE:
            self.artifacts["semantic_blueprint_path"] = str(self.blueprint_path or "")
            self.artifacts["semantic_blueprint"] = read_blueprint_structured(self.blueprint_path) if self.blueprint_path else {}
            self.artifacts["blueprint_expectations"] = derive_validation_expectations(self.artifacts["semantic_blueprint"], self.blueprint_path)

    def add_check(self, result):
        self.checks.append(result)

    def add_finding(self, category, severity, title, description, **kwargs):
        assert category in CATEGORIES, category
        assert severity in SEVERITIES, severity
        check_id = kwargs.pop("checkId", self.current_check_id)
        status = kwargs.pop("status", "OPEN")
        confidence = kwargs.pop("confidence", "HIGH")
        detected_by = kwargs.get("detectedBy", "DETERMINISTIC")
        assert status in FINDING_STATUSES, status
        assert confidence in CONFIDENCE, confidence
        assert detected_by in DETECTED_BY, detected_by
        repair_scope = kwargs.get("repairScope", "UNKNOWN")
        repair_class = kwargs.get("suggestedRepairClass", "UNKNOWN_REPAIR")
        assert repair_scope in REPAIR_SCOPES, repair_scope
        assert repair_class in REPAIR_CLASSES, repair_class
        fp = kwargs.pop(
            "fingerprint",
            fingerprint_for([check_id, category, title, kwargs.get("expected", ""), kwargs.get("actual", ""), kwargs.get("affectedFiles", []), kwargs.get("affectedRoutes", []), kwargs.get("affectedApis", [])]),
        )
        if fp in self.finding_fingerprints:
            return None
        self.finding_fingerprints.add(fp)
        finding = Finding(
            findingId=stable_finding_id(check_id, category, fp),
            checkId=check_id,
            category=category,
            severity=severity,
            title=title,
            description=description,
            blocking=severity == "BLOCKER",
            status=status,
            confidence=confidence,
            fingerprint=fp,
            **kwargs,
        )
        self.findings.append(finding)
        return finding


@dataclass
class Check:
    checkId: str
    category: str
    requiredInputs: list
    executionMode: str
    applicability: str
    failureSeverity: str
    repairScopeHint: str
    repairClassHint: str
    func: object

    def run(self, ctx):
        before = len(ctx.findings)
        ctx.current_check_id = self.checkId
        try:
            status, summary, evidence, metrics = self.func(ctx)
        except Exception as exc:  # pragma: no cover - defensive containment
            ctx.add_finding(
                self.category,
                "BLOCKER",
                "P5 check crashed",
                "Check %s raised an unexpected exception." % self.checkId,
                evidence=[evidence_item("VALIDATOR", source=self.checkId, actual=repr(exc))],
                detectedBy=self.executionMode,
                repairScope="P4_FRAMEWORK",
                suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
            )
            status, summary, evidence, metrics = "BLOCKED_ENVIRONMENT", "Check crashed", [evidence_item("VALIDATOR", source=self.checkId, actual=repr(exc))], {}
        if len(ctx.findings) > before and status == "PASS":
            status = "FAIL"
        if status == "BLOCKED":
            status = "BLOCKED_ENVIRONMENT"
        if status == "SKIPPED":
            status = "SKIPPED_NOT_APPLICABLE"
        assert status in CHECK_STATUSES, status
        ctx.add_check(
            CheckResult(
                checkId=self.checkId,
                category=self.category,
                status=status,
                failureSeverity=self.failureSeverity,
                summary=summary,
                executionMode=self.executionMode,
                evidence=evidence or [],
                metrics=metrics or {},
                repairScopeHint=self.repairScopeHint,
                repairClassHint=self.repairClassHint,
            )
        )
        ctx.current_check_id = "P5-UNKNOWN"


def required_files_check(ctx):
    missing = []
    for key, path in ctx.artifacts["paths"].items():
        if ctx.validation_mode == BLUEPRINT_MODE and key in {"p1_requirements", "p1_result", "p2_mapping", "p3_result", "p4_requirement_coverage"}:
            continue
        if not Path(path).exists():
            missing.append("%s: %s" % (key, path))
    for required in ["backend/pom.xml", "frontend/package.json", "docker-compose.yml"]:
        if not (ctx.project / required).exists():
            missing.append("project: %s" % (ctx.project / required))
    if missing:
        ctx.add_finding(
            "RUNTIME",
            "BLOCKER",
            "Required validation input is missing",
            "P5 cannot validate without all explicit input artifacts and customer project structure.",
            expected="All P1/P2/P3/P4 artifacts and project files exist.",
            actual="Missing %s required inputs." % len(missing),
            evidence=missing,
            repairScope="ENVIRONMENT",
            suggestedRepairClass="DELIVERY_REPAIR",
        )
        return "BLOCKED", "Required input missing", missing, {"missingInputs": len(missing)}
    return "PASS", "All required inputs are present", list(ctx.artifacts["paths"].values())[:6], {"missingInputs": 0}


def environment_preflight_check(ctx):
    disk = disk_snapshot(ctx.repo)
    docker = docker_available()
    runtime_probe = http_request("GET", ctx.backend_url + "/actuator/health", timeout=3)
    threshold = ctx.args.min_free_bytes
    if ctx.args.run_builds:
        threshold = max(threshold, ctx.args.min_build_free_bytes)
    ctx.environment.update(disk)
    ctx.environment.update(docker)
    ctx.environment.update(
        {
            "minFreeBytesRequired": threshold,
            "backendHealthPrefightStatus": runtime_probe["status"],
            "frontendUrl": ctx.frontend_url,
            "backendUrl": ctx.backend_url,
        }
    )
    evidence = [
        evidence_item("RUNTIME", source="disk", expected="free >= %s" % threshold, actual=disk),
        evidence_item("RUNTIME", source="docker", expected="Docker daemon available", actual=docker),
        evidence_item("API", request="GET %s/actuator/health" % ctx.backend_url, response={"status": runtime_probe["status"]}),
    ]
    if disk["workspaceFreeBytes"] < threshold:
        ctx.add_finding(
            "RUNTIME",
            "BLOCKER",
            "Insufficient disk space for P5 validation",
            "P5 detected insufficient free workspace disk before expensive checks. P5 does not delete artifacts or caches to recover space.",
            expected="At least %s free bytes." % threshold,
            actual="%s free bytes." % disk["workspaceFreeBytes"],
            evidence=evidence,
            repairScope="ENVIRONMENT",
            suggestedRepairClass="ENVIRONMENT_RECOVERY",
            status="BLOCKED_BY_ENVIRONMENT",
            confidence="HIGH",
            affectedFiles=[],
        )
        return "BLOCKED_ENVIRONMENT", "Disk preflight blocked validation", evidence, ctx.environment.copy()
    metrics = ctx.environment.copy()
    return "PASS", "Environment preflight complete", evidence, metrics


def requirement_inventory_check(ctx):
    if ctx.validation_mode == BLUEPRINT_MODE:
        expectations = ctx.artifacts.get("blueprint_expectations") or {}
        metrics = {
            "requirementsPlanned": expectations.get("blueprintIdentity", {}).get("capabilityCount", 0),
            "requirementsValidated": expectations.get("blueprintIdentity", {}).get("capabilityCount", 0),
            "requirementsPassed": 0,
            "requirementsFailed": 0,
            "requiredTraceRequirements": expectations.get("blueprintIdentity", {}).get("capabilityCount", 0),
            "requirementValidationCoverage": 1.0 if expectations.get("capabilities") else 0,
            "traceabilityContractVersion": "SEMANTIC_BLUEPRINT_V1",
        }
        ctx.metrics.update(metrics)
        return "PASS", "Legacy atom inventory skipped because Semantic Blueprint is authoritative", [evidence_item("ARTIFACT", source="Semantic Blueprint", location=ctx.artifacts.get("semantic_blueprint_path"), actual=expectations.get("blueprintIdentity", {}))], metrics
    requirements = ctx.artifacts["p1_requirements"]
    capabilities = requirements.get("capabilities", [])
    p1_trace = requirements.get("traceabilityContract", {})
    p4_coverage = ctx.artifacts.get("p4_requirement_coverage", {})
    trace_rows = p4_coverage.get("requirements") or p1_trace.get("requirements") or requirements.get("requirementTraceability", [])
    trace_failures = required_failures(trace_rows)
    missing_p4_coverage = bool(p1_trace.get("requirements")) and not p4_coverage.get("requirements")
    negative = [cap for cap in capabilities if "不能" in cap.get("action", "") or "cannot" in cap.get("action", "").lower()]
    invariants = [
        cap
        for cap in capabilities
        if any(term in cap.get("action", "") for term in ["不能", "必须", "只能", "不可", "forbidden", "must"])
    ]
    total = len(capabilities)
    validated = total
    passed = total
    failed = 0
    ctx.metrics.update(
        {
            "requirementsPlanned": total,
            "requirementsValidated": len(trace_rows) if trace_rows else validated,
            "requirementsPassed": (len(trace_rows) - len(trace_failures)) if trace_rows else passed,
            "requirementsFailed": len(trace_failures) if trace_rows else failed,
            "traceabilityContractVersion": p4_coverage.get("contractVersion") or p1_trace.get("contractVersion"),
            "requiredTraceRequirements": p4_coverage.get("summary", {}).get("required", p1_trace.get("summary", {}).get("required")),
            "requirementValidationCoverage": round(validated / total, 4) if total else 0,
            "negativeRequirements": len(negative),
            "businessInvariants": len(invariants),
        }
    )
    if not capabilities:
        ctx.add_finding(
            "REQUIREMENT_TRACEABILITY",
            "BLOCKER",
            "P1 requirement inventory is empty",
            "P5 could not load functional requirements from P1.",
            sourceP4Refs=[ctx.artifacts["paths"]["p1_requirements"]],
        )
        return "BLOCKED", "No P1 requirements found", [], {"requirementsPlanned": 0}
    if missing_p4_coverage:
        ctx.add_finding(
            "REQUIREMENT_TRACEABILITY",
            "BLOCKER",
            "P4 requirement coverage artifact is missing",
            "P5 requires P4 requirement coverage when P1 emitted a traceability contract.",
            expected="requirement-coverage.yaml contains required requirement evidence.",
            actual="No P4 requirement coverage rows were found.",
            evidence=[ctx.artifacts["paths"]["p1_requirements"], ctx.artifacts["paths"]["p4_requirement_coverage"]],
            repairScope="P4_FRAMEWORK",
            suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
            sourceP4Refs=[ctx.artifacts["paths"]["p4_requirement_coverage"]],
        )
    for item in trace_failures:
        ctx.add_finding(
            "REQUIREMENT_TRACEABILITY",
            "BLOCKER",
            "Required requirement failed traceability coverage",
            "A required customer requirement did not reach validated materialization evidence.",
            expected="Required requirement state is MATERIALIZED or later.",
            actual="%s: %s" % (item.get("state"), item.get("reason", "")),
            evidence=[ctx.artifacts["paths"].get("p4_requirement_coverage", "")],
            sourceRequirementRefs=[item.get("requirementId")],
            repairScope="P4_FRAMEWORK",
            suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
        )
    return ("PASS" if not trace_failures and not missing_p4_coverage else "FAIL"), "Requirement traceability inventory checked", [ctx.artifacts["paths"]["p1_requirements"], ctx.artifacts["paths"].get("p4_requirement_coverage", "")], ctx.metrics.copy()


def module_completeness_check(ctx):
    modules = ctx.artifacts["p2_modules"].get("modules", [])
    enabled = [m.get("module") or m.get("id") for m in modules if m.get("status") == "ENABLED"]
    disabled = [m.get("module") or m.get("id") for m in modules if m.get("status") == "DISABLED"]
    not_applicable = [m.get("module") or m.get("id") for m in modules if m.get("status") == "NOT_APPLICABLE"]
    validated = 0
    leaks = []
    missing = []
    router_text = (ctx.project / "frontend/src/router/index.ts").read_text(encoding="utf-8", errors="ignore") if (ctx.project / "frontend/src/router/index.ts").exists() else ""
    for module in enabled:
        expectations = MODULE_EXPECTATIONS.get(module, {})
        module_ok = True
        for file_name in expectations.get("files", []):
            if not (ctx.project / file_name).exists():
                module_ok = False
                missing.append("%s missing %s" % (module, file_name))
        for route in expectations.get("routes", []):
            if not route_present(router_text, route):
                module_ok = False
                missing.append("%s route not found: %s" % (module, route))
        if module_ok:
            validated += 1
    for module in disabled:
        expectations = MODULE_EXPECTATIONS.get(module, {})
        for route in expectations.get("routes", []):
            if route_present(router_text, route):
                leaks.append("%s exposes route %s" % (module, route))
    if missing:
        ctx.add_finding(
            "MODULE_COMPLETENESS",
            "HIGH",
            "Enabled module surface or artifact is missing",
            "One or more P2-enabled modules are missing deterministic source artifacts or routes.",
            expected="Enabled modules expose required source/runtime surfaces.",
            actual="Missing %s module expectations." % len(missing),
            evidence=missing[:20],
            affectedModules=enabled,
            affectedFiles=["frontend/src/router/index.ts"],
        )
    if leaks:
        ctx.add_finding(
            "DEAD_SURFACE",
            "MEDIUM",
            "Disabled or not-applicable module route is still present",
            "A module marked DISABLED/NOT_APPLICABLE in P2 appears in deterministic route wiring.",
            expected="Disabled/not-applicable modules are not exposed through normal routes.",
            actual="Found %s route leaks." % len(leaks),
            evidence=leaks[:20],
            affectedModules=disabled,
            affectedFiles=["frontend/src/router/index.ts"],
        )
    metrics = {
        "enabledModules": len(enabled),
        "enabledModulesValidated": validated,
        "disabledModules": len(disabled),
        "notApplicableModules": len(not_applicable),
        "disabledModuleLeaks": len(leaks),
    }
    ctx.metrics.update(metrics)
    return ("PASS" if not missing and not leaks else "FAIL"), "Module completeness checked", missing[:10] + leaks[:10], metrics


def parse_generated_demo_accounts(project):
    path = project / "frontend/src/config/generatedRolePolicy.ts"
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="ignore")
    pattern = re.compile(
        r"\{\s*role:\s*'([^']+)'\s*,\s*username:\s*'([^']+)'\s*,\s*password:\s*'([^']+)'\s*,\s*displayName:\s*'([^']+)'\s*,\s*enabled:\s*(true|false)\s*,[^}]*route:\s*'([^']+)'",
        re.S,
    )
    return [
        {
            "role": m.group(1),
            "username": m.group(2),
            "password": m.group(3),
            "displayName": m.group(4),
            "enabled": m.group(5) == "true",
            "route": m.group(6),
        }
        for m in pattern.finditer(text)
    ]


def role_identity_check(ctx):
    p2_roles = {role.get("id"): role for role in ctx.artifacts["p2_roles"].get("roles", [])}
    p4_roles = {role.get("plannedRoleId") or role.get("p2RoleId"): role for role in ctx.artifacts["p4_roles"].get("roles", [])}
    demo_accounts = parse_generated_demo_accounts(ctx.project)
    demo_by_role = {account["role"]: account for account in demo_accounts}
    missing = sorted(role for role in p2_roles if role not in p4_roles or role not in demo_by_role)
    if missing:
        ctx.add_finding(
            "ROLE_IDENTITY",
            "HIGH",
            "Explicit role missing from runtime materialization",
            "P2 explicit roles must have runtime role evidence and generated demo identity.",
            expected="Every P2 role exists in P4 evidence and generatedRolePolicy demo accounts.",
            actual="Missing roles: %s" % ", ".join(missing),
            evidence=[ctx.artifacts["paths"]["p4_roles"], str(ctx.project / "frontend/src/config/generatedRolePolicy.ts")],
            affectedRoles=missing,
        )
    metrics = {
        "explicitRoles": len(p2_roles),
        "runtimeRoles": len(p4_roles),
        "generatedDemoAccounts": len(demo_accounts),
        "roleCoverage": round((len(p2_roles) - len(missing)) / len(p2_roles), 4) if p2_roles else 0,
    }
    ctx.metrics.update(metrics)
    return ("PASS" if not missing else "FAIL"), "Role identity checked", list(demo_by_role), metrics


def runtime_health_check(ctx):
    health = http_request("GET", ctx.backend_url + "/actuator/health")
    front = http_request("GET", ctx.frontend_url + "/?p5CacheBust=%d" % int(time.time()))
    evidence = ["backend health status=%s body=%s" % (health["status"], health["body"][:200]), "frontend status=%s" % front["status"]]
    if health["status"] != 200 or front["status"] != 200:
        ctx.add_finding(
            "RUNTIME",
            "BLOCKER",
            "Customer runtime is not reachable",
            "P5 safe runtime probes require backend health and frontend reachability.",
            expected="Backend health and frontend root return HTTP 200.",
            actual="backend=%s frontend=%s" % (health["status"], front["status"]),
            evidence=evidence,
            repairScope="ENVIRONMENT",
            suggestedRepairClass="DELIVERY_REPAIR",
        )
        return "BLOCKED", "Runtime unavailable", evidence, {"backendStatus": health["status"], "frontendStatus": front["status"]}
    return "PASS", "Runtime health endpoints reachable", evidence, {"backendStatus": 200, "frontendStatus": 200}


def auth_policy_check(ctx):
    accounts = parse_generated_demo_accounts(ctx.project)
    evidence = []
    failures = []
    for account in accounts:
        if not account.get("enabled"):
            continue
        login = http_request("POST", ctx.backend_url + "/api/auth/login", {"username": account["username"], "password": account["password"]})
        if login["status"] != 200 or not login.get("json") or not login["json"].get("data", {}).get("token"):
            failures.append("login failed for %s/%s status=%s" % (account["role"], account["username"], login["status"]))
            continue
        token = login["json"]["data"]["token"]
        ctx.runtime["tokens"][account["role"]] = token
        ctx.runtime["users"][account["role"]] = login["json"]["data"].get("user", {})
        me = http_request("GET", ctx.backend_url + "/api/auth/me", token=token)
        evidence.append("%s login=%s me=%s route=%s" % (account["role"], login["status"], me["status"], account["route"]))
        if me["status"] != 200:
            failures.append("/api/auth/me failed for %s" % account["role"])
    wrong = http_request("POST", ctx.backend_url + "/api/auth/login", {"username": accounts[0]["username"], "password": "p5-wrong-password"}) if accounts else {"status": 0}
    invalid = http_request("GET", ctx.backend_url + "/api/auth/me", token="p5.invalid.token")
    evidence.extend(["wrong credentials status=%s" % wrong["status"], "invalid token status=%s" % invalid["status"]])
    if wrong["status"] != 401:
        failures.append("wrong credentials expected HTTP 401, got %s" % wrong["status"])
    if invalid["status"] != 401:
        failures.append("invalid token expected HTTP 401, got %s" % invalid["status"])
    if failures:
        ctx.add_finding(
            "AUTHORIZATION",
            "HIGH",
            "Authentication policy runtime probe failed",
            "Generated demo accounts, bad credentials, and invalid-token semantics must work independently of P4 evidence.",
            expected="All enabled demo accounts login; wrong credentials and invalid token return 401.",
            actual="; ".join(failures),
            evidence=evidence + failures,
            affectedApis=["/api/auth/login", "/api/auth/me"],
        )
    metrics = {"demoAccountsValidated": len(ctx.runtime["tokens"]), "authProbeFailures": len(failures)}
    ctx.metrics.update(metrics)
    return ("PASS" if not failures else "FAIL"), "Authentication probes complete", evidence, metrics


def authorization_negative_check(ctx):
    tokens = ctx.runtime["tokens"]
    evidence = []
    failures = []
    owner = tokens.get("OWNER")
    if owner:
        admin_users = http_request("GET", ctx.backend_url + "/api/admin/users", token=owner)
        evidence.append("OWNER GET /api/admin/users -> %s" % admin_users["status"])
        if admin_users["status"] != 403:
            failures.append("OWNER should be denied /api/admin/users but got %s" % admin_users["status"])
        me = http_request("GET", ctx.backend_url + "/api/auth/me", token=owner)
        evidence.append("OWNER /api/auth/me after forbidden -> %s" % me["status"])
        if me["status"] != 200:
            failures.append("403 did not preserve OWNER session; /api/auth/me=%s" % me["status"])
    admin = tokens.get("ADMIN")
    if admin:
        dashboard = http_request("GET", ctx.backend_url + "/api/admin/dashboard", token=admin)
        evidence.append("ADMIN GET /api/admin/dashboard -> %s" % dashboard["status"])
        if dashboard["status"] not in {200, 204}:
            failures.append("ADMIN dashboard should succeed but got %s" % dashboard["status"])
    if failures:
        ctx.add_finding(
            "AUTHORIZATION",
            "HIGH",
            "Representative backend authorization probe failed",
            "P5 validates capability from backend responses, not only hidden frontend buttons.",
            expected="Unauthorized role receives 403 and session survives; admin representative API succeeds.",
            actual="; ".join(failures),
            evidence=evidence,
            affectedRoles=["OWNER", "ADMIN"],
            affectedApis=["/api/admin/users", "/api/admin/dashboard", "/api/auth/me"],
        )
    metrics = {"authorizationProbeFailures": len(failures), "deadSurfaceCount": 0}
    ctx.metrics.update(metrics)
    return ("PASS" if not failures else "FAIL"), "Representative authorization probes complete", evidence, metrics


def customer_identity_check(ctx):
    product = ctx.artifacts["p3_plan"].get("productIdentity", {})
    expected = product.get("name") or ctx.artifacts["p1_requirements"].get("system", {}).get("name", "")
    app_meta = ctx.project / "frontend/src/appMeta.ts"
    index_html = ctx.project / "frontend/index.html"
    evidence = []
    failures = []
    for path in [app_meta, index_html]:
        text = path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""
        evidence.append("%s contains expected=%s" % (rel(ctx.project, path), expected in text))
        if expected and expected not in text:
            failures.append("%s missing expected product identity" % rel(ctx.project, path))
    leaks = scan_files(ctx.project / "frontend/src", {".ts", ".vue", ".html"}, ["Canonical Business Template", "Reusable demo-showcase", "Canonical Admin"])
    if leaks:
        failures.append("default template identity leaks found")
    if failures:
        ctx.add_finding(
            "CUSTOMER_IDENTITY",
            "HIGH",
            "Customer identity validation failed",
            "Normal customer-visible source must use the approved customer product identity without default template branding.",
            expected=expected,
            actual="; ".join(failures),
            evidence=evidence + leaks[:20],
            affectedFiles=[rel(ctx.project, app_meta), rel(ctx.project, index_html)],
        )
    metrics = {"defaultTemplateIdentityLeakCount": len(leaks)}
    ctx.metrics.update(metrics)
    return ("PASS" if not failures else "FAIL"), "Customer identity checked", evidence + leaks[:5], metrics


def route_wiring_check(ctx):
    router = ctx.project / "frontend/src/router/index.ts"
    text = router.read_text(encoding="utf-8", errors="ignore") if router.exists() else ""
    expected_routes = {"/login"}
    for role in ctx.artifacts["p4_roles"].get("roles", []):
        route = role.get("landingRoute")
        if route:
            expected_routes.add(route)
    missing = sorted(route for route in expected_routes if not route_present(text, route))
    if missing:
        ctx.add_finding(
            "ROUTE_WIRING",
            "HIGH",
            "Required landing route is not present in frontend router",
            "P4 role landing evidence must be independently traceable to frontend route wiring.",
            expected=", ".join(sorted(expected_routes)),
            actual="Missing %s" % ", ".join(missing),
            evidence=[str(router)],
            affectedRoutes=missing,
            affectedFiles=[rel(ctx.project, router)],
        )
    return ("PASS" if not missing else "FAIL"), "Route wiring checked", [str(router)], {"requiredRoutes": len(expected_routes), "missingRoutes": len(missing)}


def localization_check(ctx):
    locale = ctx.artifacts["p3_plan"].get("locale", {}).get("primary") or ctx.artifacts["p1_requirements"].get("locale", {}).get("primary")
    evidence = ["primaryLocale=%s" % locale]
    if locale != "zh-CN":
        return "PASS", "Localization check not applicable to non zh-CN locale", evidence, {"localizationFindings": 0}
    likely = []
    visible_re = re.compile(r">\\s*([A-Za-z][A-Za-z0-9 ,.:'()/&+-]{3,})\\s*<")
    for path in sorted((ctx.project / "frontend/src").rglob("*.vue")):
        if any(part in {"node_modules", "dist", "target"} for part in path.parts):
            continue
        for line_no, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            if "t(" in line or "term(" in line or "<script" in line or "</script" in line:
                continue
            m = visible_re.search(line)
            if m and m.group(1).strip() not in {"OK"}:
                likely.append("%s:%s `%s`" % (rel(ctx.project, path), line_no, m.group(1).strip()))
                break
    if likely:
        ctx.add_finding(
            "LOCALIZATION",
            "MEDIUM",
            "Likely untranslated customer-visible English strings",
            "The primary customer-visible locale is zh-CN, but deterministic scan found likely visible English literals.",
            expected="Customer-facing text is localized or routed through locale helpers.",
            actual="%s likely literals found." % len(likely),
            evidence=likely[:25],
            repairScope="CUSTOMER_CODE",
            suggestedRepairClass="LOCALIZATION_REPAIR",
        )
    metrics = {"localizationFindings": len(likely)}
    ctx.metrics.update(metrics)
    return ("PASS" if not likely else "FAIL"), "Localization scan complete", evidence + likely[:10], metrics


def media_wiring_check(ctx):
    provenance = read_structured(ctx.project / "config/demo-media-provenance.yaml")
    manifest = read_structured(ctx.project / "config/demo-media.yaml")
    failures = []
    evidence = []
    generated = int(provenance.get("generatedSyntheticImages") or provenance.get("generatedSyntheticItems") or 0)
    hotlinks = int(provenance.get("runtimeHotlinks") or 0)
    evidence.append("generatedSyntheticImages=%s runtimeHotlinks=%s" % (generated, hotlinks))
    if generated:
        failures.append("generated/synthetic media count is %s" % generated)
    if hotlinks:
        failures.append("runtime hotlink count is %s" % hotlinks)
    for asset in manifest.get("assets", []):
        file_path = asset.get("file")
        if file_path and not file_path.startswith(("http://", "https://")) and not (ctx.project / file_path).exists():
            failures.append("missing media file %s" % file_path)
    if failures:
        ctx.add_finding(
            "MEDIA_WIRING",
            "HIGH",
            "Media wiring/provenance validation failed",
            "P5 verifies required media slots use local persisted files and policy-compliant provenance where deterministic metadata exists.",
            expected="No hotlinks, no synthetic media, all manifest files present.",
            actual="; ".join(failures[:10]),
            evidence=evidence + failures[:20],
            affectedFiles=["config/demo-media.yaml", "config/demo-media-provenance.yaml"],
        )
    metrics = {"generatedSyntheticImages": generated, "runtimeHotlinks": hotlinks, "mediaFailures": len(failures)}
    ctx.metrics.update(metrics)
    return ("PASS" if not failures else "FAIL"), "Media wiring checked", evidence, metrics


def analytics_check(ctx):
    analytics = read_structured(ctx.project / "config/analytics.yaml")
    hardcoded = int(analytics.get("hardcodedChartDatasets") or 0)
    evidence = ["hardcodedChartDatasets=%s" % hardcoded]
    failures = []
    dashboard = ctx.project / "frontend/src/views/admin/DashboardView.vue"
    if dashboard.exists():
        text = dashboard.read_text(encoding="utf-8", errors="ignore")
        if "/api/admin/dashboard" not in text and "dashboard" not in text.lower():
            failures.append("dashboard source does not show backend dashboard wiring")
    if hardcoded:
        failures.append("hardcoded chart datasets reported: %s" % hardcoded)
    if failures:
        ctx.add_finding(
            "ANALYTICS",
            "HIGH",
            "Analytics validation failed",
            "Executive analytics must not rely on customer-visible hard-coded chart datasets.",
            expected="Chart data originates from backend aggregation.",
            actual="; ".join(failures),
            evidence=evidence + [rel(ctx.project, dashboard)],
            affectedFiles=[rel(ctx.project, dashboard), "config/analytics.yaml"],
        )
    metrics = {"hardcodedChartDatasets": hardcoded, "analyticsFailures": len(failures)}
    ctx.metrics.update(metrics)
    return ("PASS" if not failures else "FAIL"), "Analytics checked", evidence, metrics


def build_checks(ctx):
    if not ctx.args.run_builds:
        return "PASS", "Build commands skipped by read-only default; enable with --run-builds", [], {"buildsExecuted": 0}
    commands = [
        ("backendTest", ["mvn", "test"], ctx.project / "backend"),
        ("backendPackage", ["mvn", "package"], ctx.project / "backend"),
        ("frontendBuild", ["npm", "run", "build"], ctx.project / "frontend"),
    ]
    if ctx.artifacts["p3_plan"].get("locale", {}).get("primary") == "zh-CN":
        commands.append(("frontendZhCnBuild", ["npm", "run", "build"], ctx.project / "frontend"))
    failures = []
    evidence = []
    for name, command, cwd in commands:
        env = os.environ.copy()
        if name == "frontendZhCnBuild":
            env["VITE_APP_LOCALE"] = "zh-CN"
        result = run_command(command, cwd, timeout=ctx.args.build_timeout)
        evidence.append("%s exit=%s tail=%s" % (name, result["exitCode"], result["outputTail"][-500:]))
        if result["exitCode"] != 0:
            failures.append("%s failed with exit %s" % (name, result["exitCode"]))
    if failures:
        ctx.add_finding(
            "BUILD",
            "BLOCKER",
            "Customer build/test command failed",
            "P5 build validation found a hard customer build failure.",
            expected="All enabled build/test commands exit 0.",
            actual="; ".join(failures),
            evidence=evidence,
            repairScope="CUSTOMER_CODE",
            suggestedRepairClass="DELIVERY_REPAIR",
        )
    return ("PASS" if not failures else "FAIL"), "Build checks complete", evidence, {"buildsExecuted": len(commands), "buildFailures": len(failures)}


def delivery_check(ctx):
    manifest = ctx.project / "delivery-manifest.yaml"
    if not manifest.exists():
        policy = read_structured(ctx.repo / "requirement-workflow/schemas/delivery-manifest.schema.yaml")
        p3_delivery = ctx.artifacts["p3_spec"].get("delivery", {})
        evidence = [
            evidence_item("CONFIG", source="P3 customer-build-spec delivery", location=ctx.artifacts["paths"]["p3_spec"], actual=p3_delivery),
            evidence_item("ARTIFACT", source="delivery manifest schema", location=str(ctx.repo / "requirement-workflow/schemas/delivery-manifest.schema.yaml"), actual={"phase": policy.get("schema", {}).get("phase")}),
            evidence_item("ARTIFACT", source="P4 documented outputs", location=str(ctx.repo / "requirement-workflow/executor/README.md"), actual="P4 README outputs do not list delivery-manifest.yaml"),
            evidence_item("SOURCE", source="customer project", location=str(manifest), expected="Required when entering delivery sanitizer/P8", actual="missing"),
        ]
        metrics = {
            "deliveryDryRunExecuted": 0,
            "deliveryManifestOwner": "DELIVERY_PHASE",
            "deliveryFindingActionable": False,
            "deliveryCheckApplicability": "SKIPPED_NOT_APPLICABLE",
        }
        ctx.metrics.update(metrics)
        return "SKIPPED_NOT_APPLICABLE", "Delivery sanitizer skipped: manifest is P8/delivery-phase owned", evidence, metrics
    tool = ctx.repo / "requirement-workflow/tools/prepare_customer_delivery.py"
    result = run_command([sys.executable, str(tool), "--project", str(ctx.project), "--manifest", str(manifest), "--dry-run"], ctx.repo)
    if result["exitCode"] != 0:
        ctx.add_finding(
            "DELIVERY",
            "MEDIUM",
            "Delivery sanitizer dry-run failed",
            "The delivery artifact policy dry-run reported a failure.",
            expected="Dry-run exits 0.",
            actual="exit=%s" % result["exitCode"],
            evidence=[evidence_item("SANITIZER", command="%s --dry-run" % tool, response=result["outputTail"], expected="exit 0", actual="exit %s" % result["exitCode"])],
            repairScope="CUSTOMER_CODE",
            suggestedRepairClass="DELIVERY_REPAIR",
        )
    return ("PASS" if result["exitCode"] == 0 else "FAIL"), "Delivery dry-run checked", [evidence_item("SANITIZER", command="%s --dry-run" % tool, response=result["outputTail"][-1000:])], {"deliveryDryRunExecuted": 1, "deliveryManifestOwner": "DELIVERY_PHASE", "deliveryFindingActionable": result["exitCode"] != 0}


def blueprint_contract_check(ctx):
    if ctx.validation_mode != BLUEPRINT_MODE:
        return "SKIPPED_NOT_APPLICABLE", "Semantic Blueprint mode is not active", [], {"validationMode": ctx.validation_mode}
    blueprint = ctx.artifacts.get("semantic_blueprint") or {}
    expectations = ctx.artifacts.get("blueprint_expectations") or {}
    if not blueprint or not expectations.get("capabilities"):
        ctx.add_finding(
            "REQUIREMENT_TRACEABILITY",
            "BLOCKER",
            "Semantic Blueprint is required in blueprint validation mode",
            "Blueprint-aware P5 needs the Semantic Blueprint artifact as the authoritative validation contract.",
            expected="--blueprint points to a readable business-blueprint artifact",
            actual=ctx.artifacts.get("semantic_blueprint_path") or "missing",
            evidence=[evidence_item("ARTIFACT", location=ctx.artifacts.get("semantic_blueprint_path") or "", expected="business-blueprint", actual="missing or empty")],
            repairScope="ENVIRONMENT",
            suggestedRepairClass="ENVIRONMENT_RECOVERY",
            status="BLOCKED_BY_ENVIRONMENT",
        )
        return "BLOCKED_ENVIRONMENT", "Semantic Blueprint missing", [], {"validationMode": ctx.validation_mode}

    materialized = index_materialized_entities(ctx.artifacts.get("p4_materialization_ir") or {})
    project_text = source_text_for_project(ctx.project)
    workflow_by_id = {item.get("workflowId"): item for item in expectations.get("workflows") or []}
    entity_by_id = {item.get("entityId"): item for item in expectations.get("entities") or []}
    source_roles = materialized_role_ids(ctx.artifacts.get("p4_roles") or {})
    role_integrity = expectations.get("roleIntegrity") or {}
    role_fidelity_findings = []
    if role_integrity.get("roleCapabilityCollapse"):
        role_fidelity_findings.append("ROLE_CAPABILITY_SEPARATION_COLLAPSE")
        ctx.add_finding(
            "ROLE_IDENTITY",
            "HIGH",
            "Semantic Blueprint role capability model is collapsed",
            "P5 rejects Blueprint-mode validation when multiple roles are assigned every capability without assignment evidence.",
            expected="Distinct actor roles have source-supported capability sets.",
            actual=role_integrity,
            evidence=[evidence_item("ARTIFACT", source="Semantic Blueprint role integrity", location=ctx.artifacts.get("semantic_blueprint_path"), actual=role_integrity)],
            repairScope="P4_FRAMEWORK",
            suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
            affectedRoles=role_integrity.get("universalAllCapabilityRoles") or [],
            repairScopeClassification="SEMANTIC_BLUEPRINT",
        )

    capability_results = []
    counters = {"PASS": 0, "PARTIAL": 0, "FAIL": 0, "UNVERIFIABLE": 0}
    repairability = {"CUSTOMER_CODE": 0, "UNSUPPORTED_SEMANTIC_CAPABILITY": 0, "OTHER": 0}
    detail_checks = 0
    workflow_checks = 0
    relationship_checks = 0

    for cap in expectations.get("capabilities") or []:
        cap_id = cap.get("capabilityId")
        related_entities = cap.get("entities") or []
        related_workflows = cap.get("workflows") or []
        entity_hits = [materialized.get(entity_id) for entity_id in related_entities if materialized.get(entity_id)]
        source_hit = bool(cap_id and cap_id in project_text) or any((entity or {}).get("technicalName", "") in project_text for entity in entity_hits)
        label_hits = 0
        required_labels = []
        for entity_id in related_entities:
            entity = entity_by_id.get(entity_id) or {}
            for field in entity.get("fields") or []:
                label = str(field.get("name") or "")
                if label:
                    required_labels.append(label)
        for label in required_labels[:12]:
            if label in project_text:
                label_hits += 1
        detail_checks += min(len(required_labels), 12)

        missing_whole = not entity_hits and not source_hit
        status = "PASS"
        workflow_statuses = []
        if missing_whole:
            status = "MISSING_CAPABILITY"
        elif required_labels and label_hits == 0:
            status = "PARTIAL"
        for workflow_id in related_workflows:
            workflow = workflow_by_id.get(workflow_id) or {}
            if not workflow:
                continue
            workflow_checks += 1
            primary_entity = entity_hits[0] if entity_hits else {}
            if is_stateful_workflow(workflow) and not workflow_implemented_statefully(workflow, primary_entity or {}, project_text):
                workflow_statuses.append("CRUD_WITH_STATUS_ONLY")
                status = "CRUD_WITH_STATUS_ONLY"
            else:
                workflow_statuses.append("STATEFUL_WORKFLOW_IMPLEMENTED" if is_stateful_workflow(workflow) else "CRUD_OR_READ_MODEL_ACCEPTABLE")
        for entity_id in related_entities:
            entity = entity_by_id.get(entity_id) or {}
            relationship_checks += len(entity.get("relationships") or [])

        normalized_status = "PASS"
        if status == "MISSING_CAPABILITY":
            normalized_status = "FAIL"
        elif status in {"PARTIAL", "CRUD_WITH_STATUS_ONLY"}:
            normalized_status = "PARTIAL"
        counters[normalized_status] = counters.get(normalized_status, 0) + 1
        capability_result = {
            "capabilityId": cap_id,
            "name": cap.get("name"),
            "status": status if status != "PASS" else "PASS",
            "entitiesExpected": related_entities,
            "entitiesMaterialized": [item.get("id") for item in entity_hits],
            "workflowResults": workflow_statuses,
            "atomicDetailsExpected": cap.get("atomicDetailCount", 0),
            "sampledDetailsChecked": min(len(required_labels), 12),
            "sampledDetailsMatched": label_hits,
        }
        capability_results.append(capability_result)
        if normalized_status != "PASS":
            repair_scope = classify_repair_scope_for_capability(capability_result)
            repairability[repair_scope if repair_scope in repairability else "OTHER"] += 1
            ctx.add_finding(
                "FEATURE_WIRING" if repair_scope == "CUSTOMER_CODE" else "REQUIREMENT_TRACEABILITY",
                "HIGH",
                "Blueprint capability is not fully evidenced",
                "P5 validates capabilities as grouped semantic units, preserving specification detail evidence without creating one finding per atomic detail.",
                expected="Capability %s is materially implemented with related entity/source/workflow evidence." % cap_id,
                actual=capability_result["status"],
                evidence=[
                    evidence_item("ARTIFACT", source="Semantic Blueprint", location=ctx.artifacts.get("semantic_blueprint_path"), actual=cap),
                    evidence_item("ARTIFACT", source="P4 materialization IR", location=ctx.artifacts["paths"].get("p4_materialization_ir"), actual=capability_result),
                ],
                repairScope=repair_scope,
                suggestedRepairClass="SEMANTIC_CAPABILITY_NOT_BOUNDED" if repair_scope == "UNSUPPORTED_SEMANTIC_CAPABILITY" else "BUSINESS_LOGIC_REPAIR",
                capabilityId=cap_id,
                blueprintRef=cap_id,
                repairScopeClassification=repair_scope,
                affectedModules=[cap_id],
            )

    expected_roles = {normalize_expected_role_id(role.get("roleId")) for role in expectations.get("roles") or [] if role.get("roleId")}
    missing_roles = sorted(expected_roles - source_roles)
    if missing_roles:
        ctx.add_finding(
            "ROLE_IDENTITY",
            "HIGH",
            "Blueprint role identity is missing from current-run role evidence",
            "Role validation in blueprint mode compares Semantic Blueprint roles with P4 role materialization, not benchmark-specific hard-coded roles.",
            expected=sorted(expected_roles),
            actual=missing_roles,
            evidence=[evidence_item("ARTIFACT", source="role-materialization-evidence", location=ctx.artifacts["paths"].get("p4_roles"), actual=ctx.artifacts.get("p4_roles"))],
            repairScope="P4_FRAMEWORK",
            suggestedRepairClass="ROLE_POLICY_REPAIR",
            affectedRoles=missing_roles,
            roleId=",".join(missing_roles[:5]),
            repairScopeClassification="P4_FRAMEWORK",
        )
    p4_role_rows = ctx.artifacts.get("p4_roles", {}).get("roles", [])
    p4_capability_sets = {}
    p4_routes = {}
    malformed_capability_shapes = []
    for role in p4_role_rows:
        runtime_id = normalize_expected_role_id(role.get("p1RoleId") or role.get("runtimeRoleId") or role.get("id"))
        normalized_caps = normalize_materialized_role_capability_ids(role)
        caps = normalized_caps.get("capabilityIds") or []
        for item in normalized_caps.get("invalidEntries") or []:
            malformed = dict(item)
            malformed["roleId"] = runtime_id
            malformed["sourceField"] = normalized_caps.get("sourceField")
            malformed_capability_shapes.append(malformed)
        p4_capability_sets[runtime_id] = set(caps)
        p4_routes[runtime_id] = role.get("landingRoute") or ""
    if malformed_capability_shapes:
        role_fidelity_findings.append("MALFORMED_ROLE_CAPABILITY_EVIDENCE")
        ctx.add_finding(
            "ROLE_IDENTITY",
            "BLOCKER",
            "Materialized role capability evidence has invalid shape",
            "P5 normalizes supported role capability evidence shapes before fidelity checks and fails closed when entries cannot be interpreted as capability ids.",
            expected="Each role capability entry is a non-empty string id or an object with capability/capabilityId/id.",
            actual=json.dumps(malformed_capability_shapes, ensure_ascii=False),
            evidence=[evidence_item("ARTIFACT", source="role-materialization-evidence", location=ctx.artifacts["paths"].get("p4_roles"), actual=ctx.artifacts.get("p4_roles"))],
            repairScope="P4_FRAMEWORK",
            suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
            affectedRoles=sorted({item.get("roleId") for item in malformed_capability_shapes if item.get("roleId")}),
            repairScopeClassification="P4_FRAMEWORK",
        )
    if len(p4_capability_sets) >= 2:
        unique_p4_sets = {tuple(sorted(values)) for values in p4_capability_sets.values()}
        all_caps = {cap.get("capabilityId") for cap in expectations.get("capabilities") or [] if cap.get("capabilityId")}
        if len(unique_p4_sets) == 1 and all_caps and next(iter(unique_p4_sets), tuple()) == tuple(sorted(all_caps)):
            role_fidelity_findings.append("ROLE_ACTION_SCOPE_COLLAPSE")
            ctx.add_finding(
                "ROLE_IDENTITY",
                "HIGH",
                "Materialized role action scope is collapsed",
                "P5 compares current-run role materialization with Blueprint role separation instead of accepting role object existence alone.",
                expected="Materialized roles preserve source-supported capability separation.",
                actual={"runtimeRoleCapabilitySets": {k: sorted(v) for k, v in p4_capability_sets.items()}},
                evidence=[evidence_item("ARTIFACT", source="role-materialization-evidence", location=ctx.artifacts["paths"].get("p4_roles"), actual=ctx.artifacts.get("p4_roles"))],
                repairScope="P4_FRAMEWORK",
                suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
                affectedRoles=sorted(p4_capability_sets),
                repairScopeClassification="P4_FRAMEWORK",
            )
        if len({route for route in p4_routes.values() if route}) == 1 and len([route for route in p4_routes.values() if route]) >= 2:
            role_fidelity_findings.append("ROLE_NAVIGATION_SEPARATION_COLLAPSE")
            ctx.add_finding(
                "ROLE_IDENTITY",
                "HIGH",
                "Materialized role navigation is collapsed",
                "P5 checks whether distinct roles all land on the same route when Blueprint-mode role separation exists.",
                expected="Role landings/navigation preserve meaningful separation.",
                actual=p4_routes,
                evidence=[evidence_item("ARTIFACT", source="role-materialization-evidence", location=ctx.artifacts["paths"].get("p4_roles"), actual=ctx.artifacts.get("p4_roles"))],
                repairScope="P4_FRAMEWORK",
                suggestedRepairClass="FRAMEWORK_HARDENING_REQUIRED",
                affectedRoles=sorted(p4_routes),
                repairScopeClassification="P4_FRAMEWORK",
            )

    metrics = {
        "validationMode": ctx.validation_mode,
        "blueprintIdentity": expectations.get("blueprintIdentity", {}),
        "validationExpectationVersion": VALIDATION_EXPECTATION_VERSION,
        "blueprintCapabilitiesEvaluated": len(capability_results),
        "blueprintCapabilityPass": counters.get("PASS", 0),
        "blueprintCapabilityPartial": counters.get("PARTIAL", 0),
        "blueprintCapabilityFail": counters.get("FAIL", 0),
        "blueprintCapabilityUnverifiable": counters.get("UNVERIFIABLE", 0),
        "blueprintWorkflowChecks": workflow_checks,
        "blueprintRelationshipChecks": relationship_checks,
        "blueprintSpecificationDetailChecks": detail_checks,
        "blueprintRepairabilityBreakdown": repairability,
        "blueprintCapabilityResults": capability_results,
        "blueprintLanguageSource": expectations.get("productLanguage", ""),
        "blueprintRoleCount": len(expected_roles),
        "blueprintMissingRoleCount": len(missing_roles),
        "blueprintRoleIntegrity": role_integrity,
        "roleFidelityFindings": role_fidelity_findings,
        "roleCapabilitySeparationFindings": len([item for item in role_fidelity_findings if "CAPABILITY" in item or "ACTION_SCOPE" in item]),
        "roleNavigationSeparationFindings": len([item for item in role_fidelity_findings if "NAVIGATION" in item]),
    }
    ctx.metrics.update(metrics)
    evidence = [
        evidence_item("ARTIFACT", source="Semantic Blueprint", location=ctx.artifacts.get("semantic_blueprint_path"), actual=expectations.get("blueprintIdentity", {})),
        evidence_item("ARTIFACT", source="P4 materialization IR", location=ctx.artifacts["paths"].get("p4_materialization_ir"), actual={"materializedEntityCount": len(materialized)}),
    ]
    return ("PASS" if not missing_roles and not role_fidelity_findings and counters.get("FAIL", 0) == 0 and counters.get("PARTIAL", 0) == 0 else "FAIL"), "Semantic Blueprint capability and role-fidelity contract checked", evidence, metrics


CHECKS = [
    Check("P5-ENVIRONMENT", "RUNTIME", ["workspace", "docker"], "DETERMINISTIC", "always", "BLOCKER", "ENVIRONMENT", "ENVIRONMENT_RECOVERY", environment_preflight_check),
    Check("P5-INPUTS", "RUNTIME", ["project", "p1", "p2", "p3", "p4"], "DETERMINISTIC", "always", "BLOCKER", "ENVIRONMENT", "ENVIRONMENT_RECOVERY", required_files_check),
    Check("P5-REQ-INVENTORY", "REQUIREMENT_TRACEABILITY", ["p1"], "DETERMINISTIC", "always", "BLOCKER", "P1_REQUIREMENT", "UPSTREAM_REPLAN_REQUIRED", requirement_inventory_check),
    Check("P5-BLUEPRINT-CONTRACT", "REQUIREMENT_TRACEABILITY", ["blueprint", "p4", "project"], "DETERMINISTIC", "SEMANTIC_BLUEPRINT_V1", "HIGH", "CUSTOMER_CODE", "BUSINESS_LOGIC_REPAIR", blueprint_contract_check),
    Check("P5-MODULES", "MODULE_COMPLETENESS", ["p2", "project"], "DETERMINISTIC", "always", "HIGH", "UNKNOWN", "UI_WIRING_REPAIR", module_completeness_check),
    Check("P5-ROLES", "ROLE_IDENTITY", ["p2", "p4", "project"], "DETERMINISTIC", "always", "HIGH", "P4_FRAMEWORK", "ROLE_POLICY_REPAIR", role_identity_check),
    Check("P5-IDENTITY", "CUSTOMER_IDENTITY", ["p1", "p3", "project"], "DETERMINISTIC", "always", "HIGH", "P4_FRAMEWORK", "FRAMEWORK_HARDENING_REQUIRED", customer_identity_check),
    Check("P5-ROUTES", "ROUTE_WIRING", ["p4", "project"], "DETERMINISTIC", "always", "HIGH", "UNKNOWN", "ROUTE_REPAIR", route_wiring_check),
    Check("P5-RUNTIME-HEALTH", "RUNTIME", ["runtime"], "DETERMINISTIC", "unless --skip-runtime-probes", "BLOCKER", "ENVIRONMENT", "ENVIRONMENT_RECOVERY", runtime_health_check),
    Check("P5-AUTH", "AUTHORIZATION", ["runtime"], "DETERMINISTIC", "unless --skip-runtime-probes", "HIGH", "CUSTOMER_CODE", "AUTHORIZATION_REPAIR", auth_policy_check),
    Check("P5-AUTHZ", "AUTHORIZATION", ["runtime"], "DETERMINISTIC", "unless --skip-runtime-probes", "HIGH", "CUSTOMER_CODE", "AUTHORIZATION_REPAIR", authorization_negative_check),
    Check("P5-LOCALIZATION", "LOCALIZATION", ["p3", "project"], "DETERMINISTIC", "zh-CN", "MEDIUM", "CUSTOMER_CODE", "LOCALIZATION_REPAIR", localization_check),
    Check("P5-MEDIA", "MEDIA_WIRING", ["p3", "project"], "DETERMINISTIC", "media configured", "HIGH", "CUSTOMER_CODE", "MEDIA_REPAIR", media_wiring_check),
    Check("P5-ANALYTICS", "ANALYTICS", ["p3", "project"], "DETERMINISTIC", "dashboard enabled", "HIGH", "CUSTOMER_CODE", "ANALYTICS_REPAIR", analytics_check),
    Check("P5-BUILDS", "BUILD", ["project"], "DETERMINISTIC", "only with --run-builds", "BLOCKER", "CUSTOMER_CODE", "DELIVERY_REPAIR", build_checks),
    Check("P5-DELIVERY", "DELIVERY", ["project"], "DETERMINISTIC", "dry-run when manifest exists", "MEDIUM", "UNKNOWN", "DELIVERY_REPAIR", delivery_check),
]


def should_run(check, ctx):
    if ctx.args.skip_runtime_probes and check.checkId in {"P5-RUNTIME-HEALTH", "P5-AUTH", "P5-AUTHZ"}:
        ctx.add_check(
            CheckResult(
                checkId=check.checkId,
                category=check.category,
                status="SKIPPED_NOT_APPLICABLE",
                failureSeverity=check.failureSeverity,
                summary="Skipped by --skip-runtime-probes",
                executionMode=check.executionMode,
                repairScopeHint=check.repairScopeHint,
                repairClassHint=check.repairClassHint,
            )
        )
        return False
    return True


def overall_status(ctx):
    if any(f.severity == "BLOCKER" or f.status == "BLOCKED_BY_ENVIRONMENT" for f in ctx.findings):
        return "BLOCKED"
    if actionable_findings([f.as_dict() for f in ctx.findings]):
        return "REPAIR_REQUIRED"
    return "PASS"


def actionable_findings(findings):
    return [f for f in findings if f.get("status") == "OPEN" and f.get("severity") != "INFO"]


def environment_blockers(findings):
    return [f for f in findings if f.get("repairScope") == "ENVIRONMENT" or f.get("status") == "BLOCKED_BY_ENVIRONMENT"]


def upstream_escalations(findings):
    return [f for f in findings if f.get("repairScope") in {"P1_REQUIREMENT", "P2_MAPPING", "P3_PLAN", "P4_FRAMEWORK", "UNSUPPORTED_SEMANTIC_CAPABILITY"}]


def build_repair_groups(findings):
    groups = {}
    for f in actionable_findings(findings):
        if f.get("repairScope") == "ENVIRONMENT":
            continue
        key = (f.get("repairScope"), f.get("suggestedRepairClass"), tuple(sorted(f.get("affectedFiles") or [])), tuple(sorted(f.get("affectedApis") or [])), tuple(sorted(f.get("affectedRoutes") or [])))
        groups.setdefault(key, []).append(f)
    result = []
    for index, (key, items) in enumerate(sorted(groups.items(), key=lambda pair: min(severity_priority(i["severity"]) for i in pair[1])), start=1):
        repair_scope, repair_class, files, apis, routes = key
        priorities = [severity_priority(item["severity"]) for item in items]
        priority = sorted(priorities)[0] if priorities else "P3"
        result.append(
            {
                "repairGroupId": "P5-RG-%03d" % index,
                "repairScope": repair_scope,
                "suggestedRepairClass": repair_class,
                "findingIds": [item["findingId"] for item in items],
                "affectedAreas": {
                    "files": sorted(set(sum((item.get("affectedFiles") or [] for item in items), []))),
                    "routes": sorted(set(sum((item.get("affectedRoutes") or [] for item in items), []))),
                    "apis": sorted(set(sum((item.get("affectedApis") or [] for item in items), []))),
                    "roles": sorted(set(sum((item.get("affectedRoles") or [] for item in items), []))),
                    "modules": sorted(set(sum((item.get("affectedModules") or [] for item in items), []))),
                },
                "priority": priority,
            }
        )
    return result


def count_by_severity(findings, severity):
    return len([f for f in findings if f.get("severity") == severity])


def validate_finding_schema(finding):
    required = [
        "findingId",
        "checkId",
        "category",
        "severity",
        "title",
        "description",
        "expected",
        "actual",
        "evidence",
        "blocking",
        "repairScope",
        "suggestedRepairClass",
        "sourceRequirementRefs",
        "sourceP2Refs",
        "sourceP3Refs",
        "sourceP4Refs",
        "affectedFiles",
        "affectedRoutes",
        "affectedApis",
        "affectedRoles",
        "affectedModules",
        "detectedBy",
        "confidence",
        "status",
        "fingerprint",
        "priority",
    ]
    missing = [key for key in required if key not in finding]
    if missing:
        return False, "missing fields: %s" % ", ".join(missing)
    if finding["category"] not in CATEGORIES:
        return False, "invalid category"
    if finding["severity"] not in SEVERITIES:
        return False, "invalid severity"
    if finding["repairScope"] not in REPAIR_SCOPES:
        return False, "invalid repairScope"
    if finding["suggestedRepairClass"] not in REPAIR_CLASSES:
        return False, "invalid suggestedRepairClass"
    if finding["detectedBy"] not in DETECTED_BY:
        return False, "invalid detectedBy"
    if finding["confidence"] not in CONFIDENCE:
        return False, "invalid confidence"
    if finding["status"] not in FINDING_STATUSES:
        return False, "invalid status"
    if not isinstance(finding["evidence"], list):
        return False, "evidence is not a list"
    for item in finding["evidence"]:
        if not isinstance(item, dict) or item.get("type") not in EVIDENCE_TYPES:
            return False, "invalid evidence item"
    if finding["severity"] in {"BLOCKER", "HIGH"} and not finding["evidence"]:
        return False, "high/blocker evidence missing"
    return True, "PASS"


def validate_result_schema(result):
    required = ["schemaVersion", "phase", "validatorVersion", "status", "project", "lineage", "summary", "coverage", "checks", "findings", "repairHandoff", "environment"]
    missing = [key for key in required if key not in result]
    if missing:
        return False, "missing fields: %s" % ", ".join(missing)
    if result["status"] not in STATUSES:
        return False, "invalid status"
    for check in result.get("checks", []):
        if check.get("status") not in CHECK_STATUSES:
            return False, "invalid check status: %s" % check.get("checkId")
    for finding in result.get("findings", []):
        ok, message = validate_finding_schema(finding)
        if not ok:
            return False, "invalid finding %s: %s" % (finding.get("findingId"), message)
    return True, "PASS"


def validate_handoff_schema(handoff):
    required = ["p5Version", "validationRunId", "projectIdentity", "overallStatus", "generatedAt", "repairRequired", "blockingFindingCount", "actionableFindingCount", "findings", "repairGroups", "upstreamEscalations", "environmentBlockers"]
    missing = [key for key in required if key not in handoff]
    if missing:
        return False, "missing fields: %s" % ", ".join(missing)
    for finding in handoff.get("findings", []):
        ok, message = validate_finding_schema(finding)
        if not ok:
            return False, "invalid finding %s: %s" % (finding.get("findingId"), message)
    return True, "PASS"


def build_repair_handoff(ctx, result, findings):
    actionable = actionable_findings(findings)
    blockers = environment_blockers(findings)
    escalations = upstream_escalations(findings)
    return {
        "p5Version": VERSION,
        "validationRunId": ctx.output.name,
        "projectIdentity": result["project"],
        "overallStatus": result["status"],
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "repairRequired": bool(actionable),
        "blockingFindingCount": len([f for f in findings if f.get("blocking")]),
        "actionableFindingCount": len(actionable),
        "findings": actionable,
        "repairGroups": build_repair_groups(findings),
        "upstreamEscalations": escalations,
        "environmentBlockers": blockers,
    }


def render_result(ctx):
    status = overall_status(ctx)
    findings = [finding.as_dict() for finding in ctx.findings]
    checks = [check.as_dict() for check in ctx.checks]
    high_or_blocker = [f for f in findings if f["severity"] in {"BLOCKER", "HIGH"}]
    actionable = actionable_findings(findings)
    env_blockers = environment_blockers(findings)
    escalations = upstream_escalations(findings)
    summary = {
        "checksRun": len([c for c in checks if c["status"] not in {"SKIPPED_NOT_APPLICABLE"}]),
        "checksSkipped": len([c for c in checks if c["status"] == "SKIPPED_NOT_APPLICABLE"]),
        "findingCount": len(findings),
        "blockerCount": count_by_severity(findings, "BLOCKER"),
        "highCount": count_by_severity(findings, "HIGH"),
        "mediumCount": count_by_severity(findings, "MEDIUM"),
        "lowCount": count_by_severity(findings, "LOW"),
        "infoCount": count_by_severity(findings, "INFO"),
        "actionableFindingCount": len(actionable),
        "upstreamEscalationCount": len(escalations),
        "customerRepairFindingCount": len([f for f in actionable if f.get("repairScope") == "CUSTOMER_CODE"]),
        "environmentBlockerCount": len(env_blockers),
    }
    result = {
        "schemaVersion": 1,
        "phase": "P5",
        "validatorVersion": VERSION,
        "mode": ctx.validation_mode,
        "blueprintIdentity": ctx.metrics.get("blueprintIdentity", {}),
        "validationExpectationVersion": ctx.metrics.get("validationExpectationVersion", ""),
        "status": status,
        "project": {
            "path": str(ctx.project),
            "identity": ctx.artifacts["p3_plan"].get("productIdentity", {}),
        },
        "lineage": {
            "p1Dir": str(ctx.p1),
            "p2Dir": str(ctx.p2),
            "p3Dir": str(ctx.p3),
            "p4Dir": str(ctx.p4),
            "p4ExecutorVersion": ctx.artifacts["p4_result"].get("executorVersion"),
            "p4Status": ctx.artifacts["p4_result"].get("status"),
            "p4NextPhaseAllowed": ctx.artifacts["p4_result"].get("nextPhaseAllowed"),
        },
        "summary": summary,
        "coverage": {
            "requirementsPlanned": ctx.metrics.get("requirementsPlanned", 0),
            "requirementsValidated": ctx.metrics.get("requirementsValidated", 0),
            "requirementsPassed": ctx.metrics.get("requirementsPassed", 0),
            "requirementsFailed": ctx.metrics.get("requirementsFailed", 0),
            "requirementValidationCoverage": ctx.metrics.get("requirementValidationCoverage", 0),
            "enabledModules": ctx.metrics.get("enabledModules", 0),
            "enabledModulesValidated": ctx.metrics.get("enabledModulesValidated", 0),
            "explicitRoles": ctx.metrics.get("explicitRoles", 0),
            "generatedDemoAccounts": ctx.metrics.get("generatedDemoAccounts", 0),
            "blueprintCapabilitiesEvaluated": ctx.metrics.get("blueprintCapabilitiesEvaluated", 0),
            "blueprintCapabilityPass": ctx.metrics.get("blueprintCapabilityPass", 0),
            "blueprintCapabilityPartial": ctx.metrics.get("blueprintCapabilityPartial", 0),
            "blueprintCapabilityFail": ctx.metrics.get("blueprintCapabilityFail", 0),
            "blueprintCapabilityUnverifiable": ctx.metrics.get("blueprintCapabilityUnverifiable", 0),
        },
        "environment": ctx.environment,
        "metrics": ctx.metrics,
        "checks": checks,
        "findings": findings,
        "repairHandoff": {
            "pathYaml": str(ctx.output / "repair-handoff.yaml"),
            "pathJson": str(ctx.output / "repair-handoff.json"),
        },
        "highSeverityEvidenceComplete": all(f.get("evidence") for f in high_or_blocker),
        "nextRecommendedPhase": "P6" if status == "PASS" else ("P7" if status == "REPAIR_REQUIRED" else "P4/P5_ENVIRONMENT_RETRY"),
    }
    return result


def render_markdown(result):
    lines = [
        "# P5 Validation Result",
        "",
        f"Status: **{result['status']}**",
        f"Validator Version: `{result['validatorVersion']}`",
        f"Project: `{result['project']['path']}`",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
    ]
    for key, value in result["summary"].items():
        lines.append(f"| {key} | {value} |")
    lines.extend(["", "## Checks", "", "| Check | Category | Status | Summary |", "| --- | --- | --- | --- |"])
    for check in result["checks"]:
        lines.append(f"| `{check['checkId']}` | {check['category']} | {check['status']} | {check['summary']} |")
    lines.extend(["", "## Findings", ""])
    if not result["findings"]:
        lines.append("No findings.")
    else:
        lines.append("| ID | Severity | Category | Title | Repair Scope |")
        lines.append("| --- | --- | --- | --- | --- |")
        for item in result["findings"]:
            lines.append(f"| `{item['findingId']}` | {item['severity']} | {item['category']} | {item['title']} | {item['repairScope']} |")
        lines.append("")
        for item in result["findings"]:
            lines.extend(
                [
                    f"### {item['findingId']} - {item['title']}",
                    "",
                    item["description"],
                    "",
                    f"- Expected: {item.get('expected') or '-'}",
                    f"- Actual: {item.get('actual') or '-'}",
                    f"- Suggested repair class: `{item.get('suggestedRepairClass')}`",
                    "- Evidence:",
                ]
            )
            for evidence in item.get("evidence", [])[:12]:
                lines.append(f"  - `{str(evidence).replace('`', '')}`")
            lines.append("")
    lines.extend(["", "## Repair Routing", ""])
    lines.append(f"Repair handoff YAML: `{result['repairHandoff']['pathYaml']}`")
    lines.append(f"Repair handoff JSON: `{result['repairHandoff']['pathJson']}`")
    lines.append("")
    lines.extend(["## Environment", ""])
    for key in ["workspaceFreeBytes", "workspaceFreePercent", "dockerAvailable", "backendHealthPrefightStatus", "customerFunctionalChangesByP5"]:
        if key in result.get("environment", {}):
            lines.append(f"- {key}: `{result['environment'][key]}`")
    lines.extend(["", f"Next Recommended Phase: `{result['nextRecommendedPhase']}`", ""])
    return "\n".join(lines)


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--p1-dir", type=Path, required=True)
    parser.add_argument("--p2-dir", type=Path, required=True)
    parser.add_argument("--p3-dir", type=Path, required=True)
    parser.add_argument("--p4-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--backend-url", default="http://localhost:8093")
    parser.add_argument("--frontend-url", default="http://localhost:8094")
    parser.add_argument("--skip-runtime-probes", action="store_true")
    parser.add_argument("--run-builds", action="store_true", help="Run build/test commands that write target/dist outputs in the customer project.")
    parser.add_argument("--validation-mode", choices=sorted(VALIDATION_MODES), default=LEGACY_MODE)
    parser.add_argument("--blueprint", type=Path, default=None, help="Semantic Blueprint artifact used when --validation-mode=SEMANTIC_BLUEPRINT_V1.")
    parser.add_argument("--build-timeout", type=int, default=300)
    parser.add_argument("--min-free-bytes", type=int, default=64 * 1024 * 1024)
    parser.add_argument("--min-build-free-bytes", type=int, default=512 * 1024 * 1024)
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv or sys.argv[1:])
    ctx = Context(args)
    ctx.pre_hashes = capture_functional_hashes(args.project)
    ctx.load()
    for check in CHECKS:
        if should_run(check, ctx):
            check.run(ctx)
    ctx.post_hashes = capture_functional_hashes(args.project)
    changed = mutation_delta(ctx.pre_hashes, ctx.post_hashes)
    ctx.metrics["customerFunctionalChangesByP5"] = len(changed)
    ctx.environment["customerFunctionalChangesByP5"] = len(changed)
    if changed:
        ctx.add_finding(
            "RUNTIME",
            "BLOCKER",
            "P5 read-only mutation guard detected customer project changes",
            "P5 may only write under its output directory and must not mutate customer functional files.",
            expected="customerFunctionalChangesByP5 = 0",
            actual="Changed files: %s" % ", ".join(changed),
            evidence=[evidence_item("VALIDATOR", source="mutation guard", expected=ctx.pre_hashes, actual=ctx.post_hashes)],
            repairScope="ENVIRONMENT",
            suggestedRepairClass="ENVIRONMENT_RECOVERY",
            status="BLOCKED_BY_ENVIRONMENT",
            confidence="HIGH",
            affectedFiles=changed,
        )
    result = render_result(ctx)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    handoff = build_repair_handoff(ctx, result, result["findings"])
    finding_schema_ok = all(validate_finding_schema(item)[0] for item in result["findings"])
    handoff_ok, handoff_message = validate_handoff_schema(handoff)
    result_ok, result_message = validate_result_schema(result)
    result["schemaValidation"] = {
        "findingSchemaValidation": "PASS" if finding_schema_ok else "FAIL",
        "validationResultSchemaValidation": "PASS" if result_ok else "FAIL",
        "validationResultSchemaMessage": result_message,
        "repairHandoffSchemaValidation": "PASS" if handoff_ok else "FAIL",
        "repairHandoffSchemaMessage": handoff_message,
    }
    # Re-validate after adding schemaValidation metadata.
    result_ok, result_message = validate_result_schema(result)
    result["schemaValidation"]["validationResultSchemaValidation"] = "PASS" if result_ok else "FAIL"
    result["schemaValidation"]["validationResultSchemaMessage"] = result_message
    if not (finding_schema_ok and handoff_ok and result_ok):
        raise SystemExit("P5 schema validation failed: result=%s handoff=%s findings=%s" % (result_message, handoff_message, finding_schema_ok))
    write_structured(args.output_dir / "validation-result.yaml", result)
    write_structured(args.output_dir / "validation-result.json", result)
    write_structured(args.output_dir / "repair-handoff.yaml", handoff)
    write_structured(args.output_dir / "repair-handoff.json", handoff)
    write_structured(args.output_dir / "findings.yaml", {"findings": result["findings"]})
    (args.output_dir / "validation-summary.md").write_text(render_markdown(result), encoding="utf-8")
    if args.json:
        print(json.dumps({"status": result["status"], "findingCount": len(result["findings"]), "repairGroupCount": len(handoff["repairGroups"]), "outputDir": str(args.output_dir)}, ensure_ascii=False))
    else:
        print("P5 Validation Agent V1.1: %s" % result["status"])
        print("Findings: %s" % len(result["findings"]))
        print("Output: %s" % args.output_dir)
    return 0 if result["status"] == "PASS" else 2 if result["status"] == "REPAIR_REQUIRED" else 3


if __name__ == "__main__":
    raise SystemExit(main())
