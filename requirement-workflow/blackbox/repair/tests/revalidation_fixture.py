"""Controlled customer and frozen adapters; never imported by production orchestration."""

import json
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

BLACKBOX = Path(__file__).resolve().parents[2]
if str(BLACKBOX) not in sys.path:
    sys.path.insert(0, str(BLACKBOX))

from acceptance_runtime import OwnedAcceptanceRuntime
from freeze import freeze_manifest

FIXTURES = Path(__file__).parent / "fixtures"


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def create_fixture(root, good=False):
    root = Path(root)
    customer = root / "customer"
    customer.mkdir(parents=True, exist_ok=False)
    acceptance = root / "acceptance"
    acceptance.mkdir()
    framework = root / "framework"
    framework.mkdir()
    (framework / "marker.py").write_text("# protected framework fixture\n")
    for layer in ["backend", "frontend"]:
        folder = customer / layer
        folder.mkdir()
        source = (FIXTURES / ("counter-" + layer + ".cjs")).read_text()
        if good and layer == "backend":
            source = source.replace("state.count += 2;", "state.count += 1;")
        (folder / "server.cjs").write_text(source)
        write_json(folder / "package.json", {"name": "acceptance-" + layer, "version": "1.0.0", "scripts": {"start": "node server.cjs", "build": "node --check server.cjs"}})
        (folder / "Dockerfile").write_text('FROM node:22-alpine\nWORKDIR /app\nCOPY . .\nCMD ["node", "server.cjs"]\n')
        (folder / ".dockerignore").write_text("node_modules\n")
    shutil.copyfile(str(FIXTURES / "counter.html"), str(customer / "frontend/index.html"))
    (customer / "README.md").write_text("# Counter\nIncrease adds exactly one and survives browser reload. The API stores the counter and reads it back.\n")
    write_json(customer / "docker-compose.yml", {"services": {"backend": {"build": "./backend"}, "frontend": {"build": "./frontend", "environment": {"BACKEND_URL": "http://backend:8080"}}}})
    plan = {"schemaVersion": 1, "acceptancePlanVersion": "black-box-acceptance-plan-v1", "status": "PASS", "sourceRequirements": [{"requirementId": "REQ-API"}, {"requirementId": "REQ-UI"}], "acceptanceObligations": [
        {"obligationId": "ACC-API", "sourceRequirementIds": ["REQ-API"], "criticality": "REQUIRED", "expectedResult": "One increment changes zero to one and reads back one.", "evidenceRequirements": ["BACKEND_API", "PERSISTENCE"]},
        {"obligationId": "ACC-UI", "sourceRequirementIds": ["REQ-UI"], "criticality": "REQUIRED", "expectedResult": "Increase changes zero to one and browser reload still shows one.", "evidenceRequirements": ["BROWSER"]}]}
    matrix = {"sourceToObligations": {"REQ-API": [{"obligationId": "ACC-API"}], "REQ-UI": [{"obligationId": "ACC-UI"}]}}
    write_json(acceptance / "plan.json", plan)
    write_json(acceptance / "matrix.json", matrix)
    write_json(acceptance / "freeze.json", freeze_manifest("synthetic-fixture", plan, matrix, "PASS"))
    for name in ["api-adapter.py", "reset.py", "browser-adapter.cjs"]:
        shutil.copyfile(str(FIXTURES / name), str(acceptance / name))
    write_json(acceptance / "api.json", {"schemaVersion": 1, "coveredObligationIds": ["ACC-API"], "command": [sys.executable, "-B", "api-adapter.py"]})
    write_json(acceptance / "browser.json", {"schemaVersion": 1, "coveredObligationIds": ["ACC-UI"], "requiresRealBrowser": True, "capturesScreenshots": True, "capturesNetwork": True, "capturesConsole": True, "command": ["node", "browser-adapter.cjs"]})
    write_json(acceptance / "state.json", {"resetCommand": [sys.executable, "-B", "reset.py", "reset"], "cleanStateCheckCommand": [sys.executable, "-B", "reset.py", "check"]})
    write_json(acceptance / "visual.json", {"command": ["node", "browser-adapter.cjs", "visual"]})
    write_json(acceptance / "visual-rules.json", {})
    context = {"plan": "plan.json", "coverageMatrix": "matrix.json", "freezeManifest": "freeze.json", "backendAdapter": "api.json", "browserAdapter": "browser.json", "stateIsolation": "state.json", "visualAdapter": "visual.json", "visualRules": "visual-rules.json", "timeoutSeconds": 45, "diversityRequired": False, "runtime": {"backendService": "backend", "backendPort": 8080, "frontendService": "frontend", "frontendPort": 8081, "backendHealthPath": "/health"}}
    write_json(acceptance / "context.json", context)
    return customer, acceptance / "context.json", framework


class LocalRuntime(OwnedAcceptanceRuntime):
    """Test-only expensive Docker boundary substitute with real owned HTTP processes."""
    instances = []

    def __init__(self, *args):
        super().__init__(*args)
        self.processes = []
        self.logs = []
        self.__class__.instances.append(self)

    def start_command(self, layer):
        return ["node", "server.cjs"]

    def start(self):
        self.output.mkdir(parents=True, exist_ok=True)
        for layer in ["backend", "frontend"]:
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            self.urls[layer] = "http://127.0.0.1:%s" % port
            env = dict(os.environ, PORT=str(port), STATE_FILE=str(self.output / "state.json"), BACKEND_URL=self.urls["backend"])
            log = (self.output / (layer + ".log")).open("w")
            self.logs.append(log)
            self.processes.append(subprocess.Popen(self.start_command(layer), cwd=str(self.workspace / layer), env=env, stdout=log, stderr=log))
            self.evidence[layer + "Probe"] = self.probe(self.urls[layer] + ("/health" if layer == "backend" else "/"))
        self.evidence.update({"status": "PASS", "urls": self.urls, "pids": [p.pid for p in self.processes]})
        return self.evidence

    def cleanup(self):
        for process in self.processes:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)
        for log in self.logs:
            log.close()
        return {"status": "PASS", "pids": [p.pid for p in self.processes]}

    def reconcile_native_reset(self):
        if any(p.poll() is not None for p in self.processes):
            raise RuntimeError('Fixture owned process is absent after reset')
        probes = {layer: self.probe(self.urls[layer] + ('/health' if layer == 'backend' else '/'))
                  for layer in ('backend', 'frontend')}
        return {'status': 'PASS', 'identity': self.identity, 'evidenceScopeId': self.evidence_scope_id,
                'urls': dict(self.urls), 'probes': probes}
