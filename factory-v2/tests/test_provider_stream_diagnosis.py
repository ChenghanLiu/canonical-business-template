"""Provider-free characterization, not a new validator or recovery-policy endorsement.

Historical capture is incomplete: no production relaxation is justified by it.
The recovered synthetic case records the current conservative FAIL, not desired
future behavior. Genuine failure cases must still prevent native stage promotion.
"""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.provider import CodexProvider, events_from
from factory.finishing import snapshot
import test_screenshot_guided as screenshot_tests

COMPLETE = {'type': 'turn.completed', 'usage': {'input_tokens': 1, 'output_tokens': 1}}
FAILED = {'type': 'turn.failed', 'error': {'message': 'Unresolved execution failure'}}
RECONNECT = {'type': 'error', 'message': 'Reconnecting... 2/5 (stream disconnected before completion: connection reset)'}


class ProviderStreamDiagnosisTests(unittest.TestCase):
    def invoke(self, events, exit_code=0, stderr=''):
        stdout = '\n'.join(json.dumps(event) if isinstance(event, dict) else event for event in events) + '\n'
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary) / 'workspace'
            workspace.mkdir()
            process = Mock(returncode=exit_code)
            process.communicate.return_value = (stdout, stderr)
            receipts = []
            provider = CodexProvider(executable='/fixture/codex', max_attempts=1)
            with patch('factory.provider.resolve_executable', return_value='/fixture/codex'), \
                    patch('factory.provider.subprocess.Popen', return_value=process) as spawn:
                try:
                    provider.invoke('finisher', 'Provider-free fixture', workspace,
                                    Path(temporary) / 'evidence', receipts)
                except RuntimeError:
                    pass
            spawn.assert_called_once()
            self.assertEqual(len(receipts), 1)
            return receipts[0]

    def test_clean_success(self):
        self.assertEqual(self.invoke([COMPLETE])['status'], 'PASS')

    def test_recovered_synthetic_transport_is_still_conservatively_rejected(self):
        events = [{'type': 'thread.started', 'thread_id': 'one-thread'}, {'type': 'turn.started'}, RECONNECT,
                  {'type': 'item.completed', 'item': {'id': 'fallback', 'type': 'error',
                   'message': 'Falling back from WebSockets to HTTPS transport.'}},
                  {'type': 'item.started', 'item': {'id': 'tool', 'type': 'command_execution', 'status': 'in_progress'}},
                  {'type': 'item.completed', 'item': {'id': 'tool', 'type': 'command_execution',
                   'status': 'completed', 'exit_code': 0}}, COMPLETE]
        receipt = self.invoke(events)
        self.assertEqual(receipt['status'], 'FAIL')
        self.assertEqual(receipt['exitCode'], 0)
        self.assertIsNotNone(receipt['tokens'])

    def test_disconnection_without_completion_fails(self):
        self.assertEqual(self.invoke([RECONNECT])['status'], 'FAIL')

    def test_exit_zero_without_completion_fails(self):
        self.assertEqual(self.invoke([{'type': 'turn.started'}])['status'], 'FAIL')

    def test_failure_after_completion_fails(self):
        self.assertEqual(self.invoke([COMPLETE, FAILED])['status'], 'FAIL')

    def test_nonzero_exit_with_completion_fails(self):
        self.assertEqual(self.invoke([COMPLETE], exit_code=1)['status'], 'FAIL')

    def test_malformed_stream_without_completion_fails(self):
        self.assertEqual(self.invoke(['{"type":', 'not-json'])['status'], 'FAIL')

    def test_contradictory_failure_then_completion_fails(self):
        self.assertEqual(self.invoke([FAILED, COMPLETE])['status'], 'FAIL')

    def test_incomplete_terminal_receipt_fails(self):
        self.assertEqual(self.invoke([{'type': 'turn.started'}, '{"type":"turn.completed"'])['status'], 'FAIL')

    def test_failed_tool_preventing_completion_fails(self):
        tool = {'type': 'item.completed', 'item': {'id': 'tool', 'type': 'command_execution',
                'status': 'failed', 'exit_code': 1}}
        self.assertEqual(self.invoke([tool, FAILED])['status'], 'FAIL')

    def test_unrelated_nonfatal_stderr_diagnostic_does_not_fail_success(self):
        self.assertEqual(self.invoke([COMPLETE], stderr='WARN unrelated diagnostic; no execution failure')['status'], 'PASS')

    def test_sanitized_real_fixture_remains_failed_and_incomplete(self):
        fixture = json.loads((Path(__file__).parent / 'fixtures/provider_stream_truncated.json').read_text())
        self.assertTrue(fixture['captureTruncated'])
        receipt = self.invoke(fixture['events'], fixture['exitCode'])
        self.assertEqual(receipt['status'], 'FAIL')
        self.assertEqual(receipt['exitCode'], 0)
        self.assertIsNotNone(receipt['tokens'])
        parsed = events_from('\n'.join(json.dumps(e) if isinstance(e, dict) else e for e in fixture['events']))
        started = {e['item']['id'] for e in parsed if e['type'] == 'item.started'}
        finished = {e['item']['id'] for e in parsed if e['type'] == 'item.completed'}
        self.assertEqual(started - finished, {'item_4'})
        # This is missing capture evidence, NOT proof that the actual tool hung.

    def test_genuine_provider_failure_does_not_promote_screenshot_stage(self):
        stage = screenshot_tests.ScreenshotStageTests('test_provider_failure_has_one_call_no_visual_retry')
        stage.setUp()
        try:
            before = snapshot(stage.source)
            provider = CodexProvider(executable='/fixture/codex', max_attempts=1)
            provider.supports_images = lambda: True
            process = Mock(returncode=1)
            process.communicate.return_value = (json.dumps(FAILED) + '\n', '')
            from factory.screenshot_guided import ScreenshotGuidedUI
            with patch('factory.provider.resolve_executable', return_value='/fixture/codex'), \
                    patch('factory.provider.subprocess.Popen', return_value=process) as spawn:
                result = stage.execute(ScreenshotGuidedUI(provider))
            spawn.assert_called_once()
            self.assertEqual(result['failureClass'], 'PROVIDER_FAILURE')
            self.assertEqual(result['promotion'], 'NOT_PROMOTED')
            self.assertEqual(stage.runtime.starts, 0)
            self.assertEqual(snapshot(stage.source), before)
        finally:
            stage.doCleanups()
