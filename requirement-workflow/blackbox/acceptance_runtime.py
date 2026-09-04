"""Owned Docker lifecycle for initial acceptance and repaired-source validation."""

import json
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from generation.provider.boundary import run_command


class RuntimeFailure(RuntimeError):
    def __init__(self, message, owner="CUSTOMER_CODE"):
        super().__init__(message)
        self.owner = owner


class OwnedAcceptanceRuntime:
    def __init__(self, workspace, output, config, timeout_seconds=180):
        self.workspace = Path(workspace).resolve()
        self.output = Path(output)
        self.config = config
        self.timeout = timeout_seconds
        self.identity = "bb_acceptance_" + uuid.uuid4().hex[:20]
        self.compose = self.output / "owned-compose.json"
        self.evidence = {"status": "BLOCKED", "identity": self.identity, "commands": []}
        self.urls = {}
        self.created = False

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
        for layer in ["backend", "frontend"]:
            service = services.get(self.config[layer + "Service"])
            if service is None:
                raise RuntimeFailure("Configured %s service is missing." % layer)
            if not service.get("build") and not any(v.get("type") == "bind" for v in service.get("volumes", [])):
                raise RuntimeFailure("Customer service is not tied to the validation source snapshot.", "FRAMEWORK")
            service["ports"].append({"target": self.config[layer + "Port"], "published": "0", "host_ip": "127.0.0.1", "protocol": "tcp"})
        self.compose.write_text(json.dumps(config, indent=2), encoding="utf-8")

    def probe(self, url):
        started = time.monotonic()
        error = ""
        while time.monotonic() - started < self.timeout:
            try:
                with urllib.request.urlopen(url, timeout=2) as response:
                    if 200 <= response.status < 400:
                        return {"status": "PASS", "url": url, "httpStatus": response.status}
            except (urllib.error.URLError, OSError) as exc:
                error = str(exc)
            time.sleep(0.2)
        raise RuntimeFailure("Runtime readiness failed for %s: %s" % (url, error))

    def start(self):
        started = time.time()
        try:
            self.prepare()
            self.created = True
            self.command(self.args("up", "-d", "--build", "--force-recreate", "--renew-anon-volumes"))
            for layer in ["backend", "frontend"]:
                service = self.config[layer + "Service"]
                ids = self.command(self.args("ps", "-q", service))["stdout"].split()
                if not ids:
                    raise RuntimeFailure("Owned service container is absent.")
                inspected = json.loads(self.command(["docker", "inspect", ids[0]])["stdout"])[0]
                if inspected["Config"]["Labels"].get("blackbox.acceptance.identity") != self.identity:
                    raise RuntimeFailure("Runtime identity mismatch.", "FRAMEWORK")
                address = self.command(self.args("port", service, str(self.config[layer + "Port"])))["stdout"].strip()
                if not address.startswith("127.0.0.1:") or "\n" in address:
                    raise RuntimeFailure("Runtime did not publish one owned loopback endpoint.", "FRAMEWORK")
                self.urls[layer] = "http://" + address
                self.evidence[layer + "Probe"] = self.probe(self.urls[layer] + self.config.get(layer + "HealthPath", "/"))
            self.evidence.update({"status": "PASS", "urls": self.urls})
            return self.evidence
        except RuntimeFailure:
            # A disappearing daemon is an environment blocker, not a source defect.
            if self.created:
                self.daemon()
            raise
        finally:
            self.evidence["durationSeconds"] = round(time.time() - started, 3)

    def cleanup(self):
        if not self.created:
            return {"status": "PASS", "reason": "No owned resources were created."}
        self.command(self.args("logs", "--no-color"), check=False)
        result = self.command(self.args("down", "-v", "--remove-orphans"), check=False)
        if result["status"] != "PASS":
            raise RuntimeFailure("Owned runtime cleanup failed.", "ENVIRONMENT")
        return result
