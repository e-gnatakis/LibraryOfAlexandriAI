const {test}=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),cp=require("node:child_process"),crypto=require("node:crypto");
const root=path.resolve(__dirname,".."),api=require("../web/source-impact-query.js");
const data=Object.fromEntries(["entities","relations","discoveries"].map(n=>[n,JSON.parse(fs.readFileSync(path.join(root,"registry",n+".json")))[n]]));
const fixture=JSON.parse(fs.readFileSync(path.join(root,"examples/source-impact/frozen-targets.json")));
test("actual registry pins and independently frozen targets; Python/JS full result parity",()=>{
  for(const [name,pin] of Object.entries(api.PINS))assert.equal(crypto.createHash("sha256").update(fs.readFileSync(path.join(root,"registry",name))).digest("hex"),pin);
  for(const c of fixture.cases){
    const r=api.query(data,c.kind,c.value,c.hops);assert.equal(r.status,"found");
    assert.deepEqual(r.claims.map(x=>x.claim_entity_id),c.claims);
    assert.deepEqual(r.relations.map(x=>x.id),c.edges);
    assert.deepEqual(r.relations.map(x=>[x.subject,x.predicate,x.object].join("|")),c.directions);
    const py=JSON.parse(cp.execFileSync(process.env.PYTHON||"python",["-B",path.join(root,"scripts/source_impact.py"),c.kind,c.value,"--hops",String(c.hops)],{encoding:"utf8"}));
    assert.deepEqual(r,py);
  }
  for(const [kind,value] of fixture.unknown){const r=api.query(data,kind,value);assert.equal(r.status,"no_exact_match");assert.deepEqual(r.claims,[]);}
  const r=api.query(data,"entity","artifact-exp019-replay",1,1);
  assert.equal(r.status,"truncated");assert.equal(r.complete_within_bounds,false);assert.equal(r.relations.length,1);
  assert.throws(()=>api.query(data,"url","javascript:alert(1)"));
});
