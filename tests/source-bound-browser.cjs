const {chromium}=require("playwright-core");
const assert=require("node:assert/strict");
const BASE="http://127.0.0.1:8039";
async function check(browser,width){
  const page=await browser.newPage({viewport:{width,height:900}});page.setDefaultTimeout(10000);
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.goto(BASE+"/web/workflows.html");
  await page.getByRole("link",{name:/Inspect source mapping archive/}).click();
  await page.getByText("Reviewed source and archive bytes match. No source mapping or backend executed by this page.",{exact:true}).waitFor();
  assert.equal(await page.locator(".source-mapping").count(),6);
  assert.deepEqual(await page.locator(".source-backend").allTextContents(),Array(6).fill("EXECUTED"));
  const button=page.getByRole("button",{name:"Deliberately blocked source-bound workflow"});
  await button.focus();await button.press("Enter");
  assert.equal(await page.evaluate(()=>document.activeElement.id),"source-detail");
  assert.deepEqual(await page.locator(".source-mapping").allTextContents(),Array(6).fill("MATCHES_PINNED_ASSERTION"));
  assert.deepEqual(await page.locator(".source-backend").allTextContents(),[...Array(5).fill("EXECUTED"),"NOT_RUN"]);
  assert.deepEqual(await page.locator(".source-decision").allTextContents(),["REJECTED","ACCEPTED","REJECTED","ACCEPTED","ACCEPTED","NOT_RUN"]);
  assert.equal(await page.getByRole("link",{name:"Source-bound report",exact:true}).getAttribute("href"),"../experiments/source-bound-workflow/blocked/source-report.json");
  const dimensions=await page.evaluate(()=>{
    const width=document.documentElement.clientWidth;
    const offending=[...document.querySelectorAll("body *")].filter(e=>{
      const r=e.getBoundingClientRect();return r.width>0 && (r.right>width+1 || r.width>width+1);
    }).slice(0,12).map(e=>({tag:e.tagName,id:e.id,width:e.getBoundingClientRect().width,right:e.getBoundingClientRect().right}));
    return {scrollWidth:document.documentElement.scrollWidth,offending};
  });
  assert.equal(dimensions.scrollWidth,width,JSON.stringify(dimensions.offending));
  const readme=page.getByRole("link",{name:/NOEMA reported quantity associations/});
  const [response]=await Promise.all([page.waitForNavigation(),readme.click()]);
  assert.equal(response.status(),200);assert.equal(response.url(),BASE+"/experiments/noema-quantity-bridge/README.md");
  assert.equal(require("node:crypto").createHash("sha256").update(await response.body()).digest("hex"),"b03ad43d0321a52305f9fd12df80a50000e44d9b0e411c8776d7e5f0cc0694b0");
  assert.match(await page.locator("body").innerText(),/not zero uncertainty/);
  assert.deepEqual(errors,[]);
  console.log("PASS source-bound mapped-vs-executed distinction, focus and no overflow",width);
  await page.close();
}
async function unavailable(browser,pattern,missing){
  const page=await browser.newPage({viewport:{width:390,height:900}});
  await page.route(pattern,route=>missing?route.fulfill({status:404}):route.fulfill({contentType:"application/json",body:"{}"}));
  await page.goto(BASE+"/web/source-bound.html?variant=blocked");
  await page.getByText("Source-bound archive unavailable; no mapping or backend status inferred.",{exact:true}).waitFor();
  assert.equal(await page.locator(".source-mapping").count(),0);
  assert.equal(await page.locator("#source-content").isVisible(),false);await page.close();
}
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined});
  try{for(const width of [1280,390,320])await check(browser,width);
      await unavailable(browser,"**/web/source-bound-review.json",false);
      await unavailable(browser,"**/experiments/source-bound-workflow/blocked/source-report.json",false);
      await unavailable(browser,"**/data/palmer-penguins/penguins_raw.csv",true);
      console.log("PASS altered/missing source-bound/archive bytes unavailable");
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
