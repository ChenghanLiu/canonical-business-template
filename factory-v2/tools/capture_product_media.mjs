// Selected img only. Python relays bounded public HTTPS; Chromium has no direct network.
import readline from 'node:readline';
import { chromium } from '../starter/frontend/node_modules/playwright/index.mjs';

const input = readline.createInterface({ input: process.stdin });
const pending = new Map();
let sequence = 0, started = false, browser;
const send = value => process.stdout.write(JSON.stringify(value) + '\n');
process.on('SIGTERM', async () => {
  try { await browser?.close(); } finally { process.exit(143); }
});

async function capture(request) {
  const deadline = Date.now() + request.timeoutMs;
  const remaining = () => Math.max(1, deadline - Date.now());
  browser = await chromium.launch({ timeout: remaining(), args: [
    '--disable-background-networking', '--disable-quic', '--host-resolver-rules=MAP * ~NOTFOUND'
  ] });
  const context = await browser.newContext({ javaScriptEnabled: false, serviceWorkers: 'block',
    acceptDownloads: false, deviceScaleFactor: 1, viewport: { width: 1440, height: 1000 } });
  await context.routeWebSocket('**/*', route => route.close());
  const pageUrl = request.pageUrl || request.sourceUrl;
  await context.route('**/*', async route => {
    const req = route.request(), kind = req.resourceType();
    if (req.method() !== 'GET' || !['document', 'image', 'stylesheet'].includes(kind) ||
        (kind === 'document' && (req.frame().parentFrame() || req.url() !== pageUrl))) {
      await route.abort(); return;
    }
    try {
      const value = await new Promise((resolve, reject) => {
        const id = ++sequence;
        pending.set(id, { resolve, reject });
        send({ type: 'fetch', id, url: req.url(), resourceType: kind });
      });
      await route.fulfill({ status: 200, contentType: value.mime, body: Buffer.from(value.body, 'base64') });
    } catch { await route.abort().catch(() => {}); }
  });
  const page = await context.newPage();
  page.on('download', download => download.cancel());
  await page.goto(pageUrl, { waitUntil: 'load', timeout: remaining() });
  if (page.url() !== pageUrl) throw new Error('Selected source navigation changed');
  await page.evaluate(() => {
    const style = document.createElement('style');
    style.textContent = '* { animation: none !important; transition: none !important; }';
    document.head.append(style);
  });
  const selectedUrl = request.renderedSourceUrl || request.sourceUrl;
  const indexes = await page.evaluate(({ sourceUrl, selector }) => {
    const all = [...document.querySelectorAll('img')];
    const nodes = selector ? [...document.querySelectorAll(selector)] : all;
    if (nodes.some(node => node.tagName !== 'IMG')) return [];
    return nodes.filter(node => (node.currentSrc || node.src) === sourceUrl).map(node => all.indexOf(node));
  }, { sourceUrl: selectedUrl, selector: request.selector });
  if (indexes.length !== 1) throw new Error('Selected image must resolve to exactly one img');
  const image = page.locator('img').nth(indexes[0]);
  await image.scrollIntoViewIfNeeded({ timeout: remaining() });
  await image.evaluate(node => node.decode());
  const inspect = () => image.evaluate(node => {
    const r = node.getBoundingClientRect(), parents = [];
    for (let p = node; p; p = p.parentElement) parents.push(p);
    const effects = parents.some(p => {
      const s = getComputedStyle(p);
      return s.opacity !== '1' || s.visibility !== 'visible' || s.filter !== 'none' || s.transform !== 'none' ||
        s.clipPath !== 'none' || s.maskImage !== 'none' || s.mixBlendMode !== 'normal' ||
        ['::before', '::after'].some(name => !['none', 'normal', '""'].includes(getComputedStyle(p, name).content));
    });
    const overlap = [...document.querySelectorAll('body *')].some(p => {
      if (parents.includes(p)) return false;
      const b = p.getBoundingClientRect(), s = getComputedStyle(p);
      return s.display !== 'none' && s.visibility !== 'hidden' && s.opacity !== '0' && b.width > 0 && b.height > 0 &&
        b.left < r.right && b.right > r.left && b.top < r.bottom && b.bottom > r.top;
    });
    const own = getComputedStyle(node);
    const frame = ['paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft', 'borderTopWidth',
      'borderRightWidth', 'borderBottomWidth', 'borderLeftWidth'].some(k => parseFloat(own[k]) !== 0);
    const clipped = parents.slice(1).some(p => {
      const b = p.getBoundingClientRect(), s = getComputedStyle(p);
      return (s.overflowX !== 'visible' && (r.left < b.left || r.right > b.right)) ||
        (s.overflowY !== 'visible' && (r.top < b.top || r.bottom > b.bottom));
    });
    return { clean: node.complete && node.naturalWidth >= 16 && node.naturalHeight >= 16 &&
      node.naturalWidth <= 8192 && node.naturalHeight <= 8192 && node.naturalWidth * node.naturalHeight <= 16000000 &&
      r.width >= 16 && r.height >= 16 && r.right <= innerWidth && r.bottom <= innerHeight && r.left >= 0 && r.top >= 0 &&
      !effects && !overlap && !frame && !clipped && own.backgroundImage === 'none' &&
      ['normal', 'none'].includes(own.content), url: node.currentSrc,
      geometry: { x: r.x, y: r.y, width: r.width, height: r.height } };
  });
  const facts = await inspect();
  if (!facts.clean || facts.url !== selectedUrl) throw new Error('Selected image is not cleanly isolated');
  const body = await image.screenshot({ type: 'png', animations: 'disabled', timeout: remaining() });
  if (JSON.stringify(facts) !== JSON.stringify(await inspect())) throw new Error('Selected image changed during capture');
  if (body.length > request.maxBytes) throw new Error('Screenshot exceeds byte limit');
  return { body: body.toString('base64') };
}

input.on('line', async line => {
  const value = JSON.parse(line);
  if (started) {
    const callback = pending.get(value.id);
    pending.delete(value.id);
    if (callback) value.error ? callback.reject(new Error(value.error)) : callback.resolve(value);
    return;
  }
  started = true;
  let result;
  try { result = await capture(value); }
  catch (error) { result = { error: String(error.message).slice(0, 500) }; }
  finally {
    try { await browser?.close(); } catch { result = { error: 'Owned browser cleanup failed' }; }
    send({ type: 'result', ...result });
    input.close();
    process.exitCode = result.error ? 1 : 0;
  }
});
