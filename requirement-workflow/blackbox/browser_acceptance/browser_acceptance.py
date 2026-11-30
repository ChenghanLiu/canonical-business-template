#!/usr/bin/env python3
"""Execute browser black-box acceptance against a running customer application."""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

BLACKBOX_DIR = Path(__file__).resolve().parents[1]
if str(BLACKBOX_DIR) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_DIR))

from freeze import data_hash, file_hash
from evidence import select_obligations
from adapter_runtime import is_binding, binding_errors, execute_binding, ExecutionContext
from generation.provider.boundary import tree_hash as source_tree_hash
from browser_diagnostics import critical_console_errors as console_diagnostics
from browser_diagnostics import critical_network_errors as network_diagnostics


BROWSER_ACCEPTANCE_VERSION = "black-box-browser-acceptance-v1"
RESULT_STATUSES = {"PASS", "FAIL", "BLOCKED"}
FAILURE_OWNERS = {"CUSTOMER_CODE", "BROWSER_ADAPTER", "ACCEPTANCE_BINDING", "FRAMEWORK", "ENVIRONMENT", ""}
SENSITIVE_KEYS = {"authorization", "token", "access_token", "password", "secret", "cookie", "set-cookie", "api_key"}


class BrowserAcceptanceError(RuntimeError):
    pass


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def realpath(path):
    return Path(path).expanduser().resolve()


def tree_hash(root):
    root = realpath(root)
    return source_tree_hash(root) if root.exists() else ""


def snapshot_files(paths):
    return {str(realpath(path)): file_hash(path) for path in paths}


def verify_snapshot(snapshot, label):
    changed = []
    for path, expected in snapshot.items():
        current = Path(path)
        if not current.exists() or file_hash(current) != expected:
            changed.append(path)
    if changed:
        raise BrowserAcceptanceError("%s mutated: %s" % (label, ", ".join(changed)))


def bounded_text(value, limit=2000):
    text = "" if value is None else str(value)
    if len(text) <= limit:
        return text
    return text[:limit] + "...[truncated]"


def redact(value):
    if isinstance(value, dict):
        redacted = {}
        for key, item in value.items():
            if str(key).lower() in SENSITIVE_KEYS:
                redacted[key] = "[REDACTED]"
            else:
                redacted[key] = redact(item)
        return redacted
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def command_result(status, started, completed=None, exc=None):
    if exc is not None:
        return {
            "status": "TIMEOUT",
            "exitCode": None,
            "stdout": bounded_text(getattr(exc, "stdout", "")),
            "stderr": bounded_text(getattr(exc, "stderr", "")),
            "durationSeconds": round(time.time() - started, 3),
        }
    return {
        "status": status,
        "exitCode": completed.returncode,
        "stdout": bounded_text(completed.stdout),
        "stderr": bounded_text(completed.stderr),
        "durationSeconds": round(time.time() - started, 3),
    }


def run_command(command, cwd, env=None, timeout_seconds=120):
    started = time.time()
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            timeout=timeout_seconds,
        )
        return command_result("PASS" if completed.returncode == 0 else "FAIL", started, completed=completed)
    except subprocess.TimeoutExpired as exc:
        return command_result("TIMEOUT", started, exc=exc)


def select_browser_obligations(plan, required_only=True):
    return select_obligations(plan, "BROWSER", required_only)


