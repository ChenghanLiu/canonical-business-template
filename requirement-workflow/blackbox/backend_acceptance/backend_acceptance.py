#!/usr/bin/env python3
"""Execute backend/API black-box acceptance against a running customer backend."""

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


BACKEND_ACCEPTANCE_VERSION = "black-box-backend-acceptance-v1"
RESULT_STATUSES = {"PASS", "FAIL", "BLOCKED"}
FAILURE_OWNERS = {"CUSTOMER_CODE", "ACCEPTANCE_ADAPTER", "FRAMEWORK", "ENVIRONMENT", "CUSTOMER_RUNTIME", ""}
SENSITIVE_KEYS = {"authorization", "token", "access_token", "password", "secret", "cookie", "set-cookie", "api_key"}


class BackendAcceptanceError(RuntimeError):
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
        raise BackendAcceptanceError("%s mutated: %s" % (label, ", ".join(changed)))


def select_backend_obligations(plan, required_only=True):
    return select_obligations(plan, "BACKEND_API", required_only)


def required_evidence_strength(obligation):
    required = {"HTTP"}
    evidence = set(obligation.get("evidenceRequirements") or [])
    if "PERSISTENCE" in evidence:
        required.add("READ_BACK")
    if "AUTHORIZATION" in evidence:
        required.add("AUTHORIZATION")
    if "NEGATIVE_BEHAVIOR" in evidence or obligation.get("negativeCase"):
        required.add("NEGATIVE")
    if obligation.get("sideEffects"):
        required.add("SIDE_EFFECT")
    return required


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


def bounded_text(value, limit=2000):
    text = "" if value is None else str(value)
    if len(text) <= limit:
        return text
    return text[:limit] + "...[truncated]"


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
        findings.append("manifest missing required backend obligations: %s" % ", ".join(missing))
    return {"status": "PASS" if not findings else "FAIL", "findings": findings}


def load_adapter_manifest(path, selected_obligations):
    manifest = read_json(path)
    validation = validate_adapter_manifest(manifest, selected_obligations)
    if validation["status"] != "PASS":
        raise BackendAcceptanceError("Adapter manifest invalid: %s" % "; ".join(validation["findings"]))
    return manifest


def execute_adapter(manifest, adapter_dir, evidence_output_path, plan_path, backend_base_url, timeout_seconds=180, runtime_env=None, runtime_context=None):
    if is_binding(manifest):
        context = runtime_context or ExecutionContext.from_env(dict(runtime_env or {}, BACKEND_BASE_URL=backend_base_url))
        return execute_binding(manifest, adapter_dir, "backend", read_json(plan_path), evidence_output_path, context, timeout_seconds)
    adapter_dir = realpath(adapter_dir)
    evidence_output_path = realpath(evidence_output_path)
    evidence_output_path.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(runtime_env or {})
    env.update(
        {
            "BACKEND_BASE_URL": backend_base_url,
            "ACCEPTANCE_PLAN_PATH": str(realpath(plan_path)),
            "BACKEND_ACCEPTANCE_EVIDENCE_PATH": str(evidence_output_path),
        }
    )
    started = time.time()
    try:
        completed = subprocess.run(
            manifest["command"],
            cwd=str(adapter_dir),
            env=env,
            universal_newlines=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout_seconds,
        )
        return {
            "status": "PASS" if completed.returncode == 0 else "FAIL",
            "exitCode": completed.returncode,
            "stdout": bounded_text(completed.stdout),
            "stderr": bounded_text(completed.stderr),
            "durationSeconds": round(time.time() - started, 3),
            "evidencePath": str(evidence_output_path),
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "status": "TIMEOUT",
            "exitCode": None,
            "stdout": bounded_text(exc.stdout),
            "stderr": bounded_text(exc.stderr),
            "durationSeconds": round(time.time() - started, 3),
            "evidencePath": str(evidence_output_path),
        }


