import dataclasses
import json
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artifact_contract import Artifact, Capability, ArtifactGraph, ArtifactStore, ContractError, ArtifactUnavailable, Materialized
from canonical_runner import CanonicalRunner, file_value, object_value, validation_value
from canonical_services import NativeServices, copy_source, package_with_findings
from freeze import file_hash
from generation.provider import boundary
from semantic_fixture import use_recorded_semantics


class FixtureServices(NativeServices):
    """Only external execution is mocked; intake/compiler/prompt/graph stay native."""
    def __init__(self):
        self.calls = []
        self.fail_author = False
        self.bad_result = False
        self.degraded = False
        self.generator_status_failed = False

    def preflight(self, destination):
        pass  # Deterministic fixtures use disposable temporary customer roots.

    def generate(self, runner, prompt):
        self.calls.append("generate")
        customer = boundary.prepare_customer_workspace(runner.config["runId"], Path(runner.destination["customerRoot"]))
        (customer / "README.md").write_text("# Fixture\nDemo bootstrap uses documented accounts.\n")
        result = {"schemaVersion": 1, "status": "GENERATED", "customerWorkspace": str(customer),
            "compiledPromptHash": prompt["manifest"]["hashes"]["compiledGenerationPromptHash"],
            "backendBuild": "PASS", "frontendBuild": "PASS", "runtimeStartup": "PASS",
            "customerTests": {"status": "NOT_PRESENT", "count": 0}, "generatedFilesSummary": ["README.md"], "unresolvedGenerationIssues": []}
        (customer / "generation-result.json").write_text(json.dumps({} if self.bad_result else result))
        return {"status": "FAIL" if self.generator_status_failed else ("COMPLETED_WITH_FINDINGS" if self.degraded else "PASS_TO_BLACK_BOX_VALIDATION"),
            "invocation": {"status": "PASS"}, "customerWorkspace": str(customer)}

    def early_repair(self, runner, result, context):
        self.calls.append("early-repair")
        return {"status": "PASS", "degraded": self.degraded, "rounds": []}

    def interface(self, runner, customer):
        self.calls.append("interface")
        return {"customerWorkspace": str(customer), "sourceHash": boundary.tree_hash(customer),
            "sourceEvidence": [{"path": "README.md", "sha256": file_hash(customer / "README.md")}],
            "runtime": {"backendService": "api", "backendPort": 8080, "frontendService": "web", "frontendPort": 80}}

    def author(self, runner, prompt, snapshot):
        self.calls.append("author")
        content = Path(prompt["path"]).read_text()
        assert "FROZEN INPUTS" in content and "CUSTOMER INTERFACE EVIDENCE" in content
        if self.fail_author:
            raise ArtifactUnavailable("AUTHORED_BINDINGS", "Recorded provider failure", "PROVIDER")
        return runner.write("bindings/source/bindings.cjs", "module.exports = {};\n", text=True)

    def freeze(self, runner, inputs):
        self.calls.append("freeze")
        paths = {key: runner.write("bindings/source/" + key + ".json", {"fixture": True})["path"]
                 for key in ("backendAdapter", "browserAdapter", "visualAdapter", "stateIsolation")}
        return {"receipt": {"status": "PASS"}, "paths": paths}

    def check_context(self, runner, context):
        self.calls.append("context")
        for key in ("plan", "coverageMatrix", "freezeManifest", "backendAdapter", "browserAdapter", "visualAdapter", "stateIsolation", "visualRules"):
            assert Path(context[key]).is_file()

    def validate(self, runner, customer, context):
        self.calls.append("acceptance")
        return {"status": "PASS", "findings": [], "sourceHashVerified": True, "acceptanceImmutabilityVerified": True,
                "sourceHash": boundary.tree_hash(customer), **{key: {"status": "PASS"} for key in ("build", "runtime", "stage3", "stage4", "stage5")}}

    def repair(self, runner, customer, context):
        self.calls.append("repair")
        return {"status": "PASS", "rounds": []}

    def deliver(self, runner, context, snapshot):
        self.calls.append("delivery")
        return {"status": "PASS" if snapshot["accepted"] else "COMPLETED_WITH_FINDINGS",
                "deliveryProduced": True, "deliveryFullyVerified": snapshot["accepted"],
                "deliveryVerdict": "VERIFIED" if snapshot["accepted"] else "NOT_ESTABLISHED"}


