import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
AGENT = ROOT / "requirement-workflow" / "visual-validator" / "visual_qa_agent.py"
spec = importlib.util.spec_from_file_location("visual_qa_agent", AGENT)
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)


def page(route="/account", role="OWNER", width=390, height=844, **overrides):
    base = {
        "role": role,
        "route": route,
        "kind": "landing",
        "viewport": {"width": width, "height": height},
        "renderStatus": "OK",
        "mainTextLength": 80,
        "visibleText": "宠康家宠物医院预约与就诊管理系统 宠物主人 预约 通知",
        "title": "宠康家宠物医院预约与就诊管理系统",
        "geometry": {
            "clientWidth": width,
            "documentScrollWidth": width,
            "mainContainer": {"leftGutter": 16, "rightGutter": 16, "width": width - 32},
        },
        "loginUx": {"formVisible": True, "formClipped": False, "badCredentialFeedbackVisible": True},
        "roleSurface": {"workspace": "account"},
        "images": [{"src": "/uploads/a.jpg", "naturalWidth": 640, "naturalHeight": 420, "renderedRatio": 1.52, "intrinsicRatio": 1.52}],
        "charts": [{"visible": True, "width": 420, "height": 260}],
        "cardGroups": [{"selector": ".entity-card", "cards": [{"height": 220}, {"height": 230}, {"height": 225}], "mediaBoxes": [{"width": 300, "height": 200}, {"width": 300, "height": 200}]}],
        "console": [],
        "network": [],
        "accessibility": {"missingControlNames": []},
    }
    base.update(overrides)
    return base


def evidence(*pages):
    return {"browserCacheStrategy": "CLEAN_CONTEXT_CACHE_BUSTED_NAVIGATION", "assetIdentity": {"scriptCount": 1}, "pages": list(pages)}


def write_fixture(root, browser_evidence):
    project = root / "customer"
    for rel in agent.FUNCTIONAL_GUARD_FILES:
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture", encoding="utf-8")
    p3 = root / "p3"
    p4 = root / "p4"
    p5 = root / "p5"
    for path in [root / "p1", root / "p2", p3, p4, p5]:
        path.mkdir(parents=True, exist_ok=True)
    (p3 / "product-plan.yaml").write_text(json.dumps({"productIdentity": {"name": "宠康家宠物医院预约与就诊管理系统"}, "analytics": {"charts": ["趋势"]}}, ensure_ascii=False), encoding="utf-8")
    (p4 / "role-materialization-evidence.yaml").write_text(json.dumps({"roles": [
        {"runtimeRoleId": "OWNER", "displayName": "宠物主人", "workspace": "account", "landingRoute": "/account", "demoAccount": {"username": "owner1", "password": "user123", "enabled": True, "displayName": "宠物主人", "role": "OWNER"}},
        {"runtimeRoleId": "VET", "displayName": "兽医", "workspace": "worker", "landingRoute": "/tasks", "demoAccount": {"username": "vet1", "password": "user123", "enabled": True, "displayName": "兽医", "role": "VET"}},
        {"runtimeRoleId": "RECEPTION", "displayName": "前台", "workspace": "operations", "landingRoute": "/admin", "demoAccount": {"username": "reception1", "password": "user123", "enabled": True, "displayName": "前台", "role": "RECEPTION"}},
        {"runtimeRoleId": "ADMIN", "displayName": "系统管理员", "workspace": "admin", "landingRoute": "/admin", "demoAccount": {"username": "admin1", "password": "user123", "enabled": True, "displayName": "系统管理员", "role": "ADMIN"}},
    ]}, ensure_ascii=False), encoding="utf-8")
    (p5 / "validation-result.json").write_text(json.dumps({"status": "PASS"}), encoding="utf-8")
    evidence_path = root / "browser-evidence.json"
    evidence_path.write_text(json.dumps(browser_evidence, ensure_ascii=False), encoding="utf-8")
    return project, evidence_path


