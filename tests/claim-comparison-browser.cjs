const {chromium}=require("playwright-core"),assert=require("node:assert/strict"),cp=require("node:child_process"),path=require("node:path");
const BASE="http://127.0.0.1:8039",root=path.resolve(__dirname,"..");
async function check(browser,width){
  const page=await browser.newPage({viewport:{width,height:900},acceptDownloads:true});page.setDefaultTimeout(15000);
  const external=[],errors=[];page.on("pageerror",e=>errors.push(e.message));page.on("request",r=>{if(!r.url().startsWith(BASE+"/"))external.push(r.url());});
  await page.goto(BASE+"/web/?record=exp019-qmaps");
  const link=page.getByRole("link",{name:"Compare this claim with another ↗",exact:true});await link.waitFor();await link.click();
  await page.getByText("Reviewed registry and archive summary bytes match. No underlying artifact replay or scientific assessment performed.",{exact:true}).waitFor();
  assert.equal(await page.locator("#claim-one").inputValue(),"claim-exp019-qmaps");
  assert.equal(await page.locator("#claim-two").inputValue(),"");
  await page.locator("#claim-two").selectOption("claim-exp019-correlations");
  await page.getByRole("button",{name:"Compare exact claims",exact:true}).click();
  await page.getByRole("heading",{name:"Recorded claims side by side",exact:true}).waitFor();
  assert.equal(await page.locator(".compare-claim").count(),2);assert.equal(await page.locator(".compare-shared").count(),2);
  assert.deepEqual(await page.locator(".compare-path-status").allTextContents(),["no_path_within_filters · complete within stated bounds","no_path_within_filters · complete within stated bounds"]);
  assert.equal(await page.locator(".compare-staged").count(),2);
  assert.equal(await page.locator(".compare-staged summary").first().innerText().then(s=>s.includes("ACCEPTED")),true);
  assert.equal(await page.locator(".compare-staged summary").last().innerText().then(s=>s.includes("REJECTED")),true);
  const download=page.waitForEvent("download");await page.getByRole("button",{name:"Download exact comparison JSON",exact:true}).click();
  const file=await download,stream=await file.createReadStream(),parts=[];for await(const chunk of stream)parts.push(chunk);
  const actual=JSON.parse(Buffer.concat(parts));const py=JSON.parse(cp.execFileSync(process.env.PYTHON||"python",["-B",path.join(root,"scripts/claim_comparison.py"),"claim-exp019-qmaps","claim-exp019-correlations"],{encoding:"utf8"}));assert.deepEqual(actual,py);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
  const rank=page.getByRole("button",{name:"Lower, upper and local rank bounds",exact:true});await rank.focus();await rank.press("Enter");
  await page.locator(".compare-claim").nth(2).waitFor();
  assert.equal(await page.evaluate(()=>document.activeElement.id),"compare-result");
  assert.deepEqual(await page.locator(".compare-edge").evaluateAll(els=>els.map(e=>e.dataset.edgeId)),["rel-lower-bound-constrains-alphatensor-upper-bound","rel-local-optimality-constrains-rank46-search"]);
  assert.equal(await page.locator(".compare-staged").count(),5);
  assert.equal(await page.locator(".compare-staged summary").last().innerText().then(s=>s.includes("REJECTED")),true);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
  const science=page.getByRole("button",{name:"NOAA and Palmer arithmetic",exact:true});await science.click();
  assert.equal(await page.locator(".compare-aux-case").count(),6);
  assert.equal(await page.locator(".compare-aux-case").filter({hasText:"synthetic negative control"}).count(),2);
  await page.locator("#claim-two").selectOption("claim-noaa-marine-co2-decade-contrast");
  await page.getByRole("button",{name:"Compare exact claims",exact:true}).click();
  await page.getByText("Comparison unavailable: duplicate resolved claim ID",{exact:true}).waitFor();
  assert.equal(await page.locator(".compare-claim").count(),0);
  assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
  console.log("PASS actual compare navigation, distinct scopes, two shared URLs, rank directions, auxiliary controls, JSON parity, focus, no overflow",width);
  await page.close();
}
async function unavailable(browser,file,changed){
  const page=await browser.newPage({viewport:{width:390,height:900}});
  await page.route("**/"+file,r=>changed?r.fulfill({contentType:"application/json",body:"{}"}):r.fulfill({status:404}));
  await page.goto(BASE+"/web/claim-comparison.html");await page.getByText("Comparison unavailable; reviewed snapshot bytes could not be verified. No claim conclusions inferred.",{exact:true}).waitFor();
  assert.equal(await page.locator("#compare-content").isVisible(),false);assert.equal(await page.locator(".compare-claim").count(),0);await page.close();
}
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined});try{
  for(const width of [1280,390,320])await check(browser,width);
  await unavailable(browser,"web/evidence-review.json",true);await unavailable(browser,"web/palmer-auxiliary-review.json",false);await unavailable(browser,"registry/discoveries.json",true);
  console.log("PASS tampered or missing comparison snapshot fails unavailable");
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
