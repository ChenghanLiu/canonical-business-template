// Real Vue component fixture only. No customer source, provider or business acceptance.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from '../starter/frontend/node_modules/vite/dist/node/index.js';
import { chromium } from '../starter/frontend/node_modules/playwright/index.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const output = path.resolve(process.argv[2] || path.join(root, 'validation/product-heroes'));
function inspectTone(section) {
  const rgb = color => {
    const canvas = document.createElement('canvas'); canvas.width = canvas.height = 1;
    const ctx = canvas.getContext('2d'); ctx.fillStyle = color; ctx.fillRect(0, 0, 1, 1);
    return [...ctx.getImageData(0, 0, 1, 1).data].slice(0, 3);
  };
  const luminance = color => rgb(color).map(v => v / 255)
    .map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4)
    .reduce((sum, v, i) => sum + v * [.2126, .7152, .0722][i], 0);
  const ratio = (a, b) => {
    const x = luminance(a), y = luminance(b);
    return (Math.max(x, y) + .05) / (Math.min(x, y) + .05);
  };
  const surface = getComputedStyle(section.querySelector('.product-hero__body')).backgroundColor;
  return { text: ratio(getComputedStyle(section.querySelector('p')).color, surface),
    actions: [...section.querySelectorAll('button')].map(button => {
      const style = getComputedStyle(button);
      return { foreground: style.color, background: style.backgroundColor,
        ratio: ratio(style.color, style.backgroundColor), border: ratio(style.borderTopColor, style.backgroundColor),
        height: button.getBoundingClientRect().height };
    }), stats: section.querySelectorAll('dl').length };
}
function readable(facts, label) {
  assert.ok(facts.text >= 4.5, label + JSON.stringify(facts));
  assert.ok(facts.actions.every(action => action.ratio >= 4.5 && action.height >= 44), label + JSON.stringify(facts));
  assert.ok(facts.actions[1].border >= 3, label + JSON.stringify(facts));
}
await fs.mkdir(output, { recursive: true });
const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAIAAAD8GO2jAAAAKklEQVR4nGOQaC+lKWIYtWDUglELRi0YtWDUglELRi0YtWDUglELhooFACBLUD060SojAAAAAElFTkSuQmCC', 'base64');
const entry = `
import { createApp } from 'vue';
import ElementPlus from 'element-plus';
import 'element-plus/dist/index.css';
import '/@fs/${root}/tests/fixtures/presentation.css';
import ProductHero from '/src/components/ui/ProductHero.vue';
import OperationalHero from '/src/components/ui/OperationalHero.vue';
import ContextHero from '/src/components/ui/ContextHero.vue';
createApp({ components: { ProductHero, OperationalHero, ContextHero }, data: () => ({ clicks: 0, dataImage: 'data:image/png;base64,${png.toString('base64')}' }), template: \`
  <main class="canvas">
    <div data-test="plain"><ProductHero title="Atlas workspace" eyebrow="Workspace" description="Your current work, important actions and recent activity." primary-label="Open workspace" secondary-label="Recent activity" :stats="[{label:'Active',value:12},{label:'Completed today',value:28}]" @primary="clicks++" /></div>
    <div data-test="operational"><OperationalHero title="Operations desk" eyebrow="Overview" summary="All teams are connected. Four items are awaiting review." context="30 September 2026" date-time="2026-09-30" action-label="Review queue" :stats="[{label:'In progress',value:18,status:'Across all teams'},{label:'Awaiting review',value:4,status:'Ready for action'},{label:'Completed',value:63,status:'Today'}]" @action="clicks++" /></div>
    <div data-test="context"><ContextHero title="My workspace" description="Current assignments and recent updates." context="8 active items"><template #actions><el-button @click="clicks++">View activity</el-button></template></ContextHero></div>
    <div data-test="image"><ProductHero title="Atlas workspace" image="/fixture.png" image-alt="Controlled raster fixture" description="One place for your current work and useful actions." primary-label="Open workspace" secondary-label="View history" @primary="clicks++" /></div>
    <div data-test="inline"><ProductHero title="Atlas workspace" :image="dataImage" image-alt="Controlled inline raster fixture" description="Your current work and recent activity." /></div>
    <div data-test="remote"><ProductHero title="Atlas workspace" image="https://unavailable.example/never-fetch.png" description="Recent activity and open items across your workspace." /></div>
    <div v-for="tone in ['light','dark','media']" :key="tone" :data-test="'tone-' + tone"><ProductHero class="consumer-hero" :tone="tone" title="Atlas workspace" eyebrow="Your work" identity="Atlas" description="Current work before history." primary-label="Continue work" secondary-label="View history"><template #status>Draft ready for review</template></ProductHero></div>
    <div data-test="chinese"><ProductHero title="\u884c\u8fdc\u5de5\u4f5c\u53f0\uff0c\u4eca\u65e5\u4efb\u52a1\u4e00\u76ee\u4e86\u7136\u3002" /></div>
    <output data-test="clicks">{{ clicks }}</output>
  </main>\` }).use(ElementPlus).mount('#app');
`;
const server = await createServer({
  root: path.join(root, 'starter/frontend'),
  cacheDir: path.join(output, '.vite'),
  resolve: { alias: { vue: path.join(root, 'starter/frontend/node_modules/vue/dist/vue.esm-bundler.js') } },
  server: { host: '127.0.0.1', port: 0, open: false },
  plugins: [{ name: 'product-hero-fixture',
    resolveId(id) { if (id === '/product-heroes-entry.js') return '\0product-heroes-entry'; },
    load(id) { if (id === '\0product-heroes-entry') return entry; },
    configureServer(server) {
      server.middlewares.use(async (request, response, next) => {
        if (request.url === '/fixture.png') {
          response.writeHead(200, { 'Content-Type': 'image/png' }); response.end(png); return;
        }
        if (request.url === '/') {
          const html = '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><title>Golden composition fixture</title><style>.canvas>div{margin-bottom:24px}.consumer-hero{background:white;color:white}.consumer-hero .el-button.is-plain{color:white;border-color:white}</style></head><body><div id="app"></div><script type="module" src="/product-heroes-entry.js"></script></body></html>';
          response.setHeader('Content-Type', 'text/html'); response.end(await server.transformIndexHtml('/', html)); return;
        }
        next();
      });
    }
  }]
});
let browser;
try {
  await server.listen();
  const url = `http://127.0.0.1:${server.httpServer.address().port}`;
  browser = await chromium.launch();
  const results = [];
  for (const [name, width, height] of [['desktop', 1440, 900], ['mobile', 390, 844], ['narrow', 320, 780]]) {
    const page = await browser.newPage({ viewport: { width, height } });
    const errors = [], failed = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
    page.on('requestfailed', request => failed.push(request.url()));
    await page.goto(url);
    await page.locator('[data-test="plain"] h1').waitFor();
    await page.locator('[data-test="image"] img').evaluate(image => image.decode());
    await page.locator('[data-test="inline"] img').evaluate(image => image.decode());
    assert.equal(await page.locator('[data-test="plain"] img').count(), 0);
    assert.equal(await page.locator('[data-test="remote"] img').count(), 0);
    assert.equal(await page.locator('[data-test="image"] img').evaluate(image => image.naturalWidth), 32);
    assert.equal(await page.locator('[data-test="inline"] img').evaluate(image => image.naturalWidth), 32);
    const toneChecks = [];
    for (const palette of ['#146c43', '#2453a6', '#8a381b']) {
      await page.evaluate(color => document.documentElement.style.setProperty('--el-color-primary', color), palette);
      await page.waitForTimeout(220); // Element Plus transitions must settle after a fixture palette switch.
      for (const tone of ['light', 'dark', 'media']) {
        const facts = await page.locator('[data-test="tone-' + tone + '"] section').evaluate(inspectTone);
        readable(facts, palette + ' ' + tone);
        assert.equal(facts.stats, 0);
        toneChecks.push({palette,tone,...facts});
      }
    }
    await page.evaluate(()=>document.documentElement.style.removeProperty('--el-color-primary'));
    await page.waitForTimeout(220);
    for (const name of ['tone-light', 'tone-dark', 'tone-media', 'image']) {
      const section = page.locator('[data-test="' + name + '"] section');
      for (const button of await section.locator('button').all()) {
        await button.hover(); await page.waitForTimeout(220); readable(await section.evaluate(inspectTone), name + ' hover');
        await button.focus(); readable(await section.evaluate(inspectTone), name + ' focus');
      }
    }
    const mediaGeometry = await page.locator('[data-test="image"] section').evaluate(section=>{
      const outer=section.getBoundingClientRect(),copy=section.querySelector('.product-hero__body').getBoundingClientRect(),img=section.querySelector('img').getBoundingClientRect();
      return {exposedFraction:innerWidth>640 ? (outer.width-copy.width)/outer.width : img.height/outer.height, imageHeight:img.height, copyHeight:copy.height};
    });
    assert.ok(mediaGeometry.exposedFraction >= .25, JSON.stringify(mediaGeometry));
    if(width<=640) assert.equal(mediaGeometry.imageHeight,180);
    if(width<=640) {
      const lastLine = await page.locator('[data-test="chinese"] h1').evaluate(title=>{
        const text=title.firstChild,lines=new Map();for(let i=0;i<text.length;i++){const r=document.createRange();r.setStart(text,i);r.setEnd(text,i+1);const y=r.getBoundingClientRect().y;lines.set(y,(lines.get(y)||'')+text.textContent[i]);}return [...lines.values()].at(-1);
      });
      assert.ok(lastLine.replace(/[^\p{L}\p{N}]/gu,'').length>=2, 'Isolated headline line: '+lastLine);
    }
    await page.locator('[data-test="plain"] button').first().click();
    await page.locator('[data-test="operational"] button').click();
    await page.locator('[data-test="context"] button').click();
    assert.equal(await page.locator('[data-test="clicks"]').textContent(), '3');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
    const overlaps = await page.locator('section h1, section p, section .el-button').evaluateAll(elements => elements.filter(element => {
      const child = element.getBoundingClientRect(), parent = element.closest('section').getBoundingClientRect();
      return child.x < parent.x - 1 || child.right > parent.right + 1 || child.y < parent.y - 1 || child.bottom > parent.bottom + 1;
    }).map(element => element.textContent));
    assert.deepEqual(overlaps, []);
    assert.deepEqual(errors, []);
    assert.deepEqual(failed, []);
    await page.screenshot({ path: path.join(output, name + '.png'), fullPage: true });
    results.push({ name, width, height, ok: true, localImageLoaded: true, actionsExecuted: 3, toneChecks, mediaGeometry });
    await page.close();
  }
  await fs.writeFile(path.join(output, 'result.json'), JSON.stringify(results, null, 2) + '\n');
  console.log(JSON.stringify(results.map(({name,width,height,ok,toneChecks,mediaGeometry})=>({name,width,height,ok,toneVariants:toneChecks.length,mediaGeometry}))));
} finally {
  if (browser) await browser.close();
  await server.close();
}
