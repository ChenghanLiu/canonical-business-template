const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');

(async () => {
  const visual = process.argv[2] === 'visual';
  const output = visual ? process.env.VISUAL_QA_OUTPUT_DIR : process.env.BROWSER_ACCEPTANCE_OUTPUT_DIR;
  fs.mkdirSync(output, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const screenshots = [], pages = [];
  const network = [], consoleEvents = [], errors = [];
  const viewports = [{name:'desktop',width:1440,height:900},{name:'medium',width:1024,height:768},{name:'mobile',width:390,height:844}];
  let result;
  try {
    for (const viewport of (visual ? viewports : [viewports[0]])) {
      const page = await browser.newPage({ viewport: {width:viewport.width,height:viewport.height} });
      page.on('response', r => network.push({url:r.url(),status:r.status()}));
      page.on('requestfailed', r => network.push({url:r.url(),failed:true}));
      page.on('console', m => consoleEvents.push({type:m.type(),text:m.text()}));
      page.on('pageerror', e => errors.push(e.message));
      await page.goto(process.env.FRONTEND_BASE_URL);
      await page.locator('#count').filter({hasText:/^\d+$/}).waitFor();
      const actions = [];
      let passed = true, before, observed;
      if (!visual) {
        before = await page.locator('#count').innerText();
        await page.getByRole('button', {name:'Increase'}).click();
        actions.push({name:'Increase',time:Date.now()});
        await page.waitForFunction(previous => document.querySelector('#count').textContent !== previous, before);
        await page.reload();
        await page.locator('#count').filter({hasText:/^\d+$/}).waitFor();
        observed = await page.locator('#count').innerText();
        passed = before === '0' && observed === '1';
      }
      const screenshot = path.join(output, viewport.name + '.png');
      await page.screenshot({path:screenshot,fullPage:true});
      screenshots.push(screenshot);
      const measurement = await page.evaluate(() => {
        const button = document.querySelector('button');
        const box = button.getBoundingClientRect();
        return {blank:document.body.innerText.trim().length===0,document:{scrollWidth:document.documentElement.scrollWidth},elements:[{name:'Increase',criticality:'CRITICAL',visible:box.width>0&&box.height>0,enabled:!button.disabled,box:{left:box.left,top:box.top,right:box.right,bottom:box.bottom,width:box.width,height:box.height,visibleRatio:1}}]};
      });
      pages.push({...measurement,viewport,route:'/',networkEvents:[...network],consoleEvents:[...consoleEvents],pageErrors:[...errors]});
      if (!visual) {
        const refs = {};
        for (const [name, value] of Object.entries({network,console:consoleEvents,readback:{before,observed},ui:{actions,measurement}})) {
          refs[name] = path.join(output, name + '.json');
          fs.writeFileSync(refs[name],JSON.stringify(value,null,2));
        }
        result = {obligationId:'ACC-UI',status:passed?'PASS':'FAIL',failureOwner:passed?'':'CUSTOMER_CODE',actualResult:`Before=${before}; after action and reload=${observed}`,browser:{launched:true},pageLoads:[{url:process.env.FRONTEND_BASE_URL}],actions,browserEvidenceRefs:[refs.ui],screenshotRefs:screenshots,networkEvidenceRefs:[refs.network],consoleEvidenceRefs:[refs.console],readBackEvidenceRefs:[refs.readback],networkEvents:network,consoleEvents,evidence:{readBack:{count:observed}}};
      }
      await page.close();
    }
  } finally { await browser.close(); }
  const payload = visual ? {pages,viewportSet:viewports,screenshotRefs:screenshots} : {schemaVersion:1,results:[result],runEvidence:{browser:{launched:true},networkEvents:network,consoleEvents}};
  fs.writeFileSync(visual ? process.env.VISUAL_QA_EVIDENCE_PATH : process.env.BROWSER_ACCEPTANCE_EVIDENCE_PATH, JSON.stringify(payload,null,2));
})().catch(error => { console.error(error); process.exitCode = 1; });
