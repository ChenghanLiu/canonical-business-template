import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_portable_delivery as fixture
from test_portable_delivery import accepted_results, passing_verifier, delivery
from resume_provenance import CompletionJournal
from artifact_contract import ContractError


class ProcessDeath(BaseException):
    pass


class PersistedDeliveryResumeTests(unittest.TestCase):
    setUp = fixture.PortableDeliveryTests.setUp
    tearDown = fixture.PortableDeliveryTests.tearDown
    run_delivery = fixture.PortableDeliveryTests.run_delivery

    def interrupted(self):
        def crash(*args):
            raise ProcessDeath()
        with self.assertRaises(ProcessDeath):
            self.run_delivery(verifier=crash)
        return self.base / 'output'

    def test_fixture_d_archive_without_restore_is_incomplete_then_resumes(self):
        old = self.interrupted()
        journal = CompletionJournal(old / 'checkpoints', 'fixture')
        source = delivery.functional_source_hash(self.customer)
        dependencies, contracts = delivery.delivery_provenance(source, accepted_results(), {})
        self.assertEqual('REUSABLE', journal.inspect('archive', dependencies, contracts)['classification'])
        self.assertEqual('INCOMPLETE', journal.inspect('restore', {}, contracts)['classification'])
        archive = next(old.glob('*.zip'))
        digest = delivery.sha256_file(archive)
        result = delivery.resume_portable_delivery(old, self.base / 'resumed', self.base / 'fresh-restores',
            'fixture', source, accepted_results(), {}, passing_verifier)
        self.assertEqual('VERIFIED', result['deliveryVerdict'])
        self.assertEqual('PASS', result['status'])
        self.assertEqual(digest, result['archiveHash'])
        self.assertEqual(source, result['restoredSourceHash'])
        self.assertEqual(digest, delivery.sha256_file(archive))
        self.assertFalse((old / 'checkpoints/restore/commit.json').exists())

    def test_archive_tampering_rejected_before_restore(self):
        old = self.interrupted()
        next(old.glob('*.zip')).write_bytes(b'changed')
        with self.assertRaises(ContractError):
            delivery.resume_portable_delivery(old, self.base / 'resumed', self.base / 'fresh-restores',
                'fixture', delivery.functional_source_hash(self.customer), accepted_results(), {}, passing_verifier)

    def test_changed_acceptance_does_not_authorize_archive_reuse(self):
        old = self.interrupted()
        changed = accepted_results()
        changed['stage3']['status'] = 'BLOCKED'
        with self.assertRaises(ContractError):
            delivery.resume_portable_delivery(old, self.base / 'resumed', self.base / 'fresh-restores',
                'fixture', delivery.functional_source_hash(self.customer), changed, {}, passing_verifier)

    def test_restore_verifier_cannot_rewrite_source_and_claim_verified(self):
        def mutating_verifier(restored, run_id, runtime):
            (restored / 'backend/app.py').write_text('changed after extraction')
            return passing_verifier(restored, run_id, runtime)
        result = self.run_delivery(verifier=mutating_verifier)
        self.assertEqual('FAIL', result['status'])
        self.assertEqual('BOUNDARY', result['failureOwner'])
        self.assertNotEqual('VERIFIED', result['deliveryVerdict'])
        self.assertNotEqual(result['acceptedSourceHash'], result['restoredSourceHash'])
