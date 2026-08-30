import importlib.util
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer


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


def login_page(**login_overrides):
    login = {"formVisible": True, "formClipped": False, "badCredentialFeedbackVisible": False}
    login.update(login_overrides)
    return page("/login", "ANONYMOUS", kind="login", loginUx=login)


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


def blueprint_fixture():
    return {
        "blueprintVersion": "1",
        "product": {"name": "Fixture", "language": "en-US"},
        "roles": [{"roleId": "ROLE-A", "name": "Operator", "capabilities": ["CAP-1"]}],
        "entities": [{"entityId": "ENT-1", "name": "Thing", "fields": [{"name": "Name"}], "relationships": []}],
        "workflows": [{"workflowId": "WF-1", "name": "Flow", "actors": ["ROLE-A"], "states": ["NEW"], "transitions": [], "relatedEntities": ["ENT-1"], "relatedCapabilities": ["CAP-1"]}],
        "capabilities": [{"capabilityId": "CAP-1", "name": "Thing management", "required": True, "entities": ["ENT-1"], "workflows": ["WF-1"], "roles": ["ROLE-A"]}],
        "navigation": [{"roleId": "ROLE-A", "entries": [{"navId": "NAV-1", "label": "Thing", "routeExpectation": "/things"}]}],
    }


def run_fixture(browser_evidence, blueprint=None):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        project, evidence_path = write_fixture(root, browser_evidence)
        argv = [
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
        ]
        if blueprint:
            blueprint_path = root / "blueprint.json"
            blueprint_path.write_text(json.dumps(blueprint, ensure_ascii=False), encoding="utf-8")
            (root / "p4" / "role-materialization-evidence.yaml").write_text(json.dumps({"roles": [
                {"p1RoleId": "ROLE-A", "runtimeRoleId": "ROLE_A", "displayName": "Operator", "workspace": "operations", "landingRoute": "/operator", "demoAccount": {"username": "operator1", "password": "user123", "enabled": True, "displayName": "Operator", "role": "ROLE_A"}}
            ]}, ensure_ascii=False), encoding="utf-8")
            argv.extend(["--validation-mode", "SEMANTIC_BLUEPRINT_V1", "--blueprint", str(blueprint_path)])
        args = agent.build_parser().parse_args(argv)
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

    def test_generic_runtime_language_p6_fixture(self):
        result, _ = run_fixture(evidence(
            page("/login", "ANONYMOUS", visibleText="Fixture Login Account Access"),
            page("/operator", "ROLE_A", visibleText="Fixture Operator Dashboard Workflow")
        ), blueprint_fixture())
        self.assertEqual(0, result["metrics"]["blueprintLanguageFindings"])
        self.assertEqual("en-US", result["metrics"]["blueprintRuntimeLanguage"])

    def test_generic_required_context_failure_p6_fixture(self):
        result, _ = run_fixture(evidence(page("/login", "ANONYMOUS", visibleText="Fixture Login")), blueprint_fixture())
        self.assertGreater(result["metrics"]["blueprintFailedRequiredContexts"], 0)
        self.assertTrue(any(f["requirementLevel"] == "REQUIRED" for f in result["findings"]))

    def test_generic_p6_malformed_evidence_fails_closed(self):
        malformed = evidence(
            page("/login", "ANONYMOUS", visibleText="Fixture Login"),
            page("/operator", "ROLE_A", visibleText="Fixture Operator")
        )
        malformed["collectorFailures"] = [
            {"route": {"role": "ROLE_A", "path": "/operator", "kind": "landing"}, "status": "MISSING_ROLE_ACCOUNT"}
        ]
        result, _ = run_fixture(malformed, blueprint_fixture())
        self.assertNotEqual("PASS", result["status"])
        self.assertEqual("FAIL", result["metrics"]["evidenceShapeValidation"])
        self.assertEqual(1, result["metrics"]["malformedRequiredEvidenceFindings"])
        self.assertTrue(any(f["rootCauseKey"] == "INVALID_REQUIRED_CONTEXT_EVIDENCE" for f in result["findings"]))

    def test_generic_optional_context_failure_p6_fixture(self):
        result, _ = run_fixture(evidence(
            page("/login", "ANONYMOUS", visibleText="Fixture Login"),
            page("/operator", "ROLE_A", visibleText="Fixture Operator")
        ), blueprint_fixture())
        self.assertEqual(0, result["metrics"]["blueprintFailedRequiredContexts"])
        self.assertEqual(1, result["metrics"]["blueprintFailedOptionalContexts"])
        self.assertFalse(any(f["requirementLevel"] == "OPTIONAL" for f in result["findings"]))

    def test_v11_browser_lifecycle_prefers_explicit_env_binary(self):
        original = os.environ.get("P6_CHROME_BINARY")
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "chrome"
            fake.write_text("#!/bin/sh\n", encoding="utf-8")
            fake.chmod(0o755)
            os.environ["P6_CHROME_BINARY"] = str(fake)
            try:
                self.assertEqual(str(fake), agent.chrome_binary())
            finally:
                if original is None:
                    os.environ.pop("P6_CHROME_BINARY", None)
                else:
                    os.environ["P6_CHROME_BINARY"] = original

    def test_v11_debugging_port_is_unique_and_reusable(self):
        first = agent.reserve_debugging_port()
        second = agent.reserve_debugging_port()
        self.assertIsInstance(first, int)
        self.assertNotEqual(first, second)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.bind(("127.0.0.1", first))
        finally:
            sock.close()

    def test_v11_devtools_readiness_uses_json_version_endpoint(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/json/version":
                    body = json.dumps({"Browser": "fixture", "webSocketDebuggerUrl": "ws://127.0.0.1/devtools/browser/fixture"}).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                self.send_response(404)
                self.end_headers()

            def log_message(self, *_):
                return

        server = HTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever)
        thread.daemon = True
        thread.start()
        proc = type("Proc", (), {"poll": lambda self: None})()
        try:
            ready, port, strategy, notes = agent.wait_for_devtools_endpoint(server.server_port, tempfile.gettempdir(), proc, timeout=2)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(2)
        self.assertTrue(ready)
        self.assertEqual(str(server.server_port), port)
        self.assertEqual("jsonVersion", strategy)
        self.assertEqual("", notes)

    def test_v11_owned_chrome_process_cleanup_terminates_process(self):
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        result = agent.cleanup_owned_chrome_process(proc, timeout=2)
        self.assertIsNotNone(result["exitCode"])
        self.assertIsNotNone(proc.poll())

    def test_single_check_replay_fail(self):
        ctx = {"checkId": "P6-ACCESSIBILITY-BASIC", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "expected": "accessible controls"}
        result = agent.single_check_replay(evidence(page("/resources", "OWNER", width=390, height=844, accessibility={"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]})), "P6-ACCESSIBILITY-BASIC", ctx)
        self.assertEqual("FAIL", result["status"])
        self.assertTrue(result["executionContextMatched"])
        self.assertEqual("ACCESSIBILITY_BASIC", result["findings"][0]["category"])

    def test_target_specific_search_pass_select_fail_preserves_overall_fail(self):
        target = {"logicalElement": "RESOURCES_SEARCH_TEXT_INPUT", "expectedSelector": ".el-input__inner", "className": "el-input__inner", "type": "text", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}}
        ctx = {"checkId": "P6-ACCESSIBILITY-BASIC", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "target": target}
        data = evidence(page("/resources", "OWNER", width=390, height=844, accessibility={
            "allControls": [
                {"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": "Search resources"},
                {"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": ""},
            ],
            "missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": ""}],
        }))
        result = agent.single_check_replay(data, "P6-ACCESSIBILITY-BASIC", ctx)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("TARGET_FOUND_PASS", result["targetVerification"]["targetStatus"])
        self.assertEqual("FAIL", result["targetVerification"]["overallCheckStatus"])
        self.assertEqual(1, len(result["targetVerification"]["siblingFailuresRemaining"]))

    def test_target_specific_select_pass_search_fail_preserves_overall_fail(self):
        target = {"logicalElement": "RESOURCES_FILTER_SELECT_INPUT", "expectedSelector": ".el-select__input", "className": "el-select__input", "type": "text", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}}
        ctx = {"checkId": "P6-ACCESSIBILITY-BASIC", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "target": target}
        data = evidence(page("/resources", "OWNER", width=390, height=844, accessibility={
            "allControls": [
                {"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": ""},
                {"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": "Filter resources"},
            ],
            "missingControlNames": [{"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": ""}],
        }))
        result = agent.single_check_replay(data, "P6-ACCESSIBILITY-BASIC", ctx)
        self.assertEqual("FAIL", result["status"])
        self.assertEqual("TARGET_FOUND_PASS", result["targetVerification"]["targetStatus"])
        self.assertEqual("FAIL", result["targetVerification"]["overallCheckStatus"])
        self.assertEqual("ariaLabel", result["targetVerification"]["accessibleNameEvidence"]["field"])

    def test_target_specific_both_pass_and_both_fail(self):
        search = {"logicalElement": "RESOURCES_SEARCH_TEXT_INPUT", "expectedSelector": ".el-input__inner", "className": "el-input__inner", "type": "text", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}}
        both_pass = evidence(page("/resources", "OWNER", width=390, height=844, accessibility={"allControls": [
            {"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": "Search resources"},
            {"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": "Filter resources"},
        ], "missingControlNames": []}))
        replay = agent.single_check_replay(both_pass, "P6-ACCESSIBILITY-BASIC", {"checkId": "P6-ACCESSIBILITY-BASIC", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "target": search})
        self.assertEqual("PASS", replay["status"])
        self.assertEqual("TARGET_FOUND_PASS", replay["targetVerification"]["targetStatus"])
        both_fail = evidence(page("/resources", "OWNER", width=390, height=844, accessibility={"allControls": [
            {"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": ""},
            {"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": ""},
        ], "missingControlNames": [
            {"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": ""},
            {"tag": "input", "type": "text", "className": "el-select__input", "selector": ".el-select__input", "ariaLabel": ""},
        ]}))
        replay = agent.single_check_replay(both_fail, "P6-ACCESSIBILITY-BASIC", {"checkId": "P6-ACCESSIBILITY-BASIC", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}, "target": search})
        self.assertEqual("FAIL", replay["status"])
        self.assertEqual("TARGET_FOUND_FAIL", replay["targetVerification"]["targetStatus"])

    def test_target_specific_missing_ambiguous_context_and_unavailable(self):
        target = {"logicalElement": "RESOURCES_SEARCH_TEXT_INPUT", "expectedSelector": ".el-input__inner", "className": "el-input__inner", "type": "text", "route": "/resources", "role": "OWNER", "viewport": {"width": 390, "height": 844}}
        missing = agent.evaluate_accessibility_target(evidence(page("/resources", "OWNER", width=390, height=844, accessibility={"allControls": [{"tag": "input", "type": "text", "className": "other-input", "selector": ".other-input"}], "missingControlNames": []})), {"checkId": "P6-ACCESSIBILITY-BASIC"}, target, "PASS")
        self.assertEqual("TARGET_NOT_FOUND", missing["targetStatus"])
        ambiguous = agent.evaluate_accessibility_target(evidence(page("/resources", "OWNER", width=390, height=844, accessibility={"allControls": [
            {"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": "Search resources"},
            {"tag": "input", "type": "text", "className": "el-input__inner", "selector": ".el-input__inner", "ariaLabel": "Search resources 2"},
        ], "missingControlNames": []})), {"checkId": "P6-ACCESSIBILITY-BASIC"}, target, "PASS")
        self.assertEqual("TARGET_AMBIGUOUS", ambiguous["targetStatus"])
        mismatch = agent.evaluate_accessibility_target(evidence(page("/resources", "ADMIN", width=390, height=844)), {"checkId": "P6-ACCESSIBILITY-BASIC"}, target, "CONTEXT_MISMATCH")
        self.assertEqual("CONTEXT_MISMATCH", mismatch["targetStatus"])
        unavailable = agent.evaluate_accessibility_target({"pages": []}, {"checkId": "P6-ACCESSIBILITY-BASIC"}, target, "BLOCKED_ENVIRONMENT")
        self.assertEqual("EVIDENCE_UNAVAILABLE", unavailable["targetStatus"])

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

    def test_p6_version_is_1_2(self):
        self.assertEqual("1.2", agent.VERSION)

    def test_login_bad_credentials_correct_ux_passes(self):
        result, _ = run_fixture(evidence(login_page(
            badCredentialFeedbackVisible=True,
            badCredentialRequestAttempted=True,
            authResponse={"httpStatus": 401, "classification": "BAD_CREDENTIALS"},
            frontend={"classification": "BAD_CREDENTIALS", "visibleFeedbackText": "用户名或密码错误"},
        )))
        self.assertFalse(any(f["checkId"] == "P6-LOGIN-UX" for f in result["findings"]))

    def test_login_session_expired_misclassification_is_structured(self):
        result, handoff = run_fixture(evidence(login_page(
            badCredentialRequestAttempted=True,
            authResponse={"httpStatus": 401, "classification": "BAD_CREDENTIALS"},
            frontend={"classification": "SESSION_EXPIRED"},
            sessionExpiredFeedbackVisible=True,
        )))
        finding = next(f for f in result["findings"] if f["checkId"] == "P6-LOGIN-UX")
        self.assertEqual("SESSION_EXPIRED_MISCLASSIFICATION", finding["failureSemantics"])
        self.assertEqual("AUTH_ERROR_CLASSIFICATION", finding["rootCauseKey"])
        self.assertEqual("LOGIN_BAD_CREDENTIAL_FEEDBACK", finding["logicalElement"])
        self.assertEqual("LOGIN_UX_REPAIR", finding["suggestedRepairClass"])
        self.assertEqual("1.2", finding["checkVersion"])
        self.assertEqual(1, handoff["repairGroupCount"])
        self.assertEqual("AUTH_ERROR_CLASSIFICATION", handoff["repairGroups"][0]["groupRootCause"].split("|")[-1])

    def test_login_classified_but_not_rendered_is_distinct(self):
        result, _ = run_fixture(evidence(login_page(
            badCredentialRequestAttempted=True,
            authResponse={"httpStatus": 401, "classification": "BAD_CREDENTIALS"},
            frontend={"classification": "BAD_CREDENTIALS"},
        )))
        finding = next(f for f in result["findings"] if f["checkId"] == "P6-LOGIN-UX")
        self.assertEqual("BAD_CREDENTIALS_CLASSIFIED_BUT_NOT_RENDERED", finding["failureSemantics"])
        self.assertEqual("LOGIN_ERROR_RENDERING", finding["rootCauseKey"])
        self.assertEqual(401, finding["actualStructured"]["httpStatus"])

    def test_login_redirect_clears_error_is_distinct(self):
        result, _ = run_fixture(evidence(login_page(
            badCredentialRequestAttempted=True,
            authResponse={"httpStatus": 401, "classification": "BAD_CREDENTIALS"},
            redirectOccurred=True,
        )))
        finding = next(f for f in result["findings"] if f["checkId"] == "P6-LOGIN-UX")
        self.assertEqual("LOGIN_REDIRECT_CLEARED_FEEDBACK", finding["failureSemantics"])
        self.assertEqual("LOGIN_REDIRECT_STATE", finding["rootCauseKey"])

    def test_login_environment_failure_is_not_customer_bad_credentials(self):
        result, handoff = run_fixture(evidence(login_page(
            badCredentialRequestAttempted=True,
            environmentFailure=True,
        )))
        finding = next(f for f in result["findings"] if f["checkId"] == "P6-LOGIN-UX")
        self.assertEqual("LOGIN_REQUEST_FAILED_ENVIRONMENT", finding["failureSemantics"])
        self.assertEqual("ENVIRONMENT", finding["repairScope"])
        self.assertEqual("BLOCKED_BY_ENVIRONMENT", finding["status"])
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(0, handoff["repairGroupCount"])

    def test_accessibility_one_control_three_viewports_aggregates(self):
        missing = [{"tag": "input", "type": "file", "className": "el-upload__input"}]
        result, handoff = run_fixture(evidence(
            login_page(badCredentialFeedbackVisible=True, badCredentialRequestAttempted=True),
            page("/account", "OWNER", width=1440, height=900, accessibility={"missingControlNames": missing}),
            page("/account", "OWNER", width=1280, height=720, accessibility={"missingControlNames": missing}),
            page("/account", "OWNER", width=390, height=844, accessibility={"missingControlNames": missing}),
        ))
        findings = [f for f in result["findings"] if f["checkId"] == "P6-ACCESSIBILITY-BASIC"]
        self.assertEqual(1, len(findings))
        self.assertEqual("ACCOUNT_PET_UPLOAD_INPUT", findings[0]["logicalElement"])
        self.assertEqual(3, len(findings[0]["contexts"]))
        self.assertEqual(1, handoff["repairGroupCount"])

    def test_accessibility_two_different_controls_are_atomic(self):
        result, handoff = run_fixture(evidence(login_page(badCredentialFeedbackVisible=True, badCredentialRequestAttempted=True), page("/resources", "OWNER", accessibility={"missingControlNames": [
            {"tag": "input", "type": "text", "className": "el-input__inner"},
            {"tag": "input", "type": "text", "className": "el-select__input"},
        ]})))
        findings = [f for f in result["findings"] if f["checkId"] == "P6-ACCESSIBILITY-BASIC"]
        self.assertEqual(2, len(findings))
        self.assertEqual({"RESOURCES_SEARCH_TEXT_INPUT", "RESOURCES_FILTER_SELECT_INPUT"}, {f["logicalElement"] for f in findings})
        self.assertEqual(2, handoff["repairGroupCount"])

    def test_accessibility_different_components_do_not_overgroup(self):
        result, handoff = run_fixture(evidence(
            login_page(badCredentialFeedbackVisible=True, badCredentialRequestAttempted=True),
            page("/account", "OWNER", accessibility={"missingControlNames": [{"tag": "input", "type": "file", "className": "el-upload__input"}]}),
            page("/resources", "OWNER", accessibility={"missingControlNames": [{"tag": "input", "type": "text", "className": "el-select__input"}]}),
        ))
        findings = [f for f in result["findings"] if f["checkId"] == "P6-ACCESSIBILITY-BASIC"]
        self.assertEqual(2, len(findings))
        self.assertEqual(2, handoff["repairGroupCount"])
        self.assertEqual({"AccountCenterView.vue", "FilterBar.vue"}, {g["groupComponentHints"][0] for g in handoff["repairGroups"]})

    def test_accessibility_shared_component_can_group_across_viewports(self):
        missing = [{"tag": "input", "type": "text", "className": "el-select__input"}]
        result, handoff = run_fixture(evidence(
            login_page(badCredentialFeedbackVisible=True, badCredentialRequestAttempted=True),
            page("/resources", "OWNER", width=1440, height=900, accessibility={"missingControlNames": missing}),
            page("/resources", "OWNER", width=390, height=844, accessibility={"missingControlNames": missing}),
        ))
        findings = [f for f in result["findings"] if f["checkId"] == "P6-ACCESSIBILITY-BASIC"]
        self.assertEqual(1, len(findings))
        self.assertEqual("FilterBar.vue", findings[0]["componentHint"])
        self.assertEqual(2, len(findings[0]["contexts"]))
        self.assertEqual(1, handoff["repairGroupCount"])

    def test_accessibility_icon_button_is_separate_atomic_finding(self):
        result, _ = run_fixture(evidence(login_page(badCredentialFeedbackVisible=True, badCredentialRequestAttempted=True), page("/resources", "OWNER", accessibility={"missingControlNames": [
            {"tag": "button", "type": "button", "className": "icon-only"},
            {"tag": "input", "type": "text", "className": "el-select__input"},
        ]})))
        findings = [f for f in result["findings"] if f["checkId"] == "P6-ACCESSIBILITY-BASIC"]
        self.assertEqual(2, len(findings))
        self.assertTrue(any("ICON_BUTTON" in f["logicalElement"] for f in findings))

    def test_accessibility_partial_repair_preserves_fingerprint(self):
        missing = [{"tag": "input", "type": "text", "className": "el-select__input"}]
        first, _ = run_fixture(evidence(
            login_page(badCredentialFeedbackVisible=True, badCredentialRequestAttempted=True),
            page("/resources", "OWNER", width=1440, height=900, accessibility={"missingControlNames": missing}),
            page("/resources", "OWNER", width=390, height=844, accessibility={"missingControlNames": missing}),
        ))
        second, _ = run_fixture(evidence(
            login_page(badCredentialFeedbackVisible=True, badCredentialRequestAttempted=True),
            page("/resources", "OWNER", width=390, height=844, accessibility={"missingControlNames": missing}),
        ))
        f1 = next(f for f in first["findings"] if f["logicalElement"] == "RESOURCES_FILTER_SELECT_INPUT")
        f2 = next(f for f in second["findings"] if f["logicalElement"] == "RESOURCES_FILTER_SELECT_INPUT")
        self.assertEqual(f1["fingerprint"], f2["fingerprint"])
        self.assertEqual(f1["findingId"], f2["findingId"])


if __name__ == "__main__":
    unittest.main()
