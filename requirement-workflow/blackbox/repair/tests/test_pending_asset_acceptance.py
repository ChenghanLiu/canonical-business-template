"""Real served evidence keeps acquisition absence separate from customer failure."""
import json
import unittest

import test_binding_runtime as fixture
from generation.tests.demo_asset_fixture import write_manifest, asset_entry
from findings import is_repairable, make_finding
from visual_qa.visual_qa import run_visual_qa


class PendingAssetAcceptanceTests(unittest.TestCase):
    setUp = fixture.BindingRuntimeTests.setUp
    manifest = fixture.BindingRuntimeTests.manifest
    own_server = fixture.BindingRuntimeTests.own_server

    def test_asset_dependency_blocks_only_its_api_consumer_without_customer_repair(self):
        self.own_server()
        write_manifest(self.root)
        self.plan['acceptanceObligations'].append(dict(self.plan['acceptanceObligations'][0], obligationId='TWO'))
        source = '''module.exports={
          evidence:{capabilities:{photos:{producer:'ASSETS',semantic:'photos'}},consumers:{ONE:{photos:{semantic:'photos',anyOf:['photos']}}}},
          backend:{ONE:async c=>{await c.evidence.require('photos');c.check(false,'Unreachable customer assertion');},
            TWO:async c=>{await c.observe({path:'/read'},r=>c.equal(r.status,200));}}
        };'''
        manifest = self.manifest(source, ['ONE', 'TWO'])
        dest = self.output / 'result.json'
        execution = fixture.execute_binding(manifest, self.root, 'backend', self.plan, dest, self.context, 12)
        self.assertEqual('PASS', execution['status'], execution)
        rows = json.loads(dest.read_text())['results']
        self.assertEqual(('BLOCKED', 'ENVIRONMENT'), (rows[0]['status'], rows[0]['failureOwner']))
        self.assertEqual('PASS', rows[1]['status'])
        issue = make_finding('pending-asset', 'STAGE_3_BACKEND_API', rows[0]['failureOwner'],
            'Photographs are available', rows[0]['actualResult'], evidence=rows[0])
        self.assertFalse(is_repairable(issue))

    def visual(self, source, name):
        self.own_server()
        manifest = self.manifest(source)
        manifest['hostValidation'] = fixture.validate_on_host(manifest, self.root, self.plan, self.output / ('host-' + name), self.context, 15)
        manifest_path, plan_path = self.root / 'visual.json', self.root / 'plan.json'
        manifest_path.write_text(json.dumps(manifest))
        plan_path.write_text(json.dumps(self.plan))
        return run_visual_qa(manifest_path, self.output / name, timeout_seconds=30,
            plan_path=plan_path, runtime_context=self.context)

    def test_real_pending_image_evaluation_keeps_three_viewports_and_noncustomer_owner(self):
        write_manifest(self.root)
        self.server.html = '<html><body><button>Save</button><img alt="Photo" width="96" height="64" src="%s"></body></html>' % asset_entry()['publicPath']
        result = self.visual("module.exports={visual:{screen:async c=>{await c.goto('/');}}};", 'pending')
        self.assertEqual('BLOCKED', result['status'], result)
        self.assertEqual(3, result['summary']['viewports'])
        self.assertTrue(result['screenshotRefs'])
        self.assertTrue(all(item['failureOwner'] == 'ENVIRONMENT' for item in result['blockingFindings']))
        self.assertTrue(any(item['code'] == 'RESOURCE_DEPENDENCY_UNAVAILABLE' for item in result['findings']))

    def test_blocked_visual_callback_does_not_discard_other_observed_failure(self):
        source = '''module.exports={
          evidence:{capabilities:{doc:{producer:'DOCUMENT',semantic:'doc',path:'missing.md'}},
            consumers:{missing:{doc:{semantic:'doc',anyOf:['doc']}}}},
          visual:{missing:async c=>{await c.evidence.require('doc');},
            observed:async c=>{await c.goto('/');c.check(false,'Executed customer visual assertion');}}
        };'''
        result = self.visual(source, 'mixed')
        self.assertEqual('FAIL', result['status'], result)
        self.assertEqual(3, result['summary']['viewports'])
        self.assertTrue(result['screenshotRefs'])
        owners = {item.get('failureOwner') for item in result['blockingFindings']}
        self.assertEqual({'BROWSER_ADAPTER', 'CUSTOMER_CODE'}, owners)


if __name__ == '__main__':
    unittest.main()
