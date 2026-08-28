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
        "frontend/src/views/user/AccountCenterView.vue": "<script setup lang=\"ts\">\nimport EntityMediaEditor from '../../components/ui/EntityMediaEditor.vue'\n</script>\n<template><EntityMediaEditor owner-type=\"USER\" slot-name=\"AVATAR\" /><button></button></template>\n",
        "frontend/src/views/user/ResourcesView.vue": "<script setup lang=\"ts\">\nimport FilterBar from '../../components/ui/FilterBar.vue'\n</script>\n<template><FilterBar search=\"\" /><button></button></template>\n",
        "frontend/src/components/ui/SearchInput.vue": "<script setup lang=\"ts\">\ndefineProps<{ modelValue?: string; placeholder?: string }>()\n</script>\n<template><el-input :model-value=\"modelValue\" :placeholder=\"placeholder\" /></template>\n",
        "frontend/src/components/ui/EntityMediaEditor.vue": "<template><el-upload drag></el-upload></template>\n",
        "frontend/src/components/ui/FilterBar.vue": "<script setup lang=\"ts\">\nimport SearchInput from './SearchInput.vue'\n</script>\n<template><SearchInput /><el-select></el-select></template>\n",
        "frontend/src/appMeta.ts": "export const appName = 'WrongTerm Clinic'\n",
        "frontend/src/locales/zh-CN.ts": "export default { app: 'WrongTerm' }\n",
        "frontend/package.json": "{\"scripts\":{\"build\":\"echo build\"}}\n",
        "frontend/Dockerfile": "FROM node:22-alpine AS build\nWORKDIR /workspace\nCOPY package*.json ./\nRUN npm ci\nCOPY . .\nRUN npm run build\nFROM nginx:1.27-alpine\nCOPY --from=build /workspace/dist /usr/share/nginx/html\n",
        "frontend/.dockerignore": "node_modules/\ndist/\n*.log\n",
        "docker-compose.yml": "services:\n  frontend:\n    build:\n      context: ./frontend\n    ports:\n      - \"8094:80\"\n",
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
        if kwargs.get("max_attempts"):
            argv.extend(["--max-attempts", str(kwargs["max_attempts"])])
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
            for rel in ["frontend/src/styles.css", "frontend/src/views/LoginView.vue", "frontend/src/views/user/AccountCenterView.vue", "frontend/src/views/user/ResourcesView.vue", "frontend/src/components/ui/EntityMediaEditor.vue", "frontend/src/components/ui/FilterBar.vue", "frontend/src/components/ui/SearchInput.vue", "frontend/src/appMeta.ts", "frontend/src/locales/zh-CN.ts"]:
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
        self.assertEqual("1.16", version)
        self.assertTrue(plan["snapshot"])
        self.assertIn("impactAnalysis", plan)
        self.assertIn("successCriteria", plan)
        self.assertIn("regressionGuardPlan", plan)
        self.assertIn("repairStrategy", plan)
        self.assertIn("rootCauseHypotheses", plan)
        self.assertIn("strategyConfidence", plan)
        self.assertEqual(3, plan["attemptBudget"])
        self.assertEqual("ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME", agent.PROVEN_ELEMENT_PLUS_ACCESSIBILITY_STRATEGIES["ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME"]["strategyId"])
        self.assertIn("validatorCheckContexts", plan)
        self.assertIn("domVerificationTargets", plan)
        self.assertIn("patchIntentContracts", plan)
        self.assertIn("validationFidelityPlan", plan)
        self.assertIn("requiredReplayChecks", plan)
        self.assertIn("freshEvidenceCapturePlan", plan)
        self.assertIn("runtimeRefreshPlan", plan)
        self.assertIn("assetFreshnessPlan", plan)
        self.assertEqual("VISIBILITY", plan["successCriteria"][0]["checkType"])

    def test_v111_upload_helper_is_vue_template_ref_type_safe(self):
        helper = agent.upload_accessibility_helper(True)
        self.assertIn("function p7RegisterUploadScope(value: unknown, index: number)", helper)
        self.assertIn("function p7UploadScopeRoot(value: unknown): HTMLElement | null", helper)
        self.assertIn("(value as { $el?: unknown }).$el", helper)
        self.assertNotIn("function p7RegisterUploadScope(el: Element | null", helper)
        self.assertNotIn(": any", helper)

    def test_v111_upload_patch_preserves_scoped_ownership_and_no_global_query(self):
        text = """<script setup lang="ts">
import { ref } from 'vue'
</script>
<template><el-upload drag></el-upload><el-upload drag></el-upload></template>
"""
        patched = agent.repair_element_plus_upload(text, "Upload profile image")
        self.assertEqual(2, patched.count('data-p7-a11y-mechanic="EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA"'))
        self.assertIn("p7RegisterUploadScope(el, 0)", patched)
        self.assertIn("p7RegisterUploadScope(el, 1)", patched)
        self.assertIn(".querySelector('input[type=\"file\"].el-upload__input')", patched)
        self.assertNotIn("document.querySelector", patched)

    def test_v111_freshness_current_dist_matches_served_asset(self):
        dist = {"status": "PASS", "entryScripts": ["/assets/index-NEW.js"], "assets": [{"normalizedPath": "/assets/index-NEW.js", "sha256": "abc"}]}
        served = {"status": "PASS", "entryScripts": ["/assets/index-NEW.js"], "assets": [{"normalizedPath": "/assets/index-NEW.js", "sha256": "abc"}]}
        self.assertTrue(agent.comparable_assets(dist, served))

    def test_v111_freshness_detects_new_dist_old_served_asset(self):
        dist = {"status": "PASS", "entryScripts": ["/assets/index-NEW.js"], "assets": [{"normalizedPath": "/assets/index-NEW.js", "sha256": "new"}]}
        served = {"status": "PASS", "entryScripts": ["/assets/index-OLD.js"], "assets": [{"normalizedPath": "/assets/index-OLD.js", "sha256": "old"}]}
        self.assertFalse(agent.comparable_assets(dist, served))

    def test_v111_browser_old_asset_mismatch_blocks_freshness(self):
        prepared = {
            "required": True,
            "status": "FRESH",
            "servedAssetIdentity": {"entryScripts": ["/assets/index-NEW.js"]},
            "buildIdentity": {"buildPassed": True},
        }
        evidence = {"pages": [{"assetIdentity": {"scripts": ["http://localhost:8094/assets/index-OLD.js"]}}]}
        final = agent.finalize_runtime_freshness_with_browser(prepared, evidence)
        self.assertEqual("STALE_BROWSER_ASSET", final["status"])

    def test_v111_source_patch_without_build_cannot_pass_freshness(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            customer = prepare_project(root)
            ctx = type("C", (), {"project": customer, "args": type("A", (), {"skip_validation": False})(), "live_browser_evidence": {}, "fresh_replay_evidence": {}})()
            plan = agent.RepairGroupPlan("P6-RG-FRESH", "P6", "CUSTOMER_CODE", "LAYOUT_REPAIR", "P3", ["F"], ["frontend/src/components/ui/SearchInput.vue"], ["frontend/src/components/ui/SearchInput.vue"], [], [], "LOW")
            plan.validatorCheckContexts = [{"checkId": "P6-ACCESSIBILITY-BASIC"}]
            freshness = agent.prepare_runtime_freshness_for_attempt(ctx, plan, "attempt", "hash", build_passed=False)
        self.assertEqual("UNVERIFIABLE", freshness["status"])

    def transaction_ctx(self, customer):
        args = type("A", (), {"skip_validation": False, "validation_timeout_seconds": 1, "base_url": "http://localhost:8094"})()
        return type("C", (), {
            "project": customer,
            "args": args,
            "runtime_rollback_builds": 0,
            "runtime_rollback_deployments": 0,
            "runtime_rollback_verifications": 0,
            "runtime_refresh_attempts": 0,
            "runtime_refresh_successes": 0,
            "runtime_refresh_failures": 0,
            "repair_transactions_started": 0,
            "repair_transactions_rolled_back": 0,
            "repair_transaction_rollback_failures": 0,
            "repair_transaction_drift_detections": 0,
        })()

    def with_fake_transaction_runtime(self, customer, served_mode="match"):
        rel = "frontend/src/components/ui/SearchInput.vue"

        def current_identity(_project):
            digest = agent.file_hash(customer / rel) or ""
            return {"status": "PASS", "entryScripts": ["/assets/index.js"], "assets": [{"normalizedPath": "/assets/index.js", "sha256": digest}]}

        def served_identity(_base_url):
            if served_mode == "stale":
                return {"status": "PASS", "entryScripts": ["/assets/index.js"], "assets": [{"normalizedPath": "/assets/index.js", "sha256": "stale-runtime"}]}
            return current_identity(customer)

        originals = {
            "build": agent.run_frontend_build_for_transaction,
            "refresh": agent.run_runtime_refresh,
            "dist": agent.capture_dist_asset_identity,
            "served": agent.capture_served_asset_identity,
            "model": agent.deployment_model_for_project,
        }
        agent.run_frontend_build_for_transaction = lambda ctx, commands, reason: {"attempted": True, "status": "PASS", "reason": reason, "commands": []}
        agent.run_runtime_refresh = lambda ctx, model, build_input_identity=None: {"attempted": True, "status": "PASS", "commands": [], "notes": "test refresh"}
        agent.capture_dist_asset_identity = current_identity
        agent.capture_served_asset_identity = served_identity
        agent.deployment_model_for_project = lambda project: {"model": "UNKNOWN", "minimumRefresh": "UNVERIFIABLE", "composeFile": "", "frontendDockerfile": "", "restartAloneSufficient": False, "deploymentBuildMode": {"mode": "HOST_DIST_DEPLOY"}}
        return originals

    def restore_transaction_runtime(self, originals):
        agent.run_frontend_build_for_transaction = originals["build"]
        agent.run_runtime_refresh = originals["refresh"]
        agent.capture_dist_asset_identity = originals["dist"]
        agent.capture_served_asset_identity = originals["served"]
        agent.deployment_model_for_project = originals["model"]

    def test_v112_rollback_redeploy_restores_baseline_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            customer = prepare_project(Path(tmp))
            rel = "frontend/src/components/ui/SearchInput.vue"
            baseline = "<template><el-input /></template>\n"
            (customer / rel).write_text(baseline, encoding="utf-8")
            snapshot = agent.snapshot_files(customer, [rel])
            (customer / rel).write_text("<template><el-input aria-label=\"Search resources\" /></template>\n", encoding="utf-8")
            ctx = self.transaction_ctx(customer)
            originals = self.with_fake_transaction_runtime(customer)
            try:
                evidence = agent.rollback_repair_transaction(ctx, [rel], snapshot, [["npm", "run", "build"]], "tx-rollback", "fixture rejected patch")
                final_text = (customer / rel).read_text(encoding="utf-8")
            finally:
                self.restore_transaction_runtime(originals)
            self.assertEqual("ROLLED_BACK", evidence["status"])
            self.assertEqual("CONSISTENT", evidence["transactionConsistency"])
            self.assertEqual(baseline, final_text)
            self.assertEqual("PASS", evidence["runtimeRefresh"]["status"])

    def test_v112_failed_group_rolls_back_to_latest_committed_source_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            customer = prepare_project(Path(tmp))
            rel = "frontend/src/components/ui/SearchInput.vue"
            committed = "<template><el-input aria-label=\"Search resources\" /></template>\n"
            (customer / rel).write_text(committed, encoding="utf-8")
            snapshot_after_commit = agent.snapshot_files(customer, [rel])
            (customer / rel).write_text(committed + "<!-- failed later group -->\n", encoding="utf-8")
            ctx = self.transaction_ctx(customer)
            originals = self.with_fake_transaction_runtime(customer)
            try:
                evidence = agent.rollback_repair_transaction(ctx, [rel], snapshot_after_commit, [["npm", "run", "build"]], "tx-after-commit", "later group failed")
                final_text = (customer / rel).read_text(encoding="utf-8")
            finally:
                self.restore_transaction_runtime(originals)
            self.assertEqual("ROLLED_BACK", evidence["status"])
            self.assertEqual(committed, final_text)
            self.assertNotIn("failed later group", final_text)

    def test_v112_failed_attempt_runtime_state_is_cleared_before_next_attempt(self):
        with tempfile.TemporaryDirectory() as tmp:
            customer = prepare_project(Path(tmp))
            rel = "frontend/src/components/ui/SearchInput.vue"
            baseline = "<template><el-input /></template>\n"
            (customer / rel).write_text(baseline, encoding="utf-8")
            snapshot = agent.snapshot_files(customer, [rel])
            (customer / rel).write_text(baseline + "<!-- attempt X -->\n", encoding="utf-8")
            ctx = self.transaction_ctx(customer)
            originals = self.with_fake_transaction_runtime(customer)
            try:
                rollback_x = agent.rollback_repair_transaction(ctx, [rel], snapshot, [["npm", "run", "build"]], "tx-x", "attempt X failed")
                (customer / rel).write_text((customer / rel).read_text(encoding="utf-8") + "<!-- attempt Y -->\n", encoding="utf-8")
                current = (customer / rel).read_text(encoding="utf-8")
            finally:
                self.restore_transaction_runtime(originals)
            self.assertEqual("ROLLED_BACK", rollback_x["status"])
            self.assertNotIn("attempt X", current)
            self.assertIn("attempt Y", current)

    def test_v112_detects_dist_runtime_drift_after_rollback_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            customer = prepare_project(Path(tmp))
            rel = "frontend/src/components/ui/SearchInput.vue"
            baseline = "<template><el-input /></template>\n"
            (customer / rel).write_text(baseline, encoding="utf-8")
            snapshot = agent.snapshot_files(customer, [rel])
            (customer / rel).write_text(baseline + "<!-- rejected -->\n", encoding="utf-8")
            ctx = self.transaction_ctx(customer)
            originals = self.with_fake_transaction_runtime(customer, served_mode="stale")
            try:
                evidence = agent.rollback_repair_transaction(ctx, [rel], snapshot, [["npm", "run", "build"]], "tx-drift", "detect stale runtime")
                final_text = (customer / rel).read_text(encoding="utf-8")
            finally:
                self.restore_transaction_runtime(originals)
            self.assertEqual("ROLLBACK_FAILED", evidence["status"])
            self.assertEqual("DIST_RUNTIME_DRIFT", evidence["transactionConsistency"])
            self.assertEqual("DIST_RUNTIME_DRIFT", evidence["transactionFailureReason"])
            self.assertEqual(baseline, final_text)

    def test_v113_detects_docker_internal_build_mode_and_dist_exclusion(self):
        with tempfile.TemporaryDirectory() as tmp:
            customer = prepare_project(Path(tmp))
            mode = agent.frontend_deployment_build_mode(customer)
        self.assertEqual("DOCKER_INTERNAL_BUILD", mode["mode"])
        self.assertTrue(mode["frontendBuildOccursInsideDocker"])
        self.assertTrue(mode["frontendImageCopiesDockerBuiltDist"])
        self.assertTrue(mode["hostDistExcludedFromDockerContext"])
        self.assertFalse(mode["hostDistIsDeploymentAuthority"])

    def test_v113_docker_internal_runtime_ignores_host_dist_when_container_http_browser_match(self):
        runtime = {
            "deploymentBuildMode": {"mode": "DOCKER_INTERNAL_BUILD"},
            "hostDistAssetIdentity": {"status": "PASS", "entryScripts": ["/assets/index-HOST.js"], "assets": [{"normalizedPath": "/assets/index-HOST.js", "sha256": "host"}]},
            "buildProvenance": {"status": "VERIFIED", "buildInputHash": "source"},
            "imageIdentity": {"runningImageMatchesIntended": True},
            "containerFilesystemIdentity": {"status": "PASS", "entryScripts": ["/assets/index-DOCKER.js"], "assets": [{"normalizedPath": "/assets/index-DOCKER.js", "sha256": "docker"}]},
            "servedAssetIdentity": {"status": "PASS", "entryScripts": ["/assets/index-DOCKER.js"], "assets": [{"normalizedPath": "/assets/index-DOCKER.js", "sha256": "docker"}]},
            "browserLoadedAssetIdentity": {"entryScripts": ["/assets/index-DOCKER.js"]},
        }
        self.assertEqual("FRESH", agent.docker_internal_freshness_status(runtime))

    def test_v113_docker_internal_detects_container_http_and_browser_drift(self):
        runtime = {
            "buildProvenance": {"status": "VERIFIED", "buildInputHash": "source"},
            "imageIdentity": {"runningImageMatchesIntended": True},
            "containerFilesystemIdentity": {"status": "PASS", "entryScripts": ["/assets/index-A.js"], "assets": [{"normalizedPath": "/assets/index-A.js", "sha256": "a"}]},
            "servedAssetIdentity": {"status": "PASS", "entryScripts": ["/assets/index-B.js"], "assets": [{"normalizedPath": "/assets/index-B.js", "sha256": "b"}]},
            "browserLoadedAssetIdentity": {"entryScripts": ["/assets/index-B.js"]},
        }
        self.assertEqual("CONTAINER_HTTP_MISMATCH", agent.docker_internal_freshness_status(runtime))
        runtime["servedAssetIdentity"] = {"status": "PASS", "entryScripts": ["/assets/index-A.js"], "assets": [{"normalizedPath": "/assets/index-A.js", "sha256": "a"}]}
        runtime["browserLoadedAssetIdentity"] = {"entryScripts": ["/assets/index-OLD.js"]}
        self.assertEqual("HTTP_BROWSER_MISMATCH", agent.docker_internal_freshness_status(runtime))

    def test_v113_docker_internal_provenance_and_running_image_mismatch_fail_closed(self):
        runtime = {
            "buildProvenance": {"status": "IMAGE_PROVENANCE_MISMATCH", "buildInputHash": "new"},
            "imageIdentity": {"runningImageMatchesIntended": True},
            "containerFilesystemIdentity": {"status": "PASS", "entryScripts": ["/assets/index.js"], "assets": [{"normalizedPath": "/assets/index.js", "sha256": "a"}]},
            "servedAssetIdentity": {"status": "PASS", "entryScripts": ["/assets/index.js"], "assets": [{"normalizedPath": "/assets/index.js", "sha256": "a"}]},
        }
        self.assertEqual("IMAGE_PROVENANCE_MISMATCH", agent.docker_internal_freshness_status(runtime))
        runtime["buildProvenance"]["status"] = "VERIFIED"
        runtime["imageIdentity"]["runningImageMatchesIntended"] = False
        self.assertEqual("RUNNING_IMAGE_MISMATCH", agent.docker_internal_freshness_status(runtime))

    def test_v113_runtime_refresh_uses_deterministic_arg_only_when_inert_contract_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            customer = prepare_project(Path(tmp))
            ctx = self.transaction_ctx(customer)
            model = agent.deployment_model_for_project(customer)
            calls = []
            original = agent.run_command
            try:
                def fake_run(command, cwd, timeout=180):
                    calls.append(command)
                    return {"command": command, "cwd": str(cwd), "exitCode": 0, "durationSeconds": 0, "outputTail": "sha256:test\n"}
                agent.run_command = fake_run
                action = agent.run_runtime_refresh(ctx, model, {"hash": "abc"})
            finally:
                agent.run_command = original
        self.assertEqual("PASS", action["status"])
        self.assertNotIn("--no-cache", calls[0])
        self.assertNotIn("--build-arg", calls[0])
        self.assertFalse(action["deterministicCacheInvalidation"]["randomTimestampUsed"])
        self.assertFalse(action["deterministicCacheInvalidation"]["noCacheUsed"])

    def test_v17_component_hint_ranks_filter_bar_before_resources_route_component(self):
        p6_finding = {
            **finding("RESOURCES-FILTER", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC-A6A9E792",
            "fingerprint": "a6a9e792324f033e",
            "logicalElement": "RESOURCES_FILTER_SELECT_INPUT",
            "componentHint": "FilterBar.vue",
            "rootCauseKey": "ACCESSIBLE_NAME|/resources|FilterBar.vue|RESOURCES_FILTER_SELECT_INPUT",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": "#el-id-9566-11", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        p6_group = {
            **group("P6-RG-001", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-FILTER"]),
            "groupComponentHints": ["FilterBar.vue"],
            "allowedPathHints": ["FilterBar.vue"],
            "targetLogicalElements": ["RESOURCES_FILTER_SELECT_INPUT"],
            "groupingConfidence": "HIGH",
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            customer = prepare_project(root)
            write_inputs(root, [p6_group], [p6_finding])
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
        self.assertEqual(["frontend/src/components/ui/FilterBar.vue"], plan["targetFiles"])
        self.assertEqual(["frontend/src/components/ui/FilterBar.vue"], plan["allowedPaths"])
        ownership = plan["targetOwnershipHypothesis"]
        self.assertEqual("frontend/src/components/ui/FilterBar.vue", ownership["selectedTarget"])
        self.assertEqual("FilterBar", ownership["owningComponent"])
        self.assertEqual("HIGH", ownership["confidence"])
        self.assertEqual("DIRECT_COMPONENT_HINT", ownership["rankedTargetCandidates"][0]["candidateType"])
        self.assertIn("frontend/src/views/user/ResourcesView.vue", [item["path"] for item in ownership["rankedTargetCandidates"][1:]])

    def test_v18_shared_child_search_input_outranks_filter_bar_parent(self):
        p6_finding = {
            **finding("RESOURCES-SEARCH", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_SEARCH_TEXT_INPUT",
            "componentHint": "FilterBar.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-input__inner", "viewport": {"width": 390, "height": 844}, "actual": {"control": {"selector": ".el-input__inner", "className": "el-input__inner"}, "missingControlNames": [{"tag": "input", "type": "text", "className": "el-input__inner"}]}}],
            "affectedRoles": ["OWNER"],
        }
        p6_group = {
            **group("P6-RG-SEARCH", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-SEARCH"]),
            "groupComponentHints": ["FilterBar.vue"],
            "allowedPathHints": ["FilterBar.vue"],
            "targetLogicalElements": ["RESOURCES_SEARCH_TEXT_INPUT"],
        }
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"allControls": [{"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": "Search resources"}], "missingControlNames": []}}]}
        result, _, changed = run_fixture([p6_group], [p6_finding], live_browser_evidence=live)
        plan = result["groupResults"][0]["initialHypothesis"]["targetOwnershipHypothesis"]
        self.assertEqual("frontend/src/components/ui/SearchInput.vue", plan["selectedTarget"])
        self.assertEqual("SearchInput", plan["owningComponent"])
        self.assertEqual("ELEMENT_PLUS_INPUT", plan["frameworkComponentType"])
        self.assertEqual(1, plan["ownershipDepth"])
        search_text = changed["frontend/src/components/ui/SearchInput.vue"]
        self.assertIn("SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA", search_text)
        self.assertIn("p7RegisterExactDomScope", search_text)
        self.assertIn("input.el-input__inner", search_text)
        self.assertNotIn("document.querySelector", search_text)
        self.assertNotIn("P7 accessibility marker", changed["frontend/src/components/ui/SearchInput.vue"])

    def test_v18_filter_select_direct_owner_gets_component_api_patch(self):
        p6_finding = {
            **finding("RESOURCES-FILTER", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_FILTER_SELECT_INPUT",
            "componentHint": "FilterBar.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-select__input", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        p6_group = {**group("P6-RG-FILTER", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-FILTER"]), "groupComponentHints": ["FilterBar.vue"], "targetLogicalElements": ["RESOURCES_FILTER_SELECT_INPUT"]}
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"allControls": [{"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": "Filter resources"}], "missingControlNames": []}}]}
        result, _, changed = run_fixture([p6_group], [p6_finding], live_browser_evidence=live)
        plan = result["groupResults"][0]["initialHypothesis"]["targetOwnershipHypothesis"]
        self.assertEqual("frontend/src/components/ui/FilterBar.vue", plan["selectedTarget"])
        self.assertEqual("ELEMENT_PLUS_SELECT", plan["frameworkComponentType"])
        filter_text = changed["frontend/src/components/ui/FilterBar.vue"]
        self.assertIn("EL_SELECT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA", filter_text)
        self.assertIn("p7RegisterExactDomScope", filter_text)
        self.assertIn('input.el-select__input[role="combobox"], input.el-select__input', filter_text)
        self.assertNotIn("document.querySelector", filter_text)
        self.assertEqual("FUNCTIONAL_SOURCE_PATCH", result["groupResults"][0]["attemptHistory"][0]["patchEffect"]["patchClass"])

    def test_v18_upload_shared_child_targets_entity_media_editor(self):
        p6_finding = {
            **finding("ACCOUNT-UPLOAD", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/account"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "ACCOUNT_PET_UPLOAD_INPUT",
            "componentHint": "AccountCenterView.vue",
            "evidence": [{"type": "DOM", "route": "/account", "role": "OWNER", "selector": ".el-upload__input", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "file", "className": "el-upload__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        p6_group = {**group("P6-RG-UPLOAD", klass="LAYOUT_REPAIR", priority="P3", fids=["ACCOUNT-UPLOAD"]), "groupComponentHints": ["AccountCenterView.vue"], "targetLogicalElements": ["ACCOUNT_PET_UPLOAD_INPUT"]}
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/account", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"allControls": [{"tag": "input", "type": "file", "className": "el-upload__input", "selector": ".el-upload__input", "ariaLabel": "Upload profile image"}], "missingControlNames": []}}]}
        result, _, changed = run_fixture([p6_group], [p6_finding], live_browser_evidence=live)
        plan = result["groupResults"][0]["initialHypothesis"]["targetOwnershipHypothesis"]
        self.assertEqual("frontend/src/components/ui/EntityMediaEditor.vue", plan["selectedTarget"])
        self.assertEqual("ELEMENT_PLUS_UPLOAD", plan["frameworkComponentType"])
        self.assertEqual(1, plan["ownershipDepth"])
        self.assertIn('data-p7-a11y-mechanic="EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA"', changed["frontend/src/components/ui/EntityMediaEditor.vue"])
        self.assertIn("p7RegisterUploadScope", changed["frontend/src/components/ui/EntityMediaEditor.vue"])
        self.assertIn(".querySelector('input[type=\"file\"].el-upload__input')", changed["frontend/src/components/ui/EntityMediaEditor.vue"])
        self.assertNotIn("document.querySelector", changed["frontend/src/components/ui/EntityMediaEditor.vue"])
        self.assertNotIn("<el-upload aria-label=", changed["frontend/src/components/ui/EntityMediaEditor.vue"])
        self.assertEqual("FUNCTIONAL_SOURCE_PATCH", result["groupResults"][0]["attemptHistory"][0]["patchEffect"]["patchClass"])

    def test_v19_source_patch_without_dom_propagation_does_not_keep(self):
        p6_finding = {
            **finding("RESOURCES-FILTER", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_FILTER_SELECT_INPUT",
            "componentHint": "FilterBar.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-select__input", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        p6_group = {**group("P6-RG-NOPROP", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-FILTER"]), "groupComponentHints": ["FilterBar.vue"], "targetLogicalElements": ["RESOURCES_FILTER_SELECT_INPUT"]}
        live_fail = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": "", "title": "", "associatedLabel": "", "visibleText": ""}]}}]}
        result, _, changed = run_fixture([p6_group], [p6_finding], live_browser_evidence=live_fail, max_attempts=1)
        group_result = result["groupResults"][0]
        self.assertEqual("ROLLED_BACK_INEFFECTIVE", group_result["status"])
        self.assertIn("ACCESSIBILITY_PROP_NOT_PROPAGATED", group_result["failureReasons"])
        self.assertEqual("FUNCTIONAL_BUT_NOT_PROPAGATED", group_result["attemptHistory"][0]["patchEffect"]["patchClass"])
        self.assertEqual(["NOT_PROPAGATED"], group_result["keepEligibility"]["domTargetPropagationStatuses"])
        self.assertEqual(0, result["groupsKept"])
        self.assertNotIn("EL_SELECT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA", changed["frontend/src/components/ui/FilterBar.vue"])

    def test_v19_dom_propagation_verified_allows_accessibility_keep(self):
        p6_finding = {
            **finding("RESOURCES-SEARCH", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_SEARCH_TEXT_INPUT",
            "componentHint": "FilterBar.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-input__inner", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-input__inner"}]}}],
            "affectedRoles": ["OWNER"],
        }
        p6_group = {**group("P6-RG-PROP", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-SEARCH"]), "groupComponentHints": ["FilterBar.vue"], "targetLogicalElements": ["RESOURCES_SEARCH_TEXT_INPUT"]}
        live_pass = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"controls": [{"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": "Search resources"}], "missingControlNames": []}}]}
        result, _, changed = run_fixture([p6_group], [p6_finding], live_browser_evidence=live_pass)
        group_result = result["groupResults"][0]
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", group_result["status"])
        self.assertEqual(["VERIFIED"], group_result["keepEligibility"]["domTargetPropagationStatuses"])
        self.assertEqual(1, result["domTargetPropagationVerified"])
        self.assertIn("SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA", changed["frontend/src/components/ui/SearchInput.vue"])

    def test_v19_select_outer_only_still_fails_when_internal_input_missing(self):
        p6_finding = {
            **finding("RESOURCES-FILTER", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_FILTER_SELECT_INPUT",
            "componentHint": "FilterBar.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-select__input", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        live_outer_only = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"controls": [{"tag": "div", "className": "el-select", "selector": ".el-select", "ariaLabel": "Filter resources"}], "missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input"}]}}]}
        result, _, _ = run_fixture([{**group("P6-RG-OUTER", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-FILTER"]), "groupComponentHints": ["FilterBar.vue"], "targetLogicalElements": ["RESOURCES_FILTER_SELECT_INPUT"]}], [p6_finding], live_browser_evidence=live_outer_only, max_attempts=1)
        self.assertEqual("ROLLED_BACK_INEFFECTIVE", result["groupResults"][0]["status"])
        self.assertEqual(["NOT_PROPAGATED"], result["groupResults"][0]["keepEligibility"]["domTargetPropagationStatuses"])

    def test_v19_upload_outer_aria_not_considered_sufficient_for_file_input(self):
        context = {"checkId": "P6-ACCESSIBILITY-BASIC", "contextId": "C1", "findingId": "ACCOUNT-UPLOAD", "selector": ".el-upload__input"}
        plan = agent.RepairGroupPlan("P6-RG-UP", "P6", "CUSTOMER_CODE", "LAYOUT_REPAIR", "P3", ["ACCOUNT-UPLOAD"], ["frontend/src/components/ui/EntityMediaEditor.vue"], ["frontend/src/components/ui/EntityMediaEditor.vue"], [], [], "LOW")
        plan.domVerificationTargets = [{"contextId": "C1", "sourceFindingId": "ACCOUNT-UPLOAD", "logicalElement": "ACCOUNT_PET_UPLOAD_INPUT", "expectedSelector": ".el-upload__input", "className": "el-upload__input", "type": "file", "frameworkComponent": "ELEMENT_PLUS_UPLOAD", "intendedProperty": "aria-label"}]
        fresh = {"pages": [{"accessibility": {"controls": [{"tag": "div", "className": "el-upload", "selector": ".el-upload", "ariaLabel": "Upload profile image"}], "missingControlNames": [{"tag": "input", "type": "file", "className": "el-upload__input", "selector": ".el-upload__input"}]}}]}
        propagation = agent.verify_dom_target_propagation(plan, context, fresh, {"status": "FAIL"}, "FAIL")
        self.assertEqual("NOT_PROPAGATED", propagation["status"])

    def test_v110_upload_scoped_file_input_aria_success_is_verified(self):
        p6_finding = {
            **finding("ACCOUNT-UPLOAD", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/account"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "ACCOUNT_PET_UPLOAD_INPUT",
            "componentHint": "AccountCenterView.vue",
            "evidence": [{"type": "DOM", "route": "/account", "role": "OWNER", "selector": ".el-upload__input", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "file", "className": "el-upload__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        live_pass = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/account", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"controls": [{"tag": "input", "type": "file", "className": "el-upload__input", "selector": ".el-upload__input", "ariaLabel": "Upload profile image"}], "missingControlNames": []}}]}
        result, _, changed = run_fixture([{**group("P6-RG-UPLOAD-OK", klass="LAYOUT_REPAIR", priority="P3", fids=["ACCOUNT-UPLOAD"]), "groupComponentHints": ["AccountCenterView.vue"], "targetLogicalElements": ["ACCOUNT_PET_UPLOAD_INPUT"]}], [p6_finding], live_browser_evidence=live_pass)
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", result["groupResults"][0]["status"])
        self.assertIn('data-p7-a11y-mechanic="EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA"', changed["frontend/src/components/ui/EntityMediaEditor.vue"])
        self.assertEqual(["VERIFIED"], result["groupResults"][0]["keepEligibility"]["domTargetPropagationStatuses"])

    def test_v19_global_file_input_query_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            customer = prepare_project(root)
            rel = "frontend/src/components/ui/EntityMediaEditor.vue"
            plan = agent.RepairGroupPlan("P6-RG-GLOBAL", "P6", "CUSTOMER_CODE", "LAYOUT_REPAIR", "P3", ["UPLOAD"], [rel], [rel], [], [], "LOW")
            plan.targetOwnershipHypothesis = {"logicalElements": ["ACCOUNT_PET_UPLOAD_INPUT"], "rankedTargetCandidates": [{"path": rel, "ownershipTrace": {"frameworkComponentType": "ELEMENT_PLUS_UPLOAD"}}]}
            before = agent.snapshot_files(customer, [rel])
            (customer / rel).write_text("<script setup>document.querySelector('input[type=file]')?.setAttribute('aria-label','Upload')</script><template><el-upload></el-upload></template>", encoding="utf-8")
            ctx = type("C", (), {"project": customer})()
            effect = agent.patch_effect_for(ctx, plan, [{"file": rel, "changed": True}], before)
        self.assertFalse(effect["functional"])
        self.assertEqual("UNSAFE_GLOBAL_DOM_QUERY", effect["patchClass"])

    def test_v19_target_not_found_blocks_keep(self):
        p6_finding = {
            **finding("RESOURCES-SEARCH", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_SEARCH_TEXT_INPUT",
            "componentHint": "FilterBar.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-input__inner", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-input__inner"}]}}],
            "affectedRoles": ["OWNER"],
        }
        live_wrong = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"allControls": [{"tag": "input", "type": "text", "className": "other-input", "selector": ".other-input", "ariaLabel": ""}], "missingControlNames": [{"tag": "input", "type": "text", "className": "other-input", "selector": ".other-input"}]}}]}
        result, _, _ = run_fixture([{**group("P6-RG-NOTFOUND", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-SEARCH"]), "groupComponentHints": ["FilterBar.vue"], "targetLogicalElements": ["RESOURCES_SEARCH_TEXT_INPUT"]}], [p6_finding], live_browser_evidence=live_wrong, max_attempts=1)
        self.assertEqual("ROLLED_BACK_INEFFECTIVE", result["groupResults"][0]["status"])
        self.assertEqual(["TARGET_NOT_FOUND"], result["groupResults"][0]["keepEligibility"]["domTargetPropagationStatuses"])

    def test_v116_search_target_pass_with_select_sibling_failure_keeps_group(self):
        p6_finding = {
            **finding("RESOURCES-SEARCH", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_SEARCH_TEXT_INPUT",
            "componentHint": "SearchInput.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-input__inner", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-input__inner"}]}}],
            "affectedRoles": ["OWNER"],
        }
        p6_group = {**group("P6-RG-SEARCH-SIBLING", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-SEARCH"]), "groupComponentHints": ["SearchInput.vue"], "targetLogicalElements": ["RESOURCES_SEARCH_TEXT_INPUT"]}
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {
            "allControls": [
                {"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": "Search resources"},
                {"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": ""},
            ],
            "missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": ""}],
        }}]}
        result, _, changed = run_fixture([p6_group], [p6_finding], live_browser_evidence=live, max_attempts=1)
        group_result = result["groupResults"][0]
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", group_result["status"])
        self.assertEqual(["TARGET_PASS_WITH_SIBLING_FAILURES"], group_result["keepEligibility"]["domTargetPropagationStatuses"])
        self.assertEqual(["TARGET_FOUND_PASS"], group_result["keepEligibility"]["targetVerificationStatuses"])
        self.assertEqual(1, result["repairsKeptWhileSiblingCheckStillFailed"])
        self.assertEqual(1, result["targetVerificationsPassed"])
        self.assertIn("SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA", changed["frontend/src/components/ui/SearchInput.vue"])

    def test_v116_select_target_pass_with_search_sibling_failure_keeps_group(self):
        p6_finding = {
            **finding("RESOURCES-FILTER", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_FILTER_SELECT_INPUT",
            "componentHint": "FilterBar.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-select__input", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        p6_group = {**group("P6-RG-SELECT-SIBLING", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-FILTER"]), "groupComponentHints": ["FilterBar.vue"], "targetLogicalElements": ["RESOURCES_FILTER_SELECT_INPUT"]}
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {
            "allControls": [
                {"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": ""},
                {"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": "Filter resources"},
            ],
            "missingControlNames": [{"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": ""}],
        }}]}
        result, _, changed = run_fixture([p6_group], [p6_finding], live_browser_evidence=live, max_attempts=1)
        group_result = result["groupResults"][0]
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", group_result["status"])
        self.assertEqual(["TARGET_PASS_WITH_SIBLING_FAILURES"], group_result["keepEligibility"]["domTargetPropagationStatuses"])
        self.assertEqual(["TARGET_FOUND_PASS"], group_result["keepEligibility"]["targetVerificationStatuses"])
        self.assertEqual(1, result["repairsKeptWhileSiblingCheckStillFailed"])
        self.assertEqual(1, result["targetVerificationsPassed"])
        self.assertIn("EL_SELECT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA", changed["frontend/src/components/ui/FilterBar.vue"])

    def test_v19_logical_target_reresolution_allows_class_drift(self):
        context = {"checkId": "P6-ACCESSIBILITY-BASIC", "contextId": "C1", "findingId": "RESOURCES-SEARCH", "selector": ".el-input__inner"}
        plan = agent.RepairGroupPlan("P6-RG-LOGICAL", "P6", "CUSTOMER_CODE", "LAYOUT_REPAIR", "P3", ["RESOURCES-SEARCH"], ["frontend/src/components/ui/SearchInput.vue"], ["frontend/src/components/ui/SearchInput.vue"], [], [], "LOW")
        plan.domVerificationTargets = [{"contextId": "C1", "sourceFindingId": "RESOURCES-SEARCH", "logicalElement": "RESOURCES_SEARCH_TEXT_INPUT", "expectedSelector": ".el-input__inner", "className": "el-input__inner", "type": "text", "frameworkComponent": "ELEMENT_PLUS_INPUT", "intendedProperty": "aria-label"}]
        fresh = {"pages": [{"accessibility": {"controls": [{"tag": "input", "type": "text", "className": "renamed-input", "selector": ".renamed-input", "logicalElement": "RESOURCES_SEARCH_TEXT_INPUT", "ariaLabel": "Search resources"}], "missingControlNames": []}}]}
        propagation = agent.verify_dom_target_propagation(plan, context, fresh, {"status": "PASS"}, "PASS")
        self.assertEqual("VERIFIED", propagation["status"])

    def test_v110_not_propagated_retry_does_not_use_speculative_label_fallback(self):
        p6_finding = {
            **finding("RESOURCES-SEARCH", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_SEARCH_TEXT_INPUT",
            "componentHint": "FilterBar.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-input__inner", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-input__inner"}]}}],
            "affectedRoles": ["OWNER"],
        }
        live_fail = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner"}]}}]}
        result, _, _ = run_fixture([{**group("P6-RG-RETRY-PROP", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-SEARCH"]), "groupComponentHints": ["FilterBar.vue"], "targetLogicalElements": ["RESOURCES_SEARCH_TEXT_INPUT"]}], [p6_finding], live_browser_evidence=live_fail, max_attempts=2)
        history = result["groupResults"][0]["attemptHistory"]
        self.assertEqual(2, len(history))
        self.assertIn("SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA", [item["repairMechanic"] for item in history[0]["patchEffect"]["changedControls"]])
        self.assertEqual("ROOT_CAUSE_MISIDENTIFIED", history[1]["failureReason"])
        self.assertIn("identical failed retry rejected", result["groupResults"][0]["notes"])
        changed_text = history[1].get("patchEffect", {}).get("changedControls", [])
        self.assertNotIn("EL_INPUT_LABEL_ASSOCIATION", [item.get("repairMechanic") for item in changed_text])

    def test_v110_plan_records_proven_element_plus_strategy_metadata(self):
        p6_finding = {
            **finding("RESOURCES-FILTER", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/resources"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "RESOURCES_FILTER_SELECT_INPUT",
            "componentHint": "FilterBar.vue",
            "evidence": [{"type": "DOM", "route": "/resources", "role": "OWNER", "selector": ".el-select__input", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        p6_group = {**group("P6-RG-META", klass="LAYOUT_REPAIR", priority="P3", fids=["RESOURCES-FILTER"]), "groupComponentHints": ["FilterBar.vue"], "targetLogicalElements": ["RESOURCES_FILTER_SELECT_INPUT"]}
        result, _, _ = run_fixture([p6_group], [p6_finding], live_browser_evidence={"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"allControls": [{"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": "Filter resources"}], "missingControlNames": []}}]})
        contract = result["groupResults"][0]["initialHypothesis"]["patchIntentContracts"][0]
        self.assertEqual("ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME", contract["strategyId"])
        self.assertEqual("PROVEN", contract["proofStatus"])
        self.assertEqual("CUSTOMER_SHAPE_EXACT_P6_NATIVE_TARGET", contract["proofScope"])
        self.assertEqual("EL_SELECT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA", contract["sourceMechanic"])

    def test_v110_unknown_element_plus_strategy_is_not_speculative(self):
        self.assertEqual("NO_PROVEN_REPAIR_STRATEGY", agent.source_mechanic_for_framework("ELEMENT_PLUS_DATE_PICKER"))

    def test_v115_search_exact_dom_patch_is_owned_typesafe_and_non_global(self):
        source = "<script setup lang=\"ts\">\ndefineProps<{ modelValue?: string; placeholder?: string }>()\n</script>\n<template><el-input :model-value=\"modelValue\" /></template>\n"
        patched = agent.repair_element_plus_input_exact_dom(source, "Search resources")
        self.assertIn("SEARCH_INPUT_OWNERSHIP_SCOPED_EXACT_DOM_ARIA", patched)
        self.assertIn("p7RegisterExactDomScope", patched)
        self.assertIn("input.el-input__inner", patched)
        self.assertIn("ref<HTMLElement[]>", patched)
        self.assertIn("value: unknown", patched)
        self.assertNotIn(": any", patched)
        self.assertNotIn("document.querySelector", patched)

    def test_v115_select_exact_dom_patch_preserves_multi_instance_scope(self):
        source = "<script setup lang=\"ts\">\n</script>\n<template><el-select></el-select><el-select></el-select></template>\n"
        patched = agent.repair_element_plus_select_exact_dom(source, "Filter resources")
        self.assertEqual(2, patched.count("p7-exact-dom-accessible-scope"))
        self.assertIn("p7RegisterExactDomScope(value, 0)", patched)
        self.assertIn("p7RegisterExactDomScope(value, 1)", patched)
        self.assertIn('input.el-select__input[role="combobox"], input.el-select__input', patched)
        self.assertIn("p7ExactDomLabel(config.label, index)", patched)
        self.assertNotIn("document.querySelector", patched)

    def test_v115_global_search_or_select_input_query_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            customer = prepare_project(root)
            rel = "frontend/src/components/ui/SearchInput.vue"
            plan = agent.RepairGroupPlan("P6-RG-GLOBAL-INPUT", "P6", "CUSTOMER_CODE", "LAYOUT_REPAIR", "P3", ["SEARCH"], [rel], [rel], [], [], "LOW")
            plan.targetOwnershipHypothesis = {"logicalElements": ["RESOURCES_SEARCH_TEXT_INPUT"], "rankedTargetCandidates": [{"path": rel, "ownershipTrace": {"frameworkComponentType": "ELEMENT_PLUS_INPUT"}}]}
            before = agent.snapshot_files(customer, [rel])
            (customer / rel).write_text("<script setup>document.querySelector('.el-input__inner')?.setAttribute('aria-label','Search')</script><template><el-input /></template>", encoding="utf-8")
            ctx = type("C", (), {"project": customer})()
            effect = agent.patch_effect_for(ctx, plan, [{"file": rel, "changed": True}], before)
        self.assertFalse(effect["functional"])
        self.assertEqual("UNSAFE_GLOBAL_DOM_QUERY", effect["patchClass"])
        self.assertIn("UNSAFE_GLOBAL_INPUT_QUERY", [item["repairMechanic"] for item in effect["changedControls"]])

    def test_v115_exact_dom_strategy_is_limited_to_proven_customer_shape(self):
        self.assertEqual(
            "SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME",
            agent.exact_dom_strategy_for_target(
                {"logicalElement": "RESOURCES_SEARCH_TEXT_INPUT", "frameworkComponent": "ELEMENT_PLUS_INPUT"},
                {"selectedTarget": "frontend/src/components/ui/SearchInput.vue", "ownershipDepth": 1},
            )["strategyId"],
        )
        self.assertIsNone(agent.exact_dom_strategy_for_target(
            {"logicalElement": "GENERIC_TEXT_INPUT", "frameworkComponent": "ELEMENT_PLUS_INPUT"},
            {"selectedTarget": "frontend/src/components/ui/OtherInput.vue", "ownershipDepth": 1},
        ))

    def test_v18_rejects_marker_only_patch_before_browser_replay(self):
        def mutate(customer):
            (customer / "frontend/src/views/user/AccountCenterView.vue").write_text("<template><!-- P7_V12_A11Y_WRONG_SELECTOR_FIXTURE --><button></button></template>\n", encoding="utf-8")

        p6_finding = {
            **finding("MARKER", category="ACCESSIBILITY_BASIC", repair_class="LAYOUT_REPAIR", route="/account"),
            "checkId": "P6-ACCESSIBILITY-BASIC",
            "logicalElement": "ACCOUNT_PET_UPLOAD_INPUT",
            "componentHint": "AccountCenterView.vue",
            "evidence": [{"type": "DOM", "route": "/account", "role": "OWNER", "selector": ".el-upload__input", "viewport": {"width": 390, "height": 844}, "actual": {"missingControlNames": [{"tag": "input", "type": "file", "className": "el-upload__input"}]}}],
            "affectedRoles": ["OWNER"],
        }
        result, _, changed = run_fixture([group("P6-RG-MARKER", klass="LAYOUT_REPAIR", priority="P3", fids=["MARKER"])], [p6_finding], mutate_project=mutate, max_attempts=1)
        group_result = result["groupResults"][0]
        self.assertEqual("ROLLED_BACK_INEFFECTIVE", group_result["status"])
        self.assertIn("NON_FUNCTIONAL_PATCH", group_result["failureReasons"])
        self.assertEqual("MARKER_ONLY", group_result["attemptHistory"][0]["patchEffect"]["patchClass"])
        self.assertEqual([], group_result["attemptHistory"][0]["localValidation"])
        self.assertEqual([], group_result["attemptHistory"][0]["validatorReplayChecks"])
        self.assertEqual(0, result["liveBrowserSampleCollectorInvocations"])
        self.assertNotIn("P7 accessibility marker", changed["frontend/src/views/user/AccountCenterView.vue"])

    def test_v18_rejects_comment_and_whitespace_only_patch_effect(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            customer = prepare_project(root)
            rel = "frontend/src/views/user/AccountCenterView.vue"
            plan = agent.RepairGroupPlan("P6-RG-COMMENT", "P6", "CUSTOMER_CODE", "LAYOUT_REPAIR", "P3", ["COMMENT"], [rel], [rel], [], [], "LOW")
            before = agent.snapshot_files(customer, [rel])
            (customer / rel).write_text("<script setup lang=\"ts\">\nimport EntityMediaEditor from '../../components/ui/EntityMediaEditor.vue'\n</script>\n<template>\n  <!-- repair marker -->\n  <EntityMediaEditor owner-type=\"USER\" slot-name=\"AVATAR\" />\n  <button></button>\n</template>\n", encoding="utf-8")
            ctx = type("C", (), {"project": customer})()
            effect = agent.patch_effect_for(ctx, plan, [{"file": rel, "changed": True}], before)
        self.assertFalse(effect["functional"])
        self.assertIn(effect["patchClass"], {"COMMENT_ONLY", "MARKER_ONLY", "WHITESPACE_ONLY"})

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
        fresh = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_P6_BROWSER_SAMPLE", "pages": [{"sampleCollector": "P6_BROWSER_SAMPLE_PIPELINE", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"allControls": [{"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": "Filter resources"}], "missingControlNames": []}}]}
        result, _, changed = run_fixture([group("P6-RG-A11Y", klass="LAYOUT_REPAIR", priority="P3", fids=["A11Y"])], [p6_finding], replay_evidence=baseline_replay, fresh_replay_evidence=fresh, mutate_project=mutate)
        group_result = result["groupResults"][0]
        self.assertEqual("KEPT_PENDING_FULL_REVALIDATION", group_result["status"])
        self.assertEqual("EXACT_CHECK_REPLAY", group_result["validationFidelity"])
        self.assertIn("aria-label=\"Filter resources\"", changed["frontend/src/views/user/ResourcesView.vue"])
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
        self.assertIn("ACCESSIBILITY_PROP_NOT_PROPAGATED", group_result["failureReasons"])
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
        live = {"sourceEvidenceKind": "FRESH_POST_PATCH_EVIDENCE", "browserCacheStrategy": "TEST_LIVE_COLLECTOR", "pages": [{"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "accessibility": {"allControls": [{"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": "Filter resources"}], "missingControlNames": []}}]}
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

    def test_v114_long_inspect_tail_regression_uses_structured_identity_not_output_tail(self):
        long_inspect = json.dumps([{
            "Padding": "x" * 9300,
            "Image": "sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055",
            "Config": {"Image": "canonical_business_template-frontend", "Labels": {"com.docker.compose.image": "sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055"}},
        }])
        with self.assertRaises(ValueError):
            json.loads(long_inspect[-3000:])

        original_run_command = agent.run_command
        original_structured = agent.run_structured_command
        try:
            agent.run_command = lambda command, cwd, timeout=180: {"command": command, "cwd": str(cwd), "exitCode": 0, "durationSeconds": 0.001, "outputTail": "container-123\n"}
            agent.run_structured_command = lambda command, cwd, timeout=180: {
                "command": command,
                "cwd": str(cwd),
                "exitCode": 0,
                "durationSeconds": 0.001,
                "stdout": json.dumps({
                    "image": "sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055",
                    "configImage": "canonical_business_template-frontend",
                    "composeImageId": "sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055",
                    "composeProject": "canonical_business_template",
                    "composeService": "frontend",
                }),
                "stderr": "",
                "outputTail": "{}",
            }
            observed = agent.running_frontend_container_identity(Path("/tmp"))
        finally:
            agent.run_command = original_run_command
            agent.run_structured_command = original_structured

        self.assertEqual("PASS", observed["status"])
        self.assertEqual("OBSERVED", observed["observationStatus"])
        self.assertEqual("sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055", observed["image"])
        self.assertEqual("canonical_business_template-frontend", observed["configImage"])

    def test_v114_image_identity_normalizes_sha_prefix_and_treats_image_as_primary(self):
        comparison = agent.docker_image_identity_comparison(
            "39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055",
            "sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055",
        )
        self.assertEqual("MATCH", comparison["status"])
        self.assertTrue(comparison["matches"])

        parsed = agent.parse_container_identity_stdout(json.dumps({
            "image": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "configImage": "canonical_business_template-frontend",
            "composeImageId": "sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        }), "container-123")
        self.assertEqual("sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", parsed["image"])
        self.assertEqual("canonical_business_template-frontend", parsed["configImage"])

    def test_v114_observer_failures_are_unverifiable_not_mismatch(self):
        identity = {
            "buildProvenance": {"status": "VERIFIED"},
            "imageIdentity": {
                "intendedImageId": "39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055",
                "runningImageId": "",
                "runningImageMatchesIntended": None,
                "runningImageComparisonStatus": "UNVERIFIABLE",
                "runningImageObservationStatus": "PARSE_FAILED",
            },
            "containerFilesystemIdentity": {"status": "PASS", "entryScripts": []},
            "servedAssetIdentity": {"status": "PASS", "entryScripts": []},
        }
        self.assertEqual("UNVERIFIABLE", agent.docker_internal_freshness_status(identity))

    def test_v114_true_observed_image_mismatch_still_fails_closed(self):
        identity = {
            "buildProvenance": {"status": "VERIFIED"},
            "imageIdentity": {
                "intendedImageId": "39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055",
                "runningImageId": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
                "runningImageMatchesIntended": False,
                "runningImageComparisonStatus": "MISMATCH",
                "runningImageObservationStatus": "OBSERVED",
            },
            "containerFilesystemIdentity": {"status": "PASS", "entryScripts": []},
            "servedAssetIdentity": {"status": "PASS", "entryScripts": []},
        }
        self.assertEqual("RUNNING_IMAGE_MISMATCH", agent.docker_internal_freshness_status(identity))

    def test_v114_structured_observer_field_missing_and_parse_failed_are_controlled(self):
        missing = agent.parse_container_identity_stdout(json.dumps({"configImage": "canonical_business_template-frontend"}), "container-123")
        self.assertEqual("UNVERIFIABLE", missing["status"])
        self.assertEqual("FIELD_MISSING", missing["observationStatus"])

        malformed = agent.parse_container_identity_stdout("{", "container-123")
        self.assertEqual("UNVERIFIABLE", malformed["status"])
        self.assertEqual("PARSE_FAILED", malformed["observationStatus"])

    def test_v114_output_tail_remains_bounded_for_human_logs(self):
        original_subprocess_run = agent.subprocess.run

        class Result:
            returncode = 0
            stdout = "x" * 4000

        try:
            agent.subprocess.run = lambda *args, **kwargs: Result()
            result = agent.run_command(["fixture"], Path("/tmp"), timeout=1)
        finally:
            agent.subprocess.run = original_subprocess_run

        self.assertEqual(3000, len(result["outputTail"]))
        self.assertNotIn("stdout", result)

    def test_v114_exact_v113_acceptance_identity_fixture_matches(self):
        comparison = agent.docker_image_identity_comparison(
            "39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055",
            "sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055",
        )
        self.assertEqual("MATCH", comparison["status"])
        self.assertTrue(comparison["matches"])


if __name__ == "__main__":
    unittest.main()