def load_adapter_evidence(path):
    path = Path(path)
    if not path.exists() or not path.is_file():
        raise BackendAcceptanceError("Adapter evidence missing.")
    try:
        evidence = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise BackendAcceptanceError("Adapter evidence malformed.") from exc
    if evidence.get("schemaVersion") != 1:
        raise BackendAcceptanceError("Adapter evidence schemaVersion must be 1.")
    if not isinstance(evidence.get("results"), list):
        raise BackendAcceptanceError("Adapter evidence results must be a list.")
    return redact(evidence)


def interaction_count(result):
    return len(result.get("httpInteractions") or [])


def has_read_back(result):
    evidence = result.get("evidence") or {}
    return bool(evidence.get("readBack") or evidence.get("persistence") or evidence.get("normalizedFacts"))


def has_authorization(result):
    evidence = result.get("evidence") or {}
    return bool(evidence.get("authorization"))


def has_negative(result):
    evidence = result.get("evidence") or {}
    return bool(evidence.get("negative"))


def has_side_effect(result):
    evidence = result.get("evidence") or {}
    return bool(evidence.get("sideEffects") or evidence.get("crossEntity"))


def validate_result_for_obligation(result, obligation):
    if "caseReceipt" in result:
        from case_receipt import read_judgment
        return read_judgment(result, obligation)
    # Version-1 command evidence is retained for historical compatibility only.
    if "BACKEND_API" not in (obligation.get("evidenceRequirements") or []):
        raise BackendAcceptanceError("Backend evidence cannot prove an obligation without frozen BACKEND_API modality.")
    findings = []
    status = result.get("status")
    if result.get("obligationId") != obligation.get("obligationId"):
        findings.append("wrong obligation id")
    if status not in RESULT_STATUSES:
        findings.append("invalid status")
    if result.get("failureOwner", "") not in FAILURE_OWNERS:
        findings.append("invalid failure owner")
    required = required_evidence_strength(obligation)
    if "HTTP" in required and interaction_count(result) == 0:
        findings.append("missing real HTTP evidence")
    if status == "PASS":
        if "READ_BACK" in required and not has_read_back(result):
            findings.append("missing persistence/read-back evidence")
        if "AUTHORIZATION" in required and not has_authorization(result):
            findings.append("missing authorization evidence")
        if "NEGATIVE" in required and not has_negative(result):
            findings.append("missing negative behavior evidence")
        if "SIDE_EFFECT" in required and not has_side_effect(result):
            findings.append("missing cross-entity side-effect evidence")
    facts = (result.get("evidence") or {}).get("normalizedFacts") or []
    for fact in facts:
        if isinstance(fact, dict) and fact.get("sourceInteraction") and not any(item.get("id") == fact.get("sourceInteraction") for item in result.get("httpInteractions") or []):
            findings.append("normalized fact references missing HTTP evidence")
    if findings:
        return {
            "obligationId": obligation.get("obligationId"),
            "sourceRequirementIds": obligation.get("sourceRequirementIds") or [],
            "status": "FAIL" if status == "PASS" else status if status in RESULT_STATUSES else "FAIL",
            "failureOwner": "ACCEPTANCE_ADAPTER" if status == "PASS" else result.get("failureOwner") or "ACCEPTANCE_ADAPTER",
            "findings": findings,
            "expectedResult": obligation.get("expectedResult"),
            "actualResult": ("Adapter evidence invalid: " + "; ".join(findings)) if status == "PASS" else result.get("actualResult") or "; ".join(findings),
            "httpInteractions": result.get("httpInteractions") or [],
            "evidence": result.get("evidence") or {},
            "durationSeconds": result.get("durationSeconds", 0),
        }
    return {
        "obligationId": obligation.get("obligationId"),
        "sourceRequirementIds": obligation.get("sourceRequirementIds") or [],
        "status": status,
        "failureOwner": result.get("failureOwner", ""),
        "findings": [],
        "expectedResult": obligation.get("expectedResult"),
        "actualResult": result.get("actualResult") or status,
        "httpInteractions": result.get("httpInteractions") or [],
        "evidence": result.get("evidence") or {},
        "durationSeconds": result.get("durationSeconds", 0),
    }


