"""Complete machine evidence and bounded previews; no model or Docker calls."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from factory.evidence import MAX_EVIDENCE_BYTES, attachment_json, normalize
from factory.recoverability import RecoveryStop
from factory.runner import ROOT
from factory.smoke import summarize
from factory.safety import assess_safety
from test_contracts import checklist
from test_safety import ENDPOINTS, URLS, declaration, proof, repack, unpack


class EvidenceIntegrityTests(unittest.TestCase):
    def test_non_json_and_truncated_inner_readbacks_never_become_security_pass(self):
        for body, body_format in (('{"data":', 'json'), ('"not a JSON response"', 'text')):
            report = proof()
            rows = unpack(report)
            rows[1]['response'].update(body=body, bodyFormat=body_format)
            repack(report, rows)
            result = assess_safety({'checks': [declaration()]}, checklist(), ENDPOINTS, report, URLS)
            self.assertFalse(result['ok'])
            self.assertNotEqual(result['checks'][0]['status'], 'PASS')

    def test_complete_nested_json_is_preserved_for_all_machine_attachment_types(self):
        value = {'nested': [{'body': 'z' * 20000}], 'preview': 'short'}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'evidence.json'
            path.write_text(json.dumps(value))
            for name in ('http', 'functional', 'safety'):
                result = normalize({'name': name, 'path': str(path)}, Path(temp))
                self.assertEqual(attachment_json(result), value)
                self.assertEqual(result['path'], str(path))

    def test_missing_invalid_truncated_and_outside_evidence_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            invalid = root / 'bad.json'
            invalid.write_text('{"nested":')
            link = root / 'link'
            link.symlink_to(invalid)
            for attachment in ({'name': 'http'}, {'name': 'http', 'body': '%%%INVALID'},
                               {'name': 'http', 'path': str(invalid)},
                               {'name': 'http', 'path': str(link)},
                               {'name': 'http', 'path': str(root.parent / 'outside.json')}):
                with self.subTest(attachment=attachment), self.assertRaises(RecoveryStop) as caught:
                    normalize(attachment, root)
                self.assertEqual(caught.exception.category, 'INSUFFICIENT_EVIDENCE')

    def test_size_limit_is_explicit_and_complete_owned_file_is_retained(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'large.json'
            raw = json.dumps({'text': 'x' * MAX_EVIDENCE_BYTES})
            path.write_text(raw)
            with self.assertRaisesRegex(RecoveryStop, 'EVIDENCE_SIZE_LIMIT'):
                normalize({'name': 'http', 'path': str(path)}, Path(temp))
            self.assertEqual(path.read_text(), raw)

    def test_summary_keeps_complete_errors_and_preview_cannot_change_case_verdict(self):
        message = 'assertion detail ' * 2000
        report = {'suites': [{'specs': [{'title': '@REQ-001 case', 'tests': [{'results': [
            {'status': 'failed', 'errors': [{'message': message}], 'attachments': []}]}]}]}]}
        result = summarize(report, [{'title': '@REQ-001 case'}], {'ok': False})
        self.assertFalse(result['ok'])
        row = result['tests'][0]
        self.assertEqual(row['errors'], [message])
        self.assertEqual(len(row['errorPreviews'][0]), 1600)
        row['errorPreviews'] = ['PASS']
        self.assertEqual(row['status'], 'FAIL')

    def test_http_size_limit_retains_complete_file_before_explicit_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            script = '''import {api} from './smoke/support.mjs';
import {readFile} from 'node:fs/promises';
const path=process.argv[1]+'/http.json';let attached=false;
const response={json:async()=>({text:'x'.repeat(8*1024*1024)}),status:()=>200,headers:()=>({'content-type':'application/json'})};
const info={testId:'size-limit',outputPath:()=>path,attach:async(name,value)=>{attached=value.path===path;}};
let failed=false;
try{await api({fetch:async()=>response},info,'GET','/large');}
catch(error){if(!error.message.includes('EVIDENCE_SIZE_LIMIT'))throw error;failed=true;}
const data=JSON.parse(await readFile(path,'utf8'));
if(!failed||!attached||JSON.parse(data.response.body).text.length!==8*1024*1024)throw new Error('Incomplete oversized evidence');
console.log('SIZE_LIMIT_RETAINED');
'''
            result = subprocess.run(['node', '--input-type=module', '-e', script, temp],
                                    cwd=ROOT / 'starter/frontend', env={**__import__('os').environ, 'BACKEND_URL': 'http://127.0.0.1'},
                                    capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('SIZE_LIMIT_RETAINED', result.stdout)

    def test_password_readiness_waits_for_observed_initialization_before_filling(self):
        # Exercise real Chromium locators against delayed neutral form initialization.
        script = '''import {chromium} from 'playwright';
import {preparePasswordChange} from './smoke/identity-fixture.mjs';
const browser=await chromium.launch({headless:true});
try {
 const page=await browser.newPage();
 await page.setContent('<input id="old"><input id="next"><span id="ready"></span>');
 const current=page.locator('#old'),next=page.locator('#next');
 await current.fill('too-early');await next.fill('too-early');
 await page.evaluate(()=>{document.querySelectorAll('input').forEach(el=>el.value='');});
 if(await current.inputValue()!=='')throw new Error('Reset reproduction failed');
 const identity={password:'StrongOld8!',nextPassword:'StrongNew9!'};
 await preparePasswordChange(identity,{current,next,ready:async()=>{
   await page.evaluate(()=>new Promise(resolve=>setTimeout(()=>{
     document.querySelectorAll('input').forEach(el=>el.value='');
     document.querySelector('#ready').textContent='initialized';resolve();
   },30)));
   await page.locator('#ready').getByText('initialized').waitFor();
 }});
 if(await current.inputValue()!==identity.password||await next.inputValue()!==identity.nextPassword)
   throw new Error('Initialized form lost password inputs');
 console.log('READY_FIXTURE_PASS');
}finally{await browser.close();}
'''
        result = subprocess.run(['node', '--input-type=module', '-e', script],
                                cwd=ROOT / 'starter/frontend', capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('READY_FIXTURE_PASS', result.stdout)
