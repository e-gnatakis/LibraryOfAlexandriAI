const {test}=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const root=path.resolve(__dirname,".."),app=require("../web/app.js"),state=app.state;
for(const n of ["repositories","entities","relations","discoveries"])state[n]=require("../registry/"+n+".json")[n];
state.records=app.makeRecords();
test("real exact frozen matched fields preserve legacy ranks and ordering",()=>{
  const raw=fs.readFileSync(path.join(root,"examples/search-explainability/frozen-targets.json"));
  assert.equal(crypto.createHash("sha256").update(raw).digest("hex"),"64d7fb24397fe90a592d05490b38bf4607ce7178f667838c4b6902ac8ed994e1");
  const fixture=JSON.parse(raw);
  for(const c of fixture.cases){state.query=c.query;state.filter="all";assert.deepEqual(app.matchingRows().map(r=>({id:r.item.id,score:r.score,matched_fields:r.matched_fields})),c.rows);}
  state.query="2506.13131";state.filter="paper";assert.deepEqual(app.matchingRows().map(r=>r.item.id),["paper-alphaevolve-2025"]);
  state.query="";state.filter="all";assert.ok(app.matchingRows().every(r=>r.score===1&&r.matched_fields.length===0));
});