class CanonicalRunnerTests(unittest.TestCase):
    def setUp(self):
        use_recorded_semantics(self)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.requirements = self.root / "requirements.md"
        self.requirements.write_text("Staff can create a service request.\n")
        self.services = FixtureServices()
        self.runner = CanonicalRunner(self.requirements, {"runId": "minimal"},
            {"runDirectory": str(self.root / "evidence"), "customerRoot": str(self.root / "customers")}, self.services)
        self.runner.framework = self.root / "framework"
        self.runner.framework.mkdir()

    def test_persisted_canonical_receipts_survive_runner_restart(self):
        from canonical_provenance import CanonicalProvenance
        result = self.runner.run()
        self.assertEqual('PASS', result['status'])
        calls = list(self.services.calls)
        persisted = CanonicalProvenance(self.runner.output / 'provenance', 'minimal', self.runner.graph)
        plan = persisted.classify(self.runner.roots())
        self.assertEqual([], plan['requiredStages'], plan)
        self.assertFalse(plan['providerMayBeRequired'])
        self.assertEqual(calls, self.services.calls)

    def test_persisted_proof_drift_plans_authoring_before_execution(self):
        from canonical_provenance import CanonicalProvenance
        import canonical_provenance
        self.runner.run()
        original = canonical_provenance.artifact_contract
        def changed(key, producer, validator):
            return 'proof-v2' if key == 'AUTHORED_BINDINGS' else original(key, producer, validator)
        calls = list(self.services.calls)
        with patch.object(canonical_provenance, 'artifact_contract', side_effect=changed):
            plan = CanonicalProvenance(self.runner.output / 'provenance', 'minimal', self.runner.graph).classify(self.runner.roots())
        self.assertEqual('BindingAuthor', plan['earliestRequiredStage'])
        self.assertFalse(plan['customerGenerationRequired'])
        self.assertEqual(calls, self.services.calls)

    def test_report_publication_interruption_reuses_native_evidence(self):
        from canonical_provenance import CanonicalProvenance
        self.runner.run()
        calls = list(self.services.calls)
        (self.runner.output / 'provenance/FinalReportMaterializer/commit.json').unlink()
        restarted = CanonicalProvenance(self.runner.output / 'provenance', 'minimal', self.runner.graph)
        result = restarted.publish_report(self.runner.roots(), self.root / 'reconstructed-result.json')
        self.assertEqual('PASS', result['status'])
        self.assertEqual(calls, self.services.calls)
        self.assertTrue(result['reconstructedFrom'])

    def test_frozen_resolved_requirement_file_drift_is_rejected(self):
        from canonical_provenance import CanonicalProvenance
        self.runner.run()
        path = self.runner.output / 'stage1/resolved-requirements.json'
        path.write_text('{}')
        result = CanonicalProvenance(self.runner.output / 'provenance', 'minimal', self.runner.graph).classify(self.runner.roots())
        self.assertEqual('STALE', result['artifacts']['ACCEPTANCE']['classification'])

    def start_store(self):
        self.runner.preflight()
        self.runner.output.mkdir()
        self.runner.protect(self.requirements)
        self.runner.framework_hash = boundary.tree_hash(self.runner.framework)
        self.runner.store = ArtifactStore(self.runner.graph, self.runner.roots(), self.runner.output / "trace.json")
        return self.runner.store

    def test_minimal_runner_reaches_delivery_without_manual_artifacts(self):
        result = self.runner.run()
        self.assertEqual("PASS", result["status"], result)
        self.assertEqual(["generate", "early-repair", "interface", "author", "freeze", "context", "acceptance", "repair", "delivery"], self.services.calls)
        self.assertTrue((self.runner.output / "canonical-result.json").is_file())

    def test_failed_repair_retains_initial_execution_as_history_not_final_acceptance(self):
        with patch.object(self.services, 'repair', side_effect=ArtifactUnavailable('REPAIR_RESULT', 'Provider missing result', 'PROVIDER')):
            result = self.runner.run()
        self.assertEqual('PASS', result['results']['ACCEPTANCE_RESULT']['stage3']['status'])
        self.assertEqual('BLOCKED', result['results']['FINAL_ACCEPTANCE']['status'])
        self.assertFalse(result['results']['DELIVERY_RESULT']['deliveryFullyVerified'])
        self.assertIn('delivery', self.services.calls)

    def test_v4_input_scope_omission_is_automatically_materialized(self):
        store = self.start_store()
        store.require("GENERATION_PROMPT")
        self.assertEqual("READY", store.states["INPUT_SCOPE"]["status"])
        self.assertEqual("IntakeMaterializer", store.states["INPUT_SCOPE"]["producer"])
        self.assertIn("inputScope", Path(store.values["GENERATION_PROMPT"]["paths"]["promptPath"]).read_text())

    def test_v4_adapter_prompt_omission_is_automatically_materialized(self):
        store = self.start_store()
        store.require("AUTHORED_BINDINGS")
        self.assertEqual("READY", store.states["ADAPTER_AUTHORING_PROMPT"]["status"])
        self.assertEqual(["generate", "early-repair", "interface", "author"], self.services.calls)

    def test_authoring_dependency_contract_is_frozen_before_author_boundary(self):
        store = self.start_store()
        store.require("ADAPTER_AUTHORING_PROMPT")
        contract = self.runner.output / 'bindings/authoring-contract.json'
        self.assertEqual(json.loads(contract.read_text()), store.values['ADAPTER_AUTHORING_PROMPT']['dependencyContract'])
        self.assertIn(str(contract), self.runner.protected)
        prompt = Path(store.values['ADAPTER_AUTHORING_PROMPT']['path']).read_text()
        self.assertIn(str(contract), prompt)
        self.assertIn(self.runner.protected[str(contract)], prompt)
        self.assertNotIn('author', self.services.calls)

    def test_post_generation_content_is_lazy_not_placeholder(self):
        self.runner.preflight()
        self.assertFalse(self.runner.output.exists())
        store = self.start_store()
        self.assertEqual("NOT_READY", store.states["ADAPTER_AUTHORING_PROMPT"]["status"])
        self.assertFalse((self.runner.output / "bindings").exists())
        store.require("ADAPTER_AUTHORING_PROMPT")
        self.assertEqual("READY", store.states["CUSTOMER_INTERFACE_MANIFEST"]["status"])

    def test_missing_producer_fails_before_expensive_generation(self):
        self.runner.graph.capabilities = [c for c in self.runner.graph.capabilities if c.id != "AdapterPromptMaterializer"]
        with self.assertRaisesRegex(ContractError, "exactly one producer"):
            self.runner.run()
        self.assertEqual([], self.services.calls)
        self.assertFalse(self.runner.output.exists())

    def test_native_destination_fails_before_compilation_or_generation(self):
        self.runner.services = NativeServices()
        with patch.object(self.runner.services, "compile") as compile_stage:
            with self.assertRaisesRegex(ContractError, "approved customer root"):
                self.runner.run()
            compile_stage.assert_not_called()
        self.assertFalse(self.runner.output.exists())

    def test_requiring_artifact_twice_does_not_repeat_providers(self):
        store = self.start_store()
        store.require("AUTHORED_BINDINGS")
        store.require("AUTHORED_BINDINGS")
        self.assertEqual(1, self.services.calls.count("generate"))
        self.assertEqual(1, self.services.calls.count("author"))
        trace = json.loads(store.trace_path.read_text())
        self.assertTrue(trace["artifacts"]["ADAPTER_AUTHORING_PROMPT"]["materializedAt"])
        self.assertEqual(str(self.requirements), trace["artifacts"]["RAW_REQUIREMENTS"]["path"])

    def test_invalid_canonical_generation_result_never_reaches_interface(self):
        self.services.bad_result = True
        result = self.runner.run()
        self.assertEqual("BLOCKED", result["status"])
        self.assertNotIn("interface", self.services.calls)
        self.assertEqual("FAILED", self.runner.store.states["CUSTOMER_SOURCE"]["status"])

    def test_independent_delivery_continues_after_binding_failure(self):
        self.services.fail_author = True
        result = self.runner.run()
        self.assertEqual("COMPLETED_WITH_FINDINGS", result["status"])
        self.assertIn("delivery", self.services.calls)
        self.assertNotIn("acceptance", self.services.calls)
        self.assertFalse(result["results"]["DELIVERY_RESULT"]["deliveryFullyVerified"])

    def test_degraded_engineering_is_not_erased_by_acceptance_pass(self):
        self.services.degraded = True
        result = self.runner.run()
        self.assertEqual("COMPLETED_WITH_FINDINGS", result["status"])
        self.assertEqual("DEGRADED", self.runner.store.states["ENGINEERING_RESULT"]["status"])
        self.assertIn("acceptance", self.services.calls)

    def test_generator_failed_status_with_coherent_source_still_reaches_independent_validation(self):
        self.services.generator_status_failed = True
        result = self.runner.run()
        self.assertEqual("COMPLETED_WITH_FINDINGS", result["status"])
        self.assertEqual("READY", self.runner.store.states["CUSTOMER_SOURCE"]["status"])
        self.assertIn("acceptance", self.services.calls)

    def test_provider_success_timeout_receipt_materializes_existing_candidate(self):
        original = self.services.generate
        def generated(runner, prompt):
            result = original(runner, prompt)
            customer = Path(result['customerWorkspace'])
            frontend = customer / 'frontend'
            (frontend / 'node_modules').mkdir(parents=True)
            (frontend / 'package.json').write_text(json.dumps({'scripts': {'build': 'vite'}}))
            before = boundary.tree_hash(customer)
            with patch.object(boundary.subprocess, 'run', side_effect=subprocess.TimeoutExpired(
                    ['npm', 'run', 'build'], 300, output=b'VITE ready\n')):
                result['frontendBuild'] = boundary.verify_frontend_build(customer)
            result.update(status='FAIL', customerSourceHash=before)
            self.assertEqual(before, boundary.tree_hash(customer))
            return result
        self.services.generate = generated
        store = self.start_store()
        source = store.require('CUSTOMER_SOURCE')
        receipt = store.require('ENGINEERING_RESULT')
        self.assertEqual(['generate'], self.services.calls)
        self.assertEqual('READY', store.states['CUSTOMER_SOURCE']['status'])
        self.assertEqual('DEGRADED', store.states['ENGINEERING_RESULT']['status'])
        self.assertEqual('FAIL', receipt['status'])
        self.assertEqual('TIMEOUT', receipt['frontendBuild']['status'])
        self.assertEqual(receipt['customerSourceHash'], boundary.tree_hash(Path(source['path'])))
        self.assertEqual(receipt, json.loads((self.runner.output / 'generation/independent-engineering-result.json').read_text()))

    def test_unsupported_receipt_binary_is_framework_owned_and_preserves_candidate(self):
        original = self.services.generate
        def generated(runner, prompt):
            return dict(original(runner, prompt), unexpectedBinary=b'\xff\x00')
        self.services.generate = generated
        store = self.start_store()
        with self.assertRaises(ArtifactUnavailable) as caught:
            store.require('CUSTOMER_SOURCE')
        self.assertEqual('FRAMEWORK', caught.exception.owner)
        self.assertIn('bytes is not JSON serializable', str(caught.exception))
        customer = boundary.planned_customer_workspace('minimal', self.root / 'customers')
        self.assertTrue((customer / 'README.md').is_file())
        self.assertTrue((customer / 'generation-result.json').is_file())
        self.assertEqual(['generate'], self.services.calls)

    def test_frozen_inputs_tamper_fails_before_adapter_author(self):
        store = self.start_store()
        store.require("ADAPTER_AUTHORING_PROMPT")
        Path(store.values["ADAPTER_AUTHORING_PROMPT"]["path"]).write_text("Changed")
        with self.assertRaises(ArtifactUnavailable):
            store.require("AUTHORED_BINDINGS")
        self.assertNotIn("author", self.services.calls)
        self.assertEqual("FAILED", store.states["ADAPTER_AUTHORING_PROMPT"]["status"])

    def test_source_identity_is_required_for_acceptance_pass(self):
        with self.assertRaises(ContractError):
            validation_value({"status": "PASS", "findings": []})

    def test_thin_campaign_has_no_internal_artifact_plumbing(self):
        import campaign_runner
        text = Path(campaign_runner.__file__).read_text()
        for forbidden in ("input-scope", "adapter-prompt", "revalidation-context", "delivery-context", "write_text", "mkdir"):
            self.assertNotIn(forbidden, text)
        with patch.object(campaign_runner, "run", return_value={"status": "PASS"}) as execute:
            campaign_runner.run_campaign([{"requirements": self.requirements, "configuration": {"runId": "only"}, "destination": {}}])
            execute.assert_called_once_with(self.requirements, {"runId": "only"}, {})

    def test_repair_budget_cannot_be_increased(self):
        self.runner.config["repairRounds"] = 3
        with self.assertRaises(ContractError):
            self.runner.preflight()

    def test_graph_introspection_contains_native_capability_contracts(self):
        graph = self.runner.graph.describe()
        self.assertEqual(18, len(graph["capabilities"]))
        self.assertEqual(3, len([a for a in graph["artifacts"] if a["external"]]))

    def test_native_generation_receives_compiled_prompt_and_frozen_inputs(self):
        store = self.start_store()
        prompt = store.require("GENERATION_PROMPT")
        with patch.object(boundary, "execute_stage2_generation", return_value={"status": "sent"}) as execute:
            NativeServices().generate(self.runner, prompt)
            args = execute.call_args.args
            self.assertEqual(prompt["paths"]["promptPath"], args[1])
            self.assertIn(store.values["INPUT_SCOPE"]["path"], args[3])
            self.assertIn(store.values["ASSUMPTIONS"]["path"], args[3])

    def test_native_interface_uses_real_source_and_compose_coordinates(self):
        customer = self.root / "inspect-source"
        customer.mkdir()
        (customer / "README.md").write_text("Demo account and actual endpoint documentation")
        (customer / "docker-compose.yml").write_text("services: {}")
        cache = customer / '.m2/repository/example/library.jar'
        cache.parent.mkdir(parents=True)
        cache.write_bytes(b'dependency cache, not customer source')
        config = {"services": {name: {"build": {"context": str(customer / layer)}, "ports": [{"target": port}]}
            for name, layer, port in (("api", "backend", 8080), ("web", "frontend", 80))}}
        with patch.object(boundary, "run_command", return_value={"status": "PASS", "stdout": json.dumps(config)}):
            value = NativeServices().interface(self.runner, customer)
        self.assertEqual(8080, value["runtime"]["backendPort"])
        self.assertEqual("docker-compose.yml", value["runtime"]["composeFile"])
        self.assertEqual(boundary.tree_hash(customer), value["sourceHash"])
        self.assertIn("README.md", [x["path"] for x in value["interfaceAndDemoAccountEvidence"]])
        self.assertNotIn('.m2/repository/example/library.jar', [x['path'] for x in value['sourceEvidence']])

    def test_native_execution_snapshot_excludes_cache_but_keeps_maven_project_inputs(self):
        customer = self.root / 'copy-source'
        config = customer / '.mvn/maven.config'
        config.parent.mkdir(parents=True)
        config.write_text('-Dfixture=true')
        cache = customer / '.m2/repository/library.jar'
        cache.parent.mkdir(parents=True)
        cache.write_bytes(b'dependency')
        target = self.root / 'copied-source'
        copy_source(customer, target)
        self.assertFalse((target / '.m2').exists())
        self.assertEqual(config.read_text(), (target / '.mvn/maven.config').read_text())
        self.assertEqual(boundary.tree_hash(customer), boundary.tree_hash(target))

    def test_large_interface_inventory_is_complete_but_not_inlined_in_adapter_prompt(self):
        store = self.start_store()
        customer = Path(store.require('ENGINEERED_SOURCE')['path'])
        folder = customer / 'records'
        folder.mkdir()
        for index in range(10000):
            (folder / ('reference-%05d.txt' % index)).write_text('source')
        original_interface = self.services.interface

        def interface(runner, source):
            value = original_interface(runner, source)
            value['sourceEvidence'] = [{'path': p.relative_to(source).as_posix(), 'sha256': file_hash(p)}
                                       for p in boundary.list_source_files(source)]
            return value

        with patch.object(self.services, 'interface', side_effect=interface):
            prompt = store.require('ADAPTER_AUTHORING_PROMPT')
        manifest = self.runner.output / 'interface/customer-interface.json'
        self.assertGreater(manifest.stat().st_size, 1048576)
        self.assertEqual(store.values['CUSTOMER_INTERFACE_MANIFEST'], json.loads(manifest.read_text()))
        text = Path(prompt['path']).read_text()
        self.assertLess(len(text), 100000)
        self.assertIn(str(manifest), text)
        self.assertIn(file_hash(manifest), text)
        self.assertIn(str(manifest), self.runner.protected)
        self.assertNotIn('reference-09999.txt', text)

    def test_interface_file_tamper_blocks_prompt_before_provider_execution(self):
        store = self.start_store()
        store.require('CUSTOMER_INTERFACE_MANIFEST')
        manifest = self.runner.output / 'interface/customer-interface.json'
        manifest.write_text('{"tampered":true}')
        with self.assertRaises(ArtifactUnavailable):
            store.require('ADAPTER_AUTHORING_PROMPT')
        self.assertNotIn('author', self.services.calls)

    def test_native_binding_provider_has_only_binding_directory_writable(self):
        store = self.start_store()
        prompt = store.require("ADAPTER_AUTHORING_PROMPT")
        snapshot = store.require("CUSTOMER_SOURCE_SNAPSHOT")
        def author(prompt_path, workspace, timeout):
            self.assertNotEqual(Path(snapshot["path"]), workspace)
            (workspace / "bindings.cjs").write_text("module.exports = {};\n")
            return {"status": "PASS"}
        with patch.object(boundary.CodexCliProvider, "run", side_effect=author):
            module = NativeServices().author(self.runner, prompt, snapshot)
        self.assertEqual("bindings.cjs", Path(module["path"]).name)

    def test_native_validation_uses_existing_real_revalidator(self):
        with patch("acceptance_revalidation.RealAcceptanceRevalidator") as native:
            NativeServices().validate(self.runner, self.root / "customer", self.root / "context.json")
            native.assert_called_once_with(self.root / "context.json", self.runner.framework)
            native.return_value.assert_called_once_with(self.root / "customer", self.runner.output / "initial-acceptance")

    def test_native_repair_keeps_budget_owner_gate_and_frozen_context(self):
        from findings import make_finding
        finding = make_finding("test", "STAGE_4", "CUSTOMER_UI", "expected", "actual", evidence={"recorded": True})
        with patch("repair.bounded_repair.run_bounded_repair", return_value={"status": "FAIL"}) as repair:
            context = {"findings": [finding], "initial": {"status": "FAIL"}, "revalidationContext": "frozen.json"}
            NativeServices().repair(self.runner, self.root / "customer", context)
            self.assertEqual(2, repair.call_args.kwargs["max_rounds"])
            self.assertEqual("frozen.json", repair.call_args.kwargs["revalidation_context"])
        context["findings"][0]["failureOwner"] = "FRAMEWORK"
        with patch("repair.bounded_repair.run_bounded_repair") as repair:
            result = NativeServices().repair(self.runner, self.root / "customer", context)
            repair.assert_not_called()
            self.assertEqual("BLOCKED", result["status"])

    def test_stale_final_acceptance_identity_cannot_be_delivered_as_pass(self):
        original = self.services.validate
        def stale(*args):
            return dict(original(*args), sourceHash="0" * 64)
        self.services.validate = stale
        result = self.runner.run()
        self.assertNotEqual("PASS", result["status"])
        self.assertNotIn("delivery", self.services.calls)

    def test_duplicate_run_is_rejected_without_second_generation(self):
        self.runner.run()
        with self.assertRaisesRegex(ContractError, "fresh run"):
            self.runner.run()
        self.assertEqual(1, self.services.calls.count("generate"))

    def test_framework_mutation_prevents_success_report(self):
        original = self.services.deliver
        def change(*args):
            (self.runner.framework / "changed.py").write_text("change = True\n")
            return original(*args)
        self.services.deliver = change
        with self.assertRaisesRegex(ArtifactUnavailable, "Framework changed"):
            self.runner.run()
        self.assertFalse((self.runner.output / "canonical-result.json").exists())

    def test_legitimate_repair_keeps_initial_interface_snapshot_historical(self):
        def repair(runner, customer, context):
            (customer / "README.md").write_text("Repaired demo instructions\n")
            final = self.services.validate(runner, customer, context["revalidationContext"])
            return {"status": "PASS", "rounds": [{"revalidation": final}]}
        self.services.repair = repair
        result = self.runner.run()
        self.assertEqual("PASS", result["status"], result)
        before = self.runner.store.values["CUSTOMER_INTERFACE_MANIFEST"]["sourceHash"]
        after = self.runner.store.values["FINAL_SOURCE_SNAPSHOT"]["sourceHash"]
        self.assertNotEqual(before, after)

    def test_blocked_repair_cannot_be_hidden_by_passing_acceptance(self):
        self.services.repair = lambda *args: {"status": "BLOCKED", "rounds": []}
        result = self.runner.run()
        self.assertEqual("COMPLETED_WITH_FINDINGS", result["status"])
        self.assertFalse(result["results"]["DELIVERY_RESULT"]["deliveryFullyVerified"])
        self.assertFalse(self.runner.store.values["FINAL_SOURCE_SNAPSHOT"]["accepted"])

    def test_delivery_pass_requires_a_verified_produced_receipt(self):
        self.services.deliver = lambda *args: {"status": "PASS", "deliveryProduced": False, "deliveryFullyVerified": False}
        result = self.runner.run()
        self.assertNotEqual("PASS", result["status"])
        self.assertEqual("FAILED", self.runner.store.states["DELIVERY_RESULT"]["status"])

    def test_native_delivery_receives_authoritative_repair_receipt(self):
        self.services.deliver = NativeServices().deliver
        with patch("delivery.portable_delivery.create_portable_delivery", return_value={"status": "PASS", "evidenceRefs": {"archive": "recorded-fixture.zip"}}) as deliver:
            result = self.runner.run()
            self.assertEqual("PASS", result["status"])
            self.assertEqual("PASS", deliver.call_args.args[2]["stage6"]["status"])


