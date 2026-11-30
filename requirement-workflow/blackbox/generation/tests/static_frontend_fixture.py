"""Deterministic static customer; native verifiers, no coding-agent invocation."""

import json
import shutil
import socket
import sys
import time
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
BLACKBOX = ROOT / "requirement-workflow/blackbox"
sys.path.insert(0, str(BLACKBOX))
sys.path.insert(0, str(BLACKBOX / "repair/tests"))
from revalidation_fixture import create_fixture, LocalRuntime, write_json
from generation.provider import boundary
from freeze import file_hash
from acceptance_revalidation import RealAcceptanceRevalidator
from delivery import portable_delivery as delivery

FIXTURES = Path(__file__).parent / "fixtures"


class StaticLocalRuntime(LocalRuntime):
    def start_command(self, layer):
        if layer == "frontend":
            return ["node", str(FIXTURES / "static-server.cjs"), str(self.workspace / layer)]
        return super().start_command(layer)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class StaticFixture:
    def __init__(self, root):
        self.root = Path(root)
        self.source, self.context, self.framework = create_fixture(self.root / "fixture", good=True)
        shutil.rmtree(str(self.source / "frontend"))
        shutil.copytree(str(FIXTURES / "static-frontend"), str(self.source / "frontend"))
        compose = json.loads((self.source / "docker-compose.yml").read_text())
        self.urls = {}
        for layer, port in [("backend", 8080), ("frontend", 8081)]:
            host = free_port()
            compose["services"][layer]["ports"] = ["127.0.0.1:%s:%s" % (host, port)]
            self.urls[layer + "Url"] = "http://127.0.0.1:%s%s" % (host, "/health" if layer == "backend" else "/")
        write_json(self.source / "docker-compose.yml", compose)
        (self.source / "README.md").write_text(
            "# Static counter fixture\n\nPrerequisites: Docker with Compose.\n"
            "Start: `docker compose up -d --build`.\n"
            "Access: frontend %s and backend %s.\n"
            "Shutdown: `docker compose down -v`.\n" % (self.urls["frontendUrl"], self.urls["backendUrl"]))
        requirements = self.root / "requirements.md"
        requirements.write_text("# Counter fixture\nIncrease changes zero to one and reload reads back one.\n")
        # This static-app compatibility fixture predates the Spring Boot/Vue
        # contract. It must not claim to be a new contract-versioned generation.
        prompt = self.root / "legacy-static-prompt.md"
        prompt.write_text("Historical unversioned static customer fixture.\n")
        manifest = {"hashes": {"compiledGenerationPromptHash": file_hash(prompt)}}
        manifest_path = self.root / "legacy-static-manifest.json"
        write_json(manifest_path, manifest)
        self.compiled = {"promptPath": prompt, "manifestPath": manifest_path, "manifest": manifest}
        self.customer_root = self.root / "generated"

    def stage2(self, evidence, live=False):
        fixture = self

        class FixtureProvider:
            def run(self, prompt, workspace, timeout_seconds):
                assert Path(prompt).read_bytes() == fixture.compiled["promptPath"].read_bytes()
                for child in fixture.source.iterdir():
                    target = Path(workspace) / child.name
                    if child.is_dir():
                        shutil.copytree(str(child), str(target))
                    else:
                        shutil.copy2(str(child), str(target))
                write_json(Path(workspace) / "generation-result.json", {
                    "schemaVersion": 1, "status": "GENERATED", "customerWorkspace": str(workspace),
                    "compiledPromptHash": fixture.compiled["manifest"]["hashes"]["compiledGenerationPromptHash"],
                    "backendBuild": "PASS", "frontendBuild": "PASS", "runtimeStartup": "PASS",
                    "customerTests": {"status": "NOT_PRESENT", "count": 0},
                    "generatedFilesSummary": ["backend", "frontend", "docker-compose.yml", "README.md"],
                    "unresolvedGenerationIssues": [], "notes": "Deterministic fixture claim, independently verified; no Codex invocation.",
                })
                return {"status": "PASS", "exitCode": 0, "durationSeconds": 0}

        with ExitStack() as stack:
            if not live:
                stack.enter_context(patch.object(boundary, "verify_runtime_startup", side_effect=self.local_runtime))
            result = boundary.execute_stage2_generation(
                ROOT if live else self.framework, self.compiled["promptPath"], self.compiled["manifestPath"],
                list(self.context.parent.iterdir()), "static-fixture", provider=FixtureProvider(),
                timeout_seconds=180, customer_root=self.customer_root)
        evidence.mkdir(parents=True, exist_ok=True)
        write_json(evidence / "stage2.json", result)
        return result

    def local_runtime(self, workspace, run_id, *args, **kwargs):
        output = self.root / ("runtime-" + run_id)
        runtime = StaticLocalRuntime(workspace, output, {}, 5)
        try:
            result = runtime.start()
            for layer in ["backend", "frontend"]:
                result[layer + "Reachable"] = result[layer + "Probe"]["status"] == "PASS"
            return result
        finally:
            cleanup = runtime.cleanup()
            if "result" in locals():
                result["cleanup"] = cleanup

    def revalidate(self, customer, evidence, live=False, runtime=StaticLocalRuntime):
        return RealAcceptanceRevalidator(self.context, ROOT if live else self.framework,
                                         None if live else runtime)(customer, evidence)

    def run(self, evidence, live=False):
        started = time.monotonic()
        evidence = Path(evidence)
        result = {"status": "FAIL", "codexInvoked": False, "deterministicFixture": True,
                  "runtimeMode": "NATIVE_DOCKER" if live else "REAL_LOCAL_HTTP_TEST_BOUNDARY"}
        result["stage2"] = self.stage2(evidence, live)
        if result["stage2"]["status"] != "PASS_TO_BLACK_BOX_VALIDATION":
            return result
        customer = Path(result["stage2"]["customerWorkspace"])
        result["realRevalidation"] = self.revalidate(customer, evidence / "acceptance", live)
        if result["realRevalidation"]["status"] != "PASS":
            return result
        with ExitStack() as stack:
            if not live:
                stack.enter_context(patch.object(delivery, "CUSTOMER_ROOT", self.customer_root))
                stack.enter_context(patch.object(delivery, "verify_restored_runtime", side_effect=self.local_runtime))
            result["stage7"] = delivery.create_portable_delivery(
                customer, delivery.functional_source_hash(customer),
                {key: result["realRevalidation"][key] for key in ["stage3", "stage4", "stage5"]},
                evidence / "delivery", restore_root=self.root / "restores", runtime=self.urls,
                run_id="static-fixture")
        if result["stage7"]["status"] != "PASS":
            return result
        fields = ["verificationVersion", "frontendRequired", "frontendExists", "frontendKind",
                  "buildStepApplicable", "buildStatus", "status", "htmlArtifacts", "staticAssets"]
        frontends = [result["stage2"]["frontendBuild"], result["realRevalidation"]["build"]["frontendBuild"],
                     result["stage7"]["restoredFrontendBuild"]]
        semantics = [{key: row[key] for key in fields} for row in frontends]
        result["crossStageConsistency"] = all(row == semantics[0] for row in semantics)
        result["noFrontendPackageRequired"] = not any(self.root.rglob("frontend/package.json"))
        result["durationSeconds"] = round(time.monotonic() - started, 3)
        if result["crossStageConsistency"] and result["noFrontendPackageRequired"]:
            result["status"] = "PASS"
        return result
