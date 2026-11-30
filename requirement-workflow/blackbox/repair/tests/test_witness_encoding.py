"""Characterize the historical synthetic witness without touching its artifacts."""
import json
import subprocess
import unittest


class WitnessEncodingTests(unittest.TestCase):
    def test_intercepted_fixture_encoding_is_independent_of_customer_backend(self):
        script = r'''
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({headless:true});
  const rows = [];
  try {
    for (const contentType of ['text/html', 'text/html; charset=utf-8']) {
      const page = await browser.newPage();
      let intercepted = 0;
      const label = '\u4fdd\u5b58';
      await page.route('http://synthetic.invalid/**', route => {
        intercepted++;
        return route.fulfill({contentType, body:`<button>${label}</button>`});
      });
      await page.goto('http://synthetic.invalid/');
      rows.push({contentType, intercepted,
        charset:await page.evaluate(() => document.characterSet),
        actual:await page.locator('button').innerText(),
        exactCount:await page.getByRole('button',{name:label,exact:true}).count()});
      await page.close();
    }
  } finally { await browser.close(); }
  process.stdout.write(JSON.stringify(rows));
})().catch(error => { console.error(error); process.exit(1); });
'''
        completed = subprocess.run(['node', '-e', script], text=True, capture_output=True, timeout=60)
        self.assertEqual(0, completed.returncode, completed.stderr)
        broken, valid = json.loads(completed.stdout)
        self.assertEqual('windows-1252', broken['charset'])
        self.assertEqual(0, broken['exactCount'])
        self.assertEqual('UTF-8', valid['charset'])
        self.assertEqual(1, valid['exactCount'])
        self.assertNotEqual(broken['actual'], valid['actual'])
        self.assertEqual([1, 1], [broken['intercepted'], valid['intercepted']])
        # Only the generated fixture's response encoding changes. No customer
        # backend or host selector behavior is altered to make the witness pass.
