"""Real module isolation and cached Chromium; no provider, npm, Docker or downloads."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory import browser_toolchain as tool
from factory.recoverability import RecoveryStop, decision
from factory.runner import ROOT, copy_starter, run
from factory.smoke import PlaywrightSmoke


class BrowserOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def customer(self, version=None, failure=False):
        source = copy_starter(self.root / 'source')
        frontend = source / 'frontend'
        for p in (frontend / 'smoke').glob('*.spec.mjs'):
            p.unlink()
        manifest = {'name': 'controlled-customer', 'type': 'module'}
        if version:
            manifest['devDependencies'] = {'playwright': version}
            pkg = frontend / 'node_modules/playwright'
            pkg.mkdir(parents=True)
            (pkg / 'package.json').write_text(json.dumps({'name': 'playwright', 'version': version,
                'exports': {'.': './poison.js', './test': './poison.js'}}))
            (pkg / 'poison.js').write_text('throw new Error("CUSTOMER PLAYWRIGHT MUST NOT EXECUTE");')
        (frontend / 'package.json').write_text(json.dumps(manifest))
        (frontend / 'package-lock.json').write_text(json.dumps({'customerLockMustRemain': version}))
        (frontend / 'smoke/playwright.config.mjs').write_text('''
import {defineConfig} from 'playwright/test';
import {createRequire} from 'node:module';
const r=createRequire(import.meta.url);
if(r('playwright/package.json').version!=='1.63.0')throw new Error('Wrong config import');
export default defineConfig({testDir:'.',workers:1,retries:0,timeout:5000,
reporter:[['json',{outputFile:process.env.SMOKE_REPORT}]],outputDir:process.env.SMOKE_OUTPUT,
projects:[{name:'api',testMatch:'**/*.api.spec.mjs'},{name:'browser',testMatch:'**/*.browser.spec.mjs'}]});
''')
        (frontend / 'smoke/owned.api.spec.mjs').write_text('''
import {test,expect} from 'playwright/test';
import {createRequire} from 'node:module';
test('@REQ-001 Factory module ownership',()=>{
const r=createRequire(import.meta.url);
expect(r('playwright/package.json').version).toBe('1.63.0');
expect(r('playwright-core/package.json').version).toBe('1.63.0');
expect(r.resolve('playwright')).not.toContain('/source/');
});
''')
        (frontend / 'smoke/owned.browser.spec.mjs').write_text('''
import {test,expect} from 'playwright/test';
test('@REQ-001 real page assertion',async({page})=>{
await page.setContent('<button>Ready</button>');
expect(await page.locator('button').textContent()).toBe(''' + repr('Wrong' if failure else 'Ready') + ''');
});
''')
        return source

    def snapshot(self, source):
        return {str(p.relative_to(source)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in source.rglob('*') if p.is_file()}

    def exercise(self, version):
        source = self.customer(version)
        before = self.snapshot(source)
        smoke = PlaywrightSmoke(source)
        suites = smoke.discover(self.root / 'discovery')
        for layer in ('api', 'browser'):
            result = smoke.run(layer, suites[layer], {'backend': 'http://127.0.0.1:1',
                               'frontend': 'http://127.0.0.1:1'}, self.root / layer)
            self.assertTrue(result['ok'], result)
            facts = json.loads(json.loads((self.root / layer / 'browser-toolchain.json').read_text())['stdout'])
            self.assertEqual((facts['version'], facts['revision']), ('1.63.0', '1243'))
            self.assertTrue(all(str(tool.TOOLCHAIN) in p for p in facts['modules'].values()))
            execution = json.loads((self.root / layer / 'command.json').read_text())
            self.assertEqual(execution['command'][:2], ['node', str(tool.CLI)])
            report = json.loads((self.root / layer / 'playwright.json').read_text())
            self.assertEqual(report['config']['version'], '1.63.0')
        self.assertEqual(before, self.snapshot(source))

    def test_customer_151_cannot_override_config_tests_core_or_cli(self):
        self.exercise('1.51.1')

    def test_customer_163_remains_compatible_without_dependency_mutation(self):
        self.exercise('1.63.0')

    def test_customer_without_playwright_or_frontend_framework_is_supported(self):
        self.exercise(None)

    def test_shared_browser_cache_and_bounded_real_launch(self):
        cache = tool.environment()['PLAYWRIGHT_BROWSERS_PATH']
        self.assertNotIn(str(self.root), cache)
        facts = json.loads(tool.ready(self.root / 'ready.json', launch=True)['stdout'])
        self.assertEqual(facts['cache'], cache)
        self.assertEqual(facts['launch'], 'PASS')
        self.assertTrue(Path(facts['executable']).is_file())

    def test_pinned_manifest_and_lock(self):
        package = json.loads((tool.TOOLCHAIN / 'package.json').read_text())
        lock = json.loads((tool.TOOLCHAIN / 'package-lock.json').read_text())
        self.assertEqual(package['devDependencies']['playwright'], '1.63.0')
        self.assertEqual(lock['packages']['']['devDependencies']['playwright'], '1.63.0')
        self.assertEqual(lock['packages']['node_modules/playwright-core']['version'], '1.63.0')

    def test_missing_browser_preflight_stops_before_builder_or_fixer(self):
        builder, fixer = Mock(usage=[]), Mock(usage=[])
        cache = self.root / 'empty-browser-cache'
        cache.mkdir()
        with patch.dict(os.environ, {'PLAYWRIGHT_BROWSERS_PATH': str(cache)}), patch('factory.runner.checked'):
            result = run(ROOT / 'tests/fixtures/requirements.md', self.root / 'run', builder, fixer=fixer)
        self.assertEqual(result['repairRounds'], 0)
        self.assertEqual(result['finalBlocker']['category'], 'ENVIRONMENT_FAILURE')
        self.assertEqual(result['finalBlocker']['stage'], 'preflight')
        self.assertFalse(result['finalBlocker']['fixerEligible'])
        builder.build.assert_not_called()
        fixer.fix.assert_not_called()
        self.assertEqual(list(cache.iterdir()), [])  # No automatic download.

    def test_browser_run_rechecks_cache_without_running_acceptance(self):
        source = self.customer()
        smoke = PlaywrightSmoke(source)
        suites = smoke.discover(self.root / 'discovery')
        with patch.dict(os.environ, {'PLAYWRIGHT_BROWSERS_PATH': str(self.root / 'missing')}):
            with self.assertRaises(RecoveryStop) as raised:
                smoke.run('browser', suites['browser'], {}, self.root / 'browser')
        self.assertEqual(raised.exception.category, 'ENVIRONMENT_FAILURE')
        self.assertFalse((self.root / 'browser/command.json').exists())

    def test_real_page_failure_still_reaches_generic_gate(self):
        source = self.customer(failure=True)
        smoke = PlaywrightSmoke(source)
        suites = smoke.discover(self.root / 'discovery')
        value = smoke.run('browser', suites['browser'], {'backend': '', 'frontend': ''}, self.root / 'browser')
        self.assertFalse(value['ok'])
        self.assertTrue(value['tests'][0]['executed'])
        gate = decision(source, self.root, 'browser', value, 2)
        self.assertTrue(gate['fixerEligible'])
        self.assertEqual(gate['executionTrust'], 'TRUSTED')

    def test_launch_infrastructure_failure_is_not_page_assertion(self):
        for text, category in [("browserType.launch: Executable doesn't exist at /missing", 'ENVIRONMENT_FAILURE'),
                               ('browserType.launch: Host system is missing dependencies', 'ENVIRONMENT_FAILURE'),
                               ('browserType.launch: unexplained failure', 'UNKNOWN')]:
            report = {'suites': [{'specs': [{'tests': [{'results': [{'errors': [{'message': text}]}]}]}]}]}
            with self.assertRaises(RecoveryStop) as raised:
                tool.check_launch_errors(report, self.root / 'receipt.json')
            self.assertEqual(raised.exception.category, category)
        tool.check_launch_errors({'errors': [{'message': 'expect(locator).toBeVisible failed'}]}, 'receipt.json')

    def test_customer_resolution_boundary_inside_smoke_is_rejected(self):
        source = self.customer()
        (source / 'frontend/smoke/package.json').write_text('{}')
        with self.assertRaises(RecoveryStop) as raised:
            PlaywrightSmoke(source).discover(self.root / 'discovery')
        self.assertEqual(raised.exception.category, 'INTEGRITY_FAILURE')

    def test_customer_local_browser_cache_is_not_accepted(self):
        source = self.customer()
        with patch.dict(os.environ, {'PLAYWRIGHT_BROWSERS_PATH': str(source / 'browser-cache')}):
            with self.assertRaises(RecoveryStop) as raised:
                PlaywrightSmoke(source).discover(self.root / 'discovery')
        self.assertEqual(raised.exception.category, 'ENVIRONMENT_FAILURE')
        self.assertFalse((source / 'browser-cache').exists())

    def test_custom_browser_configuration_cannot_bypass_owned_chromium(self):
        source = self.customer()
        config = source / 'frontend/smoke/playwright.config.mjs'
        original = config.read_text()
        for index, use in enumerate(["{launchOptions:{executablePath:'/customer/browser'}}",
                                     "{channel:'chrome'}", "{browserName:'webkit'}",
                                     "{connectOptions:{wsEndpoint:'ws://127.0.0.1:1'}}"]):
            config.write_text(original.replace("testDir:'.'", "use:" + use + ",testDir:'.'"))
            with self.assertRaises(RecoveryStop) as raised:
                PlaywrightSmoke(source).discover(self.root / f'discovery-{index}')
            self.assertEqual(raised.exception.category, 'INTEGRITY_FAILURE')
        for index, directory in enumerate(['..', str(source / 'frontend/smoke')]):
            config.write_text(original.replace("testDir:'.'", 'testDir:' + json.dumps(directory)))
            with self.assertRaises(RecoveryStop) as raised:
                PlaywrightSmoke(source).discover(self.root / f'outside-{index}')
            self.assertEqual(raised.exception.category, 'INTEGRITY_FAILURE')


if __name__ == '__main__':
    unittest.main()
