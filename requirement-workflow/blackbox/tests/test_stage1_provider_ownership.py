"""Failed external invocations retain ownership through the artifact graph."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artifact_contract import Artifact, ArtifactGraph, ArtifactStore, ArtifactUnavailable, Capability
from requirement_resolution import CodexResolutionProvider
from semantic_compiler import CodexSemanticProvider


class Stage1ProviderOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sources = [{"requirementId": "REQ-001", "text": "Staff can view records.",
                         "classification": "REQUIRED"}]

    def exercise(self, kind, invocation, mutation=False):
        output = self.root / (kind + invocation["status"] + str(mutation))
        calls = []

        def invoke(prompt, workspace, timeout):
            calls.append(timeout)
            if mutation:
                prompt.write_text("Changed protected prompt")
            return invocation

        def produce(inputs):
            if kind == "semantic":
                value = CodexSemanticProvider().compile(self.sources, "source-hash", output)
            else:
                value = CodexResolutionProvider().resolve(self.sources, "source-hash", output)
            return {"SEMANTICS": value}

        graph = ArtifactGraph(
            [Artifact("SEMANTICS", lambda value: None), Artifact("GENERATION", lambda value: None)],
            [Capability("Stage1", (), ("SEMANTICS",), produce),
             Capability("Generate", ("SEMANTICS",), ("GENERATION",), lambda inputs: self.fail("No generation without semantics"))],
            ("GENERATION",))
        store = ArtifactStore(graph, {}, output / "trace.json")
        with patch("generation.provider.boundary.CodexCliProvider.run", side_effect=invoke), \
                patch("generation.provider.boundary.tree_hash", return_value="unchanged"):
            with self.assertRaises(ArtifactUnavailable) as raised:
                store.require("GENERATION")
        owner = "FRAMEWORK" if mutation else "PROVIDER"
        self.assertEqual(owner, raised.exception.owner)
        self.assertEqual([900], calls, "No retry or timeout increase")
        self.assertEqual(owner, store.states["SEMANTICS"]["owner"])
        self.assertEqual(owner, store.states["GENERATION"]["owner"])
        self.assertEqual(["Stage1"], [row["producer"] for row in store.invocations])
        receipt_name = "semantic-compilation-invocation.json" if kind == "semantic" else "requirements-resolution-invocation.json"
        receipt = json.loads((output / receipt_name).read_text())
        self.assertEqual(invocation["status"], receipt["status"])
        self.assertFalse((output / "coverage-recovery").exists())
        return receipt

    def test_semantic_invocation_failure_retains_provider_owner(self):
        for status in ("TIMEOUT", "FAIL", "INTERRUPTED", "BLOCKED"):
            with self.subTest(status=status):
                self.exercise("semantic", {"status": status, "stderr": "Recorded external failure"})

    def test_resolution_invocation_failure_retains_provider_owner(self):
        for status in ("TIMEOUT", "FAIL", "INTERRUPTED", "BLOCKED"):
            with self.subTest(status=status):
                self.exercise("resolution", {"status": status, "stderr": "Recorded external failure"})

    def test_protected_prompt_mutation_is_not_hidden_by_provider_timeout(self):
        for kind in ("semantic", "resolution"):
            with self.subTest(kind=kind):
                self.exercise(kind, {"status": "TIMEOUT"}, mutation=True)

    def test_native_provider_timeout_partial_output_remains_a_serializable_receipt(self):
        for kind in ("semantic", "resolution"):
            with self.subTest(kind=kind):
                output = self.root / (kind + "-native-timeout")
                error = subprocess.TimeoutExpired([], 900, output=b"partial", stderr=b"stream disconnected")
                with patch("generation.provider.boundary.subprocess.run", side_effect=error) as run, \
                        patch("generation.provider.boundary.tree_hash", return_value="unchanged"), \
                        patch("generation.provider.boundary.configured_codex_model", return_value="gpt-6-astra"):
                    with self.assertRaises(ValueError) as raised:
                        if kind == "semantic":
                            CodexSemanticProvider().compile(self.sources, "source-hash", output)
                        else:
                            CodexResolutionProvider().resolve(self.sources, "source-hash", output)
                self.assertEqual("PROVIDER", raised.exception.owner)
                self.assertEqual(2, run.call_count)
                self.assertEqual(run.call_args_list[0], run.call_args_list[1])
                self.assertEqual(900, run.call_args.kwargs["timeout"])
                name = "semantic-compilation-invocation.json" if kind == "semantic" else "requirements-resolution-invocation.json"
                receipt = json.loads((output / name).read_text())
                self.assertEqual("TIMEOUT", receipt["status"])
                self.assertEqual("partial", receipt["stdout"])
                self.assertEqual("stream disconnected", receipt["stderr"])
                self.assertEqual(2, receipt['attemptsExecuted'])
                self.assertTrue(receipt['retryExhausted'])
                self.assertTrue(receipt['humanInterventionRequired'])
                for attempt in receipt['attempts']:
                    self.assertTrue(Path(attempt['evidenceRef']).is_file())
                    self.assertTrue(attempt['workspaceRestored'])


if __name__ == "__main__":
    unittest.main()
