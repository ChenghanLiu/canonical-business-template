import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from semantic_compiler import CodexSemanticProvider, SemanticCompilationError, SemanticCoverageError
from test_observable_actor import fact


class SemanticRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sources = []
        atoms = []
        for index, kind in enumerate(['BACKEND_API', 'BROWSER', 'VISUAL'], 1):
            text = 'Staff can view records.' if kind != 'VISUAL' else 'Text does not overlap.'
            source = {'requirementId': 'REQ-%03d' % index, 'text': 'Demo context: ' + text, 'classification': 'REQUIRED'}
            self.sources.append(source)
            atom = fact(text, 'Staff' if kind != 'VISUAL' else None, kind=kind,
                        authorization=kind == 'BACKEND_API', persistence=kind == 'BACKEND_API')
            atom.update(obligationId='ACC-%03d' % index, sourceRequirementId=source['requirementId'], semanticKey='SEM-fact-%03d' % index)
            atoms.append(atom)
        self.original = {'schemaVersion': 1, 'requirementsHash': 'fixture', 'obligations': atoms, 'ambiguities': []}
        self.corrected = copy.deepcopy(self.original)
        for atom, source in zip(self.corrected['obligations'], self.sources):
            atom['sourceQuote'] = source['text']

    def test_bounded_coverage_recovery_preserves_modalities_and_strengths(self):
        with patch.object(CodexSemanticProvider, 'invoke', side_effect=[self.original, self.corrected]) as invoke:
            result = CodexSemanticProvider().compile(self.sources, 'fixture', self.root)
        self.assertEqual(self.corrected, result)
        self.assertEqual(2, invoke.call_count)
        self.assertTrue((self.root / 'coverage-recovery/reason.json').is_file())
        self.assertTrue(result['obligations'][0]['observation']['authorization'])
        self.assertTrue(result['obligations'][0]['observation']['persistence'])

    def test_remaining_coverage_gap_stops_without_fallback_or_third_attempt(self):
        with patch.object(CodexSemanticProvider, 'invoke', return_value=self.original) as invoke:
            with self.assertRaises(SemanticCoverageError):
                CodexSemanticProvider().compile(self.sources, 'fixture', self.root)
        self.assertEqual(2, invoke.call_count)

    def test_recovery_cannot_change_or_drop_existing_facts(self):
        for mutation in ['drop', 'weaken', 'actor', 'predicate']:
            with self.subTest(mutation=mutation):
                candidate = copy.deepcopy(self.corrected)
                if mutation == 'drop':
                    candidate['obligations'].pop()
                elif mutation == 'weaken':
                    candidate['obligations'][0]['observation']['authorization'] = False
                elif mutation == 'actor':
                    candidate['obligations'][0]['actor'] = 'Manager'
                else:
                    candidate['obligations'][0]['observation']['predicate'] = 'Unrelated successful observation.'
                with patch.object(CodexSemanticProvider, 'invoke', side_effect=[self.original, candidate]):
                    with self.assertRaises(SemanticCompilationError):
                        CodexSemanticProvider().compile(self.sources, 'fixture', self.root / mutation)

    def test_invalid_observation_is_not_reinterpreted_by_recovery(self):
        candidate = copy.deepcopy(self.original)
        candidate['obligations'][0]['observation']['kind'] = 'UNKNOWN'
        with patch.object(CodexSemanticProvider, 'invoke', return_value=candidate) as invoke:
            with self.assertRaises(SemanticCompilationError):
                CodexSemanticProvider().compile(self.sources, 'fixture', self.root)
        self.assertEqual(1, invoke.call_count)

    def test_provider_unavailable_does_not_invent_api_semantics(self):
        with patch('generation.provider.boundary.CodexCliProvider.run', return_value={'status': 'BLOCKED'}):
            with self.assertRaisesRegex(SemanticCompilationError, 'no semantics may be invented'):
                CodexSemanticProvider().compile(self.sources, 'fixture', self.root)
        self.assertFalse((self.root / 'coverage-recovery').exists())

    def test_file_boundary_preserves_both_candidate_and_correction(self):
        responses = iter([self.original, self.corrected])
        def respond(prompt, workspace, timeout):
            (workspace / 'semantic-compilation.json').write_text(json.dumps(next(responses)))
            return {'status': 'PASS'}
        with patch('generation.provider.boundary.CodexCliProvider.run', side_effect=respond):
            result = CodexSemanticProvider().compile(self.sources, 'fixture', self.root)
        self.assertEqual(self.corrected, result)
        self.assertEqual(self.original, json.loads((self.root / 'semantic-compilation/semantic-compilation.json').read_text()))
        self.assertEqual(self.corrected, json.loads((self.root / 'coverage-recovery/semantic-compilation/semantic-compilation.json').read_text()))


if __name__ == '__main__':
    unittest.main()
