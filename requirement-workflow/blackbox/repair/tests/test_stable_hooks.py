import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

BB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BB))
from acceptance_hooks import assign_hooks, surface_id, validate_declarations, check_generation_hooks
from adapter_runtime import MODEL, ExecutionContext, execute_binding, validate_on_host, binding_authoring_prompt
from binding_fixture import freeze_bindings
from artifact_compatibility import binding_dependencies
from freeze import data_hash, file_hash
from generation.prompt_compiler import build_compiled_prompt
from findings import make_finding
from repair.bounded_repair import route_findings
from generation.provider.boundary import stage2_findings


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(self.server.html.encode())

    def do_POST(self):
        self.server.mutations += 1
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'count': self.server.mutations}).encode())


class StableHookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.customer = self.root / 'customer'
        self.customer.mkdir()
        self.module = self.root / 'bindings.cjs'
        self.output = self.root / 'evidence'
        self.plan = {'status': 'PASS', 'acceptanceObligations': [{
            'obligationId': 'ACC-001', 'criticality': 'REQUIRED', 'actor': 'Staff',
            'expectedResult': 'Submit stores the entered value.', 'sourceRequirementIds': ['REQ-001'],
            'evidenceRequirements': ['BROWSER'], 'observableBehavior': {'kind': 'BROWSER', 'behavior': 'ACTION'}}]}
        self.contract = assign_hooks(self.plan)
        self.hid = self.contract['hooks'][0]['hookId']
        self.declaration = {'contractHash': data_hash(self.contract), 'surfaces': [
            {'obligationId': 'ACC-001', 'kind': kind, 'key': key, 'hookId': surface_id(self.hid, kind, key),
             'actor': 'Staff', 'pathPrefix': '/page', 'repeated': False}
            for kind, key in [('action', 'primary'), ('field', 'value'), ('observable', 'actor'),
                              ('observable', 'count')]]}
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.server.mutations = 0
        self.server.html = self.html()
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        url = 'http://127.0.0.1:%d' % self.server.server_port
        self.context = ExecutionContext(self.customer, 'hook-fixture', {'backend': url, 'frontend': url})
        self.serial = 0

    def html(self, label='Submit', dom_id='generated-1', wrapper='section'):
        return '''<!doctype html><meta charset="utf-8"><%s>
        <span data-testid="%s">Staff</span><label for="%s">Value</label>
        <input id="%s" data-testid="%s"><button data-testid="%s" onclick="fetch('/save',{method:'POST'}).then(r=>r.json()).then(r=>document.querySelector('output').textContent=r.count)">%s</button>
        <output data-testid="%s">0</output></%s>''' % (wrapper,
            surface_id(self.hid, 'observable', 'actor'), dom_id, dom_id,
            surface_id(self.hid, 'field', 'value'), self.hid, label,
            surface_id(self.hid, 'observable', 'count'), wrapper)

    def source(self, body, validate=None):
        context = "await c.hookContext('ACC-001',async c=>{await c.goto('/page');c.equal(await c.text(c.hook('ACC-001','observable','actor')),'Staff');});"
        return "module.exports={backend:{},browser:{'ACC-001':async c=>{%s%s}},validate:{page:async c=>{%s%s}},visual:{page:async c=>{await c.goto('/page');}},reset:async c=>{},cleanState:async c=>{}};" % (
            context, body, context, "await c.validateControl(c.hook('ACC-001','field','value'));await c.validateControl(c.hook('ACC-001','observable','count'));" + (validate or "await c.validateControl(c.hook('ACC-001'));"))

    def manifest(self, source):
        self.module.write_text(source)
        return {'runtime': MODEL, 'bindingModule': self.module.name, 'bindingSha256': file_hash(self.module),
                'dependencyContract': binding_dependencies(self.plan, self.context.workspace, getattr(self.context.runtime, 'config', None)),
                'coveredObligationIds': ['ACC-001'], 'acceptanceHooks': self.contract, 'hookDeclarations': self.declaration}

    def run_browser(self, body, validate=None):
        self.serial += 1
        output = self.output / str(self.serial)
        manifest = self.manifest(self.source(body, validate))
        manifest['hostValidation'] = validate_on_host(manifest, self.root, self.plan, output / 'validate', self.context, 15)
        self.assertEqual('PASS', manifest['hostValidation']['status'], manifest['hostValidation'])
        dest = output / 'browser.json'
        execution = execute_binding(manifest, self.root, 'browser', self.plan, dest, self.context, 15)
        self.assertEqual('PASS', execution['status'], execution)
        return json.loads(dest.read_text())['results'][0]

    def test_assignment_and_generation_share_identity_without_plan_mutation(self):
        before = data_hash(self.plan)
        text, _, _ = build_compiled_prompt('Submit stores value.', self.plan,
            {'sourceToObligations': {'REQ-001': ['ACC-001']}}, {})
        self.assertIn(self.hid, text)
        self.assertIn(data_hash(self.contract), text)
        self.assertIn('acceptance-hooks.json', text)
        self.assertIn(self.hid, self.server.html)
        self.assertEqual(before, data_hash(self.plan))
        self.assertEqual(self.contract, assign_hooks(copy.deepcopy(self.plan)))

    def test_authoring_prompt_distinguishes_navigation_and_business_readiness(self):
        (self.customer / 'acceptance-hooks.json').write_text(json.dumps(self.declaration))
        prompt = binding_authoring_prompt(self.plan, self.customer)
        self.assertIn('Navigation is not application readiness.', prompt)
        self.assertIn('bounded read-only polling', prompt)
        self.assertIn('Never\nrepeat a click', prompt)
        self.assertIn('does not create a new required', prompt)

    def test_api_visual_property_and_negative_absence_do_not_gain_action_hooks(self):
        for changes in [{'evidenceRequirements': ['BACKEND_API']}, {'evidenceRequirements': ['BROWSER','VISUAL']},
                        {'observableBehavior': {'behavior':'PROPERTY'}}, {'negativeCase': True}]:
            plan = copy.deepcopy(self.plan)
            plan['acceptanceObligations'][0].update(changes)
            self.assertEqual([], assign_hooks(plan)['hooks'])

    def test_authoring_prompt_requires_source_backed_protocol_expectations(self):
        (self.customer / 'acceptance-hooks.json').write_text(json.dumps(self.declaration))
        prompt = binding_authoring_prompt(self.plan, self.customer)
        self.assertIn('Do not invent a universal HTTP status-code whitelist.', prompt)
        self.assertIn('including validation handlers', prompt)
        self.assertIn('422', prompt)
        self.assertIn('An explicit status requirement in the frozen plan remains authoritative.', prompt)
        self.assertIn('Do not accept every 4xx', prompt)
        self.assertIn('Never change customer code to match an invented protocol expectation.', prompt)

    def test_collision_resolution_is_deterministic_and_unique(self):
        plan = copy.deepcopy(self.plan)
        plan['acceptanceObligations'].append(dict(plan['acceptanceObligations'][0], obligationId='ACC-002'))
        class Collision:
            def hexdigest(self): return 'a' * 64
        with patch('acceptance_hooks.hashlib.sha256', return_value=Collision()):
            hooks = assign_hooks(plan)['hooks']
            plan['acceptanceObligations'].reverse()
            self.assertEqual(hooks, assign_hooks(plan)['hooks'])
            self.assertEqual(2, len({row['hookId'] for row in hooks}))

    def test_multistep_field_action_readback_and_reload_use_real_host(self):
        row = self.run_browser("await c.fill(c.hook('ACC-001','field','value'),'hello');await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.mutations)
        self.assertTrue(row['screenshotRefs'])
        self.assertTrue(row['networkEvidenceRefs'])

    def test_read_only_screen_context_does_not_bypass_exact_action_hook(self):
        self.server.html = '<h1>Record editor</h1><p>Ready to edit</p>' + self.html()
        row = self.run_browser("await c.expectText({role:'heading',name:'Record editor'},'Record editor');await c.fill(c.hook('ACC-001','field','value'),'hello');await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');c.equal(await c.text({css:'p'}),'Ready to edit');")
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.mutations)

    def test_read_only_selector_cannot_substitute_declared_observable_hook(self):
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText({css:'output'},'1');")
        self.assertEqual(('BLOCKED', 'ACCEPTANCE_BINDING'), (row['status'], row['failureOwner']))
        self.assertEqual(1, self.server.mutations)

    def test_reading_primary_hook_does_not_execute_required_action(self):
        row = self.run_browser("c.equal(await c.text(c.hook('ACC-001')),'Submit');")
        self.assertEqual(('BLOCKED', 'ACCEPTANCE_BINDING'), (row['status'], row['failureOwner']))
        self.assertEqual(0, self.server.mutations)

    def test_hook_preferred_over_text_css_and_random_component_id(self):
        self.server.html = self.html('Other copy', 'el-id-6727-10')
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'])
        row = self.run_browser("await c.click({text:'Other copy'});c.check(true);")
        self.assertEqual(('BLOCKED','ACCEPTANCE_BINDING'), (row['status'],row['failureOwner']))

    def test_post_action_hook_observable_waits_for_visible_response_without_replay(self):
        self.server.html = self.server.html.replace(
            "fetch('/save'", "document.querySelector('output').textContent='';fetch('/save'").replace(
            "then(r=>document.querySelector('output').textContent=r.count)",
            "then(r=>setTimeout(()=>document.querySelector('output').textContent=r.count,400))")
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.mutations)
        self.assertEqual(1, len(row['actions']))

    def test_hook_detach_between_presence_and_cardinality_waits_for_same_identity(self):
        script = r'''
const {chromium} = require('playwright');
const {lookup} = require(process.argv[1]);
(async () => {
  const browser = await chromium.launch({headless:true});
  try {
    const page = await browser.newPage();
    await page.goto(process.argv[2]);
    const declaration = JSON.parse(process.argv[3]);
    const contract = JSON.parse(process.argv[4]);
    const row = declaration.surfaces.find(s => s.kind === 'observable' && s.key === 'count');
    const evaluate = page.evaluate.bind(page);
    let injected = false;
    const detach = async () => {
      injected = true;
      await evaluate(hook => {
        const node = document.querySelector('[data-testid="'+hook+'"]');
        const parent = node.parentNode;
        node.remove();
        setTimeout(() => parent.appendChild(node), 150);
      }, row.hookId);
    };
    page.evaluate = async (fn, arg) => {
      if (process.argv[5] === 'dom' && !injected && arg?.css?.includes(row.hookId)) await detach();
      return evaluate(fn, arg);
    };
    const locate = page.locator.bind(page);
    page.locator = (...args) => {
      const locator = locate(...args), count = locator.count.bind(locator);
      locator.count = async () => {
        if (process.argv[5] === 'locator' && !injected) await detach();
        return count();
      };
      return locator;
    };
    const locator = await lookup(page, {hook:row.hookId,obligationId:row.obligationId},
      contract, declaration, new Set(['ACC-001']), 'text');
    if (!injected || await locator.innerText() !== '0') throw new Error('Same observable not recovered');
    console.log(JSON.stringify({status:'PASS',injected}));
  } finally { await browser.close(); }
})().catch(error => { console.error(error.owner, error.message); process.exitCode=1; });
'''
        for phase in ['dom', 'locator']:
            with self.subTest(phase=phase):
                result = subprocess.run(['node', '-e', script, str(BB / 'hook_lookup.cjs'),
                    self.context.urls['frontend'] + '/page', json.dumps(self.declaration),
                    json.dumps(self.contract), phase], capture_output=True, text=True, timeout=20)
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(0, self.server.mutations)

    def test_conditional_observable_readiness_witness_does_not_require_an_error(self):
        self.server.html = self.html().replace('<output ', '<output hidden ')
        manifest = self.manifest(self.source(''))
        result = validate_on_host(manifest, self.root, self.plan, self.output, self.context, 15)
        self.assertEqual('PASS', result['status'])
        self.assertEqual([], result['findings'])
        self.assertEqual(0, self.server.mutations)

    def test_hidden_post_trigger_observable_still_fails_real_browser_assertion(self):
        self.server.html = self.html().replace('<output ', '<output hidden ')
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))
        self.assertIn('hidden', row['actualResult'])
        self.assertEqual(1, self.server.mutations)

    def test_absent_conditional_readiness_witness_is_adapter_uncertainty(self):
        self.server.html = self.html().replace('data-testid="%s"' % surface_id(self.hid, 'observable', 'count'), '')
        manifest = self.manifest(self.source(''))
        result = validate_on_host(manifest, self.root, self.plan, self.output, self.context, 15)
        self.assertEqual('BLOCKED', result['status'])
        self.assertTrue(result['findings'])
        self.assertTrue(all(f['failureOwner'] == 'ACCEPTANCE_BINDING' for f in result['findings']))

    def test_transient_hidden_disabled_hook_becomes_actionable(self):
        self.server.html = self.server.html.replace('<button ', '<button disabled style="display:none" ')
        self.server.html += '''<script>setTimeout(()=>{
          const button=document.querySelector('button');button.style.display='';button.disabled=false;
        },600);</script>'''
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.mutations)

    def test_transient_readonly_hook_becomes_editable(self):
        self.server.html = self.server.html.replace('<input ', '<input readonly ')
        self.server.html += "<script>setTimeout(()=>document.querySelector('input').readOnly=false,600);</script>"
        row = self.run_browser("await c.fill(c.hook('ACC-001','field','value'),'hello');await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.mutations)

    def test_permanently_unready_hooks_still_fail_without_action(self):
        for markup, body, message in [
            ('style="display:none"', "await c.click(c.hook('ACC-001'));", 'hidden'),
            ('disabled', "await c.click(c.hook('ACC-001'));", 'disabled'),
        ]:
            with self.subTest(markup=markup):
                self.server.html = self.html().replace('<button ', '<button ' + markup + ' ')
                row = self.run_browser(body)
                self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))
                self.assertIn(message, row['actualResult'])
                self.assertEqual(0, self.server.mutations)

    def test_hook_duplicates_during_transition_are_never_arbitrarily_selected(self):
        self.server.html = self.html().replace('<button ', '<button disabled ')
        self.server.html += '''<script>setTimeout(()=>{
          const button=document.querySelector('button');button.after(button.cloneNode(true));
          document.querySelectorAll('button').forEach(b=>b.disabled=false);
        },400);</script>'''
        row = self.run_browser("await c.click(c.hook('ACC-001'));")
        self.assertEqual(('FAIL', 'CUSTOMER_CODE'), (row['status'], row['failureOwner']))
        self.assertIn('cardinality', row['actualResult'])
        self.assertEqual(0, self.server.mutations)

    def test_missing_required_hook_is_customer_even_when_text_button_exists(self):
        self.server.html = self.server.html.replace('data-testid="%s"' % self.hid, '')
        row = self.run_browser("await c.click(c.hook('ACC-001'));c.check(true);")
        self.assertEqual(('FAIL','CUSTOMER_CODE'), (row['status'],row['failureOwner']))
        finding = make_finding('hook', 'STAGE_4_BROWSER', row['failureOwner'], 'hook exists', row['actualResult'], evidence={'browser':row})
        self.assertEqual('REPAIR_REQUIRED', route_findings([finding])['status'])

    def test_wrong_binding_hook_is_binding_blocker(self):
        row = self.run_browser("await c.click({hook:'wrong',obligationId:'ACC-001'});c.check(true);")
        self.assertEqual(('BLOCKED','ACCEPTANCE_BINDING'), (row['status'],row['failureOwner']))

    def test_duplicate_hook_is_customer_not_arbitrary_first_match(self):
        self.server.html += '<button data-testid="%s">Duplicate</button>' % self.hid
        row = self.run_browser("await c.click(c.hook('ACC-001'));c.check(true);")
        self.assertEqual(('FAIL','CUSTOMER_CODE'), (row['status'],row['failureOwner']))

    def test_accessibility_name_is_still_required(self):
        self.server.html = self.html(label='')
        row = self.run_browser("await c.click(c.hook('ACC-001'));c.check(true);")
        self.assertEqual(('FAIL','CUSTOMER_CODE'), (row['status'],row['failureOwner']))
        self.assertIn('accessible', row['actualResult'])

    def test_input_label_remains_required(self):
        self.server.html = self.server.html.replace('<label for="generated-1">Value</label>', '')
        row = self.run_browser("await c.fill(c.hook('ACC-001','field','value'),'x');await c.click(c.hook('ACC-001'));c.check(true);")
        self.assertEqual(('FAIL','CUSTOMER_CODE'), (row['status'],row['failureOwner']))
        self.assertIn('accessible',row['actualResult'])

    def test_missing_context_is_not_a_customer_hook_defect(self):
        source = self.source("await c.click(c.hook('ACC-001'));c.check(true);")
        start = source.index("await c.hookContext")
        end = source.index("await c.click",start)
        source = source[:start] + "await c.goto('/page');" + source[end:]
        manifest = self.manifest(source)
        manifest['hostValidation'] = validate_on_host(manifest,self.root,self.plan,self.output/'validate',self.context,15)
        dest = self.output/'browser.json'
        result = execute_binding(manifest,self.root,'browser',self.plan,dest,self.context,15)
        self.assertEqual('PASS',result['status'])
        self.assertEqual('ACCEPTANCE_BINDING',json.loads(dest.read_text())['results'][0]['failureOwner'])

    def test_host_witness_cannot_omit_required_primary_hook(self):
        manifest = self.manifest(self.source('c.check(true);', 'c.check(true);'))
        result = validate_on_host(manifest,self.root,self.plan,self.output,self.context,15)
        self.assertEqual(('BLOCKED','ACCEPTANCE_BINDING'),(result['status'],result['failureOwner']))

    def test_accessibility_component_menuitem_is_supported(self):
        self.server.html = self.server.html.replace('<button data-testid=', '<button role="menuitem" data-testid=')
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS',row['status'],row)

    def test_copy_dom_and_component_id_changes_preserve_frozen_binding(self):
        for label, wrapper, dom_id in [('Confirm', 'article', 'new-987'), ('确认预约', 'section', 'el-id-10'), ('确认', 'main', 'el-id-20')]:
            with self.subTest(label=label):
                self.server.mutations = 0
                self.server.html = self.html(label, dom_id, wrapper)
                row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
                self.assertEqual('PASS', row['status'], row)

    def clock_jump(self):
        preload = self.root / 'clock-jump.cjs'
        preload.write_text("""const original = Date.now;
let shift = 0;
Date.now = () => {
  const stack = new Error().stack;
  if (/at (?:Object\\.)?(?:expectText|lookup|target) \\(/.test(stack)) shift += 60000;
  return original() + shift;
};
""")
        self.enterContext(patch.dict(os.environ, {'NODE_OPTIONS': '--require=' + str(preload)}))

    def test_text_deadline_survives_wall_clock_jump_without_action_replay(self):
        self.clock_jump()
        self.server.html = self.html().replace(
            "r=>document.querySelector('output').textContent=r.count",
            "r=>setTimeout(()=>document.querySelector('output').textContent=r.count,250)")
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.mutations)

    def test_hook_readiness_deadline_survives_wall_clock_jump(self):
        self.clock_jump()
        self.server.html = self.html().replace('<button data-testid=', '<button disabled data-testid=')
        self.server.html += "<script>setTimeout(()=>document.querySelector('button').disabled=false,500)</script>"
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.mutations)

    def test_context_selector_deadline_survives_wall_clock_jump(self):
        self.clock_jump()
        self.server.html += "<script>setTimeout(()=>{const h=document.createElement('h1');h.id='context';h.textContent='Ready';document.body.append(h);},500)</script>"
        row = self.run_browser("c.equal(await c.text({css:'#context'}),'Ready');await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'], row)
        self.assertEqual(1, self.server.mutations)

    def test_modal_portal_hook(self):
        self.server.html = self.html().replace('data-testid="%s"' % self.hid, 'id="submit" data-testid="%s"' % self.hid)
        self.server.html += '''<dialog id="portal"></dialog><script>portal.append(document.querySelector('#submit'));portal.showModal();</script>'''
        # Context identity readback stays outside the modal but visible in DOM;
        # the submit target is interactable inside the portal.
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'], row)

    def test_repeated_rows_compose_runtime_business_keys(self):
        self.declaration['surfaces'][0]['repeated'] = True
        self.server.html = self.html().replace('data-testid="%s"' % self.hid, 'data-testid="unused"')
        for key in ['record-B', 'record-A']:
            self.server.html += '<div data-testid="%s--row--%s"><button data-testid="%s">Apply</button></div>' % (self.hid, key.encode().hex(), self.hid)
        row = self.run_browser("await c.click(c.hook('ACC-001','action','primary','record-A'));c.check(true);",
            "await c.validateControl(c.hook('ACC-001','action','primary','record-A'));")
        self.assertEqual('PASS', row['status'], row)

    def test_wrong_page_and_missing_context_are_binding_failures(self):
        row = self.run_browser("await c.goto('/other');await c.click(c.hook('ACC-001'));c.check(true);")
        self.assertEqual('ACCEPTANCE_BINDING', row['failureOwner'])

    def test_freeze_imports_same_contract_and_metadata_tampering_blocks(self):
        (self.customer / 'acceptance-hooks.json').write_text(json.dumps(self.declaration))
        directory = self.root / 'immutable-bindings'
        directory.mkdir()
        self.module = directory / 'bindings.cjs'
        self.module.write_text(self.source("await c.click(c.hook('ACC-001'));c.check(true);"))
        before = file_hash(self.customer / 'acceptance-hooks.json')
        receipt = freeze_bindings(self.module, self.plan, self.root / 'freeze', self.context, 15)
        self.assertEqual('PASS', receipt['status'])
        self.assertEqual(before, file_hash(self.customer / 'acceptance-hooks.json'))
        manifest = json.loads((directory / 'browser.json').read_text())
        self.assertEqual(self.contract, manifest['acceptanceHooks'])
        authoring = binding_authoring_prompt(self.plan, self.customer)
        self.assertIn(self.hid, authoring)
        self.assertIn(data_hash(self.contract), authoring)
        manifest['hookDeclarations']['surfaces'][0]['pathPrefix'] = '/other'
        result = execute_binding(manifest, directory, 'browser', self.plan, self.root / 'bad.json', self.context, 10)
        self.assertEqual('ACCEPTANCE_BINDING', result['failureOwner'])

    def test_responsive_dom_uses_same_hook_at_real_mobile_and_desktop_viewports(self):
        from revalidation_fixture import LocalRuntime, create_fixture
        self.server.html += '''<script>if(innerWidth<600){const n=document.createElement('nav');
        const b=document.querySelector('button');b.parentNode.append(n);n.append(b);}</script>'''
        customer, _, _ = create_fixture(self.root / 'owned', good=True)
        (customer / 'frontend/index.html').write_text(self.server.html)
        runtime = LocalRuntime(customer, self.root / 'owned-runtime', {}, 15)
        self.addCleanup(runtime.cleanup)
        runtime.start()
        self.context = ExecutionContext.from_runtime(runtime)
        source = self.source("c.check(true);").replace("visual:{page:async c=>{await c.goto('/page');}}",
            "visual:{page:async c=>{await c.hookContext('ACC-001',async c=>{await c.goto('/page');c.equal(await c.text(c.hook('ACC-001','observable','actor')),'Staff');});await c.validateControl(c.hook('ACC-001'));}}")
        manifest = self.manifest(source)
        manifest['hostValidation'] = validate_on_host(manifest, self.root, self.plan, self.output/'validate', self.context, 15)
        dest = self.output/'visual.json'
        run = execute_binding(manifest, self.root, 'visual', self.plan, dest, self.context, 20)
        self.assertEqual('PASS', run['status'], run)
        result = json.loads(dest.read_text())
        self.assertEqual('PASS', result['status'], result)
        self.assertEqual(3,len(result['checks']))
        self.assertEqual({390,1024,1440},{v['width'] for v in result['viewportSet']})

    def test_native_freeze_reset_browser_composition_keeps_actual_plan(self):
        from browser_acceptance.browser_acceptance import run_browser_acceptance, run_state_isolation
        (self.customer / 'acceptance-hooks.json').write_text(json.dumps(self.declaration))
        directory = self.root / 'bindings'
        directory.mkdir()
        self.module = directory / 'bindings.cjs'
        self.module.write_text(self.source("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
            .replace('cleanState:async c=>{}', "cleanState:async c=>{await c.observe({path:'/page'},r=>c.equal(r.status,200));}"))
        frozen = freeze_bindings(self.module, self.plan, self.root / 'freeze', self.context, 15)
        self.assertEqual('PASS', frozen['status'], frozen)
        paths = []
        for name, value in [('plan', self.plan), ('matrix', {}), ('freeze', {'acceptancePlanHash': data_hash(self.plan)})]:
            path = self.root / (name + '.json')
            path.write_text(json.dumps(value))
            paths.append(path)
        result = run_browser_acceptance(*paths, self.customer, directory / 'browser.json', self.root / 'stage4',
            self.context.urls['frontend'], self.context.urls['backend'],
            state_isolation_manifest_path=directory / 'state.json', runtime_context=self.context, timeout_seconds=20)
        self.assertEqual('PASS', result['stateIsolation']['status'], result)
        self.assertEqual('PASS', result['obligationResults'][0]['status'], result)
        self.assertEqual(1, self.server.mutations)
        wrong = copy.deepcopy(self.plan)
        wrong['acceptanceObligations'][0]['expectedResult'] = 'Changed frozen business truth'
        rejected = run_state_isolation(directory / 'state.json', self.root / 'bad-reset',
                                       plan=wrong, runtime_context=self.context, timeout_seconds=10)
        self.assertEqual('BLOCKED', rejected['status'], rejected)
        self.assertEqual('ACCEPTANCE_BINDING', rejected['failureOwner'])

    def test_repair_style_source_change_preserves_frozen_hook_binding(self):
        source = self.source("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        manifest = self.manifest(source)
        manifest['hostValidation'] = validate_on_host(manifest, self.root, self.plan, self.output/'validate', self.context, 15)
        frozen = data_hash(manifest)
        for index, html in enumerate([self.html('Confirm','first','section'), self.html('Done','second','article')]):
            self.server.mutations = 0
            self.server.html = html
            dest = self.output/('repair-%s.json' % index)
            execution = execute_binding(manifest, self.root, 'browser', self.plan, dest, self.context, 15)
            self.assertEqual('PASS', execution['status'], execution)
            self.assertEqual('PASS', json.loads(dest.read_text())['results'][0]['status'])
            self.assertEqual(frozen,data_hash(manifest))
            self.assertEqual(manifest['bindingSha256'],file_hash(self.module))

    def test_framework_locator_failure_is_not_customer(self):
        script = '''const {chromium}=require('playwright');const h=require(%s);
        (async()=>{const b=await chromium.launch();try{const p=await b.newPage();await p.goto(%s);
        const broken=new Proxy(p,{get:(target,key)=>key==='locator'?()=>({count:async()=>0}):typeof target[key]==='function'?target[key].bind(target):target[key]});
        try{await h.lookup(broken,{hook:%s,obligationId:'ACC-001'},%s,%s,new Set(['ACC-001']),'click');throw Error('unexpected pass');}
        catch(e){if(e.owner!=='FRAMEWORK')throw e;process.stdout.write(e.owner);}}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1)});''' % tuple(json.dumps(v) for v in [str(BB/'hook_lookup.cjs'), self.context.urls['frontend']+'/page', self.hid, self.contract, self.declaration])
        result = subprocess.run(['node','-e',script], text=True, capture_output=True, timeout=30)
        self.assertEqual(0,result.returncode,result.stderr)
        self.assertEqual('FRAMEWORK',result.stdout)

    def test_generated_declaration_failure_reuses_stage2_customer_route(self):
        check = check_generation_hooks(self.customer, self.contract)
        self.assertEqual('FAIL', check['status'])
        findings = stage2_findings({'acceptanceHooks': check}, self.root/'stage2.json')
        self.assertEqual('REPAIR_REQUIRED', route_findings(findings)['status'])
        (self.customer/'acceptance-hooks.json').write_text(json.dumps(self.declaration))
        self.assertEqual('PASS',check_generation_hooks(self.customer,self.contract)['status'])
        wrong = copy.deepcopy(self.declaration)
        wrong['surfaces'][0]['hookId'] = 'model-invented'
        with self.assertRaises(ValueError):
            validate_declarations(self.contract, wrong)

    def test_shared_control_alias_is_exact_hook_identity(self):
        self.server.html = self.server.html.replace('data-testid="%s"' % self.hid,
            'data-acceptance-hooks="other-alias %s"' % self.hid)
        row = self.run_browser("await c.click(c.hook('ACC-001'));await c.expectText(c.hook('ACC-001','observable','count'),'1');")
        self.assertEqual('PASS', row['status'],row)

    def test_equivalent_binding_fixtures_prove_complexity_comparison(self):
        folder = Path(__file__).parent/'fixtures'
        for name in ['selector-before.cjs','selector-after.cjs']:
            with self.subTest(name=name):
                self.server.mutations = 0
                source = (folder/name).read_text() + "\nmodule.exports={browser:{'ACC-001':workflow},validate:{page:async c=>{await c.goto('/page');await c.validateControl({role:'button',name:'Submit'});}}};"
                manifest = self.manifest(source)
                if name == 'selector-before.cjs':
                    del manifest['acceptanceHooks']
                    del manifest['hookDeclarations']
                else:
                    source = (folder/name).read_text() + '\n' + self.source('await workflow(c);')
                    manifest = self.manifest(source)
                output = self.output/name
                manifest['hostValidation'] = validate_on_host(manifest,self.root,self.plan,output/'validate',self.context,15)
                self.assertEqual('PASS',manifest['hostValidation']['status'])
                dest = output/'browser.json'
                execution = execute_binding(manifest,self.root,'browser',self.plan,dest,self.context,15)
                self.assertEqual('PASS',execution['status'],execution)
                row = json.loads(dest.read_text())['results'][0]
                self.assertEqual('PASS',row['status'],row)
                self.assertEqual(1,self.server.mutations)
