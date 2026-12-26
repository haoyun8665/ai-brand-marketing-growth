// Optional local Chromium QA. No downloads. Screenshots stay in the specified folder.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const [file, out] = process.argv.slice(2);
assert(file && out, 'node visual_check.cjs report.html qa-folder');
const target = pathToFileURL(path.resolve(file)).href;
fs.mkdirSync(out, {recursive:true});
const result = {widths:{}, externalRequests:0, errors:[]};
const sections = {
  baseline: '#report-performance', task: '.decision-stage', compare: '#competitors',
  insight: '#overall-review', risk: '[data-review-status]', strategy: '#next'
};
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH || undefined,
    args:['--disable-background-networking']});
 try {
  const context = await browser.newContext({offline:true, reducedMotion:'reduce', deviceScaleFactor:1});
  for (const width of [1440,1024,390,320]) {
    const page=await context.newPage();
    page.setDefaultTimeout(5000);
    const height=width>900?960:844;
    await page.setViewportSize({width,height});
    page.on('pageerror',e=>result.errors.push(e.message));
    page.on('request',r=>{if(/^(?:https?|wss?):/i.test(r.url())) result.externalRequests++});
    await page.goto(target);
    await page.evaluate(()=>document.fonts.ready);
    const readings=await page.evaluate(()=>{
      const get=q=>document.querySelector(q);
      const rect=q=>get(q).getBoundingClientRect();
      const touch=(a,b)=>a.width>0 && b.width>0 && a.left<b.right && a.right>b.left && a.top<b.bottom && a.bottom>b.top;
      const fonts={};
      for(const q of ['.report-brand','.hero h1','.cover-premise','.hero h1 em','.lead','.creator-name',
        '.performance-heading','.metric-label','.metric [data-result]','.metric [data-result][data-status="available"]',
        '.panel-heading h2','.section-quote','.intro','.readout-verdict','.readout-claim','.readout-evidence',
        '.strategy-action h4','.action-value','.action-outcome p','[data-risk-chart] li','.data-note','body']){
        if(!get(q))continue;
        const s=getComputedStyle(get(q));fonts[q]=[s.fontSize,s.lineHeight,s.fontWeight,s.color];
      }
      const clipped=[...document.querySelectorAll('.metric [data-result],.creator-name,.hero h1,.readout-verdict,.section-quote,.action-value,[data-risk-chart] li')]
        .filter(e=>e.clientWidth && (e.scrollWidth>e.clientWidth+1 || e.scrollHeight>e.clientHeight+1))
        .map(e=>e.className||e.tagName);
      const text=get('.report-brand').firstChild;
      const range=document.createRange();range.selectNodeContents(text);
      const brandLines=Array.from(range.getClientRects(),r=>Math.round(r.width));
      const orphan=brandLines.length>1 && /^[一-鿿]+$/.test(text.textContent) &&
        brandLines.at(-1)<1.6*parseFloat(getComputedStyle(get('.report-brand')).fontSize);
      return {brandLines, orphan, width:document.documentElement.scrollWidth,overlap:['.wordmark','.nav-actions'].some(q=>touch(rect(q),rect('.creator-lockup'))),
        brand:get('.creator-name').textContent,bodyFont:getComputedStyle(document.body).fontFamily,clipped,fonts,
        themeCounts:[...document.querySelectorAll('[data-risk-count]')].map(n=>+n.dataset.riskCount)};
    });
    result.widths[width]=readings;
    assert.equal(readings.width,width,'page overflow at '+width);
    assert(!readings.orphan,'one-character final line in wordmark at '+width);
    assert(!readings.overlap,'signature overlaps navigation at '+width);
    assert.deepEqual(readings.clipped,[],'clipped text at '+width+' '+readings.clipped);
    assert.equal(readings.brand,'@星辰AI营销院');
    if(width===1440 || width===390) {
      assert.deepEqual(readings.fonts['.hero h1'].slice(0,3),width===1440?['44px','59.4px','550']:['30px','40.5px','550']);
      const values=width===1440?['31px','14px','23px','14px']:['25px','13px','21px','11px'];
      assert.deepEqual(['.section-quote','.intro','.readout-claim','.creator-name'].map(k=>readings.fonts[k][0]),values);
    }
    assert.equal(await page.locator('main > section').count(),14);
    assert.equal(await page.locator('.strategy-phase').count(),3);
    assert.equal(await page.locator('.strategy-action').count(),6);
    assert.equal(await page.locator('.question-gap[open],.stage-question-fold[open]').count(),0);
    assert.equal(await page.locator('#report-cover').getAttribute('data-motion'),'paused');
    const shot=key=>page.screenshot({path:path.join(out,key+'-'+width+'.jpg'),type:'jpeg',quality:91});
    if (width===1440 || width===390) {
      await shot('cover');
      for (const [key,sel] of Object.entries(sections)) {
        if(!await page.locator(sel).count())continue;
        await page.evaluate(sel=>{
          const e=document.querySelector(sel), head=document.querySelector('.report-header');
          scrollTo({top:scrollY+e.getBoundingClientRect().top-head.offsetHeight-12,behavior:'instant'});
        },sel);
        await page.waitForTimeout(100);
        await shot(key);
      }
    }
    await page.evaluate(()=>scrollTo({top:0,behavior:'instant'}));
    await page.locator('.contents-menu summary').click();
    await page.locator('.contents-menu a[href="#questions"]').click();
    await page.waitForFunction(()=>location.hash==='#questions'&&!document.querySelector('.contents-menu').open);
    await page.locator('#expand-all-questions').click();
    assert.equal(await page.locator('.question-gap:not([open]),.stage-question-fold:not([open])').count(),0);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
    await page.locator('#collapse-all-questions').click();
    assert.equal(await page.locator('.question-gap[open],.stage-question-fold[open]').count(),0);
    const print=await page.evaluate(()=>{
      const state=()=>[...document.querySelectorAll('.stage-question-fold,.question-gap,#question-register-detail')].map(d=>d.open);
      const prev=state();dispatchEvent(new Event('beforeprint'));const during=state();dispatchEvent(new Event('afterprint'));
      return during.every(Boolean)&&String(prev)===String(state());
    });
    assert(print,'print state');
    await page.locator('#question-register-detail > summary').click();
    const filter='__NoSuchHit_932818__';
    await page.fill('#question-search',filter);
    assert.equal(await page.locator('#selected-questions tbody tr:not([hidden])').count(),0);
    await page.fill('#question-search','');
    await page.locator('#selected-questions tbody tr a').first().click();
    await page.waitForFunction(()=>document.querySelector('.question-gap[open]')&&document.querySelector('.stage-question-fold[open]'));
    await page.fill('#answer-search',filter);
    assert.equal(await page.locator('.answer-card:not([hidden])').count(),0);
    const risk=page.locator('[data-risk-evidence] a').first();
    if (await risk.count()) {
      await page.locator('[data-review-status] details:has([data-risk-evidence]) > summary').first().click();
      const hash=await risk.getAttribute('href');
      await risk.click();
      await page.waitForFunction(h=>location.hash===h&&document.getElementById(h.slice(1)).open,hash);
    }
    const link=page.locator('.stage-question-fold[open] .question-gap[open] .answer-evidence a').first();
    const href=await link.getAttribute('href');
    await link.click();
    await page.waitForFunction(h=>location.hash===h&&document.getElementById(h.slice(1)).open&&
      !document.getElementById(h.slice(1)).hidden&&!document.querySelector('#answer-search').value,href);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
    const longCheck=await page.evaluate(()=>{
      const cards=[...document.querySelectorAll('.answer-card')];
      const longest=cards.sort((a,b)=>b.querySelector('pre').textContent.length-a.querySelector('pre').textContent.length)[0];
      longest.open=true;
      const box=document.querySelector('#competitor-merged').closest('.scroll');
      if(box.scrollWidth>box.clientWidth){
        box.scrollLeft=box.scrollWidth;
        if(box.scrollLeft===0)return false;
      }
      return document.documentElement.scrollWidth===innerWidth;
    });
    assert(longCheck,'long answer or comparison table overflow at '+width);
    await page.evaluate(()=>scrollTo({top:0,behavior:'instant'}));
    await page.emulateMedia({reducedMotion:'no-preference'});
    const motion=v=>page.waitForFunction(v=>document.querySelector('#report-cover').dataset.motion===v,v);
    await motion('running');
    await page.locator('#halo-motion-toggle').click();await motion('paused');
    await page.locator('#halo-motion-toggle').click();await motion('running');
    await page.evaluate(()=>scrollTo({top:document.body.scrollHeight,behavior:'instant'}));await motion('paused');
    await page.close();
  }
  assert.deepEqual(result.errors,[]);
  assert.equal(result.externalRequests,0);
  console.log('PASS 1440/1024/390/320, menu, search, evidence, print events, motion, offline');
 } finally {
  await browser.close();
  fs.writeFileSync(path.join(out,'browser.json'),JSON.stringify(result,null,2));
 }
})().catch(e=>{console.error(e);process.exitCode=1});