class FindingsDeliveryTests(unittest.TestCase):
    def setUp(self):
        from delivery.portable_delivery import functional_source_hash
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.customer = self.root / "customer"
        self.customer.mkdir()
        (self.customer / "README.md").write_text("Docker install. Start frontend in browser. Stop with docker compose down.\n")
        self.snapshot = {"sourceHash": boundary.tree_hash(self.customer),
            "functionalSourceHash": functional_source_hash(self.customer), "accepted": False}

    def package(self, verifier):
        return package_with_findings(self.customer, self.root / "delivery", self.root / "restore", "test",
            self.snapshot, {"acceptance": {"status": "FAIL", "stage5": {"status": "FAIL"}}}, verifier)

    def eligible_context(self, owner="CUSTOMER_UI"):
        from findings import make_finding
        finding = make_finding("ui:missing", "STAGE_4", owner, "Required workflow is usable.",
                               "Required control is missing.", evidence={"fixture": True})
        acceptance = {"status": "FAIL", "findings": [finding], "sourceHashVerified": True,
                      "acceptanceImmutabilityVerified": True,
                      **{key: {"status": "FAIL" if key == "stage4" else "PASS"}
                         for key in ("build", "runtime", "stage3", "stage4", "stage5")}}
        repair = {"status": "REPAIR_BUDGET_EXHAUSTED", "repairBudgetExhausted": True,
                  "roundsExecuted": 2, "finalRemainingFindings": [finding]}
        return {"acceptance": acceptance, "repair": repair, "artifactFailures": {}}

    def test_real_archive_and_restore_never_promote_failed_acceptance(self):
        from delivery.portable_delivery import functional_source_hash
        def verify(restored, run_id, runtime):
            self.assertNotEqual(self.customer, restored)
            return {"backendBuild": {"status": "PASS"}, "frontendBuild": {"status": "PASS", "build": {"status": "PASS"}},
                    "runtime": {"status": "PASS", "backendReachable": True, "frontendReachable": True}}
        result = self.package(verify)
        self.assertTrue(result["deliveryProduced"], result)
        self.assertFalse(result["deliveryFullyVerified"])
        self.assertEqual("COMPLETED_WITH_FINDINGS", result["status"])
        self.assertEqual("NOT_ESTABLISHED", result["deliveryVerdict"])
        self.assertTrue(Path(result["archive"]).is_file())
        self.assertEqual(self.snapshot["functionalSourceHash"], functional_source_hash(result["restoredWorkspace"]))

    def test_exhausted_customer_repair_produces_truthful_unresolved_delivery(self):
        def verify(restored, run_id, runtime):
            return {"backendBuild": {"status": "PASS"},
                    "frontendBuild": {"verificationVersion": "frontend-verification-v1", "frontendExists": True,
                                      "status": "PASS", "frontendKind": "NPM", "buildStepApplicable": True,
                                      "buildStatus": "PASS"},
                    "runtime": {"status": "PASS", "backendReachable": True, "frontendReachable": True}}
        result = package_with_findings(self.customer, self.root / "delivery", self.root / "restore", "test",
            self.snapshot, self.eligible_context(), verify)
        self.assertEqual("UNRESOLVED", result["status"])
        self.assertEqual("UNRESOLVED", result["deliveryVerdict"])
        self.assertTrue(result["deliveryProduced"])
        self.assertFalse(result["deliveryFullyVerified"])
        self.assertTrue(result["restoreEngineeringPassed"])
        manifest = json.loads((self.root / "delivery" / "delivery-manifest.json").read_text())
        self.assertEqual("UNRESOLVED", manifest["deliveryVerdict"])
        self.assertEqual("ui:missing", result["unresolvedObligations"][0]["findingId"])

    def test_framework_finding_cannot_be_labeled_unresolved(self):
        def verify(restored, run_id, runtime):
            return {"backendBuild": {"status": "PASS"},
                    "frontendBuild": {"status": "PASS", "build": {"status": "PASS"}},
                    "runtime": {"status": "PASS", "backendReachable": True, "frontendReachable": True}}
        result = package_with_findings(self.customer, self.root / "delivery", self.root / "restore", "test",
            self.snapshot, self.eligible_context("FRAMEWORK"), verify)
        self.assertEqual("COMPLETED_WITH_FINDINGS", result["status"])
        self.assertEqual("NOT_ESTABLISHED", result["deliveryVerdict"])
        self.assertFalse(result["unresolvedEligibility"]["eligible"])

    def test_missing_canonical_validation_cannot_be_labeled_unresolved(self):
        context = self.eligible_context()
        context["acceptance"].pop("acceptanceImmutabilityVerified")
        verifier = lambda *args: {"backendBuild": {"status": "PASS"},
                                  "frontendBuild": {"status": "PASS", "build": {"status": "PASS"}},
                                  "runtime": {"status": "PASS", "backendReachable": True, "frontendReachable": True}}
        result = package_with_findings(self.customer, self.root / "delivery", self.root / "restore", "test",
            self.snapshot, context, verifier)
        self.assertEqual("COMPLETED_WITH_FINDINGS", result["status"])
        self.assertEqual("NOT_ESTABLISHED", result["deliveryVerdict"])
        self.assertFalse(result["unresolvedEligibility"]["eligible"])

    def test_provider_and_environment_findings_cannot_be_labeled_unresolved(self):
        verifier = lambda *args: {"backendBuild": {"status": "PASS"},
                                  "frontendBuild": {"status": "PASS", "build": {"status": "PASS"}},
                                  "runtime": {"status": "PASS", "backendReachable": True, "frontendReachable": True}}
        for owner in ("PROVIDER", "ENVIRONMENT"):
            with self.subTest(owner=owner):
                result = package_with_findings(self.customer, self.root / ("delivery-" + owner.lower()),
                    self.root / ("restore-" + owner.lower()), "test-" + owner.lower(), self.snapshot,
                    self.eligible_context(owner), verifier)
                self.assertEqual("NOT_ESTABLISHED", result["deliveryVerdict"])
                self.assertFalse(result["unresolvedEligibility"]["eligible"])

    def test_multiple_remaining_customer_findings_are_preserved(self):
        context = self.eligible_context()
        from findings import make_finding
        second = make_finding("api:missing", "STAGE_3", "CUSTOMER_CODE", "Required API works.",
                              "Required API is absent.", evidence={"fixture": True})
        context["acceptance"]["findings"].append(second)
        context["repair"]["finalRemainingFindings"].append(second)
        verifier = lambda *args: {"backendBuild": {"status": "PASS"},
                                  "frontendBuild": {"verificationVersion": "frontend-verification-v1", "frontendExists": True,
                                                     "status": "PASS", "frontendKind": "NPM", "buildStepApplicable": True,
                                                     "buildStatus": "PASS"},
                                  "runtime": {"status": "PASS", "backendReachable": True, "frontendReachable": True}}
        result = package_with_findings(self.customer, self.root / "delivery", self.root / "restore", "test",
            self.snapshot, context, verifier)
        self.assertEqual("UNRESOLVED", result["deliveryVerdict"])
        self.assertEqual({"ui:missing", "api:missing"},
                         {item["findingId"] for item in result["unresolvedObligations"]})

    def test_unsafe_secret_prevents_packaging(self):
        from delivery.portable_delivery import functional_source_hash
        (self.customer / "unsafe.txt").write_text("-----BEGIN PRIVATE KEY-----")
        self.snapshot["functionalSourceHash"] = functional_source_hash(self.customer)
        result = self.package(lambda *args: self.fail("Unsafe restore must not run"))
        self.assertEqual("BLOCKED", result["status"])
        self.assertFalse(result["deliveryProduced"])

    def test_restore_failure_preserves_produced_vs_verified_distinction(self):
        def fail(*args):
            raise OSError("Recorded runtime failure")
        result = self.package(fail)
        self.assertTrue(result["deliveryProduced"], result)
        self.assertFalse(result["deliveryFullyVerified"])
        self.assertEqual("BLOCKED", result["status"])