def aggregate_results(selected_obligations, adapter_evidence):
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
                    "failureOwner": "ACCEPTANCE_ADAPTER",
                    "findings": ["required backend obligation unaccounted"],
                    "expectedResult": obligation.get("expectedResult"),
                    "actualResult": "No adapter evidence was emitted for this obligation.",
                    "httpInteractions": [],
                    "evidence": {},
                    "durationSeconds": 0,
                }
            )
        else:
            results.append(validate_result_for_obligation(by_id[oid], obligation))
    summary = {
        "requiredBackendObligationsPlanned": len(selected_obligations),
        "requiredBackendObligationsExecutable": len([oid for oid in by_id if oid in {item["obligationId"] for item in selected_obligations}]),
        "requiredBackendObligationsExecuted": sum(item.get("executionState") == "EXECUTED" if "executionState" in item else bool(item.get("httpInteractions")) for item in results),
        "requiredBackendObligationsPassed": len([item for item in results if item["status"] == "PASS"]),
        "requiredBackendObligationsFailed": len([item for item in results if item["status"] == "FAIL"]),
        "requiredBackendObligationsBlocked": len([item for item in results if item["status"] == "BLOCKED"]),
        "requiredBackendObligationsUnaccounted": len([item for item in results if "required backend obligation unaccounted" in item.get("findings", [])]),
    }
    top = "PASS"
    if summary["requiredBackendObligationsBlocked"]:
        top = "BLOCKED"
    if summary["requiredBackendObligationsFailed"]:
        top = "FAIL"
    if summary["requiredBackendObligationsUnaccounted"]:
        top = "BLOCKED"
    return top, summary, results


def adapter_hash(adapter_dir):
    return tree_hash(adapter_dir)


def run_backend_acceptance(plan_path, coverage_matrix_path, freeze_manifest_path, customer_workspace, adapter_manifest_path, output_dir, backend_base_url, framework_root=None, timeout_seconds=180, runtime_env=None, runtime_context=None):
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
    selected = select_backend_obligations(plan)
    frozen_snapshot = snapshot_files([plan_path, coverage_matrix_path, freeze_manifest_path])
    customer_before = tree_hash(customer_workspace)
    framework_before = tree_hash(framework_root) if framework_root else ""
    manifest = load_adapter_manifest(adapter_manifest_path, selected)
    adapter_before = adapter_hash(adapter_dir)

    evidence_path = output_dir / "raw-adapter-evidence.json"
    runtime_env = dict(runtime_env or {}, CUSTOMER_WORKSPACE=str(customer_workspace))
    runtime_env = dict(runtime_env or {}, CUSTOMER_WORKSPACE=str(customer_workspace))
    execution = execute_adapter(manifest, adapter_dir, evidence_path, plan_path, backend_base_url, timeout_seconds, runtime_env=runtime_env, runtime_context=runtime_context)
    verify_snapshot(frozen_snapshot, "frozen acceptance truth")
    customer_after = tree_hash(customer_workspace)
    framework_after = tree_hash(framework_root) if framework_root else framework_before
    if customer_before != customer_after:
        raise BackendAcceptanceError("Customer source mutated during adapter execution.")
    if framework_before != framework_after:
        raise BackendAcceptanceError("Framework source mutated during adapter execution.")

    if execution["status"] != "PASS":
        adapter_evidence = {"schemaVersion": 1, "results": []}
        top_status, summary, results = aggregate_results(selected, adapter_evidence)
        for item in results:
            item["failureOwner"] = execution.get("failureOwner") or ("ACCEPTANCE_ADAPTER" if execution["status"] != "TIMEOUT" else "ENVIRONMENT")
            item["actualResult"] = execution.get("actualResult") or "Adapter execution did not complete successfully."
    else:
        adapter_evidence = load_adapter_evidence(evidence_path)
        top_status, summary, results = aggregate_results(selected, adapter_evidence)

    result = {
        "schemaVersion": 1,
        "backendAcceptanceVersion": BACKEND_ACCEPTANCE_VERSION,
        "status": top_status,
        "backendBaseUrl": backend_base_url,
        "acceptancePlanHash": data_hash(plan),
        "coverageMatrixHash": data_hash(read_json(coverage_matrix_path)),
        "freezeManifestHash": file_hash(freeze_manifest_path),
        "customerSourceHash": customer_before,
        "adapterHash": adapter_before,
        "adapterManifestPath": str(adapter_manifest_path),
        "adapterExecution": execution,
        "summary": summary,
        "obligationResults": results,
        "businessAcceptanceStage": "BACKEND_API_ONLY",
        "durationSeconds": round(time.time() - started, 3),
        "frameworkChanges": 0,
        "customerFunctionalSourceChanges": 0,
        "frozenTruthChanges": 0,
        "firstShotMetrics": {
            "backendObligationsPassedFirstShot": summary["requiredBackendObligationsPassed"],
            "backendObligationsFailedFirstShot": summary["requiredBackendObligationsFailed"],
        },
    }
    result_path = output_dir / "backend-blackbox-acceptance-result.json"
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_human_report(output_dir / "backend-blackbox-acceptance-report.md", result)
    write_coverage_result(output_dir / "backend-acceptance-coverage.json", plan, coverage_matrix_path, result)
    return result


