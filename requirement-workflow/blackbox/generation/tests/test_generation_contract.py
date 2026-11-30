import copy
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from generation.contract import CONTRACT, contract_identity, contract_prompt, structural_preflight, build_script_problem, validate_prompt_contract
from generation.provider import boundary
from generation.revalidation import verify_engineering, Stage2Revalidator
from generation.prompt_compiler import build_compiled_prompt, compiled_prompt_hash, COMPILED_HASH_PLACEHOLDER
from generation.tests.contract_fixture import write_canonical, compose_config


class GenerationContractTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.customer = self.root / "candidate"
        write_canonical(self.customer)

    def preflight(self, identity=None):
        return structural_preflight(self.customer, identity or contract_identity(), compose_config)

    def edit_compose(self, mutate):
        path = self.customer / "docker-compose.yml"
        config = json.loads(path.read_text())
        mutate(config["services"])
        path.write_text(json.dumps(config))

    def test_canonical_layout_and_arbitrary_service_names_pass(self):
        result = self.preflight()
        self.assertEqual("PASS", result["status"], result)
        self.assertEqual("api", result["runtimeCoordinates"]["backendService"])
        self.assertEqual("web", result["runtimeCoordinates"]["frontendService"])

    def test_root_maven_rejected_only_under_new_contract(self):
        shutil.move(self.customer / "backend/pom.xml", self.customer / "pom.xml")
        shutil.move(self.customer / "backend/src", self.customer / "src")
        before = boundary.tree_hash(self.customer)
        self.assertEqual("FAIL", self.preflight()["status"])
        run = Mock(side_effect=AssertionError("Legacy preflight must not execute"))
        self.assertEqual("NOT_PRESENT", structural_preflight(self.customer, None, run)["status"])
        self.assertEqual(before, boundary.tree_hash(self.customer))
        run.assert_not_called()

    def test_every_required_file_is_enforced(self):
        for name in CONTRACT["requiredFiles"]:
            with self.subTest(name=name):
                path = self.customer / name
                data = path.read_bytes()
                path.unlink()
                self.assertEqual("FAIL", self.preflight()["status"])
                path.write_bytes(data)

    def test_expected_source_structure_and_technologies_required(self):
        for relative in ("backend/src/main/java", "frontend/src"):
            with self.subTest(relative=relative):
                shutil.rmtree(self.customer / relative)
                self.assertEqual("FAIL", self.preflight()["status"])
                write_canonical(self.customer)
        (self.customer / "backend/pom.xml").write_text("<project/>")
        self.assertEqual("FAIL", self.preflight()["status"])
        write_canonical(self.customer)
        (self.customer / "frontend/package.json").write_text('{"scripts":{"build":"vite build"}}')
        self.assertEqual("FAIL", self.preflight()["status"])

    def test_wrong_source_mapping_for_either_service_rejected(self):
        for name in ("api", "web"):
            with self.subTest(service=name):
                write_canonical(self.customer)
                self.edit_compose(lambda s: s[name]["build"].update(context="./wrong"))
                self.assertEqual("FAIL", self.preflight()["status"])

    def test_ambiguous_source_built_service_rejected(self):
        self.edit_compose(lambda s: s.update(duplicate=copy.deepcopy(s["api"])))
        self.assertEqual("FAIL", self.preflight()["status"])

    def test_missing_port_profiles_and_disconnected_networks_rejected(self):
        mutations = [lambda s:s["api"].update(expose=[]),
                     lambda s:s["api"].update(profiles=["manual"]),
                     lambda s:(s["api"].update(networks={"a":None}), s["web"].update(networks={"b":None}))]
        for mutate in mutations:
            write_canonical(self.customer)
            self.edit_compose(mutate)
            self.assertEqual("FAIL", self.preflight()["status"])

    def test_vite_dev_variants_watch_and_script_aliases_rejected(self):
        for command in ("vite", "vite --host 0.0.0.0", "vite serve", "vite dev --port 5173",
                        "vite preview", "npx --no-install vite --host", "npm exec -- vite",
                        "NODE_ENV=production vite", "cross-env NODE_ENV=production vite", "vite build --watch",
                        "vue-tsc --noEmit && vite --host", "npm run dev", "npm run bundle"):
            with self.subTest(command=command):
                self.assertTrue(build_script_problem({"build": command, "dev":"vite --host", "bundle":"npm run dev"}))

    def test_non_tcp_compose_declaration_cannot_borrow_dockerfile_tcp_expose(self):
        for protocol in ("udp", "sctp"):
            with self.subTest(protocol=protocol):
                write_canonical(self.customer)
                self.edit_compose(lambda s: s["api"].update(expose=["8080/" + protocol]))
                result = self.preflight()
                self.assertEqual("FAIL", result["status"])
                self.assertIn("TCP target port", result["reason"])

    def test_production_declarations_and_separate_dev_script_allowed(self):
        for command in ("vite build", "vue-tsc --noEmit && vite build", "npx --no-install vite build",
                        "npm exec -- vite build", "npm run bundle", "node scripts/build.mjs", "echo vite && vite build",
                        "vite --mode production build", "vite --help"):
            with self.subTest(command=command):
                self.assertEqual("", build_script_problem({"build":command, "bundle":"vite build", "dev":"vite --host"}))

    def test_npm_lifecycle_hooks_cannot_hide_a_dev_server(self):
        path = self.customer / "frontend/package.json"
        for name in ("prebuild", "postbuild"):
            package = json.loads(path.read_text())
            package["scripts"][name] = "npm run dev"
            path.write_text(json.dumps(package))
            self.assertEqual("FAIL", self.preflight()["status"])

    def test_versioned_prompt_identity_cannot_be_removed_or_forged(self):
        for identity in (None, {"version":"wrong"}, dict(contract_identity(),sha256="0"*64)):
            with self.subTest(identity=identity), self.assertRaises(ValueError):
                validate_prompt_contract(contract_prompt(), identity)
        with self.assertRaises(ValueError):
            validate_prompt_contract("Choose any layout", contract_identity())
        validate_prompt_contract("Historical generation instructions", None)

    def test_prompt_contract_mismatch_fails_before_provider_or_workspace_creation(self):
        prompt = self.root / "new-prompt.md"
        prompt.write_text(contract_prompt())
        manifest = self.root / "bad-manifest.json"
        manifest.write_text("{}")
        provider = Mock()
        with self.assertRaises(boundary.BoundaryError):
            boundary.execute_stage2_generation(self.root,prompt,manifest,[],"fixture",provider,3,self.root/"customers")
        provider.run.assert_not_called()
        self.assertFalse((self.root / "customers").exists())

    def test_contract_identity_unknown_fails_closed_without_commands(self):
        run = Mock()
        result = structural_preflight(self.customer, {"version":"other"}, run)
        self.assertEqual("FRAMEWORK", result["failureOwner"])
        self.assertFalse(result["repairable"])
        run.assert_not_called()

    def test_environment_failure_is_not_customer_repair_authority(self):
        result = structural_preflight(self.customer, contract_identity(), Mock(side_effect=FileNotFoundError("docker")))
        self.assertEqual("ENVIRONMENT_BLOCKED", result["status"])
        self.assertEqual("ENVIRONMENT", result["failureOwner"])
        self.assertFalse(result["repairable"])

    def test_prompt_and_preflight_share_versioned_rules(self):
        from generation.prompt_compiler import compile_generation_prompt
        plan = {"acceptanceObligations":[{"obligationId":"ACC-1"}], "sourceRequirements":[]}
        matrix = {"sourceToObligations":{"REQ-1":["ACC-1"]}}
        paths = [self.root / name for name in ("raw.md","plan.json","matrix.json")]
        for path, value in zip(paths, ["Build a desk", json.dumps(plan), json.dumps(matrix)]):
            path.write_text(value)
        prompts = []
        for model in ("gpt-5.6-terra", "gpt-5.6-sol", "gpt-6-astra", "arbitrary-override"):
            with patch.dict(os.environ, CODEX_MODEL=model):
                output = compile_generation_prompt(*paths, self.root / model)
                self.assertEqual(contract_identity(), output["manifest"]["generationContract"])
                self.assertIn(contract_prompt(), output["promptText"])
                for name in CONTRACT["requiredFiles"] + CONTRACT["requiredDirectories"]:
                    self.assertIn("`"+name+"`", output["promptText"])
                self.assertNotIn("when useful:", output["promptText"])
                self.assertEqual("PASS", self.preflight()["status"])
                prompts.append(output["manifest"]["hashes"]["compiledGenerationPromptHash"])
        self.assertEqual(1, len(set(prompts)))

    def execute(self, valid=True, backend="PASS"):
        framework = self.root / "framework"
        framework.mkdir()
        prompt = self.root / "prompt.md"
        prompt.write_text(contract_prompt())
        manifest = self.root / "manifest.json"
        identity = contract_identity()
        manifest.write_text(json.dumps({"generationContract": identity, "hashes":{"compiledGenerationPromptHash":"a"*64}}))
        def generate(prompt, workspace, timeout):
            write_canonical(workspace)
            if not valid:
                shutil.move(workspace / "backend/pom.xml", workspace / "pom.xml")
            (workspace / "generation-result.json").write_text(json.dumps({"schemaVersion":1,"status":"GENERATED",
                "customerWorkspace":str(workspace),"compiledPromptHash":"a"*64,"backendBuild":"PASS","frontendBuild":"PASS",
                "runtimeStartup":"PASS","customerTests":{"status":"NOT_PRESENT","count":0},
                "generatedFilesSummary":["backend","frontend"],"unresolvedGenerationIssues":[]}))
            return {"status":"PASS","model":boundary.DEFAULT_CODEX_MODEL,"durationSeconds":0,"exitCode":0}
        provider = Mock()
        provider.run.side_effect = generate
        frontend = {"status":"PASS","verificationVersion":boundary.FRONTEND_VERIFICATION_VERSION,
            "frontendExists":True,"frontendKind":"NPM","buildStepApplicable":True,"buildStatus":"PASS"}
        with patch.object(boundary, "run_command", side_effect=compose_config), \
             patch.object(boundary,"check_assets",return_value={"status":"NOT_PRESENT"}) as assets, \
             patch.object(boundary,"verify_backend_build",return_value={"status":backend}) as build, \
             patch.object(boundary,"verify_frontend_build",return_value=frontend), \
             patch.object(boundary,"run_customer_tests",return_value={"status":"NOT_PRESENT"}), \
             patch.object(boundary,"verify_runtime_startup",return_value={"status":"PASS"}):
            result = boundary.execute_stage2_generation(framework,prompt,manifest,[],"fixture",provider,3,self.root/"customers")
        provider.run.assert_called_once()
        return result, build, assets

    def test_failed_contract_preserves_candidate_and_receipt_without_retry_or_engineering(self):
        result, build, assets = self.execute(valid=False)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("", result["structuredGenerationResultError"])
        self.assertTrue(Path(result["customerWorkspace"], "pom.xml").is_file())
        self.assertEqual(result["customerSourceHash"], boundary.tree_hash(result["customerWorkspace"]))
        self.assertEqual("generationContractPreflight", result["firstBlocker"]["check"])
        self.assertEqual("CUSTOMER_CODE", result["findings"][0]["failureOwner"])
        self.assertTrue(result["findings"][0]["repairable"])
        self.assertEqual(contract_identity(), result["generationContract"])
        self.assertEqual("NOT_RUN",result["backendBuild"]["status"])
        self.assertFalse(Path(result["customerWorkspace"]).parent.joinpath(".customer-stage6-budget.json").exists())
        build.assert_not_called()
        assets.assert_not_called()

    def test_structural_pass_does_not_imply_engineering_pass(self):
        result, _, _ = self.execute(backend="FAIL")
        self.assertEqual("PASS", result["generationContractPreflight"]["status"])
        self.assertEqual("FAIL", result["status"])

    def test_canonical_runner_preserves_source_when_structural_contract_fails(self):
        from types import SimpleNamespace
        from canonical_runner import CanonicalRunner
        result, _, _ = self.execute(valid=False)
        runner = SimpleNamespace(services=SimpleNamespace(generate=Mock(return_value=result)), write=Mock(),
            config={"runId":"fixture"}, destination={"customerRoot":str(self.root / "customers")})
        materialized = CanonicalRunner.generation(runner, {"GENERATION_PROMPT":{"manifest":{
            "generationContract":contract_identity(), "hashes":{"compiledGenerationPromptHash":"a"*64}}}})
        self.assertEqual(result["customerWorkspace"],materialized["CUSTOMER_SOURCE"]["path"])
        self.assertEqual("DEGRADED",materialized["ENGINEERING_RESULT"].status)
        self.assertEqual("FAIL",materialized["ENGINEERING_RESULT"].value["status"])

    def test_engineering_pass_is_not_acceptance_pass(self):
        result, _, _ = self.execute()
        self.assertEqual("PASS_TO_BLACK_BOX_VALIDATION", result["status"])
        self.assertFalse(result["businessAcceptanceExecuted"])
        self.assertNotIn("acceptancePassed", result)

    def test_revalidation_checks_frozen_contract_before_builds(self):
        (self.customer / "backend/pom.xml").unlink()
        with patch.object(boundary,"verify_backend_build") as build, patch.object(boundary,"check_assets") as assets:
            checks = verify_engineering(self.customer,"fixture",3,generation_contract=contract_identity())
        self.assertEqual("FAIL", checks["generationContractPreflight"]["status"])
        build.assert_not_called()
        assets.assert_not_called()

    def test_new_contract_requires_fresh_production_output_not_just_exit_zero(self):
        (self.customer / "frontend/node_modules").mkdir()
        dist = self.customer / "frontend/dist"
        dist.mkdir()
        (dist / "index.html").write_text("stale output")
        with patch.object(boundary,"run_command",return_value={"status":"PASS","exitCode":0}):
            result = boundary.verify_frontend_build(self.customer,generation_contract=contract_identity())
        self.assertEqual("FAIL",result["status"])
        self.assertFalse((dist / "index.html").exists())

    def test_new_contract_records_real_fresh_output(self):
        (self.customer / "frontend/node_modules").mkdir()
        def build(command, cwd, timeout):
            self.assertEqual(["npm","run","build"],command)
            (cwd / "dist").mkdir()
            (cwd / "dist/index.html").write_text("<html>new production build</html>")
            return {"status":"PASS","exitCode":0}
        with patch.object(boundary,"run_command",side_effect=build):
            result = boundary.verify_frontend_build(self.customer,generation_contract=contract_identity())
        self.assertEqual("PASS",result["status"])
        self.assertEqual(CONTRACT["frontendOutput"],result["productionArtifact"]["path"])


if __name__ == "__main__":
    unittest.main()
