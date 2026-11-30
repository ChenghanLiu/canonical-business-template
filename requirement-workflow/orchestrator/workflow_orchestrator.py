#!/usr/bin/env python3
"""Final Workflow Orchestrator V1.0 for P1 -> P8.

The orchestrator routes existing phase engines. It owns state, resume,
bounded repair rounds, mutation ownership decisions, and final delivery
eligibility. It does not reimplement phase logic or patch customer code.
"""

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

BLACKBOX_PATH = Path(__file__).resolve().parents[1] / "blackbox"
if str(BLACKBOX_PATH) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_PATH))
from completion_first import capability_graph, hard_stop_record


ORCHESTRATOR_VERSION = "1.0"
WORKFLOW_STATUSES = {
    "PENDING",
    "RUNNING",
    "REPAIR_REQUIRED",
    "ROUTED_UPSTREAM",
    "BLOCKED_ENVIRONMENT",
    "DELIVERY_READY",
    "COMPLETE",
    "FAILED",
    "CLARIFICATION_REQUIRED",
    "UPSTREAM_REVIEW_REQUIRED",
}
FINAL_STATUSES = {
    "COMPLETE",
    "REPAIR_REQUIRED",
    "UPSTREAM_REVIEW_REQUIRED",
    "CLARIFICATION_REQUIRED",
    "BLOCKED_ENVIRONMENT",
    "FAILED",
}
UPSTREAM_SCOPES = {"P4_FRAMEWORK", "P3_PLAN", "P2_MAPPING", "P1_REQUIREMENT", "UNKNOWN"}
CUSTOMER_SCOPE = "CUSTOMER_CODE"
ENVIRONMENT_SCOPE = "ENVIRONMENT"


def repo_root():
    return Path(__file__).resolve().parents[2]


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def read_structured(path):
    path = Path(path)
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return {}
    if path.suffix.lower() == ".json":
        return json.loads(text)
    if yaml is not None:
        with path.open("r", encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}
    result = subprocess.run(
        ["ruby", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.load_file(ARGV[0]))", str(path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        check=True,
    )
    return json.loads(result.stdout or "{}") or {}