def write_human_report(path, result):
    summary = result["summary"]
    lines = [
        "# Backend Black-Box Acceptance",
        "",
        "Backend Acceptance = %s" % result["status"],
        "Required obligations = %s" % summary["requiredBackendObligationsPlanned"],
        "Passed = %s" % summary["requiredBackendObligationsPassed"],
        "Failed = %s" % summary["requiredBackendObligationsFailed"],
        "Blocked = %s" % summary["requiredBackendObligationsBlocked"],
        "Unaccounted = %s" % summary["requiredBackendObligationsUnaccounted"],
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
                rows.append({"requirementId": req["requirementId"], "obligationId": oid, "backendStatus": by_obligation[oid]["status"], "evidenceRefs": [oid]})
    Path(path).write_text(json.dumps({"schemaVersion": 1, "rows": rows}, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--acceptance-plan", required=True)
    parser.add_argument("--coverage-matrix", required=True)
    parser.add_argument("--freeze-manifest", required=True)
    parser.add_argument("--customer-workspace", required=True)
    parser.add_argument("--adapter-manifest", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--backend-base-url", required=True)
    parser.add_argument("--framework-root")
    parser.add_argument("--timeout-seconds", type=int, default=180)
    args = parser.parse_args(argv)
    result = run_backend_acceptance(
        args.acceptance_plan,
        args.coverage_matrix,
        args.freeze_manifest,
        args.customer_workspace,
        args.adapter_manifest,
        args.output,
        args.backend_base_url,
        args.framework_root,
        args.timeout_seconds,
    )
    summary = result["summary"]
    print("Backend Acceptance = %s" % result["status"])
    print("Required obligations = %s" % summary["requiredBackendObligationsPlanned"])
    print("Passed = %s" % summary["requiredBackendObligationsPassed"])
    print("Failed = %s" % summary["requiredBackendObligationsFailed"])
    print("Blocked = %s" % summary["requiredBackendObligationsBlocked"])
    print("Unaccounted = %s" % summary["requiredBackendObligationsUnaccounted"])
    print("Result path = %s" % (Path(args.output) / "backend-blackbox-acceptance-result.json"))
    print("Duration = %s" % result["durationSeconds"])
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
