"""Immutable completion receipts and read-only dependency-aware resume planning.

This journal never schedules providers and never promotes partial files to truth.
Callers supply authoritative current dependencies, not identities read from the
artifact being checked. Each attempt writes to a fresh directory.
"""

import json
from pathlib import Path

from artifact_contract import ContractError, write_native_summary
from freeze import data_hash, file_hash
from generation.provider.boundary import tree_hash

VERSION = "persisted-completion-v1"
STATES = {"REUSABLE", "STALE", "INCOMPATIBLE", "INCOMPLETE", "UNKNOWN"}


def identity(paths):
    result = {}
    for item in paths:
        path = Path(item).absolute()
        if path.is_symlink():
            raise ContractError("Provenance witness must not be a symlink: " + str(path))
        result[str(path)] = (tree_hash(path) if path.is_dir() else file_hash(path)
                             if path.is_file() else "MISSING")
    return result


def file_witnesses(value):
    """Hash existing explicit file references, never infer completion from names."""
    paths = set()
    reference_fields = {"path", "paths", "plan", "coverageMatrix", "freezeManifest", "backendAdapter",
                        "browserAdapter", "stateIsolation", "visualAdapter", "diversityAdapter", "visualRules"}
    def visit(item, field="", reference_map=False):
        reference = field in reference_fields or field.endswith(("Path", "Paths", "Ref", "Refs"))
        if isinstance(item, dict):
            mapping = field == "paths" or field.endswith("Refs")
            for key, child in item.items():
                visit(child, key, mapping)
        elif isinstance(item, list):
            for child in item:
                visit(child, field, reference_map)
        elif (reference or reference_map) and isinstance(item, str) and len(item) < 4096 and item.startswith("/") and "\n" not in item:
            path = Path(item)
            if not path.is_file():
                path = Path(item.split("#", 1)[0])
            if path.is_file():
                paths.add(path)
    visit(value)
    return identity(sorted(paths))


def verdict(state, reason, **extra):
    return dict(classification=state, reason=reason, **extra)


class CompletionJournal:
    def __init__(self, directory, lineage):
        self.directory = Path(directory).resolve()
        if not isinstance(lineage, str) or not lineage:
            raise ContractError("Persisted provenance requires a lineage identity")
        self.lineage = lineage

    def folder(self, operation):
        if not isinstance(operation, str) or not operation or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_." for c in operation) or operation in {".", ".."}:
            raise ContractError("Unsafe operation identity")
        return self.directory / operation

    def begin(self, operation, dependencies, contracts):
        folder = self.folder(operation)
        folder.mkdir(parents=True, exist_ok=False)
        write_native_summary(folder / "intent.json", dict(version=VERSION, lineage=self.lineage,
            operation=operation, dependencies=dependencies, contracts=contracts))

    def commit(self, operation, outputs, *, witnesses=None):
        folder = self.folder(operation)
        intent = json.loads((folder / "intent.json").read_text())
        if intent.get("lineage") != self.lineage or intent.get("operation") != operation:
            raise ContractError("Completion intent identity differs")
        witnesses = dict(witnesses or {})
        if identity(witnesses) != witnesses or "MISSING" in witnesses.values():
            raise ContractError("Completion witnesses are missing or changed")
        write_native_summary(folder / "outputs.json", outputs)
        # The final atomic receipt is the only completion boundary. Output alone
        # remains incomplete if a process dies between these two publications.
        write_native_summary(folder / "commit.json", dict(intent, status="COMMITTED",
            intentHash=file_hash(folder / "intent.json"), outputHash=file_hash(folder / "outputs.json"),
            witnesses=witnesses))

    def inspect(self, operation, dependencies, contracts, *, validate=None):
        folder = self.folder(operation)
        if not folder.exists():
            return verdict("UNKNOWN", "No persisted completion provenance")
        if not (folder / "commit.json").is_file():
            return verdict("INCOMPLETE", "No authoritative completion receipt")
        try:
            receipt = json.loads((folder / "commit.json").read_text())
            if receipt.get("version") != VERSION:
                return verdict("INCOMPATIBLE", "Unsupported completion schema")
            if receipt.get("lineage") != self.lineage or receipt.get("operation") != operation:
                return verdict("INCOMPATIBLE", "Lineage/operation identity differs")
            if receipt.get("status") != "COMMITTED":
                return verdict("INCOMPLETE", "Producer did not commit")
            if receipt.get("intentHash") != file_hash(folder / "intent.json") or receipt.get("outputHash") != file_hash(folder / "outputs.json"):
                return verdict("STALE", "Committed payload or intent changed")
            intent = json.loads((folder / "intent.json").read_text())
            if any(receipt.get(k) != intent.get(k) for k in ("version", "lineage", "operation", "dependencies", "contracts")):
                return verdict("INCOMPATIBLE", "Commit contradicts intent")
            if receipt.get("contracts") != contracts:
                return verdict("INCOMPATIBLE", "Relevant contract identity changed")
            if receipt.get("dependencies") != dependencies:
                return verdict("STALE", "Authoritative dependency identity changed")
            if not isinstance(receipt.get("witnesses"), dict):
                return verdict("UNKNOWN", "Missing persisted witness inventory")
            if identity(receipt["witnesses"]) != receipt["witnesses"]:
                return verdict("STALE", "Committed file/source evidence changed or is missing")
            outputs = json.loads((folder / "outputs.json").read_text())
            if validate:
                validate(outputs)
            return verdict("REUSABLE", "Committed identities, contracts and witnesses match", outputs=outputs,
                           receiptHash=file_hash(folder / "commit.json"))
        except (OSError, ValueError, TypeError, KeyError, AttributeError, ContractError) as exc:
            return verdict("UNKNOWN", "Cannot prove completion: " + str(exc))

    def require(self, operation, dependencies, contracts, *, validate=None):
        result = self.inspect(operation, dependencies, contracts, validate=validate)
        if result["classification"] != "REUSABLE":
            raise ContractError(result["classification"] + ": " + result["reason"])
        return result["outputs"]


