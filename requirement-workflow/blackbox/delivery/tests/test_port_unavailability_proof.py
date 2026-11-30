"""Deterministic invariant coverage with actual loopback listeners."""
import copy
import socket
import unittest

from port_unavailability_proof import evaluate, listening


class PortUnavailabilityProofTests(unittest.TestCase):
    def setUp(self):
        self.listener = socket.socket()
        self.addCleanup(self.listener.close)
        self.listener.bind(('127.0.0.1', 0))
        self.listener.listen(32)
        self.port = self.listener.getsockname()[1]
        other = 30001 if self.port != 30001 else 30002
        self.restore = {'status': 'PASS', 'cleanup': {'status': 'PASS'}, 'composeProject': 'restore-owner',
                        'backendReachable': True, 'frontendReachable': True,
                        'urlAuthority': 'OWNED_DOCKER_COMPOSE_PORT', 'originalRuntimeUrlsUsed': False,
                        'urls': {'backend': 'http://127.0.0.1:' + str(other), 'frontend': 'http://127.0.0.1:' + str(other + 2)}}

    def snapshot(self, ownership='UNRELATED'):
        return {'port': self.port, 'listening': listening(self.port), 'ownership': ownership,
                'occupants': [{'id': 'verified-listener', 'project': 'other-owner', 'state': 'running'}]}

    def test_proof_owned_listener_is_valid(self):
        before = self.snapshot('PROOF_OWNED')
        self.assertEqual('PASS', evaluate(before, [self.snapshot('PROOF_OWNED')], self.snapshot('PROOF_OWNED'), [self.restore])['status'])

    def test_unrelated_preexisting_listener_is_valid(self):
        before = self.snapshot()
        self.assertEqual('PASS', evaluate(before, [self.snapshot()], self.snapshot(), [self.restore])['status'])

    def test_claim_without_actual_listener_is_invalid(self):
        self.listener.close()
        before = self.snapshot()
        self.assertFalse(before['listening'])
        self.assertEqual('FAIL', evaluate(before, [before], before, [self.restore])['status'])

    def test_killed_or_modified_occupant_fails(self):
        before = self.snapshot()
        changed = copy.deepcopy(before)
        changed['occupants'][0]['state'] = 'modified'
        self.assertEqual('FAIL', evaluate(before, [before], changed, [self.restore])['status'])
        self.listener.close()
        self.assertEqual('FAIL', evaluate(before, [before], self.snapshot(), [self.restore])['status'])

    def test_occupancy_does_not_override_failed_restore(self):
        before = self.snapshot()
        failed = dict(self.restore, status='FAIL')
        self.assertEqual('FAIL', evaluate(before, [before], before, [failed])['status'])

    def test_restore_owned_occupant_or_collision_fails(self):
        before = self.snapshot()
        before['occupants'][0]['project'] = 'restore-owner'
        self.assertEqual('FAIL', evaluate(before, [before], before, [self.restore])['status'])
        before = self.snapshot()
        collision = dict(self.restore, urls=dict(self.restore['urls'], backend='http://127.0.0.1:' + str(self.port)))
        self.assertEqual('FAIL', evaluate(before, [before], before, [collision])['status'])
