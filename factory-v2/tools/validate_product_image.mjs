// Decode bounded real raster bytes independently. No network, search or image generation.
import assert from 'node:assert/strict';
import { chromium } from '../starter/frontend/node_modules/playwright/index.mjs';

let text = '';
for await (const chunk of process.stdin) text += chunk;
const input = JSON.parse(text);
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.route('**/*', route => route.abort());
  const dimensions = await page.evaluate(async ({ body, mime }) => {
    const bytes = Uint8Array.from(atob(body), char => char.charCodeAt(0));
    const image = await createImageBitmap(new Blob([bytes], { type: mime }));
    const facts = { width: image.width, height: image.height };
    image.close();
    return facts;
  }, input);
  assert(dimensions.width >= 16 && dimensions.height >= 16);
  assert(dimensions.width <= 8192 && dimensions.height <= 8192);
  assert(dimensions.width * dimensions.height <= 16000000);
  console.log(JSON.stringify(dimensions));
} finally {
  await browser.close();
}
