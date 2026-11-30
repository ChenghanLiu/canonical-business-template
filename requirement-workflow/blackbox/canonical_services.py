"""Native execution boundaries for the canonical artifact-driven runner.

Tests replace these expensive boundaries, not artifact production or scheduling.
"""

import json
from pathlib import Path
import shutil
import tempfile

from artifact_contract import ArtifactUnavailable, ContractError
from freeze import file_hash
from generation.provider import boundary


def copy_source(customer, target):
    shutil.copytree(customer, target, ignore=shutil.ignore_patterns(*boundary.SOURCE_EXCLUDED_PARTS))
    if boundary.tree_hash(target) != boundary.tree_hash(customer):
        raise ContractError("Execution snapshot differs from customer source")


class NativeServices:
    def preflight(self, destination):
        if Path(destination["customerRoot"]).resolve() != boundary.CUSTOMER_ROOT.resolve():
            raise ContractError("Native Stage 7 requires the approved customer root: " + str(boundary.CUSTOMER_ROOT))

    def compile(self, requirements, output):
        from compiler import write_outputs
        plan, matrix, freeze, plan_path, freeze_path = write_outputs(requirements, output)
        return {"plan": plan, "matrix": matrix, "freeze": freeze, "paths": {
            "plan": str(plan_path), "coverageMatrix": str(output / "requirement-coverage-matrix.json"),
            "freezeManifest": str(freeze_path)}}

    def generate(self, runner, prompt):
        return boundary.execute_stage2_generation(runner.framework, prompt["paths"]["promptPath"],
            prompt["paths"]["manifestPath"], list(runner.protected), runner.config["runId"],
            timeout_seconds=runner.config.get("generationTimeoutSeconds", 1800),
            customer_root=Path(runner.destination["customerRoot"]))

    def early_repair(self, runner, result, context):
        from generation.revalidation import continue_stage2
        return continue_stage2(result, runner.output / "early-repair", context, runner.framework,
                               customer_root=Path(runner.destination["customerRoot"]))

    def interface(self, runner, customer):
        from generation.stage2_runtime import compose_bindings, RuntimeCoordinateError
        candidates = [p for p in (customer / n for n in
            ("compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml")) if p.is_file()]
        if len(candidates) != 1:
            raise ArtifactUnavailable("CUSTOMER_INTERFACE_MANIFEST", "One source-owned Compose entry is required", "CUSTOMER_CODE")
        compose = candidates[0]
        execution = boundary.run_command(["docker", "compose", "-f", str(compose), "config", "--format", "json"], customer, 60)
        runner.write("interface/compose-inspection.json", execution)
        if execution["status"] != "PASS":
            raise ArtifactUnavailable("CUSTOMER_INTERFACE_MANIFEST", "Compose inspection failed; see execution evidence", "ENVIRONMENT")
        try:
            runtime = compose_bindings(json.loads(execution["stdout"]), customer)
        except RuntimeCoordinateError as exc:
            raise ArtifactUnavailable("CUSTOMER_INTERFACE_MANIFEST", str(exc), "FRAMEWORK") from exc
        except (ValueError, KeyError, TypeError) as exc:
            raise ArtifactUnavailable("CUSTOMER_INTERFACE_MANIFEST", str(exc), "CUSTOMER_CODE") from exc
        runtime["composeFile"] = compose.name
        # Source-backed documents/code are the route and account authority. No
        # generic route/login DSL or guessed endpoint mappings are introduced.
        evidence = [{"path": p.relative_to(customer).as_posix(), "sha256": file_hash(p)}
                    for p in boundary.list_source_files(customer)]
        docs = [item for item in evidence if Path(item["path"]).suffix.lower() in {".md", ".yaml", ".yml", ".json"}]
        return {"schemaVersion": 1, "customerWorkspace": str(customer), "sourceHash": boundary.tree_hash(customer),
            "runtime": runtime, "sourceEvidence": evidence, "interfaceAndDemoAccountEvidence": docs,
            "bindingAuthority": "Read actual customer routes, bootstrap accounts and workflows from this hashed source; do not infer business truth."}

    def author(self, runner, prompt, snapshot):
        customer = Path(snapshot["path"])
        if boundary.tree_hash(customer) != snapshot["sha256"]:
            raise ContractError("Source changed before binding authoring")
        folder = runner.output / "bindings" / "source"
        folder.mkdir(parents=True, exist_ok=False)
        provider = boundary.CodexCliProvider(customer_root=folder.parent, framework_root=runner.framework)
        invocation = provider.run(prompt["path"], folder, runner.config.get("generationTimeoutSeconds", 1800))
        runner.write("bindings/author-invocation.json", invocation)
        boundary.verify_snapshot(runner.protected, "Binding author frozen inputs")
        if boundary.tree_hash(customer) != snapshot["sha256"]:
            raise ContractError("Binding author mutated customer source")
        if invocation["status"] != "PASS":
            raise ArtifactUnavailable("AUTHORED_BINDINGS", "Binding provider execution failed", "PROVIDER")
        module = folder / "bindings.cjs"
        if not module.is_file() or module.is_symlink() or not module.stat().st_size:
            raise ArtifactUnavailable("AUTHORED_BINDINGS", "Canonical bindings.cjs was not materialized", "ACCEPTANCE_ADAPTER")
        return {"path": str(module), "sha256": file_hash(module)}

    def freeze(self, runner, inputs):
        from acceptance_runtime import OwnedAcceptanceRuntime
        from adapter_runtime import freeze_bindings, ExecutionContext
        from artifact_compatibility import binding_dependencies, require_compatible
        customer = Path(inputs["ENGINEERED_SOURCE"]["path"])
        before = boundary.tree_hash(customer)
        module = Path(inputs["AUTHORED_BINDINGS"]["path"])
        if inputs["AUTHORED_BINDINGS"].get("authoredSourceHash") != before:
            raise ContractError("Binding authoring source identity is stale")
        require_compatible(inputs["AUTHORED_BINDINGS"].get("dependencyContract"),
            binding_dependencies(inputs["ACCEPTANCE"]["plan"], customer, inputs["RUNTIME_CONFIGURATION"]))
        with tempfile.TemporaryDirectory(prefix=".canonical-binding-", dir=customer.parent) as temp:
            snapshot = Path(temp) / "customer"
            copy_source(customer, snapshot)
            runtime = OwnedAcceptanceRuntime(snapshot, runner.output / "bindings" / "runtime",
                inputs["RUNTIME_CONFIGURATION"], runner.config.get("timeoutSeconds", 600))
            try:
                runtime.start()
                receipt = freeze_bindings(module, inputs["ACCEPTANCE"]["plan"], runner.output / "bindings" / "host-freeze",
                    ExecutionContext.from_runtime(runtime), runner.config.get("timeoutSeconds", 600),
                    authored_against=inputs["AUTHORED_BINDINGS"].get("dependencyContract"))
            finally:
                cleanup = runtime.cleanup()
                runner.write("bindings/runtime-cleanup.json", cleanup)
                if cleanup.get("status") != "PASS":
                    raise ArtifactUnavailable("FROZEN_BINDINGS", "Owned runtime cleanup failed", "ENVIRONMENT")
        if boundary.tree_hash(customer) != before:
            raise ContractError("Binding freeze changed source identity")
        return {"receipt": receipt, "paths": {key: str(module.parent / name) for key, name in
            (("backendAdapter", "api.json"), ("browserAdapter", "browser.json"),
             ("visualAdapter", "visual.json"), ("stateIsolation", "state.json"))}}

    def check_context(self, runner, context):
        from acceptance_revalidation import RealAcceptanceRevalidator
        return RealAcceptanceRevalidator(context, runner.framework)

    def validate(self, runner, customer, context):
        return self.check_context(runner, context)(customer, runner.output / "initial-acceptance")

    def repair(self, runner, customer, context):
        from repair.bounded_repair import run_bounded_repair
        from findings import is_repairable
        if not context["findings"]:
            return {"status": "PASS", "rounds": [], "roundsExecuted": 0}
        repairable = [f for f in context["findings"] if is_repairable(f)]
        if not repairable:
            return {"status": "BLOCKED", "rounds": [], "roundsExecuted": 0,
                    "finalRemainingFindings": context["findings"]}
        # The native persistent ledger shares the two-round budget with early repair.
        return run_bounded_repair(customer, context["findings"], runner.output / "acceptance-repair",
            protected_paths=list(runner.protected), customer_root=Path(runner.destination["customerRoot"]),
            framework_root=runner.framework, max_rounds=2, timeout_seconds=runner.config.get("timeoutSeconds", 600),
            revalidation_context=context["revalidationContext"], initial_validation_result=context["initial"])

    def deliver(self, runner, context, snapshot):
        from delivery import portable_delivery as delivery
        customer = Path(context["customerWorkspace"])
        if boundary.tree_hash(customer) != snapshot["sourceHash"]:
            raise ContractError("Final source changed before delivery")
        from artifact_compatibility import validate_acceptance_identity
        validate_acceptance_identity(context["acceptance"])
        validated_source = context["acceptance"].get("sourceHash")
        if validated_source and validated_source != snapshot["sourceHash"]:
            raise ContractError("Final validation and delivery source identities differ")
        output = runner.output / "portable-delivery"
        restore = Path(runner.destination["customerRoot"]) / "restores"
        if snapshot["accepted"]:
            result = delivery.create_portable_delivery(customer, snapshot["functionalSourceHash"],
                dict(context["acceptance"], stage6=context["repair"]), output, restore_root=restore, run_id=runner.config["runId"],
                traceability={"canonicalRun": str(runner.output), "sourceHash": snapshot["sourceHash"]})
            result.update(deliveryProduced=bool(result.get("evidenceRefs", {}).get("archive")),
                          deliveryFullyVerified=result["status"] == "PASS")
            result.setdefault("deliveryVerdict", "VERIFIED" if result["status"] == "PASS" else "NOT_ESTABLISHED")
        else:
            result = package_with_findings(customer, output, restore, runner.config["runId"], snapshot, context)
        if boundary.tree_hash(customer) != snapshot["sourceHash"]:
            raise ContractError("Delivery changed final customer source")
        runner.write("delivery/result.json", result)
        return result


