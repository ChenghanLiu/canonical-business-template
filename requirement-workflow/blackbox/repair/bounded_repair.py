#!/usr/bin/env python3
"""Evidence-driven, bounded customer-source repair orchestration."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

BLACKBOX_DIR = Path(__file__).resolve().parents[1]
if str(BLACKBOX_DIR) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_DIR))

PROVIDER_DIR = BLACKBOX_DIR / "generation" / "provider"
if str(PROVIDER_DIR) not in sys.path:
    sys.path.insert(0, str(PROVIDER_DIR))

from boundary import CUSTOMER_ROOT, BoundaryError, assert_safe_customer_workspace, confined_codex_command, snapshot_files, tree_hash, validate_codex_confinement, verify_snapshot
from freeze import data_hash
from findings import FINDING_CONTRACT_VERSION, FindingContractError, REPAIRABLE_OWNERS, combine_evidence_refs, make_finding, validate_finding, validate_findings
from acceptance_findings import collect_findings
from acceptance_revalidation import RealAcceptanceRevalidator, RevalidationError


REPAIR_VERSION = "black-box-bounded-repair-v1"
REPAIR_PROMPT_VERSION = "bounded-customer-repair-prompt-v1"
MAX_REPAIR_ROUNDS = 2
FINAL_STATUSES = {"PASS", "REPAIR_REQUIRED", "REPAIR_BUDGET_EXHAUSTED", "BLOCKED", "BOUNDARY_VIOLATION"}
REPAIR_RESULT_STATUSES = {"FIXED", "PARTIAL", "NO_CHANGE", "FAILED"}
PROTECTED_DEFAULT_LABELS = {"acceptance-plan", "coverage-matrix", "freeze-manifest", "backend-acceptance", "browser-acceptance", "visual-rules"}


class RepairError(RuntimeError):
    pass


class BoundaryViolation(RepairError):
    pass


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def bounded(value, limit=4000):
    text = "" if value is None else str(value)
    if len(text) <= limit:
        return text
    return text[:limit] + "...[truncated]"


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def assert_no_symlink_escape(customer_workspace, customer_root=CUSTOMER_ROOT):
    workspace = assert_safe_customer_workspace(customer_workspace, customer_root)
    escapes = []
    for path in workspace.rglob("*"):
        if path.is_symlink():
            target = path.resolve()
            try:
                target.relative_to(workspace)
            except ValueError:
                escapes.append(str(path))
    if escapes:
        raise BoundaryViolation("customer symlink escape detected: %s" % ", ".join(sorted(escapes)))
    return workspace


def changed_files(before, after):
    before = before or {}
    after = after or {}
    names = sorted(set(before).union(after))
    return [name for name in names if before.get(name) != after.get(name)]


def source_file_hashes(root):
    root = Path(root).resolve()
    ignored = {".git", "node_modules", "target", "dist", "build", "runs", ".DS_Store", "__pycache__"}
    hashes = {}
    if not root.exists():
        return hashes
    for path in sorted(root.rglob("*")):
        if any(part in ignored for part in path.parts):
            continue
        if path.is_file() and not path.is_symlink():
            hashes[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def load_findings(path):
    payload = read_json(path)
    if isinstance(payload, list):
        return validate_findings(payload)
    if not isinstance(payload, dict):
        raise FindingContractError("FRAMEWORK_FINDING_CONTRACT_ERROR: expected a findings list or result object")
    if "findingContractVersion" in payload and payload["findingContractVersion"] != FINDING_CONTRACT_VERSION:
        raise FindingContractError("FRAMEWORK_FINDING_CONTRACT_ERROR: unsupported finding contract version")
    if "findings" in payload:
        return validate_findings(payload["findings"])
    if any(key in payload for key in ["stage3", "stage4", "stage5"]):
        return collect_findings(payload.get("stage3"), payload.get("stage4"), payload.get("stage5"))
    raise FindingContractError("FRAMEWORK_FINDING_CONTRACT_ERROR: result has no canonical findings")


def route_findings(findings):
    validate_findings(findings)
    repairable = [item for item in findings if item["failureOwner"] in REPAIRABLE_OWNERS]
    blockers = [item for item in findings if item["failureOwner"] not in REPAIRABLE_OWNERS]
    return {"repairable": repairable, "nonRepairable": blockers, "status": "REPAIR_REQUIRED" if repairable and not blockers else "BLOCKED" if blockers else "PASS"}


def evidence_bundle(findings, output_path, prior_history=None):
    validate_findings(findings)
    bundle = {
        "schemaVersion": 1,
        "findingContractVersion": FINDING_CONTRACT_VERSION,
        "repairVersion": REPAIR_VERSION,
        "repairableFindings": [summarize_finding(item) for item in findings],
        "priorRepairHistory": prior_history or [],
    }
    write_json(output_path, bundle)
    return bundle


def summarize_finding(item, evidence_limit=None):
    validate_finding(item)
    summary = dict(item)
    if evidence_limit is not None and "evidence" in summary:
        rendered = json.dumps(summary["evidence"], ensure_ascii=False)
        if len(rendered) > evidence_limit:
            summary["evidence"] = {"truncatedJson": bounded(rendered, evidence_limit)}
    return summary


def compile_repair_prompt(customer_workspace, round_number, source_hash, findings, evidence_path, repair_result_path, protected_paths, prior_history=None):
    prompt = """# %s

