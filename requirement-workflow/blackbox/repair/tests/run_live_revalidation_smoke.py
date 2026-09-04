#!/usr/bin/env python3
"""Explicit single-attempt live smoke. Never collected by the regression suite."""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revalidation_fixture import create_fixture
from acceptance_revalidation import RealAcceptanceRevalidator, write_json
from generation.provider.boundary import tree_hash
from repair.bounded_repair import run_bounded_repair


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--framework-root", required=True)
    args = parser.parse_args()
    run_root = Path(args.run_root).resolve()
    evidence = Path(args.evidence).resolve()
    framework = Path(args.framework_root).resolve()
    run_root.mkdir(parents=True, exist_ok=False)
    evidence.mkdir(parents=True, exist_ok=False)
    started = time.time()
    result = {"status": "BLOCKED", "attempts": 1, "initialAcceptance": "NOT_REACHED", "repairRounds": 0, "manualCustomerSourceEdits": 0, "frameworkMutations": 0, "acceptanceMutations": 0}
    try:
        customer, context, _ = create_fixture(run_root)
        result.update({"customerWorkspace": str(customer), "initialSourceHash": tree_hash(customer), "contextPath": str(context)})
        framework_hash = tree_hash(framework)
        initial = RealAcceptanceRevalidator(context, framework)(customer, evidence / "initial")
        result["initialAcceptance"] = initial["status"]
        result["initialFindings"] = initial["findings"]
        write_json(evidence / "initial-validation.json", initial)
        print("SMOKE_INITIAL = %s; findings=%s" % (initial["status"], len(initial["findings"])), flush=True)
        if initial["status"] != "FAIL" or not initial["findings"] or any(f["failureOwner"] not in {"CUSTOMER_CODE", "CUSTOMER_UI"} for f in initial["findings"]):
            result["firstBlocker"] = initial.get("failureOwner") or "INITIAL_CUSTOMER_FAILURE_NOT_PROVEN"
            return 1
        print("SMOKE_REPAIR = starting production Codex repair; maximum two rounds", flush=True)
        repaired = run_bounded_repair(customer, initial["findings"], evidence / "repair", customer_root=run_root, framework_root=framework, revalidation_context=context, initial_validation_result=initial, timeout_seconds=600)
        result.update({"repairRounds": repaired["roundsExecuted"], "repairResultPath": str(evidence / "repair/bounded-repair-result.json"), "finalFindings": repaired["finalRemainingFindings"], "finalAcceptance": repaired["status"], "repairedSourceHash": repaired["finalCustomerSourceHash"], "frameworkMutations": int(tree_hash(framework) != framework_hash), "acceptanceMutations": repaired["acceptanceTruthChangesByRepairAgent"], "codexDurationSeconds": sum(r["repairInvocation"]["durationSeconds"] for r in repaired["rounds"]), "changedFiles": sorted({p for row in repaired["rounds"] for p in row["sourceFilesChanged"]})})
        if repaired["rounds"]:
            last = repaired["rounds"][-1]["revalidation"]
            for key in ["build", "runtime", "stage3", "stage4", "stage5"]:
                result[key] = last[key]["status"]
            result["revalidatedSourceHash"] = last.get("sourceHash")
            result["runtimeCleanup"] = last.get("runtimeCleanup", {}).get("status")
        proven = repaired["status"] == "PASS" and result["initialSourceHash"] != result["repairedSourceHash"] and result["repairedSourceHash"] == result.get("revalidatedSourceHash") and result["frameworkMutations"] == 0 and result["acceptanceMutations"] == 0 and all(result.get(k) == "PASS" for k in ["build", "runtime", "stage3", "stage4", "stage5", "runtimeCleanup"])
        result["status"] = "PASS" if proven else "BLOCKED"
        if not proven:
            result["firstBlocker"] = repaired["finalRemainingFindings"][0] if repaired["finalRemainingFindings"] else "LIVE_CLOSURE_NOT_PROVEN"
        return 0 if proven else 1
    except Exception as exc:
        result["firstBlocker"] = "%s: %s" % (type(exc).__name__, exc)
        return 1
    finally:
        result["durationSeconds"] = round(time.time() - started, 3)
        write_json(evidence / "stage6-live-real-repair-revalidation-smoke-result.json", result)
        print("SMOKE_RESULT = " + json.dumps(result), flush=True)


if __name__ == "__main__":
    sys.exit(main())
