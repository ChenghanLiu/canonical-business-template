"""Frozen evidence metadata against real host HTTP/browser observations."""
import hashlib
import json
import subprocess
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import test_binding_runtime as fixture
from adapter_runtime import ExecutionContext, RUNNER
from acceptance_runtime import RuntimeFailure


class EvidenceCapabilityTests(unittest.TestCase):
    setUp = fixture.BindingRuntimeTests.setUp
    manifest = fixture.BindingRuntimeTests.manifest
    run_binding = fixture.BindingRuntimeTests.run_binding

    def binding(self, specs, needs, body, extra=''):
        contract = {'capabilities': specs, 'consumers': {'ONE': needs}}
        return 'module.exports={evidence:' + json.dumps(contract) + ',backend:{ONE:async c=>{' + body + '}},' + extra + '};'

    def document(self, path='README.md'):
        return {'producer': 'DOCUMENT', 'semantic': 'setup-document', 'path': path}

    def need(self, *ids, semantic='setup-document'):
        return {'semantic': semantic, 'anyOf': list(ids)}

    def test_document_limitation_reads_hashed_customer_document_not_invented_route(self):
        data = 'Setup: start and stop the demo.'
        (self.root / 'README.md').write_text(data)
        source = self.binding({'doc': self.document()}, {'setup': self.need('doc')}, '''
          await c.observe({path:'/read'},r=>c.equal(r.status,200));
          const h=await c.evidence.require('setup');c.equal(h.value,'Setup: start and stop the demo.');
          c.equal(h.provenance.sha256,'HASH');c.check(Object.isFrozen(h));
        '''.replace('HASH', hashlib.sha256(data.encode()).hexdigest()))
        row = self.run_binding(source)['results'][0]
        self.assertEqual('PASS', row['status'], row)
        self.assertFalse(any('README' in call[1] for call in self.server.calls))

    def test_bootstrap_limitation_captures_initial_owned_observation_before_mutation(self):
        runtime = SimpleNamespace(workspace=self.root, identity='initial-runtime', urls=self.context.urls)
        self.context = ExecutionContext.from_runtime(runtime)
        source = self.binding({'seed': {'producer': 'LIFECYCLE', 'operation': 'bootstrap', 'semantic': 'initial-state'}},
            {'initial': self.need('seed', semantic='initial-state')}, '''
              await c.action('change',{method:'POST',path:'/next'});
              const h=await c.evidence.require('initial');
              c.equal(h.value.httpInteractions[0].responseBody.count,0);
              await c.observe({path:'/read'},r=>c.equal(r.body.count,1));
            ''', "bootstrap:async c=>{await c.observe({path:'/read'},r=>c.equal(r.body.count,0));}")
        result = self.run_binding(source)
        self.assertEqual('PASS', result['results'][0]['status'], result)
        self.assertEqual('PASS', result['runEvidence']['bootstrapEvidence']['status'])
        self.assertTrue(ExecutionContext.from_runtime(runtime).acceptance_started)

    def test_lifecycle_document_limitation_consumes_completed_receipt(self):
        calls = []
        runtime = SimpleNamespace(workspace=self.root, identity='owned-restart', urls=self.context.urls,
            restart=lambda layer: calls.append(layer) or {'status': 'PASS', 'layer': layer})
        self.context = ExecutionContext.from_runtime(runtime)
        (self.root / 'README.md').write_text('Explicit demo reset command.')
        specs = {'doc': self.document(), 'restart': {'producer': 'LIFECYCLE', 'operation': 'restart', 'semantic': 'restart-receipt'}}
        source = self.binding(specs, {'doc': self.need('doc'), 'restart': self.need('restart', semantic='restart-receipt')}, '''
          await c.observe({path:'/read'},r=>c.equal(r.body.count,0));
          await c.restart('backend');const h=await c.evidence.require('restart');c.equal(h.value.status,'PASS');
          c.equal((await c.evidence.require('doc')).value,'Explicit demo reset command.');
        ''')
        row = self.run_binding(source)['results'][0]
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(['backend'], calls)

    def test_responsive_limitation_uses_real_mobile_measurements(self):
        self.server.html = '<html><body><p>Responsive content</p></body></html>'
        spec = {'producer': 'BROWSER_MEASUREMENT', 'semantic': 'mobile-geometry', 'viewport': 'mobile'}
        source = self.binding({'mobile': spec}, {'page': self.need('mobile', semantic='mobile-geometry')}, '''
          await c.observe({path:'/read'},r=>c.equal(r.status,200));await c.goto('/');
          const h=await c.evidence.require('page');c.equal(h.value.pages[0].viewport.width,390);
          c.check(h.value.screenshotRefs.length>0);c.equal(h.value.pages[0].blank,false);
        ''')
        row = self.run_binding(source)['results'][0]
        self.assertEqual('PASS', row['status'], row)
        self.assertTrue(all(fixture.Path(p).is_file() for p in row['screenshotRefs']))

    def test_explicit_ui_readiness_precedes_settled_measurement_without_hiding_loading(self):
        self.server.html = '''<html><body><p id="state">Loading</p><script>
          setTimeout(() => {
            document.querySelector('#state').textContent='Ready';
            document.body.insertAdjacentHTML('beforeend','<button>Continue</button>');
          }, 1500);
        </script></body></html>'''
        spec = {'producer': 'BROWSER_MEASUREMENT', 'semantic': 'settled-ui', 'viewport': 'desktop'}
        source = self.binding({'desktop': spec}, {'page': self.need('desktop', semantic='settled-ui')}, '''
          await c.observe({path:'/read'},r=>c.equal(r.status,200));
          await c.goto('/');
          c.equal(await c.text({css:'#state'}),'Loading','Raw loading state remains observable');
          await c.expectText({css:'#state'},'Ready');
          const h=await c.evidence.require('page');
          c.check(h.value.pages.some(p=>p.elements.some(e=>e.role==='button'&&e.name==='Continue')),
            'Settled measurement observes the rendered control');
        ''')
        row = self.run_binding(source)['results'][0]
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(0, self.server.count)
        self.assertEqual([], row['actions'])

    def test_asset_limitation_exposes_authoritative_absence_not_synthetic_provenance(self):
        source = self.binding({'assets': {'producer': 'ASSETS', 'semantic': 'asset-audit'}},
            {'assets': self.need('assets', semantic='asset-audit')}, '''
            await c.observe({path:'/read'},r=>c.equal(r.status,200));
            const h=await c.evidence.require('assets');c.equal(h.value.status,'NOT_PRESENT');c.equal(h.value.assets,[]);
            ''')
        row = self.run_binding(source)['results'][0]
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual('verify_served_assets', row['evidence']['capabilityResolution'][0]['provenance']['validator'])

    def test_exact_label_class_uses_stable_technical_identity_without_aliases(self):
        self.server.html = '<html><body><label>Category<select id="category"><option value="all">All</option></select></label></body></html>'
        source = self.binding({'selection': {'producer': 'DOM_VALUE', 'semantic': 'selected-category', 'binding': {'css': '#category'}}},
            {'selection': self.need('selection', semantic='selected-category')}, '''
            await c.observe({path:'/read'},r=>c.equal(r.status,200));await c.goto('/');
            c.equal((await c.evidence.require('selection')).value,'all');
            ''')
        self.assertEqual('PASS', self.run_binding(source)['results'][0]['status'])

    def test_declared_response_alternative_uses_authoritative_location_get(self):
        original = fixture.BindingHandler.do_GET
        def handler(server):
            if server.path != '/create-location':
                return original(server)
            server.server.count += 1
            server.send_response(201)
            server.send_header('Location', '/read')
            server.send_header('Content-Type', 'application/json')
            server.end_headers()
            server.wfile.write(b'{}')
        specs = {'body': {'producer': 'ACTION_RESPONSE', 'semantic': 'created-state', 'action': 'create', 'after': ['create'], 'pointer': '/body/resource'},
                 'location': {'producer': 'HTTP_OBSERVATION', 'semantic': 'created-state', 'locationFromAction': 'create', 'after': ['create'], 'request': {}}}
        source = self.binding(specs, {'created': self.need('body', 'location', semantic='created-state')}, '''
            await c.action('create',{method:'POST',path:'/create-location'});
            const h=await c.evidence.require('created');c.equal(h.capability,'location');c.equal(h.value.body.count,1);
            ''')
        with patch.object(fixture.BindingHandler, 'do_GET', handler):
            row = self.run_binding(source)['results'][0]
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.count)

    def test_no_evidence_has_one_primary_and_one_cascade(self):
        source = self.binding({'doc': self.document('missing.md')}, {'doc': self.need('doc')}, "await c.evidence.require('doc');")
        source = source.replace('backend:{', "backend:{TWO:async c=>{await c.evidence.require('doc');},")
        source = source.replace('"consumers": {"ONE":', '"consumers": {"TWO":{"doc":{"semantic":"setup-document","anyOf":["doc"]}},"ONE":')
        self.plan['acceptanceObligations'].append(dict(self.plan['acceptanceObligations'][0], obligationId='TWO'))
        manifest = self.manifest(source, ['ONE', 'TWO'])
        result_path = self.output / 'cascade.json'
        result = fixture.execute_binding(manifest, self.root, 'backend', self.plan, result_path, self.context, 12)
        self.assertEqual('PASS', result['status'], result)
        data = json.loads(result_path.read_text())
        self.assertEqual(['PRIMARY', 'CASCADE'], [r['evidenceFailure']['classification'] for r in data['results']])
        self.assertEqual(1, len(data['runEvidence']['evidenceFailures']))
        self.assertTrue(all(r['failureOwner'] == 'ACCEPTANCE_ADAPTER' and r['status'] == 'BLOCKED' for r in data['results']))

    def test_premature_dependency_does_not_call_producer(self):
        script = '''const {EvidenceResolver}=require(process.argv[1]);let calls=0,done=false;
        const contract={capabilities:{r:{producer:'HTTP',semantic:'state',after:['create']}},consumers:{ONE:{state:{semantic:'state',anyOf:['r']}}}};
        const r=new EvidenceResolver({contract,producers:{HTTP:async()=>{calls++;return {available:true,value:1,provenance:{}};}},consumer:'ONE',identity:'runtime',completed:()=>done});
        (async()=>{try{await r.require('state');throw Error('unexpected PASS');}catch(e){if(e.evidenceFailure?.code!=='BLOCKED_EVIDENCE_CAPABILITY')throw e;}
        if(calls!==0)throw Error('premature producer');done=true;await r.require('state');if(calls!==1)throw Error('replayed');})();'''
        result = subprocess.run(['node', '-e', script, str(RUNNER.with_name('evidence_resolver.cjs'))], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_host_producer_bug_is_framework_owned(self):
        source = self.binding({'doc': self.document()}, {'doc': self.need('doc')}, "await c.evidence.require('doc');")
        with patch.object(self.context, 'evidence', side_effect=RuntimeFailure('Host evidence fault', 'FRAMEWORK')):
            row = self.run_binding(source)['results'][0]
        self.assertEqual(('BLOCKED', 'FRAMEWORK'), (row['status'], row['failureOwner']))

    def test_wrong_binding_hash_is_not_customer_failure(self):
        (self.root / 'README.md').write_text('Actual source')
        spec = dict(self.document(), sha256='0' * 64)
        source = self.binding({'doc': spec}, {'doc': self.need('doc')}, "await c.evidence.require('doc');")
        row = self.run_binding(source)['results'][0]
        self.assertEqual(('BLOCKED', 'ACCEPTANCE_ADAPTER'), (row['status'], row['failureOwner']))

    def test_real_observation_business_failure_remains_customer_fail(self):
        (self.root / 'README.md').write_text('Observed')
        source = self.binding({'doc': self.document()}, {'doc': self.need('doc')}, "c.equal((await c.evidence.require('doc')).value,'Required but missing');")
        row = self.run_binding(source)['results'][0]
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))

    def test_late_initialization_is_not_backfilled(self):
        runtime = SimpleNamespace(workspace=self.root, identity='used-runtime', urls=self.context.urls)
        self.context = ExecutionContext.from_runtime(runtime)
        self.context.acceptance_started = True
        source = self.binding({'seed': {'producer': 'LIFECYCLE', 'operation': 'bootstrap', 'semantic': 'initial-state'}},
            {'initial': self.need('seed', semantic='initial-state')}, "await c.evidence.require('initial');",
            "bootstrap:async c=>{await c.action('bad',{method:'POST',path:'/next'});c.check(true);}")
        row = self.run_binding(source)['results'][0]
        self.assertEqual('BLOCKED', row['status'], row)
        self.assertEqual(0, self.server.count)

    def test_document_traversal_is_a_binding_defect(self):
        source = self.binding({'doc': self.document('../outside.md')}, {'doc': self.need('doc')}, "await c.evidence.require('doc');")
        row = self.run_binding(source)['results'][0]
        self.assertEqual('ACCEPTANCE_ADAPTER', row['failureOwner'])

    def test_asset_handle_contains_verified_local_and_served_hashes(self):
        from generation import demo_assets as assets
        from generation.tests.demo_asset_fixture import png_bytes, write_manifest
        image = png_bytes()
        write_manifest(self.root)
        with patch.object(assets, 'download', return_value=(image, 'image/png')):
            acquisition = assets.check_assets(self.root, acquire=True)
        self.assertEqual('PASS', acquisition['status'], acquisition)
        public_path = acquisition['assets'][0]['publicPath']
        original = fixture.BindingHandler.do_GET
        def handler(server):
            if server.path != public_path:
                return original(server)
            server.send_response(200)
            server.send_header('Content-Type', 'image/png')
            server.end_headers()
            server.wfile.write(image)
        source = self.binding({'assets': {'producer': 'ASSETS', 'semantic': 'asset-audit'}},
            {'assets': self.need('assets', semantic='asset-audit')}, '''
              await c.observe({path:'/read'},r=>c.equal(r.status,200));const h=await c.evidence.require('assets');
              c.equal(h.value.status,'PASS');c.equal(h.value.assets[0].contentHash,h.value.served[0].contentHash);
            ''')
        with patch.object(fixture.BindingHandler, 'do_GET', handler), patch.object(assets, 'download', side_effect=AssertionError('Evidence must not acquire assets')):
            row = self.run_binding(source)['results'][0]
        self.assertEqual('PASS', row['status'], row)

    def test_lifecycle_receipt_cannot_cross_frozen_binding_identity(self):
        self.context.binding_identity = {'bindingSha256': 'current'}
        self.context.evidence_receipts['bootstrap'] = {'status': 'PASS', 'bindingIdentity': {'bindingSha256': 'old'}}
        receipt = self.context.evidence({'producer': 'LIFECYCLE', 'operation': 'bootstrap'})
        self.assertFalse(receipt['available'])

    def test_invalid_declared_equivalence_is_rejected(self):
        script = '''const {EvidenceResolver}=require(process.argv[1]);
        try{new EvidenceResolver({contract:{capabilities:{x:{producer:'P',semantic:'different'}},consumers:{ONE:{x:{semantic:'required',anyOf:['x']}}}},producers:{P:()=>{}},consumer:'ONE'});process.exit(2);}
        catch(e){if(e.owner!=='ACCEPTANCE_ADAPTER')throw e;}'''
        result = subprocess.run(['node', '-e', script, str(RUNNER.with_name('evidence_resolver.cjs'))], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_initial_bootstrap_cannot_create_seed_data_to_force_pass(self):
        runtime = SimpleNamespace(workspace=self.root, identity='fresh-read-only', urls=self.context.urls)
        self.context = ExecutionContext.from_runtime(runtime)
        source = self.binding({'seed': {'producer': 'LIFECYCLE', 'operation': 'bootstrap', 'semantic': 'initial-state'}},
            {'seed': self.need('seed', semantic='initial-state')}, "await c.evidence.require('seed');",
            "bootstrap:async c=>{await c.action('create',{method:'POST',path:'/next'});c.check(true);}")
        row = self.run_binding(source)['results'][0]
        self.assertEqual(('BLOCKED', 'ACCEPTANCE_ADAPTER'), (row['status'], row['failureOwner']))
        self.assertEqual(0, self.server.count)
        self.assertNotIn('bootstrap', self.context.evidence_receipts)

    def test_restart_receipt_is_not_invented_fresh_deployment_evidence(self):
        runtime = SimpleNamespace(workspace=self.root, identity='owned-not-fresh', urls=self.context.urls,
            restart=lambda layer: {'status': 'PASS', 'layer': layer})
        self.context = ExecutionContext.from_runtime(runtime)
        source = self.binding({'fresh': {'producer': 'LIFECYCLE', 'operation': 'freshDeployment', 'semantic': 'repeated-fresh-deployment'}},
            {'fresh': self.need('fresh', semantic='repeated-fresh-deployment')},
            "await c.restart('backend');await c.evidence.require('fresh');")
        row = self.run_binding(source)['results'][0]
        self.assertEqual('BLOCKED', row['status'], row)
        self.assertEqual('BLOCKED_EVIDENCE_CAPABILITY', row['evidenceFailure']['code'])

    def test_optional_and_unused_initial_capabilities_do_not_run_producer(self):
        for optional in [True, False]:
            with self.subTest(optional=optional):
                runtime = SimpleNamespace(workspace=self.root, identity='optional-' + str(optional), urls=self.context.urls)
                self.context = ExecutionContext.from_runtime(runtime)
                needs = {'seed': dict(self.need('seed', semantic='initial-state'), required=False)} if optional else {}
                body = "await c.observe({path:'/read'},r=>c.equal(r.status,200));"
                if optional:
                    body += "c.equal(await c.evidence.require('seed'),null);"
                source = self.binding({'seed': {'producer': 'LIFECYCLE', 'operation': 'bootstrap', 'semantic': 'initial-state'}}, needs,
                    body, "bootstrap:async c=>{throw new Error('unused producer executed');}")
                result = self.run_binding(source)
                self.assertEqual('PASS', result['results'][0]['status'], result)
                self.assertNotIn('bootstrapEvidence', result['runEvidence'])

    def test_initial_capability_cannot_declare_later_action_dependency(self):
        script = '''const {EvidenceResolver}=require(process.argv[1]);try{
          new EvidenceResolver({contract:{capabilities:{x:{producer:'LIFECYCLE',operation:'bootstrap',semantic:'initial',after:['create']}}},producers:{LIFECYCLE:()=>{}},consumer:'ONE'});process.exit(2);
        }catch(e){if(e.owner!=='ACCEPTANCE_ADAPTER')throw e;}'''
        result = subprocess.run(['node', '-e', script, str(RUNNER.with_name('evidence_resolver.cjs'))], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)

    def test_visual_consumers_keep_declared_identity_across_viewports(self):
        fixture.BindingRuntimeTests.own_server(self)
        self.server.html = '<html><body><label>Value<input id="value" value="ok"></label></body></html>'
        contract = {'capabilities': {'value': {'producer': 'DOM_VALUE', 'semantic': 'input-value', 'binding': {'css': '#value'}}},
                    'consumers': {'pane': {'value': self.need('value', semantic='input-value')}}}
        source = 'module.exports={evidence:' + json.dumps(contract) + ",validate:{witness:async c=>{await c.goto('/');}},visual:{pane:async c=>{await c.goto('/');c.equal((await c.evidence.require('value')).value,'ok');}}};"
        result = self.run_binding(source, mode='visual')
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(3, len(result['checks']))
        self.assertTrue(all(row['evidence']['capabilityResolution'][0]['consumer'] == 'pane' for row in result['checks']))

    def test_non_input_dom_value_mapping_is_binding_owned(self):
        self.server.html = '<html><body><button id="value">Visible</button></body></html>'
        source = self.binding({'value': {'producer': 'DOM_VALUE', 'semantic': 'input-value', 'binding': {'css': '#value'}}},
            {'value': self.need('value', semantic='input-value')}, "await c.goto('/');await c.evidence.require('value');")
        row = self.run_binding(source)['results'][0]
        self.assertEqual(('BLOCKED', 'ACCEPTANCE_ADAPTER'), (row['status'], row['failureOwner']))