def legacy_binding_compatibility(manifest, module, plan, workspace, runtime, *, completion, manifest_path=None):
    """Reconstruct old fixed-host provenance without rewriting/stamping old files.

    The native freeze receipt must bind the module, plan and host validation.
    Command-only adapters have no equivalent proof and remain UNKNOWN.
    """
    from artifact_compatibility import binding_dependencies
    if not isinstance(completion, dict) or completion.get("status") != "PASS":
        return verdict("UNKNOWN", "No native freeze completion evidence")
    from adapter_runtime import MODEL
    if (manifest.get("schemaVersion") != 1 or manifest.get("runtime") != MODEL or completion.get("runtime") != MODEL
            or Path(module).is_symlink() or manifest.get("bindingModule") != Path(module).name
            or manifest.get("bindingSha256") != file_hash(module)):
        return verdict("UNKNOWN", "Native manifest schema/runtime/module identity is unproven")
    current = binding_dependencies(plan, workspace, runtime)
    recorded = manifest.get("dependencyContract")
    if not recorded:
        return verdict("UNKNOWN", "Legacy adapter lacks provable proof-contract identity")
    if recorded != current:
        return verdict("INCOMPATIBLE", "Native binding dependency contract differs")
    host = manifest.get("hostValidation") or {}
    expected = {"bindingSha256": file_hash(module), "acceptancePlanHash": data_hash(plan)}
    if any(host.get(k) != v or completion.get(k) != v for k, v in expected.items()):
        return verdict("UNKNOWN", "Native module/plan completion identity is unproven")
    if (not manifest_path or json.loads(Path(manifest_path).read_text()) != manifest
            or completion.get("manifests", {}).get(Path(manifest_path).name) != file_hash(manifest_path)
            or completion.get("dependencyContract") != current):
        return verdict("UNKNOWN", "Native receipt does not commit this manifest and its host validation")
    return verdict("REUSABLE", "Equivalent immutable native freeze provenance reconstructed")


def plan_resume(graph, classifications):
    """Use the declared DAG. No execution, implicit migration or provider calls."""
    producers = {a: c for c in graph.capabilities for a in c.produces}
    ordered = []
    seen = set()
    def visit(key):
        if key in seen:
            return
        seen.add(key)
        cap = producers.get(key)
        if cap:
            for dep in cap.requires + cap.observes:
                visit(dep)
        ordered.append(key)
    for artifact in graph.artifacts:
        visit(artifact.id)
    rows = {key: dict(classifications.get(key, verdict("UNKNOWN", "No proven persisted artifact"))) for key in ordered}
    actions = []
    for key in ordered:
        cap = producers.get(key)
        if cap and rows[key]["classification"] == "REUSABLE":
            invalid = [d for d in cap.requires + cap.observes if rows[d]["classification"] != "REUSABLE"]
            # Source is a committed output, not a request to regenerate it when
            # downstream engineering/proof contracts evolve.
            if invalid:
                rows[key] = verdict("STALE", "Invalid upstream provenance: " + ", ".join(invalid))
        if cap and rows[key]["classification"] != "REUSABLE":
            action = cap.id
            if action == "WholeAppGenerator" and rows.get("CUSTOMER_SOURCE", {}).get("classification") == "REUSABLE":
                action = "IndependentEngineeringVerification"
            if action not in actions:
                actions.append(action)
    provider = any(a in {"AcceptanceCompiler", "WholeAppGenerator", "BindingAuthor", "EarlyCustomerRepair", "BoundedCustomerRepair"} for a in actions)
    required_provider = any(a in {"AcceptanceCompiler", "WholeAppGenerator", "BindingAuthor"} for a in actions)
    return dict(artifacts=rows, reusable=[k for k in ordered if rows[k]["classification"] == "REUSABLE"],
        invalid=[k for k in ordered if rows[k]["classification"] != "REUSABLE"], requiredStages=actions,
        earliestRequiredStage=actions[0] if actions else None, providerMayBeRequired=provider,
        providerRequirement="REQUIRED" if required_provider else "CONDITIONAL" if provider else "NONE",
        customerGenerationRequired="WholeAppGenerator" in actions,
        repairAuthorityProven=rows.get("REPAIR_CONTEXT", {}).get("customerRepairable") is True and all(rows.get(k, {}).get("classification") == "REUSABLE"
                                 for k in ("ENGINEERED_SOURCE", "REPAIR_CONTEXT", "ACCEPTANCE_RESULT", "FROZEN_BINDINGS")),
        executionPolicy="READ_ONLY_PLAN; native guards and current CUSTOMER causality still required",
        freshOwnedRuntimeRequired=any(a in actions for a in ("HostBindingFreezer", "RealAcceptance", "IndependentEngineeringVerification", "PortableDelivery")))
