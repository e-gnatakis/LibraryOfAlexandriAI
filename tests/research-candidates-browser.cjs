const {chromium}=require("playwright-core"),assert=require("node:assert/strict");
const BASE="http://127.0.0.1:8039";
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined});try{
  for(const width of [1280,390,320]){
    const page=await browser.newPage({viewport:{width,height:900}}),external=[],errors=[];
    page.on("pageerror",e=>errors.push(e.message));page.on("request",r=>{if(!r.url().startsWith(BASE+"/"))external.push(r.url());});
    await page.goto(BASE+"/web/");
    await page.getByRole("link",{name:"Research Candidates ↗"}).click();
    await page.getByText("6 bibliographic identities; 5 claim candidates").waitFor();
    await page.keyboard.press("Tab");
    await page.getByLabel("Search recorded titles, identifiers and scope").focus();
    await page.keyboard.type("10.2307/1005532");
    await page.getByText("1 bibliographic identities; 1 claim candidates").waitFor();
    await page.getByText(/distinct declared lineage/).waitFor();
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
    await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(()=>document.activeElement.id),"clear");
    await page.keyboard.press("Enter");
    await page.getByText("6 bibliographic identities; 5 claim candidates").waitFor();
    assert.equal(await page.evaluate(()=>document.activeElement.id),"candidate-search");
    await page.keyboard.type("10.1063/5.0279860");
    await page.getByText("1 bibliographic identities; 1 claim candidates").waitFor();
    await page.locator("#claims article").getByText(/coarse premise INCONCLUSIVE/).first().waitFor();
    await page.locator("#claims article").getByText("cd19771b0b80c5f31d3ae88a9b705839ad13053861094aedf36ea789631bf2cd",{exact:true}).waitFor();
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
    await page.getByRole("button",{name:"Clear"}).click();
    await page.getByText("6 bibliographic identities; 5 claim candidates").waitFor();
    assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
    await page.route("**/research-candidates.json",route=>route.fulfill({status:200,body:"{}"}));
    await page.reload();
    await page.getByRole("alert").waitFor();
    assert.equal(await page.locator("article").count(),0);
    console.log("PASS catalog search, keyboard, snapshot tamper and no overflow",width);
    await page.close();
  }
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
