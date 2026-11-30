import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
VISUAL_QA_PATH = BLACKBOX / "visual_qa" / "visual_qa.py"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


visual_qa = load_module("visual_qa_impl", VISUAL_QA_PATH)


def base_page(viewport_name="desktop", width=1440, height=900):
    return {
        "route": "/workspace",
        "viewport": {"name": viewport_name, "width": width, "height": height},
        "document": {"scrollWidth": width, "scrollHeight": height},
        "elements": [
            {
                "name": "Save request",
                "role": "button",
                "criticality": "CRITICAL",
                "visible": True,
                "enabled": True,
                "mustBeEnabled": True,
                "visibleLabel": "Save request",
                "requiresVisibleLabel": True,
                "box": {"left": 40, "top": 120, "right": 180, "bottom": 164, "width": 140, "height": 44, "visibleRatio": 1},
            },
            {
                "name": "Request name",
                "role": "textbox",
                "criticality": "CRITICAL",
                "visible": True,
                "enabled": True,
                "visibleLabel": "Request name",
                "requiresVisibleLabel": True,
                "box": {"left": 40, "top": 60, "right": 360, "bottom": 104, "width": 320, "height": 44, "visibleRatio": 1},
            },
        ],
        "consoleEvents": [],
        "networkEvents": [{"url": "/api/state", "status": 200}],
        "screenshot": "desktop-workspace.png",
    }


def evidence(*pages):
    return {"testedSystem": "synthetic-customer", "viewportSet": visual_qa.VIEWPORTS, "screenshotRefs": [page.get("screenshot") for page in pages if page.get("screenshot")], "pages": list(pages)}


