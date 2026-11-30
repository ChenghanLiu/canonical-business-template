import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from generation.provider import availability, boundary


class ProviderAvailabilityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.workspace = self.root / 'customer'
        self.workspace.mkdir()
        self.prompt = self.root / 'prompt.md'
        self.prompt.write_text('Frozen prompt and semantic contract.')
        self.source = self.workspace / 'source.txt'
        self.source.write_text('entry source')

    def run_provider(self):
        return availability.run(['fixture-provider'], self.prompt, self.workspace, 30)

    def test_initial_success_has_one_separate_receipt(self):
        with patch.object(availability.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, 'valid', '')) as run:
            result = self.run_provider()
        self.assertEqual(('PASS', 1, 1), (result['status'], result['attemptsExecuted'], run.call_count))
        self.assertTrue(Path(result['attempts'][0]['evidenceRef']).is_file())
        self.assertFalse(result['humanInterventionRequired'])

    def test_retry_restores_input_and_preserves_partial_artifact(self):
        calls = []
        def invoke(command, **kwargs):
            calls.append((command, kwargs))
            self.assertEqual('entry source', self.source.read_text())
            self.assertFalse((self.workspace / 'generation-result.json').exists())
            if len(calls) == 1:
                self.source.write_text('incomplete edit')
                (self.workspace / 'generation-result.json').write_text('{incomplete')
                raise subprocess.TimeoutExpired(command, 30, output=b'partial\xff', stderr=b'stream disconnected')
            self.source.write_text('complete edit')
            return subprocess.CompletedProcess(command, 0, 'complete response', '')
        with patch.object(availability.subprocess, 'run', side_effect=invoke):
            result = self.run_provider()
        self.assertEqual('PASS', result['status'])
        self.assertEqual(calls[0], calls[1])
        self.assertEqual(2, result['attemptsExecuted'])
        first = result['attempts'][0]
        self.assertEqual('{incomplete', (Path(first['failedSourceRef']) / 'generation-result.json').read_text())
        self.assertEqual('partial\ufffd', first['stdout'])
        self.assertEqual('complete edit', self.source.read_text())
        self.assertEqual(2, len({row['evidenceRef'] for row in result['attempts']}))

    def test_two_timeouts_fail_closed_without_partial_result(self):
        with patch.object(availability.subprocess, 'run', side_effect=subprocess.TimeoutExpired([], 30)) as run:
            result = self.run_provider()
        self.assertEqual(2, run.call_count)
        self.assertEqual('TIMEOUT', result['status'])
        self.assertTrue(result['retryExhausted'])
        self.assertTrue(result['humanInterventionRequired'])
        self.assertTrue(result['workspaceRestored'])
        self.assertEqual('PROVIDER', result['failureOwner'])

    def test_stream_disconnect_retries_once(self):
        with patch.object(availability.subprocess, 'run', side_effect=[
                subprocess.CompletedProcess([], 1, '', 'ERROR: stream disconnected before completion'),
                subprocess.CompletedProcess([], 0, 'done', '')]) as run:
            self.assertEqual('PASS', self.run_provider()['status'])
        self.assertEqual(2, run.call_count)

    def test_connection_error_and_missing_executable_have_distinct_policies(self):
        import errno
        for error, count in [(ConnectionResetError(errno.ECONNRESET, 'reset'), 2),
                             (FileNotFoundError(errno.ENOENT, 'missing CLI'), 1)]:
            with self.subTest(error=error), patch.object(availability.subprocess, 'run', side_effect=error) as run:
                result = self.run_provider()
            self.assertEqual(count, run.call_count)
            self.assertEqual('ENVIRONMENT', result['failureOwner'])
            self.assertTrue(result['humanInterventionRequired'])

    def test_successful_process_with_invalid_semantics_is_never_retried(self):
        for response in ('invalid JSON', '{"invalid":"schema"}'):
            with self.subTest(response=response), patch.object(availability.subprocess, 'run',
                    return_value=subprocess.CompletedProcess([], 0, response, 'stream disconnected quoted in log')) as run:
                result = self.run_provider()
                with self.assertRaises(boundary.StructuredOutputMaterializationError):
                    boundary.materialize_structured_stdout(result, self.workspace / 'canonical.json',
                        lambda value: self.assertIn('required', value))
            self.assertEqual(1, run.call_count)

    def test_semantic_error_and_unsupported_model_do_not_retry(self):
        for message in ('Semantic validation failed: invalid schema', 'Model is not supported for this account'):
            with patch.object(availability.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1, '', message)) as run:
                self.assertEqual('FAIL', self.run_provider()['status'])
            self.assertEqual(1, run.call_count)

    def test_prompt_mutation_and_symlink_escape_prevent_retry(self):
        def mutate(*args, **kwargs):
            self.prompt.write_text('changed prompt')
            raise subprocess.TimeoutExpired([], 30)
        with patch.object(availability.subprocess, 'run', side_effect=mutate) as run:
            with self.assertRaises(boundary.BoundaryError):
                self.run_provider()
        self.assertEqual(1, run.call_count)
        def escape(*args, **kwargs):
            (self.workspace / 'escape').symlink_to(self.root)
            raise subprocess.TimeoutExpired([], 30)
        with patch.object(availability.subprocess, 'run', side_effect=escape) as run:
            with self.assertRaises(boundary.BoundaryError):
                self.run_provider()
        self.assertEqual(1, run.call_count)

    def test_interruption_is_not_retried(self):
        with patch.object(availability.subprocess, 'run', side_effect=KeyboardInterrupt) as run:
            self.assertEqual('INTERRUPTED', self.run_provider()['status'])
        self.assertEqual(1, run.call_count)


if __name__ == '__main__':
    unittest.main()
