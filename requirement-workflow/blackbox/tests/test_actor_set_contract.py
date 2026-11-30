import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

BB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BB))
sys.path.insert(0, str(BB / 'tests'))
from actor_contract import actor_identity, actor_members
from artifact_contract import ContractError, Materialized, write_native_summary
from canonical_runner import CanonicalRunner
from observability import actor_errors
from quality import validate_acceptance_plan
import test_observable_actor as fixture


class ActorSetContractTests(unittest.TestCase):
    def test_order_and_display_are_not_identity(self):
        one = {'quantifier': 'EACH', 'members': ['Reviewer', 'Requester'], 'display': 'Any display punctuation'}
        two = {'quantifier': 'EACH', 'members': ['Requester', 'Reviewer'], 'display': 'Different formatting'}
        self.assertEqual(actor_identity(one), actor_identity(two))
        self.assertEqual(('Requester', 'Reviewer'), actor_members(one))
        self.assertEqual(('Requester,Reviewer',), actor_members('Requester,Reviewer'))

    def test_unknown_quantifiers_and_invalid_members_fail_closed(self):
        for bad in [None, [], ['A', 'A'], ['A', ''], ['A', ' A'], ['A', 2]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                actor_members({'quantifier': 'EACH', 'members': bad})
        for quantifier in ['ANY', 'ALL', 'each', '', None]:
            with self.subTest(quantifier=quantifier), self.assertRaises(ValueError):
                actor_members({'quantifier': quantifier, 'members': ['A', 'B']})

    def test_each_semantics_compile_and_survive_quality_gate(self):
        harness = fixture.ObservableActorTests()
        harness.setUp()
        self.addCleanup(harness.doCleanups)
        actor = {'quantifier': 'EACH', 'members': ['Requester', 'Reviewer']}
        atom = fixture.fact('Each Requester and Reviewer sees only their permitted records.', actor, authorization=True)
        plan, _ = harness.compile(atom)
        self.assertEqual('PASS', plan['status'])
        self.assertEqual(actor, plan['acceptanceObligations'][0]['actor'])
        self.assertEqual('PASS', validate_acceptance_plan(plan)['status'])
        broken = copy.deepcopy(plan)
        broken['acceptanceObligations'][0]['actor']['quantifier'] = 'ANY'
        self.assertEqual('FAIL', validate_acceptance_plan(broken)['status'])
        atom['observation']['authorization'] = False
        self.assertTrue(actor_errors(actor, atom['observation'], []))


class NativeSummaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / 'summary.json'

    def test_completed_native_capability_summary_never_reexecutes_validation(self):
        receipt = {'status': 'BLOCKED', 'findings': [], 'sourceHashVerified': True}
        service = Mock(return_value=receipt)
        runner = SimpleNamespace(services=SimpleNamespace(validate=service), write=Mock())
        artifacts = CanonicalRunner.validate(runner, {'ENGINEERED_SOURCE': {'path': '/unused/source'},
            'REVALIDATION_CONTEXT': {'path': '/unused/context'}})
        write_native_summary(self.output, artifacts)
        result = json.loads(self.output.read_text())
        self.assertEqual(1, service.call_count)
        self.assertEqual('DEGRADED', result['ACCEPTANCE_RESULT']['materialization']['status'])
        self.assertEqual('BLOCKED', result['ACCEPTANCE_RESULT']['value']['status'])
        self.assertTrue(result['ACCEPTANCE_RESULT']['materialization']['reason'])
        self.assertEqual(receipt, runner.write.call_args.args[1])

    def test_report_preserves_nested_materialization_and_refuses_overwrite(self):
        value = {'results': [Materialized({'status': 'FAIL'}, 'DEGRADED', 'Counterexample')]}
        write_native_summary(self.output, value)
        before = self.output.read_bytes()
        with self.assertRaises(FileExistsError):
            write_native_summary(self.output, {'status': 'PASS'})
        self.assertEqual(before, self.output.read_bytes())
        self.assertEqual([self.output], list(self.output.parent.iterdir()))

    def test_invalid_report_has_no_partial_output(self):
        for invalid, error in [(object(), TypeError), (float('nan'), ValueError),
                               (Materialized({}, 'PASS'), ContractError)]:
            with self.subTest(invalid=type(invalid).__name__), self.assertRaises(error):
                write_native_summary(self.output, invalid)
            self.assertFalse(self.output.exists())
            self.assertEqual([], list(self.output.parent.iterdir()))
