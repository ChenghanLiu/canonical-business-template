import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

BB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BB))
sys.path.insert(0, str(BB / "tests"))
import compiler
from evidence import select_obligations
from quality import validate_acceptance_plan
from semantic_compiler import CodexSemanticProvider, SemanticCompilationError, validate_semantic_result, unique_keys
from semantic_fixture import RecordedResolutionProvider, RecordedSemanticProvider
from multilingual_cases import PAIRS, expected_records


class MultilingualSemanticTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.provider = RecordedSemanticProvider(expected_records())

    def compile(self, text):
        path = self.root / "requirements.md"
        path.write_text("# Requirements\n- " + text + "\n", encoding="utf-8")
        return compiler.compile_acceptance_plan(path, provider=self.provider,
                                                resolution_provider=RecordedResolutionProvider())[0]

    def case(self, name):
        return next(p for p in PAIRS if p[0] == name)

    def parity(self, name):
        _, en, zh, _ = self.case(name)
        left, right = self.compile(en), self.compile(zh)
        self.assertEqual(left["status"], right["status"])
        self.assertEqual(len(left["acceptanceObligations"]), len(right["acceptanceObligations"]))
        for a, b in zip(left["acceptanceObligations"], right["acceptanceObligations"]):
            self.assertEqual(a["evidenceRequirements"], b["evidenceRequirements"])
            self.assertEqual(a["negativeCaseType"], b["negativeCaseType"])
        self.assertEqual(zh, right["sourceRequirements"][0]["text"])
        return right

    def test_chinese_backend_semantic_parity(self):
        plan = self.parity("backend")
        self.assertEqual(1, len(select_obligations(plan, "BACKEND_API")))
        self.assertIn("AUTHORIZATION", plan["acceptanceObligations"][0]["evidenceRequirements"])

    def test_chinese_browser_semantic_parity(self):
        plan = self.parity("browser")
        self.assertEqual(1, len(select_obligations(plan, "BROWSER")))
        self.assertEqual([], select_obligations(plan, "BACKEND_API"))

    def test_chinese_visual_semantic_parity(self):
        plan = self.parity("visual")
        self.assertEqual(1, len(select_obligations(plan, "BROWSER")))
        self.assertEqual(1, len(select_obligations(plan, "VISUAL")))

    def test_chinese_composite_semantic_parity(self):
        plan = self.parity("composite")
        self.assertEqual(2, len(plan["acceptanceObligations"]))
        self.assertEqual(1, len(select_obligations(plan, "BACKEND_API")))
        self.assertEqual(1, len(select_obligations(plan, "BROWSER")))

    def test_chinese_negative_semantic_parity(self):
        plan = self.parity("negative")
        self.assertTrue(plan["acceptanceObligations"][0]["negativeCase"])
        self.assertIn("NEGATIVE_BEHAVIOR", plan["acceptanceObligations"][0]["evidenceRequirements"])

    def test_chinese_product_language_is_browser(self):
        plan = self.parity("language")
        self.assertEqual(1, len(select_obligations(plan, "BROWSER")))
        self.assertEqual([], select_obligations(plan, "BACKEND_API"))

    def test_provider_omitted_chinese_observations_fails_contract(self):
        self.assertEqual("FAIL", self.parity("ambiguity")["status"])

    def test_unknown_chinese_fails_closed(self):
        plan = self.parity("unknown")
        self.assertEqual("FAIL", plan["status"])
        self.assertFalse(plan["acceptanceObligations"])

    def raw(self):
        text = self.case("backend")[2]
        self.compile(text)
        sources = [compiler.to_plain(s) for s in compiler.extract_source_requirements(self.root / "requirements.md")]
        return sources, self.provider.compile(sources, "hash")

    def test_invalid_schema_ids_fields_and_routing_fail_closed(self):
        sources, original = self.raw()
        mutations = [
            lambda d: d.update(extra=True),
            lambda d: d.update(requirementsHash="other"),
            lambda d: d.update(schemaVersion=True),
            lambda d: d["obligations"].append(copy.deepcopy(d["obligations"][0])),
            lambda d: d["obligations"][0].update(sourceRequirementId="REQ-999"),
            lambda d: d["obligations"][0].update(obligationId="unknown"),
            lambda d: d["obligations"][0].update(actor=""),
            lambda d: d["obligations"][0].update(sourceQuote="translated quote"),
            lambda d: d["obligations"][0].update(observation=[]),
            lambda d: d["obligations"][0]["observation"].update(kind="BACKEND_API_ZH"),
            lambda d: d["obligations"][0]["observation"].update(kind=["BACKEND_API", "BROWSER"]),
            lambda d: d["obligations"][0]["observation"].update(predicate=["first", "second"]),
            lambda d: d["obligations"][0]["observation"].update(persistence="true"),
            lambda d: d["obligations"][0]["observation"].update(negativeCaseType="UNKNOWN"),
            lambda d: d["obligations"][0]["observation"].update(kind="VISUAL"),
            lambda d: d["obligations"][0]["observation"].update(trigger=""),
            lambda d: d["obligations"][0].update(preconditions="missing array"),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(index=index):
                result = copy.deepcopy(original)
                mutate(result)
                with self.assertRaises(SemanticCompilationError):
                    validate_semantic_result(result, sources, "hash")

    def test_omitted_chinese_clause_cannot_freeze(self):
        sources, result = self.raw()
        result["obligations"][0]["sourceQuote"] = "会员"
        with self.assertRaisesRegex(SemanticCompilationError, "Uncovered source"):
            validate_semantic_result(result, sources, "hash")

    def test_duplicate_json_keys_fail_closed(self):
        with self.assertRaises(SemanticCompilationError):
            json.loads('{"schemaVersion":1,"schemaVersion":1}', object_pairs_hook=unique_keys)

    def test_quality_rechecks_provenance_and_typed_consistency(self):
        plan = self.compile(self.case("backend")[2])
        mutations = [
            lambda d: d["acceptanceObligations"][0].update(sourceQuote="会员"),
            lambda d: d["acceptanceObligations"][0].update(criticality="OPTIONAL"),
            lambda d: d["acceptanceObligations"][0].update(negativeCase=False),
            lambda d: d["acceptanceObligations"][0].update(action="changed"),
            lambda d: d["sourceRequirements"][0].update(text="changed"),
        ]
        for mutate in mutations:
            mutated = copy.deepcopy(plan)
            mutate(mutated)
            self.assertEqual("FAIL", validate_acceptance_plan(mutated)["status"])

    def test_source_ids_and_original_language_survive_freeze(self):
        plan = self.compile(self.case("backend")[2])
        self.assertEqual(["REQ-001"], plan["acceptanceObligations"][0]["sourceRequirementIds"])
        self.assertEqual(self.case("backend")[2], plan["acceptanceObligations"][0]["sourceQuote"])
        self.assertEqual("MODEL_SEMANTIC_V2", plan["compilationMethod"])

    def test_live_provider_requires_explicit_fresh_output(self):
        with self.assertRaises(SemanticCompilationError):
            CodexSemanticProvider().compile([], "hash", None)
        (self.root / "semantic-compilation").mkdir()
        with self.assertRaises(FileExistsError):
            CodexSemanticProvider().compile([], "hash", self.root)

    def test_provider_failure_has_receipt_and_no_fallback(self):
        with patch("generation.provider.boundary.CodexCliProvider.run", return_value={"status": "FAIL", "stderr": "unavailable"}) as run:
            with self.assertRaisesRegex(SemanticCompilationError, "provider failed"):
                CodexSemanticProvider().compile([], "hash", self.root)
        self.assertEqual(1, run.call_count)
        self.assertTrue((self.root / "semantic-compilation-invocation.json").is_file())
        self.assertFalse((self.root / "black-box-acceptance-plan-v1.json").exists())

    def test_canonical_result_only_not_recursive_search(self):
        def nested_only(prompt, workspace, timeout):
            (workspace / "nested").mkdir()
            (workspace / "nested/semantic-compilation.json").write_text("{}")
            return {"status": "PASS"}
        with patch("generation.provider.boundary.CodexCliProvider.run", side_effect=nested_only):
            with self.assertRaisesRegex(SemanticCompilationError, "canonical semantic result"):
                CodexSemanticProvider().compile([], "hash", self.root)

    def test_no_post_freeze_prose_classification(self):
        plan = self.compile(self.case("composite")[2])
        with patch("observability.observation_modalities", side_effect=AssertionError("No reclassification")), patch("semantic_compiler.compile_semantics", side_effect=AssertionError("No recompilation")):
            self.assertEqual(1, len(select_obligations(plan, "BACKEND_API")))
            self.assertEqual(1, len(select_obligations(plan, "BROWSER")))

    def test_recorded_real_model_response_preserves_paired_routing(self):
        response = json.loads((BB / "tests/fixtures/live-multilingual-semantic-response.json").read_text())
        # This archived response predates the v2 identity field; add deterministic
        # fixture-only identities before exercising the current validator.
        for index, atom in enumerate(response["obligations"], start=1):
            atom["semanticKey"] = "SEM-legacy-%03d" % index
            atom["factKind"] = "BUSINESS_OBSERVABLE"
        sources = [{"requirementId": "REQ-%03d" % (i * 2 + j + 1), "text": text}
                   for i, (_, en, zh, _) in enumerate(PAIRS) for j, text in enumerate((en, zh))]
        validate_semantic_result(response, sources, response["requirementsHash"])
        for i, (name, _, _, expected) in enumerate(PAIRS):
            groups = [[o for o in response["obligations"] if o["sourceRequirementId"] == "REQ-%03d" % (i * 2 + j + 1)] for j in (0, 1)]
            kinds = [[o["observation"]["kind"] for o in g] for g in groups]
            self.assertEqual(sorted(kinds[0]), sorted(kinds[1]), name)
            self.assertEqual({x[0] for x in expected}, set(kinds[0]), name)
            if not expected:
                for j in (0, 1):
                    self.assertTrue(any(a["sourceRequirementId"] == "REQ-%03d" % (i * 2 + j + 1) for a in response["ambiguities"]))
