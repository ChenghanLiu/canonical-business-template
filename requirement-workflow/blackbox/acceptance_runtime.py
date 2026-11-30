"""Owned Docker lifecycle for initial acceptance and repaired-source validation."""

import json
import socket
import time
import urllib.error
import urllib.request
import uuid
from contextlib import ExitStack
from pathlib import Path

from generation.provider.boundary import run_command
from input_attribution import unavailable_input_attribution


class RuntimeFailure(RuntimeError):
    def __init__(self, message, owner="FRAMEWORK"):
        super().__init__(message)
        self.owner = owner


class OwnedAcceptanceRuntime:
    def __init__(self, workspace, output, config, timeout_seconds=180):
        self.workspace = Path(workspace).resolve()
        self.output = Path(output)
        self.deployment_root = self.output
        self.config = config
        self.timeout = timeout_seconds
        self.identity = "bb_acceptance_" + uuid.uuid4().hex[:20]
        self.compose = self.output / "owned-compose.json"
        self.evidence = {"status": "BLOCKED", "identity": self.identity, "commands": []}
        self.urls = {}
        self.created = False
        self.invalidate_evidence(initial=True)

    def invalidate_evidence(self, initial=False):
        self.evidence_scope_id = uuid.uuid4().hex
        self._binding_evidence_state = {"scope": self.evidence_scope_id, "receipts": {}, "started": not initial}

    def command(self, args, check=True):
        try:
            result = run_command(args, self.workspace, self.timeout)
        except OSError as exc:
            raise RuntimeFailure(str(exc), "ENVIRONMENT") from exc
        self.evidence["commands"].append({"command": args, "result": result})
        if check and result["status"] != "PASS":
            owner = "ENVIRONMENT" if result["status"] == "TIMEOUT" else "CUSTOMER_CODE"
            raise RuntimeFailure("Runtime command failed: %s" % args, owner)
        return result

    def args(self, *args):
        return ["docker", "compose", "-p", self.identity, "-f", str(self.compose)] + list(args)

    def daemon(self):
        result = self.command(["docker", "info", "--format", "{{.ServerVersion}}"], check=False)
        if result["status"] != "PASS":
            raise RuntimeFailure("Docker daemon unavailable.", "ENVIRONMENT")

    def prepare(self):
        self.output.mkdir(parents=True, exist_ok=True)
        self.daemon()
        source = (self.workspace / self.config.get("composeFile", "docker-compose.yml")).resolve()
        if self.workspace not in source.parents or not source.is_file():
            raise RuntimeFailure("Missing customer-local Compose file.")
        result = self.command(["docker", "compose", "-p", self.identity, "-f", str(source), "config", "--format", "json"])
        config = json.loads(result["stdout"])
        services = config.get("services", {})
        for name, service in services.items():
            if service.get("privileged") or service.get("network_mode") or service.get("pid") or service.get("devices"):
                raise RuntimeFailure("Runtime requires unsupported shared/privileged host access.", "FRAMEWORK")
            service.pop("container_name", None)
            service["ports"] = []
            if service.get("build"):
                build = service["build"]
                context = Path(build["context"]).resolve()
                if context != self.workspace and self.workspace not in context.parents:
                    raise RuntimeFailure("Build context escapes validation snapshot.", "FRAMEWORK")
                service["image"] = self.identity + "-" + name
            for volume in service.get("volumes", []):
                if volume.get("type") == "bind":
                    path = Path(volume["source"]).resolve()
                    if path != self.workspace and self.workspace not in path.parents:
                        raise RuntimeFailure("Runtime bind mount escapes validation snapshot.", "FRAMEWORK")
            service.setdefault("labels", {})["blackbox.acceptance.identity"] = self.identity
        for kind in ["volumes", "networks"]:
            for name, item in config.get(kind, {}).items():
                if item.get("external") or item.get("driver_opts"):
                    raise RuntimeFailure("Shared external runtime resources are not owned.", "FRAMEWORK")
                item["name"] = self.identity + "_" + name
        # Docker reallocates port 0 on restart. Select distinct explicit bindings so
        # the URLs given to adapters remain valid throughout the owned lifecycle.
        with ExitStack() as held_ports:
            published = set()
            for layer in ["backend", "frontend"]:
                service = services.get(self.config[layer + "Service"])
                if service is None:
                    raise RuntimeFailure("Configured %s service is missing." % layer)
                if not service.get("build") and not any(v.get("type") == "bind" for v in service.get("volumes", [])):
                    raise RuntimeFailure("Customer service is not tied to the validation source snapshot.", "FRAMEWORK")
                endpoint = (self.config[layer + "Service"], self.config[layer + "Port"])
                if endpoint in published:
                    continue
                try:
                    listener = held_ports.enter_context(socket.socket())
                    listener.bind(("127.0.0.1", 0))
                except OSError as exc:
                    raise RuntimeFailure("Cannot allocate owned loopback port: %s" % exc, "ENVIRONMENT") from exc
                service["ports"].append({"target": self.config[layer + "Port"], "published": str(listener.getsockname()[1]), "host_ip": "127.0.0.1", "protocol": "tcp"})
                published.add(endpoint)
        self.compose.write_text(json.dumps(config, indent=2), encoding="utf-8")

    def probe(self, url, require_success=True):
        if not require_success:
            from generation.stage2_runtime import probe_http, RuntimeCoordinateError
            try:
                result = probe_http(url.removesuffix("/"), self.timeout)
            except RuntimeCoordinateError as exc:
                raise RuntimeFailure(str(exc), "FRAMEWORK") from exc
            self.evidence.setdefault("httpProbes", []).append(result)
            if result["status"] != "PASS":
                raise RuntimeFailure("Runtime HTTP reachability failed for %s: %s" %
                                     (url, result["reason"]), result["failureOwner"])
            return result
        started = time.monotonic()
        error = ""
        while time.monotonic() - started < self.timeout:
            try:
                with urllib.request.urlopen(url, timeout=min(2, max(.01, self.timeout - (time.monotonic() - started)))) as response:
                    if 200 <= response.status < 400:
                        return {"status": "PASS", "url": url, "httpStatus": response.status,
                                "scope": "DECLARED_HEALTH_ENDPOINT"}
            except (urllib.error.URLError, OSError) as exc:
                error = str(exc)
            time.sleep(0.2)
        raise RuntimeFailure("Runtime readiness failed for %s: %s" % (url, error))

    def container_ready(self, container_id, layer):
        deadline = time.monotonic() + self.timeout
        while True:
            inspected = json.loads(self.command(["docker", "inspect", container_id])["stdout"])[0]
            if inspected["Config"]["Labels"].get("blackbox.acceptance.identity") != self.identity:
                raise RuntimeFailure("Runtime identity mismatch.", "FRAMEWORK")
            state = inspected.get("State", {})
            health = state.get("Health", {}).get("Status")
            receipt = {"status": "FAIL", "containerId": container_id,
                       "running": state.get("Running"), "health": health,
                       "scope": "CONTAINER_STARTUP_AND_DECLARED_HEALTH"}
            self.evidence[layer + "Container"] = receipt
            if "Running" not in state:
                raise RuntimeFailure("Container inspection lacks running-state evidence.", "FRAMEWORK")
            if state["Running"] is not True or state.get("Restarting") or state.get("Paused"):
                raise RuntimeFailure("Owned service container is not running steadily.", "CUSTOMER_CODE")
            if health in {None, "healthy"}:
                receipt["status"] = "PASS"
                return receipt
            if health == "unhealthy" or time.monotonic() >= deadline:
                raise RuntimeFailure("Declared container healthcheck did not become healthy: %s" % health, "CUSTOMER_CODE")
            time.sleep(.2)

    def readiness_probe(self, layer, container_id):
        self.container_ready(container_id, layer)
        path = self.config.get(layer + "HealthPath")
        if path is not None:
            if not isinstance(path, str) or not path.startswith("/") or path.startswith("//"):
                raise RuntimeFailure("Invalid declared readiness path.", "FRAMEWORK")
            result = self.probe(self.urls[layer] + path)
        else:
            # A missing root route proves transport, never application correctness.
            result = self.probe(self.urls[layer] + "/", require_success=False)
        self.container_ready(container_id, layer)
        self.evidence[layer + "Probe"] = result
        return result

    def attribute_startup_failure(self, failure, assets=None):
        """A failed assembly with unavailable inputs does not establish customer fault."""
        if not self.created or failure.owner != "CUSTOMER_CODE":
            return failure
        if assets is None:
            from generation.demo_assets import check_assets
            assets = check_assets(self.workspace)
        attribution = unavailable_input_attribution(assets, str(failure))
        if attribution is None:
            return failure
        self.evidence["startupAttribution"] = attribution
        return RuntimeFailure("Startup failed with unavailable external source inputs; customer causality "
                              "is unproven. " + str(failure), "ENVIRONMENT")

    def start(self):
        if self.created:
            raise RuntimeFailure("An existing deployment must use restart or owned replacement.", "FRAMEWORK")
        self.invalidate_evidence(initial=True)
        started = time.time()
        try:
            self.prepare()
            self.created = True
            self.command(self.args("up", "-d", "--build", "--force-recreate", "--renew-anon-volumes"))
            for layer in ["backend", "frontend"]:
                service = self.config[layer + "Service"]
                ids = self.command(self.args("ps", "-q", service))["stdout"].split()
                if len(ids) != 1:
                    raise RuntimeFailure("Expected exactly one owned service container.")
                address = self.command(self.args("port", service, str(self.config[layer + "Port"])))["stdout"].strip()
                if not address.startswith("127.0.0.1:") or "\n" in address:
                    raise RuntimeFailure("Runtime did not publish one owned loopback endpoint.", "FRAMEWORK")
                self.urls[layer] = "http://" + address
                self.readiness_probe(layer, ids[0])
            # Asset judgments belong to the ASSETS capability, not deployment
            # availability. Its consumers preserve failures and unavailable evidence.
            self.evidence.update({"status": "PASS", "urls": self.urls})
            return self.evidence
        except RuntimeFailure as exc:
            # A disappearing daemon is an environment blocker, not a source defect.
            if self.created:
                self.daemon()
            attributed = self.attribute_startup_failure(exc)
            if attributed is not exc:
                raise attributed from exc
            raise
        finally:
            self.evidence["durationSeconds"] = round(time.time() - started, 3)

    def cleanup(self):
        self.invalidate_evidence()
        if not self.created:
            return {"status": "PASS", "reason": "No owned resources were created."}
        self.command(self.args("logs", "--no-color"), check=False)
        result = self.command(self.args("down", "-v", "--remove-orphans"), check=False)
        if result["status"] != "PASS":
            raise RuntimeFailure("Owned runtime cleanup failed.", "ENVIRONMENT")
        self.created = False
        return result

    def replace(self):
        """Replace this owner's deployment, never restart or borrow its volumes."""
        previous = {"identity": self.identity, "evidenceScopeId": self.evidence_scope_id, "urls": dict(self.urls)}
        cleanup = self.cleanup()
        root = self.deployment_root
        output = root / ("replacement-" + uuid.uuid4().hex)
        OwnedAcceptanceRuntime.__init__(self, self.workspace, output, self.config, self.timeout)
        self.deployment_root = root
        self.evidence["replacement"] = {"previous": previous, "cleanup": cleanup}
        startup = self.start()
        return {"status": "PASS", "previous": previous, "cleanup": cleanup,
                "identity": self.identity, "evidenceScopeId": self.evidence_scope_id,
                "startup": json.loads(json.dumps(startup))}

    def restart(self, layer):
        if layer not in {"backend", "frontend"} or not self.created:
            raise RuntimeFailure("Restart requires a started owned backend/frontend.", "FRAMEWORK")
        service = self.config[layer + "Service"]
        ids = self.command(self.args("ps", "-q", service))["stdout"].split()
        if len(ids) != 1:
            raise RuntimeFailure("Restart requires exactly one owned service.", "FRAMEWORK")
        labels = json.loads(self.command(["docker", "inspect", "--format", "{{json .Config.Labels}}", ids[0]])["stdout"])
        if labels.get("blackbox.acceptance.identity") != self.identity:
            raise RuntimeFailure("Restart ownership mismatch.", "FRAMEWORK")
        self.invalidate_evidence()
        self.command(self.args("restart", service))
        before = dict(self.urls)
        for name in ("backend", "frontend"):
            current_ids = self.command(self.args("ps", "-q", self.config[name + "Service"]))["stdout"].split()
            if len(current_ids) != 1:
                raise RuntimeFailure("Restart requires exactly one owned service.")
            address = self.command(self.args("port", self.config[name + "Service"], str(self.config[name + "Port"])))["stdout"].strip()
            if not address.startswith("127.0.0.1:") or "\n" in address:
                raise RuntimeFailure("Restart returned an invalid owned endpoint.", "FRAMEWORK")
            self.urls[name] = "http://" + address
            self.readiness_probe(name, current_ids[0])
        receipt = {"status": "PASS", "layer": layer, "identity": self.identity, "beforeUrls": before, "urls": dict(self.urls)}
        self.evidence.setdefault("restarts", []).append(receipt)
        return receipt

    def reconcile_native_reset(self):
        """A successful native command is not evidence of a ready owned deployment."""
        if not self.created:
            raise RuntimeFailure("Native reset requires an existing owned deployment.", "FRAMEWORK")
        before = dict(self.urls)
        probes = {}
        for layer in ("backend", "frontend"):
            service = self.config[layer + "Service"]
            ids = self.command(self.args("ps", "-q", service))["stdout"].split()
            if len(ids) != 1:
                raise RuntimeFailure("Native reset did not expose exactly one owned service.", "ENVIRONMENT")
            labels = json.loads(self.command(["docker", "inspect", "--format", "{{json .Config.Labels}}", ids[0]])["stdout"])
            if labels.get("blackbox.acceptance.identity") != self.identity:
                raise RuntimeFailure("Native reset ownership mismatch.", "FRAMEWORK")
            address = self.command(self.args("port", service, str(self.config[layer + "Port"])))["stdout"].strip()
            if not address.startswith("127.0.0.1:") or "\n" in address:
                raise RuntimeFailure("Native reset returned an invalid owned endpoint.", "FRAMEWORK")
            self.urls[layer] = "http://" + address
            try:
                probes[layer] = self.readiness_probe(layer, ids[0])
            except RuntimeFailure as exc:
                raise RuntimeFailure("Native reset readiness unavailable; customer causality unproven: " + str(exc),
                                     "ENVIRONMENT") from exc
        return {"status": "PASS", "identity": self.identity, "evidenceScopeId": self.evidence_scope_id,
                "beforeUrls": before, "urls": dict(self.urls), "probes": probes}
