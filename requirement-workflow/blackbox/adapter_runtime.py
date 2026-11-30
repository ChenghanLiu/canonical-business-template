"""Host boundary for frozen customer bindings, shared by initial and repair runs."""

import json
import hashlib
import os
import selectors
import subprocess
import time
import uuid
from pathlib import Path
from urllib.parse import urlparse

from acceptance_runtime import RuntimeFailure
from freeze import data_hash, file_hash
from acceptance_hooks import assign_hooks, validate_declarations
from artifact_compatibility import binding_dependencies, require_compatible
from artifact_contract import ContractError

MODEL = "deterministic-bindings-v1"
RUNNER = Path(__file__).with_name("adapter_runner.cjs")


def is_binding(manifest):
    return manifest.get("runtime") == MODEL


def binding_errors(manifest):
    errors = []
    if manifest.get("command"):
        errors.append("Binding manifests cannot own execution commands.")
    name = manifest.get("bindingModule")
    if not isinstance(name, str) or Path(name).name != name or not name.endswith(".cjs"):
        errors.append("bindingModule must be one local .cjs module.")
    digest = manifest.get("bindingSha256", "")
    if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        errors.append("A frozen bindingSha256 is required.")
    return errors


class ExecutionContext:
    def __init__(self, workspace, identity, urls, runtime=None):
        self.workspace = Path(workspace)
        self.identity = identity
        self.urls = dict(urls)
        self.runtime = runtime
        if runtime is not None and not getattr(runtime, "evidence_scope_id", None):
            runtime.evidence_scope_id = uuid.uuid4().hex
        state = getattr(runtime, "_binding_evidence_state", None) if runtime else None
        self._evidence_state = state if state is not None else {"scope": self.evidence_scope_id, "receipts": {}, "started": False}
        if runtime is not None:
            runtime._binding_evidence_state = self._evidence_state
        self.evidence_receipts = self._evidence_state["receipts"]
        self.binding_identity = None
        self.receipt_identity = None
        self._case_ids = set()
        self._case_failure = None
        self.frontend_urls = set()

    @property
    def evidence_scope_id(self):
        return self.runtime.evidence_scope_id if self.runtime else self.identity

    @property
    def acceptance_started(self):
        return self._evidence_state["started"]

    @acceptance_started.setter
    def acceptance_started(self, value):
        self._evidence_state["started"] = value

    @classmethod
    def from_runtime(cls, runtime):
        return cls(runtime.workspace, runtime.identity, runtime.urls, runtime)

    @classmethod
    def from_env(cls, env):
        env = env or {}
        return cls(env.get("CUSTOMER_WORKSPACE", ""), env.get("RUNTIME_IDENTITY", ""),
                   {"backend": env.get("BACKEND_BASE_URL"), "frontend": env.get("FRONTEND_BASE_URL")})

    def values(self):
        if not self.workspace.is_absolute() or not self.workspace.is_dir() or not self.identity:
            raise RuntimeFailure("Missing authoritative validation workspace/runtime identity.", "FRAMEWORK")
        if self.runtime:
            if self.workspace.resolve() != self.runtime.workspace.resolve() or self.identity != self.runtime.identity:
                raise RuntimeFailure("Validation context disagrees with owned runtime.", "FRAMEWORK")
            self.urls = dict(self.runtime.urls)
            state = self.runtime._binding_evidence_state
            if self._evidence_state is not state:
                self._evidence_state = state
                self.evidence_receipts = state["receipts"]
        for layer in ("backend", "frontend"):
            parsed = urlparse(self.urls.get(layer) or "")
            if parsed.scheme not in {"http", "https"} or parsed.hostname not in {"127.0.0.1", "localhost", "::1"} or parsed.username or parsed.query or parsed.fragment:
                raise RuntimeFailure("Invalid authoritative %s URL." % layer, "FRAMEWORK")
        self.frontend_urls.add(self.urls["frontend"])
        return {"workspace": str(self.workspace.resolve()), "identity": self.identity, "urls": dict(self.urls), "evidenceScopeId": self.evidence_scope_id,
                "evidenceReceipts": {name: {"status": value.get("status"), "runtimeIdentity": value.get("runtimeIdentity")} for name, value in self.evidence_receipts.items()}, "acceptanceStarted": self.acceptance_started,
                "ownedRuntime": self.runtime is not None}

    def evidence(self, request):
        self.values()
        return dict(self._produce_evidence(request), evidenceScopeId=self.evidence_scope_id)

    def _produce_evidence(self, request):
        producer = request.get("producer")
        if producer == "DOCUMENT":
            relative = request.get("path")
            if not isinstance(relative, str) or not relative or Path(relative).is_absolute() or any(part in {"..", "."} or part.startswith(".") for part in Path(relative).parts):
                raise RuntimeFailure("Document binding must be a customer-local relative path.", "ACCEPTANCE_ADAPTER")
            path = self.workspace / relative
            if any(p.is_symlink() for p in [path, *path.parents] if p != self.workspace and self.workspace in p.parents) or self.workspace.resolve() not in path.resolve().parents:
                raise RuntimeFailure("Document binding escapes the customer snapshot.", "ACCEPTANCE_ADAPTER")
            if path.suffix.lower() not in {".md", ".txt", ".rst"}:
                raise RuntimeFailure("Evidence document binding is not a supported documentation file.", "ACCEPTANCE_ADAPTER")
            if not path.is_file():
                return {"available": False, "reason": "Declared document is absent: " + relative}
            if path.stat().st_size > 2 * 1024 * 1024:
                raise RuntimeFailure("Evidence document exceeds the bounded read limit.", "ACCEPTANCE_ADAPTER")
            with path.open("rb") as handle:
                data = handle.read(2 * 1024 * 1024 + 1)
            if len(data) > 2 * 1024 * 1024:
                raise RuntimeFailure("Evidence document grew beyond the bounded read limit.", "ACCEPTANCE_ADAPTER")
            digest = hashlib.sha256(data).hexdigest()
            if request.get("sha256") and request["sha256"] != digest:
                raise RuntimeFailure("Document binding hash disagrees with customer source.", "ACCEPTANCE_ADAPTER")
            return {"available": True, "value": data.decode("utf-8"), "provenance": {"path": relative, "sha256": digest, "runtimeIdentity": self.identity}}
        if producer == "ASSETS":
            from generation.demo_assets import verify_served_assets
            receipt = verify_served_assets(self.workspace, self.urls["frontend"])
            if receipt.get("status") == "DEGRADED":
                return {"available": False, "reason": receipt["reason"], "failureOwner": receipt["failureOwner"],
                        "evidence": receipt}
            return {"available": True, "value": receipt, "provenance": {"runtimeIdentity": self.identity, "frontendUrl": self.urls["frontend"], "validator": "verify_served_assets"}}
        if producer == "LIFECYCLE":
            receipt = self.evidence_receipts.get(request.get("operation"))
            if receipt is None:
                return {"available": False, "reason": "No completed owned lifecycle producer: " + str(request.get("operation"))}
            if receipt.get("bindingIdentity") != self.binding_identity:
                return {"available": False, "reason": "Lifecycle receipt belongs to another frozen binding/acceptance identity."}
            if receipt.get("caseReceipt") and receipt["caseReceipt"].get("identity") != self.receipt_identity:
                return {"available": False, "reason": "Lifecycle receipt belongs to another source identity."}
            if receipt.get("evidenceScopeId") != self.evidence_scope_id or receipt.get("runtimeIdentity") != self.identity:
                return {"available": False, "reason": "Lifecycle receipt belongs to a stale runtime instance."}
            return {"available": True, "value": receipt, "provenance": {"runtimeIdentity": self.identity, "operation": request["operation"], "receiptHash": data_hash(receipt)}}
        raise RuntimeFailure("Unknown host evidence producer.", "ACCEPTANCE_ADAPTER")

    def control(self, request):
        if request.get("operation") == "caseBoundary":
            return self.case_boundary(request.get("caseId"))
        self.values()
        if request.get("operation") == "caseTouched":
            if not isinstance(request.get("acceptance"), bool):
                raise RuntimeFailure("Runtime access requires an explicit host observation mode.", "FRAMEWORK")
            self._evidence_state["caseStarted"] = True
            if request["acceptance"]:
                self.acceptance_started = True
            return {"context": self.values(), "receipt": {"status": "PASS"}}
        if request.get("operation") == "evidence":
            return {"context": self.values(), "receipt": self.evidence(request["spec"])}
        if request.get("operation") == "bootstrapEvidence":
            receipt = request.get("receipt") or {}
            if not self.runtime or self.acceptance_started or receipt.get("status") != "PASS" or not receipt.get("httpInteractions"):
                raise RuntimeFailure("Fresh bootstrap evidence requires an initial owned runtime and actual passing observations.", "FRAMEWORK")
            self.evidence_receipts["bootstrap"] = dict(receipt, runtimeIdentity=self.identity, evidenceScopeId=self.evidence_scope_id, bindingIdentity=self.binding_identity, scope="INITIAL_BOOTSTRAP_OBSERVATION")
            return {"context": self.values(), "receipt": self.evidence_receipts["bootstrap"]}
        if not self.runtime:
            raise RuntimeFailure("Lifecycle operation requires the actual owned runtime.", "FRAMEWORK")
        if request.get("operation") == "restart":
            layer = request.get("layer")
            if layer not in {"backend", "frontend"}:
                raise RuntimeFailure("Unknown restart layer.", "ACCEPTANCE_ADAPTER")
            receipt = self.runtime.restart(layer)
        elif request.get("operation") == "replaceRuntime":
            try:
                receipt = self.runtime.replace()
            finally:
                self.identity = self.runtime.identity
        elif request.get("operation") == "resetCommand":
            command = request.get("command")
            if not isinstance(command, list) or not command or any(not isinstance(x, str) for x in command):
                raise RuntimeFailure("Malformed customer reset command binding.", "ACCEPTANCE_ADAPTER")
            candidates = [self.workspace / command[0]]
            if len(command) > 1 and not command[1].startswith("-"):
                candidates.append(self.workspace / command[1])
            if not any(p.resolve().is_file() and self.workspace.resolve() in p.resolve().parents for p in candidates):
                raise RuntimeFailure("Reset must invoke a customer-local script, not generated shell/Docker orchestration.", "ACCEPTANCE_ADAPTER")
            from browser_acceptance.browser_acceptance import run_command
            env = dict(os.environ, CUSTOMER_WORKSPACE=str(self.workspace), RUNTIME_IDENTITY=self.identity,
                       BACKEND_BASE_URL=self.urls["backend"], FRONTEND_BASE_URL=self.urls["frontend"],
                       COMPOSE_FILE=str(self.runtime.compose))
            self.runtime.invalidate_evidence()
            receipt = run_command(command, self.workspace, timeout_seconds=self.runtime.timeout, env=env)
            self.runtime.evidence.setdefault("nativeResets", []).append({"command": command, "result": receipt})
            if receipt["status"] != "PASS":
                owner = "ENVIRONMENT" if receipt["status"] == "TIMEOUT" else "CUSTOMER_CODE"
                raise RuntimeFailure("Customer native reset command failed in validation workspace.", owner)
            receipt["readiness"] = self.runtime.reconcile_native_reset()
        else:
            raise RuntimeFailure("Unknown lifecycle request.", "ACCEPTANCE_ADAPTER")
        self.values()
        self.evidence_receipts[request["operation"]] = dict(receipt, runtimeIdentity=self.identity, evidenceScopeId=self.evidence_scope_id, bindingIdentity=self.binding_identity)
        return {"context": self.values(), "receipt": receipt}

    def case_boundary(self, case_id):
        """Host-owned fresh fixtures, not a customer-authored reset convention."""
        if self._case_failure:
            raise self._case_failure
        if not isinstance(case_id, str) or not case_id or case_id in self._case_ids:
            raise RuntimeFailure("Invalid or repeated host case boundary.", "FRAMEWORK")
        try:
            self.values()
            replace = bool(self._evidence_state.get("caseStarted")
                           and (self.runtime is not None or self._case_ids))
            previous = self.identity
            previous_scope = self.evidence_scope_id
            if replace:
                if not self.runtime:
                    raise RuntimeFailure("Independent case baseline requires an owned runtime replacement.", "ACCEPTANCE_ADAPTER")
                try:
                    lifecycle = self.runtime.replace()
                finally:
                    self.identity = self.runtime.identity
                self.values()
                if not isinstance(lifecycle, dict) or lifecycle.get("status") != "PASS":
                    raise RuntimeFailure("Owned case replacement did not complete successfully.", "FRAMEWORK")
                if self.identity == previous or self.evidence_scope_id == previous_scope:
                    raise RuntimeFailure("Owned case replacement did not establish a fresh runtime and evidence scope.", "FRAMEWORK")
                write_json(self.runtime.output / "case-baseline.json", lifecycle)
            self._case_ids.add(case_id)
            receipt = {"status": "PASS" if self.runtime else "CALLER_SUPPLIED",
                       "caseId": case_id, "runtimeIdentity": self.identity,
                       "evidenceScopeId": self.evidence_scope_id, "replaced": replace,
                       "previousRuntimeIdentity": previous}
            if replace:
                receipt["evidenceRef"] = str(self.runtime.output / "case-baseline.json")
            return {"context": self.values(), "receipt": receipt}
        except RuntimeFailure as exc:
            self._case_failure = exc
            raise
        except Exception as exc:
            self._case_failure = RuntimeFailure("Owned case baseline failed: " + str(exc),
                                                "ENVIRONMENT" if isinstance(exc, OSError) else "FRAMEWORK")
            raise self._case_failure from exc


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def execute_binding(manifest, directory, mode, plan, evidence_path, context, timeout=180, authoring=False):
    """One sequential host process. Lifecycle messages are handled by its owner."""
    started = time.monotonic()
    deadline = started + timeout
    evidence_path = Path(evidence_path).resolve()
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    process = None
    module = None
    owner = "BROWSER_ADAPTER" if mode in {"browser", "visual", "validate"} else "ACCEPTANCE_ADAPTER"
    try:
        errors = binding_errors(manifest)
        if errors:
            raise RuntimeFailure("; ".join(errors), owner)
        module = (Path(directory) / manifest["bindingModule"]).resolve()
        if module.parent != Path(directory).resolve() or not module.is_file() or file_hash(module) != manifest["bindingSha256"]:
            raise RuntimeFailure("Frozen binding module identity changed.", owner)
        values = context.values()
        current_plan = plan
        if mode == "reset" and not plan:
            raise RuntimeFailure("Reset requires the current frozen Acceptance Plan.", "ACCEPTANCE_BINDING")
        try:
            require_compatible(manifest.get("dependencyContract"), binding_dependencies(
                current_plan, context.workspace, getattr(context.runtime, "config", None)))
        except ContractError as exc:
            raise RuntimeFailure(str(exc), "ACCEPTANCE_BINDING") from exc
        if mode in {"browser", "visual"} and not authoring:
            validation = manifest.get("hostValidation") or {}
            if validation.get("bindingSha256") != file_hash(module) or validation.get("acceptancePlanHash") != data_hash(plan) or validation.get("status") not in {"PASS", "FAIL", "BLOCKED"}:
                raise RuntimeFailure("Frozen host binding validation is missing or stale.", owner)
            if manifest.get("acceptanceHooks") is not None and validation.get("hookDeclarationsHash") != data_hash(manifest.get("hookDeclarations")):
                raise RuntimeFailure("Frozen hook witness identity is missing or stale.", "ACCEPTANCE_BINDING")
        context._case_ids = set()
        context._case_failure = None
        plan_hash = (manifest.get("hostValidation") or {}).get("acceptancePlanHash") if mode == "reset" and not plan else None
        context.binding_identity = {"bindingSha256": manifest["bindingSha256"], "acceptancePlanHash": plan_hash or data_hash(plan)}
        from generation.provider.boundary import tree_hash
        context.receipt_identity = dict(context.binding_identity, sourceHash=tree_hash(context.workspace))
        trusted_contexts = [{"runtimeIdentity": context.identity, "scopeId": context.evidence_scope_id}]
        hooks = manifest.get("acceptanceHooks")
        if hooks is not None:
            try:
                if hooks != assign_hooks(plan):
                    raise ValueError("Frozen hook contract differs from plan")
                validate_declarations(hooks, manifest.get("hookDeclarations"))
            except ValueError as exc:
                raise RuntimeFailure(str(exc), "ACCEPTANCE_BINDING") from exc
        env = dict(os.environ, NODE_PATH=str(RUNNER.parents[2] / "frontend/node_modules"))
        with (evidence_path.parent / (mode + "-runner.stderr.log")).open("w") as stderr:
            process = subprocess.Popen(["node", str(RUNNER)], cwd=str(context.workspace), env=env,
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr, text=True, bufsize=1)
            request = {"module": str(module), "mode": mode, "plan": plan, "covered": manifest.get("coveredObligationIds", []),
                       "output": str(evidence_path.parent), "context": values, "timeout": timeout * 1000}
            request.update(hookContract=hooks, hookDeclarations=manifest.get("hookDeclarations"))
            request["receiptIdentity"] = context.receipt_identity
            process.stdin.write(json.dumps(request) + "\n")
            process.stdin.flush()
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                while True:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or not selector.select(remaining):
                        raise RuntimeFailure("Binding host execution timed out.", "ENVIRONMENT")
                    line = process.stdout.readline()
                    if not line:
                        raise RuntimeFailure("Binding host did not return execution evidence.", owner)
                    message = json.loads(line)
                    if message.get("type") == "control":
                        try:
                            reply = {"value": context.control(message)}
                        except RuntimeFailure as exc:
                            reply = {"error": str(exc), "owner": exc.owner, "context": {
                                "workspace": str(context.workspace), "identity": context.identity,
                                "evidenceScopeId": context.evidence_scope_id, "acceptanceStarted": True,
                                "ownedRuntime": False, "urls": dict(context.runtime.urls if context.runtime else context.urls)}}
                        process.stdin.write(json.dumps(reply) + "\n")
                        process.stdin.flush()
                        if message.get("operation") == "caseBoundary":
                            # Lifecycle commands have their own bound; each finite
                            # callback then receives its own execution budget.
                            deadline = time.monotonic() + timeout
                        stamp = {"runtimeIdentity": context.identity, "scopeId": context.evidence_scope_id}
                        if stamp not in trusted_contexts:
                            trusted_contexts.append(stamp)
                    elif message.get("type") == "result":
                        payload = message["value"]
                        break
                    else:
                        raise RuntimeFailure("Invalid framework host protocol.", "FRAMEWORK")
            process.wait(timeout=max(1, deadline - time.monotonic()))
        if process.returncode:
            raise RuntimeFailure("Binding host execution failed.", owner)
        if file_hash(module) != manifest["bindingSha256"]:
            raise RuntimeFailure("Frozen binding changed during execution.", owner)
        if mode == "reset" and payload.get("status") == "PASS" and context.runtime:
            context.evidence_receipts["reset"] = dict(payload, runtimeIdentity=context.identity,
                                                     evidenceScopeId=context.evidence_scope_id,
                                                     bindingIdentity=context.binding_identity, scope="RESET_AND_CLEAN_STATE_OBSERVATION")
            context._evidence_state["caseStarted"] = False
        if payload.get("status") == "BLOCKED" and not payload.get("results") and mode in {"backend", "browser"}:
            raise RuntimeFailure(payload.get("actualResult", "Binding execution blocked."), payload.get("failureOwner", owner))
        # Judge once at the host boundary. Stage consumers verify the handoff
        # seal and aggregate it; they do not reinterpret host evidence.
        if mode in {"backend", "browser"}:
            from case_receipt import judge
            from browser_diagnostics import unavailable_asset_resources
            unavailable = unavailable_asset_resources(context) if mode == "browser" else {}
            selected = {o["obligationId"]: o for o in plan["acceptanceObligations"]}
            results = []
            for item in payload.get("results", []):
                if item.get("obligationId") not in selected:
                    raise RuntimeFailure("Binding returned an unknown obligation.", owner)
                results.append(judge(item, selected[item["obligationId"]], mode, context.receipt_identity, trusted_contexts,
                                     unavailable_resources=unavailable))
            payload["results"] = results
        write_json(evidence_path, payload)
        return {"status": "PASS", "exitCode": 0, "runtime": MODEL, "evidencePath": str(evidence_path), "durationSeconds": round(time.monotonic() - started, 3)}
    except Exception as exc:
        failure_owner = exc.owner if isinstance(exc, RuntimeFailure) else "ENVIRONMENT" if isinstance(exc, (OSError, subprocess.TimeoutExpired)) else "FRAMEWORK"
        if failure_owner == "ACCEPTANCE_ADAPTER" and mode in {"browser", "visual", "validate"}:
            failure_owner = "BROWSER_ADAPTER"
        return {"status": "BLOCKED", "failureOwner": failure_owner, "actualResult": str(exc), "runtime": MODEL, "durationSeconds": round(time.monotonic() - started, 3)}
    finally:
        if process:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            process.stdin.close()
            process.stdout.close()