def package_with_findings(customer, output, restore_root, run_id, snapshot, context, verifier=None):
    """Package a best-known source without converting untrusted runs to UNRESOLVED."""
    from delivery import portable_delivery as delivery
    from generation.demo_assets import check_assets
    from findings import is_repairable, validate_findings
    output.mkdir(parents=True, exist_ok=False)
    result = {"status": "COMPLETED_WITH_FINDINGS", "deliveryProduced": False, "deliveryFullyVerified": False,
              "deliveryVerdict": "NOT_ESTABLISHED",
              "acceptedSourceHash": None, "sourceHash": snapshot["sourceHash"], "acceptance": context["acceptance"],
              "repair": context.get("repair")}
    try:
        acceptance = context.get("acceptance") or {}
        repair = context.get("repair") or {}
        findings = list(acceptance.get("findings") or [])
        final_findings = list(repair.get("finalRemainingFindings") or findings)
        validate_findings(findings)
        validate_findings(final_findings)
        canonical_validation = (
            acceptance.get("status") in {"FAIL", "COMPLETED_WITH_FINDINGS"}
            and acceptance.get("sourceHashVerified") is True
            and acceptance.get("acceptanceImmutabilityVerified") is True
            and all(isinstance(acceptance.get(key), dict) and acceptance[key].get("status") in {"PASS", "FAIL"}
                    for key in ("build", "runtime", "stage3", "stage4", "stage5"))
        )
        repair_exhausted = repair.get("status") == "REPAIR_BUDGET_EXHAUSTED" and repair.get("repairBudgetExhausted") is True
        customer_only = bool(final_findings) and all(is_repairable(item) for item in final_findings)
        artifact_safe = not context.get("artifactFailures")
        unresolved_eligible = bool(snapshot.get("accepted") is False and canonical_validation and repair_exhausted and customer_only and artifact_safe)
        result["unresolvedEligibility"] = {
            "eligible": unresolved_eligible,
            "canonicalValidationEstablished": canonical_validation,
            "repairBudgetExhausted": repair_exhausted,
            "customerRepairableFindingsOnly": customer_only,
            "noArtifactFailures": artifact_safe,
            "remainingFindings": final_findings,
        }
        if unresolved_eligible:
            result["unresolvedObligations"] = final_findings
        boundary.assert_no_workspace_symlink_escape(customer, customer.parent)
        if delivery.functional_source_hash(customer) != snapshot["functionalSourceHash"]:
            raise ContractError("Packaging input changed")
        hygiene = delivery.scan_hygiene(customer)
        audit = delivery.audit_customer_content(customer)
        assets = check_assets(customer, acquire=False)
        result.update(hygiene=hygiene, archiveAudit=audit, demoAssets=assets, readmeValidation=delivery.validate_readme(customer))
        if hygiene["secretScanStatus"] != "PASS" or hygiene["pathPortabilityStatus"] != "PASS" or audit["status"] != "PASS" or assets.get("executionSafe") is False:
            result.update(status="BLOCKED", failureOwner="CUSTOMER_DELIVERY", reason="Unsafe packaging inputs")
            return result
        archive = delivery.build_deterministic_zip(customer, output / (run_id + ".zip"))
        delivery.validate_archive_entries(archive)
        restore_root.mkdir(parents=True, exist_ok=True)
        restored = delivery.safe_extract(archive, restore_root / run_id)
        restored_hash = delivery.functional_source_hash(restored)
        if restored_hash != snapshot["functionalSourceHash"]:
            raise ContractError("Restored source differs from packaged source")
        result.update(deliveryProduced=True, archive=str(archive), archiveHash=delivery.sha256_file(archive),
            packagedSourceHash=restored_hash, restoredSourceHash=restored_hash, restoredWorkspace=str(restored))
        delivery.write_json(output / "delivery-manifest.json", {"schemaVersion": 1, "accepted": False,
            "deliveryVerdict": "UNRESOLVED" if unresolved_eligible else "NOT_ESTABLISHED",
            "sourceHash": restored_hash, "archiveHash": result["archiveHash"],
            "qualityStatus": "UNRESOLVED" if unresolved_eligible else "NOT_ESTABLISHED"})
        result["restoreVerification"] = (verifier or delivery.default_restore_verifier)(restored, run_id, {})
        result["restoredDemoAssets"] = check_assets(restored, acquire=False)
        result["restoreEngineeringPassed"] = delivery.verification_passed(result["restoreVerification"])
        if unresolved_eligible and result["restoreEngineeringPassed"]:
            result.update(status="UNRESOLVED", deliveryVerdict="UNRESOLVED")
    except Exception as exc:
        result.update(status="BLOCKED", failureOwner=getattr(exc, "owner", "ENVIRONMENT"), reason=str(exc))
    finally:
        delivery.write_json(output / "portable-delivery-result.json", result)
    return result
