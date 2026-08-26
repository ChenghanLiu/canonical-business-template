import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
AGENT = ROOT / "requirement-workflow" / "repair" / "repair_agent.py"
spec = importlib.util.spec_from_file_location("repair_agent", AGENT)
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)


def finding(fid, category="RESPONSIVE_LAYOUT", repair_class="RESPONSIVE_REPAIR", route="/admin", evidence=True):
    return {
        "findingId": fid,
        "category": category,
        "severity": "HIGH",
        "title": "fixture finding",
        "expected": "expected",
        "actual": "actual",
        "evidence": [{"type": "GEOMETRY", "actual": "x"}] if evidence else [],
        "affectedRoutes": [route],
        "affectedFiles": [],
        "repairScope": "CUSTOMER_CODE",
        "suggestedRepairClass": repair_class,
    }


def group(gid, scope="CUSTOMER_CODE", klass="RESPONSIVE_REPAIR", fids=None, priority="P1"):
    return {
        "repairGroupId": gid,
        "repairScope": scope,
        "suggestedRepairClass": klass,
        "priority": priority,
        "findingIds": fids or [gid + "-F1"],
        "affectedFiles": [],
        "affectedRoutes": ["/admin"],
        "summary": "fixture",
    }


def prepare_project(root):
    project = root / "customer"
    files = {
        "frontend/src/styles.css": ".admin-main { width: 100%; }\n",
        "frontend/src/views/LoginView.vue": "<script setup lang=\"ts\">\nimport { ref } from 'vue'\nconst registerMode = ref(false)\nfunction submit(){ try { await auth.login(form.username, form.password); router.push(defaultRouteFor(auth)) } catch (e) { ElMessage.error(authClass === 'BAD_CREDENTIALS' ? t('auth.badCredentials') : (apiMessage(e) || t('auth.loginFailed'))) } }\n</script>\n<template><el-form v-if=\"!registerMode\" label-position=\"top\" @submit.prevent=\"submit\"></el-form></template>\n",
        "frontend/src/views/user/AccountCenterView.vue": "<template><button></button></template>\n",
        "frontend/src/views/user/ResourcesView.vue": "<template><button></button></template>\n",
        "frontend/src/appMeta.ts": "export const appName = 'WrongTerm Clinic'\n",
        "frontend/src/locales/zh-CN.ts": "export default { app: 'WrongTerm' }\n",
        "frontend/package.json": "{\"scripts\":{\"build\":\"echo build\"}}\n",
    }
    for rel, content in files.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return project


def write_inputs(root, p6_groups, p6_findings, p5_groups=None, p5_findings=None, p6_status="REPAIR_REQUIRED"):
    for name in ["p1", "p2", "p3", "p4", "p5", "p6"]:
        (root / name).mkdir(parents=True, exist_ok=True)
    roles = {"roles": [
        {"runtimeRoleId": "OWNER", "displayName": "宠物主人", "workspace": "account", "landingRoute": "/account", "demoAccount": {"username": "owner1", "password": "user123", "enabled": True, "displayName": "宠物主人", "role": "OWNER"}},
        {"runtimeRoleId": "VET", "displayName": "兽医", "workspace": "worker", "landingRoute": "/tasks", "demoAccount": {"username": "vet1", "password": "user123", "enabled": True, "displayName": "兽医", "role": "VET"}},
        {"runtimeRoleId": "RECEPTION", "displayName": "前台", "workspace": "operations", "landingRoute": "/admin", "demoAccount": {"username": "reception1", "password": "user123", "enabled": True, "displayName": "前台", "role": "RECEPTION"}},
        {"runtimeRoleId": "ADMIN", "displayName": "系统管理员", "workspace": "admin", "landingRoute": "/admin", "demoAccount": {"username": "admin1", "password": "user123", "enabled": True, "displayName": "系统管理员", "role": "ADMIN"}},
    ]}
    (root / "p4" / "role-materialization-evidence.yaml").write_text(json.dumps(roles, ensure_ascii=False), encoding="utf-8")
    (root / "p4" / "runtime-policy-evidence.yaml").write_text(json.dumps({"entryPolicy": {"frontendUrl": "http://localhost:8094/"}}, ensure_ascii=False), encoding="utf-8")
    p5_groups = p5_groups or []
    p5_findings = p5_findings or []
    (root / "p5" / "validation-result.json").write_text(json.dumps({"status": "PASS", "findings": p5_findings}), encoding="utf-8")
    (root / "p5" / "repair-handoff.json").write_text(json.dumps({"overallStatus": "PASS", "repairGroups": p5_groups, "environmentBlockers": []}), encoding="utf-8")
    (root / "p6" / "visual-validation-result.json").write_text(json.dumps({"status": p6_status, "findings": p6_findings}), encoding="utf-8")
    (root / "p6" / "repair-handoff.json").write_text(json.dumps({"overallStatus": p6_status, "repairGroups": p6_groups, "environmentBlockers": []}), encoding="utf-8")


