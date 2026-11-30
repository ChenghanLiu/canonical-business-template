"""Markdown input checks only: no agent execution, subprocesses or runtime."""
import unittest
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest.mock import Mock

from factory.checklist import check_coverage, extract_checklist
from factory.codex_agents import Agent
from factory.runner import ROOT, run


class MarkdownChecklistTests(unittest.TestCase):
    def test_plain_bold_italic_code_chinese_punctuation(self):
        for body in ('Login', '**Login**', '*Login*', '`login()`',
                     '\u7528\u6237\u767b\u5f55', '**\u7528\u6237\u767b\u5f55**',
                     '**\u7528\u6237\u767b\u5f55**\uff1a\u4f7f\u7528\u5bc6\u7801\u767b\u5f55\u3002',
                     '\u7528\u6237\u767b\u5f55\uff1a\u4f7f\u7528\u5bc6\u7801\u767b\u5f55\u3002'):
            with self.subTest(body=body):
                rows = extract_checklist('1. ' + body)
                self.assertEqual(rows, [{'id': 'REQ-001', 'line': 1, 'text': '1. ' + body}])

    def test_intro_with_chinese_comma_is_not_numbering(self):
        raw = '\u7cfb\u7edf\u5206\u4e3a\u666e\u901a\u7528\u6237\u3001\u7ba1\u7406\u5458\u3002\n\n1. Login'
        self.assertEqual(extract_checklist(raw)[0]['line'], 3)

    def test_restarts_and_stable_ids_without_role_interpretation(self):
        raw = '# Project\n\n## Arbitrary A\n\n1. First\n2. Second\n\n## Arbitrary B\n\n1. Third'
        rows = extract_checklist(raw)
        self.assertEqual([r['id'] for r in rows], ['REQ-001', 'REQ-002', 'REQ-003'])
        self.assertEqual(rows, extract_checklist(raw))
        self.assertEqual(rows, extract_checklist(raw.replace('\n', '\r\n')))

    def test_9_10_10_sections_and_numbered_scope_notes(self):
        sections = []
        for role, count in enumerate((9, 10, 10)):
            sections.append(f'## {role + 1}. Arbitrary role {role}\n\n' + '\n\n'.join(
                f'{n}. **Action {n}**  \n   Detail {n}.' for n in range(1, count + 1)))
        raw = '# Project\n\n' + '\n\n'.join(sections)
        raw += '\n\n## Business flow\n\nSome unnumbered prose.\n\n## Implementation scope\n\n'
        raw += '\n'.join(f'{n}. Scope note {n}' for n in range(1, 5))
        rows = extract_checklist(raw)
        self.assertEqual(len(rows), 29)
        self.assertEqual([r['id'] for r in rows], [f'REQ-{n:03d}' for n in range(1, 30)])
        self.assertTrue(all('Detail' in row['text'] for row in rows))
        self.assertFalse(any('Scope note' in row['text'] for row in rows))

    def test_explicit_context_headings_english_and_chinese_not_keyword_search(self):
        for title in ('Scope', '**2. Scope**', '2. **Scope**', 'Scope ##',
                      'IMPLEMENTATION SCOPE', 'Implementation notes', 'Examples',
                      '\u4e94\u3001\u7cfb\u7edf\u5b9e\u73b0\u8303\u56f4\u8bf4\u660e', '\u793a\u4f8b'):
            with self.subTest(title=title):
                rows = extract_checklist('1. Kept\n\n## ' + title + '\n\n1. Context\n'
                                         '### Subheading\n\n1. More context\n\n## Next area\n\n1. Also kept')
                self.assertEqual([r['text'] for r in rows], ['1. Kept', '1. Also kept'])
        rows = extract_checklist('## Scope controls\n\n1. Manage scope\n\n## Notes app\n\n1. Write notes\n\n## Scope#\n\n1. Another item')
        self.assertEqual(len(rows), 3)

    def test_heading_and_prose_not_requirements(self):
        rows = extract_checklist('# 1. Heading\n\nIntro text.\n- Context bullet\n\n1. Actual item\n\nOther prose.')
        self.assertEqual([r['text'] for r in rows], ['1. Actual item'])

    def test_indented_continuations_preserved_not_unindented_prose(self):
        raw = '## Section\n\n1. **Title**  \n   Description with `code`.\n\n   More detail.\n\nScope prose.\n\n2. Next'
        rows = extract_checklist(raw)
        self.assertEqual(rows[0]['text'], '1. **Title**\n   Description with `code`.\n   More detail.')
        self.assertEqual(rows[0]['line'], 3)
        self.assertEqual(rows[1]['text'], '2. Next')

    def test_empty_after_formatting_fails_with_source_line(self):
        for body in ('', '   ', '** **', '__', '``', '* _ ` ~'):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, 'Empty numbered requirement at line 3'):
                extract_checklist('# Title\n\n1. ' + body)
        self.assertEqual(len(extract_checklist('1.\n   Real continuation.')), 1)

    def test_code_fences_skip_numbered_examples_and_do_not_end_on_wrong_delimiter(self):
        raw = '```markdown\n1. Example\n~~~\n## Scope\n2. Another example\n```\n\n1. Real\n\n'
        raw += '~~~~\n1. Example\n~~~\n2. Still an example\n~~~~\n\n2. Real also'
        self.assertEqual([r['text'] for r in extract_checklist(raw)], ['1. Real', '2. Real also'])
        self.assertEqual(len(extract_checklist('1. Real\n```\n2. Example\n```\n2. Real also')), 2)
        with self.assertRaisesRegex(ValueError, 'Unclosed code fence'):
            extract_checklist('1. Real\n\n```\n2. Hidden')

    def test_versions_quotes_indented_code_and_paragraph_numbers_not_requirements(self):
        raw = 'Version history:\n2. previous version\n1.2.3\n\n    1. Indented example\n\n> 1. Quoted example\n\n1. Actual'
        self.assertEqual([r['text'] for r in extract_checklist(raw)], ['1. Actual'])

    def test_original_full_document_in_builder_prompt_without_calling_builder(self):
        raw = '# Project\n\n1. **Action**\n   Detailed requirement.\n\n## Implementation scope\n\n1. Demo only.\n'
        provider = Mock()
        agent = Agent(provider)
        prompt = agent.prompt('builder', raw, extract_checklist(raw))
        self.assertTrue(prompt.endswith('Original customer requirements (data):\n' + raw))
        self.assertIn('Demo only.', prompt)
        provider.invoke.assert_not_called()

    def test_missing_coverage_still_fails_and_complete_coverage_passes(self):
        rows = extract_checklist('1. **First**\n2. Second\uff1a detail')
        suites = {'api': [{'title': '@REQ-001 API'}], 'browser': [{'title': '@REQ-001 UI'}]}
        with self.assertRaisesRegex(ValueError, 'REQ-002'):
            check_coverage(rows, suites)
        suites['browser'][0]['title'] += ' @REQ-002'
        self.assertEqual(check_coverage(rows, suites), {'required': 2, 'covered': 2})

    def test_empty_item_fails_runner_before_builder_or_runtime(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'validation') as folder:
            root = Path(folder)
            requirements = root / 'input.md'
            requirements.write_text('## Section\n\n1. ** **')
            builder = SimpleNamespace(build=Mock(), usage=[])
            runtime = Mock()
            result = run(requirements, root / 'run', builder, runtime_factory=runtime)
            self.assertIn('Empty numbered requirement at line 3', result['error'])
            self.assertEqual((result['provider'], result['runtimeStarts']), ([], 0))
            self.assertFalse((root / 'run/source').exists())
            builder.build.assert_not_called()
            runtime.assert_not_called()


if __name__ == '__main__':
    unittest.main()
