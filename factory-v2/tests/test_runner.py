import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from factory.agents import DisconnectedAgent
from factory.runner import ROOT, run
from test_contracts import REQUIREMENTS, checklist, suites


class Builder:
    def build(self, source, items, requirements, evidence):
        assert (source / 'backend/pom.xml').is_file()
        assert requirements == REQUIREMENTS
        assert items == checklist()


class Engineering:
    def __init__(self):
        self.builds = 0

    def dependencies(self, source, output):
        pass

    def build(self, source, output):
        self.builds += 1
        return {'backend': True, 'frontend': True}


class Runtime:
    def __init__(self, source, output):
        self.starts = self.stops = self.resets = self.rebuilds = 0
        self.urls = {'backend': 'fixture', 'frontend': 'fixture'}

    def start(self):
        self.starts += 1

    def reset(self):
        self.resets += 1

    def endpoints(self):
        return ['GET /fixture']

    def rebuild(self):
        self.rebuilds += 1

    def capture_logs(self, path):
        path.write_text('{"fixture": true, "stdout": "current runtime logs"}')

    def stop(self):
        self.stops += 1


class Smoke:
    def __init__(self, source):
        self.calls = []
        self.api_failures = 0

    def discover(self, output):
        return suites()

    def complete(self, *args):
        # Orchestration double. Real completeness is tested with HTTP fixtures separately.
        return {'ok': True, 'controlledFixture': True}

    def run(self, layer, expected, urls, output):
        self.calls.append((layer, [t['title'] for t in expected], output))
        failing = layer == 'api' and self.api_failures > 0
        if failing:
            self.api_failures -= 1
        return {'ok': not failing, 'failedTitles': [expected[0]['title']] if failing else [],
                'tests': [{**test, 'status': 'FAIL' if failing and test == expected[0] else 'PASS',
                           'executed': True} for test in expected]}


