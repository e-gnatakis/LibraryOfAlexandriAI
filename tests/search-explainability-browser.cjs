const {chromium}=require("playwright-core"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const BASE="http://127.0.0.1:8039",root=path.resolve(__dirname,".."),fixture=JSON.parse(fs.readFileSync(path.join(root,"examples/search-explainability/frozen-targets.json")));
async function check(browser,width){
  const page=await browser.newPage({viewport:{width,height:900}});page.setDefaultTimeout(15000);
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.goto(BASE+"/web/");await page.locator(".result-item").first().waitFor();
  await page.waitForFunction(()=>[...document.querySelectorAll(".domain-grid img")].length===6&&[...document.querySelectorAll(".domain-grid img")].every(i=>i.complete&&i.naturalWidth>0));
  await page.keyboard.press("Tab");assert.equal(await page.evaluate(()=>document.activeElement.textContent),"Skip to search");
  await page.keyboard.press("Enter");assert.equal(await page.evaluate(()=>document.activeElement.id),"search-input");
  assert.equal(await page.getByLabel("Record type",{exact:true}).isVisible(),true);
  assert.equal(await page.locator('label[for="type-filter"]').isVisible(),true);
  assert.equal(await page.locator("#result-count").getAttribute("role"),"status");
  assert.equal(await page.locator("#search-input").getAttribute("aria-describedby"),"search-hint");
  for(const c of fixture.cases){
    await page.getByRole("searchbox",{name:"Search the Library"}).fill(c.query);
    assert.deepEqual(await page.locator(".result-item").evaluateAll(els=>els.map(e=>({id:e.dataset.recordId,matched_fields:[...e.querySelectorAll(".result-match code")].map(x=>x.textContent)}))),c.rows.map(({id,matched_fields})=>({id,matched_fields})));
  }
  await page.getByRole("searchbox",{name:"Search the Library"}).fill("2506.13131");
  assert.equal(await page.locator("#result-count").innerText(),"4 matching records");
  const filter=page.getByLabel("Record type",{exact:true});await filter.selectOption("paper");
  assert.deepEqual(await page.locator(".result-item").evaluateAll(els=>els.map(e=>e.dataset.recordId)),["paper-alphaevolve-2025"]);
  const row=page.locator(".result-item").first();await row.focus();await row.press("Enter");
  assert.equal(await page.evaluate(()=>document.activeElement.id),"detail-content");
  assert.deepEqual(await row.locator(".result-match code").allTextContents(),["canonical_url","external_ids.arxiv"]);
  const contrast=await page.evaluate(()=>{
    const rgb=s=>s.match(/[\d.]+/g).slice(0,3).map(Number);
    const luminance=c=>{const t=c.map(x=>{x/=255;return x<=0.04045?x/12.92:((x+.055)/1.055)**2.4;});return .2126*t[0]+.7152*t[1]+.0722*t[2];};
    const ratio=(a,b)=>{const x=luminance(rgb(a)),y=luminance(rgb(b));return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);};
    const bg=e=>{for(let node=e;node;node=node.parentElement){const c=getComputedStyle(node).backgroundColor;if(c!=="rgba(0, 0, 0, 0)"&&c!=="transparent")return c;}return "rgb(255,255,255)";};
    return Object.fromEntries([".result-match",".result-match code",".record-id",".detail-id",".eyebrow",".search-hint",".result-summary",".footer",".pane-kicker"].map(s=>{const e=document.querySelector(s);return [s,ratio(getComputedStyle(e).color,bg(e))];}));
  });
  assert.ok(Object.values(contrast).every(x=>x>=4.5),JSON.stringify(contrast));
  await page.getByRole("searchbox",{name:"Search the Library"}).focus();
  const focus=await page.locator("#search-input").evaluate(e=>{const s=getComputedStyle(e);return {width:s.outlineWidth,style:s.outlineStyle,color:s.outlineColor};});
  assert.equal(focus.width,"3px");assert.equal(focus.style,"solid");assert.equal(focus.color,"rgb(36, 86, 166)");
  const clear=page.getByRole("button",{name:"Clear",exact:true});await clear.focus();await clear.press("Enter");
  assert.equal(await page.evaluate(()=>document.activeElement.id),"search-input");
  assert.equal(await page.locator(".result-match").count(),0);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
  assert.deepEqual(errors,[]);console.log("PASS actual search field paths/order, keyboard skip/select/clear, mobile label/live status, measured contrast, 6 images, no overflow",width,contrast);
  await page.close();
}
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined});try{for(const width of [1280,390,320])await check(browser,width);}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
