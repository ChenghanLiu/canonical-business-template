import { test as base, expect } from 'playwright/test';
import { randomUUID, createHash } from 'node:crypto';
import { writeFile } from 'node:fs/promises';

const receipts = new WeakMap();
let productScreenshots = 0;
let requestSequence = 0;
const methods = { CREATE: ['POST'], READ: ['GET'], UPDATE: ['PUT', 'PATCH'], DELETE: ['DELETE'], ACTION: ['POST', 'PUT', 'PATCH', 'DELETE'] };
async function evidence(info, value) {
  await info.attach('functional', { contentType: 'application/json', body: Buffer.from(JSON.stringify(value)) });
}
function receipt(info, response) {
  const value = receipts.get(response);
  expect(value?.testId, 'Use a real api() response from this test').toBe(info.testId);
  return value;
}
export function requestReceipt(info, response) { return receipt(info, response); }

function safe(value) {
  if (Array.isArray(value)) return value.map(safe);
  if (value && typeof value === 'object') return Object.fromEntries(Object.entries(value).map(([k,v]) =>
    [k, /password|token|authorization|cookie|secret/i.test(k) ? '[REDACTED]' : safe(v)]));
  return value;
}
async function attachHttp(info, value) {
  const raw = Buffer.from(JSON.stringify(value));
  if (raw.length > 8192) {
    const path = info.outputPath(`http-${value.id}.json`);
    await writeFile(path, raw);
    await info.attach('http', { contentType: 'application/json', path });
  } else await info.attach('http', { contentType: 'application/json', body: raw });
  if (raw.length > 8 * 1024 * 1024)
    throw new Error('EVIDENCE_SIZE_LIMIT: HTTP evidence exceeds 8 MiB; complete redacted file retained');
}
export async function api(request, testInfo, method, path, options = {}) {
  const url = new URL(path, process.env.BACKEND_URL).href;
  const credentials = Object.entries(options.headers || {}).find(([key]) => key.toLowerCase() === 'authorization')?.[1];
  const evidence = { id: randomUUID(), sequence: ++requestSequence, request: { method, url, data: safe(options.data),
    authContext: credentials ? createHash('sha256').update(String(credentials)).digest('hex') : null,
    authenticated: Object.entries(options.headers || {}).some(([key, value]) => key.toLowerCase() === 'authorization' && Boolean(value)) } };
  try {
    const response = await request.fetch(url, { ...options, method });
    let body, bodyFormat = 'json';
    try { body = await response.json(); } catch { body = await response.text(); bodyFormat = 'text'; }
    const complete = JSON.stringify(safe(body));
    evidence.response = { status: response.status(), contentType: response.headers()['content-type'] || null,
      body: complete, bodyFormat, bodyPreview: complete.slice(0, 3000), previewTruncated: complete.length > 3000 };
    evidence.completedSequence = ++requestSequence;
    receipts.set(response, { ...evidence, testId: testInfo.testId });
    return response;
  } catch (error) {
    evidence.error = error.message;
    evidence.errorPreview = error.message.slice(0, 1500);
    throw error;
  } finally {
    await attachHttp(testInfo, evidence);
  }
}
export async function operation(info, requirement, operation, response) {
  const r = receipt(info, response);
  expect(methods[operation], 'Known normalized operation').toBeTruthy();
  expect(methods[operation]).toContain(r.request.method);
  expect(response.ok(), 'Operation needs a successful HTTP response').toBe(true);
  await evidence(info, { kind: 'operation', requirement, operation, httpId: r.id });
}
export async function happyPath(info, workflow, responses) {
  const rows = responses.map(r => receipt(info, r));
  expect(new Set(rows.map(r => r.id)).size).toBeGreaterThanOrEqual(2);
  for (const response of responses) expect(response.ok()).toBe(true);
  await evidence(info, { kind: 'happy', workflow, httpIds: rows.map(r => r.id) });
}
export async function rejected(info, workflow, response, expectedStatus) {
  const r = receipt(info, response);
  expect([400, 401, 403, 404, 409, 422, 423]).toContain(expectedStatus);
  expect(response.status(), 'Expected business rejection, not transport/server failure').toBe(expectedStatus);
  await evidence(info, { kind: 'rejection', workflow, expectedStatus, httpId: r.id });
}
export async function roleDenied(info, family, role, response) {
  const r = receipt(info, response);
  expect(r.request.authenticated, 'Send the inappropriate role credentials explicitly').toBe(true);
  expect(response.status()).toBe(403);
  await evidence(info, { kind: 'denial', family, role, httpId: r.id });
}
export async function uiAction(page, info, requirement, operation, hook) {
  expect(methods[operation], 'Known normalized operation').toBeTruthy();
  const control = page.getByTestId(hook);
  await expect(control).toHaveCount(1);
  await expect(control).toBeVisible();
  await expect(control).toBeEnabled();
  expect(await control.evaluate(el => el.matches('button, a[href], input[type="submit"], input[type="button"], [role="button"]')),
    'Action hook must target a control, not a heading').toBe(true);
  await evidence(info, { kind: 'ui-action', requirement, operation, hook, visible: true, enabled: true, actionable: true });
  return control;
}
export async function uiMutation(page, info, requirement, operation, hook, method, path) {
  const control = await uiAction(page, info, requirement, operation, hook);
  expect(methods[operation]).toContain(method);
  const [response] = await Promise.all([
    page.waitForResponse(r => new URL(r.url()).pathname === path && r.request().method() === method),
    control.click()
  ]);
  expect(response.ok()).toBe(true);
  await evidence(info, { kind: 'ui-mutation', requirement, operation, hook,
    request: { method, url: response.url() }, response: { status: response.status() } });
  return response;
}
export async function roleNavigation(page, info, role, visible, hidden) {
  expect(visible.length).toBeGreaterThan(0);
  for (const hook of visible) await expect(page.getByTestId(hook)).toBeVisible();
  for (const hook of hidden) await expect(page.getByTestId(hook)).toBeHidden();
  await evidence(info, { kind: 'ui-role', role, visible, hidden });
}
export const test = base;
export const browserTest = base.extend({
  diagnostics: [async ({ page }, use, testInfo) => {
    const consoleErrors = [], failedRequests = [], responseFailures = [];
    page.on('console', event => { if (event.type() === 'error') consoleErrors.push(event.text().slice(0, 500)); });
    page.on('pageerror', error => consoleErrors.push(error.message.slice(0, 500)));
    page.on('requestfailed', request => failedRequests.push({ url: request.url(), error: request.failure()?.errorText }));
    page.on('response', response => { if (response.status() >= 400) responseFailures.push({ url: response.url(), status: response.status() }); });
    let diagnosticFailure = false;
    try {
      await use();
      if (testInfo.project.name === 'browser') {
        expect(consoleErrors, 'Fatal browser console/page errors').toEqual([]);
        expect(failedRequests, 'Failed browser requests').toEqual([]);
        expect(responseFailures.filter(r => r.status >= 500), 'Backend response failures').toEqual([]);
        if (process.env.PRODUCT_SANITY === '1') {
          const images = await page.locator('img[src]').evaluateAll(async elements => {
            const images = elements.filter(image => {
              const rect = image.getBoundingClientRect();
              return rect.width > 0 && rect.height > 0 && rect.bottom > 0 && rect.top < innerHeight;
            });
            await Promise.all(images.map(image => image.decode().catch(() => {})));
            return images.map(image => ({ src: image.getAttribute('src'), loaded: image.complete && image.naturalWidth > 0 }));
          });
          expect(images.filter(image => !image.loaded), 'Rendered images must load after finishing').toEqual([]);
        }
        if (process.env.PRODUCT_SCREENSHOTS === '1' && !page.isClosed() && productScreenshots < 6) {
          productScreenshots++;
          await testInfo.attach('product-screenshot', { contentType: 'image/png', body: await page.screenshot({ fullPage: true }) });
          await testInfo.attach('product-diagnostics', { contentType: 'application/json', body: Buffer.from(JSON.stringify({
            url: page.url(), consoleErrors, failedRequests, responseFailures
          })) });
        }
      }
    } catch (error) { diagnosticFailure = true; throw error; }
    finally {
      if (testInfo.project.name === 'browser' && (diagnosticFailure || testInfo.status !== testInfo.expectedStatus)) {
        await testInfo.attach('browser-diagnostics', { contentType: 'application/json', body: Buffer.from(JSON.stringify({
          url: page.url(), consoleErrors, failedRequests, responseFailures
        })) });
        if (!page.isClosed()) await testInfo.attach('failure-screenshot', {
          contentType: 'image/png', body: await page.screenshot({ fullPage: true })
        });
      }
    }
  }, { auto: true }]
});
export { expect };
