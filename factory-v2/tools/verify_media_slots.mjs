// Built frontend + ordinary customer-owned Playwright assertions. Desktop only.
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { preview } from '../starter/frontend/node_modules/vite/dist/node/index.js';
import { chromium } from '../starter/frontend/node_modules/playwright/index.mjs';

let text = '';
for await (const chunk of process.stdin) text += chunk;
const input = JSON.parse(text);
await fs.mkdir(input.output, { recursive: true });
if (input.backendUrl) {
  const backend = new URL(input.backendUrl);
  assert.ok(['http:', 'https:'].includes(backend.protocol) &&
    ['127.0.0.1', 'localhost', '[::1]'].includes(backend.hostname) && !backend.username && !backend.password,
    'Explicit owned loopback backend required');
}
const server = await preview({ root: input.frontend, configFile: false,
  preview: { host: '127.0.0.1', port: 0, open: false,
    proxy: input.backendUrl ? { '/api': { target: input.backendUrl, changeOrigin: true } } : undefined } });
let browser;
const errors = [], network = [], captures = [], observed = new Set();
const key = slot => slot.kind === 'hero' ? slot.key : JSON.stringify([slot.type, String(slot.id)]);
try {
  browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  page.on('requestfailed', request => errors.push(request.url() + ': ' + request.failure()?.errorText));
  page.on('response', response => { network.push({ url: response.url(), status: response.status() });
    if (response.status() >= 400) errors.push(response.url() + ': HTTP ' + response.status()); });
  const frontendUrl = 'http://127.0.0.1:' + server.httpServer.address().port;
  const inspectMedia = async () => {
    assert.deepEqual(page.viewportSize(), { width: 1440, height: 900 }, 'Desktop-only media check');
    assert.ok(captures.length < 6, 'Small bounded desktop capture set');
    for (const slot of input.bindings) {
      const name = key(slot), attribute = slot.kind === 'hero' ? 'data-media-slot' : 'data-media-entity';
      const selector = `[${attribute}]`;
      for (const node of await page.locator(selector).all()) {
        if (await node.getAttribute(attribute) !== name || !await node.isVisible()) continue;
        const image = node.locator('img');
        assert.equal(await image.count(), 1, 'Requested slot must actually render: ' + name);
        await node.scrollIntoViewIfNeeded();
        await image.evaluate(img => img.decode());
        assert.equal(await image.getAttribute('src'), slot.media.localPath);
        const asset = input.assets.find(item => '/' + item.localPath.slice('public/'.length) === slot.media.localPath);
        assert.ok(asset, 'Binding provenance required');
        const response = await page.request.get(frontendUrl + slot.media.localPath);
        assert.equal(response.status(), 200);
        assert.equal(crypto.createHash('sha256').update(await response.body()).digest('hex'), asset.sha256);
        const geometry = await image.evaluate(img => ({ width: img.getBoundingClientRect().width,
          height: img.getBoundingClientRect().height, naturalWidth: img.naturalWidth, naturalHeight: img.naturalHeight }));
        assert.ok(geometry.width > 0 && geometry.height > 0);
        assert.equal(geometry.naturalWidth, asset.width); assert.equal(geometry.naturalHeight, asset.height);
        assert.ok(await node.locator('a[href="/assets/product/completion/credits.html"]').count(), 'Honest disclosure/credit link');
        observed.add(slot.kind + ':' + name);
      }
    }
    const screenshot = path.join(input.output, 'desktop-' + (captures.length + 1) + '.png');
    await page.screenshot({ path: screenshot, fullPage: true });
    captures.push({ screenshot, url: page.url(), viewport: { width: 1440, height: 900 } });
  };
  const { verifyDesktop } = await import(pathToFileURL(input.smoke).href);
  assert.equal(typeof verifyDesktop, 'function', 'Export a normal verifyDesktop(page, context) function');
  const actions = await verifyDesktop(page, { frontendUrl, backendUrl: input.backendUrl,
    output: input.output, inspectMedia });
  assert.deepEqual(page.viewportSize(), { width: 1440, height: 900 });
  if (!captures.length) await inspectMedia();
  for (const slot of input.bindings) {
    const name = key(slot);
    assert.ok(observed.has(slot.kind + ':' + name), 'No rendered evidence for ' + name);
    assert.ok((actions?.[slot.kind === 'hero' ? 'heroActions' : 'entityActions'] || []).includes(name),
      'Existing CTA/entity action must be exercised: ' + name);
  }
  assert.deepEqual(errors, []);
  const result = { ok: true, viewport: { width: 1440, height: 900 }, observed: [...observed],
    actions, errors, network, captures, providerInvocations: 0 };
  await fs.writeFile(path.join(input.output, 'result.json'), JSON.stringify(result, null, 2) + '\n');
  console.log(JSON.stringify(result));
} catch (error) {
  await fs.writeFile(path.join(input.output, 'result.json'), JSON.stringify({ ok: false,
    error: error.stack, errors, network, captures, observed: [...observed] }, null, 2) + '\n');
  throw error;
} finally {
  await browser?.close();
  await new Promise((resolve, reject) => server.httpServer.close(error => error ? reject(error) : resolve()));
}
