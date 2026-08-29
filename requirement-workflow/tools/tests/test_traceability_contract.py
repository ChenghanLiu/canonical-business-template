import unittest

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "requirement-workflow" / "tools"))

from traceability_contract import raw_requirement_units, p2_trace, p3_trace, visible_language_mismatch


class TraceabilityContractTest(unittest.TestCase):
    def test_raw_units_have_stable_identity_and_types(self):
        raw = "\n".join([
            "# System",
            "Roles: Admin, Member",
            "The application must use Chinese language.",
            "Admin can manage resources.",
            "Member can search resources.",
        ])
        units = raw_requirement_units(raw)
        self.assertTrue(all(item["requirementId"].startswith("REQ-UNIT-") for item in units))
        self.assertIn("ROLE", {item["requirementType"] for item in units})
        self.assertIn("PRODUCT_LANGUAGE", {item["requirementType"] for item in units})
        self.assertIn("ROLE_CAPABILITY", {item["requirementType"] for item in units})

    def test_required_zh_cn_surface_rejects_action_heavy_english(self):
        self.assertTrue(visible_language_mismatch("zh-CN", "Login Dashboard Resource Submit Cancel Search"))
        self.assertFalse(visible_language_mismatch("zh-CN", "登录 看板 资源 提交 取消 搜索"))

    def test_parent_accounting_and_passthrough_preserve_child_ids(self):
        raw = "\n".join([
            "Service Module",
            "- Field One",
            "- Field Two",
            "The final customer UI MUST be Chinese.",
            "Payment behavior must remain demo/non-production.",
        ])
        units = raw_requirement_units(raw)
        parent_id = units[0]["requirementId"]
        requirements = {
            "requirementTraceability": units,
            "capabilities": [{"id": "CAP-SERVICE", "actor": "ADMIN", "action": "Service Module", "object": "records", "requirementIds": [parent_id], "source": {"excerpt": "Service Module"}}],
            "locale": {"primary": "zh-CN"},
        }
        artifacts = {
            "canonicalMapping": {"requirementMappings": [{"requirementId": parent_id, "mappingId": "MAP-SERVICE", "canonicalModule": "CATALOG", "implementationOwner": "CATALOG"}]},
            "roleCapabilityMatrix": {},
            "moduleSelection": {"modules": [{"module": "CATALOG", "status": "ENABLED"}]},
        }
        trace = p2_trace(requirements, artifacts)
        states = {item["sourceText"]: item["state"] for item in trace["requirements"]}
        self.assertEqual("DIRECTLY_MAPPED", states["Service Module"])
        self.assertEqual("ACCOUNTED_BY_PARENT_MAPPING", states["- Field One"])
        self.assertEqual("ACCOUNTED_BY_PARENT_MAPPING", states["- Field Two"])
        self.assertEqual("CROSS_CUTTING_PASSTHROUGH", states["The final customer UI MUST be Chinese."])
        self.assertEqual("CROSS_CUTTING_PASSTHROUGH", states["Payment behavior must remain demo/non-production."])

        _, obligations = p3_trace({"mapping": {"traceabilityContract": trace}, "requirements": requirements}, {"customerBuildSpec": {}, "productPlan": {}})
        by_text = {item["sourceText"]: item for item in obligations}
        self.assertEqual(units[1]["requirementId"], by_text["- Field One"]["requirementId"])
        self.assertEqual(parent_id, by_text["- Field One"]["parentRequirementId"])
        self.assertEqual("CROSS_CUTTING_PASSTHROUGH", by_text["The final customer UI MUST be Chinese."]["accountingState"])

    def test_ambiguous_atomic_without_parent_fails_closed(self):
        units = raw_requirement_units("- Field Without Parent")
        trace = p2_trace({"requirementTraceability": units}, {"canonicalMapping": {"requirementMappings": []}, "roleCapabilityMatrix": {}, "moduleSelection": {}})
        self.assertEqual("UNMAPPED", trace["requirements"][0]["state"])

    def test_large_atomic_hierarchy_does_not_need_one_mapping_per_atom(self):
        raw = "\n".join(["Generic Module"] + ["- Field %02d" % i for i in range(20)] + ["- State %02d" % i for i in range(10)] + ["- View Item", "- Create Item", "- Approve Item", "- Update Item", "- Archive Item"])
        units = raw_requirement_units(raw)
        parent_id = units[0]["requirementId"]
        requirements = {"requirementTraceability": units, "capabilities": [{"id": "CAP-GENERIC", "action": "Generic Module", "object": "records", "requirementIds": [parent_id], "source": {"excerpt": "Generic Module"}}]}
        artifacts = {"canonicalMapping": {"requirementMappings": [{"requirementId": parent_id, "mappingId": "MAP-GENERIC", "canonicalModule": "CATALOG", "implementationOwner": "CATALOG"}]}, "roleCapabilityMatrix": {}, "moduleSelection": {"modules": [{"module": "CATALOG", "status": "ENABLED"}]}}
        trace = p2_trace(requirements, artifacts)
        directly_mapped = [item for item in trace["requirements"] if item["state"] == "DIRECTLY_MAPPED"]
        accounted = [item for item in trace["requirements"] if item["state"] == "ACCOUNTED_BY_PARENT_MAPPING"]
        self.assertEqual(1, len(directly_mapped))
        self.assertGreaterEqual(len(accounted), 30)


if __name__ == "__main__":
    unittest.main()
