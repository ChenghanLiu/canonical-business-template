import importlib.util
import copy
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
EXECUTOR_DIR = ROOT / "requirement-workflow" / "executor"
FIXTURES = EXECUTOR_DIR / "fixtures"
sys.path.insert(0, str(EXECUTOR_DIR))
spec = importlib.util.spec_from_file_location("conversion_executor", str(EXECUTOR_DIR / "conversion_executor.py"))
executor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(executor)


class ConversionExecutorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.source = self.base / "source-template"
        shutil.copytree(str(FIXTURES / "source-template"), str(self.source))
        self.output = self.base / "customer"
        self.run_dir = self.base / "run" / "p4"
        self.p1 = FIXTURES / "run" / "p1"
        self.p2 = FIXTURES / "run" / "p2"
        self.p3 = FIXTURES / "run" / "p3"

    def args(self, **overrides):
        data = {
            "source": str(self.source),
            "output": str(self.output),
            "build_spec": str(self.p3 / "customer-build-spec.yaml"),
            "product_plan": str(self.p3 / "product-plan.yaml"),
            "modules": str(self.p2 / "module-selection.yaml"),
            "role_matrix": str(self.p2 / "role-capability-matrix.yaml"),
            "extensions": str(self.p2 / "domain-extension-plan.yaml"),
            "p1_result": str(self.p1 / "requirement-result.yaml"),
            "mapping_result": str(self.p2 / "mapping-result.yaml"),
            "planning_result": str(self.p3 / "planning-result.yaml"),
            "run_dir": str(self.run_dir),
            "media_fixture_dir": str(ROOT / "demo-assets" / "catalog"),
            "media_fixture_file": "guided-service-session-cover.jpg",
            "media_provider_mode": "FIXTURE",
            "dry_run": False,
            "run_builds": False,
            "fail_operation": None,
            "json": False,
        }
        data.update(overrides)
        return Namespace(**data)

    def read(self, rel):
        return executor.read_structured(self.output / rel)

    def create_frontend_runtime_contract_target(self):
        target = self.base / "locale-runtime-target"
        (target / "frontend/src/locales").mkdir(parents=True)
        (target / ".env").write_text("SERVER_PORT=8093\n", encoding="utf-8")
        (target / ".env.example").write_text("SERVER_PORT=8093\nVITE_APP_LOCALE=en-US\n", encoding="utf-8")
        (target / "docker-compose.yml").write_text(
            "services:\n"
            "  frontend:\n"
            "    build:\n"
            "      context: ./frontend\n"
            "      args:\n"
            "        VITE_APP_LOCALE: ${VITE_APP_LOCALE:-en-US}\n",
            encoding="utf-8",
        )
        (target / "frontend/Dockerfile").write_text(
            "FROM node:22-alpine AS build\n"
            "ARG VITE_APP_LOCALE=\"en-US\"\n"
            "ENV VITE_APP_LOCALE=$VITE_APP_LOCALE\n",
            encoding="utf-8",
        )
        (target / "frontend/src/locales/index.ts").write_text(
            "export const appLocale = normalizeLocale(import.meta.env.VITE_APP_LOCALE)\n"
            "function normalizeLocale(value: unknown) {\n"
            "  return String(value || 'en-US').toLowerCase() === 'zh-cn' ? 'zh-CN' : 'en-US'\n"
            "}\n",
            encoding="utf-8",
        )
        return target

    def execute_ok(self, **overrides):
        result, plan, journal = executor.execute(self.args(**overrides))
        self.assertEqual("PASS", result["status"], result.get("findings"))
        return result, plan, journal

    def test_01_valid_fixture_creates_customer_project(self):
        result, plan, journal = self.execute_ok()
        self.assertTrue((self.output / "README.md").exists())
        self.assertEqual("P5", result["nextPhaseAllowed"])
        self.assertGreater(len(plan["operations"]), 10)
        self.assertGreater(len(journal["entries"]), 10)

    def test_02_chinese_locale_and_terminology_materialized(self):
        self.execute_ok()
        self.assertEqual("zh-CN", self.read("config/customer-locale.yaml")["primary"])
        terms = self.read("config/terminology.yaml")["terms"]
        self.assertTrue(any(item.get("customerTerm") == "设备" for item in terms))

    def test_02b_locale_materialization_updates_runtime_defaults_and_accounting(self):
        target = self.create_frontend_runtime_contract_target()
        plan = executor.read_structured(self.p3 / "product-plan.yaml")
        changed = executor.apply_locale_runtime_files(target, executor.frontend_locale_runtime_value(plan))
        self.assertEqual([".env", ".env.example", "docker-compose.yml", "frontend/Dockerfile", "frontend/src/locales/index.ts"], changed)
        result, _, _ = self.execute_ok()
        self.assertIn("VITE_APP_LOCALE=zh-CN", (target / ".env").read_text(encoding="utf-8"))
        self.assertIn("VITE_APP_LOCALE=zh-CN", (target / ".env.example").read_text(encoding="utf-8"))
        self.assertIn("VITE_APP_LOCALE: ${VITE_APP_LOCALE:-zh-CN}", (target / "docker-compose.yml").read_text(encoding="utf-8"))
        self.assertIn('ARG VITE_APP_LOCALE="zh-CN"', (target / "frontend/Dockerfile").read_text(encoding="utf-8"))
        self.assertIn("String(value || 'zh-CN')", (target / "frontend/src/locales/index.ts").read_text(encoding="utf-8"))
        evidence = result["policyMaterializationEvidence"]["localizationPrevention"]
        self.assertEqual("zh-CN", evidence["runtimeLocale"])
        self.assertEqual(0, evidence["unexpectedEnglishDefaultsUsed"])

    def test_02c_unsupported_locale_uses_bounded_catalog_fallback(self):
        plan = copy.deepcopy(executor.read_structured(self.p3 / "product-plan.yaml"))
        plan["locale"]["primary"] = "fr-FR"
        custom_plan = self.base / "product-plan-fr.yaml"
        executor.write_yaml(custom_plan, plan)
        result, _, _ = self.execute_ok(product_plan=str(custom_plan))
        evidence = result["policyMaterializationEvidence"]["localizationPrevention"]
        self.assertEqual("fr-FR", evidence["requestedLocale"])
        self.assertEqual("en-US", evidence["runtimeLocale"])
        self.assertEqual(1, evidence["genericFallbackLabelsUsed"])
        self.assertEqual(1, evidence["unexpectedEnglishDefaultsUsed"])

    def test_02d_template_responsive_primitives_are_mobile_safe_by_contract(self):
        css = (ROOT / "frontend/src/styles.css").read_text(encoding="utf-8")
        self.assertIn("grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr))", css)
        self.assertIn(".canvas > *, .admin-shell-v2 > * { min-width: 0; }", css)
        self.assertIn(".dashboard-tabs .el-tabs__nav-wrap", css)
        self.assertIn(".data-table-v2 { width: 100%; max-width: 100%; overflow-x: auto; }", css)
        self.assertIn(".row-between { flex-wrap: wrap; }", css)

    def test_03_role_isolation_preserves_admin_denial(self):
        self.execute_ok()
        matrix = self.read("config/role-capabilities.yaml")
        denied = [item for item in matrix["capabilities"] if item["role"] == "ADMIN" and item["polarity"] == "DENY"]
        self.assertEqual([], denied[0]["visibleSurfaces"])
        landings = self.read("config/role-landings.yaml")["roles"]
        self.assertTrue(any(item["id"] == "ADMIN" and item["landingRoute"] == "/admin/dashboard" for item in landings))

    def test_04_disabled_module_has_no_navigation_surface(self):
        self.execute_ok()
        navigation = self.read("config/navigation.yaml")["navigation"]
        text = str(navigation)
        self.assertNotIn("/reservations", text)
        self.assertNotIn("RESERVATION", text)

    def test_05_domain_extension_and_migration_materialized(self):
        self.execute_ok()
        self.assertTrue(any((self.output / "backend/src/main/resources/db/migration").glob("V*__calibration_asset.sql")))
        self.assertTrue((self.output / "backend/src/main/java/customer/domain/CalibrationAsset.java").exists())
        self.assertTrue((self.output / "backend/src/main/java/customer/repository/CalibrationAssetRepository.java").exists())
        self.assertTrue((self.output / "backend/src/main/java/customer/service/CalibrationAssetService.java").exists())
        self.assertTrue((self.output / "backend/src/main/java/customer/api/CalibrationAssetController.java").exists())
        self.assertTrue((self.output / "frontend/src/customer/CalibrationAssetDetail.vue").exists())
        self.assertTrue((self.output / "backend/src/test/java/customer/CalibrationAssetMaterializationTest.java").exists())

    def test_06_ui_dna_materialized_from_maintained_config(self):
        self.execute_ok()
        ui = self.read("config/ui-dna.yaml")
        self.assertEqual("SCIENTIFIC_INSTITUTIONAL", ui["preset"])
        self.assertEqual("SCIENTIFIC_BLUE", ui["palette"])

    def test_07_media_fixture_copied_with_provenance_and_no_synthetic_images(self):
        self.execute_ok()
        media = self.read("config/demo-media-provenance.yaml")
        self.assertEqual(0, media["generatedSyntheticImages"])
        self.assertFalse(media["items"][0]["generatedSynthetic"])
        self.assertFalse(media["items"][0]["runtimeHotlink"])
        self.assertTrue((self.output / media["items"][0]["path"]).exists())

    def test_08_analytics_fixture_has_no_hard_coded_frontend_dataset(self):
        self.execute_ok()
        analytics = self.read("config/analytics.yaml")
        self.assertEqual(0, analytics["hardcodedChartDatasets"])
        self.assertEqual("utilization", analytics["charts"][0]["id"])

    def test_09_unsafe_output_equal_source_rejected(self):
        result, _, _ = executor.execute(self.args(output=str(self.source)))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("EXECUTION_OUTPUT_UNSAFE", {item["code"] for item in result["findings"]})

    def test_10_existing_non_empty_output_rejected(self):
        self.output.mkdir()
        (self.output / "existing.txt").write_text("occupied", encoding="utf-8")
        result, _, _ = executor.execute(self.args())
        self.assertEqual("FAIL", result["status"])
        self.assertIn("EXECUTION_OUTPUT_UNSAFE", {item["code"] for item in result["findings"]})

    def test_11_upstream_non_pass_rejected(self):
        bad = self.base / "bad-planning-result.yaml"
        executor.write_yaml(bad, {"schemaVersion": 1, "status": "FAIL", "findings": []})
        result, _, _ = executor.execute(self.args(planning_result=str(bad)))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("EXECUTION_UPSTREAM_NOT_PASS", {item["code"] for item in result["findings"]})

    def test_12_build_spec_product_plan_conflict_rejected(self):
        bad = self.base / "bad-build-spec.yaml"
        data = copy.deepcopy(executor.read_structured(self.p3 / "customer-build-spec.yaml"))
        data["uiDna"]["preset"] = "WARM_MARKETPLACE"
        executor.write_yaml(bad, data)
        result, _, _ = executor.execute(self.args(build_spec=str(bad)))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("EXECUTION_SPEC_CONFLICT", {item["code"] for item in result["findings"]})

    def test_13_source_immutability_preserved(self):
        before = executor.file_hashes(self.source)
        result, _, _ = self.execute_ok()
        after = executor.file_hashes(self.source)
        self.assertTrue(result["sourceUnchanged"])
        self.assertEqual(before, after)

    def test_14_dry_run_writes_artifacts_but_no_project(self):
        result, plan, journal = executor.execute(self.args(dry_run=True))
        self.assertEqual("PASS", result["status"])
        self.assertFalse(self.output.exists())
        self.assertTrue((self.run_dir / "execution-plan.yaml").exists())
        self.assertEqual([], journal["entries"])
        self.assertTrue(plan["dryRun"])

    def test_15_injected_failure_stops_with_controlled_error(self):
        result, _, journal = executor.execute(self.args(fail_operation="APPLY_LOCALE"))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("EXECUTION_OPERATION_FAILED", {item["code"] for item in result["findings"]})
        self.assertEqual("FAIL", journal["entries"][-1]["status"])

    def test_16_operation_handlers_are_idempotent_for_config_files(self):
        self.execute_ok()
        first = self.read("config/navigation.yaml")
        context = {
            "source": self.source,
            "output": self.output,
            "spec": executor.read_structured(self.p3 / "customer-build-spec.yaml"),
            "productPlan": executor.read_structured(self.p3 / "product-plan.yaml"),
            "modules": executor.read_structured(self.p2 / "module-selection.yaml"),
            "roleMatrix": executor.read_structured(self.p2 / "role-capability-matrix.yaml"),
            "extensions": executor.read_structured(self.p2 / "domain-extension-plan.yaml"),
            "mediaProvider": executor.FixtureMediaProvider(ROOT / "demo-assets" / "catalog"),
            "mediaFixtureFile": "guided-service-session-cover.jpg",
            "codeGenerationProvider": executor.NoopCodeGenerationProvider(),
        }
        operation = {"id": "OP-X", "type": "CONFIGURE_NAVIGATION", "traceability": {"sourceArtifactRefs": ["test"]}}
        executor.apply_operation(operation, context)
        self.assertEqual(first, self.read("config/navigation.yaml"))

    def test_17_workflow_validator_accepts_p4_artifacts(self):
        self.execute_ok()
        validator_path = ROOT / "requirement-workflow" / "tools" / "validate_workflow_artifacts.py"
        spec = importlib.util.spec_from_file_location("validate_workflow_artifacts", str(validator_path))
        validator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(validator)
        findings = validator.validate_p4_directory(ROOT, self.run_dir)
        self.assertEqual([], findings)

    def test_18_execution_plan_contains_all_requested_operation_categories(self):
        _, plan, _ = self.execute_ok()
        for operation_type in executor.OPERATION_TYPES:
            self.assertIn(operation_type, plan["operationCategories"])

    def test_19_media_change_does_not_change_business_fields(self):
        self.execute_ok()
        modules_before = self.read("config/modules.yaml")
        roles_before = self.read("config/role-landings.yaml")
        media_operation = {
            "id": "OP-MEDIA",
            "type": "ACQUIRE_DEMO_MEDIA",
            "traceability": {"sourceArtifactRefs": ["product-plan.yaml"]},
        }
        context = {
            "source": self.source,
            "output": self.output,
            "spec": executor.read_structured(self.p3 / "customer-build-spec.yaml"),
            "productPlan": executor.read_structured(self.p3 / "product-plan.yaml"),
            "modules": executor.read_structured(self.p2 / "module-selection.yaml"),
            "roleMatrix": executor.read_structured(self.p2 / "role-capability-matrix.yaml"),
            "extensions": executor.read_structured(self.p2 / "domain-extension-plan.yaml"),
            "mediaProvider": executor.FixtureMediaProvider(ROOT / "demo-assets" / "catalog"),
            "mediaFixtureFile": "guided-service-session-cover.jpg",
            "codeGenerationProvider": executor.NoopCodeGenerationProvider(),
        }
        executor.apply_operation(media_operation, context)
        self.assertEqual(modules_before, self.read("config/modules.yaml"))
        self.assertEqual(roles_before, self.read("config/role-landings.yaml"))

    def dry_plan(self):
        result, plan, _ = executor.execute(self.args(dry_run=True))
        self.assertEqual("PASS", result["status"], result.get("findings"))
        return result, plan

    def operation_types(self, plan):
        return [item["type"] for item in plan["operations"]]

    def test_20_supporting_entity_expands_to_concrete_operations(self):
        _, plan = self.dry_plan()
        ops = [op for op in plan["operations"] if op.get("conceptKind") == "CUSTOMER_SUPPORTING_ENTITY"]
        self.assertGreater(len(ops), 5)
        self.assertIn("MATERIALIZE_DB_SCHEMA", {op["type"] for op in ops})

    def test_21_domain_extension_expands_to_concrete_operations(self):
        _, plan = self.dry_plan()
        ops = [op for op in plan["operations"] if op.get("conceptKind") == "DOMAIN_EXTENSION"]
        self.assertGreater(len(ops), 5)
        self.assertIn("INTEGRATE_PARENT_EXTENSION", {op["type"] for op in ops})

    def test_22_descriptor_only_plan_rejected(self):
        _, plan = self.dry_plan()
        plan["operations"] = [{"id": "OP-X", "type": "MATERIALIZE_SUPPORTING_ENTITY", "target": "x.yaml", "conceptId": plan["materializationIr"]["supportingEntities"][0]["id"], "runtimeMaterialization": True, "layer": "DESCRIPTOR"}]
        findings = executor.validate_materialization_plan(plan)
        self.assertIn("DESCRIPTOR_ONLY_MATERIALIZATION_PLAN", {item["code"] for item in findings})

    def test_23_placeholder_migration_rejected(self):
        concept = {"tableName": "x", "fields": [], "kind": "CUSTOMER_SUPPORTING_ENTITY", "ownershipModel": "OWN"}
        self.assertFalse(executor.migration_sql(concept).strip().startswith("--"))

    def test_24_db_schema_operation_generated(self):
        _, plan = self.dry_plan()
        self.assertIn("MATERIALIZE_DB_SCHEMA", self.operation_types(plan))

    def test_25_backend_model_operation_generated(self):
        _, plan = self.dry_plan()
        self.assertIn("MATERIALIZE_BACKEND_MODEL", self.operation_types(plan))

    def test_26_repository_operation_generated(self):
        _, plan = self.dry_plan()
        self.assertIn("MATERIALIZE_REPOSITORY", self.operation_types(plan))

    def test_27_ownership_operation_generated(self):
        _, plan = self.dry_plan()
        self.assertIn("MATERIALIZE_AUTHORIZATION", self.operation_types(plan))

    def test_28_api_operation_generated(self):
        _, plan = self.dry_plan()
        self.assertIn("MATERIALIZE_API", self.operation_types(plan))

    def test_29_frontend_list_form_generated_when_required(self):
        _, plan = self.dry_plan()
        types = set(self.operation_types(plan))
        self.assertIn("MATERIALIZE_FRONTEND_LIST", types)
        self.assertIn("MATERIALIZE_FRONTEND_FORM", types)

    def test_30_selector_integration_generated(self):
        _, plan = self.dry_plan()
        self.assertIn("MATERIALIZE_SELECTOR", self.operation_types(plan))

    def test_31_demo_seed_operation_generated(self):
        _, plan = self.dry_plan()
        self.assertIn("MATERIALIZE_DEMO_SEED", self.operation_types(plan))

    def test_32_tests_operation_generated(self):
        _, plan = self.dry_plan()
        self.assertIn("MATERIALIZE_TESTS", self.operation_types(plan))

    def test_33_operation_dependency_ordering(self):
        _, plan = self.dry_plan()
        model = next(op for op in plan["operations"] if op["type"] == "MATERIALIZE_BACKEND_MODEL")
        self.assertTrue(model["dependsOn"])

    def test_34_failed_db_operation_blocks_dependent_model_api(self):
        result, _, journal = executor.execute(self.args(fail_operation="MATERIALIZE_DB_SCHEMA"))
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(any(entry["status"] == "FAIL" for entry in journal["entries"]))

    def test_35_logical_types_mapped_deterministically(self):
        self.assertEqual("varchar(255)", executor.type_mapping({"type": "String"})["sql"])
        self.assertEqual("LocalDate", executor.type_mapping({"type": "DATE"})["java"])

    def test_36_relations_mapped_deterministically(self):
        _, plan = self.dry_plan()
        extension = plan["materializationIr"]["domainExtensions"][0]
        self.assertEqual("ONE_TO_ONE_TYPED_EXTENSION", extension["relationshipStyle"])

    def test_37_own_authorization_pattern(self):
        concept = {"technicalName": "Vehicle", "ownershipModel": "OWN"}
        self.assertIn("principal required for owned data", executor.authorization_code(concept))

    def test_38_assigned_authorization_pattern(self):
        concept = {"technicalName": "WorkDetail", "ownershipModel": "ASSIGNED"}
        self.assertIn("principal required for assigned data", executor.authorization_code(concept))

    def test_39_unsupported_ownership_blocks(self):
        concept = {"technicalName": "X", "ownershipModel": "UNKNOWN"}
        self.assertIn("unsupported ownership model", executor.authorization_code(concept))

    def test_40_extension_parent_relation_generated(self):
        _, plan = self.dry_plan()
        op = next(op for op in plan["operations"] if op["type"] == "INTEGRATE_PARENT_EXTENSION")
        self.assertEqual("DOMAIN_EXTENSION", op["conceptKind"])

    def test_41_extension_does_not_duplicate_lifecycle(self):
        _, plan = self.dry_plan()
        extension = plan["materializationIr"]["domainExtensions"][0]
        self.assertIn("lifecycleOwnership", extension)
        self.assertNotIn("LifecycleEngine", str(plan))

    def test_42_supporting_entity_materialization_coverage(self):
        result, _ = self.dry_plan()
        self.assertEqual(1.0, result["supportingEntityMaterializationCoverage"])

    def test_43_domain_extension_materialization_coverage(self):
        result, _ = self.dry_plan()
        self.assertEqual(1.0, result["domainExtensionMaterializationCoverage"])

    def test_44_materialization_level_true(self):
        result, _ = self.dry_plan()
        self.assertEqual("TRUE_MATERIALIZER", result["projectedMaterializationLevel"])
        self.assertNotEqual("TRUE_MATERIALIZER", result["materializationLevel"])

    def test_45_materialization_level_partial(self):
        _, plan = self.dry_plan()
        plan["materializationIr"]["domainExtensions"].append({"id": "missing", "layers": ["DB_SCHEMA"], "kind": "DOMAIN_EXTENSION"})
        metrics = executor.materialization_metrics(dict(plan, dryRun=True))
        self.assertEqual("PARTIAL_MATERIALIZER", metrics["materializationLevel"])

    def test_46_materialization_level_execution_framework_only(self):
        _, plan = self.dry_plan()
        plan["operations"] = []
        metrics = executor.materialization_metrics(dict(plan, dryRun=True))
        self.assertEqual("EXECUTION_FRAMEWORK_ONLY", metrics["projectedMaterializationLevel"])

    def test_47_bounded_codegen_scope_enforcement(self):
        with self.assertRaises(RuntimeError):
            executor.safe_runtime_target(self.output, "../bad.txt")

    def test_48_target_path_enforcement(self):
        ok, _ = executor.safe_output(self.source, self.source / "backend" / "bad")
        self.assertFalse(ok)

    def test_49_source_mutation_rejection(self):
        result, _, _ = executor.execute(self.args(output=str(self.source)))
        self.assertIn("EXECUTION_OUTPUT_UNSAFE", {item["code"] for item in result["findings"]})

    def test_50_fixture_codegen_produces_real_runtime_file(self):
        self.execute_ok()
        self.assertTrue((self.output / "backend/src/main/java/customer/domain/CalibrationNote.java").exists())

    def test_51_generated_fixture_backend_compiles(self):
        self.execute_ok()
        files = [str(p) for p in (self.output / "backend/src/main/java").rglob("*.java")]
        completed = subprocess.run(["javac", "-d", str(self.output / "backend/classes")] + files, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(0, completed.returncode, completed.stderr)

    def test_52_generated_fixture_frontend_builds(self):
        self.execute_ok()
        completed = subprocess.run(["npm", "run", "build"], cwd=str(self.output / "frontend"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)

    def test_53_generated_migration_executes_fixture_syntax_gate(self):
        self.execute_ok()
        sql_path = next((self.output / "backend/src/main/resources/db/migration").glob("V*__calibration_asset.sql"))
        sql = sql_path.read_text(encoding="utf-8")
        self.assertIn("create table if not exists", sql.lower())
        self.assertNotIn("TODO", sql)

    def test_54_ownership_isolation_integration_test_generated(self):
        self.execute_ok()
        text = (self.output / "backend/src/test/java/customer/CalibrationNoteMaterializationTest.java").read_text(encoding="utf-8")
        self.assertIn("ownershipIsolationIsRequired", text)

    def test_55_owned_reference_protection_test_generated(self):
        self.execute_ok()
        text = (self.output / "backend/src/main/java/customer/security/CalibrationNoteAuthorization.java").read_text(encoding="utf-8")
        self.assertIn("ownershipPattern", text)

    def pet_clinic_dry_run(self):
        run = ROOT / "requirement-workflow" / "runs" / "pet-clinic-materialization-v1"
        target = self.base / "pet-clinic-target"
        result, plan, _ = executor.execute(self.args(
            source=str(ROOT),
            output=str(target),
            build_spec=str(run / "p3-v1.1/customer-build-spec.yaml"),
            product_plan=str(run / "p3-v1.1/product-plan.yaml"),
            modules=str(run / "p2-v1.1/module-selection.yaml"),
            role_matrix=str(run / "p2-v1.1/role-capability-matrix.yaml"),
            extensions=str(run / "p2-v1.1/domain-extension-plan.yaml"),
            mapping_result=str(run / "p2-v1.1/mapping-result.yaml"),
            planning_result=str(run / "p3-v1.1/planning-result.yaml"),
            dry_run=True,
            run_dir=str(self.base / "pet-p4"),
        ))
        self.assertFalse(target.exists())
        self.assertEqual("PASS", result["status"], result.get("findings"))
        return result, plan

    def test_56_pet_clinic_dry_run_expands_supporting_entity(self):
        _, plan = self.pet_clinic_dry_run()
        self.assertGreater(sum(1 for op in plan["operations"] if op.get("conceptKind") == "CUSTOMER_SUPPORTING_ENTITY" and op.get("runtimeMaterialization")), 0)

    def test_57_pet_clinic_dry_run_expands_domain_extension(self):
        _, plan = self.pet_clinic_dry_run()
        self.assertGreater(sum(1 for op in plan["operations"] if op.get("conceptKind") == "DOMAIN_EXTENSION" and op.get("runtimeMaterialization")), 0)

    def test_58_pet_clinic_descriptor_only_count_zero(self):
        result, _ = self.pet_clinic_dry_run()
        self.assertEqual(0, result["descriptorOnlyRuntimeConceptCount"])

    def test_59_pet_clinic_dry_run_materialization_coverage_full(self):
        result, _ = self.pet_clinic_dry_run()
        self.assertEqual(1.0, result["supportingEntityMaterializationCoverage"])
        self.assertEqual(1.0, result["domainExtensionMaterializationCoverage"])

    def test_60_v12_pet_clinic_supporting_technical_names_unique(self):
        _, plan = self.pet_clinic_dry_run()
        names = [item["technicalName"] for item in plan["materializationIr"]["supportingEntities"]]
        self.assertEqual(13, len(names))
        self.assertEqual(13, len(set(names)))

    def test_61_v12_path_collision_detected(self):
        _, plan = self.dry_plan()
        ops = [op for op in plan["operations"] if op.get("runtimeMaterialization")]
        other = next(op for op in ops if op.get("conceptId") != ops[0].get("conceptId"))
        other["target"] = ops[0]["target"]
        registry, collisions = executor.build_path_registry(plan["operations"])
        self.assertTrue(registry)
        self.assertEqual(1, len(collisions))

    def test_62_v12_migration_versions_unique(self):
        _, plan = self.dry_plan()
        versions = [op["migrationVersion"] for op in plan["operations"] if op.get("migrationVersion")]
        self.assertEqual(len(versions), len(set(versions)))
        self.assertEqual(0, plan["migrationVersionCollisionCount"])

    def test_63_v12_migration_allocation_stable_on_rerun(self):
        _, first = self.dry_plan()
        _, second = self.dry_plan()
        first_versions = [(op.get("conceptId"), op.get("layer"), op.get("migrationVersion")) for op in first["operations"] if op.get("migrationVersion")]
        second_versions = [(op.get("conceptId"), op.get("layer"), op.get("migrationVersion")) for op in second["operations"] if op.get("migrationVersion")]
        self.assertEqual(first_versions, second_versions)

    def test_64_v12_invalid_frontend_rejected(self):
        bad = self.base / "Bad.vue"
        bad.write_text("<template></template>\n<script setup lang=\"ts\">const mode = 'detail'; if ('detail' === 'form') console.log(mode)</script>\n", encoding="utf-8")
        with self.assertRaises(RuntimeError):
            executor.validate_generated_frontend(bad)

    def test_65_v12_fake_test_file_rejected(self):
        bad = self.base / "FakeTest.java"
        bad.write_text("package customer; public class FakeTest { public void helper() {} }\n", encoding="utf-8")
        with self.assertRaises(RuntimeError):
            executor.validate_generated_test(bad)

    def test_66_v12_generated_test_is_real_junit(self):
        concept = {"technicalName": "Vehicle", "ownershipModel": "OWN", "id": "SUP-1"}
        path = self.base / "VehicleMaterializationTest.java"
        path.write_text(executor.test_code(concept), encoding="utf-8")
        self.assertTrue(executor.validate_generated_test(path))
        self.assertIn("@Test", path.read_text(encoding="utf-8"))

    def test_67_v12_fixture_media_rejects_text_renamed_jpg(self):
        media_dir = self.base / "media"
        media_dir.mkdir()
        (media_dir / "fake.jpg").write_text("not an image", encoding="utf-8")
        provider = executor.FixtureMediaProvider(media_dir)
        with self.assertRaises(RuntimeError):
            provider.acquire({"fixtureFile": "fake.jpg"}, self.output)

    def test_68_v12_real_media_provider_does_not_require_fixture_dir(self):
        provider = executor.RealMediaProvider(ROOT)
        self.output.mkdir()
        result = provider.acquire({"slot": "COVER", "semanticSubject": "generic"}, self.output)
        self.assertEqual("real-media", result["provider"])
        self.assertTrue((self.output / result["path"]).exists())

    def test_69_v12_failed_required_operation_not_true_materializer(self):
        result, _, _ = executor.execute(self.args(fail_operation="ACQUIRE_DEMO_MEDIA"))
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(result["executionCompleted"])
        self.assertNotEqual("TRUE_MATERIALIZER", result["materializationLevel"])

    def test_70_v12_unique_artifact_metrics_do_not_count_aggregate_twice(self):
        entries = [
            {"operationId": "A", "status": "PASS", "details": {"runtimeFilesCreated": ["config/shared.yaml"], "runtimeFilesModified": []}},
            {"operationId": "B", "status": "PASS", "details": {"runtimeFilesCreated": [], "runtimeFilesModified": ["config/shared.yaml"]}},
        ]
        counts = executor.runtime_file_counts(entries)
        self.assertEqual(2, counts["created"] + counts["modified"])
        self.assertEqual(1, len(set(counts["paths"])))

    def test_71_v12_pet_clinic_dry_run_has_zero_path_and_migration_collisions(self):
        result, plan = self.pet_clinic_dry_run()
        self.assertEqual(0, result["technicalNameCollisionCount"])
        self.assertEqual(0, result["writeCollisionCount"])
        self.assertEqual(0, result["migrationVersionCollisionCount"])

    def test_72_v12_pet_clinic_dry_run_uses_projected_level(self):
        result, _ = self.pet_clinic_dry_run()
        self.assertEqual("TRUE_MATERIALIZER", result["projectedMaterializationLevel"])
        self.assertNotEqual("TRUE_MATERIALIZER", result["materializationLevel"])

    def runtime_plan_and_journal(self, overrides=None):
        result, plan = self.pet_clinic_dry_run()
        plan = copy.deepcopy(plan)
        plan["dryRun"] = False
        entries = []
        for operation in plan["operations"]:
            details = {"validationState": "STATIC_VALIDATED"}
            if operation.get("runtimeMaterialization"):
                details["runtimeFilesCreated"] = [operation.get("target")]
                details["runtimeFilesModified"] = []
            if operation["type"] == "BUILD_BACKEND":
                details = {"status": "PASS"}
            if operation["type"] == "BUILD_FRONTEND":
                details = {"status": "PASS"}
            if operation["type"] == "BUILD_DOCKER":
                details = {"dockerBuildVerified": True, "status": "PASS"}
            if operation["type"] == "RUNTIME_DB_MIGRATION_VERIFY":
                details = {"runtimeDatabaseMigrationVerified": True, "status": "PASS"}
            if operation["type"] == "DATABASE_HEALTH_VERIFY":
                details = {"databaseHealthy": True, "status": "PASS"}
            if operation["type"] == "BACKEND_HEALTH_VERIFY":
                details = {"backendHealthy": True, "status": "PASS"}
            if operation["type"] == "FRONTEND_REACHABILITY_VERIFY":
                details = {"frontendReachable": True, "status": "PASS"}
            if operation["type"] == "MINIMAL_RUNTIME_SMOKE":
                details = {"minimalRuntimeSmokeVerified": True, "status": "PASS"}
            if operation["type"] == "VERIFY_RUNTIME_POLICIES":
                details = {
                    "runtimePolicyVerified": True,
                    "authEntryRuntimeVerified": True,
                    "wrongCredentialRuntimeVerified": True,
                    "wrongCredentialClassification": "BAD_CREDENTIALS",
                    "wrongCredentialLocaleKey": "auth.badCredentials",
                    "sessionExpiredRuntimeVerified": True,
                    "customerIdentityRuntimeVerified": True,
                    "defaultTemplateIdentityLeakCount": 0,
                    "policies": [
                        {"policyId": "AUTH_ENTRY_POLICY", "policyType": "AUTH_ENTRY_POLICY", "status": "PASS", "runtimeObserved": "/login"},
                        {"policyId": "BAD_CREDENTIALS_POLICY", "policyType": "AUTH_ERROR_CLASSIFICATION", "status": "PASS", "runtimeObserved": "BAD_CREDENTIALS"},
                        {"policyId": "SESSION_EXPIRED_POLICY", "policyType": "AUTH_ERROR_CLASSIFICATION", "status": "PASS", "runtimeObserved": "SESSION_EXPIRED"},
                        {"policyId": "CUSTOMER_PRODUCT_IDENTITY", "policyType": "CUSTOMER_PRODUCT_IDENTITY", "status": "PASS", "runtimeObserved": "defaultTemplateIdentityLeakCount=0"},
                    ],
                }
            entries.append(executor.journal_entry(operation, "PASS", details=details))
        if overrides:
            for entry in entries:
                if entry["type"] in overrides:
                    entry["details"].update(overrides[entry["type"]])
        return plan, {"schemaVersion": 1, "workflowVersion": "1", "phase": "P4", "entries": entries}

    def result_from_runtime_fixture(self, overrides=None, status="PASS"):
        plan, journal = self.runtime_plan_and_journal(overrides)
        return executor.result_document(status, [], plan, {}, {}, output=self.output, dry_run=False, journal=journal)

    def test_73_v13_mysql_dialect_discovered_from_canonical_runtime(self):
        db = executor.discover_runtime_database(ROOT, {})
        self.assertEqual("MYSQL", db["dialect"])
        self.assertEqual("8.4", db["version"])

    def test_74_v13_test_and_runtime_dialects_are_distinguished(self):
        result, plan = self.pet_clinic_dry_run()
        self.assertEqual("MYSQL", result["runtimeDatabaseDialect"])
        self.assertIn("testDatabaseDialect", result)
        self.assertNotEqual("", result["testDatabaseDialect"])

    def test_75_v13_logical_string_maps_through_mysql_adapter(self):
        adapter = executor.dialect_adapter("MYSQL")
        self.assertEqual("varchar(255)", adapter.type_sql({"logicalType": "STRING"}))

    def test_76_v13_bigint_identity_is_mysql_auto_increment(self):
        adapter = executor.dialect_adapter("MYSQL")
        self.assertEqual("bigint auto_increment primary key", adapter.identity_primary_key())

    def test_77_v13_mysql_migration_excludes_generic_identity(self):
        concept = {"tableName": "pet", "fields": [], "kind": "CUSTOMER_SUPPORTING_ENTITY", "ownershipModel": "SCOPED", "runtimeDatabaseDialect": "MYSQL"}
        sql = executor.migration_sql(concept)
        self.assertNotIn("generated by default as identity", sql.lower())

    def test_78_v13_boolean_mapping_valid_for_mysql(self):
        adapter = executor.dialect_adapter("MYSQL")
        self.assertEqual("boolean", adapter.type_sql({"logicalType": "BOOLEAN"}))

    def test_79_v13_datetime_mapping_valid_for_mysql(self):
        sql = executor.migration_sql({"tableName": "visit", "fields": [{"name": "seen_at", "logicalType": "DATETIME"}], "kind": "CUSTOMER_SUPPORTING_ENTITY", "ownershipModel": "SCOPED"})
        self.assertIn("seen_at timestamp", sql)
        self.assertIn("on update current_timestamp", sql)

    def test_80_v13_fk_like_parent_relation_syntax_valid_for_mysql(self):
        concept = {"tableName": "visit_record", "fields": [], "kind": "DOMAIN_EXTENSION", "parentCanonicalEntity": "Reservation", "relationshipStyle": "ONE_TO_ONE_TYPED_EXTENSION"}
        sql = executor.migration_sql(concept)
        self.assertIn("reservation_id bigint not null", sql)
        self.assertIn("constraint uq_visit_record_parent unique", sql)

    def test_81_v13_reserved_word_normalized(self):
        self.assertEqual("order_value", executor.snake_case("order"))

    def test_82_v13_migration_operation_records_runtime_dialect(self):
        _, plan = self.pet_clinic_dry_run()
        migration = next(op for op in plan["operations"] if op["type"] == "MATERIALIZE_DB_SCHEMA")
        self.assertEqual("MYSQL", migration["runtimeDialect"])

    def test_83_v13_duplicate_migration_protection_preserved(self):
        _, plan = self.pet_clinic_dry_run()
        self.assertEqual(0, plan["migrationVersionCollisionCount"])

    def test_84_v13_static_validation_rejects_attempt5_identity_pattern(self):
        with self.assertRaises(RuntimeError):
            executor.validate_migration_sql("create table pet (id bigint generated by default as identity primary key);", "MYSQL")

    def test_85_v13_invalid_dialect_sql_rejected(self):
        with self.assertRaises(RuntimeError):
            executor.validate_migration_sql("create table x (id bigint);", "POSTGRES")

    def test_86_v13_runtime_migration_failure_blocks_pass(self):
        result = self.result_from_runtime_fixture({"RUNTIME_DB_MIGRATION_VERIFY": {"runtimeDatabaseMigrationVerified": False, "status": "FAIL"}})
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(result["runtimeVerified"])
        self.assertIsNone(result["nextPhaseAllowed"])

    def test_87_v13_build_pass_runtime_fail_blocks_true(self):
        result = self.result_from_runtime_fixture({"RUNTIME_DB_MIGRATION_VERIFY": {"runtimeDatabaseMigrationVerified": False, "status": "FAIL"}})
        self.assertTrue(result["buildVerified"])
        self.assertNotEqual("TRUE_MATERIALIZER", result["materializationLevel"])

    def test_88_v13_database_unhealthy_blocks_true(self):
        result = self.result_from_runtime_fixture({"DATABASE_HEALTH_VERIFY": {"databaseHealthy": False, "status": "FAIL"}})
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(result["databaseHealthy"])

    def test_89_v13_backend_unhealthy_blocks_true(self):
        result = self.result_from_runtime_fixture({"BACKEND_HEALTH_VERIFY": {"backendHealthy": False, "status": "FAIL"}})
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(result["backendHealthy"])

    def test_90_v13_frontend_unreachable_blocks_true(self):
        result = self.result_from_runtime_fixture({"FRONTEND_REACHABILITY_VERIFY": {"frontendReachable": False, "status": "FAIL"}})
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(result["frontendReachable"])

    def test_91_v13_full_runtime_success_permits_true(self):
        result = self.result_from_runtime_fixture()
        self.assertEqual("PASS", result["status"], result.get("findings"))
        self.assertTrue(result["runtimeVerified"])
        self.assertEqual("TRUE_MATERIALIZER", result["materializationLevel"])
        self.assertEqual("P5", result["nextPhaseAllowed"])

    def test_92_v13_p5_requires_runtime_verified(self):
        result = {"dryRun": False, "status": "PASS", "executionCompleted": True, "materializationLevel": "TRUE_MATERIALIZER", "nextPhaseAllowed": "P5", "runtimeVerified": False, "buildVerified": True}
        findings = executor.result_consistency_findings(result)
        self.assertIn("P4_RESULT_INCONSISTENT", {item["code"] for item in findings})

    def test_93_v13_inconsistent_result_rejected(self):
        result = {"dryRun": False, "status": "PASS", "executionCompleted": True, "materializationLevel": "TRUE_MATERIALIZER", "nextPhaseAllowed": "P5", "runtimeVerified": False, "buildVerified": False}
        self.assertTrue(executor.result_consistency_findings(result))

    def test_94_v13_docker_unavailable_classified_separately(self):
        result = self.result_from_runtime_fixture({"BUILD_DOCKER": {"dockerBuildVerified": False, "status": "ENVIRONMENT_BLOCKED"}})
        self.assertEqual("FAIL", result["status"])
        self.assertFalse(result["dockerBuildVerified"])

    def test_95_v13_unsupported_dialect_controlled_failure(self):
        spec_data = copy.deepcopy(executor.read_structured(self.p3 / "customer-build-spec.yaml"))
        spec_data["runtime"] = {"database": {"dialect": "POSTGRES", "version": "16"}}
        plan = executor.build_plan(spec_data, executor.read_structured(self.p3 / "product-plan.yaml"), executor.read_structured(self.p2 / "module-selection.yaml"), executor.read_structured(self.p2 / "role-capability-matrix.yaml"), executor.read_structured(self.p2 / "domain-extension-plan.yaml"), self.source, self.output, dry_run=True)
        findings = executor.validate_materialization_plan(plan)
        self.assertIn("P4_RUNTIME_DIALECT_UNSUPPORTED", {item["code"] for item in findings})

    def test_96_v13_runtime_evidence_artifact_written(self):
        self.execute_ok()
        self.assertTrue((self.run_dir / "runtime-evidence.yaml").exists())

    def test_97_v13_pet_clinic_dry_run_selects_mysql(self):
        result, _ = self.pet_clinic_dry_run()
        self.assertEqual("MYSQL", result["runtimeDatabaseDialect"])

    def test_98_v13_pet_clinic_pet_migration_preview_mysql_identity(self):
        _, plan = self.pet_clinic_dry_run()
        pet = next(item for item in plan["materializationIr"]["supportingEntities"] if item["technicalName"] == "Pet")
        sql = executor.migration_sql(pet, "MYSQL")
        self.assertIn("id bigint auto_increment primary key", sql)

    def test_99_v13_pet_clinic_pet_preview_excludes_generic_identity(self):
        _, plan = self.pet_clinic_dry_run()
        pet = next(item for item in plan["materializationIr"]["supportingEntities"] if item["technicalName"] == "Pet")
        self.assertNotIn("generated by default as identity", executor.migration_sql(pet, "MYSQL").lower())

    def test_100_v13_pet_clinic_runtime_gates_planned(self):
        _, plan = self.pet_clinic_dry_run()
        types = set(self.operation_types(plan))
        for op_type in ["RUNTIME_DB_MIGRATION_VERIFY", "BUILD_DOCKER", "DATABASE_HEALTH_VERIFY", "BACKEND_HEALTH_VERIFY", "FRONTEND_REACHABILITY_VERIFY", "MINIMAL_RUNTIME_SMOKE", "VERIFY_RUNTIME_POLICIES"]:
            self.assertIn(op_type, types)

    def test_101_v13_v12_generated_junit_regression_still_passes(self):
        self.test_66_v12_generated_test_is_real_junit()

    def test_102_v13_v12_frontend_generator_regression_still_passes(self):
        self.test_52_generated_fixture_frontend_builds()

    def v14_extension_concept(self):
        return {
            "id": "EXT-RESERVATION-DETAIL",
            "kind": "DOMAIN_EXTENSION",
            "technicalName": "ReservationDetail",
            "tableName": "customer_requirements_reservation_detail",
            "parentCanonicalEntity": "Reservation",
            "relationshipStyle": "ONE_TO_ONE_TYPED_EXTENSION",
            "ownershipModel": "SCOPED",
            "layers": ["DB_SCHEMA", "DEMO_SEED"],
            "fields": [
                {"name": "visit_reason", "logicalType": "STRING", "required": True},
                {"name": "priority", "logicalType": "INTEGER", "required": True},
            ],
        }

    def v14_owned_concept(self):
        return {
            "id": "SUPPORT-NOTE",
            "kind": "CUSTOMER_SUPPORTING_ENTITY",
            "technicalName": "CareNote",
            "tableName": "care_note",
            "ownershipModel": "OWN",
            "layers": ["DB_SCHEMA", "DEMO_SEED"],
            "fields": [{"name": "note_text", "logicalType": "STRING", "required": True}],
        }

    def workflow_validator(self):
        validator_path = ROOT / "requirement-workflow" / "tools" / "validate_workflow_artifacts.py"
        spec = importlib.util.spec_from_file_location("validate_workflow_artifacts", str(validator_path))
        validator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(validator)
        return validator

    def test_103_v110_executor_version_is_110(self):
        self.assertEqual("1.10", executor.EXECUTOR_VERSION)

    def test_103b_v16_pet_clinic_preserves_explicit_runtime_roles(self):
        result, plan = self.pet_clinic_dry_run()
        evidence = plan["roleMaterializationEvidence"]
        roles = {role["plannedRoleId"]: role["runtimeRoleId"] for role in evidence["roles"]}
        self.assertEqual({"OWNER": "OWNER", "VET": "VET", "RECEPTION": "RECEPTION", "ADMIN": "ADMIN"}, roles)
        self.assertEqual(1.0, result["explicitRuntimeRoleCoverage"])
        self.assertEqual(0, result["unapprovedRuntimeRoleCollapseCount"])

    def test_103c_v16_pet_clinic_demo_accounts_cover_explicit_roles(self):
        result, plan = self.pet_clinic_dry_run()
        accounts = {role["plannedRoleId"]: role["demoAccount"]["username"] for role in plan["roleMaterializationEvidence"]["roles"]}
        self.assertEqual({"OWNER": "owner1", "VET": "vet1", "RECEPTION": "reception1", "ADMIN": "admin1"}, accounts)
        self.assertEqual(1.0, result["demoRoleAccountCoverage"])

    def test_103d_v16_pet_clinic_auth_first_and_role_landings_materialized(self):
        result, plan = self.pet_clinic_dry_run()
        routes = {role["plannedRoleId"]: role["landingRoute"] for role in plan["roleMaterializationEvidence"]["roles"]}
        self.assertEqual("/account", routes["OWNER"])
        self.assertEqual("/tasks", routes["VET"])
        self.assertEqual("/admin", routes["RECEPTION"])
        self.assertEqual("/admin", routes["ADMIN"])
        self.assertEqual("AUTH_FIRST", result["authEntryPolicy"])
        self.assertTrue(result["authEntryMaterialized"])
        self.assertEqual(1.0, result["roleLandingMaterializationCoverage"])

    def test_103e_v16_role_identity_operation_generates_runtime_artifacts(self):
        self.execute_ok()
        self.assertTrue((self.output / "config/role-materialization-evidence.yaml").exists())
        self.assertTrue(any((self.output / "backend/src/main/resources/db/migration").glob("V*__customer_role_identity.sql")))
        self.assertTrue((self.output / "frontend/src/config/generatedRolePolicy.ts").exists())

    def test_103f_v16_p5_blocks_unapproved_runtime_role_collapse(self):
        result = {"dryRun": False, "status": "PASS", "executionCompleted": True, "materializationLevel": "TRUE_MATERIALIZER", "nextPhaseAllowed": "P5", "runtimeVerified": True, "buildVerified": True, "semanticMaterializationVerified": True, "explicitRolesPlanned": 2, "explicitRuntimeRoleCoverage": 1.0, "unapprovedRuntimeRoleCollapseCount": 1}
        findings = executor.result_consistency_findings(result)
        self.assertIn("P4_UNAPPROVED_RUNTIME_ROLE_COLLAPSE", {item["code"] for item in findings})

    def test_103g_v16_auth_error_classification_is_present_in_template(self):
        self.assertIn("BAD_CREDENTIALS", (ROOT / "frontend/src/api/http.ts").read_text(encoding="utf-8"))
        self.assertIn("用户名或密码错误", (ROOT / "frontend/src/locales/zh-CN.ts").read_text(encoding="utf-8"))

    def test_103h_v17_runtime_policy_success_required_for_p5(self):
        result = self.result_from_runtime_fixture()
        self.assertTrue(result["runtimePolicyVerified"])
        self.assertTrue(result["authEntryRuntimeVerified"])
        self.assertEqual("BAD_CREDENTIALS", result["wrongCredentialClassification"])
        self.assertTrue(result["customerIdentityRuntimeVerified"])
        self.assertEqual(0, result["defaultTemplateIdentityLeakCount"])
        self.assertEqual("TRUE_MATERIALIZER", result["materializationLevel"])
        self.assertEqual("P5", result["nextPhaseAllowed"])

    def test_103i_v17_p5_rejects_auth_entry_runtime_mismatch(self):
        result = self.result_from_runtime_fixture()
        result["authEntryRuntimeVerified"] = False
        result["runtimePolicyVerified"] = False
        findings = executor.result_consistency_findings(result)
        self.assertIn("P4_AUTH_ENTRY_RUNTIME_MISMATCH", {item["code"] for item in findings})

    def test_103j_v17_p5_rejects_wrong_credentials_as_session_expired(self):
        result = self.result_from_runtime_fixture()
        result["wrongCredentialClassification"] = "SESSION_EXPIRED"
        findings = executor.result_consistency_findings(result)
        self.assertIn("P4_BAD_CREDENTIALS_RUNTIME_MISMATCH", {item["code"] for item in findings})

    def test_103k_v17_p5_rejects_default_template_identity_leaks(self):
        result = self.result_from_runtime_fixture()
        result["customerIdentityRuntimeVerified"] = False
        result["defaultTemplateIdentityLeakCount"] = 1
        findings = executor.result_consistency_findings(result)
        self.assertIn("P4_CUSTOMER_IDENTITY_NOT_MATERIALIZED", {item["code"] for item in findings})

    def test_103l_v17_customer_identity_materializes_app_meta(self):
        identity = executor.customer_identity({"productIdentity": {"name": "Northwind Service Portal", "tagline": "Field booking operations.", "adminName": "Northwind Admin"}})
        app_meta = executor.app_meta_ts(identity)
        self.assertIn("Northwind Service Portal", app_meta)
        self.assertIn("Northwind Admin", app_meta)
        self.assertNotIn("Canonical Business Template", app_meta)

    def test_103m_v17_workflow_validator_rejects_attempt9_auth_false_success(self):
        validator = self.workflow_validator()
        result = self.result_from_runtime_fixture()
        result["authEntryRuntimeVerified"] = False
        result["runtimePolicyVerified"] = False
        path = self.base / "bad-auth" / "execution-result.yaml"
        path.parent.mkdir()
        executor.write_yaml(path, result)
        findings = validator.validate_artifact(ROOT, path)
        self.assertIn("P4_RESULT_INCONSISTENT", {item["code"] for item in findings})
        self.assertIn("P4_AUTH_ENTRY_RUNTIME_MISMATCH", {item["code"] for item in findings})

    def test_103n_v17_workflow_validator_rejects_wrong_credential_false_success(self):
        validator = self.workflow_validator()
        result = self.result_from_runtime_fixture()
        result["wrongCredentialClassification"] = "SESSION_EXPIRED"
        path = self.base / "bad-credential" / "execution-result.yaml"
        path.parent.mkdir()
        executor.write_yaml(path, result)
        findings = validator.validate_artifact(ROOT, path)
        self.assertIn("P4_BAD_CREDENTIALS_RUNTIME_MISMATCH", {item["code"] for item in findings})

    def test_103o_v17_workflow_validator_rejects_identity_false_success(self):
        validator = self.workflow_validator()
        result = self.result_from_runtime_fixture()
        result["customerIdentityRuntimeVerified"] = False
        result["defaultTemplateIdentityLeakCount"] = 3
        path = self.base / "bad-identity" / "execution-result.yaml"
        path.parent.mkdir()
        executor.write_yaml(path, result)
        findings = validator.validate_artifact(ROOT, path)
        self.assertIn("P4_CUSTOMER_IDENTITY_NOT_MATERIALIZED", {item["code"] for item in findings})

    def test_104_v15_domain_extension_seed_requires_semantic_parent(self):
        seed = executor.seed_plan_for_concept(self.v14_extension_concept())
        self.assertNotIn("reservation_id", seed["values"])
        self.assertEqual("UNRESOLVED_PARENT_NOT_MATERIALIZED", seed["requiredRelations"][0]["resolutionStatus"])

    def test_104b_v15_generated_parent_seed_resolves_parent_fk(self):
        parent = {
            "id": "PARENT-RESERVATION",
            "kind": "CUSTOMER_SUPPORTING_ENTITY",
            "technicalName": "Reservation",
            "tableName": "reservation",
            "ownershipModel": "SCOPED",
            "layers": ["DB_SCHEMA", "DEMO_SEED"],
            "fields": [{"name": "demo_key", "logicalType": "STRING", "required": True}],
        }
        seed = executor.seed_plan_for_concept(self.v14_extension_concept(), executor.semantic_parent_index({"supportingEntities": [parent], "domainExtensions": []}))
        self.assertEqual(1001, seed["values"]["reservation_id"])
        self.assertEqual("RESOLVED_GENERATED_PARENT_SEED", seed["requiredRelations"][0]["resolutionStatus"])

    def test_105_v14_domain_extension_seed_sql_contains_parent_fk(self):
        parent = {
            "id": "PARENT-RESERVATION",
            "kind": "CUSTOMER_SUPPORTING_ENTITY",
            "technicalName": "Reservation",
            "tableName": "reservation",
            "ownershipModel": "SCOPED",
            "layers": ["DB_SCHEMA", "DEMO_SEED"],
            "fields": [{"name": "demo_key", "logicalType": "STRING", "required": True}],
        }
        concept = self.v14_extension_concept()
        seed = executor.seed_plan_for_concept(concept, executor.semantic_parent_index({"supportingEntities": [parent], "domainExtensions": []}))
        sql = executor.seed_sql(concept, seed)
        self.assertIn("reservation_id", sql)
        self.assertIn("visit_reason", sql)

    def test_106_v14_required_business_fields_seeded_beyond_first_two(self):
        concept = self.v14_extension_concept()
        concept["fields"] = [
            {"name": "optional_a", "logicalType": "STRING"},
            {"name": "optional_b", "logicalType": "STRING"},
            {"name": "required_c", "logicalType": "STRING", "required": True},
        ]
        seed = executor.seed_plan_for_concept(concept)
        self.assertIn("required_c", seed["values"])

    def test_107_v14_seed_schema_validation_rejects_missing_parent_fk(self):
        concept = self.v14_extension_concept()
        seed = {
            "values": {"id": 1001, "visit_reason": "demo", "priority": 1},
            "requiredRelations": [{
                "relationId": "customer_requirements_reservation_detail.reservation_id",
                "resolvedValue": 1001,
                "resolutionStatus": "RESOLVED_GENERATED_PARENT_SEED",
                "parentPersistenceVerified": True,
                "parentSeedVerified": True,
            }],
        }
        with self.assertRaisesRegex(RuntimeError, "P4_SEED_SCHEMA_MISMATCH"):
            executor.validate_seed_against_schema(concept, seed)

    def test_108_v14_seed_schema_validation_rejects_unresolved_relation(self):
        concept = self.v14_extension_concept()
        seed = {
            "values": {"id": 1001, "reservation_id": 1001, "visit_reason": "demo", "priority": 1},
            "requiredRelations": [{
                "relationId": "customer_requirements_reservation_detail.reservation_id",
                "resolvedValue": None,
                "resolutionStatus": "UNRESOLVED_PARENT_KEY",
                "parentPersistenceVerified": True,
                "parentSeedVerified": True,
            }],
        }
        with self.assertRaisesRegex(RuntimeError, "P4_REQUIRED_SEED_RELATION_UNRESOLVED"):
            executor.validate_seed_against_schema(concept, seed)

    def test_109_v14_owned_seed_contains_owner_reference(self):
        seed = executor.seed_plan_for_concept(self.v14_owned_concept())
        self.assertEqual(1, seed["values"]["owner_id"])
        self.assertEqual("owner1", seed["requiredRelations"][0]["referenceKey"])

    def test_110_v14_assigned_seed_contains_assignee_reference(self):
        concept = self.v14_owned_concept()
        concept["ownershipModel"] = "ASSIGNED"
        seed = executor.seed_plan_for_concept(concept)
        self.assertEqual(2, seed["values"]["assignee_id"])

    def test_111_v14_seed_manifest_reports_resolved_relations(self):
        parent = {
            "id": "PARENT-RESERVATION",
            "kind": "CUSTOMER_SUPPORTING_ENTITY",
            "technicalName": "Reservation",
            "tableName": "reservation",
            "ownershipModel": "SCOPED",
            "layers": ["DB_SCHEMA", "DEMO_SEED"],
            "fields": [{"name": "demo_key", "logicalType": "STRING", "required": True}],
        }
        manifest = executor.build_seed_manifest({"supportingEntities": [self.v14_owned_concept(), parent], "domainExtensions": [self.v14_extension_concept()]})
        self.assertEqual("PASS", manifest["validationStatus"])
        self.assertEqual(2, manifest["requiredRelationCount"])
        self.assertEqual(2, manifest["resolvedRelationCount"])

    def test_112_v14_seed_manifest_metrics_are_added_to_result(self):
        result, _ = self.pet_clinic_dry_run()
        self.assertIn("seedDependenciesPlanned", result)
        self.assertTrue(result["seedValidationPassed"])

    def test_113_v14_pet_clinic_seed_manifest_has_no_unresolved_relations(self):
        result, plan = self.pet_clinic_dry_run()
        self.assertEqual(0, result["seedDependencyFailures"])
        self.assertEqual("PASS", plan["seedManifest"]["validationStatus"])

    def test_114_v14_pet_clinic_reservation_detail_seed_preview_has_reservation_id(self):
        _, plan = self.pet_clinic_dry_run()
        detail = next(item for item in plan["materializationIr"]["domainExtensions"] if item["tableName"] == "customer_requirements_reservation_detail")
        seed = next(row for row in plan["seedManifest"]["rows"] if row["conceptId"] == detail["id"])
        self.assertIn("reservation_id", seed["values"])
        self.assertIn("reservation_id", executor.seed_sql(detail, seed))

    def test_115_v14_required_schema_columns_include_parent_owner_and_fields(self):
        concept = self.v14_extension_concept()
        concept["ownershipModel"] = "OWN"
        cols = executor.required_schema_columns(concept)
        self.assertIn("reservation_id", cols)
        self.assertIn("owner_id", cols)
        self.assertIn("visit_reason", cols)

    def test_116_v14_demo_seed_values_are_typed_for_common_columns(self):
        self.assertEqual(1, executor.demo_seed_value({"logicalType": "INTEGER", "name": "count"}))
        self.assertIs(True, executor.demo_seed_value({"logicalType": "BOOLEAN", "name": "active"}))
        self.assertEqual("2026-01-01", executor.demo_seed_value({"logicalType": "DATE", "name": "day"}))

    def test_117_v14_runtime_operation_counts_include_new_statuses(self):
        journal = {"entries": [
            {"type": "BUILD_BACKEND", "status": "PASS"},
            {"type": "BUILD_DOCKER", "status": "FAIL"},
            {"type": "DATABASE_HEALTH_VERIFY", "status": "SKIPPED_DEPENDENCY"},
            {"type": "BACKEND_HEALTH_VERIFY", "status": "ENVIRONMENT_BLOCKED"},
        ]}
        counts = executor.runtime_operation_counts(journal)
        self.assertEqual(1, counts["runtimeOperationsPassed"])
        self.assertEqual(1, counts["runtimeOperationsFailed"])
        self.assertEqual(1, counts["runtimeOperationsSkippedDependency"])
        self.assertEqual(1, counts["runtimeOperationsEnvironmentBlocked"])

    def test_118_v14_runtime_ops_are_dependency_ordered(self):
        _, plan = self.pet_clinic_dry_run()
        by_type = {op["type"]: op for op in plan["operations"]}
        self.assertIn(by_type["BUILD_BACKEND"]["id"], by_type["BUILD_DOCKER"]["dependsOn"])
        self.assertIn(by_type["BUILD_DOCKER"]["id"], by_type["RUNTIME_DB_MIGRATION_VERIFY"]["dependsOn"])

    def test_119_v17_runtime_operations_planned_metric_is_nine(self):
        result, _ = self.pet_clinic_dry_run()
        self.assertEqual(9, result["runtimeOperationsPlanned"])

    def test_120_v14_runtime_failure_counts_block_p5(self):
        plan, journal = self.runtime_plan_and_journal()
        for entry in journal["entries"]:
            if entry["type"] == "RUNTIME_DB_MIGRATION_VERIFY":
                entry["status"] = "FAIL"
                entry["details"] = {"runtimeDatabaseMigrationVerified": False, "status": "FAIL"}
        result = executor.result_document("FAIL", [], plan, {}, {}, output=self.output, dry_run=False, journal=journal)
        self.assertIsNone(result["nextPhaseAllowed"])
        self.assertEqual(1, result["runtimeOperationsFailed"])

    def test_121_v14_skipped_dependency_counts_block_runtime_verified(self):
        plan, journal = self.runtime_plan_and_journal()
        for entry in journal["entries"]:
            if entry["type"] == "DATABASE_HEALTH_VERIFY":
                entry["status"] = "SKIPPED_DEPENDENCY"
                entry["details"] = {"status": "SKIPPED_DEPENDENCY"}
        result = executor.result_document("FAIL", [], plan, {}, {}, output=self.output, dry_run=False, journal=journal)
        self.assertFalse(result["runtimeVerified"])
        self.assertEqual(1, result["runtimeOperationsSkippedDependency"])

    def test_122_v14_environment_blocked_counts_separately(self):
        plan, journal = self.runtime_plan_and_journal()
        for entry in journal["entries"]:
            if entry["type"] == "BUILD_DOCKER":
                entry["status"] = "ENVIRONMENT_BLOCKED"
                entry["details"] = {"status": "ENVIRONMENT_BLOCKED", "dockerBuildVerified": False}
        result = executor.result_document("FAIL", [], plan, {}, {}, output=self.output, dry_run=False, journal=journal)
        self.assertEqual(1, result["runtimeOperationsEnvironmentBlocked"])

    def test_123_v14_pass_with_nested_not_verified_is_not_produced_by_seed_operation(self):
        self.execute_ok()
        journal = executor.read_structured(self.run_dir / "execution-journal.yaml")
        text = str(journal)
        self.assertNotIn("NOT_VERIFIED", text)

    def test_124_v14_run_artifacts_include_seed_manifest(self):
        self.execute_ok()
        self.assertTrue((self.run_dir / "seed-manifest.yaml").exists())

    def test_125_v14_run_artifacts_runtime_evidence_include_seed_metrics(self):
        self.execute_ok()
        evidence = executor.read_structured(self.run_dir / "runtime-evidence.yaml")
        self.assertIn("requiredSeedRelations", evidence)
        self.assertIn("runtimeOperationsSkippedDependency", evidence)

    def test_126_v14_run_checked_command_executes_successfully(self):
        details = executor.run_checked_command(self.base, [sys.executable, "-c", "print('ok')"], "probeVerified")
        self.assertTrue(details["probeVerified"])
        self.assertEqual("PASS", details["status"])

    def test_127_v14_run_checked_command_failure_is_controlled(self):
        with self.assertRaisesRegex(RuntimeError, "P4_RUNTIME_OPERATION_FAILED"):
            executor.run_checked_command(self.base, [sys.executable, "-c", "raise SystemExit(3)"], "probeVerified")

    def test_128_v14_sql_literal_escapes_seed_strings(self):
        self.assertEqual("'owner''s'", executor.sql_literal("owner's"))

    def test_129_v14_seed_sql_is_mysql_insert_not_descriptor(self):
        parent = {
            "id": "PARENT-RESERVATION",
            "kind": "CUSTOMER_SUPPORTING_ENTITY",
            "technicalName": "Reservation",
            "tableName": "reservation",
            "ownershipModel": "SCOPED",
            "layers": ["DB_SCHEMA", "DEMO_SEED"],
            "fields": [{"name": "demo_key", "logicalType": "STRING", "required": True}],
        }
        concept = self.v14_extension_concept()
        seed = executor.seed_plan_for_concept(concept, executor.semantic_parent_index({"supportingEntities": [parent], "domainExtensions": []}))
        sql = executor.seed_sql(concept, seed).lower()
        self.assertTrue(sql.startswith("insert into customer_requirements_reservation_detail"))
        self.assertNotIn("todo", sql)

    def test_130_v14_validate_materialization_plan_checks_seed_schema(self):
        _, plan = self.pet_clinic_dry_run()
        row = next(row for row in plan["seedManifest"]["rows"] if row["table"] == "customer_requirements_reservation_detail")
        row["values"].pop("reservation_id", None)
        findings = executor.validate_materialization_plan(plan)
        self.assertIn("P4_SEED_SCHEMA_MISMATCH", {item["code"] for item in findings})

    def test_131_v14_dry_run_cannot_allow_p5_even_with_seed_pass(self):
        result, _ = self.pet_clinic_dry_run()
        self.assertIsNone(result["nextPhaseAllowed"])
        self.assertEqual("PASS", result["status"])

    def test_132_v14_full_runtime_success_keeps_seed_metrics(self):
        result = self.result_from_runtime_fixture()
        self.assertIn("seedValidationPassed", result)
        self.assertEqual("PASS", result["status"], result.get("findings"))

    def test_133_v15_runtime_service_graph_detects_generic_compose_names(self):
        compose = self.source / "docker-compose.yml"
        compose.write_text(
            "services:\n"
            "  db:\n"
            "    image: mysql:8.4\n"
            "    healthcheck: {test: ['CMD', 'true']}\n"
            "  api:\n"
            "    build: {context: ., dockerfile: backend/Dockerfile}\n"
            "    depends_on: {db: {condition: service_healthy}}\n"
            "    ports: ['${SERVER_PORT:-18093}:8080']\n"
            "  web:\n"
            "    build: {context: ./frontend}\n"
            "    depends_on: {api: {condition: service_healthy}}\n"
            "    ports: ['${FRONTEND_PORT:-18094}:80']\n",
            encoding="utf-8",
        )
        _, plan = self.dry_plan()
        graph = plan["runtimeServiceGraph"]
        by_id = {service["serviceId"]: service for service in graph["services"]}
        self.assertEqual("db", by_id["database"]["composeServiceName"])
        self.assertEqual("api", by_id["backend"]["composeServiceName"])
        self.assertEqual("web", by_id["frontend"]["composeServiceName"])
        self.assertEqual(["database", "backend", "frontend"], graph["startupOrder"])

    def test_134_v15_frontend_check_requires_frontend_service_closure(self):
        graph = {
            "services": [
                executor.runtime_service("database", "DATABASE", "db", True),
                executor.runtime_service("backend", "BACKEND", "api", True, dependencies=["database"]),
                executor.runtime_service("frontend", "FRONTEND", "web", True, dependencies=["backend"]),
            ],
            "requiredServiceClosure": ["database", "backend"],
            "verificationMapping": {"FRONTEND_REACHABILITY_VERIFY": "frontend"},
        }
        findings = executor.validate_runtime_service_graph(graph, [{"type": "FRONTEND_REACHABILITY_VERIFY"}])
        self.assertIn("P4_RUNTIME_CHECK_WITHOUT_SERVICE", {item["code"] for item in findings})

    def test_135_v15_runtime_service_dependency_cycle_is_controlled(self):
        services = [
            executor.runtime_service("database", "DATABASE", "db", True, dependencies=["frontend"]),
            executor.runtime_service("frontend", "FRONTEND", "web", True, dependencies=["database"]),
        ]
        findings = executor.validate_runtime_service_graph({"services": services, "requiredServiceClosure": ["database", "frontend"], "verificationMapping": {}}, [])
        self.assertIn("P4_RUNTIME_SERVICE_DEPENDENCY_CYCLE", {item["code"] for item in findings})

    def test_136_v15_unseeded_generated_parent_is_semantically_unresolved(self):
        parent = {
            "id": "PARENT-RESERVATION",
            "kind": "CUSTOMER_SUPPORTING_ENTITY",
            "technicalName": "Reservation",
            "tableName": "reservation",
            "ownershipModel": "SCOPED",
            "layers": ["DB_SCHEMA"],
            "fields": [{"name": "demo_key", "logicalType": "STRING", "required": True}],
        }
        manifest = executor.build_seed_manifest({"supportingEntities": [parent], "domainExtensions": [self.v14_extension_concept()]})
        self.assertEqual("FAIL", manifest["validationStatus"])
        self.assertEqual(1, len(manifest["unresolvedParentSeedRelations"]))

    def generic_blueprint_fixture_plan(self):
        spec = {
            "sourceFrontend": "SEMANTIC_BLUEPRINT_V1",
            "modules": [{"id": "DASHBOARD", "status": "ENABLED"}],
            "supportingEntities": [
                {
                    "id": "ENT-ALPHA",
                    "entityConcept": "AlphaRecord",
                    "fields": [{"name": "reference", "blueprintName": "业务编号", "logicalType": "string", "required": True}],
                    "relationships": [{"target": "ENT-BETA", "style": "N:1"}],
                    "lifecycle": {"states": ["submitted", "approved"], "initialState": "submitted", "terminalStates": ["approved"]},
                },
                {
                    "id": "ENT-BETA",
                    "entityConcept": "BetaRecord",
                    "fields": [{"name": "title", "blueprintName": "关联名称", "logicalType": "string", "required": True}],
                },
            ],
            "navigation": [{"role": "OPERATOR", "label": "业务处理", "intent": "/alpha", "module": "DASHBOARD"}],
            "workflows": [
                {
                    "workflowId": "WF-ALPHA",
                    "name": "generic state workflow",
                    "actors": ["OPERATOR"],
                    "states": ["submitted", "approved"],
                    "transitions": [{"from": "submitted", "action": "approve", "to": "approved", "actor": "OPERATOR", "effects": ["update related summary"]}],
                    "effects": ["update related summary"],
                    "relatedEntities": ["ENT-ALPHA", "ENT-BETA"],
                    "relatedCapabilities": ["CAP-ALPHA"],
                }
            ],
            "demoData": {"scenarios": ["submitted and approved examples"]},
        }
        product_plan = {
            "productIdentity": {"name": "Generic Operations"},
            "locale": {"primary": "zh-CN"},
            "analyticsPlan": {"metrics": [{"id": "M1", "title": "状态分布"}]},
        }
        role_matrix = {"roles": [{"id": "OPERATOR", "runtimeRoleId": "OPERATOR"}], "capabilities": [{"role": "OPERATOR", "capability": "CAP-ALPHA", "polarity": "ALLOW", "scope": "ALL", "actions": ["approve"]}]}
        return executor.build_plan(spec, product_plan, {}, role_matrix, {}, self.source, self.output, dry_run=True)

    def test_137_v19_generic_stateful_workflow_fixture_passes(self):
        plan = self.generic_blueprint_fixture_plan()
        concept = next(item for item in plan["materializationIr"]["supportingEntities"] if item["id"] == "ENT-ALPHA")
        self.assertIn("approved", concept["stateOptions"])
        self.assertTrue(any(workflow.get("transitions") for workflow in concept["workflows"]))
        self.assertEqual("IMPLEMENTED", plan["materializationIr"]["semanticPrimitiveEvidence"]["statefulWorkflowPrimitive"])

    def test_138_v19_generic_cross_entity_effect_and_relationship_fixture_passes(self):
        plan = self.generic_blueprint_fixture_plan()
        evidence = plan["materializationIr"]["semanticPrimitiveEvidence"]
        self.assertEqual("IMPLEMENTED", evidence["crossEntityStateEffectPrimitive"])
        self.assertEqual("IMPLEMENTED", evidence["entityRelationshipMaterialization"])

    def test_139_v19_generic_role_navigation_dashboard_locale_demo_fixtures_pass(self):
        plan = self.generic_blueprint_fixture_plan()
        evidence = plan["materializationIr"]["semanticPrimitiveEvidence"]
        self.assertEqual("IMPLEMENTED", evidence["roleScopedActionMaterialization"])
        self.assertEqual("IMPLEMENTED", evidence["roleScopedNavigationMaterialization"])
        self.assertEqual("IMPLEMENTED", evidence["blueprintDrivenDashboardComposition"])
        self.assertEqual("IMPLEMENTED", evidence["blueprintDrivenProductLocalization"])
        self.assertEqual("IMPLEMENTED", evidence["blueprintDrivenDemoDataScenarios"])

    def test_140_v19_frontend_renders_labels_states_and_actions(self):
        plan = self.generic_blueprint_fixture_plan()
        concept = next(item for item in plan["materializationIr"]["supportingEntities"] if item["id"] == "ENT-ALPHA")
        code = executor.frontend_code(concept, "form")
        self.assertIn("业务编号", code)
        self.assertIn("approved", code)
        self.assertIn("approve", code)

    def test_141_v19_runtime_graph_uses_compose_port_environment_override(self):
        old = os.environ.get("SERVER_PORT")
        os.environ["SERVER_PORT"] = "19093"
        try:
            port = executor.compose_port({"ports": ["${SERVER_PORT:-8093}:8080"]}, 8093)
        finally:
            if old is None:
                os.environ.pop("SERVER_PORT", None)
            else:
                os.environ["SERVER_PORT"] = old
        self.assertEqual("19093", port)

    def role_navigation_evidence_for(self, roles, capabilities):
        spec = {"demoData": {"accountsRequired": True}, "routes": [{"path": nav.get("routeExpectation"), "module": "BLUEPRINT"} for role in roles for nav in role.get("navigation", [])]}
        product_plan = {"entry": {"publicEntryBehavior": "public_home_allowed"}, "roleLandingPages": []}
        role_matrix = {"roles": roles, "capabilities": capabilities}
        return executor.build_role_materialization_evidence(spec, product_plan, role_matrix, 50)

    def test_142_v110_generic_distinct_navigation_fixture(self):
        roles = [
            {"id": "ROLE_A", "runtimeRoleId": "ROLE_A", "landingType": "OPERATIONAL", "landingRoute": "/page-x", "capabilityIds": ["CAP-X", "CAP-Y"], "navigation": [{"navId": "NAV-X", "label": "Page X", "routeExpectation": "/page-x"}, {"navId": "NAV-Y", "label": "Page Y", "routeExpectation": "/page-y"}]},
            {"id": "ROLE_B", "runtimeRoleId": "ROLE_B", "landingType": "OPERATIONAL", "landingRoute": "/page-z", "capabilityIds": ["CAP-Y", "CAP-Z"], "navigation": [{"navId": "NAV-Y", "label": "Page Y", "routeExpectation": "/page-y"}, {"navId": "NAV-Z", "label": "Page Z", "routeExpectation": "/page-z"}]},
            {"id": "ROLE_C", "runtimeRoleId": "ROLE_C", "landingType": "OPERATIONAL", "landingRoute": "/page-w", "capabilityIds": ["CAP-W"], "navigation": [{"navId": "NAV-W", "label": "Page W", "routeExpectation": "/page-w"}]},
        ]
        evidence = self.role_navigation_evidence_for(roles, [])
        routes = {role["runtimeRoleId"]: role["landingRoute"] for role in evidence["roles"]}
        nav = {role["runtimeRoleId"]: {item["path"] for item in role["navigation"]} for role in evidence["roles"]}
        self.assertEqual({"ROLE_A": "/page-x", "ROLE_B": "/page-z", "ROLE_C": "/page-w"}, routes)
        self.assertEqual({"/page-x", "/page-y"}, nav["ROLE_A"])
        self.assertEqual({"/page-y", "/page-z"}, nav["ROLE_B"])
        self.assertEqual({"/page-w"}, nav["ROLE_C"])

    def test_142b_v110_role_navigation_materializes_exact_router_paths(self):
        roles = [
            {"id": "ROLE_A", "runtimeRoleId": "ROLE_A", "landingType": "OPERATIONAL", "landingRoute": "/page-x", "capabilityIds": ["CAP-X"], "navigation": [{"navId": "NAV-X", "label": "Page X", "routeExpectation": "/page-x"}]},
            {"id": "ROLE_B", "runtimeRoleId": "ROLE_B", "landingType": "OPERATIONAL", "landingRoute": "/page-y", "capabilityIds": ["CAP-Y"], "navigation": [{"navId": "NAV-Y", "label": "Page Y", "routeExpectation": "/page-y"}]},
        ]
        evidence = self.role_navigation_evidence_for(roles, [])
        target = self.base / "router-target"
        shutil.copytree(str(ROOT), str(target), ignore=shutil.ignore_patterns(".git", "node_modules", "target", "dist", "runs"))
        changed = executor.apply_generated_blueprint_routes(target, evidence)
        router = (target / "frontend/src/router/index.ts").read_text(encoding="utf-8")
        self.assertEqual(["frontend/src/router/index.ts"], changed)
        self.assertIn("path: 'page-x'", router)
        self.assertIn("path: 'page-y'", router)
        self.assertIn("blueprintRoute: '/page-x'", router)

    def test_143_v110_generic_broad_role_navigation_fixture(self):
        roles = [
            {"id": "ROLE_NARROW", "runtimeRoleId": "ROLE_NARROW", "landingRoute": "/page-x", "capabilityIds": ["CAP-X"], "navigation": [{"label": "Page X", "routeExpectation": "/page-x"}]},
            {"id": "ROLE_BROAD", "runtimeRoleId": "ROLE_BROAD", "landingRoute": "/page-x", "capabilityIds": ["CAP-X", "CAP-Y", "CAP-Z"], "navigation": [{"label": "Page X", "routeExpectation": "/page-x"}, {"label": "Page Y", "routeExpectation": "/page-y"}, {"label": "Page Z", "routeExpectation": "/page-z"}]},
        ]
        evidence = self.role_navigation_evidence_for(roles, [])
        nav = {role["runtimeRoleId"]: {item["path"] for item in role["navigation"]} for role in evidence["roles"]}
        self.assertEqual({"/page-x"}, nav["ROLE_NARROW"])
        self.assertEqual({"/page-x", "/page-y", "/page-z"}, nav["ROLE_BROAD"])

    def test_144_v110_generic_shared_navigation_fixture(self):
        roles = [
            {"id": "AUTHOR", "runtimeRoleId": "AUTHOR", "landingRoute": "/shared", "capabilityIds": ["CAP-SHARED"], "navigation": [{"label": "Shared", "routeExpectation": "/shared"}]},
            {"id": "REVIEWER", "runtimeRoleId": "REVIEWER", "landingRoute": "/shared", "capabilityIds": ["CAP-SHARED"], "navigation": [{"label": "Shared", "routeExpectation": "/shared"}]},
        ]
        evidence = self.role_navigation_evidence_for(roles, [])
        nav_sets = {tuple(item["path"] for item in role["navigation"]) for role in evidence["roles"]}
        self.assertEqual({("/shared",)}, nav_sets)

    def test_145_v110_generic_open_world_role_names_navigation_fixture(self):
        roles = [
            {"id": "COORDINATOR", "name": "Coordinator", "runtimeRoleId": "COORDINATOR", "landingType": "OPERATIONAL", "landingRoute": "/coordinate", "capabilityIds": ["CAP-C"], "navigation": [{"label": "Coordinate", "routeExpectation": "/coordinate"}]},
            {"id": "OBSERVER", "name": "Observer", "runtimeRoleId": "OBSERVER", "landingType": "OPERATIONAL", "landingRoute": "/observe", "capabilityIds": ["CAP-O"], "navigation": [{"label": "Observe", "routeExpectation": "/observe"}]},
        ]
        evidence = self.role_navigation_evidence_for(roles, [])
        routes = {role["runtimeRoleId"]: role["landingRoute"] for role in evidence["roles"]}
        self.assertEqual({"COORDINATOR": "/coordinate", "OBSERVER": "/observe"}, routes)

    def test_146_v110_generic_non_english_role_navigation_fixture(self):
        roles = [
            {"id": "ROLE_UNO", "name": "Revisor", "runtimeRoleId": "ROLE_UNO", "landingType": "OPERATIONAL", "landingRoute": "/pagina-uno", "capabilityIds": ["CAP-UNO"], "navigation": [{"label": "Pagina Uno", "routeExpectation": "/pagina-uno"}]},
            {"id": "ROLE_DEUX", "name": "Observateur", "runtimeRoleId": "ROLE_DEUX", "landingType": "OPERATIONAL", "landingRoute": "/page-deux", "capabilityIds": ["CAP-DEUX"], "navigation": [{"label": "Page Deux", "routeExpectation": "/page-deux"}]},
        ]
        evidence = self.role_navigation_evidence_for(roles, [])
        routes = {role["runtimeRoleId"]: role["landingRoute"] for role in evidence["roles"]}
        self.assertEqual({"ROLE_UNO": "/pagina-uno", "ROLE_DEUX": "/page-deux"}, routes)


if __name__ == "__main__":
    unittest.main()
