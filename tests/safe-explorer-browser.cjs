const {chromium}=require("playwright-core"),assert=require("node:assert/strict"),cp=require("node:child_process"),path=require("node:path"),crypto=require("node:crypto");
const BASE="http://127.0.0.1:8039",root=path.resolve(__dirname,"..");
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined});try{
  for(const width of [1280,390,320]){
    const page=await browser.newPage({viewport:{width,height:900}}),external=[],errors=[];
    page.on("pageerror",e=>errors.push(e.message));page.on("request",r=>{if(!r.url().startsWith(BASE+"/"))external.push(r.url());});
    await page.goto(BASE+"/web/?record=exp019-correlations");
    await page.getByText("Equality test · REJECTED",{exact:true}).waitFor();
    await page.waitForFunction(()=>[...document.querySelectorAll(".domain-grid img")].length===6&&[...document.querySelectorAll(".domain-grid img")].every(i=>i.complete&&i.naturalWidth>0));
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
    const result=await page.evaluate(async()=>{
      const r=await fetch("/query/v0.1/impact?kind=entity&value=artifact-exp019-replay");
      return {status:r.status,body:await r.text(),root:(await fetch("/")).status,git:(await fetch("/.git/config")).status,script:(await fetch("/scripts/local_query_api.py")).status};
    });
    const expected=cp.execFileSync(process.env.PYTHON||"python",["-B",path.join(root,"scripts/source_impact.py"),"entity","artifact-exp019-replay"],{encoding:"utf8"});
    assert.equal(result.status,200);assert.equal(result.body,expected);assert.deepEqual([result.root,result.git,result.script],[404,404,404]);
    assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
    console.log("PASS safe Explorer actual same-origin query, exact CLI bytes, denied root/private code and no overflow",width);
    await page.close();
  }
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