def run_fixture(p6_groups, p6_findings, project=True, **kwargs):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        customer = prepare_project(root) if project else root / "missing"
        if project and kwargs.get("mutate_project"):
            kwargs["mutate_project"](customer)
        write_inputs(root, p6_groups, p6_findings, kwargs.get("p5_groups"), kwargs.get("p5_findings"), kwargs.get("p6_status", "REPAIR_REQUIRED"))
        argv = [
            "--project", str(customer),
            "--p1-dir", str(root / "p1"),
            "--p2-dir", str(root / "p2"),
            "--p3-dir", str(root / "p3"),
            "--p4-dir", str(root / "p4"),
            "--p5-result", str(root / "p5" / "validation-result.json"),
            "--p5-handoff", str(root / "p5" / "repair-handoff.json"),
            "--p6-result", str(root / "p6" / "visual-validation-result.json"),
            "--p6-handoff", str(root / "p6" / "repair-handoff.json"),
            "--output-dir", str(root / "p7"),
            "--base-url", "http://localhost:8094",
            "--docker-timeout-seconds", "1",
            "--skip-validation",
        ]
        if kwargs.get("replay_evidence"):
            replay_path = root / "replay-browser-evidence.json"
            replay_path.write_text(json.dumps(kwargs["replay_evidence"]), encoding="utf-8")
            argv.extend(["--replay-browser-evidence-file", str(replay_path)])
        if kwargs.get("fresh_replay_evidence"):
            fresh_path = root / "fresh-replay-evidence.json"
            fresh_path.write_text(json.dumps(kwargs["fresh_replay_evidence"]), encoding="utf-8")
            argv.extend(["--fresh-replay-evidence-file", str(fresh_path)])
        if kwargs.get("live_browser_evidence"):
            live_path = root / "live-browser-evidence.json"
            live_path.write_text(json.dumps(kwargs["live_browser_evidence"]), encoding="utf-8")
            argv.extend(["--live-browser-evidence-file", str(live_path)])
        args = agent.build_parser().parse_args(argv)
        result, handoff = agent.run(args)
        changed = {}
        if customer.exists():
            for rel in ["frontend/src/styles.css", "frontend/src/views/LoginView.vue", "frontend/src/views/user/AccountCenterView.vue", "frontend/src/views/user/ResourcesView.vue", "frontend/src/appMeta.ts", "frontend/src/locales/zh-CN.ts"]:
                changed[rel] = (customer / rel).read_text(encoding="utf-8")
        return result, handoff, changed


