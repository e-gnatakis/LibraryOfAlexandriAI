"use strict";
const WORKFLOW_REVIEW_SHA256 = "cc1776103b377ff36fb4f8a46b796c2db0dc4bfa60e0791caa8a36f936147215";
const BASE="../experiments/mixed-workflow/";
const variants=["complete","blocked"];
const names=["plan.json","report.json","receipt.json","packet.json"];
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
function context(id) { return id==="claim-noaa-marine-co2-decade-contrast"?"NOAA published annual means":"Palmer observed sample mean mass"; }
function show(doc,focus=false) {
  const variant=doc.variant,blocked=variant==="blocked",d=doc.archived_decisions;
  document.querySelectorAll("[data-variant]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.variant===variant)));
  $("#workflow-detail").innerHTML='<p class="eyebrow">ARCHIVED WORKFLOW · '+esc(doc.archived_plan_status)+'</p><h2>'+
    (blocked?"Deliberately blocked workflow":"Complete workflow")+'</h2><p>'+
    (blocked?"Five checks executed. The final Gentoo positive assertion was deliberately blocked; no envelope exists for that step.":"All six checks executed according to the recorded expectations.")+
    '</p><div class="workflow-counts">'+[[doc.archived_counts.executed,"Executed"],[d.ACCEPTED||0,"Accepted"],[d.REJECTED||0,"Synthetic rejections"],[doc.archived_counts.not_run,"Not run"]].map(([n,label])=>'<div><strong>'+esc(n)+'</strong><span>'+esc(label)+'</span></div>').join("")+'</div>'+
    '<p>Recorded plan exit code: '+(blocked?"1":"0")+'. The archived decisions concern bounded arithmetic only, not a population, causal or scientific dependency.</p>'+
    '<h3>Ordered archived decisions</h3>'+doc.source_case_mapping.map((row,i)=>{
      const isBlocked=row.archived_state==="NOT_RUN";
      return '<article class="workflow-step"><h4>'+esc(i+1)+'. '+esc(row.step_id)+'</h4><p>'+esc(context(row.source_claim_context_only))+' · '+esc(row.method)+'</p>'+
        '<p>Expected: <strong>'+esc(row.expected_status)+'</strong> · Recorded: <strong class="workflow-decision">'+esc(row.archived_decision_status)+'</strong> · '+esc(row.archived_state)+'</p>'+
        (row.synthetic_negative?'<p>Deliberately false assertion; expected negative control, not new negative scientific evidence.</p>':'')+
        (isBlocked?'<p>Blocked by <code>'+esc(row.blocked_by[0].step_id)+'</code>: required '+esc(row.blocked_by[0].required_status)+', observed '+esc(row.blocked_by[0].observed_status)+'. No replay envelope for this step.</p>':'')+
        '<p>AXIOM-local claim ID: <code>'+esc(row.claim_id)+'</code></p><p>'+
        ["artifact","record","report"].map(role=>link(row[role].path,role==="artifact"?"Assertion":role==="record"?"Portable CVR":"Recorded case report")).join(" · ")+'</p>'+
        '<details><summary>Exact source and archive digests</summary><p>Source <code>'+esc(row.source_sha256)+'</code><br>Design <code>'+esc(row.design_sha256)+'</code><br>Manifest <code>'+esc(row.manifest_sha256)+'</code></p>'+
        ["artifact","record","report"].map(role=>'<p>'+esc(role)+' · SHA-256 <code>'+esc(row[role].sha256)+'</code></p>').join("")+'</details></article>';
    }).join("")+'<h3>Archived workflow files</h3>'+doc.artifacts.map(row=>'<p class="workflow-file">'+link(row.path,row.path.split("/").at(-1))+' · '+esc(row.size_bytes)+' bytes<br>SHA-256 <code>'+esc(row.sha256)+'</code></p>').join("")+
    '<p>AXIOM replay revision <code>'+esc(doc.axiom_replay_revision)+'</code> · tree <code>'+esc(doc.axiom_replay_tree)+'</code></p>'+
    '<p>Plan schema SHA-256 <code>'+esc(doc.plan_schema_sha256)+'</code><br>Receipt schema SHA-256 <code>'+esc(doc.receipt_schema_sha256)+'</code></p><p><a href="../experiments/mixed-workflow/README.md">Independent actual replay instructions</a></p>';
  if(focus)$("#workflow-detail").focus();
}
async function load() {
  try {
    const raw=await checked("./workflow-review.json",WORKFLOW_REVIEW_SHA256,null,65536);
    const data=JSON.parse(new TextDecoder().decode(raw));
    if(data.format!=="LIBRARY-WORKFLOW-EXPLORER/0.1" || data.variants.length!==2 ||
        data.actual_workflow_replayed_by_ui!==false || data.canonical_promotion_authorized!==false) throw Error("unexpected reviewed scope");
    // All paths constructed from fixed local variant and role names; never
    // use received snapshot paths to select a URL. Hash-check archive bytes,
    // but do not parse them or execute any workflow.
    await Promise.all(variants.flatMap(variant=>{
      const doc=data.variants.find(d=>d.variant===variant);
      if(!doc || doc.artifacts.length!==names.length)throw Error("unexpected archive set");
      return names.map(name=>{
        const path="experiments/mixed-workflow/"+variant+"/"+name;
        const row=doc.artifacts.find(x=>x.path===path);
        if(!row)throw Error("missing fixed archive role");
        return checked(BASE+variant+"/"+name,row.sha256,row.size_bytes);
      });
    }));
    const complete=data.variants.find(d=>d.variant==="complete");
    const cases=[
      ["finite-noaa-negative","finite-noaa","negative"],
      ["finite-noaa-accepted","finite-noaa","accepted"],
      ["rational-palmer-gentoo-synthetic-negative","rational-palmer","gentoo-synthetic-negative"],
      ["rational-palmer-adelie-accepted","rational-palmer","adelie-accepted"],
      ["rational-palmer-chinstrap-accepted","rational-palmer","chinstrap-accepted"],
      ["rational-palmer-gentoo-accepted","rational-palmer","gentoo-accepted"]
    ];
    await Promise.all(cases.flatMap(([step,archive,name])=>{
      const row=complete.source_case_mapping.find(x=>x.step_id===step);
      if(!row)throw Error("missing fixed source case");
      return [["artifact",name+"-assertion.json"],["record",name+"/record.json"],["report",name+"/report.json"]].map(([role,member])=>{
        const path="experiments/"+archive+"/archive/"+member;
        if(row[role].path!==path)throw Error("unexpected fixed case path");
        return checked("../"+path,row[role].sha256,null,131072);
      });
    }));
    $("#workflow-status").textContent="Reviewed workflow and case archive bytes match. No workflow executed by this page.";
    $("#workflow-content").hidden=false;
    const requested=new URLSearchParams(location.search).get("variant");
    show(data.variants.find(d=>d.variant===(variants.includes(requested)?requested:"complete")));
    document.querySelectorAll("[data-variant]").forEach(button=>button.addEventListener("click",()=>show(data.variants.find(d=>d.variant===button.dataset.variant),true)));
  } catch(e) {
    $("#workflow-status").textContent="";
    $("#workflow-content").hidden=true;
    $("#workflow-detail").textContent="";
    $("#workflow-error").hidden=false;
    $("#workflow-error").textContent="Workflow archive unavailable; no status inferred.";
  }
}
load();
