import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
UI_DIVERSITY_PATH = BLACKBOX / "ui_diversity" / "ui_diversity.py"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ui_diversity = load_module("ui_diversity_impl", UI_DIVERSITY_PATH)


def collapsed(system_id, domain, traits):
    return {
        "systemId": system_id,
        "domain": domain,
        "requirementTraits": traits,
        "routes": ["/dashboard", "/items", "/items/new", "/items/:id/edit"],
        "navigation": ["Dashboard", "%s List" % domain, "Create %s" % domain],
        "pageTypes": ["dashboard", "table-list", "create-form", "edit-form"],
        "actions": ["Create %s" % domain, "Save %s" % domain, "Delete %s" % domain],
        "formGroups": ["%s Details" % domain, "Status"],
        "workflowScreens": ["CRUD list", "CRUD edit"],
        "roleViews": ["Admin"],
        "dashboardSections": ["Stats", "Recent %s" % domain],
    }


def approval():
    return {
        "systemId": "approval",
        "domain": "approval",
        "requirementTraits": ["queue", "review", "approve-reject", "status-progression"],
        "routes": ["/queue", "/queue/review", "/history"],
        "navigation": ["Review Queue", "Pending", "History"],
        "pageTypes": ["queue", "review-workbench", "audit-history"],
        "actions": ["Approve Request", "Reject Request", "Request Revision"],
        "formGroups": ["Decision", "Reviewer Notes"],
        "workflowScreens": ["Queue Triage", "Approval Decision"],
        "roleViews": ["Requester", "Manager"],
        "dashboardSections": ["Pending Approvals", "SLA Exceptions"],
    }


def scheduling():
    return {
        "systemId": "scheduling",
        "domain": "appointment",
        "requirementTraits": ["calendar", "time-slot", "booking-lifecycle"],
        "routes": ["/calendar", "/calendar/day", "/book"],
        "navigation": ["Calendar", "Available Slots", "Bookings"],
        "pageTypes": ["calendar", "time-slot-picker", "booking-confirmation"],
        "actions": ["Pick Time Slot", "Book Appointment", "Cancel Booking"],
        "formGroups": ["Patient", "Time Preference"],
        "workflowScreens": ["Calendar Slot Selection", "Booking Confirmation"],
        "roleViews": ["Patient", "Scheduler"],
        "dashboardSections": ["Today Schedule", "Open Slots"],
    }


def incident():
    return {
        "systemId": "incident",
        "domain": "incident",
        "requirementTraits": ["triage", "severity", "assignment", "resolution-lifecycle"],
        "routes": ["/triage", "/cases/:id", "/cases/:id/resolve"],
        "navigation": ["Triage", "Assigned Cases", "Resolution"],
        "pageTypes": ["triage-board", "case-detail", "resolution-workflow"],
        "actions": ["Assign Case", "Escalate Severity", "Resolve Incident"],
        "formGroups": ["Severity", "Assignment", "Resolution Notes"],
        "workflowScreens": ["Triage Board", "Resolution Timeline"],
        "roleViews": ["Agent", "Supervisor"],
        "dashboardSections": ["Critical Incidents", "Assigned Work"],
    }


def inventory():
    return {
        "systemId": "inventory",
        "domain": "inventory",
        "requirementTraits": ["stock", "filter", "catalog", "detail"],
        "routes": ["/catalog", "/catalog/:id", "/stock-adjustments"],
        "navigation": ["Catalog", "Stock Adjustments", "Low Stock"],
        "pageTypes": ["filterable-list", "detail", "stock-adjustment"],
        "actions": ["Filter Stock", "Adjust Quantity", "View Item"],
        "formGroups": ["Stock", "Supplier"],
        "workflowScreens": ["Inventory Browse", "Stock Adjustment"],
        "roleViews": ["Clerk", "Manager"],
        "dashboardSections": ["Low Stock", "Recent Adjustments"],
    }


class UiDiversityTests(unittest.TestCase):
    def test_same_template_with_renamed_labels_across_domains_fails(self):
        result = ui_diversity.evaluate_diversity([collapsed("a", "approval", ["approve-reject"]), collapsed("b", "appointment", ["calendar"])])
        self.assertEqual("FAIL", result["status"])
        self.assertEqual(1, result["summary"]["templateCollapseCount"])

    def test_shared_design_shell_with_different_workflows_passes(self):
        result = ui_diversity.evaluate_diversity([approval(), scheduling(), incident()])
        self.assertEqual("PASS", result["status"])

    def test_approval_vs_scheduling_has_meaningful_diversity(self):
        pair = ui_diversity.compare_pair(approval(), scheduling())
        self.assertTrue(pair["requirementsDiffer"])
        self.assertTrue(pair["meaningfulStructuralDifference"])
        self.assertFalse(pair["templateCollapse"])

    def test_crud_inventory_vs_incident_triage_passes(self):
        result = ui_diversity.evaluate_diversity([inventory(), incident()])
        self.assertEqual("PASS", result["status"])

    def test_identical_route_graph_actions_and_forms_are_suspicious(self):
        pair = ui_diversity.compare_pair(collapsed("a", "inventory", ["stock"]), collapsed("b", "incident", ["triage"]))
        self.assertTrue(pair["templateCollapse"])

    def test_same_components_but_different_information_architecture_passes(self):
        left = approval()
        right = scheduling()
        left["pageTypes"] = ["shell", "card", "form", "table"]
        right["pageTypes"] = ["shell", "card", "form", "calendar"]
        result = ui_diversity.evaluate_diversity([left, right])
        self.assertEqual("PASS", result["status"])

    def test_random_cosmetic_differences_only_still_fail_diversity(self):
        left = collapsed("a", "leave", ["approve-reject"])
        right = collapsed("b", "incident", ["triage"])
        left["theme"] = "blue"
        right["theme"] = "green"
        result = ui_diversity.evaluate_diversity([left, right])
        self.assertEqual("FAIL", result["status"])

    def test_at_least_three_materially_different_domain_patterns_are_counted(self):
        result = ui_diversity.evaluate_diversity([approval(), scheduling(), incident(), inventory()])
        self.assertGreaterEqual(result["summary"]["materiallyDifferentDomainPatterns"], 3)
        self.assertEqual("PASS", result["status"])


if __name__ == "__main__":
    unittest.main()
