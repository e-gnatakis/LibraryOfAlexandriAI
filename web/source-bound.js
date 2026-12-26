"use strict";
const SOURCE_BOUND_SHA256 = "a8d51d095010a408f1420d0289f699287561e01beb38a46ac618cc40deb10646";
const $=s=>document.querySelector(s);
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function hash(raw) {
  return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw))).map(n=>n.toString(16).padStart(2,"0")).join("");
}
async function checked(url,pin,size,limit=1048576) {
  const response=await fetch(url,{redirect:"error"});
  if(!response.ok || !globalThis.crypto?.subtle) throw Error("missing archived bytes");
  const declared=response.headers.get("Content-Length");
  if(declared!==null && (!/^\d+$/.test(declared)||Number(declared)>limit))throw Error("archive body too large");
  const reader=response.body?.getReader();
  if(!reader)throw Error("archive stream unavailable");
  const chunks=[];let total=0;
  try {
    while(true) {
      const {done,value}=await reader.read();
      if(done)break;
      total+=value.byteLength;
      if(total>limit){await reader.cancel();throw Error("archive body too large");}
      chunks.push(value);
    }
  } finally {reader.releaseLock();}
  const raw=new Uint8Array(total);let position=0;
  for(const chunk of chunks){raw.set(chunk,position);position+=chunk.byteLength;}
  if(raw.byteLength>limit || (size!==null && raw.byteLength!==size) || await hash(raw)!==pin)
    throw Error("archive digest or size mismatch");
  return raw;
}
function link(path,text) {return '<a href="'+esc("../"+path)+'">'+esc(text)+'</a>';}
const BASE="experiments/source-bound-workflow/";
const variants=["complete","blocked"];
const specNames=["noaa-annual-claim-accepted","noaa-annual-claim-negative","palmer-claim-adelie-accepted","palmer-claim-chinstrap-accepted","palmer-claim-gentoo-accepted","palmer-claim-gentoo-synthetic-negative"];
const assertionNames=["finite-noaa/archive/accepted-assertion.json","finite-noaa/archive/negative-assertion.json",
  ...["adelie-accepted","chinstrap-accepted","gentoo-accepted","gentoo-synthetic-negative"].map(name=>"rational-palmer/archive/"+name+"-assertion.json")];
const paths=[...variants.flatMap(v=>[...["bindings.json","source-report.json","packet.json"].map(n=>BASE+v+"/"+n),
  "experiments/mixed-workflow/"+v+"/plan.json","experiments/mixed-workflow/"+v+"/report.json"]),
  ...specNames.map(n=>BASE+"claims/examples/library-plans/"+n+".json"),...assertionNames.map(n=>"experiments/"+n),
  "data/noaa-co2/co2_annmean_gl.csv","data/palmer-penguins/penguins_raw.csv"];
