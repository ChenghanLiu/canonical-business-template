// Isolated presentation fixtures: no backend, inference, auth or customer source.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from '../starter/frontend/node_modules/vite/dist/node/index.js';
import vue from '../starter/frontend/node_modules/@vitejs/plugin-vue/dist/index.mjs';
import { chromium } from '../starter/frontend/node_modules/playwright/index.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const fixture = path.join(root, 'visual/product-references');
const frontend = path.join(root, 'starter/frontend');
const output = path.resolve(process.argv[2] || path.join(root, 'validation/product-references'));
const publish = process.argv.includes('--publish');
const manifest = JSON.parse(await fs.readFile(path.join(fixture, 'manifest.json'), 'utf8'));
assert.ok(manifest.references.length >= 4 && manifest.references.length <= 6);
await fs.mkdir(output, { recursive: true });
if(publish) await fs.mkdir(path.join(fixture,'screenshots'), {recursive:true});
const entry = `import {createApp} from 'vue';
import ElementPlus from 'element-plus';
import 'element-plus/dist/index.css';
import '/@fs/${root}/tests/fixtures/presentation.css';
import App from '/@fs/${fixture}/App.vue';
import EntityMediaFixture from '/@fs/${root}/tests/fixtures/EntityMedia.vue';
createApp(new URLSearchParams(location.search).has('media-test')?EntityMediaFixture:App).use(ElementPlus).mount('#app');`;
const server = await createServer({root:frontend,configFile:false,cacheDir:path.join(output,'.vite'),
  resolve:{alias:[{find:'@golden',replacement:path.join(frontend,'src/components/ui')},
    {find:'@presentation',replacement:path.join(frontend,'src/presentation')},
    {find:/^vue$/,replacement:path.join(frontend,'node_modules/vue/dist/vue.esm-bundler.js')},
    {find:/^element-plus$/,replacement:path.join(frontend,'node_modules/element-plus/dist/index.full.mjs')},
    {find:/^@element-plus\/icons-vue$/,replacement:path.join(frontend,'node_modules/@element-plus/icons-vue/dist/index.js')} ]},
  plugins:[vue(),{name:'reference-host',resolveId(id){if(id==='/reference-entry.js')return '\0reference-entry';},load(id){if(id==='\0reference-entry')return entry;},
    configureServer(server){server.middlewares.use(async(req,res,next)=>{
      if(req.url==='/reference-assets/fieldwork.jpg'){
        res.setHeader('Content-Type','image/jpeg');res.end(await fs.readFile(path.join(fixture,'public/assets/fieldwork.jpg')));return;
      }
      if(req.url==='/'||req.url?.startsWith('/?')){
        const html='<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><title>Atlas composition reference</title></head><body><div id="app"></div><script type="module" src="/reference-entry.js"></script></body></html>';
        res.setHeader('Content-Type','text/html');res.end(await server.transformIndexHtml('/',html));return;
      } next();
    });}}],server:{host:'127.0.0.1',port:0,open:false,fs:{allow:[root]}}});
