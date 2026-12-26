const {chromium}=require("playwright-core"),assert=require("node:assert/strict"),cp=require("node:child_process"),path=require("node:path");
const BASE="http://127.0.0.1:8039",root=path.resolve(__dirname,"..");
async function check(browser,width){
  const page=await browser.newPage({viewport:{width,height:900},acceptDownloads:true});page.setDefaultTimeout(15000);
  const external=[],errors=[];page.on("pageerror",e=>errors.push(e.message));page.on("request",r=>{if(!r.url().startsWith(BASE+"/"))external.push(r.url());});
  await page.goto(BASE+"/web/graph.html?entity=artifact-exp019-replay");
  const link=page.getByRole("link",{name:"Discover source impact",exact:true});await link.waitFor();await link.click();
  await page.getByText("Reviewed registry bytes match. No external source fetched or scientific method executed.",{exact:true}).waitFor();
  await page.getByText("Found 2 connected claim records and 2 neighborhood edges within 1 hop.",{exact:true}).waitFor();
  assert.deepEqual(await page.locator(".impact-predicate").allTextContents(),["— contradicts →","— supports →"]);
  assert.deepEqual(await page.locator(".impact-comparison").allTextContents(),["REJECTED","ACCEPTED"]);
  assert.deepEqual(await page.locator(".impact-claim").evaluateAll(els=>els.map(e=>e.dataset.claimId)),["claim-exp019-correlations","claim-exp019-qmaps"]);
  const download=page.waitForEvent("download");await page.getByRole("button",{name:"Download exact query JSON",exact:true}).click();
  const file=await download,stream=await file.createReadStream(),parts=[];for await(const chunk of stream)parts.push(chunk);
  const actual=JSON.parse(Buffer.concat(parts));const py=JSON.parse(cp.execFileSync(process.env.PYTHON||"python",["-B",path.join(root,"scripts/source_impact.py"),"entity","artifact-exp019-replay"],{encoding:"utf8"}));assert.deepEqual(actual,py);
  const button=page.getByRole("button",{name:"Palmer raw dataset",exact:true});await button.focus();await button.press("Enter");
  await page.getByText("Found 1 connected claim record and 2 neighborhood edges within 2 hops.",{exact:true}).waitFor();
  assert.equal(await page.evaluate(()=>document.activeElement.id),"impact-result");
  assert.deepEqual(await page.locator(".impact-predicate").allTextContents(),["— depends_on →","— contains →"]);
  assert.equal(await page.getByText(/In the pinned Palmer Penguins raw distribution/).count(),1);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
  const noaa=page.getByRole("button",{name:"NOAA annual evidence",exact:true});await noaa.click();
  assert.equal(await page.locator(".impact-edge").count(),0);
  assert.equal(await page.locator(".impact-claim").count(),1);
  assert.equal(await page.getByText(/ev-noaa-annual · official_dataset/).count(),1);
  await page.locator("#impact-kind").selectOption("url");
  await page.locator("#impact-hops").selectOption("1");
  await page.locator("#impact-value").fill("https://github.com/allisonhorst/palmerpenguins/blob/8957207b78d6ccd1b4654a9dd9c9041b657478ab/inst/extdata/penguins_raw.csv");
  await page.getByRole("button",{name:"Find recorded evidence"}).click();
  await page.getByText("Found 1 connected claim record and 3 neighborhood edges within 1 hop.",{exact:true}).waitFor();
  assert.equal(await page.locator(".impact-edge").count(),3);
  assert.equal(await page.getByText(/ev-palmer-penguin-source · author_distributed_primary_observations/).count(),1);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
  await page.locator("#impact-value").fill("https://doi.org/10.1371/journal.pone.0090081/");
  await page.getByRole("button",{name:"Find recorded evidence"}).click();
  await page.getByText("No exact match in this reviewed snapshot.",{exact:true}).waitFor();
  assert.equal(await page.locator(".impact-claim").count(),0);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
  assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
  console.log("PASS actual source-impact navigation, direction, scoped claims, JSON parity, focus, exact no-match, no overflow",width);
  await page.close();
}
async function unavailable(browser,file,changed){
  const page=await browser.newPage({viewport:{width:390,height:900}});
  await page.route("**/registry/"+file,r=>changed?r.fulfill({contentType:"application/json",body:"{}"}):r.fulfill({status:404}));
  await page.goto(BASE+"/web/source-impact.html");await page.getByText("Source impact unavailable; reviewed registry bytes could not be verified. No relationships inferred.",{exact:true}).waitFor();
  assert.equal(await page.locator("#impact-content").isVisible(),false);assert.equal(await page.locator(".impact-edge").count(),0);await page.close();
}
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined});try{
  for(const width of [1280,390,320])await check(browser,width);
  await unavailable(browser,"relations.json",true);await unavailable(browser,"discoveries.json",false);await unavailable(browser,"verification-records.json",true);
  console.log("PASS tampered/missing registry snapshot fails unavailable");
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
