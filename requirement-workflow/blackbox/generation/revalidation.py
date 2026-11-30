"""Independent Stage 2 verification, reused by the single Stage 6 repair loop."""

import copy
import json
import shutil
import tempfile
from pathlib import Path

from acceptance_revalidation import RevalidationError, fingerprints, write_json
from generation.provider import boundary
from generation import demo_assets
from findings import make_finding, is_repairable
from acceptance_hooks import check_generation_hooks


def verify_engineering(workspace, run_id, timeout, hook_contract=None, asset_finalization=None, generation_contract=None):
    structural = boundary.structural_preflight(workspace, generation_contract, boundary.run_command)
    if structural["status"] not in {"PASS", "NOT_PRESENT"}:
        return dict({key: boundary.skipped_check(["generationContractPreflight"]) for key in
            ("demoAssets", "acceptanceHooks", "backendBuild", "frontendBuild", "customerTests", "runtimeStartup")},
            generationContractPreflight=structural)
    offline = boundary.engineering_check(lambda: boundary.check_assets(workspace, acquire=False))
    assets = offline
    if asset_finalization:
        prepared = asset_finalization["result"]
        # Offline absence cannot erase an observed acquisition/integrity failure.
        # Successful finalization still requires fresh validation of local bytes.
        if prepared.get("status") not in {"PASS", "NOT_PRESENT", "DEGRADED"}:
            assets = dict(prepared, offlineValidation=offline)
        assets = dict(assets, finalizationEvidence=asset_finalization)
    checks = {"generationContractPreflight": structural, "demoAssets": assets, "acceptanceHooks": check_generation_hooks(workspace, hook_contract)}
    blocked = set(assets.get("blockedChecks", []))
    unsafe = assets.get("executionSafe") is False
    for key, action in [
        ("backendBuild", lambda: boundary.verify_backend_build(workspace)),
        ("frontendBuild", lambda: boundary.verify_frontend_build(workspace, assets=assets, **({"generation_contract": generation_contract} if generation_contract is not None else {}))),
    ]:
        checks[key] = boundary.skipped_check(["demoAssets"]) if unsafe or key in blocked else boundary.engineering_check(action)
    deps = {key: ["demoAssets"] for key in ("backendTests", "frontendTests") if unsafe or key in blocked}
    if checks["backendBuild"]["status"] not in {"PASS", "NOT_PRESENT"}:
        deps["backendTests"] = ["backendBuild"]
    checks["customerTests"] = boundary.engineering_check(lambda: boundary.run_customer_tests(workspace, blocked_checks=deps))
    prerequisites = [key for key in ("backendBuild", "frontendBuild") if checks[key]["status"] not in {"PASS", "NOT_PRESENT"}]
    checks["runtimeStartup"] = boundary.skipped_check(prerequisites) if unsafe or prerequisites else boundary.engineering_check(
        lambda: boundary.verify_runtime_startup(workspace, run_id, timeout, assets=assets))
    return checks


