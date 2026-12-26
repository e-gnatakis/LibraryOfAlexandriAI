const {test}=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),cp=require("node:child_process"),crypto=require("node:crypto");
const root=path.resolve(__dirname,".."),api=require("../web/claim-comparison-query.js");
const read=n=>JSON.parse(fs.readFileSync(path.join(root,n)));
const data={...Object.fromEntries(["entities","relations","discoveries"].map(n=>[n,read("registry/"+n+".json")[n]])),review:read("web/evidence-review.json"),auxiliary:[read("web/auxiliary-review.json"),read("web/palmer-auxiliary-review.json")]};
const fixture=read("examples/claim-comparison/frozen-targets.json");
test("actual pinned archive summaries, frozen selections, Python/JS complete result parity",()=>{
  for(const [name,pin] of Object.entries(api.ARCHIVES))assert.equal(crypto.createHash("sha256").update(fs.readFileSync(path.join(root,name))).digest("hex"),pin);
  for(const c of fixture.cases){
    const r=api.compare(data,c.select);
    assert.deepEqual(r.query.claim_ids,c.claim_ids);
    assert.deepEqual(r.claims.map(x=>x.discovery.assessment.formal_verification),c.formal);
    assert.deepEqual(r.claims.map(x=>x.staged_exact_target.map(v=>v.recorded_status)),c.staged_exact_statuses);
    assert.deepEqual(r.claims.map(x=>x.staged_topic_only.map(v=>v.recorded_status)),c.staged_topic_statuses);
    assert.deepEqual(r.claims.map(x=>x.auxiliary_archived_cases.map(v=>v.status)),c.auxiliary_statuses);
    const py=JSON.parse(cp.execFileSync(process.env.PYTHON||"python",["-B",path.join(root,"scripts/claim_comparison.py"),...c.select],{encoding:"utf8"}));assert.deepEqual(r,py);
  }
  for(const c of fixture.unknown_or_duplicate)assert.throws(()=>api.compare(data,c));
  const r=api.compare(data,fixture.cases[1].select,3,10,1);assert.equal(r.pairs[0].forward.status,"truncated");assert.equal(r.pairs[0].reverse.status,"truncated");
});