def run_fixture(browser_evidence):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        project, evidence_path = write_fixture(root, browser_evidence)
        args = agent.build_parser().parse_args([
            "--project", str(project),
            "--p1-dir", str(root / "p1"),
            "--p2-dir", str(root / "p2"),
            "--p3-dir", str(root / "p3"),
            "--p4-dir", str(root / "p4"),
            "--p5-dir", str(root / "p5"),
            "--base-url", "http://127.0.0.1:1",
            "--backend-url", "http://127.0.0.1:1",
            "--browser-evidence-file", str(evidence_path),
            "--output-dir", str(root / "p6"),
            "--docker-timeout-seconds", "1",
            "--skip-runtime-probes",
        ])
        result, handoff = agent.run(args)
        return result, handoff


class P6VisualQaAgentTests(unittest.TestCase):
    def test_registry_declares_required_metadata(self):
        self.assertGreaterEqual(len(agent.CHECKS), 12)
        for check in agent.CHECKS:
            self.assertTrue(check.checkId.startswith("P6-"))
            self.assertIn(check.category, agent.CATEGORIES)
            self.assertTrue(check.requiredInputs)
            self.assertIn(check.executionMode, {"STATIC", "BROWSER", "GEOMETRY", "DOM", "CONSOLE", "NETWORK", "BOUNDED_VISUAL"})
            self.assertIn(check.severityOnFailure, agent.SEVERITIES)
            self.assertIn(check.repairScopeHint, agent.REPAIR_SCOPES)
            self.assertIn(check.repairClassHint, agent.REPAIR_CLASSES)

    def test_clean_pass_fixture(self):
        result, handoff = run_fixture(evidence(
            page("/login", "ANONYMOUS", kind="login"),
            page("/account", "OWNER", roleSurface={"workspace": "account"}),
            page("/tasks", "VET", roleSurface={"workspace": "worker"}),
            page("/admin", "RECEPTION", roleSurface={"workspace": "operations"}),
            page("/admin", "ADMIN", roleSurface={"workspace": "admin"}),
        ))
        self.assertEqual("PASS", result["status"])
        self.assertEqual(0, handoff["repairGroupCount"])

    def test_horizontal_overflow_fixture(self):
        result, _ = run_fixture(evidence(page(geometry={"clientWidth": 390, "documentScrollWidth": 520, "mainContainer": {"leftGutter": 16, "rightGutter": 16}})))
        self.assertTrue(any(f["category"] == "RESPONSIVE_LAYOUT" for f in result["findings"]))

    def test_gutter_asymmetry_fixture(self):
        result, _ = run_fixture(evidence(page(geometry={"clientWidth": 1440, "documentScrollWidth": 1440, "mainContainer": {"leftGutter": 40, "rightGutter": 260}})))
        self.assertTrue(any(f["category"] == "VISUAL_LAYOUT" for f in result["findings"]))

    def test_card_media_fixture(self):
        result, _ = run_fixture(evidence(page(cardGroups=[{"selector": ".x", "cards": [{"height": 120}, {"height": 340}, {"height": 130}], "mediaBoxes": [{"width": 300, "height": 200}, {"width": 300, "height": 100}]}])))
        categories = {f["category"] for f in result["findings"]}
        self.assertIn("MEDIA_PRESENTATION", categories)

    def test_broken_image_and_semantic_mismatch_fixture(self):
        result, _ = run_fixture(evidence(page(images=[{"src": "/bad.jpg", "naturalWidth": 0}], mediaSemantics=[{"classification": "MISMATCH", "confidence": "HIGH", "expectedSubject": "pet clinic"}])))
        categories = {f["category"] for f in result["findings"]}
        self.assertIn("MEDIA_PRESENTATION", categories)
        self.assertIn("MEDIA_SEMANTICS", categories)

    def test_copy_leak_fixture(self):
        result, _ = run_fixture(evidence(page(visibleText="Canonical Business Template Dashboard Create Delete Search Register")))
        categories = {f["category"] for f in result["findings"]}
        self.assertIn("CUSTOMER_IDENTITY", categories)
        self.assertIn("CUSTOMER_COPY", categories)

    def test_dead_surface_fixture(self):
        result, _ = run_fixture(evidence(page(deadSurfaces=[{"label": "管理", "target": "/admin/users", "status": 403}])))
        self.assertTrue(any(f["category"] == "DEAD_SURFACE" for f in result["findings"]))

    def test_console_network_chart_fixtures(self):
        result, _ = run_fixture(evidence(page("/admin", "ADMIN", charts=[], console=[{"type": "error", "text": "boom"}], network=[{"method": "GET", "url": "/api/x", "status": 500}])))
        categories = {f["category"] for f in result["findings"]}
        self.assertIn("BROWSER_CONSOLE", categories)
        self.assertIn("BROWSER_NETWORK", categories)
        self.assertIn("CHART_RENDERING", categories)

    def test_single_check_replay_pass(self):
        ctx = {"checkId": "P6-ACCESSIBILITY-BASIC", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "expected": "accessible controls"}
        result = agent.single_check_replay(evidence(page("/resources", "OWNER", width=390, height=844, accessibility={"missingControlNames": []})), "P6-ACCESSIBILITY-BASIC", ctx)
        self.assertEqual("PASS", result["status"])
        self.assertTrue(result["executionContextMatched"])
        self.assertEqual("P6_BROWSER_SAMPLE_PIPELINE", result["sampleCollector"])
        self.assertEqual(1, len(result["sampleIds"]))
        self.assertEqual("P6_BROWSER_SAMPLE_PIPELINE_V1", result["sampleMetadata"][0]["collectorVersion"])
        self.assertEqual("/resources", result["sampleMetadata"][0]["finalRoute"])
        self.assertTrue(result["sampleMetadata"][0]["pageReady"])

    def test_live_collector_returns_normalized_browser_sample_from_supplied_evidence(self):
        supplied = evidence(page("/resources", "OWNER", width=390, height=844, accessibility={"missingControlNames": []}))
        result = agent.collect_live_browser_sample(
            base_url="http://localhost:8094",
            role="OWNER",
            route="/resources",
            viewport={"width": 390, "height": 844},
            auth_context={"username": "owner1", "password": "user123"},
            check_context={"checkId": "P6-ACCESSIBILITY-BASIC"},
            output_dir=None,
            repair_group_id="P6-RG-002",
            attempt_id="attempt-1",
            patch_hash="abc123",
            browser_evidence=supplied,
        )
        self.assertEqual("PASS", result["status"])
        sample = result["sample"]
        self.assertEqual("P6_BROWSER_SAMPLE_PIPELINE", sample["sampleCollector"])
        self.assertEqual("P6_BROWSER_SAMPLE_PIPELINE_V1", sample["collectorVersion"])
        self.assertEqual("P6-RG-002", sample["repairGroupId"])
        self.assertEqual("attempt-1", sample["attemptId"])
        replay = agent.single_check_replay(result["browserEvidence"], "P6-ACCESSIBILITY-BASIC", {"route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}})
        self.assertEqual("PASS", replay["status"])

    def test_live_collector_rejects_source_compatibility_diagnostic(self):
        supplied = evidence(page("/admin", "ADMIN", width=390, height=844, captureMode="CURRENT_RUNTIME_SOURCE_COMPATIBILITY", geometry={"clientWidth": 390, "documentScrollWidth": 390}))
        result = agent.collect_live_browser_sample(
            base_url="http://localhost:8094",
            role="ADMIN",
            route="/admin",
            viewport={"width": 390, "height": 844},
            auth_context={"username": "admin1", "password": "user123"},
            check_context={"checkId": "P6-HORIZONTAL-OVERFLOW"},
            browser_evidence=supplied,
        )
        self.assertEqual("FULL_FIDELITY_SAMPLE_REQUIRED", result["status"])

    def test_live_collector_reports_browser_unavailable_with_stage(self):
        original = agent.chrome_binary
        try:
            agent.chrome_binary = lambda: ""
            result = agent.collect_live_browser_sample(
                base_url="http://localhost:8094",
                role="ANONYMOUS",
                route="/login",
                viewport={"width": 390, "height": 844},
                check_context={"checkId": "P6-LOGIN-UX"},
            )
        finally:
            agent.chrome_binary = original
        self.assertEqual("BROWSER_UNAVAILABLE", result["status"])
        self.assertEqual("executableDiscovery", result["timeoutStage"])

    def test_single_check_replay_fail(self):
        ctx = {"checkId": "P6-ACCESSIBILITY-BASIC", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "expected": "accessible controls"}
        result = agent.single_check_replay(evidence(page("/resources", "OWNER", width=390, height=844, accessibility={"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]})), "P6-ACCESSIBILITY-BASIC", ctx)
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(result["executionContextMatched"])
        self.assertEqual("ACCESSIBILITY_BASIC", result["findings"][0]["category"])

    def test_single_check_replay_context_mismatch(self):
        ctx = {"checkId": "P6-ACCESSIBILITY-BASIC", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "expected": "accessible controls"}
        result = agent.single_check_replay(evidence(page("/resources", "ADMIN", width=390, height=844)), "P6-ACCESSIBILITY-BASIC", ctx)
        self.assertEqual("CONTEXT_MISMATCH", result["status"])
        self.assertFalse(result["executionContextMatched"])

    def test_single_check_replay_not_replayable(self):
        result = agent.single_check_replay(evidence(page()), "P6-NOT-A-CHECK", {"route": "/account", "role": "OWNER"})
        self.assertEqual("NOT_REPLAYABLE", result["status"])

    def test_admin_overflow_single_check_and_full_p6_fail_agree(self):
        admin_page = page("/admin", "ADMIN", width=390, height=844, geometry={"clientWidth": 390, "documentScrollWidth": 406, "mainContainer": {"leftGutter": 16, "rightGutter": 16}})
        data = evidence(admin_page)
        result, _ = run_fixture(data)
        ctx = {"checkId": "P6-HORIZONTAL-OVERFLOW", "route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "expected": "document scrollWidth <= clientWidth + tolerance"}
        replay = agent.single_check_replay(data, "P6-HORIZONTAL-OVERFLOW", ctx)
        self.assertEqual("REPAIR_REQUIRED", result["status"])
        self.assertTrue(any(f["checkId"] == "P6-HORIZONTAL-OVERFLOW" for f in result["findings"]))
        self.assertEqual("FAIL", replay["status"])
        self.assertEqual("P6_BROWSER_SAMPLE_PIPELINE", replay["sampleCollector"])
        self.assertEqual(result["findings"][0]["evidence"][0]["actual"], replay["findings"][0]["evidence"][0]["actual"])

    def test_admin_overflow_single_check_and_full_p6_pass_agree(self):
        admin_page = page("/admin", "ADMIN", width=390, height=844, geometry={"clientWidth": 390, "documentScrollWidth": 390, "mainContainer": {"leftGutter": 16, "rightGutter": 16}})
        data = evidence(admin_page)
        result, _ = run_fixture(data)
        ctx = {"checkId": "P6-HORIZONTAL-OVERFLOW", "route": "/admin", "role": "ADMIN", "viewport": {"width": 390, "height": 844}, "expected": "document scrollWidth <= clientWidth + tolerance"}
        replay = agent.single_check_replay(data, "P6-HORIZONTAL-OVERFLOW", ctx)
        self.assertFalse(any(f["checkId"] == "P6-HORIZONTAL-OVERFLOW" for f in result["findings"]))
        self.assertEqual("PASS", replay["status"])
        self.assertEqual("P6_BROWSER_SAMPLE_PIPELINE", replay["sampleCollector"])

    def test_grouping_and_stable_id(self):
        data = evidence(page("/login", "ANONYMOUS", kind="login"), page(geometry={"clientWidth": 390, "documentScrollWidth": 520, "mainContainer": {"leftGutter": 16, "rightGutter": 16}}))
        first, handoff = run_fixture(data)
        second, _ = run_fixture(data)
        self.assertEqual(first["findings"][0]["findingId"], second["findings"][0]["findingId"])
        self.assertEqual(1, handoff["repairGroupCount"])

    def test_read_only_and_blocked_environment_helpers(self):
        self.assertEqual([], agent.mutation_delta({"a": "1"}, {"a": "1"}))
        self.assertEqual(["a"], agent.mutation_delta({"a": "1"}, {"a": "2"}))
        result, handoff = run_fixture({"browserCacheStrategy": "NONE", "pages": []})
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual([], handoff["repairGroups"])
        self.assertEqual(1, len(handoff["environmentBlockers"]))


if __name__ == "__main__":
    unittest.main()