class Stage2Revalidator:
    """No acceptance bindings are required until engineering passes."""

    def __init__(self, context, framework_root):
        if not isinstance(context, dict) or not context.get("stage2") or not framework_root:
            raise RevalidationError("Early repair requires frozen stage2 context and framework root")
        self.config = context["stage2"]
        self.framework_root = Path(framework_root).resolve()
        self.protected_paths = [Path(p).resolve() for p in self.config.get("protectedPaths", [])]
        if not self.protected_paths or any(not p.is_file() for p in self.protected_paths):
            raise RevalidationError("Early repair requires existing frozen generation/acceptance inputs")
        self.prompt_hash = self.config["compiledGenerationPromptHash"]
        self.timeout = self.config.get("timeoutSeconds", 180)
        if type(self.timeout) is not int or not 1 <= self.timeout <= 1800:
            raise RevalidationError("Invalid Stage 2 verification timeout")
        self.protected = fingerprints(self.protected_paths)
        self.asset_finalization = None

    def prepare_source(self, customer_workspace, round_dir):
        """Finalize declared public assets before the repaired source is frozen."""
        self.asset_finalization = None
        customer = Path(customer_workspace).resolve()
        boundary.assert_no_workspace_symlink_escape(customer, customer.parent)
        before = boundary.snapshot_files(boundary.list_source_files(customer))
        structural = boundary.structural_preflight(customer, self.config.get("generationContract"), boundary.run_command)
        if structural["status"] not in {"PASS", "NOT_PRESENT"}:
            return boundary.skipped_check(["generationContractPreflight"])
        try:
            manifest = demo_assets.read_manifest(customer)
        except (demo_assets.AssetError, ValueError, TypeError, KeyError, OSError):
            manifest = None
        from generation.presentation_fallback import MANIFEST as FALLBACK_MANIFEST
        allowed = {str(customer / demo_assets.MANIFEST), str(customer / demo_assets.ACQUISITION_PLAN), str(customer / FALLBACK_MANIFEST)}
        allowed.update(str(customer / item["localPath"]) for item in (manifest or {}).get("assets", []))
        result = boundary.engineering_check(lambda: boundary.check_assets(customer, acquire=True))
        after = boundary.snapshot_files(boundary.list_source_files(customer))
        changed = {name for name in set(before) | set(after) if before.get(name) != after.get(name)}
        if changed - allowed:
            raise RevalidationError("Asset finalization changed undeclared source files")
        if fingerprints(self.protected_paths) != self.protected:
            raise RevalidationError("Frozen Stage 2 inputs changed during asset finalization")
        boundary.assert_no_workspace_symlink_escape(customer, customer.parent)
        receipt = Path(round_dir).resolve() / "host-asset-finalization.json"
        write_json(receipt, result)
        self.asset_finalization = dict(customerWorkspace=str(customer), roundDirectory=str(Path(round_dir).resolve()),
            sourceHash=boundary.tree_hash(customer), receiptRef=str(receipt), receiptHash=boundary.file_hash(receipt),
            result=copy.deepcopy(result))
        return result

    def __call__(self, customer_workspace, round_dir):
        customer = Path(customer_workspace).resolve()
        output = Path(round_dir).resolve() / "stage2-revalidation"
        output.mkdir(parents=True, exist_ok=False)
        receipt = output / "stage2-revalidation-result.json"
        before = boundary.tree_hash(customer)
        framework = boundary.tree_hash(self.framework_root)
        result = {"revalidatorType": "REAL_STAGE2_REVALIDATION", "sourceHash": before,
                  "generationContract": self.config.get("generationContract"),
                  "sourceHashVerified": False, "status": "BLOCKED", "findings": [],
                  "businessAcceptanceExecuted": False, "stage2": {"status": "BLOCKED"}}
        try:
            if fingerprints(self.protected_paths) != self.protected:
                raise RevalidationError("Frozen Stage 2 inputs changed")
            prepared = self.asset_finalization
            if prepared and (prepared["customerWorkspace"] != str(customer)
                    or prepared["roundDirectory"] != str(Path(round_dir).resolve())
                    or prepared["sourceHash"] != before
                    or not Path(prepared["receiptRef"]).is_file()
                    or boundary.file_hash(prepared["receiptRef"]) != prepared["receiptHash"]):
                raise RevalidationError("Asset finalization identity changed before revalidation")
            boundary.assert_no_workspace_symlink_escape(customer, customer.parent)
            boundary.load_generation_result(customer / "generation-result.json", customer, self.prompt_hash)
            with tempfile.TemporaryDirectory(prefix=".stage2-validation-", dir=customer.parent) as temp:
                snapshot = Path(temp) / "customer"
                shutil.copytree(customer, snapshot, ignore=shutil.ignore_patterns(*boundary.SOURCE_EXCLUDED_PARTS))
                if boundary.tree_hash(snapshot) != before:
                    raise RevalidationError("Stage 2 validation snapshot identity mismatch")
                inputs = boundary.snapshot_files(boundary.list_source_files(snapshot))
                checks = verify_engineering(snapshot, customer.parent.name, self.timeout,
                    self.config.get("acceptanceHooks"), asset_finalization=prepared,
                    **({"generation_contract": self.config["generationContract"]} if self.config.get("generationContract") is not None else {}))
                boundary.verify_snapshot(inputs, "Stage 2 validation source")
            result["stage2"] = dict(checks, status="BLOCKED")
            result["findings"] = boundary.stage2_findings(checks, receipt)
            outcome = boundary.engineering_status(checks)
            passed = outcome == "PASS_TO_BLACK_BOX_VALIDATION"
            if not passed and not result["findings"]:
                raise RevalidationError("Required Stage 2 checks did not complete")
            result["stage2"]["status"] = "PASS" if passed else ("FAIL" if any(is_repairable(f) for f in result["findings"]) else "BLOCKED")
            result["engineeringStatus"] = outcome
            result["status"] = "PASS" if passed else "FAIL"
            result["continuation"] = "FREEZE_BINDINGS_AND_RUN_STAGE3_4_5" if outcome != "FAIL" else "STAGE6_OWNER_ROUTING"
        except Exception as exc:
            owner = "ENVIRONMENT" if isinstance(exc, OSError) else "FRAMEWORK"
            result["findings"].append(make_finding("stage2:verification-contract", "REVALIDATION", owner,
                "Valid frozen Stage 2 verification contract", str(exc), evidence_refs=[str(receipt)]))
        finally:
            result["sourceHashVerified"] = boundary.tree_hash(customer) == before
            if not result["sourceHashVerified"] or boundary.tree_hash(self.framework_root) != framework or fingerprints(self.protected_paths) != self.protected:
                result["findings"].append(make_finding("stage2:immutability", "REVALIDATION", "FRAMEWORK",
                    "Protected inputs remain unchanged", "Source or frozen inputs changed", evidence_refs=[str(receipt)]))
            if any(not is_repairable(f) for f in result["findings"]):
                result["status"] = "BLOCKED"
            write_json(receipt, result)
        return result


def continue_stage2(result, output_dir, context, framework_root, customer_root=boundary.CUSTOMER_ROOT, provider=None):
    """Production handoff; never regenerate source or bypass a failed prerequisite."""
    from repair.bounded_repair import run_bounded_repair
    output = Path(output_dir)
    if result.get("status") in {"PASS_TO_BLACK_BOX_VALIDATION", "COMPLETED_WITH_FINDINGS"}:
        return {"status": "PASS", "continuation": "FREEZE_BINDINGS_AND_RUN_STAGE3_4_5", "roundsExecuted": 0,
                "degraded": result.get("status") == "COMPLETED_WITH_FINDINGS"}
    if result.get("invocation", {}).get("status") != "PASS" or result.get("structuredGenerationResultError"):
        return {"status": "BLOCKED", "failureOwner": "PROVIDER", "reason": "Generation invocation/artifact contract failed", "roundsExecuted": 0}
    if not result.get("findings"):
        return {"status": "BLOCKED", "failureOwner": "FRAMEWORK", "reason": "Stage 2 failure lacks canonical findings", "roundsExecuted": 0}
    return run_bounded_repair(result["customerWorkspace"], result["findings"], output,
        customer_root=customer_root, framework_root=framework_root, provider=provider,
        revalidation_context=context, initial_validation_result={
            "sourceHash": result.get("customerSourceHash"), "sourceHashVerified": bool(result.get("customerSourceHash")),
            "findings": result["findings"]})
