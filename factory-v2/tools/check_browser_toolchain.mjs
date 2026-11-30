// Metadata and bounded blank-browser probe; never installs packages or browsers.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../starter/frontend');
const read = p => JSON.parse(fs.readFileSync(p, 'utf8'));
let browser;
const facts = { version: '1.63.0', revision: '1243', root };
try {
  const manifest = read(path.join(root, 'package.json'));
  const lock = read(path.join(root, 'package-lock.json'));
  if (manifest.devDependencies.playwright !== facts.version ||
      lock.packages[''].devDependencies.playwright !== facts.version)
    throw new Error('Factory Playwright declaration must be pinned');
  for (const name of ['playwright', 'playwright-core']) {
    const pkg = path.join(root, 'node_modules', name);
    if (fs.realpathSync(pkg) !== pkg || read(path.join(pkg, 'package.json')).version !== facts.version ||
        lock.packages['node_modules/' + name].version !== facts.version)
      throw new Error('Factory Playwright installation/version mismatch: ' + name);
  }
  const req = createRequire(path.join(root, 'package.json'));
  facts.cli = path.join(root, 'node_modules/playwright/cli.js');
  fs.accessSync(facts.cli, fs.constants.R_OK);
  const from = process.argv.find(a => a.startsWith('--from='));
  const resolver = from ? createRequire(path.resolve(from.slice(7))) : req;
  facts.modules = Object.fromEntries(['playwright', 'playwright/test', 'playwright-core'].map(name => {
    const actual = resolver.resolve(name);
    if (actual !== req.resolve(name)) throw new Error('Non-Factory module resolution: ' + name);
    return [name, actual];
  }));
  const core = path.join(root, 'node_modules/playwright-core');
  const revision = read(path.join(core, 'browsers.json')).browsers.find(b => b.name === 'chromium-headless-shell');
  if (revision.revision !== facts.revision) throw new Error('Factory Chromium revision mismatch');
  facts.executable = req('playwright').chromium.executablePath();
  facts.cache = process.env.PLAYWRIGHT_BROWSERS_PATH;
  fs.accessSync(facts.executable, fs.constants.X_OK);
  if (process.argv.includes('--launch')) {
    browser = await req('playwright').chromium.launch({ headless: true, timeout: 5000 });
    await browser.close();
    browser = undefined;
    facts.launch = 'PASS';
  }
  console.log(JSON.stringify({ ok: true, ...facts }));
} catch (e) {
  console.log(JSON.stringify({ ok: false, ...facts, error: e.message }));
  process.exitCode = 1;
} finally {
  if (browser) await browser.close();
}