class VisualQaTests(unittest.TestCase):
    def test_pending_asset_is_unverified_but_independent_layout_failure_remains_fail(self):
        page = base_page()
        url = 'http://127.0.0.1:1234/photo.png'
        page['elements'].append({'name': 'Photo', 'role': 'img', 'src': url, 'naturalWidth': 0, 'naturalHeight': 0})
        page['consoleEvents'] = [{'type': 'error', 'text': 'Resource returned 404', 'location': {'url': url}}]
        resources = {url: {'state': 'PENDING_ACQUISITION', 'publicPath': '/photo.png'}}
        result = visual_qa.evaluate_visual_evidence(evidence(page), unavailable_resources=resources)
        self.assertEqual('BLOCKED', result['status'])
        self.assertTrue(all(f['failureOwner'] == 'ENVIRONMENT' for f in result['blockingFindings']))
        page['elements'][0]['visible'] = False
        result = visual_qa.evaluate_visual_evidence(evidence(page), unavailable_resources=resources)
        self.assertEqual('FAIL', result['status'])
        self.assertIn('CRITICAL_ELEMENT_HIDDEN', [f['code'] for f in result['blockingFindings']])

    def test_unrelated_resource_and_console_errors_are_not_reclassified(self):
        page = base_page()
        page['elements'].append({'name': 'Wrong path', 'role': 'img', 'src': 'http://127.0.0.1/wrong.png', 'naturalWidth': 0})
        page['consoleEvents'] = [{'type': 'error', 'text': 'Application failure', 'location': {'url': 'http://127.0.0.1/app.js'}}]
        result = visual_qa.evaluate_visual_evidence(evidence(page), unavailable_resources={'http://127.0.0.1/photo.png': {'state': 'PENDING_ACQUISITION'}})
        self.assertEqual('FAIL', result['status'])
        self.assertNotIn('RESOURCE_DEPENDENCY_UNAVAILABLE', [f['code'] for f in result['findings']])

    def test_required_image_with_zero_intrinsic_size_fails_objectively(self):
        page = base_page()
        page['elements'].append({'name': 'Required cover', 'role': 'img', 'required': True, 'visible': True, 'complete': True, 'naturalWidth': 0, 'naturalHeight': 0})
        result = visual_qa.evaluate_visual_evidence(evidence(page))
        self.assertEqual('FAIL', result['status'])
        self.assertIn('REQUIRED_IMAGE_NOT_LOADED', [f['code'] for f in result['findings']])

    def test_loaded_image_and_optional_omission_do_not_require_beauty_scoring(self):
        page = base_page()
        page['elements'].append({'name': 'Cover', 'role': 'img', 'visible': True, 'complete': True, 'naturalWidth': 24, 'naturalHeight': 24})
        page['elements'].append({'name': 'Optional', 'role': 'img', 'required': False, 'visible': False, 'naturalWidth': 0})
        self.assertEqual('PASS', visual_qa.evaluate_visual_evidence(evidence(page))['status'])

    def test_clean_page_passes(self):
        result = visual_qa.evaluate_visual_evidence(evidence(base_page()))
        self.assertEqual("PASS", result["status"])
        self.assertEqual(0, result["summary"]["criticalFindings"])

    def test_horizontal_overflow_with_critical_action_offscreen_fails(self):
        page = base_page("mobile", 390, 844)
        page["document"]["scrollWidth"] = 980
        page["horizontalOverflowAffectsCriticalAction"] = True
        page["elements"][0]["box"]["right"] = 960
        result = visual_qa.evaluate_visual_evidence(evidence(page))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("HORIZONTAL_OVERFLOW", [item["code"] for item in result["blockingFindings"]])

    def test_overlapping_critical_controls_fail(self):
        page = base_page()
        page["elements"][1]["box"] = dict(page["elements"][0]["box"])
        result = visual_qa.evaluate_visual_evidence(evidence(page))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("CRITICAL_ELEMENT_OVERLAP", [item["code"] for item in result["blockingFindings"]])

    def test_viewport_rounding_tolerance_preserves_real_clipping_failures(self):
        for overflow, ratio, expected in [(0.3, 0.995, "PASS"), (2, 0.95, "FAIL"), (0, 0.8, "FAIL")]:
            with self.subTest(overflow=overflow, ratio=ratio):
                page = base_page("mobile", 390, 844)
                page["elements"] = page["elements"][:1]
                page["elements"][0]["box"].update(top=800 + overflow, bottom=844 + overflow, visibleRatio=ratio)
                result = visual_qa.evaluate_visual_evidence(evidence(page))
                self.assertEqual(expected, result["status"], result["findings"])

    def test_hidden_required_submit_button_fails(self):
        page = base_page()
        page["elements"][0]["visible"] = False
        result = visual_qa.evaluate_visual_evidence(evidence(page))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("CRITICAL_ELEMENT_HIDDEN", [item["code"] for item in result["blockingFindings"]])

    def test_cosmetic_spacing_issue_is_non_blocking(self):
        page = base_page()
        page["cosmeticIssues"] = [{"code": "MINOR_SPACING", "message": "Secondary spacing is uneven."}]
        result = visual_qa.evaluate_visual_evidence(evidence(page))
        self.assertEqual("PASS", result["status"])
        self.assertEqual(1, result["summary"]["cosmeticFindings"])

    def test_console_error_that_breaks_page_fails(self):
        page = base_page()
        page["consoleEvents"] = [{"type": "error", "text": "Uncaught TypeError"}]
        result = visual_qa.evaluate_visual_evidence(evidence(page))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("CONSOLE_RUNTIME_ERROR", [item["code"] for item in result["blockingFindings"]])

    def test_failed_api_request_causing_empty_required_view_fails(self):
        page = base_page()
        page["requiredViewEmpty"] = True
        page["networkEvents"] = [{"url": "/api/requests", "status": 500}]
        result = visual_qa.evaluate_visual_evidence(evidence(page))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("NETWORK_BREAKS_REQUIRED_VIEW", [item["code"] for item in result["blockingFindings"]])

    def test_responsive_mobile_catastrophic_clipping_fails_when_required(self):
        page = base_page("mobile", 390, 844)
        page["catastrophicMobileBreakage"] = True
        result = visual_qa.evaluate_visual_evidence(evidence(page), {"responsiveRequired": True})
        self.assertEqual("FAIL", result["status"])
        self.assertIn("MOBILE_CATASTROPHIC_BREAKAGE", [item["code"] for item in result["blockingFindings"]])

    def test_minor_mobile_imperfection_with_desktop_contract_is_non_blocking(self):
        page = base_page("mobile", 390, 844)
        page["minorMobileImperfection"] = True
        result = visual_qa.evaluate_visual_evidence(evidence(page), {"responsiveRequired": False})
        self.assertEqual("PASS", result["status"])
        self.assertIn("MOBILE_MINOR_IMPERFECTION", [item["code"] for item in result["nonBlockingFindings"]])

    def test_modal_clipping_critical_action_fails(self):
        page = base_page()
        page["elements"][0]["modal"] = True
        page["elements"][0]["criticalActionClipped"] = True
        result = visual_qa.evaluate_visual_evidence(evidence(page))
        self.assertEqual("FAIL", result["status"])
        self.assertIn("MODAL_CRITICAL_ACTION_CLIPPED", [item["code"] for item in result["blockingFindings"]])

    def test_multiple_viewports_are_recorded_independently(self):
        result = visual_qa.evaluate_visual_evidence(evidence(base_page(), base_page("medium", 1024, 768), base_page("mobile", 390, 844)))
        self.assertEqual("PASS", result["status"])
        self.assertEqual(3, result["summary"]["viewports"])

    def test_adapter_runner_writes_visual_qa_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adapter = root / "adapter"
            out = root / "out"
            adapter.mkdir()
            script = adapter / "adapter.py"
            payload = evidence(base_page())
            script.write_text(
                "import json, os\nopen(os.environ['VISUAL_QA_EVIDENCE_PATH'], 'w', encoding='utf-8').write(%r)\n" % json.dumps(payload),
                encoding="utf-8",
            )
            manifest = adapter / "manifest.json"
            manifest.write_text(json.dumps({"schemaVersion": 1, "command": [str(Path(__import__("sys").executable)), "adapter.py"]}), encoding="utf-8")
            plan = adapter / "plan.json"
            plan.write_text(json.dumps({"acceptanceObligations": []}), encoding="utf-8")
            result = visual_qa.run_visual_qa(manifest, out, timeout_seconds=5, plan_path=plan)
            self.assertEqual("PASS", result["status"])
            self.assertTrue((out / "visual-qa-result.json").exists())


if __name__ == "__main__":
    unittest.main()
