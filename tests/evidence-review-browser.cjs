// Real local browser entrypoint: no remote fetches, no scientific adjudication.
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const crypto = require('node:crypto');
const snapshot = require('../web/evidence-review.json');
const base = 'http://127.0.0.1:8039';
async function check(browser, width) {
  const page = await browser.newPage({ viewport: { width, height: 900 } });
  const errors = [], external = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', r => { if (!r.url().startsWith(base + '/') && !r.url().startsWith('blob:' + base + '/')) external.push(r.url()); });
  await page.goto(base + '/web/');
  await page.getByRole('link', {name: /Evidence Review/}).click();
  const rows = page.locator('#review-results button'); await rows.first().waitFor();
  assert.equal(await rows.count(), snapshot.records.length);
  const skip=page.getByRole('link',{name:'Skip to evidence search'});await skip.focus();await skip.press('Enter');assert.equal(await page.evaluate(()=>document.activeElement.id),'review-search');
  for(const item of await rows.locator('.result-summary').all()){assert.equal(await item.evaluate(e=>getComputedStyle(e).overflow),'visible');assert.equal(await item.evaluate(e=>e.scrollHeight<=e.clientHeight+1),true);}
  const exact=page.waitForEvent('download');await page.getByRole('button',{name:'Download exact verified snapshot (JSON)'}).click();const exactFile=await exact;assert.equal(crypto.createHash('sha256').update(await fs.readFile(await exactFile.path())).digest('hex'),'713b0cc588b8d52406a6d16009ef782ae9b27307c93a3e4cfab80c6bb5e3fd05');
  assert.equal(await page.locator('#canonical-count').innerText(), '0');
  assert.equal(await page.locator('#staged-count').innerText(), '7');
  assert.equal(await page.getByText('Not authorized for canonical promotion.', {exact: true}).count(), 1);
  const select = page.getByRole('combobox', {name: 'Recorded verdict', exact: true}); await select.selectOption('REJECTED');
  assert.equal(await rows.count(), 2);
  const search = page.getByRole('searchbox'); await search.fill('50106118469');
  assert.equal(await rows.count(), 1);
  const corr = rows.first(); await corr.focus(); await corr.press('Enter');
  assert.equal(await page.evaluate(() => document.activeElement.id), 'review-detail');
  assert.equal(await page.getByText('24,890', {exact: true}).count(), 1);
  assert.equal(await page.getByText('2,710', {exact: true}).count(), 1);
  assert.equal(await page.getByText('27,600', {exact: true}).count(), 1);
  assert.equal(await page.locator('#review-detail').getByText('Recorded: REJECTED', {exact: true}).count(), 1);
  assert.equal(await page.getByRole('link', {name: 'Independent run'}).getAttribute('href'), 'https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50106118469');
  const back=page.getByRole('button',{name:'Back to selected review result'});await back.focus();await back.press('Enter');assert.equal(await page.evaluate(()=>document.activeElement.dataset.id),'claim-exp019-correlations');
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
  await page.getByRole('button', {name: 'Clear'}).click();
  await page.getByRole('combobox', {name: 'Experiment', exact: true}).selectOption('EXP-020');
  assert.equal(await rows.count(), 5);
  await select.selectOption('ACCEPTED'); assert.equal(await rows.count(), 4);
  await search.fill('Exp020F.all_products'); assert.equal(await rows.count(), 1);
  await rows.first().click();
  assert.equal(await page.getByText(/independent human\/external review pending/i).count() >= 1, true);
  assert.equal(await page.getByText(/F sample controls are not substitutes/).count(), 1);
  assert.equal(await page.getByText('Theorem: Exp020F.all_products', {exact: true}).count(), 1);
  const downloaded = page.waitForEvent('download');
  await page.getByRole('button', {name: 'Download pending review packet (JSON)', exact: true}).click();
  const file = await downloaded;
  assert.equal(file.suggestedFilename(), 'claim-exp020-f-bilinear-f2-review-packet.json');
  const packet = JSON.parse(await fs.readFile(await file.path(), 'utf8'));
  assert.deepEqual(packet, snapshot.records.find(r => r.id === 'claim-exp020-f-bilinear-f2').review_packet);
  assert.equal(packet.decision.disposition, 'pending');
  assert.equal(packet.reviewer_authenticated, false);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
  await page.getByRole('button', {name: 'Clear'}).click();
  await select.selectOption('REJECTED'); await page.getByRole('combobox', {name: 'Experiment', exact: true}).selectOption('EXP-020');
  assert.equal(await rows.count(), 1);
  assert.equal(await page.locator('#review-detail').getByText(/Negative control only/).count(), 1);
  assert.equal(await page.getByRole('button', {name: 'Download pending review packet (JSON)', exact: true}).count(), 0);
  await search.fill('no-such-source'); assert.equal(await rows.count(), 0);
  assert.equal(await page.getByRole('heading', {name: 'No matching evidence'}).count(), 1);
  await page.goto(base + '/web/graph.html'); await page.getByRole('link', {name: /Evidence Review/}).click();
  await rows.first().waitFor(); assert.equal(await rows.count(), 7);
  assert.deepEqual(errors, []); assert.deepEqual(external, []);
  console.log({width, records: 7, canonical: 0, 'keyboard/search/status/source/limits/navigation': 'pass'});
  await page.close();
}
(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM || undefined});
  try { for (const width of [1280, 640, 390, 320]) await check(browser, width);
    for(const mode of ['missing','forged-count','flipped-verdict','removed-obligations','redirect','oversized']) {
      const p=await browser.newPage({viewport:{width:320,height:900}});
      const forged=JSON.parse(JSON.stringify(snapshot));
      if(mode==='forged-count')forged.canonical_verification_records=1;
      if(mode==='flipped-verdict')forged.records.find(r=>r.id==='claim-exp019-correlations').recorded_status='ACCEPTED';
      if(mode==='removed-obligations')forged.records.find(r=>r.id==='claim-exp020-f-bilinear-f2').obligations=[];
      await p.route('**/web/evidence-review.json',route=>mode==='missing'?route.fulfill({status:404,body:'missing'}):mode==='redirect'?route.fulfill({status:302,headers:{location:base+'/web/candidate-overlay.json'}}):route.fulfill({status:200,contentType:'application/json',body:mode==='oversized'?' '.repeat(65537):JSON.stringify(forged)}));
      await p.goto(base+'/web/evidence-review.html');await p.getByRole('alert').waitFor();
      assert.equal(await p.locator('#staged-count').innerText(),'Unavailable');assert.equal(await p.locator('#canonical-count').innerText(),'Unavailable');assert.equal(await p.locator('#review-results button').count(),0);
      assert.equal(await p.getByRole('button',{name:'Download pending review packet (JSON)'}).count(),0);assert.equal(await p.locator('#review-snapshot-download').isVisible(),false);
      for(const id of ['review-search','review-clear','review-experiment','review-status'])assert.equal(await p.locator('#'+id).isDisabled(),true);
      const skip=p.getByRole('link',{name:'Skip to evidence search'});await skip.focus();await skip.press('Enter');assert.equal(await p.evaluate(()=>document.activeElement.id),'review-error');
      assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),320);await p.close();
    }
    console.log('PASS missing, forged count/verdict/obligations, redirected and oversized snapshots unavailable; no invented verdict, controls disabled');
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
