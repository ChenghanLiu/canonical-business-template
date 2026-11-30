// Static login-shell check only; does not claim served backend integration.
import assert from 'node:assert/strict';
import http from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from '../starter/frontend/node_modules/playwright/index.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dist = path.join(root, 'starter/frontend/dist');
const output = path.resolve(process.argv[2] || path.join(root, 'validation/starter-ui'));
await fs.mkdir(output, { recursive: true });
const server = http.createServer(async (request, response) => {
  try {
    const route = new URL(request.url, 'http://localhost').pathname;
    const relative = route.startsWith('/assets/') ? route.slice(1) : 'index.html';
    const target = path.resolve(dist, relative);
    assert(target.startsWith(dist + path.sep));
    const data = await fs.readFile(target);
    response.writeHead(200, { 'Content-Type': target.endsWith('.js') ? 'text/javascript' : target.endsWith('.css') ? 'text/css' : 'text/html' });
    response.end(data);
  } catch { response.writeHead(404); response.end(); }
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
let browser;
try {
  browser = await chromium.launch();
  const results = [];
  for (const [name, width, height] of [['desktop', 1440, 900], ['mobile', 390, 844]]) {
    const page = await browser.newPage({ viewport: { width, height } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', event => { if (event.type() === 'error') errors.push(event.text()); });
    await page.goto(`http://127.0.0.1:${server.address().port}/login`);
    await page.getByTestId('login-submit').waitFor({ state: 'visible' });
    await fs.writeFile(path.join(output, name + '.html'), await page.content());
    await page.screenshot({ path: path.join(output, name + '.png'), fullPage: true });
    assert.equal(await page.getByTestId('login-username').evaluate(el => el.tagName), 'INPUT');
    assert.equal(await page.getByTestId('login-password').getAttribute('type'), 'password');
    await page.getByTestId('login-username').fill('user');
    await page.getByTestId('login-password').fill('user123');
    assert.equal(await page.getByTestId('login-username').inputValue(), 'user');
    const bounds = await page.getByTestId('login-submit').boundingBox();
    assert(bounds.width > 50 && bounds.height > 20 && bounds.y + bounds.height < height);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
    assert.deepEqual(errors, []);
    results.push({ name, width, height, ok: true });
    await page.close();
  }
  await fs.writeFile(path.join(output, 'result.json'), JSON.stringify(results, null, 2) + '\n');
  console.log(JSON.stringify(results));
} finally {
  if (browser) await browser.close();
  await new Promise(resolve => server.close(resolve));
}
