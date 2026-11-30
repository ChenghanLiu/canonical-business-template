"""Dependency identities for fixed-host bindings and native acceptance handoffs.

These are compatibility checks, not business interpretation or a resume engine.
Source provenance and interface compatibility are deliberately separate: changing
implementation requires fresh evidence, not automatically new business bindings.
"""

from pathlib import Path

from acceptance_hooks import assign_hooks
from artifact_contract import ContractError
from freeze import data_hash, file_hash

ROOT = Path(__file__).resolve().parent
VERSION = "binding-dependencies-v1"
PROOF_FILES = ("case_receipt.py", "adapter_runner.cjs", "evidence_resolver.cjs", "browser_diagnostics.py",
               "ACCEPTANCE_BINDINGS.md", "evidence.py", "observability.py", "actor_contract.py",
               "acceptance_hooks.py", "hook_lookup.cjs", "adapter_runtime.py")


def contract_hash(names):
    return data_hash({name: file_hash(ROOT / name) for name in names})


def binding_dependencies(plan, workspace, runtime=None):
    workspace = Path(workspace)
    names = {"compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml", "acceptance-hooks.json"}
    if runtime and runtime.get("composeFile"):
        names.add(runtime["composeFile"])
    inputs = {}
    for name in sorted(names):
        path = workspace / name
        if path.is_symlink() or workspace.resolve() not in path.resolve().parents:
            raise ContractError("Unsafe binding interface dependency: " + name)
        inputs[name] = file_hash(path) if path.is_file() else None
    return {"version": VERSION, "acceptancePlanHash": data_hash(plan),
        "proofContractHash": contract_hash(PROOF_FILES),
        "actorSemanticsHash": contract_hash(("actor_contract.py",)),
        "hookSemanticsHash": contract_hash(("acceptance_hooks.py", "hook_lookup.cjs")),
        "hookContractHash": data_hash(assign_hooks(plan)), "runtimeSchemaVersion": 1,
        "runtimeCoordinates": {key: value for key, value in (runtime or {}).items()
                               if key in {"backendService", "frontendService", "backendPort", "frontendPort",
                                          "composeFile", "backendHealthPath", "frontendHealthPath"}},
        "interfaceInputs": inputs}


def require_compatible(recorded, current):
    if not isinstance(recorded, dict) or recorded.get("version") != VERSION:
        raise ContractError("STALE binding: missing or incompatible dependency contract; no implicit upgrade")
    changed = sorted(key for key in set(recorded) | set(current) if recorded.get(key) != current.get(key))
    if changed:
        raise ContractError("STALE binding dependencies: " + ", ".join(changed))


def validate_acceptance_identity(result):
    """Reject contradictory provenance even when individual stages say PASS."""
    expected_source = result.get("buildOutputSourceHash") or result.get("sourceHash")
    expected_plan = result.get("acceptancePlanHash")
    for stage in ("stage3", "stage4", "stage5"):
        value = result.get(stage) or {}
        evidence = value.get("visualQa", value)
        source = evidence.get("customerSourceHash")
        plan = evidence.get("acceptancePlanHash")
        if source and source != expected_source:
            raise ContractError("Incompatible acceptance source identity: " + stage)
        if plan and expected_plan and plan != expected_plan:
            raise ContractError("Incompatible acceptance plan identity: " + stage)
        for row in value.get("obligationResults", []):
            identity = (row.get("caseReceipt") or {}).get("identity")
            if identity and (identity.get("sourceHash") != expected_source
                    or (expected_plan and identity.get("acceptancePlanHash") != expected_plan)):
                raise ContractError("Incompatible case receipt identity: " + stage)


def repair_authority_error(initial, findings, source_hash):
    if not isinstance(initial, dict) or initial.get("sourceHash") != source_hash or initial.get("sourceHashVerified") is not True:
        return "Repair requires verified evidence for the current customer source identity."
    if initial.get("acceptanceImmutabilityVerified") is False:
        return "Repair evidence has invalid frozen acceptance identity."
    evidence = {f["findingId"]: f for f in initial.get("findings", [])}
    if any(evidence.get(f["findingId"]) != f for f in findings):
        return "Repair findings differ from the source-bound canonical evidence."
    try:
        validate_acceptance_identity(initial)
    except ContractError as exc:
        return str(exc)
    return None