class P7RepairAgentTests(unittest.TestCase):
    def test_empty_handoff_passes_without_edits(self):
        result, handoff, _ = run_fixture([], [], p6_status="PASS")
        self.assertEqual("PASS", result["status"])
        self.assertEqual(0, result["repairGroupsReceived"])
        self.assertEqual([], handoff["repairedGroups"])

    def test_customer_css_repair_fixture(self):
        result, handoff, changed = run_fixture([group("P6-RG-004")], [finding("P6-RG-004-F1")])
        self.assertEqual("PARTIAL", result["status"])
        self.assertNotIn("P7-RG P6-RG-004", changed["frontend/src/styles.css"])
        self.assertEqual([], handoff["repairedGroups"])
        self.assertEqual(["P6-RG-004-F1"], handoff["unrepairedFindings"])
        self.assertEqual(1, result["groupsRolledBackIneffective"])
        self.assertEqual(0, result["findingsRemainingUnverified"])

    def test_customer_copy_and_dead_surface_route_no_generic_repair(self):
        copy_group = group("P6-RG-COPY", klass="CUSTOMER_COPY_REPAIR")
        dead_group = group("P6-RG-DEAD", klass="SURFACE_POLICY_REPAIR")
        result, _, _ = run_fixture([copy_group, dead_group], [finding("P6-RG-COPY-F1", category="CUSTOMER_COPY", repair_class="CUSTOMER_COPY_REPAIR"), finding("P6-RG-DEAD-F1", category="DEAD_SURFACE", repair_class="SURFACE_POLICY_REPAIR")])
        self.assertEqual("PARTIAL", result["status"])
        self.assertEqual(1, result["groupsKept"])
        self.assertEqual(1, result["groupsRolledBackIneffective"])

    def test_login_ux_repair_fixture(self):
        result, _, changed = run_fixture([group("P6-RG-LOGIN", klass="LOGIN_UX_REPAIR", priority="P2")], [finding("P6-RG-LOGIN-F1", category="LOGIN_UX", repair_class="LOGIN_UX_REPAIR", route="/login")])
        self.assertEqual("PASS", result["status"])
        self.assertIn("loginErrorMessage", changed["frontend/src/views/LoginView.vue"])
        self.assertIn("role=\"alert\"", changed["frontend/src/views/LoginView.vue"])
        self.assertEqual(1, result["groupsKept"])
        self.assertEqual(1, result["targetCriteriaPassed"])
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", result["groupResults"][0]["status"])

    def test_layout_accessibility_repair_fixture(self):
        result, _, changed = run_fixture([group("P6-RG-A11Y", klass="LAYOUT_REPAIR", priority="P3", fids=["A11Y"])], [finding("A11Y", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/account")])
        self.assertEqual("PASS", result["status"])
        self.assertIn("aria-label=", changed["frontend/src/views/user/AccountCenterView.vue"])
        self.assertEqual(1, result["groupsKept"])
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", result["groupResults"][0]["status"])

    def test_upstream_scopes_are_not_patched(self):
        for scope in ["P4_FRAMEWORK", "P3_PLAN", "P2_MAPPING", "P1_REQUIREMENT", "UNKNOWN"]:
            result, _, changed = run_fixture([group("G-" + scope, scope=scope)], [finding("G-" + scope + "-F1")])
            self.assertEqual("ROUTED_UPSTREAM", result["status"])
            self.assertNotIn("P7-RG", changed["frontend/src/styles.css"])

    def test_environment_missing_project_blocks(self):
        result, handoff, _ = run_fixture([group("P6-RG-004")], [finding("P6-RG-004-F1")], project=False)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(1, result["groupsEnvironmentBlocked"])
        self.assertEqual([], handoff["repairedGroups"])

    def test_mixed_handoff_partial(self):
        result, _, _ = run_fixture([group("P6-RG-004"), group("P4-G", scope="P4_FRAMEWORK")], [finding("P6-RG-004-F1"), finding("P4-G-F1")])
        self.assertEqual("PARTIAL", result["status"])
        self.assertEqual(0, result["groupsRepaired"])
        self.assertEqual(1, result["groupsRoutedUpstream"])

    def test_allowed_path_guard_rejects_outside_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            customer = prepare_project(root)
            plan = agent.RepairGroupPlan("BAD", "P6", "CUSTOMER_CODE", "RESPONSIVE_REPAIR", "P1", ["F"], ["../outside"], ["../outside"], ["x"], [], "LOW")
            ctx = type("C", (), {"project": customer})()
            with self.assertRaises(ValueError):
                agent.write_text_guarded(ctx.project, "../outside", "x", plan.allowedPaths)

    def test_framework_immutability_and_pending_revalidation(self):
        result, handoff, _ = run_fixture([group("P6-RG-LOGIN", klass="LOGIN_UX_REPAIR")], [finding("P6-RG-LOGIN-F1", category="LOGIN_UX", repair_class="LOGIN_UX_REPAIR", route="/login")])
        self.assertEqual(0, result["frameworkChangesByP7"])
        self.assertEqual(0, result["upstreamArtifactChangesByP7"])
        self.assertEqual("REPAIR_APPLIED_PENDING_REVALIDATION", result["groupResults"][0]["findingsState"])
        self.assertEqual(["P6"], handoff["requiredValidators"])

    def test_bounded_attempts(self):
        result, _, _ = run_fixture([group("P6-RG-LOGIN", klass="LOGIN_UX_REPAIR")], [finding("P6-RG-LOGIN-F1", category="LOGIN_UX", repair_class="LOGIN_UX_REPAIR", route="/login")])
        self.assertLessEqual(result["groupResults"][0]["attempts"], 2)

    def test_v13_plan_includes_strategy_hypothesis_replay_context_criteria_impact_guard_and_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            customer = prepare_project(root)
            write_inputs(root, [group("P6-RG-LOGIN", klass="LOGIN_UX_REPAIR")], [finding("P6-RG-LOGIN-F1", category="LOGIN_UX", repair_class="LOGIN_UX_REPAIR", route="/login")])
            args = agent.build_parser().parse_args([
                "--project", str(customer),
                "--p1-dir", str(root / "p1"),
                "--p2-dir", str(root / "p2"),
                "--p3-dir", str(root / "p3"),
                "--p4-dir", str(root / "p4"),
                "--p5-result", str(root / "p5" / "validation-result.json"),
                "--p5-handoff", str(root / "p5" / "repair-handoff.json"),
                "--p6-result", str(root / "p6" / "visual-validation-result.json"),
                "--p6-handoff", str(root / "p6" / "repair-handoff.json"),
                "--output-dir", str(root / "p7"),
                "--skip-validation",
            ])
            agent.run(args)
            plan = json.loads((root / "p7" / "repair-plan.json").read_text(encoding="utf-8"))["groups"][0]
            version = json.loads((root / "p7" / "repair-result.json").read_text(encoding="utf-8"))["p7Version"]
        self.assertEqual("1.6", version)
        self.assertTrue(plan["snapshot"])
        self.assertIn("impactAnalysis", plan)
        self.assertIn("successCriteria", plan)
        self.assertIn("regressionGuardPlan", plan)
        self.assertIn("repairStrategy", plan)
        self.assertIn("rootCauseHypotheses", plan)
        self.assertIn("strategyConfidence", plan)
        self.assertEqual(3, plan["attemptBudget"])
        self.assertIn("validatorCheckContexts", plan)
        self.assertIn("validationFidelityPlan", plan)
        self.assertIn("requiredReplayChecks", plan)
        self.assertIn("freshEvidenceCapturePlan", plan)
        self.assertIn("runtimeRefreshPlan", plan)
        self.assertIn("assetFreshnessPlan", plan)
        self.assertEqual("VISIBILITY", plan["successCriteria"][0]["checkType"])

    def test_v12_strategy_registry_covers_required_classes(self):
        for klass in ["LAYOUT_REPAIR", "RESPONSIVE_REPAIR", "MEDIA_PRESENTATION_REPAIR", "CUSTOMER_COPY_REPAIR", "LOGIN_UX_REPAIR", "SURFACE_POLICY_REPAIR", "CHART_RENDERING_REPAIR", "ROUTE_REPAIR", "UI_WIRING_REPAIR"]:
            strategy = agent.strategy_for(klass)
            self.assertEqual(klass, strategy["repairClass"])
            self.assertIn("requiredEvidence", strategy)
            self.assertIn("retryAdaptationRules", strategy)

    def test_v12_responsive_root_cause_child_kept(self):
        def mutate(customer):
            (customer / "frontend/src/styles.css").write_text(".fixture-overflow-child { min-width: 900px; }\n", encoding="utf-8")
        result, _, changed = run_fixture([group("P6-RG-RESP")], [finding("P6-RG-RESP-F1")], mutate_project=mutate)
        self.assertEqual("PASS", result["status"])
        self.assertIn("P7-V1.2-targeted-responsive-fix", changed["frontend/src/styles.css"])
        self.assertEqual(1, result["groupResults"][0]["attempts"])
        self.assertEqual([], result["groupResults"][0]["failureReasons"])

    def test_v12_wrong_selector_retry_adapts_to_rendered_selector(self):
        def mutate(customer):
            (customer / "frontend/src/styles.css").write_text("/* WRONG_SELECTOR_FIXTURE */\n.actual-overflow-source { min-width: 900px; }\n", encoding="utf-8")
        result, _, changed = run_fixture([group("P6-RG-WRONG-SEL")], [finding("P6-RG-WRONG-SEL-F1")], mutate_project=mutate)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(2, result["groupResults"][0]["attempts"])
        self.assertIn("WRONG_SELECTOR_OR_COMPONENT", result["groupResults"][0]["failureReasons"])
        self.assertIn(".actual-overflow-source", changed["frontend/src/styles.css"])

    def test_v12_attempt_exhaustion_rolls_back_and_rejects_identical_retry(self):
        result, _, changed = run_fixture([group("P6-RG-GENERIC")], [finding("P6-RG-GENERIC-F1")])
        self.assertEqual("PARTIAL", result["status"])
        self.assertEqual("ROLLED_BACK_INEFFECTIVE", result["groupResults"][0]["status"])
        self.assertIn("PATCH_TOO_BROAD", result["groupResults"][0]["failureReasons"])
        self.assertIn("ROOT_CAUSE_MISIDENTIFIED", result["groupResults"][0]["failureReasons"])
        self.assertNotIn("P7-RG", changed["frontend/src/styles.css"])
        self.assertEqual(1, result["groupsAttemptExhausted"])

    def test_v12_stale_bundle_retry_refreshes_runtime_evidence(self):
        def mutate(customer):
            (customer / "frontend/src/styles.css").write_text("/* STALE_BUNDLE_FIXTURE */\n.fixture-overflow-child { min-width: 900px; }\n", encoding="utf-8")
        result, _, changed = run_fixture([group("P6-RG-STALE")], [finding("P6-RG-STALE-F1")], mutate_project=mutate)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(2, result["groupResults"][0]["attempts"])
        self.assertIn("STALE_RUNTIME_BUNDLE", result["groupResults"][0]["failureReasons"])
        self.assertIn("P7-V1.2-bundle-refreshed", changed["frontend/src/styles.css"])

    def test_v12_shortcut_detection_flags_masking_patterns(self):
        shortcuts = agent.detect_shortcut_patterns(".x{display:none;visibility:hidden;transform: scale(.8);overflow-x:hidden}")
        self.assertIn("display:none", shortcuts)
        self.assertIn("visibility:hidden", shortcuts)
        self.assertIn("transform hack", shortcuts)
        self.assertIn("overflow:hidden masking", shortcuts)

    def test_v14_fresh_single_check_replay_pass_allows_keep_without_using_baseline_failure(self):
        def mutate(customer):
            (customer / "frontend/src/views/user/ResourcesView.vue").write_text("<template><el-select></el-select></template>\n", encoding="utf-8")
        p6_finding = {
            **finding("A11Y", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "fingerprint": "abc",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        baseline_replay = {"sourceEvidenceKind": "HISTORICAL_P6_EVIDENCE", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}]}
        fresh = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_P6_BROWSER_SAMPLE", "pages": [{"sampleCollector": "P6_BROWSER_SAMPLE_PIPELINE", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"missingControlNames": []}}]}
        result, _, changed = run_fixture([group("P6-RG-A11Y", klass="LAYOUT_REPAIR", priority="P3", fids=["A11Y"])], [p6_finding], replay_evidence=baseline_replay, fresh_replay_evidence=fresh, mutate_project=mutate)
        group_result = result["groupResults"][0]
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", group_result["status"])
        self.assertEqual("EXACT_CHECK_REPLAY", group_result["validationFidelity"])
        self.assertIn("data-p7-a11y-select", changed["frontend/src/views/user/ResourcesView.vue"])
        self.assertEqual(1, result["validatorChecksPassed"])
        self.assertEqual(1, result["freshValidatorReplayPassed"])
        self.assertEqual(1, result["singleChecksExecutedFromFullFidelitySamples"])
        self.assertEqual(1, result["liveBrowserSampleCollectorInvocations"])
        self.assertEqual(1, result["liveBrowserSampleCollectorSuccesses"])
        self.assertEqual(0, result["historicalEvidenceUsedAsPostPatchActual"])

    def test_v13_accessibility_false_positive_replay_fail_rolls_back(self):
        p6_finding = {
            **finding("RES-A11Y", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "fingerprint": "95168d12d58512d0",
            "expected": "visible controls have text, aria-label, title, or input label",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        replay = {"sourceEvidenceKind": "HISTORICAL_P6_EVIDENCE", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}]}
        fresh_fail = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "pages": [{"sampleCollector": "P6_BROWSER_SAMPLE_PIPELINE", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}]}
        result, _, changed = run_fixture([group("P6-RG-002", klass="LAYOUT_REPAIR", priority="P3", fids=["RES-A11Y"])], [p6_finding], replay_evidence=replay, fresh_replay_evidence=fresh_fail)
        group_result = result["groupResults"][0]
        self.assertEqual("ROLLED_BACK_INEFFECTIVE", group_result["status"])
        self.assertIn("PATCH_DID_NOT_AFFECT_RENDERED_PATH", group_result["failureReasons"])
        self.assertNotIn("P7-V1.2-accessible-control-fix", changed["frontend/src/views/user/ResourcesView.vue"])
        self.assertEqual(0, result["groupsKept"])
        self.assertEqual(1, result["validatorChecksFailed"])
        self.assertEqual(0, result["unsafeApproximateKeeps"])
        self.assertEqual(0, result["historicalEvidenceUsedAsPostPatchActual"])
        self.assertGreater(result["liveBrowserSampleCollectorInvocations"], 0)

    def test_v15_rejects_source_compatibility_sample_for_exact_replay_keep(self):
        def mutate(customer):
            (customer / "frontend/src/styles.css").write_text(".fixture-overflow-child { min-width: 900px; }\n", encoding="utf-8")

        p6_finding = {
            **finding("OVERFLOW", category="RESPONSIVE_LAYOUT", repair_class="RESPONSIVE_REPAIR", route="/admin"),
            "checkId": "P6-HORIZONTAL-OVERFLOW",
            "evidence": [{"type": "GEOMETRY", "route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "actual": {"clientWidth": 390, "documentScrollWidth": 406}}],
            "affectedRoles": ["ADMIN"],
        }
        fake = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "pages": [{"captureMode": "CURRENT_RUNTIME_SOURCE_COMPATIBILITY", "route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "geometry": {"clientWidth": 390, "documentScrollWidth": 390}}]}
        result, _, _ = run_fixture([group("P6-RG-004", klass="RESPONSIVE_REPAIR", priority="P1", fids=["OVERFLOW"])], [p6_finding], fresh_replay_evidence=fake, mutate_project=mutate)
        self.assertEqual("ROLLED_BACK_UNVERIFIABLE", result["groupResults"][0]["status"])
        self.assertEqual(1, result["sampleCollectionFailures"])
        self.assertEqual(1, result["liveBrowserSampleCollectorInvocations"])
        self.assertEqual(0, result["liveBrowserSampleCollectorSuccesses"])
        self.assertEqual(1, result["liveBrowserSampleCollectorFailures"])
        self.assertEqual(0, result["singleChecksExecutedFromFullFidelitySamples"])

    def test_v13_context_mismatch_does_not_keep(self):
        p6_finding = {
            **finding("CTX", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        replay = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "pages": [{"route": "/resources", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "accessibility": {"missingControlNames": []}}]}
        result, _, _ = run_fixture([group("P6-RG-CTX", klass="LAYOUT_REPAIR", priority="P3", fids=["CTX"])], [p6_finding], fresh_replay_evidence=replay)
        self.assertEqual("ROLLED_BACK_UNVERIFIABLE", result["groupResults"][0]["status"])
        self.assertEqual(1, result["validatorChecksContextMismatch"])

    def test_v14_capture_failure_does_not_fall_back_to_historical_evidence(self):
        p6_finding = {
            **finding("NR", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        historical_pass = {"sourceEvidenceKind": "HISTORICAL_P6_EVIDENCE", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"missingControlNames": []}}]}
        fresh_failed = {"captureFailed": True, "notes": "browser could not capture current runtime"}
        result, _, _ = run_fixture([group("P6-RG-NR", klass="LAYOUT_REPAIR", priority="P3", fids=["NR"])], [p6_finding], replay_evidence=historical_pass, fresh_replay_evidence=fresh_failed)
        self.assertEqual("ROLLED_BACK_UNVERIFIABLE", result["groupResults"][0]["status"])
        self.assertEqual(1, result["validatorChecksNotReplayable"])
        self.assertEqual(0, result["historicalEvidenceUsedAsPostPatchActual"])

    def test_v14_previous_attempt_fresh_evidence_is_rejected_as_stale(self):
        p6_finding = {
            **finding("STALE", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        stale_fresh = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "attemptId": "previous-attempt", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "attemptId": "previous-attempt", "accessibility": {"missingControlNames": []}}]}
        result, _, _ = run_fixture([group("P6-RG-STALE-EVIDENCE", klass="LAYOUT_REPAIR", priority="P3", fids=["STALE"])], [p6_finding], fresh_replay_evidence=stale_fresh)
        self.assertEqual("ROLLED_BACK_UNVERIFIABLE", result["groupResults"][0]["status"])
        self.assertEqual(1, result["staleReplayEvidenceRejected"])
        self.assertEqual(1, result["currentAttemptEvidenceRejected"])

    def test_v16_p7_invokes_authoritative_p6_collector_for_full_fidelity_sample(self):
        def mutate(customer):
            (customer / "frontend/src/views/user/ResourcesView.vue").write_text("<template><el-select></el-select></template>\n", encoding="utf-8")

        p6_finding = {
            **finding("LIVE-A11Y", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"missingControlNames": []}}]}
        result, _, _ = run_fixture([group("P6-RG-002", klass="LAYOUT_REPAIR", priority="P3", fids=["LIVE-A11Y"])], [p6_finding], live_browser_evidence=live, mutate_project=mutate)
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", result["groupResults"][0]["status"])
        self.assertEqual(1, result["liveBrowserSampleCollectorInvocations"])
        self.assertEqual(1, result["liveBrowserSampleCollectorSuccesses"])
        self.assertEqual(0, result["liveBrowserSampleCollectorFailures"])
        self.assertEqual(1, result["fullFidelitySamplesCollected"])
        self.assertEqual(1, result["singleChecksExecutedFromFullFidelitySamples"])

    def test_v16_multi_context_requires_both_live_samples(self):
        def mutate(customer):
            (customer / "frontend/src/styles.css").write_text(".fixture-overflow-child { min-width: 900px; }\n", encoding="utf-8")

        findings = [
            {**finding("ADMIN-OVER", category="RESPONSIVE_LAYOUT", repair_class="RESPONSIVE_REPAIR", route="/admin"), "checkId": "P6-HORIZONTAL-OVERFLOW", "evidence": [{"type": "GEOMETRY", "route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "actual": {"clientWidth": 390, "documentScrollWidth": 406}}], "affectedRoles": ["ADMIN"]},
            {**finding("REC-OVER", category="RESPONSIVE_LAYOUT", repair_class="RESPONSIVE_REPAIR", route="/admin"), "checkId": "P6-HORIZONTAL-OVERFLOW", "evidence": [{"type": "GEOMETRY", "route": "/admin", "role": "RECEPTION", "viewport": {"width": 390, "height": 844}, "actual": {"clientWidth": 390, "documentScrollWidth": 406}}], "affectedRoles": ["RECEPTION"]},
        ]
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [
            {"route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "geometry": {"clientWidth": 390, "documentScrollWidth": 390}},
            {"route": "/admin", "role": "RECEPTION", "viewport": {"width": 390, "height": 844}, "geometry": {"clientWidth": 390, "documentScrollWidth": 390}},
        ]}
        result, _, _ = run_fixture([group("P6-RG-004", klass="RESPONSIVE_REPAIR", priority="P1", fids=["ADMIN-OVER", "REC-OVER"])], findings, live_browser_evidence=live, mutate_project=mutate)
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", result["groupResults"][0]["status"])
        self.assertEqual(2, result["liveBrowserSampleCollectorInvocations"])
        self.assertEqual(2, result["fullFidelitySamplesCollected"])
        self.assertEqual(2, result["singleChecksExecutedFromFullFidelitySamples"])

    def test_v16_failed_context_blocks_keep(self):
        def mutate(customer):
            (customer / "frontend/src/styles.css").write_text(".fixture-overflow-child { min-width: 900px; }\n", encoding="utf-8")

        findings = [
            {**finding("ADMIN-OVER", category="RESPONSIVE_LAYOUT", repair_class="RESPONSIVE_REPAIR", route="/admin"), "checkId": "P6-HORIZONTAL-OVERFLOW", "evidence": [{"type": "GEOMETRY", "route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "actual": {"clientWidth": 390, "documentScrollWidth": 406}}], "affectedRoles": ["ADMIN"]},
            {**finding("REC-OVER", category="RESPONSIVE_LAYOUT", repair_class="RESPONSIVE_REPAIR", route="/admin"), "checkId": "P6-HORIZONTAL-OVERFLOW", "evidence": [{"type": "GEOMETRY", "route": "/admin", "role": "RECEPTION", "viewport": {"width": 390, "height": 844}, "actual": {"clientWidth": 390, "documentScrollWidth": 406}}], "affectedRoles": ["RECEPTION"]},
        ]
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [
            {"route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "geometry": {"clientWidth": 390, "documentScrollWidth": 390}},
        ]}
        result, _, _ = run_fixture([group("P6-RG-004", klass="RESPONSIVE_REPAIR", priority="P1", fids=["ADMIN-OVER", "REC-OVER"])], findings, live_browser_evidence=live, mutate_project=mutate)
        self.assertEqual("ROLLED_BACK_UNVERIFIABLE", result["groupResults"][0]["status"])
        self.assertEqual(2, result["liveBrowserSampleCollectorInvocations"])
        self.assertEqual(1, result["liveBrowserSampleCollectorSuccesses"])
        self.assertEqual(1, result["liveBrowserSampleCollectorFailures"])

    def test_v16_retry_collects_new_sample_and_rejects_stale_attempt_sample(self):
        def mutate(customer):
            (customer / "frontend/src/styles.css").write_text("/* WRONG_SELECTOR_FIXTURE */\n.actual-overflow-source { min-width: 900px; }\n", encoding="utf-8")

        p6_finding = {
            **finding("OVER", category="RESPONSIVE_LAYOUT", repair_class="RESPONSIVE_REPAIR", route="/admin"),
            "checkId": "P6-HORIZONTAL-OVERFLOW",
            "evidence": [{"type": "GEOMETRY", "route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "actual": {"clientWidth": 390, "documentScrollWidth": 406}}],
            "affectedRoles": ["ADMIN"],
        }
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "geometry": {"clientWidth": 390, "documentScrollWidth": 390}}]}
        result, _, _ = run_fixture([group("P6-RG-WRONG-SEL", klass="RESPONSIVE_REPAIR", priority="P1", fids=["OVER"])], [p6_finding], live_browser_evidence=live, mutate_project=mutate)
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", result["groupResults"][0]["status"])
        self.assertEqual(2, result["groupResults"][0]["attempts"])
        self.assertEqual(2, result["liveBrowserSampleCollectorInvocations"])

        stale = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "attemptId": "previous-attempt", "geometry": {"clientWidth": 390, "documentScrollWidth": 390}}]}
        stale_result, _, _ = run_fixture([group("P6-RG-WRONG-SEL", klass="RESPONSIVE_REPAIR", priority="P1", fids=["OVER"])], [p6_finding], live_browser_evidence=stale, mutate_project=mutate)
        self.assertEqual("ROLLED_BACK_UNVERIFIABLE", stale_result["groupResults"][0]["status"])
        self.assertGreaterEqual(stale_result["staleReplayEvidenceRejected"], 1)


if __name__ == "__main__":
    unittest.main()
