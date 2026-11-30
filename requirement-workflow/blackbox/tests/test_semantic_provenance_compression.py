import unittest

from freeze import data_hash
from semantic_compiler import SemanticCompilationError, SemanticCoverageError, validate_semantic_result


def sources():
    return [
        {"requirementId": "REQ-001", "text": "会员提交订单。", "classification": "REQUIRED"},
        {"requirementId": "REQ-002", "text": "提交后订单保存。", "classification": "REQUIRED"},
        {"requirementId": "REQ-003", "text": "Java、Maven、Docker。", "classification": "REQUIRED"},
        {"requirementId": "REQ-004", "text": "会员不得提交空订单。", "classification": "REQUIRED"},
    ]


def obligation(oid="ACC-001", refs=None, key="SEM-order-submit"):
    refs = refs or ["REQ-001"]
    quote_map = {"REQ-001": "会员提交订单。", "REQ-002": "提交后订单保存。", "REQ-004": "会员不得提交空订单。"}
    return {
        "obligationId": oid,
        "sourceRequirementIds": refs,
        "sourceQuotes": {ref: quote_map[ref] for ref in refs},
        "actor": "会员",
        "preconditions": [],
        "observation": {"kind": "BACKEND_API", "behavior": "ACTION", "trigger": "会员提交订单",
                         "predicate": "订单被保存", "persistence": True, "authorization": False,
                         "negativeCaseType": "NONE"},
        "sideEffects": ["订单保存"], "semanticKey": key, "factKind": "BUSINESS_OBSERVABLE",
    }


class SemanticProvenanceCompressionTests(unittest.TestCase):
    def valid(self):
        value = sources()
        result = {
            "schemaVersion": 1, "requirementsHash": data_hash(value),
            "obligations": [obligation(refs=["REQ-001", "REQ-002"]), obligation("ACC-002", ["REQ-004"], "SEM-empty-order-rejected")],
            "ambiguities": [{"ambiguityId": "AMB-001", "sourceRequirementId": "REQ-004",
                             "sourceQuote": "会员不得提交空订单。", "issue": "拒绝空订单的错误形式未指定。",
                             "impact": "保留为可观察的拒绝结果。"}],
            "sourceAccounting": {
                "REQ-001": {"classification": "BUSINESS_OBSERVABLE", "obligationIds": ["ACC-001"], "ambiguityIds": []},
                "REQ-002": {"classification": "BUSINESS_OBSERVABLE", "obligationIds": ["ACC-001"], "ambiguityIds": []},
                "REQ-003": {"classification": "NON_BUSINESS_CONTEXT", "obligationIds": [], "ambiguityIds": []},
                "REQ-004": {"classification": "BUSINESS_OBSERVABLE", "obligationIds": ["ACC-002"], "ambiguityIds": ["AMB-001"]},
            },
        }
        return value, result

    def test_multiple_fragments_one_obligation_and_provenance(self):
        value, result = self.valid()
        self.assertIs(validate_semantic_result(result, value, data_hash(value), require_behavior=True), result)
        self.assertEqual(["REQ-001", "REQ-002"], result["obligations"][0]["sourceRequirementIds"])

    def test_non_business_context_is_explicitly_accounted(self):
        value, result = self.valid()
        result["sourceAccounting"]["REQ-003"]["classification"] = "BUSINESS_OBSERVABLE"
        with self.assertRaises(SemanticCoverageError):
            validate_semantic_result(result, value, data_hash(value), require_behavior=True)

    def test_duplicate_semantic_key_is_not_fake_deduplication(self):
        value, result = self.valid()
        result["obligations"][1]["semanticKey"] = "SEM-order-submit"
        with self.assertRaises(SemanticCompilationError):
            validate_semantic_result(result, value, data_hash(value), require_behavior=True)

    def test_genuine_ambiguity_remains_separate(self):
        value, result = self.valid()
        self.assertEqual("AMB-001", result["ambiguities"][0]["ambiguityId"])
        validate_semantic_result(result, value, data_hash(value), require_behavior=True)

    def test_distinct_semantics_must_not_share_key(self):
        value, result = self.valid()
        result["obligations"][1]["semanticKey"] = "SEM-different-business-fact"
        self.assertIs(validate_semantic_result(result, value, data_hash(value), require_behavior=True), result)

    def test_collection_limit_remains_bounded(self):
        value = [{"requirementId": "REQ-001", "text": "提交订单。", "classification": "REQUIRED"}]
        result = {"schemaVersion": 1, "requirementsHash": data_hash(value), "obligations": [], "ambiguities": []}
        result["ambiguities"] = [{"ambiguityId": "AMB-%03d" % i, "sourceRequirementId": "REQ-001",
                                   "sourceQuote": "提交订单。", "issue": "x", "impact": "y"} for i in range(1001)]
        with self.assertRaises(SemanticCompilationError):
            validate_semantic_result(result, value, data_hash(value))


if __name__ == "__main__":
    unittest.main()
