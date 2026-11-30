"""Command text receipts must never inherit TimeoutExpired's raw bytes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from generation.provider import boundary
from generation import demo_assets
from generation.tests.demo_asset_fixture import png_bytes, write_manifest


class CommandReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        frontend = self.root / 'frontend'
        (frontend / 'node_modules').mkdir(parents=True)
        (frontend / 'package.json').write_text(json.dumps({'scripts': {'build': 'vite'}}))

    def timeout_frontend(self, stdout=b'VITE ready\n', stderr=b''):
        with patch.object(boundary.subprocess, 'run', side_effect=subprocess.TimeoutExpired(
                ['npm', 'run', 'build'], 300, output=stdout, stderr=stderr)):
            return boundary.verify_frontend_build(self.root)

    def test_exact_nested_frontend_timeout_receipt_serializes(self):
        result = {'frontendBuild': self.timeout_frontend()}
        self.assertEqual('TIMEOUT', result['frontendBuild']['status'])
        self.assertEqual('VITE ready\n', result['frontendBuild']['commands'][0]['result']['stdout'])
        self.assertEqual(result, json.loads(json.dumps(result, ensure_ascii=False)))

    def test_utf8_text_preserves_characters_and_stderr(self):
        text = '\u5145\u7535\u7ad9 ready\n'
        result = self.timeout_frontend(text.encode('utf-8'), text.encode('utf-8'))
        command = result['commands'][0]['result']
        self.assertEqual(text, command['stdout'])
        self.assertEqual(text, command['stderr'])
        self.assertIsNone(command['exitCode'])

    def test_empty_and_already_text_timeout_output(self):
        for value in (None, b'', '', 'partial output'):
            with self.subTest(value=value):
                result = self.timeout_frontend(value, value)['commands'][0]['result']
                self.assertEqual(value if isinstance(value, str) else '', result['stdout'])
                json.dumps(result)

    def test_invalid_or_truncated_utf8_fails_closed_with_binary_identity(self):
        for value in (b'\xff\x00', b'\xe4\xb8', png_bytes()):
            with self.subTest(value=value[:8]):
                with self.assertRaises(boundary.BoundaryError) as caught:
                    self.timeout_frontend(value)
                self.assertIn(hashlib.sha256(value).hexdigest(), str(caught.exception))
                self.assertIn('byteLength=' + str(len(value)), str(caught.exception))

    def test_unsupported_command_output_type_fails_closed(self):
        with self.assertRaises(boundary.BoundaryError):
            self.timeout_frontend(bytearray(b'not a text contract'))

    def test_arbitrary_binary_outside_command_text_remains_unserializable(self):
        with self.assertRaises(TypeError):
            json.dumps({'binary': png_bytes()})

    def test_real_subprocess_timeout_text_is_json_safe(self):
        result = boundary.run_command([sys.executable, '-c',
            "import sys,time; print('ready',flush=True); print('waiting',file=sys.stderr,flush=True); time.sleep(10)"],
            self.root, 0.5)
        self.assertEqual('TIMEOUT', result['status'])
        self.assertEqual('ready\n', result['stdout'])
        self.assertEqual('waiting\n', result['stderr'])
        json.dumps(result)

    def test_success_and_nonzero_exit_remain_text(self):
        for code in (0, 7):
            result = boundary.run_command([sys.executable, '-c',
                "import sys; print('ready'); sys.exit(%s)" % code], self.root)
            self.assertEqual('PASS' if code == 0 else 'FAIL', result['status'])
            self.assertEqual(code, result['exitCode'])
            self.assertEqual('ready\n', result['stdout'])
            json.dumps(result)

    def test_generation_receipt_without_assets_is_json_safe(self):
        receipt = dict(frontendBuild=self.timeout_frontend(), demoAssets=demo_assets.check_assets(self.root))
        self.assertEqual('NOT_PRESENT', receipt['demoAssets']['status'])
        self.assertEqual(receipt, json.loads(json.dumps(receipt)))

    def test_generation_receipt_with_binary_assets_keeps_only_metadata(self):
        write_manifest(self.root)
        with patch.object(demo_assets, 'download', return_value=(png_bytes(), 'image/png')):
            assets = demo_assets.check_assets(self.root, acquire=True)
        before = boundary.tree_hash(self.root)
        receipt = dict(frontendBuild=self.timeout_frontend(), demoAssets=assets)
        self.assertEqual('PASS', assets['status'])
        self.assertEqual(receipt, json.loads(json.dumps(receipt)))
        item = assets['assets'][0]
        self.assertEqual(png_bytes(), (self.root / item['localPath']).read_bytes())
        self.assertEqual(hashlib.sha256(png_bytes()).hexdigest(), item['contentHash'])
        self.assertEqual(before, boundary.tree_hash(self.root))
