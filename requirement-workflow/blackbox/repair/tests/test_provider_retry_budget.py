"""Native transport retries cannot consume logical customer repair rounds."""
import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import test_bounded_repair as fixture
from test_bounded_repair import (MockProvider, SequenceRevalidator,
                                customer_finding, pass_revalidation, repair)


class ProviderRetryBudgetTests(unittest.TestCase):
    setUp = fixture.BoundedRepairTests.setUp
    tearDown = fixture.BoundedRepairTests.tearDown
    run_repair = fixture.BoundedRepairTests.run_repair

    def test_timeout_then_success_is_one_round_and_one_revalidation(self):
        provider = repair.CodexRepairProvider(self.root)
        validator = SequenceRevalidator([pass_revalidation()])
        author = MockProvider([{'writes': {'app.py': 'buggy = False\n'}}])
        calls = []

        def execute(command, **kwargs):
            calls.append((command, kwargs['input']))
            self.assertEqual('buggy = True\n', (self.customer / 'app.py').read_text())
            result_path = self.customer / '.blackbox-repair-control/round-1-repair-result.json'
            if len(calls) == 1:
                (self.customer / 'app.py').write_text('partial = True\n')
                result_path.write_text('{"incomplete":true}')
                raise subprocess.TimeoutExpired(command, 5, output=b'partial stream')
            self.assertFalse(result_path.exists())
            author.repair('fixture-prompt', self.customer.resolve(), result_path, 5)
            return subprocess.CompletedProcess(command, 0, '', '')

        with patch.object(subprocess, 'run', side_effect=execute):
            result = self.run_repair([customer_finding()], provider, validator)
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(calls[0], calls[1])
        self.assertEqual(1, result['roundsExecuted'])
        self.assertEqual(1, validator.calls)
        self.assertEqual(1, repair.reserve_round(self.customer.resolve(), 2))
        receipts = sorted(self.root.glob('provider-attempts-*/attempt-*.json'))
        self.assertEqual(2, len(receipts))
        self.assertEqual(['TIMEOUT', 'PASS'], [json.loads(p.read_text())['status'] for p in receipts])

    def test_exhausted_transport_restores_source_and_refunds_reserved_round(self):
        before = repair.tree_hash(self.customer)
        validator = SequenceRevalidator([pass_revalidation()])

        def timeout(command, **kwargs):
            (self.customer / 'app.py').write_text('partial = True\n')
            raise subprocess.TimeoutExpired(command, 5)

        with patch.object(subprocess, 'run', side_effect=timeout) as execute, self.assertRaises(repair.RepairError) as caught:
            self.run_repair([customer_finding()], repair.CodexRepairProvider(self.root), validator)
        self.assertEqual(2, execute.call_count)
        self.assertEqual('PROVIDER', caught.exception.failureOwner)
        self.assertEqual(0, validator.calls)
        self.assertEqual(0, repair.reserve_round(self.customer.resolve(), 2))
        self.assertEqual(before, repair.tree_hash(self.customer))
        receipt = json.loads(next(self.root.glob('provider-attempts-*/provider-availability-result.json')).read_text())
        self.assertTrue(receipt['humanInterventionRequired'])
        self.assertTrue(receipt['retryExhausted'])
        self.assertEqual('PROVIDER', receipt['failureOwner'])


if __name__ == '__main__':
    unittest.main()