function show(doc,focus=false){
  const blocked=doc.variant==="blocked";
  document.querySelectorAll("[data-variant]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.variant===doc.variant)));
  $("#source-detail").innerHTML='<p class="eyebrow">ARCHIVED · '+esc(doc.archived_plan_status)+'</p><h2>'+
    (blocked?"Deliberately blocked source-bound workflow":"Complete source-bound workflow")+'</h2>'+
    '<div class="workflow-counts">'+[[doc.archived_counts.mapped,"Source mappings matched"],[doc.archived_counts.executed,"Backends executed"],[doc.archived_counts.not_run,"Backends not run"]].map(([n,label])=>'<div><strong>'+esc(n)+'</strong><span>'+esc(label)+'</span></div>').join("")+'</div>'+
    '<p>'+(blocked?"The Gentoo positive assertion maps correctly to the pinned source but its backend was NOT_RUN: a deliberately false prerequisite required ACCEPTED from the negative control that yielded REJECTED.":"All six source mappings match and all six eligible backends ran according to their expected outcomes.")+'</p>'+
    '<p>Recorded plan exit code: '+(blocked?"1":"0")+'. The archived #38 plan-report SHA-256 remains <code>'+esc(doc.legacy_plan_report_sha256)+'</code>.</p>'+
    '<h3>Separate source and backend decisions</h3>'+doc.mappings.map((row,i)=>{
      const claimPath=BASE+"claims/"+row.claim.path;
      const result=row.profile==="annual-co2"?
        row.derived.map(x=>esc(x.start)+"–"+esc(x.end)+": "+esc(x.mean_millippm)+" millippm ("+esc(x.observations)+" annual values)").join("; "):
        "Male "+esc(row.derived.male.sum_g)+" g / "+esc(row.derived.male.n)+"; female "+esc(row.derived.female.sum_g)+" g / "+esc(row.derived.female.n)+
        "; exact observed difference "+esc(row.derived.actual_difference_g.num)+"/"+esc(row.derived.actual_difference_g.den)+" g.";
      return '<article class="workflow-step"><h4>'+esc(i+1)+'. '+esc(row.id)+'</h4><p>Source mapping: <strong class="source-mapping">'+esc(row.mapping_status)+'</strong></p>'+
        '<p>Backend state: <strong class="source-backend">'+esc(row.backend_state)+'</strong> · Decision: <strong class="source-decision">'+esc(row.backend_decision_status)+'</strong></p>'+
        '<p>'+result+'</p><p>'+link(row.source.path,"Pinned source CSV")+' · '+link(claimPath,"Typed claim specification")+' · '+link(row.assertion.path,"Exact archived assertion")+'</p>'+
        '<details><summary>Exact mapping evidence digests</summary><p>Source SHA-256 <code>'+esc(row.source.sha256)+'</code><br>Typed claim SHA-256 <code>'+esc(row.claim.sha256)+'</code><br>Assertion SHA-256 <code>'+esc(row.assertion.sha256)+'</code><br>Mapping schema SHA-256 <code>'+esc(row.mapping_schema_sha256)+'</code><br>Assertion schema SHA-256 <code>'+esc(row.assertion_schema_sha256)+'</code></p></details></article>';
    }).join("")+'<h3>Source-bound archive</h3><p>'+link(BASE+doc.variant+"/bindings.json","Binding manifest")+' · '+link(BASE+doc.variant+"/source-report.json","Source-bound report")+' · '+link(BASE+doc.variant+"/packet.json","Transport packet")+'</p>'+
    '<p>AXIOM #41 replay revision <code>'+esc(doc.axiom_revision)+'</code> · tree <code>'+esc(doc.axiom_tree)+'</code></p><p><a href="../experiments/source-bound-workflow/README.md">Independent actual replay instructions</a></p>';
  if(focus)$("#source-detail").focus();
}
async function load(){
  try{
    const raw=await checked("./source-bound-review.json",SOURCE_BOUND_SHA256,null,65536);
    const data=JSON.parse(new TextDecoder().decode(raw));
    if(data.format!=="LIBRARY-SOURCE-BOUND-EXPLORER/0.1"||data.variants.length!==2||data.files.length!==paths.length||
       data.actual_axiom_replayed_by_ui!==false||data.canonical_promotion_authorized!==false)throw Error("unexpected reviewed scope");
    await Promise.all(paths.map(path=>{
      const row=data.files.find(x=>x.path===path);if(!row)throw Error("missing fixed source-bound file");
      return checked("../"+path,row.sha256,row.size_bytes,1048576);
    }));
    $("#source-status").textContent="Reviewed source and archive bytes match. No source mapping or backend executed by this page.";
    $("#source-content").hidden=false;
    const requested=new URLSearchParams(location.search).get("variant");
    show(data.variants.find(d=>d.variant===(variants.includes(requested)?requested:"complete")));
    document.querySelectorAll("[data-variant]").forEach(button=>button.addEventListener("click",()=>show(data.variants.find(d=>d.variant===button.dataset.variant),true)));
  }catch(e){
    $("#source-status").textContent="";$("#source-content").hidden=true;$("#source-detail").textContent="";
    $("#source-error").hidden=false;$("#source-error").textContent="Source-bound archive unavailable; no mapping or backend status inferred.";
  }
}
load();
