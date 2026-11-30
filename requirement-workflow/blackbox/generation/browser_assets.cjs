'use strict';
// No source-page network escapes this relay; Python owns DNS/TLS and byte limits.
const readline = require('node:readline');
const {chromium} = require('playwright');
const input = readline.createInterface({input: process.stdin});
const pending = new Map();
let sequence = 0;
let browser;
const send = value => process.stdout.write(JSON.stringify(value) + '\n');
const blocked = (code, reason) => Object.assign(new Error(reason), {code});
const fetchResource = (url, resourceType) => new Promise((resolve, reject) => {
  const id = ++sequence;
  pending.set(id, {resolve, reject});
  send({type: 'fetch', id, url, resourceType});
});
process.on('SIGTERM', async () => {
  try { if (browser) await browser.close(); } finally { process.exit(143); }
});

async function acquire(request) {
  const deadline = Date.now() + request.timeoutMs;
  const remaining = () => {
    const value = deadline - Date.now();
    if (value <= 0) throw blocked('TIMEOUT', 'Browser acquisition deadline exceeded.');
    return value;
  };
  const images = new Map();
  const failures = [];
  browser = await chromium.launch({headless: true, timeout: remaining(),
    args: ['--disable-background-networking', '--disable-quic', '--host-resolver-rules=MAP * ~NOTFOUND']});
  const context = await browser.newContext({javaScriptEnabled: false, serviceWorkers: 'block',
    acceptDownloads: false, deviceScaleFactor: 1, viewport: {width: 1440, height: 1000}});
  await context.routeWebSocket('**/*', route => route.close());
  await context.route('**/*', async route => {
    const req = route.request();
    try {
      if (!['document', 'image', 'stylesheet'].includes(req.resourceType()) || req.method() !== 'GET' ||
          (req.resourceType() === 'document' && (req.frame().parentFrame() || new URL(req.url()).href !== new URL(request.sourceUrl).href))) {
        await route.abort(); return;
      }
      const value = await fetchResource(req.url(), req.resourceType());
      if (value.image) images.set(req.url(), value.image);
      await route.fulfill({status: 200, contentType: value.mimeType, body: Buffer.from(value.body, 'base64')});
    } catch (error) {
      failures.push(String(error.message).slice(0, 512));
      await route.abort().catch(() => {});
    }
  });
  const page = await context.newPage();
  page.on('download', download => download.cancel());
  const response = await page.goto(request.sourceUrl, {waitUntil: 'load', timeout: remaining()});
  if (new URL(page.url()).href !== new URL(request.sourceUrl).href || !response || response.status() !== 200)
    throw blocked('NAVIGATION_BLOCKED', 'Authorized source document did not load.');
  const contentType = response.headers()['content-type']?.split(';')[0];
  const imageDocument = ['image/png', 'image/jpeg', 'image/webp'].includes(contentType);
  const target = request.target || {};
  if (!imageDocument && !target.selector && !target.imageUrl)
    throw blocked('TARGET_IDENTITY_MISSING', 'HTML capture requires an exact image URL or declared img selector.');
  const expectedUrl = target.imageUrl ? new URL(target.imageUrl).href : imageDocument ? new URL(request.sourceUrl).href : null;
  const matches = await page.evaluate(({selector, expectedUrl}) => {
    const all = Array.from(document.querySelectorAll('img'));
    const selected = selector ? Array.from(document.querySelectorAll(selector)) : all;
    if (selected.some(node => node.tagName !== 'IMG')) return {invalid: true, indexes: []};
    return {indexes: selected.filter(node => !expectedUrl || node.currentSrc === expectedUrl || node.src === expectedUrl).map(node => all.indexOf(node))};
  }, {selector: target.selector, expectedUrl});
  if (matches.invalid) throw blocked('INVALID_TARGET', 'Declared selector includes content other than img.');
  if (matches.indexes.length !== 1)
    throw blocked(matches.indexes.length ? 'AMBIGUOUS_TARGET' : 'TARGET_NOT_FOUND', 'Target identity must resolve to exactly one image.');
  const image = page.locator('img').nth(matches.indexes[0]);
  await image.waitFor({state: 'visible', timeout: remaining()});
  await image.scrollIntoViewIfNeeded({timeout: remaining()});
  await page.waitForFunction(index => {
    const image = document.querySelectorAll('img')[index];
    return image && image.complete && image.naturalWidth >= 16 && image.naturalHeight >= 16;
  }, matches.indexes[0], {timeout: Math.min(3000, remaining())});

  const inspect = () => image.evaluate(node => {
    const rect = node.getBoundingClientRect();
    const parents = [];
    for (let p = node; p; p = p.parentElement) parents.push(p);
    const effects = parents.some(p => {
      const s = getComputedStyle(p);
      return s.opacity !== '1' || s.visibility !== 'visible' || s.filter !== 'none' ||
        s.transform !== 'none' || s.clipPath !== 'none' || s.mixBlendMode !== 'normal' || s.maskImage !== 'none';
    });
    const own = getComputedStyle(node);
    const clipped = parents.slice(1).some(p => {
      const s = getComputedStyle(p), r = p.getBoundingClientRect();
      return (s.overflowX !== 'visible' && (rect.left < r.left || rect.right > r.right)) ||
        (s.overflowY !== 'visible' && (rect.top < r.top || rect.bottom > r.bottom));
    });
    const substituted = !['normal', 'none'].includes(own.content) || own.backgroundImage !== 'none';
    const frame = ['paddingTop','paddingRight','paddingBottom','paddingLeft','borderTopWidth',
      'borderRightWidth','borderBottomWidth','borderLeftWidth'].some(key => parseFloat(own[key]) !== 0);
    const overlap = Array.from(document.querySelectorAll('body *')).some(other => {
      if (parents.includes(other) || other === node) return false;
      const r = other.getBoundingClientRect(), s = getComputedStyle(other);
      return s.visibility === 'visible' && s.display !== 'none' && s.opacity !== '0' && r.width > 0 && r.height > 0 &&
        r.left < rect.right && r.right > rect.left && r.top < rect.bottom && r.bottom > rect.top;
    });
    const pseudo = parents.some(p => ['::before', '::after'].some(name => {
      const s = getComputedStyle(p, name);
      return !['none','normal','""'].includes(s.content) && s.display !== 'none';
    }));
    return {currentSrc: node.currentSrc, naturalWidth: node.naturalWidth, naturalHeight: node.naturalHeight,
      tagName: node.tagName, visible: node.complete && rect.width >= 16 && rect.height >= 16,
      unobscured: !effects && !frame && !overlap && !pseudo && !clipped && !substituted && rect.x >= 0 && rect.y >= 0 &&
        rect.right <= innerWidth && rect.bottom <= innerHeight,
      boundingBox: {x: rect.x, y: rect.y, width: rect.width, height: rect.height}};
  });
  const before = await inspect();
  if (!before.visible || !before.unobscured)
    throw blocked('TARGET_NOT_CLEANLY_VISIBLE', 'Image is obscured, decorated, transformed or outside the bounded viewport.');
  const original = images.get(before.currentSrc);
  if (!original || original.width !== before.naturalWidth || original.height !== before.naturalHeight)
    throw blocked('TARGET_DECODE_UNPROVEN', 'Rendered image lacks matching validated network bytes.');
  if (expectedUrl && before.currentSrc !== expectedUrl)
    throw blocked('TARGET_IDENTITY_CHANGED', 'Rendered responsive source differs from declared image URL.');
  const body = await image.screenshot({type: 'png', timeout: remaining(), animations: 'disabled'});
  const after = await inspect();
  if (JSON.stringify(before) !== JSON.stringify(after))
    throw blocked('TARGET_CHANGED', 'Image identity or geometry changed during capture.');
  if (!body.length || body.length > request.maxBytes)
    throw blocked('CAPTURE_LIMIT', 'Captured image exceeds byte limits.');
  const {boundingBox, ...identity} = after;
  return {type: 'result', status: 'PASS', body: body.toString('base64'), receipt: {
    status: 'PASS', browserResult: 'CAPTURED', browser: 'chromium', captureType: 'ELEMENT_SCREENSHOT',
    requestedUrl: request.sourceUrl, finalUrl: page.url(),
    capturedAt: new Date().toISOString().replace(/\.\d{3}Z$/, 'Z'),
    selectionMethod: target.selector ? 'DECLARED_SELECTOR' : target.imageUrl ? 'EXACT_IMAGE_URL' : 'DIRECT_IMAGE_DOCUMENT',
    target: {...identity, ...(target.selector ? {selector: target.selector} : {})},
    boundingBox, sourceImage: original, blockedResourceCount: failures.length
  }};
}

let started = false;
input.on('line', async line => {
  const value = JSON.parse(line);
  if (started) {
    const callback = pending.get(value.id);
    pending.delete(value.id);
    if (callback) value.error ? callback.reject(new Error(value.error)) : callback.resolve(value.value);
    return;
  }
  started = true;
  let result;
  try { result = await acquire(value); }
  catch (error) { result = {type: 'result', status: 'BLOCKED', failureOwner: 'ENVIRONMENT',
    browserResult: error.code || (error.name === 'TimeoutError' ? 'TIMEOUT' : 'BROWSER_UNAVAILABLE'),
    reason: String(error.message).slice(0, 1024)}; }
  finally {
    try { if (browser) await browser.close(); }
    catch { result = {type: 'result', status: 'BLOCKED', browserResult: 'CLEANUP_FAILED', reason: 'Owned browser cleanup failed.'}; }
    send(result);
    input.close();
    process.exitCode = result.status === 'PASS' ? 0 : 1;
  }
});