class ArtifactContractTests(unittest.TestCase):
    def graph(self, action=lambda x: {"value": {"valid": True}}):
        return ArtifactGraph([Artifact("root", object_value, True), Artifact("value", object_value)],
            [Capability("producer", ("root",), ("value",), action)], ("value",))

    def test_unknown_consumer_requirement(self):
        graph = self.graph()
        graph.capabilities[0] = dataclasses.replace(graph.capabilities[0], requires=("unknown",))
        with self.assertRaisesRegex(ContractError, "Unknown required"):
            graph.validate({"root": {"valid": True}})

    def test_two_authoritative_producers(self):
        graph = self.graph()
        graph.capabilities.append(dataclasses.replace(graph.capabilities[0], id="competitor"))
        with self.assertRaisesRegex(ContractError, "found 2"):
            graph.validate({"root": {"valid": True}})

    def test_cycle_is_explicit(self):
        graph = self.graph()
        graph.capabilities[0] = dataclasses.replace(graph.capabilities[0], requires=("value",))
        with self.assertRaisesRegex(ContractError, "Dependency cycle: value -> value"):
            graph.validate({"root": {"valid": True}})

    def test_missing_external_root(self):
        with self.assertRaisesRegex(ContractError, "Missing external root"):
            self.graph().validate({})

    def test_external_root_cannot_have_producer(self):
        graph = self.graph()
        graph.capabilities.append(Capability("root-maker", (), ("root",), lambda i: {}))
        with self.assertRaisesRegex(ContractError, "competing producer"):
            graph.validate({"root": {"valid": True}})

    def test_invalid_materialization_blocks_consumer_and_never_ready(self):
        graph = self.graph(lambda x: {"value": {}})
        with tempfile.TemporaryDirectory() as temp:
            store = ArtifactStore(graph, {"root": {"valid": True}}, Path(temp) / "trace.json")
            with self.assertRaises(ArtifactUnavailable):
                store.require("value")
            self.assertEqual("FAILED", store.states["value"]["status"])
            with self.assertRaises(ArtifactUnavailable):
                store.require("value")
            self.assertEqual(1, len(store.invocations))

    def test_atomic_multi_output_validation(self):
        graph = self.graph(lambda x: {"value": {"valid": True}, "other": {}})
        graph.artifacts.append(Artifact("other", object_value))
        graph.capabilities[0] = dataclasses.replace(graph.capabilities[0], produces=("value", "other"))
        with tempfile.TemporaryDirectory() as temp:
            store = ArtifactStore(graph, {"root": {"valid": True}}, Path(temp) / "trace.json")
            with self.assertRaises(ArtifactUnavailable):
                store.require("value")
            self.assertEqual("FAILED", store.states["value"]["status"])
            self.assertEqual("FAILED", store.states["other"]["status"])

    def test_degradable_contract_continues(self):
        graph = self.graph(lambda x: {"value": Materialized({"assets": "unavailable"}, "DEGRADED", "Recorded environment condition")})
        graph.artifacts[1] = dataclasses.replace(graph.artifacts[1], semantics="degradable")
        with tempfile.TemporaryDirectory() as temp:
            store = ArtifactStore(graph, {"root": {"valid": True}}, Path(temp) / "trace.json")
            self.assertEqual("unavailable", store.require("value")["assets"])
            self.assertEqual("DEGRADED", store.states["value"]["status"])

    def test_required_contract_cannot_silently_degrade(self):
        graph = self.graph(lambda x: {"value": Materialized({"valid": True}, "DEGRADED", "condition")})
        with tempfile.TemporaryDirectory() as temp:
            store = ArtifactStore(graph, {"root": {"valid": True}}, Path(temp) / "trace.json")
            with self.assertRaisesRegex(ArtifactUnavailable, "Undeclared degradation"):
                store.require("value")

    def test_empty_file_is_not_a_ready_artifact(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "empty"
            path.touch()
            with self.assertRaises(ContractError):
                file_value({"path": str(path), "sha256": file_hash(path)})


if __name__ == "__main__":
    unittest.main()