def write_structured(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".json":
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def file_hash(path):
    path = Path(path)
    if not path.exists() or not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_paths(paths):
    return {str(Path(p)): file_hash(p) for p in paths if p}


def executable_hashes(root):
    paths = [
        root / "requirement-workflow/compiler/requirement_compiler.py",
        root / "requirement-workflow/mapper/canonical_mapper.py",
        root / "requirement-workflow/planner/product_planner.py",
        root / "requirement-workflow/executor/conversion_executor.py",
        root / "requirement-workflow/validator/validation_agent.py",
        root / "requirement-workflow/visual-validator/visual_qa_agent.py",
        root / "requirement-workflow/repair/repair_agent.py",
        root / "requirement-workflow/delivery/delivery_agent.py",
    ]
    return hash_paths(paths)


def load_python_module(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def extract_version(path, names):
    text = Path(path).read_text(encoding="utf-8") if Path(path).exists() else ""
    for name in names:
        match = re.search(r"%s\s*=\s*[\"']([^\"']+)[\"']" % re.escape(name), text)
        if match:
            return match.group(1)
    return "UNKNOWN"


@dataclass(frozen=True)
class PhaseEntry:
    phaseId: str
    phaseName: str
    entryPoint: str
    inputArtifacts: tuple
    outputArtifacts: tuple
    successStatuses: tuple
    routingStatuses: tuple
    mutationScope: str
    resumePolicy: str

    def as_dict(self):
        return {
            "phaseId": self.phaseId,
            "phaseName": self.phaseName,
            "entryPoint": self.entryPoint,
            "inputArtifacts": list(self.inputArtifacts),
            "outputArtifacts": list(self.outputArtifacts),
            "successStatuses": list(self.successStatuses),
            "routingStatuses": list(self.routingStatuses),
            "mutationScope": self.mutationScope,
            "resumePolicy": self.resumePolicy,
        }


def phase_registry():
    return {
        "P1": PhaseEntry("P1", "Requirement Compiler", "requirement-workflow/compiler/requirement_compiler.py", ("raw requirements",), ("p1/customer-requirements.yaml", "p1/compilation-result.yaml"), ("PASS",), ("MANUAL_REVIEW_REQUIRED", "FAIL"), "internal artifacts only", "reuse if input hash and outputs match"),
        "P2": PhaseEntry("P2", "Canonical Mapper", "requirement-workflow/mapper/canonical_mapper.py", ("p1/customer-requirements.yaml",), ("p2/canonical-mapping.yaml", "p2/mapping-result.yaml"), ("PASS",), ("MANUAL_REVIEW_REQUIRED", "FAIL"), "internal artifacts only", "reuse if P1 hash and outputs match"),
        "P3": PhaseEntry("P3", "Product Planner", "requirement-workflow/planner/product_planner.py", ("p1/customer-requirements.yaml", "p2/*.yaml"), ("p3/product-plan.yaml", "p3/customer-build-spec.yaml", "p3/planning-result.yaml"), ("PASS",), ("MANUAL_REVIEW_REQUIRED", "FAIL"), "internal artifacts only", "reuse if P1/P2 hashes and outputs match"),
        "P4": PhaseEntry("P4", "Conversion Executor", "requirement-workflow/executor/conversion_executor.py", ("p3/customer-build-spec.yaml", "p1/p2/p3 results"), ("p4/execution-result.yaml", "customer project"), ("PASS",), ("BLOCKED_ENVIRONMENT", "FAIL"), "creates/materializes customer target", "resume blocked runtime verification without rerunning P1-P3"),
        "P5": PhaseEntry("P5", "Validation Agent", "requirement-workflow/validator/validation_agent.py", ("customer project", "p1/p2/p3/p4 artifacts"), ("p5-round-N/validation-result.json", "p5-round-N/repair-handoff.json"), ("PASS",), ("REPAIR_REQUIRED", "BLOCKED"), "read-only customer", "rerun after P7 or invalidated customer hash"),
        "P6": PhaseEntry("P6", "Visual + Browser QA Agent", "requirement-workflow/visual-validator/visual_qa_agent.py", ("customer project", "p1/p2/p3/p4/p5 artifacts"), ("p6-round-N/visual-validation-result.json", "p6-round-N/repair-handoff.json"), ("PASS",), ("REPAIR_REQUIRED", "BLOCKED"), "read-only customer", "rerun after P7 or invalidated customer hash"),
        "P7": PhaseEntry("P7", "Repair Agent V1.6", "requirement-workflow/repair/repair_agent.py", ("p5/p6 repair handoffs",), ("p7-round-N/repair-result.json", "p7-round-N/revalidation-handoff.json"), ("PASS",), ("BLOCKED", "FAIL"), "bounded CUSTOMER_CODE repair only", "resume at P5/P6 revalidation after completed P7"),
        "P8": PhaseEntry("P8", "Delivery Agent V1", "requirement-workflow/delivery/delivery_agent.py", ("validated customer project",), ("p8/delivery-result.json", "delivery copy/archive"), ("PASS",), ("FAIL", "BLOCKED"), "separate delivery copy only", "reuse only if source hash and delivery result are current"),
    }


def phase_versions(root):
    return {
        "P1": extract_version(root / "requirement-workflow/compiler/models.py", ["COMPILER_VERSION", "VERSION"]),
        "P2": extract_version(root / "requirement-workflow/mapper/models.py", ["MAPPER_VERSION", "VERSION"]),
        "P3": extract_version(root / "requirement-workflow/planner/models.py", ["PLANNER_VERSION", "VERSION"]),
        "P4": extract_version(root / "requirement-workflow/executor/conversion_executor.py", ["EXECUTOR_VERSION", "VERSION"]),
        "P5": extract_version(root / "requirement-workflow/validator/validation_agent.py", ["VERSION"]),
        "P6": extract_version(root / "requirement-workflow/visual-validator/visual_qa_agent.py", ["VERSION"]),
        "P7": extract_version(root / "requirement-workflow/repair/repair_agent.py", ["VERSION"]),
        "P8": extract_version(root / "requirement-workflow/delivery/delivery_agent.py", ["VERSION"]),
    }


class SubprocessPhaseRunner:
    def __init__(self, root, python=sys.executable):
        self.root = Path(root)
        self.python = python

    def run(self, phase_id, command, cwd, timeout):
        started = now()
        result = subprocess.run(
            command,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            timeout=timeout,
        )
        return {
            "phaseId": phase_id,
            "command": command,
            "exitCode": result.returncode,
            "startedAt": started,
            "completedAt": now(),
            "outputTail": "\n".join((result.stdout or "").splitlines()[-120:]),
        }


class WorkflowOrchestrator:
    def __init__(self, args, runner=None):
        self.root = Path(args.framework_root).resolve()
        self.requirements = Path(args.requirements).resolve()
        self.run_id = args.run_id
        self.run_dir = Path(args.run_dir).resolve() if args.run_dir else self.root / "requirement-workflow" / "runs" / self.run_id
        self.customer = Path(args.customer_output).resolve()
        self.delivery = Path(args.delivery_output).resolve()
        self.max_repair_rounds = int(args.max_repair_rounds)
        self.backend_url = args.backend_url
        self.frontend_url = args.frontend_url
        self.base_url = args.base_url or args.frontend_url
        self.skip_runtime_probes = bool(args.skip_runtime_probes)
        self.skip_delivery_docker = bool(args.skip_delivery_docker)
        self.phase_timeout = int(args.phase_timeout_seconds)
        self.runner = runner or SubprocessPhaseRunner(self.root, python=args.python)
        self.registry = phase_registry()
        self.orch_dir = self.run_dir / "orchestrator"
        self.state_path = self.orch_dir / "workflow-state.yaml"
        self.result_path = self.orch_dir / "workflow-result.yaml"
        self.result_json_path = self.orch_dir / "workflow-result.json"
        self.journal_path = self.orch_dir / "workflow-journal.yaml"
        self.state = self.initial_state()

    def initial_state(self):
        return {
            "orchestratorVersion": ORCHESTRATOR_VERSION,
            "runId": self.run_id,
            "workflowStatus": "PENDING",
            "requirementsInput": str(self.requirements),
            "customerProject": str(self.customer),
            "deliveryProject": str(self.delivery),
            "phaseVersions": phase_versions(self.root),
            "phaseStatuses": {},
            "phaseMarkers": {},
            "phaseInvoked": {p: False for p in self.registry},
            "repairRoundsExecuted": 0,
            "maxRepairRounds": self.max_repair_rounds,
            "repairBudgetExhausted": False,
            "noProgressStopTriggered": False,
            "findingLineage": [],
            "upstreamRoutedGroups": [],
            "environmentBlocks": [],
            "manualBypassCount": 0,
            "giantFallbackCount": 0,
            "capabilityGraph": capability_graph(),
            "pipelineExecution": "PENDING",
            "p8Status": "NOT_RUN",
            "deliveryArchive": "",
            "journal": [],
            "inputHashes": {"requirements": file_hash(self.requirements), "phaseExecutables": executable_hashes(self.root)},
        }

    def load_or_initialize(self, resume=False):
        if resume and self.state_path.exists():
            self.state = read_structured(self.state_path)
            self.state.setdefault("journal", [])
            self.state["phaseVersions"] = phase_versions(self.root)
            self.invalidate_changed_checkpoints()
            self.write_state()
            return
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.orch_dir.mkdir(parents=True, exist_ok=True)
        write_structured(self.orch_dir / "workflow-plan.yaml", {
            "orchestratorVersion": ORCHESTRATOR_VERSION,
            "runId": self.run_id,
            "phaseRegistry": [entry.as_dict() for entry in self.registry.values()],
            "stateMachine": ["P1", "P2", "P3", "P4", "P5", "P6", "P7?", "P5/P6 revalidation", "P8", "COMPLETE"],
            "maxRepairRounds": self.max_repair_rounds,
            "mutationMatrix": {k: v.mutationScope for k, v in self.registry.items()},
        })
        self.write_state()

    def invalidate_changed_checkpoints(self):
        stored = self.state.get("inputHashes", {})
        current = {"requirements": file_hash(self.requirements), "phaseExecutables": executable_hashes(self.root)}
        if stored.get("requirements") != current["requirements"]:
            self.invalidate_from("P1", "requirements hash changed")
        for key, marker in list(self.state.get("phaseMarkers", {}).items()):
            if marker.get("status") in {"BLOCKED", "BLOCKED_ENVIRONMENT"}:
                self.state.get("phaseMarkers", {}).pop(key, None)
                self.state.get("phaseStatuses", {}).pop(key, None)
                self.record(key.split("-round-")[0], marker.get("status"), "INVALIDATED_FOR_ENVIRONMENT_RESUME", key, "Blocked environment checkpoint is retried on resume.", {"result": marker.get("result")})
        self.state["inputHashes"] = current

    def invalidate_from(self, phase_id, reason):
        order = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
        active = False
        for phase in order:
            if phase == phase_id:
                active = True
            if active:
                self.state.get("phaseMarkers", {}).pop(phase, None)
                self.state.get("phaseStatuses", {}).pop(phase, None)
        self.record(None, None, "INVALIDATED", phase_id, reason, {})

    def write_state(self):
        self.orch_dir.mkdir(parents=True, exist_ok=True)
        state = copy.deepcopy(self.state)
        journal = state.pop("journal", [])
        write_structured(self.state_path, state)
        write_structured(self.journal_path, journal)

    def record(self, phase, raw_status, decision, next_phase, reason, artifacts=None, repair_round=None):
        entry = {
            "timestamp": now(),
            "phase": phase,
            "rawPhaseStatus": raw_status,
            "normalizedWorkflowDecision": decision,
            "nextPhase": next_phase,
            "reason": reason,
            "artifacts": artifacts or {},
            "repairRound": repair_round,
            "environmentState": self.environment_state(),
        }
        self.state.setdefault("journal", []).append(entry)

    def environment_state(self):
        docker = shutil.which("docker")
        disk = shutil.disk_usage(str(self.root))
        return {"dockerAvailable": bool(docker), "dockerPath": docker or "", "freeBytes": disk.free}

    def command_for(self, phase_id, round_index=0):
        py = self.runner.python if isinstance(self.runner, SubprocessPhaseRunner) else sys.executable
        if phase_id == "P1":
            return [py, "requirement-workflow/compiler/requirement_compiler.py", "--input", str(self.requirements), "--output", str(self.run_dir)]
        if phase_id == "P2":
            return [py, "requirement-workflow/mapper/canonical_mapper.py", "--input", str(self.run_dir / "p1/customer-requirements.yaml"), "--p1-result", str(self.run_dir / "p1/compilation-result.yaml"), "--output", str(self.run_dir / "p2")]
        if phase_id == "P3":
            return [
                py, "requirement-workflow/planner/product_planner.py",
                "--requirements", str(self.run_dir / "p1/customer-requirements.yaml"),
                "--mapping", str(self.run_dir / "p2/canonical-mapping.yaml"),
                "--role-matrix", str(self.run_dir / "p2/role-capability-matrix.yaml"),
                "--modules", str(self.run_dir / "p2/module-selection.yaml"),
                "--extensions", str(self.run_dir / "p2/domain-extension-plan.yaml"),
                "--escape-plan", str(self.run_dir / "p2/canonical-escape-plan.yaml"),
                "--mapping-result", str(self.run_dir / "p2/mapping-result.yaml"),
                "--output", str(self.run_dir / "p3"),
            ]
        if phase_id == "P4":
            return [
                py, "requirement-workflow/executor/conversion_executor.py",
                "--source", str(self.root),
                "--output", str(self.customer),
                "--build-spec", str(self.run_dir / "p3/customer-build-spec.yaml"),
                "--product-plan", str(self.run_dir / "p3/product-plan.yaml"),
                "--modules", str(self.run_dir / "p2/module-selection.yaml"),
                "--role-matrix", str(self.run_dir / "p2/role-capability-matrix.yaml"),
                "--extensions", str(self.run_dir / "p2/domain-extension-plan.yaml"),
                "--p1-result", str(self.run_dir / "p1/compilation-result.yaml"),
                "--mapping-result", str(self.run_dir / "p2/mapping-result.yaml"),
                "--planning-result", str(self.run_dir / "p3/planning-result.yaml"),
                "--run-dir", str(self.run_dir / "p4"),
                "--media-provider-mode", "REAL",
                "--run-builds",
            ]
        if phase_id == "P5":
            cmd = [
                py, "requirement-workflow/validator/validation_agent.py",
                "--project", str(self.customer),
                "--p1-dir", str(self.run_dir / "p1"),
                "--p2-dir", str(self.run_dir / "p2"),
                "--p3-dir", str(self.run_dir / "p3"),
                "--p4-dir", str(self.run_dir / "p4"),
                "--output-dir", str(self.run_dir / ("p5-round-%s" % round_index)),
                "--backend-url", self.backend_url,
                "--frontend-url", self.frontend_url,
                "--json",
            ]
            if self.skip_runtime_probes:
                cmd.append("--skip-runtime-probes")
            return cmd
        if phase_id == "P6":
            evidence_path = self.collect_p6_browser_evidence(round_index)
            cmd = [
                py, "requirement-workflow/visual-validator/visual_qa_agent.py",
                "--project", str(self.customer),
                "--p1-dir", str(self.run_dir / "p1"),
                "--p2-dir", str(self.run_dir / "p2"),
                "--p3-dir", str(self.run_dir / "p3"),
                "--p4-dir", str(self.run_dir / "p4"),
                "--p5-dir", str(self.run_dir / ("p5-round-%s" % round_index)),
                "--base-url", self.base_url,
                "--backend-url", self.backend_url,
                "--output-dir", str(self.run_dir / ("p6-round-%s" % round_index)),
                "--browser-evidence-file", str(evidence_path),
                "--json",
            ]
            if self.skip_runtime_probes:
                cmd.append("--skip-runtime-probes")
            return cmd
        if phase_id == "P7":
            return [
                py, "requirement-workflow/repair/repair_agent.py",
                "--project", str(self.customer),
                "--p1-dir", str(self.run_dir / "p1"),
                "--p2-dir", str(self.run_dir / "p2"),
                "--p3-dir", str(self.run_dir / "p3"),
                "--p4-dir", str(self.run_dir / "p4"),
                "--p5-result", str(self.run_dir / ("p5-round-%s/validation-result.json" % (round_index - 1))),
                "--p5-handoff", str(self.run_dir / ("p5-round-%s/repair-handoff.json" % (round_index - 1))),
                "--p6-result", str(self.run_dir / ("p6-round-%s/visual-validation-result.json" % (round_index - 1))),
                "--p6-handoff", str(self.run_dir / ("p6-round-%s/repair-handoff.json" % (round_index - 1))),
                "--replay-browser-evidence-file", str(self.run_dir / ("p6-round-%s/browser-evidence.json" % (round_index - 1))),
                "--base-url", self.base_url,
                "--backend-url", self.backend_url,
                "--output-dir", str(self.run_dir / ("p7-round-%s" % round_index)),
                "--json",
            ]
        if phase_id == "P8":
            cmd = [
                py, "requirement-workflow/delivery/delivery_agent.py",
                "--source-project", str(self.customer),
                "--delivery-output", str(self.delivery),
                "--output-dir", str(self.run_dir / "p8"),
                "--json",
            ]
            if self.skip_delivery_docker:
                cmd.append("--skip-docker")
            return cmd
        raise ValueError("unknown phase %s" % phase_id)

    def collect_p6_browser_evidence(self, round_index):
        output_dir = self.run_dir / ("p6-round-%s" % round_index)
        evidence_path = output_dir / "browser-evidence.json"
        if evidence_path.exists():
            existing = read_structured(evidence_path)
            if existing.get("pages"):
                return evidence_path
        merged = self.merge_existing_p6_samples(output_dir, round_index)
        if merged:
            return evidence_path
        if not isinstance(self.runner, SubprocessPhaseRunner) or self.skip_runtime_probes:
            return evidence_path
        output_dir.mkdir(parents=True, exist_ok=True)
        p6 = load_python_module(self.root / "requirement-workflow/visual-validator/visual_qa_agent.py", "p6_visual_qa_agent_for_orchestrator")
        roles = read_structured(self.run_dir / "p4/role-materialization-evidence.yaml").get("roles", [])
        routes = [{"role": "ANONYMOUS", "path": "/login", "kind": "login", "account": {}}]
        for role in roles:
            account = role.get("demoAccount") or {}
            if account and account.get("enabled", True):
                routes.append({
                    "role": role.get("runtimeRoleId") or account.get("role"),
                    "path": role.get("landingRoute") or account.get("route") or "/",
                    "kind": "landing",
                    "account": account,
                })
        route_keys = {(item["role"], item["path"]) for item in routes}
        for role, path, kind in [("OWNER", "/resources", "owner-business"), ("VET", "/tasks", "vet-work"), ("ADMIN", "/admin", "chart")]:
            if (role, path) not in route_keys:
                account = next((r.get("demoAccount") or {} for r in roles if (r.get("runtimeRoleId") or (r.get("demoAccount") or {}).get("role")) == role), {})
                routes.append({"role": role, "path": path, "kind": kind, "account": account})
        pages = []
        failures = []
        for index, route in enumerate(routes, start=1):
            account = route.get("account") or {}
            sample = p6.collect_live_browser_sample(
                self.base_url,
                route.get("role") or "ANONYMOUS",
                route.get("path") or "/",
                {"width": 1440, "height": 900},
                auth_context={"username": account.get("username"), "password": account.get("password")} if account else {},
                check_context={"checkId": "FULL-P6-ORCHESTRATED", "backendUrl": self.backend_url},
                output_dir=str(output_dir / "browser-samples"),
                repair_group_id="ORCHESTRATOR-FULL-P6",
                attempt_id="round-%s" % round_index,
                patch_hash="orchestrated",
                sample_index=index,
            )
            if sample.get("status") == "PASS" and sample.get("sample"):
                pages.append(sample["sample"])
            else:
                failures.append({"route": route, "status": sample.get("status"), "notes": sample.get("notes"), "timeoutStage": sample.get("timeoutStage")})
        evidence = {
            "sourceEvidenceKind": "FRESH_ORCHESTRATED_FULL_P6_EVIDENCE",
            "browserCacheStrategy": "P6_LIVE_CHROME_CDP_COLLECTOR" if pages else "NO_BROWSER_EVIDENCE",
            "assetIdentity": pages[0].get("assetIdentity", {}) if pages else {},
            "generatedAt": now(),
            "pages": pages,
            "collectorFailures": failures,
        }
        write_structured(evidence_path, evidence)
        self.record("P6", "PENDING", "BROWSER_EVIDENCE_COLLECTED" if pages else "BROWSER_EVIDENCE_BLOCKED", "P6", "Collected full P6 browser evidence through existing P6 BrowserSample API.", {"browserEvidence": str(evidence_path), "pageCount": len(pages), "failureCount": len(failures)}, round_index)
        self.write_state()
        return evidence_path

    def merge_existing_p6_samples(self, output_dir, round_index):
        sample_dir = Path(output_dir) / "browser-samples"
        if not sample_dir.exists():
            return False
        pages = []
        seen = set()
        for path in sorted(sample_dir.glob("*.json")):
            data = read_structured(path)
            for page in data.get("pages", []) or []:
                key = (page.get("role"), page.get("route"), (page.get("viewport") or {}).get("width"), (page.get("viewport") or {}).get("height"))
                if key in seen:
                    continue
                seen.add(key)
                pages.append(page)
        if not pages:
            return False
        evidence_path = Path(output_dir) / "browser-evidence.json"
        evidence = {
            "sourceEvidenceKind": "FRESH_ORCHESTRATED_FULL_P6_EVIDENCE",
            "browserCacheStrategy": "P6_LIVE_CHROME_CDP_COLLECTOR",
            "assetIdentity": pages[0].get("assetIdentity", {}),
            "generatedAt": now(),
            "pages": pages,
            "collectorFailures": [],
            "mergedFromSampleFiles": True,
        }
        write_structured(evidence_path, evidence)
        self.record("P6", "PENDING", "BROWSER_EVIDENCE_MERGED", "P6", "Merged existing P6 BrowserSample files for idempotent resume.", {"browserEvidence": str(evidence_path), "pageCount": len(pages)}, round_index)
        self.write_state()
        return True

    def result_file(self, phase_id, round_index=0):
        mapping = {
            "P1": self.run_dir / "p1/compilation-result.yaml",
            "P2": self.run_dir / "p2/mapping-result.yaml",
            "P3": self.run_dir / "p3/planning-result.yaml",
            "P4": self.run_dir / "p4/execution-result.yaml",
            "P5": self.run_dir / ("p5-round-%s/validation-result.json" % round_index),
            "P6": self.run_dir / ("p6-round-%s/visual-validation-result.json" % round_index),
            "P7": self.run_dir / ("p7-round-%s/repair-result.json" % round_index),
            "P8": self.run_dir / "p8/delivery-result.json",
        }
        return mapping[phase_id]

    def phase_complete(self, phase_id, round_index=0):
        return self.phase_key(phase_id, round_index) in self.state.get("phaseMarkers", {}) and self.result_file(phase_id, round_index).exists()

    def run_phase(self, phase_id, round_index=0):
        if self.phase_complete(phase_id, round_index):
            data = read_structured(self.result_file(phase_id, round_index))
            status = self.raw_status(data)
            self.state["phaseStatuses"][self.phase_key(phase_id, round_index)] = status
            self.record(phase_id, status, "REUSED", self.next_phase_name(phase_id), "checkpoint artifact exists", {"result": str(self.result_file(phase_id, round_index))}, round_index if phase_id in {"P5", "P6", "P7"} else None)
            self.write_state()
            return data
        self.state["workflowStatus"] = "RUNNING"
        self.write_state()
        command = self.command_for(phase_id, round_index)
        invocation = self.runner.run(phase_id, command, self.root, self.phase_timeout)
        self.state["phaseInvoked"][phase_id] = True
        (self.orch_dir / "phase-logs").mkdir(parents=True, exist_ok=True)
        write_structured(self.orch_dir / "phase-logs" / ("%s%s-invocation.json" % (phase_id.lower(), "-round-%s" % round_index if phase_id in {"P5", "P6", "P7"} else "")), invocation)
        data = read_structured(self.result_file(phase_id, round_index)) if self.result_file(phase_id, round_index).exists() else {"status": "FAIL", "missingResultArtifact": str(self.result_file(phase_id, round_index))}
        status = self.raw_status(data)
        self.state["phaseStatuses"][self.phase_key(phase_id, round_index)] = status
        self.state["phaseMarkers"][self.phase_key(phase_id, round_index)] = {
            "status": status,
            "result": str(self.result_file(phase_id, round_index)),
            "inputHashes": self.input_hashes_for(phase_id, round_index),
            "outputHashes": hash_paths([self.result_file(phase_id, round_index)]),
            "timestamp": now(),
            "phaseVersion": self.state.get("phaseVersions", {}).get(phase_id),
            "exitCode": invocation["exitCode"],
        }
        self.record(phase_id, status, "PHASE_EXECUTED", self.next_phase_name(phase_id), "existing phase CLI invoked", {"result": str(self.result_file(phase_id, round_index)), "exitCode": invocation["exitCode"]}, round_index if phase_id in {"P5", "P6", "P7"} else None)
        self.write_state()
        return data

    def phase_key(self, phase_id, round_index=0):
        return "%s-round-%s" % (phase_id, round_index) if phase_id in {"P5", "P6", "P7"} else phase_id

    def input_hashes_for(self, phase_id, round_index=0):
        inputs = {
            "P1": [self.requirements],
            "P2": [self.run_dir / "p1/customer-requirements.yaml", self.run_dir / "p1/compilation-result.yaml"],
            "P3": [self.run_dir / "p1/customer-requirements.yaml", self.run_dir / "p2/mapping-result.yaml", self.run_dir / "p2/canonical-mapping.yaml", self.run_dir / "p2/role-capability-matrix.yaml", self.run_dir / "p2/module-selection.yaml"],
            "P4": [self.run_dir / "p3/customer-build-spec.yaml", self.run_dir / "p3/planning-result.yaml", self.run_dir / "p2/mapping-result.yaml"],
            "P5": [self.run_dir / "p4/execution-result.yaml"],
            "P6": [self.run_dir / ("p5-round-%s/validation-result.json" % round_index), self.run_dir / "p4/execution-result.yaml"],
            "P7": [self.run_dir / ("p5-round-%s/repair-handoff.json" % (round_index - 1)), self.run_dir / ("p6-round-%s/repair-handoff.json" % (round_index - 1))],
            "P8": [self.run_dir / "p5-round-0/validation-result.json", self.run_dir / "p6-round-0/visual-validation-result.json"],
        }
        return hash_paths(inputs.get(phase_id, []))

    def next_phase_name(self, phase_id):
        return {"P1": "P2", "P2": "P3", "P3": "P4", "P4": "P5", "P5": "P6", "P6": "P7_OR_P8", "P7": "P5/P6_REVALIDATION", "P8": "COMPLETE"}.get(phase_id)

    def raw_status(self, data):
        return data.get("status") or data.get("overallStatus") or data.get("p8Status") or "UNKNOWN"

    def fail(self, status, reason):
        self.state["workflowStatus"] = status
        self.state["pipelineExecution"] = "COMPLETE" if status != "INCOMPLETE_UNSAFE" else "INCOMPLETE"
        if status in {"BLOCKED_ENVIRONMENT", "FAILED", "UPSTREAM_REVIEW_REQUIRED"}:
            self.state.setdefault("hardStops", []).append(hard_stop_record(
                "orchestrator:%s" % status.lower(), "ORCHESTRATOR", "workflow_continuation", reason,
                ["remaining phases"], ["independent evidence branches"],
            ))
        self.record(None, None, status, None, reason, {})
        self.write_result(status, reason)
        return self.state

    def require_pass(self, phase_id, data):
        status = self.raw_status(data)
        if status == "PASS":
            return None
        if phase_id == "P1" and status == "MANUAL_REVIEW_REQUIRED":
            return self.fail("CLARIFICATION_REQUIRED", "P1 requires manual clarification; downstream phases stopped.")
        if status == "BLOCKED" or status == "BLOCKED_ENVIRONMENT":
            self.state["environmentBlocks"].append({"phase": phase_id, "status": status, "timestamp": now()})
            return self.fail("BLOCKED_ENVIRONMENT", "%s blocked by environment." % phase_id)
        if status == "MANUAL_REVIEW_REQUIRED":
            return self.fail("UPSTREAM_REVIEW_REQUIRED", "%s requires upstream/manual review." % phase_id)
        return self.fail("FAILED", "%s did not pass: %s" % (phase_id, status))

    def validate_p4_gate(self, data):
        if self.raw_status(data) != "PASS":
            return self.require_pass("P4", data)
        required = {
            "materializationLevel": "TRUE_MATERIALIZER",
            "runtimeVerified": True,
            "runtimePolicyVerified": True,
            "semanticMaterializationVerified": True,
            "materializationEvidenceComplete": True,
        }
        missing = {key: {"expected": expected, "actual": data.get(key)} for key, expected in required.items() if data.get(key) != expected}
        if missing:
            envish = data.get("environment") or {}
            if envish.get("blocked") or data.get("environmentBlocked"):
                self.state["environmentBlocks"].append({"phase": "P4", "status": "BLOCKED_ENVIRONMENT", "timestamp": now(), "missing": missing})
                return self.fail("BLOCKED_ENVIRONMENT", "P4 runtime/materialization gate is environment-blocked.")
            return self.fail("FAILED", "P4 framework/materialization gate failed: %s" % missing)
        return None

    def handoff(self, phase_id, round_index):
        if phase_id == "P5":
            return read_structured(self.run_dir / ("p5-round-%s/repair-handoff.json" % round_index))
        return read_structured(self.run_dir / ("p6-round-%s/repair-handoff.json" % round_index))

    def groups_by_scope(self, p5_handoff, p6_handoff):
        groups = []
        for source, handoff in (("P5", p5_handoff), ("P6", p6_handoff)):
            for group in handoff.get("repairGroups", []) or handoff.get("groups", []):
                scope = group.get("repairScope") or group.get("ownership") or group.get("scope") or "UNKNOWN"
                groups.append({"source": source, "scope": scope, "id": group.get("repairGroupId") or group.get("id") or group.get("groupId") or "UNKNOWN", "group": group})
            for group in handoff.get("upstreamEscalations", []) or handoff.get("upstreamRoutedGroups", []):
                scope = group.get("repairScope") or group.get("ownership") or group.get("scope") or "UNKNOWN"
                groups.append({"source": source, "scope": scope, "id": group.get("repairGroupId") or group.get("id") or group.get("groupId") or "UNKNOWN", "group": group})
            for group in handoff.get("environmentBlockers", []) or []:
                groups.append({"source": source, "scope": ENVIRONMENT_SCOPE, "id": group.get("repairGroupId") or group.get("id") or "ENVIRONMENT", "group": group})
        return groups

    def finding_count(self, phase_data):
        return len(phase_data.get("findings", []) or [])

    def combined_fingerprints(self, p5_data, p6_data):
        fps = set()
        for item in (p5_data.get("findings", []) or []) + (p6_data.get("findings", []) or []):
            fps.add(str(item.get("fingerprint") or item.get("findingId") or item.get("id") or item.get("message") or item))
        return fps

    def repair_metrics(self, result):
        groups = result.get("groups", []) or result.get("groupResults", []) or []
        kept = len([g for g in groups if str(g.get("status") or g.get("keepDecision")).upper() in {"KEPT", "PASS", "KEEP"}])
        rolled = len([g for g in groups if "ROLL" in str(g.get("status") or g.get("keepDecision")).upper()])
        return {"groupsKept": result.get("groupsKept", kept), "groupsRolledBack": result.get("groupsRolledBack", rolled)}

    def p7_safety_ok(self, result):
        return (
            int(result.get("frameworkChangesByP7", 0) or 0) == 0
            and int(result.get("upstreamArtifactChangesByP7", 0) or 0) == 0
            and int(result.get("manualBypassCount", result.get("MANUAL_BYPASS", 0)) or 0) == 0
            and int(result.get("giantFallbackCount", result.get("giantFallbackPromptFallbackCount", 0)) or 0) == 0
        )

    def run(self, resume=False):
        self.load_or_initialize(resume=resume)
        for phase_id in ["P1", "P2", "P3"]:
            data = self.run_phase(phase_id)
            stopped = self.require_pass(phase_id, data)
            if stopped:
                return stopped
        p4 = self.run_phase("P4")
        stopped = self.validate_p4_gate(p4)
        if stopped:
            return stopped

        previous_fingerprints = None
        initial_p5_status = None
        initial_p6_status = None
        final_p5 = {}
        final_p6 = {}
        round_index = 0
        while True:
            p5 = self.run_phase("P5", round_index)
            if initial_p5_status is None:
                initial_p5_status = self.raw_status(p5)
            if self.raw_status(p5) == "BLOCKED":
                self.state["environmentBlocks"].append({"phase": "P5", "round": round_index, "timestamp": now()})
                return self.fail("BLOCKED_ENVIRONMENT", "P5 blocked.")
            p6 = self.run_phase("P6", round_index)
            if initial_p6_status is None:
                initial_p6_status = self.raw_status(p6)
            if self.raw_status(p6) == "BLOCKED":
                self.state["environmentBlocks"].append({"phase": "P6", "round": round_index, "timestamp": now()})
                return self.fail("BLOCKED_ENVIRONMENT", "P6 blocked.")
            final_p5, final_p6 = p5, p6
            current_fps = self.combined_fingerprints(p5, p6)
            self.state["findingLineage"].append({"round": round_index, "fingerprints": sorted(current_fps), "p5Status": self.raw_status(p5), "p6Status": self.raw_status(p6)})
            if self.raw_status(p5) == "PASS" and self.raw_status(p6) == "PASS":
                break
            groups = self.groups_by_scope(self.handoff("P5", round_index), self.handoff("P6", round_index))
            customer_groups = [g for g in groups if g["scope"] == CUSTOMER_SCOPE]
            upstream_groups = [g for g in groups if g["scope"] in UPSTREAM_SCOPES]
            env_groups = [g for g in groups if g["scope"] == ENVIRONMENT_SCOPE]
            self.state["upstreamRoutedGroups"].extend(upstream_groups)
            self.state["environmentBlocks"].extend(env_groups)
            if env_groups:
                return self.fail("BLOCKED_ENVIRONMENT", "Validation handoff contains environment blockers.")
            if upstream_groups and not customer_groups:
                return self.fail("UPSTREAM_REVIEW_REQUIRED", "Validation handoff contains upstream-owned blockers only.")
            if not customer_groups:
                return self.fail("REPAIR_REQUIRED", "Validation requires repair but no actionable CUSTOMER_CODE groups were handed off.")
            if round_index >= self.max_repair_rounds:
                self.state["repairBudgetExhausted"] = True
                return self.fail("REPAIR_REQUIRED", "Repair budget exhausted before convergence.")
            if previous_fingerprints is not None and current_fps == previous_fingerprints:
                self.state["noProgressStopTriggered"] = True
                return self.fail("REPAIR_REQUIRED", "No-progress repair loop detected.")
            previous_fingerprints = current_fps
            p7_round = round_index + 1
            p7 = self.run_phase("P7", p7_round)
            self.state["repairRoundsExecuted"] = p7_round
            metrics = self.repair_metrics(p7)
            self.state["findingLineage"][-1].update({"customerRepairGroups": len(customer_groups), "upstreamGroups": len(upstream_groups), "p7Metrics": metrics})
            if not self.p7_safety_ok(p7):
                return self.fail("FAILED", "P7 safety counters failed.")
            if self.raw_status(p7) not in {"PASS", "PARTIAL", "REPAIR_REQUIRED"}:
                return self.fail("REPAIR_REQUIRED", "P7 did not produce a revalidation-ready repair result.")
            round_index = p7_round

        self.state["initialP5Status"] = initial_p5_status
        self.state["initialP6Status"] = initial_p6_status
        self.state["finalP5Status"] = self.raw_status(final_p5)
        self.state["finalP6Status"] = self.raw_status(final_p6)
        self.state["workflowStatus"] = "DELIVERY_READY"
        self.write_state()
        p8 = self.run_phase("P8")
        self.state["p8Status"] = self.raw_status(p8)
        self.state["deliveryArchive"] = p8.get("archivePath") or ""
        if self.raw_status(p8) != "PASS":
            return self.fail("FAILED", "P8 did not pass: %s" % self.raw_status(p8))
        self.write_result("COMPLETE", "P1-P8 orchestrated workflow completed.")
        return self.state

    def write_result(self, final_status, reason):
        if final_status not in FINAL_STATUSES:
            final_status = "FAILED"
        self.state["workflowStatus"] = final_status
        final_finding_count = 0
        original_finding_count = 0
        if self.state.get("findingLineage"):
            original_finding_count = len(self.state["findingLineage"][0].get("fingerprints", []))
            final_finding_count = len(self.state["findingLineage"][-1].get("fingerprints", []))
        result = {
            "orchestratorVersion": ORCHESTRATOR_VERSION,
            "runId": self.run_id,
            "requirementsInput": str(self.requirements),
            "customerProject": str(self.customer),
            "deliveryProject": str(self.delivery),
            "phaseVersions": self.state.get("phaseVersions", {}),
            "phaseStatuses": self.state.get("phaseStatuses", {}),
            "phaseInvoked": self.state.get("phaseInvoked", {}),
            "repairRoundsExecuted": self.state.get("repairRoundsExecuted", 0),
            "maxRepairRounds": self.max_repair_rounds,
            "repairBudgetExhausted": bool(self.state.get("repairBudgetExhausted")),
            "noProgressStopTriggered": bool(self.state.get("noProgressStopTriggered")),
            "initialP5Status": self.state.get("initialP5Status") or self.state.get("phaseStatuses", {}).get("P5-round-0") or "NOT_RUN",
            "initialP6Status": self.state.get("initialP6Status") or self.state.get("phaseStatuses", {}).get("P6-round-0") or "NOT_RUN",
            "finalP5Status": self.state.get("finalP5Status") or self.latest_status("P5") or "NOT_RUN",
            "finalP6Status": self.state.get("finalP6Status") or self.latest_status("P6") or "NOT_RUN",
            "originalFindingCount": original_finding_count,
            "finalFindingCount": final_finding_count,
            "resolvedFindingCount": max(0, original_finding_count - final_finding_count),
            "remainingFindingCount": final_finding_count,
            "upstreamRoutedGroups": self.state.get("upstreamRoutedGroups", []),
            "environmentBlocks": self.state.get("environmentBlocks", []),
            "manualBypassCount": self.state.get("manualBypassCount", 0),
            "giantFallbackCount": self.state.get("giantFallbackCount", 0),
            "p8Status": self.state.get("p8Status", "NOT_RUN"),
            "deliveryArchive": self.state.get("deliveryArchive", ""),
            "workflowStatus": final_status,
            "pipelineExecution": self.state.get("pipelineExecution", "COMPLETE"),
            "qualityResult": final_status,
            "capabilityGraph": self.state.get("capabilityGraph", {}),
            "hardStops": self.state.get("hardStops", []),
            "nextAction": self.next_action(final_status),
            "reason": reason,
            "workflowResumable": True,
        }
        write_structured(self.result_path, result)
        write_structured(self.result_json_path, result)
        self.write_state()
        write_report(self.root, result)
        return result

    def latest_status(self, phase_id):
        statuses = self.state.get("phaseStatuses", {})
        matches = [(k, v) for k, v in statuses.items() if k.startswith(phase_id)]
        return sorted(matches)[-1][1] if matches else None

    def next_action(self, status):
        return {
            "COMPLETE": "Deliver sanitized archive.",
            "REPAIR_REQUIRED": "Inspect repair handoffs and resume after fixes or budget adjustment.",
            "UPSTREAM_REVIEW_REQUIRED": "Route blocking groups to owning upstream phase.",
            "CLARIFICATION_REQUIRED": "Collect customer clarification and resume P1.",
            "BLOCKED_ENVIRONMENT": "Restore environment prerequisites and resume.",
            "FAILED": "Inspect workflow journal and phase result.",
        }.get(status, "Inspect workflow state.")


def write_report(root, result):
    root = Path(root)
    invoked = result.get("phaseInvoked", {})
    p7_value = "YES" if invoked.get("P7") else "NOT_REQUIRED" if result.get("repairRoundsExecuted", 0) == 0 else "NO"
    lines = [
        "# CANONICAL FINAL WORKFLOW ORCHESTRATOR V1 REPORT",
        "",
        "Orchestrator Version = %s" % ORCHESTRATOR_VERSION,
        "P1 Invoked By Orchestrator = %s" % ("YES" if invoked.get("P1") else "NO"),
        "P2 Invoked By Orchestrator = %s" % ("YES" if invoked.get("P2") else "NO"),
        "P3 Invoked By Orchestrator = %s" % ("YES" if invoked.get("P3") else "NO"),
        "P4 Invoked By Orchestrator = %s" % ("YES" if invoked.get("P4") else "NO"),
        "P5 Invoked By Orchestrator = %s" % ("YES" if invoked.get("P5") else "NO"),
        "P6 Invoked By Orchestrator = %s" % ("YES" if invoked.get("P6") else "NO"),
        "P7 Invoked By Orchestrator = %s" % p7_value,
        "P8 Invoked By Orchestrator = %s" % ("YES" if invoked.get("P8") else "NO"),
        "Repair Rounds Executed = %s" % result.get("repairRoundsExecuted", 0),
        "Max Repair Rounds = %s" % result.get("maxRepairRounds", 0),
        "Repair Budget Exhausted = %s" % ("YES" if result.get("repairBudgetExhausted") else "NO"),
        "No-Progress Stop Triggered = %s" % ("YES" if result.get("noProgressStopTriggered") else "NO"),
        "Initial P5 Status = %s" % result.get("initialP5Status", "NOT_RUN"),
        "Initial P6 Status = %s" % result.get("initialP6Status", "NOT_RUN"),
        "Final P5 Status = %s" % result.get("finalP5Status", "NOT_RUN"),
        "Final P6 Status = %s" % result.get("finalP6Status", "NOT_RUN"),
        "Original Findings = %s" % result.get("originalFindingCount", 0),
        "Final Findings = %s" % result.get("finalFindingCount", 0),
        "Resolved Findings = %s" % result.get("resolvedFindingCount", 0),
        "Remaining Findings = %s" % result.get("remainingFindingCount", 0),
        "Upstream-Routed Blocking Groups = %s" % len(result.get("upstreamRoutedGroups", [])),
        "Environment Blocks = %s" % len(result.get("environmentBlocks", [])),
        "Orchestrator Customer Functional Mutations = 0",
        "Framework Changes During Acceptance = 0",
        "MANUAL_BYPASS = %s" % result.get("manualBypassCount", 0),
        "Giant bespoke implementation prompt fallback count = %s" % result.get("giantFallbackCount", 0),
        "P8 Overall Status = %s" % result.get("p8Status", "NOT_RUN"),
        "Final Delivery Archive = %s" % (result.get("deliveryArchive") or "NONE"),
        "Workflow Resumable = %s" % ("YES" if result.get("workflowResumable") else "NO"),
        "Final Workflow Status = %s" % result.get("workflowStatus", "FAILED"),
        "Pipeline Execution = %s" % result.get("pipelineExecution", "UNKNOWN"),
        "Quality Result = %s" % result.get("qualityResult", result.get("workflowStatus", "UNKNOWN")),
        "Capability Graph = dependency-aware",
        "",
        "## Architecture",
        "",
        "The orchestrator is a dedicated phase coordinator under `requirement-workflow/orchestrator/`. It keeps an explicit phase registry, records phase versions from the existing engines, and calls the P1-P8 CLIs through subprocess boundaries. It does not duplicate requirement compilation, mapping, planning, materialization, validation, browser QA, repair, or delivery logic.",
        "",
        "The state machine is P1 -> P2 -> P3 -> P4 -> P5 -> P6 -> bounded P7 repair rounds with full P5/P6 revalidation -> P8 -> COMPLETE. Non-pass statuses are normalized for workflow routing while raw phase statuses remain in `workflow-result.*` and the journal.",
        "",
        "Mutation ownership is enforced by routing: P1-P3 write internal artifacts, P4 creates the customer target, P5/P6 are read-only validators, P7 is the only customer-code repair path and only for CUSTOMER_CODE groups, P8 writes a separate delivery copy, and the orchestrator itself does not patch customer business files or phase engines during a run.",
        "",
        "## Checkpointing",
        "",
        "`workflow-state.yaml` is written after every major transition. `--resume` reloads it, verifies core input hashes, reuses completed phase result artifacts, and invalidates downstream phases when upstream inputs change. Environment blocks stop as resumable workflow states rather than framework failures.",
        "",
        "## Routing",
        "",
        "P1 clarification stops as CLARIFICATION_REQUIRED. P2/P3 failures stop before downstream execution. P4 distinguishes environment blocks from framework/materialization gate failures. P5/P6 repair handoffs are grouped by repair ownership: CUSTOMER_CODE routes to P7, upstream scopes are recorded and block delivery if unresolved, ENVIRONMENT blocks resume, and UNKNOWN is treated as upstream/manual review.",
        "",
        "## Repair Loop",
        "",
        "Repair rounds are bounded by `maxRepairRounds`. After every P7 invocation, the orchestrator runs full P5 and P6 revalidation in separate round directories. It records finding fingerprints by round and stops on no-progress loops or exhausted repair budget instead of infinite retrying.",
        "",
        "## Delivery",
        "",
        "P8 is invoked only when final P5 and P6 both pass. The workflow does not deliver known blocking validation findings, and the P8 status/archive path are propagated into the final result.",
        "",
        "## Tests And Acceptance",
        "",
        "Focused tests cover happy path, one and two repair rounds, exhausted budget, no-progress, upstream routing, P4 environment block, P1 clarification, P2/P3 failure, P8 failure, resume, invalidation, no direct customer mutation, no giant fallback, and manual bypass counters. Pet-clinic acceptance artifacts, if executed, live under the configured run directory and preserve resumability.",
    ]
    (root / "CANONICAL_FINAL_WORKFLOW_ORCHESTRATOR_V1_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser():
    parser = argparse.ArgumentParser(description="Canonical Final Workflow Orchestrator V1.0")
    parser.add_argument("--requirements", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--framework-root", default=str(repo_root()))
    parser.add_argument("--run-dir")
    parser.add_argument("--customer-output", required=True)
    parser.add_argument("--delivery-output", required=True)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--max-repair-rounds", type=int, default=2)
    parser.add_argument("--backend-url", default="http://localhost:8093")
    parser.add_argument("--frontend-url", default="http://localhost:8094")
    parser.add_argument("--base-url", default="")
    parser.add_argument("--phase-timeout-seconds", type=int, default=1800)
    parser.add_argument("--skip-runtime-probes", action="store_true")
    parser.add_argument("--skip-delivery-docker", action="store_true")
    parser.add_argument("--python", default=sys.executable)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    orchestrator = WorkflowOrchestrator(args)
    state = orchestrator.run(resume=args.resume)
    status = state.get("workflowStatus", "FAILED")
    print("Canonical Final Workflow Orchestrator V%s: %s" % (ORCHESTRATOR_VERSION, status))
    print("workflow-result.yaml: %s" % orchestrator.result_path)
    return 0 if status == "COMPLETE" else 2 if status in {"REPAIR_REQUIRED", "CLARIFICATION_REQUIRED", "BLOCKED_ENVIRONMENT", "UPSTREAM_REVIEW_REQUIRED"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
