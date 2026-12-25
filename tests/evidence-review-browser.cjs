// Real local browser entrypoint: no remote fetches, no scientific adjudication.
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const snapshot = require('../web/evidence-review.json');
const base = 'http://127.0.0.1:8039';
async function check(browser, width) {
  const page = await browser.newPage({ viewport: { width, height: 900 } });
  const errors = [], external = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', r => { if (!r.url().startsWith(base + '/')) external.push(r.url()); });
  await page.goto(base + '/web/');
  await page.getByRole('link', {name: /Evidence Review/}).click();
  const rows = page.locator('#review-results button'); await rows.first().waitFor();
  assert.equal(await rows.count(), snapshot.records.length);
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
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
  await page.getByRole('button', {name: 'Clear'}).click();
  await select.selectOption('REJECTED'); await page.getByRole('combobox', {name: 'Experiment', exact: true}).selectOption('EXP-020');
  assert.equal(await rows.count(), 1);
  assert.equal(await page.locator('#review-detail').getByText(/Negative control only/).count(), 1);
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
  try { for (const width of [1280, 390, 320]) await check(browser, width); } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
