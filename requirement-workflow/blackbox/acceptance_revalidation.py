"""One real validation sequence for initial acceptance and Stage-6 revalidation."""

import json
import shutil
import tempfile
import time
from pathlib import Path

from acceptance_findings import collect_findings
from acceptance_runtime import OwnedAcceptanceRuntime, RuntimeFailure
from adapter_runtime import ExecutionContext
from backend_acceptance import backend_acceptance as api
from browser_acceptance import browser_acceptance as browser
from visual_qa import visual_qa as visual
from ui_diversity import ui_diversity as diversity
from generation.provider import boundary
from freeze import data_hash, file_hash
from findings import FINDING_CONTRACT_VERSION, REPAIRABLE_OWNERS, make_finding, validate_findings
from resume_provenance import CompletionJournal, identity
from artifact_compatibility import PROOF_FILES, contract_hash


class RevalidationError(RuntimeError):
    pass


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def fingerprints(paths):
    return {str(p): boundary.tree_hash(p) if p.is_dir() else file_hash(p) if p.is_file() else "MISSING" for p in paths}


class RealAcceptanceRevalidator:
    """Frozen paths and technical runtime coordinates; no business interpretation."""

    def __init__(self, context, framework_root, runtime_factory=None):
        if not context or not framework_root:
            raise RevalidationError("Real revalidation requires a frozen context and framework root.")
        context_path = Path(context).resolve() if isinstance(context, (str, Path)) else None
        self.config = read_json(context_path) if context_path else json.loads(json.dumps(context))
        self.framework_root = Path(framework_root).resolve()
        self.runtime_factory = runtime_factory or OwnedAcceptanceRuntime
        self.paths = {}
        keys = ["plan", "coverageMatrix", "freezeManifest", "backendAdapter", "browserAdapter", "stateIsolation", "visualAdapter", "visualRules"]
        if self.config.get("diversityRequired"):
            keys.append("diversityAdapter")
        for key in keys:
            value = self.config.get(key)
            if not isinstance(value, str):
                raise RevalidationError("Missing frozen revalidation dependency: %s" % key)
            path = Path(value)
            if not path.is_absolute() and context_path:
                path = context_path.parent / path
            path = path.resolve()
            if not path.is_file() and key in {"plan", "coverageMatrix", "freezeManifest"}:
                raise RevalidationError("Frozen dependency does not exist: %s" % path)
            self.paths[key] = path
        self.protected_paths = list(self.paths.values())
        self.protected_paths += [self.paths[key].parent for key in ["backendAdapter", "browserAdapter", "stateIsolation", "visualAdapter"]]
        if "diversityAdapter" in self.paths:
            self.protected_paths.append(self.paths["diversityAdapter"].parent)
        if context_path:
            self.protected_paths.append(context_path)
        self.protected_paths += [Path(p).resolve() for p in self.config.get("protectedPaths", [])]
        self.protected = fingerprints(self.protected_paths)
        recorded = self.config.get("persistedDependencyIdentity")
        if recorded is not None and (not recorded or identity(recorded) != recorded):
            raise RevalidationError("Persisted revalidation dependencies are stale.")
        self.lineage = data_hash({"context": str(context_path) if context_path else self.config})
        self.timeout = self.config.get("timeoutSeconds", 180)
        if not isinstance(self.timeout, int) or not 1 <= self.timeout <= 600:
            raise RevalidationError("Revalidation timeout must be between 1 and 600 seconds.")
        runtime = self.config.get("runtime", {})
        for layer in ["backend", "frontend"]:
            if not isinstance(runtime.get(layer + "Service"), str) or not isinstance(runtime.get(layer + "Port"), int):
                raise RevalidationError("Missing technical service/port binding: %s" % layer)
        plan = read_json(self.paths["plan"])
        freeze = read_json(self.paths["freezeManifest"])
        if freeze.get("status") != "PASS" or freeze.get("acceptancePlanHash") != data_hash(plan) or freeze.get("coverageMatrixHash") != data_hash(read_json(self.paths["coverageMatrix"])):
            raise RevalidationError("Acceptance freeze identity is invalid.")
        # Modality-specific readiness is evaluated at that boundary. A malformed
        # API adapter is not a prerequisite of independent browser inspection.

    def verify_protected(self):
        if fingerprints(self.protected_paths) != self.protected:
            raise RevalidationError("Frozen acceptance assets changed.")

    def __call__(self, customer_workspace, round_dir, *, resume_from=None):
        started = time.time()
        customer = Path(customer_workspace).resolve()
        stage_contracts = {"proof": contract_hash(PROOF_FILES), "execution": contract_hash((
            "acceptance_revalidation.py", "backend_acceptance/backend_acceptance.py", "acceptance_findings.py"))}
        if resume_from:
            prior = CompletionJournal(Path(resume_from) / "checkpoints", self.lineage)
            intent = read_json(prior.folder("stage3") / "intent.json")
            prior.require("stage3", {"sourceHash": boundary.tree_hash(customer),
                "acceptancePlanHash": data_hash(read_json(self.paths["plan"])), "protected": self.protected,
                "builtSourceHash": intent["dependencies"].get("builtSourceHash")}, stage_contracts)
        output = Path(round_dir).resolve() / "revalidation"
        if resume_from and Path(resume_from).resolve() in output.parents:
            raise RevalidationError("Continuation must not write inside historical validation evidence")
        output.mkdir(parents=True, exist_ok=False)
        result_path = output / "acceptance-revalidation-result.json"
        result = {"status": "BLOCKED", "revalidatorType": "REAL_ACCEPTANCE_REVALIDATION", "findingContractVersion": FINDING_CONTRACT_VERSION, "findings": [], "timings": {}}
        for key in ["build", "runtime", "stage3", "stage4", "stage5"]:
            result[key] = {"status": "BLOCKED", "reason": "Prerequisite not reached.", "executed": False}
        source_hash = boundary.tree_hash(customer)
        result["sourceHash"] = source_hash
        result["acceptancePlanHash"] = data_hash(read_json(self.paths["plan"]))
        result["proofContractHash"] = stage_contracts["proof"]
        result["protectedArtifactHashes"] = dict(self.protected)
        framework_hash = boundary.tree_hash(self.framework_root)
        journal = CompletionJournal(output / "checkpoints", self.lineage)
        old = CompletionJournal(Path(resume_from) / "checkpoints", self.lineage) if resume_from else None
        runtime = None
        phase = "dependencies"

        def failure(key, owner, message):
            if any(f["findingId"] == "revalidation:" + key for f in result["findings"]):
                return
            result["findings"].append(make_finding("revalidation:" + key, "REVALIDATION", owner, "Independent %s verification passes." % key, message, evidence_refs=[str(result_path) + "#/" + key]))
            result["failureOwner"] = owner

        def timed(key, action):
            tick = time.time()
            try:
                return action()
            finally:
                result["timings"][key + "Seconds"] = round(time.time() - tick, 3)

        def independent(key, action):
            self.verify_protected()
            if boundary.tree_hash(snapshot) != built_hash:
                raise RevalidationError("Validation source changed between acceptance capabilities.")
            try:
                return timed(key, action)
            except Exception as exc:
                owner = exc.owner if isinstance(exc, RuntimeFailure) else (
                    "BROWSER_ADAPTER" if key != "stage3" else "ACCEPTANCE_ADAPTER") if isinstance(
                        exc, (api.BackendAcceptanceError, browser.BrowserAcceptanceError, visual.VisualQaError, OSError, ValueError)) else "FRAMEWORK"
                blocked = {"status": "BLOCKED", "executionState": "FRAMEWORK_ERROR" if owner == "FRAMEWORK" else "BLOCKED_DEPENDENCY",
                           "judgmentState": "UNVERIFIED", "failureOwner": owner, "reason": str(exc), "executed": False}
                if key in {"stage3", "stage4"}:
                    module = api if key == "stage3" else browser
                    select = api.select_backend_obligations if key == "stage3" else browser.select_browser_obligations
                    _, summary, rows = module.aggregate_results(select(read_json(self.paths["plan"])), {"results": []})
                    for index, row in enumerate(rows):
                        row.update(failureOwner=owner, actualResult=str(exc), executionState=blocked["executionState"],
                            evidenceFailure={"primaryFailureId": "dependency:" + key, "classification": "PRIMARY" if index == 0 else "CASCADE"})
                    blocked.update(summary=summary, obligationResults=rows)
                    if not rows:
                        failure(key, owner, str(exc))
                else:
                    failure(key, owner, str(exc))
                return blocked

        try:
            self.verify_protected()
            for protected in self.protected_paths + [output, self.framework_root]:
                if protected == customer or customer in protected.parents:
                    raise RevalidationError("Acceptance/framework/evidence must be outside the repair writable root.")
            boundary.assert_no_workspace_symlink_escape(customer, customer.parent)
            snapshot = Path(tempfile.mkdtemp(prefix=".blackbox-validation-", dir=str(customer.parent))) / "customer"
            result["validationWorkspace"] = str(snapshot)
            shutil.copytree(str(customer), str(snapshot), ignore=shutil.ignore_patterns(*boundary.SOURCE_EXCLUDED_PARTS))
            if boundary.tree_hash(snapshot) != source_hash:
                raise RevalidationError("Validation snapshot does not match repaired source.")
            inputs = {p.relative_to(snapshot).as_posix(): file_hash(p) for p in boundary.list_source_files(snapshot)}
            phase = "build"

            def build():
                assets = boundary.check_assets(snapshot)
                checks = {"demoAssets": assets,
                          "backendBuild": boundary.verify_backend_build(snapshot, self.timeout),
                          "frontendBuild": boundary.verify_frontend_build(snapshot, assets=assets),
                          "customerTests": boundary.run_customer_tests(snapshot)}
                result["build"] = {"status": "PASS" if checks["backendBuild"]["status"] == "PASS" and boundary.frontend_verification_passed(checks["frontendBuild"]) and checks["customerTests"]["status"] in {"PASS", "NOT_PRESENT"} else "FAIL", **checks}
                result["findings"].extend(boundary.stage2_findings(checks, output / "build.json"))
                write_json(output / "build.json", checks)
                if result["build"]["status"] != "PASS" and not result["findings"]:
                    failure("build", "FRAMEWORK", "Required backend/frontend build was not verified.")

            timed("build", build)
            if result["build"]["status"] != "PASS":
                return result
            # Build tools may create outputs in this isolated copy, but cannot rewrite inputs.
            if any(not (snapshot / p).is_file() or file_hash(snapshot / p) != digest for p, digest in inputs.items()):
                raise RevalidationError("Build rewrote validation source inputs.")
            built_hash = boundary.tree_hash(snapshot)
            result["buildOutputSourceHash"] = built_hash
            phase = "runtime"
            runtime = self.runtime_factory(snapshot, output / "runtime", self.config["runtime"], self.timeout)
            result["runtime"] = timed("runtimeStartup", runtime.start)
            if result["runtime"].get("status") != "PASS":
                failure("runtime", result["runtime"].get("failureOwner", "FRAMEWORK"), "Owned runtime did not become ready.")
                return result
            env = {"BACKEND_BASE_URL": runtime.urls["backend"], "FRONTEND_BASE_URL": runtime.urls["frontend"], "RUNTIME_IDENTITY": runtime.identity, "CUSTOMER_WORKSPACE": str(snapshot)}
            runtime_context = ExecutionContext.from_runtime(runtime)
            args = [self.paths["plan"], self.paths["coverageMatrix"], self.paths["freezeManifest"], snapshot]
            stage_dependencies = {"sourceHash": source_hash, "builtSourceHash": built_hash,
                                  "acceptancePlanHash": result["acceptancePlanHash"], "protected": self.protected}
            phase = "stage3"
            if old:
                result["stage3"] = old.require("stage3", stage_dependencies, stage_contracts)
                result["stage3Reuse"] = {"receipt": str(old.folder("stage3") / "commit.json"),
                                        "policy": "Historical immutable observations; runtime/state never reused"}
                result["timings"]["stage3Seconds"] = 0
            else:
                journal.begin("stage3", stage_dependencies, stage_contracts)
                result["stage3"] = independent("stage3", lambda: api.run_backend_acceptance(*args, self.paths["backendAdapter"], output / "stage3", runtime.urls["backend"], timeout_seconds=self.timeout, runtime_env=env, runtime_context=runtime_context))
                if result["stage3"].get("status") in {"PASS", "FAIL"}:
                    self.verify_protected()
                    if boundary.tree_hash(customer) != source_hash or boundary.tree_hash(snapshot) != built_hash:
                        raise RevalidationError("Source changed before Stage 3 completion commit")
                    journal.commit("stage3", result["stage3"], witnesses=identity([output / "stage3"]))
            result["findings"].extend(collect_findings(stage3_result=result["stage3"]))
            phase = "stage4"
            env.update(BACKEND_BASE_URL=runtime.urls["backend"], FRONTEND_BASE_URL=runtime.urls["frontend"])
            result["stage4"] = independent("stage4", lambda: browser.run_browser_acceptance(*args, self.paths["browserAdapter"], output / "stage4", runtime.urls["frontend"], runtime.urls["backend"], self.paths["stateIsolation"], timeout_seconds=self.timeout, runtime_env=env, runtime_context=runtime_context))
            result["timings"]["stateResetSeconds"] = result["stage4"].get("stateIsolation", {}).get("durationSeconds", 0)
            result["timings"]["stage4Seconds"] = round(max(0, result["timings"]["stage4Seconds"] - result["timings"]["stateResetSeconds"]), 3)
            result["findings"].extend(collect_findings(stage4_result=result["stage4"]))
            phase = "stage5"
            stage5_started = time.time()

            def inspect_visual():
                nonlocal runtime, runtime_context
                if result["stage4"].get("stateIsolation", {}).get("status") != "PASS":
                    # Unsafe business reset blocks workflows on that deployment,
                    # not inspection on a new owned deployment with fresh state.
                    result["visualRuntimeCleanup"] = runtime.cleanup()
                    if result["visualRuntimeCleanup"].get("status") != "PASS":
                        raise RuntimeFailure("Cannot safely release prior owned runtime.", "ENVIRONMENT")
                    runtime = self.runtime_factory(snapshot, output / "visual-runtime", self.config["runtime"], self.timeout)
                    result["visualRuntime"] = runtime.start()
                    if result["visualRuntime"].get("status") != "PASS":
                        raise RuntimeFailure("Independent visual runtime did not become ready.", "ENVIRONMENT")
                    runtime_context = ExecutionContext.from_runtime(runtime)
                env.update(BACKEND_BASE_URL=runtime.urls["backend"], FRONTEND_BASE_URL=runtime.urls["frontend"], RUNTIME_IDENTITY=runtime.identity)
                return visual.run_visual_qa(self.paths["visualAdapter"], output / "stage5", self.paths["visualRules"], self.timeout, runtime_env=env, plan_path=self.paths["plan"], runtime_context=runtime_context)

            qa = independent("stage5", inspect_visual)
            result["stage5"] = {"status": qa["status"], "visualQa": qa}
            if qa["status"] == "PASS" and (not qa.get("pagesTested") or not qa.get("screenshotRefs") or any(not Path(p).is_file() for p in qa["screenshotRefs"])):
                raise RevalidationError("Visual QA emitted no usable browser/screenshot evidence.")
            if qa["status"] == "BLOCKED" and not qa.get("blockingFindings"):
                owner = qa.get("failureOwner") or qa.get("adapterExecution", {}).get("failureOwner") or ("ENVIRONMENT" if qa.get("adapterExecution", {}).get("status") == "TIMEOUT" else "ACCEPTANCE_ADAPTER")
                failure("stage5", owner, "Visual adapter execution was blocked.")
            if self.config.get("diversityRequired"):
                evidence_path = output / "stage5" / "diversity-evidence.json"
                manifest = read_json(self.paths["diversityAdapter"])
                execution = visual.run_command(manifest["command"], self.paths["diversityAdapter"].parent, self.timeout, env=dict(visual.os_environ(), **env, UI_DIVERSITY_EVIDENCE_PATH=str(evidence_path)))
                if execution["status"] != "PASS":
                    failure("stage5-diversity", "ACCEPTANCE_ADAPTER", "Required diversity evidence could not be collected.")
                    result["stage5"]["status"] = "BLOCKED"
                else:
                    systems = read_json(evidence_path)["systems"]
                    if len(systems) < 2:
                        raise RevalidationError("Required diversity comparison has fewer than two systems.")
                    result["stage5"]["uiDiversity"] = diversity.evaluate_diversity(systems)
                    if result["stage5"]["uiDiversity"]["status"] != "PASS":
                        result["stage5"]["status"] = "FAIL"
            result["findings"].extend(collect_findings(stage5_result=result["stage5"]))
            # A host finding is resolved only by re-executing its own frozen
            # readiness callback, never by an unrelated visual/API PASS.
            for path in [self.paths["browserAdapter"]]:
                if path.is_file():
                    manifest = read_json(path)
                    host = manifest.get("hostValidation", {}).get("findings", [])
                    if host:
                        from adapter_runtime import validate_on_host
                        current = independent("hostReadiness", lambda: validate_on_host(manifest, path.parent,
                            read_json(self.paths["plan"]), output / "host-readiness", runtime_context, self.timeout))
                        checks = {"host:" + c["obligationId"]: c for c in current.get("checks", [])}
                        result["hostFindingLifecycle"] = [{"finding": f, "state":
                            "RESOLVED" if checks.get(f["findingId"], {}).get("status") == "PASS" else
                            "OPEN" if checks.get(f["findingId"], {}).get("status") == "FAIL" else "UNVERIFIED"} for f in host]
                        existing = {f["findingId"] for f in result["findings"]}
                        result["findings"].extend(f for f in current.get("findings", []) if f["findingId"] not in existing)
                        if any(row["state"] == "UNVERIFIED" for row in result["hostFindingLifecycle"]):
                            failure("hostReadiness", "BROWSER_ADAPTER", "Prior host finding could not be re-observed on the current source.")
            result["timings"]["stage5Seconds"] = round(time.time() - stage5_started, 3)
            return result
        except RuntimeFailure as exc:
            result["runtime"] = dict(runtime.evidence if runtime else {}, status="BLOCKED" if exc.owner not in REPAIRABLE_OWNERS else "FAIL", failureOwner=exc.owner, reason=str(exc))
            failure("runtime", exc.owner, str(exc))
            return result
        except Exception as exc:
            owner = "ACCEPTANCE_ADAPTER" if isinstance(exc, (api.BackendAcceptanceError, browser.BrowserAcceptanceError, visual.VisualQaError)) else "ENVIRONMENT" if isinstance(exc, OSError) else "FRAMEWORK"
            result[phase] = {"status": "BLOCKED", "failureOwner": owner, "reason": str(exc)}
            failure(phase, owner, "%s: %s" % (type(exc).__name__, exc))
            return result
        finally:
            if runtime:
                try:
                    result["runtimeCleanup"] = runtime.cleanup()
                except Exception as exc:
                    failure("runtimeCleanup", "ENVIRONMENT", str(exc))
            try:
                self.verify_protected()
                if boundary.tree_hash(customer) != source_hash or boundary.tree_hash(self.framework_root) != framework_hash:
                    raise RevalidationError("Customer or framework source changed during validation.")
                if "built_hash" in locals() and boundary.tree_hash(snapshot) != built_hash:
                    raise RevalidationError("Validation source snapshot changed during acceptance.")
                result["sourceHashVerified"] = True
                result["acceptanceImmutabilityVerified"] = True
            except Exception as exc:
                result["sourceHashVerified"] = False
                failure("immutability", "FRAMEWORK", str(exc))
            if not result["findings"] and not all(result[k].get("status") == "PASS" for k in ["build", "runtime", "stage3", "stage4", "stage5"]):
                failure("aggregation", "FRAMEWORK", "Required validation is incomplete.")
            try:
                from artifact_compatibility import validate_acceptance_identity
                validate_acceptance_identity(result)
            except Exception as exc:
                failure("evidenceIdentity", "FRAMEWORK", str(exc))
            result["findings"] = validate_findings(result["findings"])
            owners = {item["failureOwner"] for item in result["findings"]}
            result["status"] = "BLOCKED" if owners - REPAIRABLE_OWNERS else "FAIL" if owners else "PASS"
            result["failureOwner"] = next(iter(sorted(owners - REPAIRABLE_OWNERS or owners)), None)
            result["durationSeconds"] = round(time.time() - started, 3)
            if runtime:
                write_json(output / "runtime" / "runtime-result.json", dict(result["runtime"], cleanup=result.get("runtimeCleanup")))
            for key in ["build", "runtimeStartup", "stage3", "stateReset", "stage4", "stage5"]:
                result["timings"].setdefault(key + "Seconds", 0)
            write_json(result_path, result)
