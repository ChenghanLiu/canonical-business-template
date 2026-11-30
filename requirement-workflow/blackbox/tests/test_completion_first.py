import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from completion_first import capability_graph, can_execute, hard_stop_record, pipeline_outcome


class CompletionFirstTests(unittest.TestCase):
    def test_degraded_asset_does_not_block_independent_api_branch(self):
        graph = capability_graph()
        for name in ["requirements_resolution", "semantic_compilation", "acceptance_freeze", "whole_app_generation", "backend_build", "backend_runtime"]:
            graph[name]["status"] = "PASS"
        graph["asset_acquisition"]["status"] = "DEGRADED"
        self.assertTrue(can_execute(graph, "api_acceptance"))
        self.assertEqual("COMPLETED_WITH_FINDINGS", pipeline_outcome(graph))

    def test_visual_findings_do_not_block_safe_delivery(self):
        graph = capability_graph()
        for name in [
            "requirements_resolution", "semantic_compilation", "acceptance_freeze",
            "whole_app_generation", "delivery_packaging",
        ]:
            graph[name]["status"] = "PASS"
        graph["visual_acceptance"]["status"] = "DEGRADED"
        self.assertTrue(can_execute(graph, "fresh_restore_verification"))
        self.assertEqual("COMPLETED_WITH_FINDINGS", pipeline_outcome(graph))

    def test_hard_stop_record_names_independent_branches(self):
        record = hard_stop_record("provider-unavailable", "PROVIDER", "whole_app_generation", "No source can be produced safely.", ["backend_build"], ["requirements_resolution"])
        self.assertEqual("whole_app_generation", record["failedCapability"])
        self.assertEqual(["requirements_resolution"], record["downstreamCapabilitiesStillIndependent"])


if __name__ == "__main__":
    unittest.main()
