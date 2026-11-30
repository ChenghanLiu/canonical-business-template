import copy
import sys
import unittest
from pathlib import Path

BB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BB))
from semantic_compiler import PROMPT, SEMANTIC_KEY_PATTERN, SemanticCompilationError, validate_semantic_result


def atom(index, source_id, text, key=None):
    return {"obligationId": "ACC-%03d" % index, "semanticKey": key or "SEM-fact-%03d" % index,
            "factKind": "BUSINESS_OBSERVABLE", "sourceRequirementId": source_id,
            "sourceQuote": text, "actor": "Role", "preconditions": [],
            "observation": {"kind": "BROWSER", "trigger": text, "predicate": text,
                            "persistence": False, "authorization": False, "negativeCaseType": "NONE"},
            "sideEffects": []}


class SemanticIdentityTests(unittest.TestCase):
    def test_prompt_declares_exact_validator_machine_key_contract(self):
        self.assertIn(SEMANTIC_KEY_PATTERN, PROMPT)
        self.assertIn("Machine identifiers are language-neutral ASCII", PROMPT)
        self.assertIn("in the original language", PROMPT)

    def test_original_language_facts_use_ascii_machine_keys(self):
        text = "\u5c45\u6c11\u53ef\u67e5\u770b\u672c\u4eba\u9884\u7ea6\u3002"
        source = {"requirementId": "REQ-001", "text": text}
        result = {"schemaVersion": 1, "requirementsHash": "fixture",
                  "obligations": [atom(1, "REQ-001", text, "SEM-own-bookings")], "ambiguities": []}
        self.assertEqual(validate_semantic_result(result, [source], "fixture"), result)
        self.assertEqual(result["obligations"][0]["sourceQuote"], text)
        for key in ["SEM-\u672c\u4eba\u9884\u7ea6", "SEM-ab", "SEM-has space", "SEM-" + "x" * 121]:
            with self.subTest(key=key):
                invalid = copy.deepcopy(result)
                invalid["obligations"][0]["semanticKey"] = key
                with self.assertRaises(SemanticCompilationError):
                    validate_semantic_result(invalid, [source], "fixture")

    def test_rich_fixture_is_identity_unique_without_a_fixed_obligation_cap(self):
        sources = [{"requirementId": "REQ-%03d" % i,
                    "text": "Requirement %d has one independently observable business outcome." % i}
                   for i in range(1, 29)]
        result = {"schemaVersion": 1, "requirementsHash": "fixture",
                  "obligations": [atom(i, source["requirementId"], source["text"])
                                  for i, source in enumerate(sources, start=1)], "ambiguities": []}
        validate_semantic_result(result, sources, "fixture")
        self.assertEqual(len(result["obligations"]), len({x["semanticKey"] for x in result["obligations"]}))
        self.assertTrue(all(x["factKind"] == "BUSINESS_OBSERVABLE" for x in result["obligations"]))

    def test_duplicate_business_identity_and_implementation_leaf_fail_closed(self):
        source = {"requirementId": "REQ-001", "text": "Member can view own reservation."}
        base = {"schemaVersion": 1, "requirementsHash": "fixture", "obligations": [atom(1, "REQ-001", source["text"])], "ambiguities": []}
        duplicate = copy.deepcopy(base)
        duplicate["obligations"].append(atom(2, "REQ-001", source["text"], "SEM-fact-001"))
        with self.assertRaises(SemanticCompilationError):
            validate_semantic_result(duplicate, [source], "fixture")
        leaf = copy.deepcopy(base)
        leaf["obligations"][0]["factKind"] = "IMPLEMENTATION_LEAF"
        with self.assertRaises(SemanticCompilationError):
            validate_semantic_result(leaf, [source], "fixture")
