import ast
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from factory.checklist import check_coverage, extract_checklist
from factory.runner import ROOT, copy_starter
from factory.smoke import summarize


REQUIREMENTS = '# Synthetic identity fixture\nUser\n1. Sign in.\n2. Read account.\nAdmin\n1. List users.\n'


def checklist():
    return extract_checklist(REQUIREMENTS)


def suites():
    return {
        'api': [{'title': '@REQ-001 @REQ-002 identity'}, {'title': '@REQ-003 users'}],
        'browser': [{'title': '@REQ-002 account UI'}, {'title': '@REQ-003 users UI'}],
    }


class ContractTests(unittest.TestCase):
    def setUp(self):
        (ROOT / 'validation').mkdir(exist_ok=True)

    def test_numbered_requirements_stable_ids_restarted_numbers_and_verbatim_lines(self):
        expected = [{'id': 'REQ-001', 'line': 3, 'text': '1. Sign in.'},
                    {'id': 'REQ-002', 'line': 4, 'text': '2. Read account.'},
                    {'id': 'REQ-003', 'line': 6, 'text': '1. List users.'}]
        self.assertEqual(checklist(), expected)
        self.assertEqual(checklist(), extract_checklist(REQUIREMENTS.replace('\n', '\r\n')))

    def test_all_numbered_items_including_nested_and_duplicate_text_get_ids(self):
        raw = '\u666e\u901a\u7528\u6237\n1\u3001\u767b\u5f55\n  1) Details\n\u7ba1\u7406\u5458\n1. Login\n1. Login'
        rows = extract_checklist(raw)
        self.assertEqual([r['id'] for r in rows], ['REQ-001', 'REQ-002', 'REQ-003', 'REQ-004'])
        self.assertEqual([r['line'] for r in rows], [2, 3, 5, 6])
        self.assertTrue(all(set(r) == {'id', 'line', 'text'} for r in rows))

    def test_unsupported_empty_or_malformed_numbering_fails_clearly(self):
        for raw in ('', 'Only prose', '- Bullet only', '1. ', '1. Good\n2.Empty',
                    '```\n1. Example\n```', '1. Good\n(2) Another',
                    '1. Good\n\uff08\uff12\uff09 Another', '1. Good\n\u4e8c\u3001 Another'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                extract_checklist(raw)

    def test_complete_coverage(self):
        self.assertEqual(check_coverage(checklist(), suites()), {'required': 3, 'covered': 3})

    def test_missing_unknown_and_duplicate_coverage_rejected(self):
        for values in (
            {'api': suites()['api'][1:], 'browser': suites()['browser']},
            {'api': [{'title': '@REQ-UNKNOWN unknown'}], 'browser': suites()['browser']},
            {'api': suites()['api'], 'browser': suites()['api']},
        ):
            with self.assertRaises(ValueError):
                check_coverage(checklist(), values)

    def test_every_item_required_even_if_prose_says_optional(self):
        rows = extract_checklist('1. Sign in\n2. Account\n3. Users\n4. Optional detail')
        with self.assertRaisesRegex(ValueError, 'REQ-004'):
            check_coverage(rows, suites())

    def test_api_and_browser_suites_still_mandatory(self):
        for layer in ('api', 'browser'):
            tests = suites()
            tests[layer] = []
            with self.assertRaisesRegex(ValueError, 'Both API and browser'):
                check_coverage(checklist(), tests)

    def test_no_planner_or_relational_plan_machinery(self):
        for name in ('factory/plan.py', 'prompts/planner.md', 'schemas/plan.schema.json'):
            self.assertFalse((ROOT / name).exists())
        for path in (ROOT / 'factory').glob('*.py'):
            text = path.read_text()
            for token in ('CodexPlanner', 'validate_plan', 'required_ids', '@module-',
                          'userVisible', 'normalize_plan', 'semantic_retry', 'capability_graph'):
                self.assertNotIn(token, text, str(path))
        runner = ast.parse((ROOT / 'factory/runner.py').read_text())
        run = next(n for n in runner.body if isinstance(n, ast.FunctionDef) and n.name == 'run')
        self.assertEqual([a.arg for a in run.args.args], ['requirements_path', 'output', 'builder'])
        self.assertFalse(any(isinstance(n, ast.ClassDef) for n in ast.walk(run)))

    def test_unexecuted_missing_skipped_failed_duplicate_not_pass(self):
        expected = [{'title': '@REQ-AUTH-01 login'}]
        for status in ('skipped', 'failed', 'timedOut', 'interrupted', None):
            results = [{'status': status}] if status else []
            report = {'suites': [{'specs': [{'title': expected[0]['title'], 'tests': [{'results': results}]}]}]}
            self.assertFalse(summarize(report, expected, {'ok': True})['ok'])
        self.assertFalse(summarize({'suites': []}, expected, {'ok': True})['ok'])
        report['suites'][0]['specs'][0]['tests'][0]['results'] = [{'status': 'passed'}]
        self.assertTrue(summarize(report, expected, {'ok': True})['ok'])
        self.assertFalse(summarize(report, expected, {'ok': False})['ok'])
        report['suites'][0]['specs'] *= 2
        self.assertFalse(summarize(report, expected, {'ok': True})['ok'])

    def test_starter_copy_preserves_source_and_concrete_ui(self):
        starter = ROOT / 'starter'
        important = ['backend/pom.xml', 'backend/src/main/java/com/example/ops/model/SecuritySupport.java',
                     'frontend/package.json', 'frontend/src/styles.css', 'frontend/src/router/index.ts',
                     'frontend/src/components/ui/DataTable.vue', 'frontend/src/components/ui/DrawerForm.vue',
                     'frontend/src/stores/auth.ts', 'frontend/src/components/dashboard/DashboardChart.vue']
        before = {name: hashlib.sha256((starter / name).read_bytes()).hexdigest() for name in important}
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            target = copy_starter(Path(folder) / 'copy')
            self.assertTrue(all((target / name).is_file() for name in important))
            self.assertFalse((target / 'frontend/node_modules').exists())
            self.assertFalse((target / 'backend/target').exists())
            (target / 'frontend/src/styles.css').write_text('/* isolated copy */')
            with self.assertRaises(FileExistsError):
                copy_starter(target)
        self.assertEqual(before, {name: hashlib.sha256((starter / name).read_bytes()).hexdigest() for name in important})

    def test_no_v1_machinery_or_domain_models(self):
        forbidden = ('BindingAuthor', 'AcceptanceAdapter', 'WorkflowState', 'ArtifactGraph', 'ResumePlanner',
                     'requirement-workflow', 'blackbox.', 'binding_freeze', 'repair_authority')
        for path in (ROOT / 'factory').glob('*.py'):
            source = path.read_text()
            ast.parse(source)
            for word in forbidden:
                self.assertNotIn(word, source, str(path))
        models = (ROOT / 'starter/backend/src/main/java/com/example/ops/model/Entities.java').read_text()
        for name in ('ManagedResource', 'Reservation', 'Charger', 'Station', 'ChargingRecord', 'RepairReport', 'Announcement'):
            self.assertNotIn('class ' + name, models)
        self.assertEqual({p.stem for p in (ROOT / 'starter/frontend/src/views').glob('*.vue')},
                         {'AccountView', 'UsersView', 'LoginView'})


if __name__ == '__main__':
    unittest.main()
