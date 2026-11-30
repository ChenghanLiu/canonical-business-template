"""Real browser diagnostics must not turn missing external inputs into repairs."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_binding_runtime as fixture
from generation import demo_assets
from generation.tests.demo_asset_fixture import asset_entry, png_bytes, write_manifest
from acceptance_findings import collect_findings
from case_receipt import read_judgment
from findings import is_repairable


class AssetDiagnosticOwnershipTests(unittest.TestCase):
    def setUp(self):
        fixture.BindingRuntimeTests.setUp(self)
        self.plan['acceptanceObligations'][0].update(evidenceRequirements=['BROWSER'],
            expectedResult='The served workspace heading is correct.')
        self.server.html = '<html><body><h1>Workspace</h1><img src="/missing.png" alt="Equipment"></body></html>'

    manifest = fixture.BindingRuntimeTests.manifest
    run_binding = fixture.BindingRuntimeTests.run_binding

    def input_asset(self, acquired=False, optional=False):
        path = write_manifest(self.root, [asset_entry(required=not optional,
            localPath='frontend/public/missing.png', publicPath='/missing.png')])
        before = path.read_bytes()
        failure = demo_assets.AssetError('HTTP 429', 'ENVIRONMENT', 429, '60', True)
        with patch.object(demo_assets, 'download', **(
                {'return_value': (png_bytes(), 'image/png')} if acquired else {'side_effect': failure})):
            receipt = demo_assets.check_assets(self.root, acquire=True)
        if not acquired:
            self.assertEqual(before, path.read_bytes())
        return receipt

    def browser_row(self, expected='Workspace', extra=''):
        source = ('module.exports={validate:{view:async c=>{await c.goto("/");}},browser:{ONE:async c=>{' +
                  'await c.goto("/");c.equal(await c.text({role:"heading",name:"Workspace"}),' +
                  json.dumps(expected) + ');' + extra + '}}};')
        return self.run_binding(source, 'browser')['results'][0]

    def test_known_unavailable_image_diagnostic_blocks_without_customer_repair(self):
        assets = self.input_asset()
        self.assertEqual(('DEGRADED', 'ENVIRONMENT'), (assets['status'], assets['failureOwner']))
        row = self.browser_row()
        self.assertEqual(('BLOCKED', 'ENVIRONMENT'), (row['status'], row['failureOwner']), row)
        self.assertEqual('EXECUTED', row['executionState'])
        self.assertTrue(all(a['passed'] for a in row['caseReceipt']['assertions']))
        self.assertTrue(row['consoleEvents'])
        self.assertTrue(row['diagnosticAttribution']['unavailableInputs'])
        self.assertEqual(row, read_judgment(row, self.plan['acceptanceObligations'][0]))
        findings = collect_findings(stage4_result={'obligationResults': [row]})
        self.assertEqual(1, len(findings))
        self.assertFalse(is_repairable(findings[0]))
        self.assertEqual('DEGRADED', demo_assets.check_assets(self.root)['status'])

    def test_unknown_broken_image_remains_customer_failure(self):
        row = self.browser_row()
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))

    def test_acquired_but_unserved_image_remains_customer_failure(self):
        self.assertEqual('PASS', self.input_asset(acquired=True)['status'])
        row = self.browser_row()
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))

    def test_valid_local_fallback_serving_failure_is_not_remote_unavailability(self):
        self.assertEqual(1, self.input_asset(optional=True)['placeholderCount'])
        row = self.browser_row()
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))

    def test_real_javascript_error_is_not_masked_by_missing_asset(self):
        self.input_asset()
        self.server.html += '<script>console.error("real customer crash")</script>'
        row = self.browser_row()
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))

    def test_failed_business_assertion_is_not_masked_by_missing_asset(self):
        self.input_asset()
        row = self.browser_row(expected='Another workspace')
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))

    def test_binding_cannot_self_declare_unavailable_input_to_hide_diagnostics(self):
        row = self.browser_row(extra='return {unavailableResources:{"/missing.png":true},status:"PASS"};')
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))