class Fixer:
    def __init__(self):
        self.calls = 0

    def fix(self, source, items, requirements, failures, evidence):
        self.calls += 1
        assert (evidence / 'failures.json').is_file()
        assert requirements == REQUIREMENTS
        assert items == checklist()


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.preflight = patch('factory.runner.preflight')
        self.preflight.start()
        self.addCleanup(self.preflight.stop)
        (ROOT / 'validation').mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.requirements = self.folder / 'input.md'
        self.requirements.write_text(REQUIREMENTS)
        self.runtime = Runtime(None, None)
        self.smoke = Smoke(None)
        self.engineering = Engineering()

    def execute(self, **kwargs):
        return run(self.requirements, self.folder / 'run', kwargs.pop('builder', Builder()),
                   engineering=self.engineering, runtime_factory=lambda *a: self.runtime,
                   smoke_factory=lambda *a: self.smoke, **kwargs)

    def test_pass_one_lifecycle_full_final_smoke_and_timing(self):
        result = self.execute()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual((self.runtime.starts, self.runtime.stops, self.runtime.resets), (1, 1, 2))
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser', 'api', 'browser'])
        self.assertEqual(result['provider'], [])
        self.assertEqual(set(result['timing']), {key + 'Seconds' for key in
                         ('checklist', 'builder', 'build', 'runtimeStartup', 'apiSmoke', 'browserSmoke', 'repair', 'finalSmoke', 'total')})
        self.assertEqual(json.loads((self.folder / 'run/result.json').read_text())['status'], 'PASS')
        self.assertEqual(json.loads((self.folder / 'run/checklist.json').read_text()), checklist())
        self.assertFalse((self.folder / 'run/plan.json').exists())
        self.assertFalse((self.folder / 'run/planner').exists())
        schema = json.loads((ROOT / 'schemas/result.schema.json').read_text())
        self.assertEqual(set(schema['properties']['timing']['required']), set(result['timing']))

    def test_targeted_repair_real_rebuild_then_full_final_smoke(self):
        self.smoke.api_failures = 1
        fixer = Fixer()
        result = self.execute(fixer=fixer)
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual((fixer.calls, result['repairRounds'], self.runtime.starts, self.runtime.rebuilds), (1, 1, 1, 1))
        self.assertEqual(len(self.smoke.calls[2][1]), 1)
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser', 'api', 'api', 'browser', 'api', 'browser'])
        self.assertEqual(self.engineering.builds, 2)

    def test_repair_budget_exhaustion(self):
        self.smoke.api_failures = 9
        fixer = Fixer()
        result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], result['repairRounds'], fixer.calls), ('FAIL', 2, 2))
        self.assertTrue(result['browserSmoke']['ok'])
        self.assertEqual((self.runtime.starts, self.runtime.stops), (1, 1))

    def test_invalid_budget_and_fresh_output_required(self):
        with self.assertRaises(ValueError):
            self.execute(repair_limit=3)
        self.execute()
        with self.assertRaises(FileExistsError):
            self.execute()

    def test_no_fixer_failure_still_cleans_up(self):
        self.smoke.api_failures = 1
        result = self.execute()
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(self.runtime.stops, 1)
        self.assertEqual(len(self.smoke.calls), 2)

    def test_disconnected_provider_fails_visibly_without_runtime(self):
        result = self.execute(builder=DisconnectedAgent())
        self.assertIn('No provider was invoked', result['error'])
        self.assertEqual((result['status'], self.runtime.starts, result['provider']), ('FAIL', 0, []))

    def test_start_and_test_tooling_failure_cleanup(self):
        def fail():
            self.runtime.starts += 1
            raise RuntimeError('readiness unavailable')
        self.runtime.start = fail
        result = self.execute()
        self.assertIn('readiness unavailable', result['error'])
        self.assertEqual(self.runtime.stops, 1)

    def test_missing_execution_is_not_sent_to_fixer(self):
        def fail(*a):
            raise RuntimeError('test runner missing JSON')
        self.smoke.run = fail
        fixer = Fixer()
        result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], fixer.calls, self.runtime.stops), ('FAIL', 0, 1))

    def test_final_full_smoke_failure_prevents_pass(self):
        original = self.smoke.run
        def fail_final(layer, expected, urls, output):
            if 'final-smoke' in str(output):
                self.smoke.api_failures = 1
            return original(layer, expected, urls, output)
        self.smoke.run = fail_final
        self.assertEqual(self.execute()['status'], 'FAIL')

    def test_repair_cannot_delete_a_failed_test_even_if_coverage_remains(self):
        self.smoke.api_failures = 1
        fixer = Fixer()
        def discover(output):
            value = suites()
            if fixer.calls:
                value['api'][0]['title'] += ' replacement'
            return value
        self.smoke.discover = discover
        result = self.execute(fixer=fixer)
        self.assertEqual(result['status'], 'FAIL')
        self.assertIn('removed/renamed', result['error'])
        self.assertEqual(self.runtime.rebuilds, 0)
        self.assertEqual(self.runtime.stops, 1)

    def test_new_tests_after_repair_are_in_final_full_smoke(self):
        self.smoke.api_failures = 1
        fixer = Fixer()
        added = '@REQ-003 additional regression'
        def discover(output):
            value = suites()
            if fixer.calls:
                value['api'].append({'title': added})
            return value
        self.smoke.discover = discover
        result = self.execute(fixer=fixer)
        self.assertEqual(result['status'], 'PASS')
        self.assertNotIn(added, self.smoke.calls[2][1])
        self.assertTrue(any(added in titles and 'remaining' in path.parts for _, titles, path in self.smoke.calls))
        self.assertTrue(any(added in titles and 'final-smoke' in path.parts for _, titles, path in self.smoke.calls))

    def test_suite_or_required_coverage_cannot_disappear_after_repair(self):
        self.smoke.api_failures = 1
        fixer = Fixer()
        def discover(output):
            value = suites()
            if fixer.calls:
                value['browser'] = []
            return value
        self.smoke.discover = discover
        result = self.execute(fixer=fixer)
        self.assertEqual(result['status'], 'FAIL')
        self.assertIn('Both API and browser', result['error'])

    def test_unsupported_input_fails_before_builder_or_copy(self):
        from unittest.mock import Mock
        self.requirements.write_text('Unstructured prose')
        builder = Mock(spec=Builder)
        result = self.execute(builder=builder)
        builder.build.assert_not_called()
        self.assertIn('numbered items', result['error'])
        self.assertFalse((self.folder / 'run/source').exists())

    def test_builder_cannot_drop_expected_ids_by_mutating_its_checklist_copy(self):
        class MutatingBuilder:
            def build(self, source, items, requirements, evidence):
                items.clear()
        self.smoke.discover = lambda output: {'api': [{'title': '@REQ-001 partial'}],
                                             'browser': [{'title': '@REQ-001 partial UI'}]}
        result = self.execute(builder=MutatingBuilder())
        self.assertIn('Missing requirement coverage', result['error'])
        self.assertEqual((self.runtime.starts, self.engineering.builds), (0, 0))
        self.assertEqual(json.loads((self.folder / 'run/checklist.json').read_text()), checklist())


if __name__ == '__main__':
    unittest.main()