You are repairing a generated customer application.

Customer workspace:
`%s`

Current repair round: %s
Maximum repair rounds: %s
Current customer source hash: `%s`

Rules:
- Modify customer functional source/config only.
- Do not edit the framework repository.
- Do not edit raw requirements, frozen Acceptance Plan, coverage matrix, freeze manifest, backend/browser acceptance tests, Visual QA rules, UI diversity rules, or repair routing rules.
- Inspect the evidence and diagnose the root cause.
- Make the smallest coherent customer-only repair.
- Do not hard-code ACC IDs, fixture IDs, or expected acceptance responses.
- Do not bypass authorization, disable validation, delete failing features, hide required controls, or add wildcard bypasses solely to satisfy tests.
- Preserve unrelated working behavior.
- Run bounded customer-local checks before returning when practical.
- Write a structured repair result to the exact path below.

Repair result path:
`%s`

Protected paths:
%s

Evidence bundle:
`%s`

Repairable findings:
```json
%s
```

Prior repair history:
```json
%s
```

Required repair result JSON shape:
```json
{
  "schemaVersion": 1,
  "round": %s,
  "status": "FIXED | PARTIAL | NO_CHANGE | FAILED",
  "customerWorkspace": "%s",
  "sourceFilesChanged": [],
  "summary": "",
  "findingsAddressed": [],
  "findingsNotAddressed": [],
  "customerLocalChecks": [],
  "unresolvedIssues": []
}
```
""" % (
        REPAIR_PROMPT_VERSION,
        customer_workspace,
        round_number,
        MAX_REPAIR_ROUNDS,
        source_hash,
        repair_result_path,
        "\n".join("- `%s`" % path for path in protected_paths),
        evidence_path,
        json.dumps([summarize_finding(item, evidence_limit=2500) for item in findings], ensure_ascii=False, indent=2),
        json.dumps(prior_history or [], ensure_ascii=False, indent=2),
        round_number,
        customer_workspace,
    )
    return prompt


def validate_repair_result(result, round_number, customer_workspace):
    findings = []
    if result.get("schemaVersion") != 1:
        findings.append("schemaVersion must be 1")
    if result.get("round") != round_number:
        findings.append("round mismatch")
    if result.get("status") not in REPAIR_RESULT_STATUSES:
        findings.append("invalid status")
    if Path(result.get("customerWorkspace", "")).resolve() != Path(customer_workspace).resolve():
        findings.append("customerWorkspace mismatch")
    for key in ["sourceFilesChanged", "findingsAddressed", "findingsNotAddressed", "customerLocalChecks", "unresolvedIssues"]:
        if not isinstance(result.get(key), list):
            findings.append("%s must be a list" % key)
    if not isinstance(result.get("summary", ""), str):
        findings.append("summary must be a string")
    return {"status": "PASS" if not findings else "FAIL", "findings": findings}


class CodexRepairProvider:
    def __init__(self, customer_root=CUSTOMER_ROOT, framework_root=None):
        self.customer_root = Path(customer_root)
        self.framework_root = Path(framework_root).resolve() if framework_root else None

    def command(self, customer_workspace):
        return confined_codex_command(customer_workspace)

    def repair(self, prompt_path, customer_workspace, repair_result_path, timeout_seconds):
        prompt = Path(prompt_path).read_text(encoding="utf-8")
        command = self.command(customer_workspace)
        validate_codex_confinement(command, customer_workspace, customer_workspace, self.customer_root, repair_result_path, self.framework_root)
        started = time.time()
        try:
            completed = subprocess.run(
                command,
                input=prompt,
                cwd=str(customer_workspace),
                universal_newlines=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=timeout_seconds,
            )
            return {"status": "PASS" if completed.returncode == 0 else "FAIL", "exitCode": completed.returncode, "stdout": bounded(completed.stdout), "stderr": bounded(completed.stderr), "durationSeconds": round(time.time() - started, 3)}
        except subprocess.TimeoutExpired as exc:
            return {"status": "TIMEOUT", "exitCode": None, "stdout": bounded(getattr(exc, "stdout", "")), "stderr": bounded(getattr(exc, "stderr", "")), "durationSeconds": round(time.time() - started, 3)}


def default_revalidator(customer_workspace, round_dir):
    raise RevalidationError("Real revalidation dependencies must be bound before repair.")


def validate_revalidation(revalidation):
    findings = []
    for key in ["build", "runtime", "stage3", "stage4", "stage5"]:
        item = revalidation.get(key)
        if not isinstance(item, dict):
            findings.append("missing %s revalidation result" % key)
        elif item.get("status") not in {"PASS", "FAIL", "BLOCKED"}:
            findings.append("%s revalidation status must be PASS, FAIL, or BLOCKED" % key)
    return {"status": "PASS" if not findings else "FAIL", "findings": findings}


def revalidation_status_findings(revalidation):
    findings = []
    mapping = [
        ("build", "CUSTOMER_CODE", "Customer build failed after repair."),
        ("runtime", "CUSTOMER_CODE", "Customer runtime failed after repair."),
        ("stage3", "CUSTOMER_CODE", "Stage 3 backend acceptance still fails after repair."),
        ("stage4", "CUSTOMER_CODE", "Stage 4 browser acceptance still fails after repair."),
        ("stage5", "CUSTOMER_UI", "Stage 5 visual/UI quality still fails after repair."),
    ]
    for key, owner, message in mapping:
        item = revalidation.get(key) or {}
        if item.get("status") in {"FAIL", "BLOCKED"}:
            findings.append(make_finding(
                "revalidation:%s" % key, "REVALIDATION",
                item.get("failureOwner", owner), "%s revalidation passes." % key,
                item.get("actualResult") or message, evidence=item,
            ))
    return findings


def protected_snapshot(paths):
    files = []
    for path in paths or []:
        candidate = Path(path)
        if candidate.is_dir():
            files.extend([item for item in candidate.rglob("*") if item.is_file() and not item.is_symlink()])
        elif candidate.exists():
            files.append(candidate)
    return snapshot_files(files)


def verify_protected(snapshot):
    try:
        verify_snapshot(snapshot, "protected acceptance/framework assets")
    except BoundaryError as exc:
        raise BoundaryViolation(str(exc))


def finding_gate(item):
    stage = item["stage"]
    if stage == "STAGE_2_GENERATION":
        return "runtime" if "runtime" in item["findingId"].lower() else "build"
    if stage.startswith("STAGE_3"):
        return "stage3"
    if stage.startswith("STAGE_4"):
        return "stage4"
    if stage.startswith("STAGE_5"):
        return "stage5"
    return item["findingId"].split(":", 1)[-1]


def finding_passed(item, validation):
    gate = (validation or {}).get(finding_gate(item), {})
    if gate.get("status") == "PASS":
        return True
    return any(row.get("obligationId") == item.get("obligationId") and row.get("status") == "PASS" for row in gate.get("obligationResults", []) if item.get("obligationId"))


def run_bounded_repair(customer_workspace, initial_findings, output_dir, protected_paths=None, customer_root=CUSTOMER_ROOT, provider=None, revalidator=None, framework_root=None, max_rounds=MAX_REPAIR_ROUNDS, timeout_seconds=600, revalidation_context=None, initial_validation_result=None):
    validate_findings(initial_findings)
    if not 1 <= max_rounds <= MAX_REPAIR_ROUNDS:
        raise RepairError("V1 maximum repair rounds is %s." % MAX_REPAIR_ROUNDS)
    started = time.time()
    customer_workspace = assert_no_symlink_escape(customer_workspace, customer_root)
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    provider = provider or CodexRepairProvider(customer_root, framework_root)
    protected_paths = [str(Path(path).resolve()) for path in (protected_paths or [])]
    protected = protected_snapshot(protected_paths)
    framework_before = tree_hash(framework_root) if framework_root else ""
    source_before = tree_hash(customer_workspace)
    current_findings = list(initial_findings or [])
    route = route_findings(current_findings)
    rounds = []
    previous_validation = initial_validation_result
    if revalidator is None and route["status"] == "REPAIR_REQUIRED":
        try:
            revalidator = RealAcceptanceRevalidator(revalidation_context, framework_root)
            for path in revalidator.protected_paths:
                if path == customer_workspace or customer_workspace in path.parents:
                    raise RevalidationError("Acceptance truth is inside the repair writable root.")
            protected_paths += [str(p) for p in revalidator.protected_paths]
            protected = protected_snapshot(protected_paths)
        except Exception as exc:
            current_findings.append(make_finding("revalidation:dependencies", "REVALIDATION", "FRAMEWORK", "Frozen real revalidation dependencies are available before repair.", str(exc), evidence={"contextProvided": bool(revalidation_context)}))
            route = route_findings(current_findings)

    if route["status"] == "PASS":
        final_status = "PASS"
    elif route["nonRepairable"]:
        final_status = "BLOCKED"
    else:
        final_status = "REPAIR_REQUIRED"

    while final_status == "REPAIR_REQUIRED" and len(rounds) < max_rounds:
        round_number = len(rounds) + 1
        round_dir = output_dir / ("round-%s" % round_number)
        round_dir.mkdir(parents=True, exist_ok=False)
        repairable = route["repairable"]
        bundle_path = round_dir / "repair-evidence-bundle.json"
        bundle = evidence_bundle(repairable, bundle_path, rounds)
        prompt_path = round_dir / "repair-prompt.md"
        repair_result_path = round_dir / "repair-result.json"
        agent_result_dir = customer_workspace / ".blackbox-repair-control"
        agent_result_dir.mkdir(exist_ok=True)
        agent_result_path = agent_result_dir / ("round-%s-repair-result.json" % round_number)
        prompt = compile_repair_prompt(customer_workspace, round_number, source_before, repairable, bundle_path, agent_result_path, protected_paths, rounds)
        prompt_path.write_text(prompt, encoding="utf-8")
        prompt_manifest = {"schemaVersion": 1, "repairPromptVersion": REPAIR_PROMPT_VERSION, "repairPromptHash": sha256_text(prompt), "evidenceBundleHash": data_hash(bundle), "round": round_number}
        write_json(round_dir / "repair-prompt-manifest.json", prompt_manifest)
        files_before = source_file_hashes(customer_workspace)
        verify_protected(protected)
        if isinstance(revalidator, RealAcceptanceRevalidator):
            revalidator.verify_protected()
        repair_invocation = provider.repair(prompt_path, customer_workspace, agent_result_path, timeout_seconds)
        verify_protected(protected)
        if isinstance(revalidator, RealAcceptanceRevalidator):
            revalidator.verify_protected()
        if framework_root and tree_hash(framework_root) != framework_before:
            raise BoundaryViolation("framework mutated by repair agent")
        assert_no_symlink_escape(customer_workspace, customer_root)
        if not agent_result_path.exists():
            raise RepairError("repair result missing")
        repair_result = read_json(agent_result_path)
        write_json(repair_result_path, repair_result)
        agent_result_path.unlink()
        if agent_result_dir.exists() and not any(agent_result_dir.iterdir()):
            agent_result_dir.rmdir()
        files_after = source_file_hashes(customer_workspace)
        source_after = tree_hash(customer_workspace)
        schema = validate_repair_result(repair_result, round_number, customer_workspace)
        if schema["status"] != "PASS":
            raise RepairError("repair result schema invalid: %s" % "; ".join(schema["findings"]))
        if repair_invocation.get("status") != "PASS":
            raise RepairError("Repair invocation did not complete successfully; acceptance is not granted.")
        try:
            revalidation = revalidator(customer_workspace, round_dir)
        except Exception as exc:
            revalidation = {key: {"status": "BLOCKED", "reason": "Revalidation aborted."} for key in ["build", "runtime", "stage3", "stage4", "stage5"]}
            revalidation.update({"status": "BLOCKED", "findings": [make_finding("revalidation:exception", "REVALIDATION", "FRAMEWORK", "Independent revalidation completes.", str(exc), evidence={"exception": type(exc).__name__})]})
        verify_protected(protected)
        if tree_hash(customer_workspace) != source_after:
            raise BoundaryViolation("Customer source mutated during revalidation")
        if framework_root and tree_hash(framework_root) != framework_before:
            raise BoundaryViolation("Framework mutated during revalidation")
        validation = validate_revalidation(revalidation)
        if validation["status"] != "PASS":
            raise RepairError("revalidation result schema invalid: %s" % "; ".join(validation["findings"]))
        if revalidation.get("revalidatorType") == "REAL_ACCEPTANCE_REVALIDATION":
            current_findings = validate_findings(revalidation["findings"])
            if revalidation.get("sourceHash") != source_after or not revalidation.get("sourceHashVerified"):
                raise BoundaryViolation("Revalidated source identity does not match repaired source")
        else:
            current_findings = collect_findings(revalidation.get("stage3"), revalidation.get("stage4"), revalidation.get("stage5"))
            current_findings.extend(revalidation.get("findings") or [])
        if not current_findings:
            current_findings.extend(revalidation_status_findings(revalidation))
        if not current_findings and revalidation.get("status") != "PASS":
            current_findings.append(make_finding("revalidation:aggregation", "REVALIDATION", "FRAMEWORK", "All required revalidation gates pass.", "Revalidation was not PASS.", evidence=revalidation))
        route = route_findings(current_findings)
        remaining_required = len(current_findings)
        round_record = {
            "round": round_number,
            "promptManifest": prompt_manifest,
            "repairInvocation": repair_invocation,
            "repairResult": repair_result,
            "sourceHashBefore": source_before,
            "sourceHashAfter": source_after,
            "revalidatedSourceHash": revalidation.get("sourceHash"),
            "sourceFilesChanged": changed_files(files_before, files_after),
            "findingsBefore": len(repairable),
            "findingsAddressed": repair_result.get("findingsAddressed") or [],
            "findingsResolvedByRevalidation": sorted(f["findingId"] for f in repairable if finding_passed(f, revalidation) and f["findingId"] not in {item["findingId"] for item in current_findings}),
            "findingsRemaining": remaining_required,
            "newRequiredFindings": [item["findingId"] for item in current_findings if item["findingId"] not in {f["findingId"] for f in repairable}],
            "regressionsIntroduced": len([item for item in current_findings if finding_passed(item, previous_validation)]),
            "regressionBaselineAvailable": previous_validation is not None,
            "revalidation": revalidation,
        }
        rounds.append(round_record)
        previous_validation = revalidation
        write_json(round_dir / "repair-round-result.json", round_record)
        source_before = source_after
        if route["status"] == "PASS":
            final_status = "PASS"
        elif route["nonRepairable"]:
            final_status = "BLOCKED"
        else:
            final_status = "REPAIR_REQUIRED"

    repair_budget_exhausted = final_status == "REPAIR_REQUIRED" and len(rounds) >= max_rounds and current_findings
    if repair_budget_exhausted:
        final_status = "REPAIR_BUDGET_EXHAUSTED"
    final_result = {
        "schemaVersion": 1,
        "repairVersion": REPAIR_VERSION,
        "status": final_status,
        "initialFindings": [summarize_finding(item) for item in initial_findings or []],
        "initialRequiredFindings": len(initial_findings or []),
        "roundsExecuted": len(rounds),
        "rounds": rounds,
        "finalRemainingFindings": [summarize_finding(item) for item in current_findings],
        "finalRequiredFindings": len(current_findings),
        "repairBudgetExhausted": bool(repair_budget_exhausted),
        "finalCustomerSourceHash": tree_hash(customer_workspace),
        "durationSeconds": round(time.time() - started, 3),
        "frameworkChangesByRepairAgent": 0,
        "acceptanceTruthChangesByRepairAgent": 0,
    }
    write_json(output_dir / "bounded-repair-result.json", final_result)
    write_human_report(output_dir / "bounded-repair-report.md", final_result)
    return final_result


def write_human_report(path, result):
    lines = [
        "# Bounded Repair",
        "",
        "Final Status = %s" % result["status"],
        "Initial Failures = %s" % result["initialRequiredFindings"],
        "Repair Rounds = %s" % result["roundsExecuted"],
        "Remaining Findings = %s" % result["finalRequiredFindings"],
        "Budget Exhausted = %s" % result["repairBudgetExhausted"],
        "Duration = %s" % result["durationSeconds"],
        "",
    ]
    for round_result in result["rounds"]:
        lines.append("- Round %s changed %s files; remaining findings %s" % (round_result["round"], len(round_result["sourceFilesChanged"]), round_result["findingsRemaining"]))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--customer-workspace", required=True)
    parser.add_argument("--initial-findings", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--protected-path", action="append", default=[])
    parser.add_argument("--framework-root")
    parser.add_argument("--revalidation-context", help="Frozen real acceptance paths and technical runtime configuration")
    parser.add_argument("--max-rounds", type=int, default=MAX_REPAIR_ROUNDS)
    parser.add_argument("--timeout-seconds", type=int, default=600)
    args = parser.parse_args(argv)
    findings = load_findings(args.initial_findings)
    result = run_bounded_repair(
        args.customer_workspace,
        findings,
        args.output,
        args.protected_path,
        provider=CodexRepairProvider(framework_root=args.framework_root),
        framework_root=args.framework_root,
        max_rounds=args.max_rounds,
        timeout_seconds=args.timeout_seconds,
        revalidation_context=args.revalidation_context,
        initial_validation_result=read_json(args.initial_findings) if isinstance(read_json(args.initial_findings), dict) else None,
    )
    print("BOUNDED_REPAIR = %s" % result["status"])
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
