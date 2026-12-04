// Run after python3 site/build.py. External Playwright and Chromium paths are explicit.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
(async () => {
  assert(process.env.CHROMIUM_EXECUTABLE, 'Set CHROMIUM_EXECUTABLE to an existing browser');
  assert(fs.existsSync(process.env.CHROMIUM_EXECUTABLE));
  const out = process.env.EVIDENCE_DIR;
  assert(out, 'Set EVIDENCE_DIR'); fs.mkdirSync(out, {recursive:true});
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_EXECUTABLE, headless:true});
  const page = await browser.newPage();
  const results = {browser: await browser.version(), renders:[], geometry:[]};
  const publicDir = path.join(__dirname, 'public');
  for (const width of [1280, 390, 320]) {
    await page.setViewportSize({width, height:900});
    await page.goto(pathToFileURL(path.join(publicDir, 'balloon-payments.html')).href);
    const images = page.locator('figure img[src*="balloon-"]');
    assert.equal(await images.count(), 2);
    for (let i=0;i<2;i++) {
      const img = images.nth(i);
      await img.scrollIntoViewIfNeeded();
      const state = await img.evaluate(el => {
        const r=el.getBoundingClientRect();
        return {src:el.getAttribute('src'), loaded:el.complete && el.naturalWidth>0, left:r.left, right:r.right, width:r.width};
      });
      assert(state.loaded); assert(state.left>=0 && state.right<=width);
      assert(state.width>=280, 'Mobile diagram must remain readable');
      await page.evaluate(() => window.scrollTo(0,0));
      const bounds = await img.locator('..').boundingBox();
      await page.screenshot({path:path.join(out, `${width}-${i}.png`), fullPage:true, clip:bounds});
      results.renders.push({viewport:width,...state});
    }
  }
  for (const name of ['balloon-topologies','balloon-inclusive-costs']) {
    await page.goto(pathToFileURL(path.join(publicDir,'assets',name+'.svg')).href);
    const geometry = await page.evaluate(() => {
      const svg=document.querySelector('svg'), vb=svg.viewBox.baseVal;
      const texts=[...svg.querySelectorAll('text')].map(e=>({label:e.textContent,b:e.getBBox()}));
      const shapes=[...svg.querySelectorAll('rect,path,polygon')].map(e=>({tag:e.tagName,b:e.getBBox()}));
      const overlap=(a,b)=>Math.max(0,Math.min(a.x+a.width,b.x+b.width)-Math.max(a.x,b.x))*Math.max(0,Math.min(a.y+a.height,b.y+b.height)-Math.max(a.y,b.y));
      const contains=(a,b)=>a.x<=b.x && a.y<=b.y && a.x+a.width>=b.x+b.width && a.y+a.height>=b.y+b.height;
      const collisions=[];
      texts.forEach((a,i)=>{
        texts.slice(i+1).forEach(b=>{if(overlap(a.b,b.b)>0)collisions.push(`TEXT-TEXT ${a.label} / ${b.label}`);});
        shapes.forEach(b=>{if(overlap(a.b,b.b)>0 && !(b.tag==='rect' && contains(b.b,a.b)))collisions.push(`TEXT-SHAPE ${a.label} / ${b.tag}`);});
        if(!contains({x:0,y:0,width:vb.width,height:vb.height},a.b))collisions.push(`OUTSIDE ${a.label}`);
      });
      return {texts:texts.length, shapes:shapes.length, collisions};
    });
    assert.deepEqual(geometry.collisions, []);
    results.geometry.push({name,...geometry});
  }
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(results,null,2)+'\n');
  console.log(JSON.stringify(results));
  await browser.close();
})().catch(err=>{console.error(err);process.exit(1);});