def validate_on_host(manifest, directory, plan, output, context, timeout=180):
    """Readiness is a host operation, never an authoring-sandbox obligation."""
    path = Path(output) / "host-binding-validation.json"
    execution = execute_binding(manifest, directory, "validate", plan, path, context, timeout, authoring=True)
    receipt = json.loads(path.read_text()) if execution["status"] == "PASS" else execution
    receipt.update(bindingSha256=manifest.get("bindingSha256"), acceptancePlanHash=data_hash(plan))
    from acceptance_findings import host_findings
    receipt["findings"] = host_findings(receipt, str(path))
    if manifest.get("acceptanceHooks") is not None:
        receipt["hookDeclarationsHash"] = data_hash(manifest.get("hookDeclarations"))
    write_json(path, receipt)
    return receipt


def binding_authoring_prompt(plan, customer_workspace):
    """Same generation identity, supplied before the binding author model runs."""
    contract = assign_hooks(plan)
    declaration = {"contractHash": data_hash(contract), "surfaces": []}
    if contract["hooks"]:
        path = Path(customer_workspace) / "acceptance-hooks.json"
        try:
            if path.is_symlink() or path.stat().st_size > 2 * 1024 * 1024:
                raise ValueError("Unsafe hook declaration")
            declaration = validate_declarations(contract, json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:
            raise RuntimeFailure("Customer hook declaration: " + str(exc), "CUSTOMER_CODE") from exc
    return ("Author only the customer bindings.cjs module against the frozen plan. "
            "Do not write a browser/session harness or synthesize selector-discovery HTML. "
            "Use the declared hook keys through ctx.hook; do not infer replacement selectors.\n\n" +
            Path(__file__).with_name("ACCEPTANCE_BINDINGS.md").read_text(encoding="utf-8") +
            "\nFROZEN INPUTS:\n" + json.dumps({"plan": plan, "acceptanceHooks": contract,
            "hookDeclarations": declaration}, ensure_ascii=False, indent=2))


def freeze_bindings(module_path, plan, output, context, timeout=180, *, authored_against=None):
    """Primary authoring handoff: one module, pure check, host check, fixed manifests.

    This freezes implementation bindings only; it never edits the Acceptance Plan.
    The caller supplies an isolated host runtime and resets it before acceptance.
    """
    from backend_acceptance.backend_acceptance import select_backend_obligations
    from browser_acceptance.browser_acceptance import select_browser_obligations
    module = Path(module_path).resolve()
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    if output == module.parent or module.parent in output.parents:
        raise RuntimeFailure("Host receipts must be outside immutable binding source.", "FRAMEWORK")
    from generation.provider.boundary import tree_hash
    source_before = tree_hash(context.workspace)
    dependencies = binding_dependencies(plan, context.workspace, getattr(context.runtime, "config", None))
    require_compatible(authored_against, dependencies)
    common = {"schemaVersion": 1, "runtime": MODEL, "bindingModule": module.name, "bindingSha256": file_hash(module),
              "dependencyContract": dependencies, "authoredSourceHash": source_before}
    contract = assign_hooks(plan)
    if contract["hooks"]:
        declaration_path = context.workspace / "acceptance-hooks.json"
        try:
            if declaration_path.is_symlink() or declaration_path.stat().st_size > 2 * 1024 * 1024:
                raise ValueError("Unsafe generation hook declaration")
            declaration = validate_declarations(contract, json.loads(declaration_path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:
            raise RuntimeFailure("Customer hook materialization contract: " + str(exc), "CUSTOMER_CODE") from exc
        common.update(acceptanceHooks=contract, hookDeclarations=declaration)
    pure_path = output / "binding-structure.json"
    execution = execute_binding(common, module.parent, "inspect", plan, pure_path, context, timeout, authoring=True)
    pure = json.loads(pure_path.read_text()) if execution["status"] == "PASS" else execution
    if pure["status"] != "PASS":
        raise RuntimeFailure(pure.get("actualResult", "Invalid binding structure."), pure.get("failureOwner", "ACCEPTANCE_ADAPTER"))
    host = validate_on_host(common, module.parent, plan, output, context, timeout)
    if tree_hash(context.workspace) != source_before:
        raise RuntimeFailure("Binding validation mutated customer source", "FRAMEWORK")
    # Freeze records identity and readiness evidence, not an all-capabilities
    # success certificate. Each case still validates its own live controls.
    common["hostValidation"] = {key: host[key] for key in ["status", "bindingSha256", "acceptancePlanHash"]}
    common["hostValidation"]["findings"] = host.get("findings", [])
    if contract["hooks"]:
        common["hostValidation"]["hookDeclarationsHash"] = host["hookDeclarationsHash"]
    manifests = {
        "api.json": dict(common, coveredObligationIds=[o["obligationId"] for o in select_backend_obligations(plan)]),
        "browser.json": dict(common, coveredObligationIds=[o["obligationId"] for o in select_browser_obligations(plan)], requiresRealBrowser=True, capturesScreenshots=True, capturesNetwork=True, capturesConsole=True),
        "visual.json": dict(common), "state.json": dict(common),
    }
    if any((module.parent / name).exists() for name in manifests):
        raise RuntimeFailure("Refusing to overwrite existing frozen adapter manifests.", "FRAMEWORK")
    if file_hash(module) != common["bindingSha256"]:
        raise RuntimeFailure("Binding changed during pre-freeze validation.", "ACCEPTANCE_ADAPTER")
    for name, manifest in manifests.items():
        write_json(module.parent / name, manifest)
    receipt = {"status": "PASS", "runtime": MODEL, "bindingSha256": common["bindingSha256"], "acceptancePlanHash": data_hash(plan),
               "dependencyContract": dependencies, "authoredSourceHash": source_before,
               "manifests": {name: file_hash(module.parent / name) for name in manifests}, "hostEvidence": str(output / "host-binding-validation.json"),
               "readinessStatus": host["status"], "readinessFindings": host.get("findings", [])}
    write_json(output / "binding-freeze.json", receipt)
    return receipt
