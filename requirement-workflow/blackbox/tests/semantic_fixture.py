"""Explicit expected test semantics, not model transcripts or a production parser."""

import copy
import json
from pathlib import Path
from unittest.mock import patch


class RecordedSemanticProvider:
    def __init__(self, records=None):
        self.records = records if records is not None else json.loads((Path(__file__).parent / 'fixtures/legacy-semantic-expectations.json').read_text())

    def compile(self, sources, requirements_hash, output_dir=None):
        result = {'schemaVersion': 1, 'requirementsHash': requirements_hash, 'obligations': [], 'ambiguities': []}
        for source in sources:
            record = copy.deepcopy(self.records[source['text']])
            for collection, field, prefix in [('obligations', 'obligationId', 'ACC'), ('ambiguities', 'ambiguityId', 'AMB')]:
                for item in record[collection]:
                    item[field] = '%s-%03d' % (prefix, len(result[collection]) + 1)
                    item['sourceRequirementId'] = source['requirementId']
                    if collection == 'obligations':
                        item['factKind'] = 'BUSINESS_OBSERVABLE'
                        item['semanticKey'] = 'SEM-%s-%03d' % (source['requirementId'], len(result[collection]) + 1)
                    result[collection].append(item)
        return result


class RecordedResolutionProvider:
    """Test-only deterministic stand-in for the live semantic resolver."""
    def __init__(self, resolutions=None):
        self.resolutions = resolutions or []

    def resolve(self, sources, raw_requirements_hash, output_dir=None):
        return {'schemaVersion': 1, 'rawRequirementsHash': raw_requirements_hash,
                'resolutions': copy.deepcopy(self.resolutions)}


def use_recorded_semantics(test):
    provider_patch = patch('semantic_compiler.CodexSemanticProvider', return_value=RecordedSemanticProvider())
    resolution_patch = patch('requirement_resolution.CodexResolutionProvider', return_value=RecordedResolutionProvider())
    provider_patch.start()
    resolution_patch.start()
    test.addCleanup(provider_patch.stop)
    test.addCleanup(resolution_patch.stop)
