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
from freeze import freeze_manifest
from quality import validate_acceptance_plan
from semantic_compiler import CodexSemanticProvider, PROMPT, SemanticCompilationError, validate_semantic_result
from semantic_fixture import RecordedResolutionProvider


def fact(text, actor, behavior="PROPERTY", kind="BACKEND_API", authorization=False, persistence=False):
    return {"obligationId": "ACC-001", "sourceRequirementId": "REQ-001",
            "sourceQuote": text, "actor": actor, "preconditions": [],
            "semanticKey": "SEM-observable-fact", "factKind": "BUSINESS_OBSERVABLE",
            "observation": {"kind": kind, "behavior": behavior, "trigger": text,
                            "predicate": text, "persistence": persistence,
                            "authorization": authorization, "negativeCaseType": "NONE"},
            "sideEffects": []}


class Provider:
    def __init__(self, atom):
        self.atom = atom

    def compile(self, sources, requirements_hash, output_dir=None):
        atom = copy.deepcopy(self.atom)
        atom.update(sourceRequirementId=sources[0]["requirementId"], sourceQuote=sources[0]["text"])
        return {"schemaVersion": 1, "requirementsHash": requirements_hash,
                "obligations": [atom], "ambiguities": []}


class ObservableActorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def validate(self, atom, require_behavior=True):
        source = {"requirementId": "REQ-001", "text": atom["sourceQuote"]}
        result = Provider(atom).compile([source], "fixture")
        return validate_semantic_result(result, [source], "fixture", require_behavior=require_behavior)

    def compile(self, atom):
        path = self.root / "requirements.md"
        path.write_text("# Requirements\n- " + atom["sourceQuote"] + "\n", encoding="utf-8")
        return compiler.compile_acceptance_plan(path, provider=Provider(atom),
                                                resolution_provider=RecordedResolutionProvider())

    def test_staff_actions_preserve_participant_in_both_languages(self):
        for text, role in [
            ("Staff can confirm a pending reservation.", "Staff"),
            ("\u5de5\u4f5c\u4eba\u5458\u53ef\u4ee5\u786e\u8ba4\u5f85\u5904\u7406\u9884\u7ea6\u3002", "\u5de5\u4f5c\u4eba\u5458"),
        ]:
            with self.subTest(text=text):
                plan, _ = self.compile(fact(text, role, "ACTION", "BROWSER", True, True))
                self.assertEqual("PASS", plan["status"])
                self.assertEqual(role, plan["acceptanceObligations"][0]["actor"])
                self.assertEqual(1, len(select_obligations(plan, "BROWSER")))
                self.assertEqual([], select_obligations(plan, "BACKEND_API"))

    def test_member_ownership_stays_actor_scoped(self):
        for text, actor in [
            ("A member may cancel only their own pending reservation.", "Member"),
            ("\u4f1a\u5458\u4ec5\u80fd\u53d6\u6d88\u672c\u4eba\u5f85\u786e\u8ba4\u9884\u7ea6\u3002", "\u4f1a\u5458"),
        ]:
            atom = fact(text, actor, "ACTION", authorization=True, persistence=True)
            self.validate(atom)
            atom["actor"] = None
            with self.assertRaises(SemanticCompilationError):
                self.validate(atom)

    def test_invariant_needs_no_invented_human(self):
        for text in [
            "Two active allocations must not occupy the same resource at the same time.",
            "\u540c\u4e00\u8d44\u6e90\u540c\u4e00\u65f6\u6bb5\u4e0d\u5f97\u5b58\u5728\u4e24\u4e2a\u6709\u6548\u9884\u7ea6\u3002",
        ]:
            plan, _ = self.compile(fact(text, None, persistence=True))
            self.assertEqual("PASS", plan["status"])
            self.assertIsNone(plan["acceptanceObligations"][0]["actor"])
            self.assertIn("PERSISTENCE", plan["acceptanceObligations"][0]["evidenceRequirements"])

    def test_visual_properties_require_no_fake_role(self):
        for text in [
            "Primary mobile controls must not be obscured.",
            "\u79fb\u52a8\u7aef\u4e3b\u8981\u64cd\u4f5c\u63a7\u4ef6\u4e0d\u5f97\u88ab\u906e\u6321\u3002",
        ]:
            plan, matrix = self.compile(fact(text, None, kind="VISUAL"))
            self.assertEqual("PASS", plan["status"])
            frozen = freeze_manifest(plan["source"]["requirementsHash"], plan, matrix, "PASS")
            with patch("observability.observation_modalities", side_effect=AssertionError("post-freeze inference")):
                self.assertEqual(1, len(select_obligations(plan, "BROWSER")))
                self.assertEqual(1, len(select_obligations(plan, "VISUAL")))
            self.assertEqual(frozen, freeze_manifest(plan["source"]["requirementsHash"], plan, matrix, "PASS"))

    def test_role_scoped_metric_retains_context_and_authorization(self):
        for text, actor in [
            ("Dashboard total equals the current role's visible reservations.", "Current role"),
            ("\u5de5\u4f5c\u53f0\u663e\u793a\u5f53\u524d\u89d2\u8272\u53ef\u89c1\u8303\u56f4\u5185\u7684\u9884\u7ea6\u603b\u6570\u3002", "\u5f53\u524d\u89d2\u8272"),
        ]:
            atom = fact(text, actor, authorization=True)
            plan, _ = self.compile(atom)
            self.assertEqual("PASS", plan["status"])
            self.assertIn("AUTHORIZATION", plan["acceptanceObligations"][0]["evidenceRequirements"])
            atom["actor"] = None
            with self.assertRaises(SemanticCompilationError):
                self.validate(atom)

    def test_unknown_real_actor_fails_closed_without_system_fallback(self):
        for actor in (None, "", "   ", False, []):
            with self.subTest(actor=actor), self.assertRaises(SemanticCompilationError):
                self.validate(fact("Confirm the pending operation.", actor, "ACTION"))
        atom = fact("Protected records must not be visible to unauthorized callers.", None)
        atom["observation"]["negativeCaseType"] = "UNAUTHORIZED_ACTION"
        with self.assertRaises(SemanticCompilationError):
            self.validate(atom)

    def test_property_family_has_explicit_absence_and_preserves_all_fields(self):
        for text, kind, persistence in [
            ("Resource detail displays name, description, quantity and local photo.", "BROWSER", False),
            ("All navigation, labels and validation messages use the requested language.", "BROWSER", False),
            ("First startup supplies representative records across valid workflow states.", "BACKEND_API", True),
            ("Restart neither duplicates bootstrap data nor overwrites saved changes.", "BACKEND_API", True),
            ("Current saved states appear in the permitted list and detail views.", "BROWSER", True),
        ]:
            atom = fact(text, None, kind=kind, persistence=persistence)
            plan, _ = self.compile(atom)
            self.assertEqual("PASS", plan["status"])
            self.assertEqual(text, plan["acceptanceObligations"][0]["expectedResult"])
            invalid = copy.deepcopy(atom)
            invalid["actor"] = ""
            with self.assertRaises(SemanticCompilationError):
                self.validate(invalid)

    def test_prompt_explains_nonempty_property_observation_context(self):
        self.assertIn("trigger and predicate must each be nonempty scalar strings", PROMPT)
        self.assertIn("For PROPERTY, trigger names the observation context", PROMPT)
        self.assertIn("Do not invent a business mutation or participant", PROMPT)

    def test_property_observation_context_survives_compile_freeze_and_revalidation(self):
        for kind in ("BACKEND_API", "BROWSER", "VISUAL"):
            with self.subTest(kind=kind):
                atom = fact("The required saved view remains readable.", None, kind=kind)
                atom["observation"]["trigger"] = "Inspect the required saved view."
                plan, matrix = self.compile(atom)
                self.assertEqual("PASS", plan["status"])
                item = plan["acceptanceObligations"][0]
                self.assertIsNone(item["actor"])
                self.assertEqual(atom["observation"], item["observableBehavior"])
                self.assertEqual(atom["observation"]["trigger"], item["action"])
                self.assertEqual([], item["sideEffects"])
                freeze_manifest(plan["source"]["requirementsHash"], plan, matrix, "PASS")
                self.assertEqual("PASS", validate_acceptance_plan(plan)["status"])

    def test_properties_never_allow_empty_or_nonscalar_trigger_or_predicate(self):
        for key in ("trigger", "predicate"):
            for value in ("", "   ", None, [], {}, False):
                atom = fact("The saved view remains readable.", None, kind="BROWSER")
                atom["observation"][key] = value
                with self.subTest(key=key, value=value), self.assertRaises(SemanticCompilationError):
                    self.validate(atom)

    def test_invalid_behavior_and_property_side_effects_fail_closed(self):
        for value in (None, "", True, [], "SYSTEM", "INVARIANT"):
            atom = fact("A resource remains available.", None)
            atom["observation"]["behavior"] = value
            with self.subTest(value=value), self.assertRaises(SemanticCompilationError):
                self.validate(atom)
        atom = fact("Saved records survive restart.", None, persistence=True)
        atom["sideEffects"] = ["A new unrelated business record is created."]
        with self.assertRaises(SemanticCompilationError):
            self.validate(atom)
        with self.assertRaises(SemanticCompilationError):
            self.validate(fact("The layout is visible.", "Member", "ACTION", "VISUAL"))

    def test_legacy_absent_behavior_does_not_relax_actor_validation(self):
        atom = fact("Member can open a record.", "Member", "ACTION", "BROWSER")
        del atom["observation"]["behavior"]
        self.validate(atom, require_behavior=False)
        with self.assertRaises(SemanticCompilationError):
            self.validate(atom)
        atom["actor"] = None
        with self.assertRaises(SemanticCompilationError):
            self.validate(atom, require_behavior=False)

    def test_plan_revalidation_rejects_behavior_and_actor_drift(self):
        plan, _ = self.compile(fact("Records remain present after restart.", None, persistence=True))
        self.assertEqual("PASS", validate_acceptance_plan(plan)["status"])
        for mutate in [
            lambda item: item["observableBehavior"].update(behavior="ACTION"),
            lambda item: item.update(actor=""),
            lambda item: item["observableBehavior"].update(authorization=True),
            lambda item: item.update(action="Changed action"),
            lambda item: item.update(evidenceRequirements=["VISUAL"]),
        ]:
            changed = copy.deepcopy(plan)
            mutate(changed["acceptanceObligations"][0])
            self.assertEqual("FAIL", validate_acceptance_plan(changed)["status"])

    def test_live_provider_enforces_explicit_behavior_before_returning(self):
        atom = fact("Resource names are displayed.", None, kind="BROWSER")
        sources = [{"requirementId": "REQ-001", "text": atom["sourceQuote"]}]
        def respond(prompt, workspace, timeout):
            value = Provider(atom).compile(sources, "fixture")
            (workspace / "semantic-compilation.json").write_text(json.dumps(value))
            return {"status": "PASS"}
        with patch("generation.provider.boundary.CodexCliProvider.run", side_effect=respond):
            value = CodexSemanticProvider().compile(sources, "fixture", self.root / "valid")
            self.assertIsNone(value["obligations"][0]["actor"])
            atom["actor"] = "Member"
            del atom["observation"]["behavior"]
            with self.assertRaisesRegex(SemanticCompilationError, "explicit observation behavior"):
                CodexSemanticProvider().compile(sources, "fixture", self.root / "legacy")
