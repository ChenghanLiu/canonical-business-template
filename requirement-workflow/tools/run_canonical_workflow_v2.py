#!/usr/bin/env python3
"""Normal-use interface for Canonical Workflow V2.

This tool validates the frozen baseline, resolves safe normal-run paths, and
delegates execution to the canonical orchestrator. It does not implement phase
logic or repair strategies.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


INTERFACE_VERSION = "1.0"
BASELINE_ID = "canonical-workflow-v2-generalization-baseline"
DEFAULT_BASELINE_MANIFEST = "requirement-workflow/baselines/v2-generalization/framework-hashes.json"
STATUS_COMPLETE = "COMPLETE"
STATUS_BLOCKED = "TRUTHFULLY_BLOCKED"
STATUS_FAILED = "FAILED"
STATUS_BASELINE_DRIFT = "BASELINE_DRIFT"
STATUS_ENVIRONMENT_BLOCKED = "ENVIRONMENT_BLOCKED"


def repo_root():
    return Path(__file__).resolve().parents[2]


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def timestamp_id():
    return time.strftime("%Y%m%d%H%M%S", time.gmtime())


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def default_workspace():
    configured = os.environ.get("CANONICAL_WORKFLOW_V2_WORKSPACE")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / "Desktop" / "canonical-workflow-benchmarks"


def safe_slug(name):
    value = str(name or "").strip()
    if not value:
        raise ValueError("Project name cannot be empty.")
    if "/" in value or "\\" in value or ".." in value:
        raise ValueError("Project name cannot contain path traversal or separators.")
    chars = []
    previous_dash = False
    for char in value.lower():
        if char.isalnum():
            chars.append(char)
            previous_dash = False
        elif not previous_dash:
            chars.append("-")
            previous_dash = True
    slug = "".join(chars).strip("-")
    if not slug:
        slug = hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]
    return slug[:64]


def ensure_safe_output_path(path):
    path = Path(path).expanduser()
    if "\x00" in str(path):
        raise ValueError("Output path contains a null byte.")
    if ".." in path.parts:
        raise ValueError("Output path cannot contain '..'.")
    return path.resolve()


def default_run_id(slug):
    return "normal-v2-%s-%s" % (slug, timestamp_id())


def resolve_request(args):
    root = Path(args.framework_root).expanduser().resolve()
    requirements = Path(args.requirements).expanduser().resolve()
    output_arg = args.output or args.customer_output
    display_name = args.name or (Path(output_arg).name if output_arg else requirements.stem)
    slug = safe_slug(display_name)
    if args.max_repair_rounds < 0 or args.max_repair_rounds > 2:
        raise ValueError("max repair rounds must be between 0 and 2 for the V2 baseline.")
    run_id = args.run_id or default_run_id(slug)

    if output_arg:
        customer = ensure_safe_output_path(output_arg)
        project_root = customer.parent
        delivery = ensure_safe_output_path(args.delivery_output) if args.delivery_output else customer.parent / ("%s-delivery" % customer.name)
        summary = customer.parent / ("%s-run-summary" % customer.name)
        stored_requirements = summary / "requirements" / requirements.name
    else:
        workspace = ensure_safe_output_path(args.workspace or default_workspace())
        project_root = workspace / slug
        if project_root.exists() and not args.resume:
            project_root = workspace / ("%s-%s" % (slug, timestamp_id()))
        customer = project_root / "customer"
        delivery = ensure_safe_output_path(args.delivery_output) if args.delivery_output else project_root / "delivery"
        summary = project_root / "run-summary"
        stored_requirements = project_root / "requirements" / requirements.name

    run_dir = ensure_safe_output_path(args.run_dir) if args.run_dir else root / "requirement-workflow" / "runs" / run_id
    return {
        "interfaceVersion": INTERFACE_VERSION,
        "runId": run_id,
        "displayName": display_name,
        "slug": slug,
        "requirementsPath": requirements,
        "projectRoot": project_root.resolve(),
        "customerTarget": customer.resolve(),
        "deliveryTarget": delivery.resolve(),
        "summaryDir": summary.resolve(),
        "storedRequirementsPath": stored_requirements.resolve(),
        "runDir": run_dir.resolve(),
        "frameworkRoot": root,
        "baselineManifest": (root / DEFAULT_BASELINE_MANIFEST).resolve(),
    }


def write_structured(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".json" or yaml is None:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


def existing_nonempty(path):
    path = Path(path)
    return path.exists() and (not path.is_dir() or any(path.iterdir()))


def run_baseline_check(request, args):
    command = [
        args.python,
        str(request["frameworkRoot"] / "requirement-workflow/tools/verify_v2_baseline.py"),
        "--repo",
        str(request["frameworkRoot"]),
        "--manifest",
        str(request["baselineManifest"]),
        "--json",
    ]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    try:
        payload = json.loads(result.stdout or "{}")
    except ValueError:
        payload = {"status": "DIVERGED", "parseError": result.stdout, "stderr": result.stderr}
    payload["exitCode"] = result.returncode
    return payload


def preflight(request, args, baseline):
    problems = []
    req = request["requirementsPath"]
    if not req.exists() or not req.is_file():
        problems.append({"code": "MISSING_REQUIREMENTS", "message": "Requirements file does not exist.", "path": str(req)})
    elif not req.read_text(encoding="utf-8").strip():
        problems.append({"code": "EMPTY_REQUIREMENTS", "message": "Requirements file is empty.", "path": str(req)})

    for key in ["customerTarget", "deliveryTarget"]:
        if existing_nonempty(request[key]) and not args.resume:
            problems.append({"code": "TARGET_EXISTS", "message": "%s already exists and is non-empty." % key, "path": str(request[key])})

    request["projectRoot"].mkdir(parents=True, exist_ok=True)
    if not os.access(str(request["projectRoot"]), os.W_OK):
        problems.append({"code": "WORKSPACE_NOT_WRITABLE", "message": "Workspace is not writable.", "path": str(request["projectRoot"])})

    required = ["node", "npm", "mvn"]
    if not (args.skip_runtime_probes and args.skip_delivery_docker):
        required.append("docker")
    for dep in required:
        if shutil.which(dep) is None:
            problems.append({"code": "MISSING_DEPENDENCY", "message": "%s is not available on PATH." % dep, "dependency": dep})

    if baseline.get("status") != "MATCH" and not args.allow_baseline_drift:
        changed = baseline.get("changedFiles", []) or []
        problems.append({
            "code": "BASELINE_DRIFT_DETECTED",
            "message": "Frozen V2 baseline verification did not match.",
            "changedFileCount": len(changed),
            "representativeChangedPaths": [row.get("path") for row in changed[:5]],
        })
    return problems


def copy_requirements(request):
    target = request["storedRequirementsPath"]
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(str(request["requirementsPath"]), str(target))


def build_orchestrator_command(request, args):
    command = [
        args.python,
        str(request["frameworkRoot"] / "requirement-workflow/orchestrator/workflow_orchestrator.py"),
        "--requirements",
        str(request["requirementsPath"]),
        "--framework-root",
        str(request["frameworkRoot"]),
        "--run-id",
        request["runId"],
        "--run-dir",
        str(request["runDir"]),
        "--customer-output",
        str(request["customerTarget"]),
        "--delivery-output",
        str(request["deliveryTarget"]),
        "--max-repair-rounds",
        str(args.max_repair_rounds),
        "--backend-url",
        args.backend_url,
        "--frontend-url",
        args.frontend_url,
        "--base-url",
        args.base_url or args.frontend_url,
        "--phase-timeout-seconds",
        str(args.phase_timeout_seconds),
        "--python",
        args.python,
    ]
    if args.resume:
        command.append("--resume")
    if args.skip_runtime_probes:
        command.append("--skip-runtime-probes")
    if args.skip_delivery_docker:
        command.append("--skip-delivery-docker")
    return command


def read_orchestrator_result(request):
    path = request["runDir"] / "orchestrator/workflow-result.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def top_status(orchestrator, exit_code):
    workflow = orchestrator.get("workflowStatus") or ""
    if workflow == "COMPLETE" and exit_code == 0:
        return STATUS_COMPLETE
    if workflow in {"REPAIR_REQUIRED", "UPSTREAM_REVIEW_REQUIRED", "CLARIFICATION_REQUIRED"}:
        return STATUS_BLOCKED
    if workflow == "BLOCKED_ENVIRONMENT":
        return STATUS_ENVIRONMENT_BLOCKED
    return STATUS_FAILED


def owner_for(orchestrator, status):
    if status == STATUS_BASELINE_DRIFT:
        return "BASELINE"
    if status == STATUS_ENVIRONMENT_BLOCKED:
        return "ENVIRONMENT"
    phase_statuses = orchestrator.get("phaseStatuses") or {}
    for phase in ["P1", "P2", "P3", "P4", "P5-round-0", "P6-round-0", "P7-round-1", "P8"]:
        value = phase_statuses.get(phase)
        if value and value != "PASS":
            return phase.split("-")[0]
    if orchestrator.get("p8Status") and orchestrator.get("p8Status") != "PASS":
        return "P8"
    return ""


def make_result(request, args, status, baseline, preflight_problems=None, orchestrator=None, exit_code=0, interrupted=False):
    orchestrator = orchestrator or {}
    req_hash = sha256(request["requirementsPath"]) if request["requirementsPath"].exists() else ""
    archive = orchestrator.get("deliveryArchive") or ""
    first_reason = preflight_problems[0].get("message", "") if preflight_problems else orchestrator.get("reason", "")
    return {
        "interfaceVersion": INTERFACE_VERSION,
        "runId": request["runId"],
        "displayName": request["displayName"],
        "slug": request["slug"],
        "status": "INTERRUPTED" if interrupted else status,
        "baseline": {
            "identity": BASELINE_ID,
            "status": baseline.get("status"),
            "mode": "NON_BASELINE_RUN" if args.allow_baseline_drift and baseline.get("status") != "MATCH" else "STRICT",
            "changedFileCount": len(baseline.get("changedFiles", []) or []),
            "representativeChangedPaths": [row.get("path") for row in (baseline.get("changedFiles", []) or [])[:5]],
        },
        "requirements": {
            "source": str(request["requirementsPath"]),
            "hash": req_hash,
            "storedRequirementsPath": str(request["storedRequirementsPath"]),
        },
        "workspace": {
            "root": str(request["projectRoot"]),
            "customer": str(request["customerTarget"]),
            "delivery": str(request["deliveryTarget"]),
            "summary": str(request["summaryDir"]),
        },
        "phaseStatuses": orchestrator.get("phaseStatuses", {}),
        "phaseVersions": orchestrator.get("phaseVersions", {}),
        "repairRounds": orchestrator.get("repairRoundsExecuted", 0),
        "maxRepairRounds": args.max_repair_rounds,
        "customerCreated": request["customerTarget"].exists(),
        "deliveryCreated": request["deliveryTarget"].exists(),
        "archiveCreated": bool(archive and Path(archive).exists()),
        "archivePath": archive if archive and Path(archive).exists() else "",
        "firstBlockingOwner": owner_for(orchestrator, status),
        "firstBlockingReason": first_reason,
        "primaryFailure": (preflight_problems or [{}])[0].get("code", "") if preflight_problems else "",
        "runArtifacts": str(request["runDir"]),
        "orchestratorExitCode": exit_code,
        "createdAt": now(),
        "benchmarkAcceptanceHarnessUsed": "NO",
    }


def write_summary(request, result):
    summary = request["summaryDir"]
    write_structured(summary / "result.json", result)
    write_structured(summary / "result.yaml", result)
    lines = [
        "# Canonical Workflow V2 Normal Generation",
        "",
        "Status = %s" % result["status"],
        "Run ID = %s" % result["runId"],
        "Display Name = %s" % result["displayName"],
        "Baseline = %s" % result["baseline"]["status"],
        "Repair Rounds = %s" % result["repairRounds"],
        "Customer = %s" % result["workspace"]["customer"],
        "Delivery = %s" % result["workspace"]["delivery"],
        "Archive = %s" % (result["archivePath"] or "NONE"),
        "Run Artifacts = %s" % result["runArtifacts"],
    ]
    if result.get("firstBlockingReason"):
        lines.extend(["", "Blocked/Failure Reason = %s" % result["firstBlockingReason"]])
    (summary / "NORMAL_GENERATION_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def print_progress(label, status):
    print("[V2] %-18s %s" % (label + " " + "." * max(1, 16 - len(label)), status))


def run_normal(args):
    request = resolve_request(args)
    baseline = run_baseline_check(request, args)
    print_progress("Baseline", baseline.get("status", "UNKNOWN"))
    problems = preflight(request, args, baseline)
    if problems:
        code = STATUS_BASELINE_DRIFT if problems[0]["code"] == "BASELINE_DRIFT_DETECTED" else STATUS_ENVIRONMENT_BLOCKED
        result = make_result(request, args, code, baseline, preflight_problems=problems)
        write_summary(request, result)
        print_progress("Preflight", problems[0]["code"])
        print("Details: %s" % (request["summaryDir"] / "result.json"))
        return 2 if code == STATUS_BASELINE_DRIFT else 3
    print_progress("Preflight", "PASS")
    copy_requirements(request)
    command = build_orchestrator_command(request, args)
    if args.print_command:
        print(" ".join(command))
        result = make_result(request, args, "PLANNED", baseline)
        write_summary(request, result)
        return 0
    try:
        invocation = subprocess.run(command, cwd=str(request["frameworkRoot"]))
    except KeyboardInterrupt:
        result = make_result(request, args, STATUS_FAILED, baseline, interrupted=True)
        write_summary(request, result)
        print_progress("Interrupted", "RECORDED")
        return 130
    except Exception as exc:
        result = make_result(request, args, STATUS_FAILED, baseline, preflight_problems=[{"code": "UNHANDLED_INTERFACE_EXCEPTION", "message": "%s: %s" % (type(exc).__name__, exc)}])
        write_summary(request, result)
        print_progress("Workflow", "FAILED")
        return 1
    orchestrator = read_orchestrator_result(request)
    status = top_status(orchestrator, invocation.returncode)
    result = make_result(request, args, status, baseline, orchestrator=orchestrator, exit_code=invocation.returncode)
    write_summary(request, result)
    print_progress("Workflow", status)
    print("")
    print("Customer: %s" % result["workspace"]["customer"])
    print("Archive: %s" % (result["archivePath"] or "NONE"))
    print("Run Artifacts: %s" % result["runArtifacts"])
    print("Summary: %s" % (request["summaryDir"] / "result.json"))
    return 0 if status == STATUS_COMPLETE else 1


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Run Canonical Workflow V2 from a requirements file without the benchmark harness.",
        epilog=(
            "Examples:\n"
            "  python3 requirement-workflow/tools/run_canonical_workflow_v2.py --requirements ~/Desktop/requirements.md --name \"我的管理系统\"\n"
            "  python3 requirement-workflow/tools/run_canonical_workflow_v2.py --requirements ~/Desktop/requirements.md --output ~/Desktop/my-system\n"
            "\nDefault behavior verifies the frozen V2 baseline and refuses drift before customer generation."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--requirements", required=True, help="Raw requirements .md/.txt file")
    parser.add_argument("--name", help="Human-readable generated system name; used for safe default workspace paths")
    parser.add_argument("--output", help="Generated customer project output path")
    parser.add_argument("--customer-output", help=argparse.SUPPRESS)
    parser.add_argument("--workspace", help="Generated-system workspace root; defaults to $CANONICAL_WORKFLOW_V2_WORKSPACE or ~/Desktop/canonical-workflow-benchmarks")
    parser.add_argument("--delivery-output", help="Portable delivery output path; defaults beside the generated customer")
    parser.add_argument("--run-id", help="Optional run id; defaults to normal-v2-<slug>-<timestamp>")
    parser.add_argument("--run-dir", help="Optional internal run artifact directory; defaults under requirement-workflow/runs/")
    parser.add_argument("--framework-root", default=str(repo_root()), help="Canonical framework repository root")
    parser.add_argument("--backend-url", default="http://localhost:8080", help="Backend URL used by runtime validators")
    parser.add_argument("--frontend-url", default="http://localhost:5173", help="Frontend URL used by runtime validators")
    parser.add_argument("--base-url", help="Frontend base URL for browser QA; defaults to --frontend-url")
    parser.add_argument("--max-repair-rounds", type=int, default=2, help="Bounded P7 repair rounds, 0-2")
    parser.add_argument("--phase-timeout-seconds", type=int, default=1800, help="Per-phase timeout")
    parser.add_argument("--skip-runtime-probes", action="store_true", help="Pass through to orchestrator")
    parser.add_argument("--skip-delivery-docker", action="store_true", help="Pass through to P8")
    parser.add_argument("--resume", action="store_true", help="Resume an existing run id/run dir")
    parser.add_argument("--allow-baseline-drift", action="store_true", help="Explicitly run as NON_BASELINE_RUN when verifier reports drift")
    parser.add_argument("--python", default=sys.executable, help="Python executable for phase CLIs")
    parser.add_argument("--print-command", action="store_true", help="Print delegated orchestrator command after preflight without running it")
    args = parser.parse_args(argv)
    if not (args.name or args.output or args.customer_output):
        parser.error("one of --name or --output is required")
    return args


def main(argv=None):
    try:
        return run_normal(parse_args(argv))
    except ValueError as exc:
        sys.stderr.write("ENVIRONMENT_PRECHECK_FAILED: %s\n" % exc)
        return 3


if __name__ == "__main__":
    sys.exit(main())