let browser;
const results=[];
try {
  await server.listen();
  const url=`http://127.0.0.1:${server.httpServer.address().port}`;
  browser=await chromium.launch();
  for(const reference of manifest.references){
    for(const [name,width,height] of [['desktop',1440,900], ...(reference.mobile?[['mobile',390,844]]:[])]){
      const page=await browser.newPage({viewport:{width,height}});
      const errors=[],requests=[],failed=[];
      page.on('pageerror',e=>errors.push(e.message));
      page.on('console',m=>{if(['error','warning'].includes(m.type()))errors.push(m.text());});
      page.on('request',r=>requests.push(r.url()));page.on('requestfailed',r=>failed.push(r.url()));
      await page.goto(`${url}/?page=${reference.id}`);await page.locator('main h1').waitFor();
      await page.evaluate(()=>document.fonts.ready);
      await page.locator('main img').evaluateAll(images=>Promise.all(images.map(image=>image.decode())));
      assert.deepEqual(errors,[],reference.id);assert.deepEqual(failed,[],reference.id);
      assert.ok(requests.every(value=>value.startsWith(url)), 'No external/backend dependencies');
      assert.equal(requests.filter(value=>new URL(value).pathname.startsWith('/api/')).length,0);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,reference.id);
      const bounds=await page.locator('main h1,main h2,main p,main .el-button').evaluateAll(nodes=>nodes.filter(node=>{
        const r=node.getBoundingClientRect();return r.left < -1 || r.right > innerWidth+1;
      }).map(node=>node.textContent));assert.deepEqual(bounds,[],reference.id);
      let media;
      if(reference.id==='landing'){
        media=await page.locator('main img').evaluate(image=>({loaded:image.complete&&image.naturalWidth===960,
          naturalWidth:image.naturalWidth,height:image.getBoundingClientRect().height}));assert.ok(media.loaded);
      }
      if(reference.id==='entry' && name==='mobile') {
        const task=await page.getByRole('button',{name:'Sign in',exact:true}).boundingBox();
        assert.ok(task.y+task.height<=height,'Identity must leave sign-in discoverable in the mobile first viewport');
      }
      const screenshot=path.join(output,reference.id+'-'+name+'.png');
      await page.screenshot({path:screenshot,fullPage:true});
      if(publish) await fs.copyFile(screenshot,path.join(fixture,name==='desktop'?reference.desktop:reference.mobile));
      if(reference.id==='workflow'){
        await page.getByPlaceholder('Add an observation').fill('Fixture observation');await page.getByRole('button',{name:'Save note',exact:true}).click();await page.getByRole('status').waitFor();
        assert.equal(await page.locator('.personal-history table').count(),0);
      }
      if(reference.id==='discovery'){
        assert.equal(await page.getByTestId('inspect-resource').count(),3,'Repeated action hooks are scoped, not globally unique');
        const town=page.locator('[data-entity-id="town-center"]');
        await town.getByTestId('inspect-resource').click();
        assert.equal(await page.locator('.discovery-preview h2').textContent(),'Town center survey');
        assert.equal(await town.locator('img').evaluate(image=>image.complete&&image.naturalWidth>0),true);
        assert.equal(await page.locator('[data-entity-id="interview-guide"] [data-media-state="fallback"]').count(),1);
        await page.getByRole('textbox',{name:'Search resources'}).fill('Town center');assert.equal(await page.locator('.discovery-record').count(),1);
        await town.getByTestId('inspect-resource').click();assert.equal(await page.locator('.discovery-preview h2').textContent(),'Town center survey');
      }
      if(reference.id==='management'){
        await page.getByRole('button',{name:'New collection'}).click();await page.getByRole('dialog').waitFor();await page.getByRole('button',{name:'Cancel',exact:true}).click();
      }
      results.push({id:reference.id,name,width,height,ok:true,backendRequests:0,errors,media,screenshot});
      await page.close();
    }
  }
  const entityMedia=[];
  for(const width of [1440,390]){
    const page=await browser.newPage({viewport:{width,height:1000}});
    const requests=[],errors=[];
    page.on('request',request=>requests.push(request.url()));
    page.on('pageerror',error=>errors.push(error.message));
    // Successful HTTP response with undecodable bytes exercises the img error fallback.
    await page.route('**/reference-assets/missing.jpg',route=>route.fulfill({status:200,contentType:'image/jpeg',body:'not an image'}));
    await page.goto(`${url}/?media-test`);
    await page.locator('main h1').waitFor();
    const checks=JSON.parse(await page.locator('#mapping-checks').textContent());
    assert.ok(Object.values(checks).every(Boolean),JSON.stringify(checks));
    // Locate by the stable container identity, then by the shared action hook.
    const seven=page.locator('[data-entity-id="7"]'),zero=page.locator('[data-entity-id="0"]');
    assert.equal(await page.getByTestId('inspect-entity').count(),4);
    await zero.getByTestId('inspect-entity').click();assert.equal(await page.locator('#selection').textContent(),'0');
    await seven.getByTestId('inspect-entity').click();assert.equal(await page.locator('#selection').textContent(),'7');
    await seven.locator('img').evaluate(image=>image.decode());
    const before=await seven.locator('.entity-image').boundingBox();
    await page.getByRole('button',{name:'Rename display'}).click();
    assert.equal(await seven.locator('h2').textContent(),'Renamed display');
    assert.equal(await seven.locator('img').getAttribute('src'),'/reference-assets/fieldwork.jpg');
    assert.equal(await page.locator('[data-entity-id="99"] [data-media-state="fallback"]').count(),1);
    const broken=page.locator('[data-entity-id="8"] .entity-image');
    await broken.scrollIntoViewIfNeeded();
    await page.locator('[data-entity-id="8"] [data-media-state="fallback"]').waitFor();
    const fallbackBounds=await broken.boundingBox();
    await page.getByRole('button',{name:'Restore image'}).click();
    await broken.locator('img').evaluate(image=>image.decode());
    const restoredBounds=await broken.boundingBox();
    assert.equal(fallbackBounds.width,restoredBounds.width);assert.equal(fallbackBounds.height,restoredBounds.height);
    assert.equal(before.height,await seven.locator('.entity-image').evaluate(node=>node.getBoundingClientRect().height));
    assert.equal(await page.getByTestId('remote-image').locator('img').count(),0);
    assert.equal(await page.locator('#business-unchanged').textContent(),'true');
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
    assert.ok(requests.every(value=>value.startsWith(url)),'No hotlink/backend request');
    assert.deepEqual(errors,[]);
    const screenshot=path.join(output,`entity-media-${width}.png`);
    await page.screenshot({path:screenshot,fullPage:true});
    entityMedia.push({width,ok:true,checks,scopedRepeatedActions:true,brokenImageFallback:true,
      stableGeometry:true,businessUnchanged:true,backendRequests:0,screenshot});
    await page.close();
  }
  await fs.writeFile(path.join(output,'result.json'),JSON.stringify({ok:true,providerCalls:0,results,entityMedia},null,2)+'\n');
  console.log(JSON.stringify({ok:true,references:manifest.references.length,captures:results.length,output}));
} finally {await browser?.close();await server.close();}