def validate_adapter_manifest(manifest, selected_obligations):
    findings = []
    selected_ids = {item["obligationId"] for item in selected_obligations}
    covered = set(manifest.get("coveredObligationIds") or [])
    command = manifest.get("command")
    if manifest.get("schemaVersion") != 1:
        findings.append("schemaVersion must be 1")
    if is_binding(manifest):
        findings.extend(binding_errors(manifest))
    elif not isinstance(command, list) or not command:
        findings.append("command must be a non-empty list")
    invalid = sorted(covered - selected_ids)
    if invalid:
        findings.append("manifest covers unknown obligations: %s" % ", ".join(invalid))
    missing = sorted(selected_ids - covered)
    if missing:
        findings.append("manifest missing required browser obligations: %s" % ", ".join(missing))
    if manifest.get("requiresRealBrowser") is not True:
        findings.append("requiresRealBrowser must be true")
    if manifest.get("capturesScreenshots") is not True:
        findings.append("capturesScreenshots must be true")
    if manifest.get("capturesNetwork") is not True:
        findings.append("capturesNetwork must be true")
    if manifest.get("capturesConsole") is not True:
        findings.append("capturesConsole must be true")
    return {"status": "PASS" if not findings else "FAIL", "findings": findings}


def load_adapter_manifest(path, selected_obligations):
    manifest = read_json(path)
    validation = validate_adapter_manifest(manifest, selected_obligations)
    if validation["status"] != "PASS":
        raise BrowserAcceptanceError("Browser adapter manifest invalid: %s" % "; ".join(validation["findings"]))
    return manifest


