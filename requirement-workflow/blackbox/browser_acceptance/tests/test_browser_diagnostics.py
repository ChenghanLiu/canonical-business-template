import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from browser_diagnostics import critical_console_errors, critical_network_errors
from browser_acceptance.browser_acceptance import critical_console_errors as browser_errors
from visual_qa.visual_qa import critical_console_errors as visual_errors


class BrowserDiagnosticTests(unittest.TestCase):
    def test_matched_permission_transport_diagnostic_has_one_cross_stage_meaning(self):
        for status in (401, 403):
            with self.subTest(status=status):
                page = {
                    'networkEvents': [{'url': 'http://local.test/session', 'status': status}],
                    'consoleEvents': [{'type': 'error', 'location': {'url': 'http://local.test/session'},
                        'text': 'Failed to load resource: the server responded with a status of %d ()' % status}],
                }
                before = copy.deepcopy(page)
                self.assertEqual([], critical_console_errors(page))
                self.assertEqual([], browser_errors(page, {}))
                self.assertEqual([], visual_errors(page))
                self.assertEqual(before, page)

    def test_unmatched_resource_and_application_errors_remain_critical(self):
        for text, url, status in [
            ('Failed to load resource: the server responded with a status of 401 ()', 'http://local.test/other', 401),
            ('Failed to load resource: the server responded with a status of 404 ()', 'http://local.test/session', 404),
            ('Failed to load resource: the server responded with a status of 500 ()', 'http://local.test/session', 500),
            ('Uncaught TypeError', 'http://local.test/session', 401),
        ]:
            with self.subTest(text=text, url=url):
                page = {'networkEvents': [{'url': 'http://local.test/session', 'status': status}],
                        'consoleEvents': [{'type': 'error', 'text': text, 'location': {'url': url}}]}
                self.assertEqual(page['consoleEvents'], critical_console_errors(page))
                self.assertEqual(page['consoleEvents'], browser_errors(page, {}))
                self.assertEqual(page['consoleEvents'], visual_errors(page))

    def test_failed_transport_is_not_a_permission_diagnostic(self):
        page = {'networkEvents': [{'url': 'http://local.test/session', 'status': 401, 'failed': True}],
                'consoleEvents': [{'type': 'error', 'location': {'url': 'http://local.test/session'},
                    'text': 'Failed to load resource: the server responded with a status of 401 ()'}]}
        self.assertEqual(page['networkEvents'], critical_network_errors(page))
        self.assertEqual(page['consoleEvents'], critical_console_errors(page))

    def test_client_responses_are_judged_as_behavior_not_javascript_exceptions(self):
        for status in (400, 404, 409, 422, 429):
            for kind in ('fetch', 'xhr', 'document'):
                with self.subTest(status=status, kind=kind):
                    page = {'networkEvents': [{'url': 'http://local.test/action', 'status': status, 'resourceType': kind}],
                            'consoleEvents': [{'type': 'error', 'location': {'url': 'http://local.test/action'},
                                'text': 'Failed to load resource: the server responded with a status of %d ()' % status}]}
                    before = copy.deepcopy(page)
                    self.assertEqual([], critical_console_errors(page))
                    self.assertEqual([], browser_errors(page, {}))
                    self.assertEqual([], visual_errors(page))
                    self.assertEqual(before, page)

    def test_broken_subresources_and_ambiguous_matches_remain_critical(self):
        for status in (400, 401, 403, 404, 429, 500):
            for kind in ('image', 'script', 'stylesheet', 'font'):
                with self.subTest(status=status, kind=kind):
                    page = {'networkEvents': [{'url': 'http://local.test/resource', 'status': status, 'resourceType': kind}],
                            'consoleEvents': [{'type': 'error', 'location': {'url': 'http://local.test/resource'},
                                'text': 'Failed to load resource: the server responded with a status of %d ()' % status}]}
                    self.assertEqual(page['consoleEvents'], critical_console_errors(page))
                    page['networkEvents'].append({'url': 'http://local.test/resource', 'status': status, 'resourceType': 'fetch'})
                    self.assertEqual(page['consoleEvents'], critical_console_errors(page))


if __name__ == '__main__':
    unittest.main()
