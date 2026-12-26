const { chromium }=require("playwright-core");
const assert=require("node:assert/strict");
const BASE="http://127.0.0.1:8039";
async function check(browser,width){
  const page=await browser.newPage({viewport:{width,height:900}});
  page.setDefaultTimeout(10000);
  const external=[],errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{if(!r.url().startsWith(BASE+"/"))external.push(r.url());});
  for(const id of ["noaa-marine-co2-decade-contrast","claim-palmer-penguin-sample-body-mass"]){
    await page.goto(BASE+"/web/?record="+id);
    const archive=page.getByRole("link",{name:"Inspect mixed workflow archive",exact:true});
    await archive.waitFor();await archive.click();
    await page.getByText("Reviewed workflow and case archive bytes match. No workflow executed by this page.",{exact:true}).waitFor();
    assert.equal(await page.getByRole("heading",{name:"Complete workflow",exact:true}).count(),1);
    assert.deepEqual(await page.locator(".workflow-decision").allTextContents(),["REJECTED","ACCEPTED","REJECTED","ACCEPTED","ACCEPTED","ACCEPTED"]);
    assert.equal(await page.getByRole("link",{name:"packet.json",exact:true}).getAttribute("href"),"../experiments/mixed-workflow/complete/packet.json");
    const button=page.getByRole("button",{name:"Deliberately blocked workflow"});
    await button.focus();await button.press("Enter");
    assert.equal(await page.evaluate(()=>document.activeElement.id),"workflow-detail");
    assert.equal(await button.getAttribute("aria-pressed"),"true");
    assert.deepEqual(await page.locator(".workflow-decision").allTextContents(),["REJECTED","ACCEPTED","REJECTED","ACCEPTED","ACCEPTED","NOT_RUN"]);
    assert.equal(await page.getByText(/required ACCEPTED, observed REJECTED. No replay envelope/).count(),1);
    assert.equal(await page.getByText(/Recorded plan exit code: 1/).count(),1);
    assert.equal(await page.getByRole("link",{name:"receipt.json",exact:true}).getAttribute("href"),"../experiments/mixed-workflow/blocked/receipt.json");
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
    if(process.env.SCREENSHOT_DIR)await page.screenshot({path:process.env.SCREENSHOT_DIR+"/workflow-"+width+".png"});
  }
  assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
  console.log("PASS workflow navigation, exact decisions, focus, no overflow",width);
  await page.close();
}
async function unavailable(browser,pattern,altered){
  const page=await browser.newPage({viewport:{width:390,height:900}});
  await page.route(pattern,route=>altered?route.fulfill({contentType:"application/json",body:"{}"}):route.fulfill({status:404}));
  await page.goto(BASE+"/web/workflows.html?variant=blocked");
  await page.getByText("Workflow archive unavailable; no status inferred.",{exact:true}).waitFor();
  assert.equal(await page.locator(".workflow-decision").count(),0);
  assert.equal(await page.locator("#workflow-content").isVisible(),false);
  await page.close();
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined});
  try {
    for(const width of [1280,390,320])await check(browser,width);
    await unavailable(browser,"**/web/workflow-review.json",true);
    await unavailable(browser,"**/web/workflow-review.json",false);
    await unavailable(browser,"**/experiments/mixed-workflow/blocked/receipt.json",true);
    await unavailable(browser,"**/experiments/rational-palmer/archive/gentoo-accepted/record.json",false);
    console.log("PASS altered/missing workflow summary and archive files fail unavailable");
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