def run_state_isolation(manifest_path, output_dir, timeout_seconds=120, runtime_env=None, runtime_context=None, plan=None):
    output_dir = realpath(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    if not manifest_path:
        evidence = {
            "schemaVersion": 1,
            "status": "PASS",
            "stage3RuntimeIdentity": "",
            "stage4RuntimeIdentity": "",
            "teardownAction": "not-provided",
            "resetAction": "not-provided",
            "cleanStateVerification": "not-provided",
            "buildArtifactReuse": True,
            "durationSeconds": 0,
            "steps": [],
        }
        (output_dir / "state-isolation-evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return evidence
    started = time.time()
    manifest_path = realpath(manifest_path)
    manifest = read_json(manifest_path)
    if is_binding(manifest):
        context = runtime_context or ExecutionContext.from_env(runtime_env)
        dest = output_dir / "state-isolation-evidence.json"
        execution = execute_binding(manifest, manifest_path.parent, "reset", plan or {}, dest, context, timeout_seconds)
        evidence = read_json(dest) if execution["status"] == "PASS" else execution
        evidence.setdefault("durationSeconds", execution["durationSeconds"])
        evidence.setdefault("failedStep", "reset/cleanState")
        dest.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return evidence
    cwd = realpath(manifest.get("cwd") or manifest_path.parent)
    env = os.environ.copy()
    env.update({str(key): str(value) for key, value in (manifest.get("env") or {}).items()})
    env.update(runtime_env or {})
    steps = []
    for name in ["teardownCommand", "resetCommand", "startCommand", "backendReadinessCommand", "frontendReadinessCommand", "cleanStateCheckCommand"]:
        command = manifest.get(name)
        if command:
            step = run_command(command, cwd, env=env, timeout_seconds=timeout_seconds)
            step["name"] = name
            step["commandProvided"] = True
            steps.append(step)
            if step["status"] != "PASS":
                break
    clean_step = next((item for item in steps if item["name"] == "cleanStateCheckCommand"), None)
    status = "PASS" if clean_step and clean_step["status"] == "PASS" and all(item["status"] == "PASS" for item in steps) else "FAIL"
    evidence = {
        "schemaVersion": 1,
        "status": status,
        "stage3RuntimeIdentity": manifest.get("stage3RuntimeIdentity") or (runtime_env or {}).get("RUNTIME_IDENTITY", ""),
        "stage4RuntimeIdentity": manifest.get("stage4RuntimeIdentity") or (runtime_env or {}).get("RUNTIME_IDENTITY", ""),
        "teardownAction": "executed" if manifest.get("teardownCommand") else "not-provided",
        "resetAction": "executed" if manifest.get("resetCommand") else "not-provided",
        "cleanStateVerification": "PASS" if status == "PASS" else "FAIL",
        "buildArtifactReuse": bool(manifest.get("reuseBuildArtifacts", True)),
        "durationSeconds": round(time.time() - started, 3),
        "steps": steps,
    }
    if status != "PASS":
        failed_step = next((item for item in steps if item["status"] != "PASS"), None)
        evidence.update(state_isolation_failure(failed_step))
    (output_dir / "state-isolation-evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return evidence


def state_isolation_failure(step):
    failure = {"failureOwner": "FRAMEWORK", "actualResult": "Fresh browser runtime state could not be established.", "failedStep": step["name"] if step else "cleanStateCheckCommand"}
    if not step:
        return failure
    if step["status"] == "TIMEOUT":
        return dict(failure, failureOwner="ENVIRONMENT", actualResult="State isolation command timed out: " + step["name"])
    # Only an executed, failing command can supply a structured failure owner.
    if step["status"] != "FAIL" or not step.get("exitCode"):
        return failure
    try:
        value = json.loads(step.get("stdout", ""))
    except (ValueError, TypeError):
        return failure
    if (isinstance(value, dict) and isinstance(value.get("status"), str) and value["status"] in {"FAIL", "BLOCKED"}
            and isinstance(value.get("failureOwner"), str) and value["failureOwner"] in FAILURE_OWNERS - {""}
            and isinstance(value.get("actualResult"), str) and value["actualResult"].strip()):
        failure.update(failureOwner=value["failureOwner"], actualResult=bounded_text(value["actualResult"]))
    return failure


def execute_adapter(manifest, adapter_dir, evidence_output_path, plan_path, frontend_base_url, backend_base_url, output_dir, timeout_seconds=180, runtime_env=None, runtime_context=None):
    if is_binding(manifest):
        context = runtime_context or ExecutionContext.from_env(dict(runtime_env or {}, BACKEND_BASE_URL=backend_base_url, FRONTEND_BASE_URL=frontend_base_url))
        return execute_binding(manifest, adapter_dir, "browser", read_json(plan_path), evidence_output_path, context, timeout_seconds)
    adapter_dir = realpath(adapter_dir)
    evidence_output_path = realpath(evidence_output_path)
    evidence_output_path.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(runtime_env or {})
    env.update(
        {
            "FRONTEND_BASE_URL": frontend_base_url,
            "BACKEND_BASE_URL": backend_base_url,
            "ACCEPTANCE_PLAN_PATH": str(realpath(plan_path)),
            "BROWSER_ACCEPTANCE_EVIDENCE_PATH": str(evidence_output_path),
            "BROWSER_ACCEPTANCE_OUTPUT_DIR": str(realpath(output_dir)),
            "HEADLESS": "true",
        }
    )
    result = run_command(manifest["command"], adapter_dir, env=env, timeout_seconds=timeout_seconds)
    result["evidencePath"] = str(evidence_output_path)
    return result


def load_adapter_evidence(path):
    path = Path(path)
    if not path.exists() or not path.is_file():
        raise BrowserAcceptanceError("Browser adapter evidence missing.")
    try:
        evidence = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise BrowserAcceptanceError("Browser adapter evidence malformed.") from exc
    if evidence.get("schemaVersion") != 1:
        raise BrowserAcceptanceError("Browser adapter evidence schemaVersion must be 1.")
    if not isinstance(evidence.get("results"), list):
        raise BrowserAcceptanceError("Browser adapter evidence results must be a list.")
    return redact(evidence)


def critical_network_errors(result, run_evidence):
    return network_diagnostics({"networkEvents": (run_evidence.get("networkEvents") or []) + (result.get("networkEvents") or [])})


def critical_console_errors(result, run_evidence):
    return console_diagnostics({key: (run_evidence.get(key) or []) + (result.get(key) or [])
        for key in ("networkEvents", "consoleEvents", "ignoredConsoleErrorSubstrings")})


def has_browser_proof(result, run_evidence):
    proof = result.get("browser") or run_evidence.get("browser") or {}
    return proof.get("launched") is True


def has_page_load(result):
    return bool(result.get("pageLoads"))


def has_action(result):
    return bool(result.get("actions"))


def has_screenshot(result):
    return bool(result.get("screenshotRefs"))


def has_network_capture(result, run_evidence):
    return bool(result.get("networkEvidenceRefs") or result.get("networkEvents") or run_evidence.get("networkEvents"))


def has_console_capture(result, run_evidence):
    return "consoleEvents" in result or "consoleEvents" in run_evidence or bool(result.get("consoleEvidenceRefs"))


def has_read_back(result):
    evidence = result.get("evidence") or {}
    return bool(result.get("readBackEvidenceRefs") or evidence.get("readBack") or evidence.get("persistence"))


def has_negative(result):
    evidence = result.get("evidence") or {}
    return bool(evidence.get("negative"))


def has_authorization(result):
    evidence = result.get("evidence") or {}
    return bool(evidence.get("authorization"))


def validate_result_for_obligation(result, obligation, run_evidence):
    if "caseReceipt" in result:
        from case_receipt import read_judgment
        return read_judgment(result, obligation)
    # Version-1 command evidence is retained for historical compatibility only.
    if "BROWSER" not in (obligation.get("evidenceRequirements") or []):
        raise BrowserAcceptanceError("Browser acceptance requires a frozen BROWSER obligation.")
    findings = []
    status = result.get("status")
    if result.get("obligationId") != obligation.get("obligationId"):
        findings.append("wrong obligation id")
    if status not in RESULT_STATUSES:
        findings.append("invalid status")
    if result.get("failureOwner", "") not in FAILURE_OWNERS:
        findings.append("invalid failure owner")
    if status == "PASS":
        if not has_browser_proof(result, run_evidence):
            findings.append("missing real browser launch evidence")
        if not has_page_load(result):
            findings.append("missing real frontend navigation evidence")
        if not has_action(result):
            findings.append("missing browser action evidence")
        if not has_screenshot(result):
            findings.append("missing screenshot evidence")
        if not has_network_capture(result, run_evidence):
            findings.append("missing network evidence")
        if not has_console_capture(result, run_evidence):
            findings.append("missing console capture evidence")
        evidence_requirements = set(obligation.get("evidenceRequirements") or [])
        if "PERSISTENCE" in evidence_requirements and not has_read_back(result):
            findings.append("missing persisted state read-back evidence")
        if ("NEGATIVE_BEHAVIOR" in evidence_requirements or obligation.get("negativeCase")) and not has_negative(result):
            findings.append("missing negative browser behavior evidence")
        if "AUTHORIZATION" in evidence_requirements and not has_authorization(result):
            findings.append("missing authorization-through-ui evidence")
        if critical_network_errors(result, run_evidence):
            findings.append("critical network errors captured")
        if critical_console_errors(result, run_evidence):
            findings.append("critical console errors captured")
    if findings:
        return {
            "obligationId": obligation.get("obligationId"),
            "sourceRequirementIds": obligation.get("sourceRequirementIds") or [],
            "status": "FAIL" if status == "PASS" else status if status in RESULT_STATUSES else "FAIL",
            "failureOwner": "BROWSER_ADAPTER" if status == "PASS" else result.get("failureOwner") or "BROWSER_ADAPTER",
            "findings": findings,
            "expectedResult": obligation.get("expectedResult"),
            "actualResult": result.get("actualResult") or "; ".join(findings),
            "browserEvidenceRefs": result.get("browserEvidenceRefs") or [],
            "screenshotRefs": result.get("screenshotRefs") or [],
            "networkEvidenceRefs": result.get("networkEvidenceRefs") or [],
            "consoleEvidenceRefs": result.get("consoleEvidenceRefs") or [],
            "readBackEvidenceRefs": result.get("readBackEvidenceRefs") or [],
            "durationSeconds": result.get("durationSeconds", 0),
            "evidence": result.get("evidence") or {},
        }
    return {
        "obligationId": obligation.get("obligationId"),
        "sourceRequirementIds": obligation.get("sourceRequirementIds") or [],
        "status": status,
        "failureOwner": result.get("failureOwner", ""),
        "findings": [],
        "expectedResult": obligation.get("expectedResult"),
        "actualResult": result.get("actualResult") or status,
        "browserEvidenceRefs": result.get("browserEvidenceRefs") or [],
        "screenshotRefs": result.get("screenshotRefs") or [],
        "networkEvidenceRefs": result.get("networkEvidenceRefs") or [],
        "consoleEvidenceRefs": result.get("consoleEvidenceRefs") or [],
        "readBackEvidenceRefs": result.get("readBackEvidenceRefs") or [],
        "durationSeconds": result.get("durationSeconds", 0),
        "evidence": result.get("evidence") or {},
    }


def aggregate_results(selected_obligations, adapter_evidence):
    run_evidence = adapter_evidence.get("runEvidence") or {}
    by_id = {item.get("obligationId"): item for item in adapter_evidence.get("results") or []}
    results = []
    for obligation in selected_obligations:
        oid = obligation["obligationId"]
        if oid not in by_id:
            results.append(
                {
                    "obligationId": oid,
                    "sourceRequirementIds": obligation.get("sourceRequirementIds") or [],
                    "status": "BLOCKED",
                    "executionState": "BLOCKED_DEPENDENCY",
                    "judgmentState": "UNVERIFIED",
                    "failureOwner": "BROWSER_ADAPTER",
                    "findings": ["required browser obligation unaccounted"],
                    "expectedResult": obligation.get("expectedResult"),
                    "actualResult": "No browser adapter evidence was emitted for this obligation.",
                    "browserEvidenceRefs": [],
                    "screenshotRefs": [],
                    "networkEvidenceRefs": [],
                    "consoleEvidenceRefs": [],
                    "readBackEvidenceRefs": [],
                    "durationSeconds": 0,
                    "evidence": {},
                }
            )
        else:
            results.append(validate_result_for_obligation(by_id[oid], obligation, run_evidence))
    selected_ids = {item["obligationId"] for item in selected_obligations}
    summary = {
        "requiredBrowserObligationsPlanned": len(selected_obligations),
        "requiredBrowserObligationsExecutable": len([oid for oid in by_id if oid in selected_ids]),
        "requiredBrowserObligationsExecuted": sum(item.get("executionState") == "EXECUTED" if "executionState" in item else bool(item.get("browserEvidenceRefs") or item.get("screenshotRefs")) for item in results),
        "requiredBrowserObligationsPassed": len([item for item in results if item["status"] == "PASS"]),
        "requiredBrowserObligationsFailed": len([item for item in results if item["status"] == "FAIL"]),
        "requiredBrowserObligationsBlocked": len([item for item in results if item["status"] == "BLOCKED"]),
        "requiredBrowserObligationsUnaccounted": len([item for item in results if "required browser obligation unaccounted" in item.get("findings", [])]),
        "criticalNetworkErrors": len(critical_network_errors({}, run_evidence)),
        "criticalConsoleErrors": len(critical_console_errors({}, run_evidence)),
    }
    top = "PASS"
    if summary["requiredBrowserObligationsBlocked"]:
        top = "BLOCKED"
    if summary["requiredBrowserObligationsFailed"]:
        top = "FAIL"
    if summary["requiredBrowserObligationsUnaccounted"]:
        top = "BLOCKED"
    return top, summary, results


def run_browser_acceptance(plan_path, coverage_matrix_path, freeze_manifest_path, customer_workspace, adapter_manifest_path, output_dir, frontend_base_url, backend_base_url, state_isolation_manifest_path=None, framework_root=None, timeout_seconds=180, runtime_env=None, runtime_context=None):
    started = time.time()
    plan_path = realpath(plan_path)
    coverage_matrix_path = realpath(coverage_matrix_path)
    freeze_manifest_path = realpath(freeze_manifest_path)
    customer_workspace = realpath(customer_workspace)
    adapter_manifest_path = realpath(adapter_manifest_path)
    adapter_dir = adapter_manifest_path.parent
    output_dir = realpath(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    plan = read_json(plan_path)
    selected = select_browser_obligations(plan)
    frozen_snapshot = snapshot_files([plan_path, coverage_matrix_path, freeze_manifest_path])
    customer_before = tree_hash(customer_workspace)
    framework_before = tree_hash(framework_root) if framework_root else ""
    manifest = load_adapter_manifest(adapter_manifest_path, selected)
    adapter_before = tree_hash(adapter_dir)

    runtime_env = dict(runtime_env or {}, CUSTOMER_WORKSPACE=str(customer_workspace))
    state_evidence = run_state_isolation(state_isolation_manifest_path, output_dir, timeout_seconds=timeout_seconds, runtime_env=runtime_env, runtime_context=runtime_context, plan=plan)
    if state_evidence["status"] != "PASS":
        adapter_evidence = {"schemaVersion": 1, "results": [], "runEvidence": {}}
        top_status, summary, results = aggregate_results(selected, adapter_evidence)
        for item in results:
            item["failureOwner"] = state_evidence.get("failureOwner", "FRAMEWORK")
            item["actualResult"] = state_evidence.get("actualResult", "Fresh browser runtime state could not be established.")
            item["evidence"] = {"stateIsolation": {"status": "FAIL", "failedStep": state_evidence.get("failedStep"), "evidenceRef": str(output_dir / "state-isolation-evidence.json")}}
    else:
        evidence_path = output_dir / "raw-browser-adapter-evidence.json"
        execution = execute_adapter(manifest, adapter_dir, evidence_path, plan_path, frontend_base_url, backend_base_url, output_dir, timeout_seconds, runtime_env=runtime_env, runtime_context=runtime_context)
        if execution["status"] != "PASS":
            adapter_evidence = {"schemaVersion": 1, "results": [], "runEvidence": {}}
            top_status, summary, results = aggregate_results(selected, adapter_evidence)
            for item in results:
                item["failureOwner"] = execution.get("failureOwner") or ("BROWSER_ADAPTER" if execution["status"] != "TIMEOUT" else "ENVIRONMENT")
                item["actualResult"] = execution.get("actualResult") or "Browser adapter execution did not complete successfully."
        else:
            adapter_evidence = load_adapter_evidence(evidence_path)
            top_status, summary, results = aggregate_results(selected, adapter_evidence)

    verify_snapshot(frozen_snapshot, "frozen acceptance truth")
    customer_after = tree_hash(customer_workspace)
    framework_after = tree_hash(framework_root) if framework_root else framework_before
    if customer_before != customer_after:
        raise BrowserAcceptanceError("Customer source mutated during browser acceptance.")
    if framework_before != framework_after:
        raise BrowserAcceptanceError("Framework source mutated during browser acceptance.")

    result = {
        "schemaVersion": 1,
        "browserAcceptanceVersion": BROWSER_ACCEPTANCE_VERSION,
        "status": top_status,
        "frontendBaseUrl": frontend_base_url,
        "backendBaseUrl": backend_base_url,
        "acceptancePlanHash": data_hash(plan),
        "coverageMatrixHash": data_hash(read_json(coverage_matrix_path)),
        "freezeManifestHash": file_hash(freeze_manifest_path),
        "customerSourceHash": customer_before,
        "browserAdapterHash": adapter_before,
        "browserAdapterManifestPath": str(adapter_manifest_path),
        "stateIsolation": state_evidence,
        "summary": summary,
        "obligationResults": results,
        "businessAcceptanceStage": "BROWSER_E2E_ONLY",
        "durationSeconds": round(time.time() - started, 3),
        "frameworkChanges": 0,
        "customerFunctionalSourceChanges": 0,
        "frozenTruthChanges": 0,
    }
    result_path = output_dir / "browser-blackbox-acceptance-result.json"
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_human_report(output_dir / "browser-blackbox-acceptance-report.md", result)
    write_coverage_result(output_dir / "browser-acceptance-coverage.json", plan, coverage_matrix_path, result)
    return result


def write_human_report(path, result):
    summary = result["summary"]
    lines = [
        "# Browser Black-Box Acceptance",
        "",
        "Browser Acceptance = %s" % result["status"],
        "Required = %s" % summary["requiredBrowserObligationsPlanned"],
        "Passed = %s" % summary["requiredBrowserObligationsPassed"],
        "Failed = %s" % summary["requiredBrowserObligationsFailed"],
        "Blocked = %s" % summary["requiredBrowserObligationsBlocked"],
        "Unaccounted = %s" % summary["requiredBrowserObligationsUnaccounted"],
        "Critical Journey = %s" % result["status"],
        "Network Errors = %s" % summary["criticalNetworkErrors"],
        "Console Errors = %s" % summary["criticalConsoleErrors"],
        "State Isolation = %s" % result["stateIsolation"]["status"],
        "Duration = %s" % result["durationSeconds"],
        "",
    ]
    for item in result["obligationResults"]:
        if item["status"] != "PASS":
            lines.append("- `%s` %s owner=%s actual=%s" % (item["obligationId"], item["status"], item.get("failureOwner"), bounded_text(item.get("actualResult"), 300)))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_coverage_result(path, plan, coverage_matrix_path, result):
    coverage = read_json(coverage_matrix_path)
    by_obligation = {item["obligationId"]: item for item in result["obligationResults"]}
    rows = []
    for req in plan.get("sourceRequirements") or []:
        for ref in coverage.get("sourceToObligations", {}).get(req["requirementId"], []):
            oid = ref["obligationId"]
            if oid in by_obligation:
                rows.append({"requirementId": req["requirementId"], "obligationId": oid, "browserStatus": by_obligation[oid]["status"], "evidenceRefs": by_obligation[oid].get("browserEvidenceRefs", [])})
    Path(path).write_text(json.dumps({"schemaVersion": 1, "rows": rows}, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--acceptance-plan", required=True)
    parser.add_argument("--coverage-matrix", required=True)
    parser.add_argument("--freeze-manifest", required=True)
    parser.add_argument("--customer-workspace", required=True)
    parser.add_argument("--adapter-manifest", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--frontend-base-url", required=True)
    parser.add_argument("--backend-base-url", required=True)
    parser.add_argument("--state-isolation-manifest")
    parser.add_argument("--framework-root")
    parser.add_argument("--timeout-seconds", type=int, default=180)
    args = parser.parse_args(argv)
    result = run_browser_acceptance(
        args.acceptance_plan,
        args.coverage_matrix,
        args.freeze_manifest,
        args.customer_workspace,
        args.adapter_manifest,
        args.output,
        args.frontend_base_url,
        args.backend_base_url,
        args.state_isolation_manifest,
        args.framework_root,
        args.timeout_seconds,
    )
    summary = result["summary"]
    print("Browser Acceptance = %s" % result["status"])
    print("Required = %s" % summary["requiredBrowserObligationsPlanned"])
    print("Passed = %s" % summary["requiredBrowserObligationsPassed"])
    print("Failed = %s" % summary["requiredBrowserObligationsFailed"])
    print("Blocked = %s" % summary["requiredBrowserObligationsBlocked"])
    print("Unaccounted = %s" % summary["requiredBrowserObligationsUnaccounted"])
    print("Result path = %s" % (Path(args.output) / "browser-blackbox-acceptance-result.json"))
    print("Duration = %s" % result["durationSeconds"])
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
