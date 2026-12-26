"use strict";
const $=s=>document.querySelector(s),api=globalThis.LibrarySourceImpact;
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function checked(name,pin){
  const response=await fetch("../registry/"+name,{redirect:"error"});
  if(!response.ok||!globalThis.crypto?.subtle)throw Error("registry unavailable");
  const limit=1048576,reader=response.body?.getReader();if(!reader)throw Error("registry stream unavailable");
  const chunks=[];let total=0;
  try{while(true){const {done,value}=await reader.read();if(done)break;total+=value.byteLength;if(total>limit){await reader.cancel();throw Error("registry too large");}chunks.push(value);}}finally{reader.releaseLock();}
  const raw=new Uint8Array(total);let offset=0;for(const c of chunks){raw.set(c,offset);offset+=c.byteLength;}
  const actual=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw))).map(n=>n.toString(16).padStart(2,"0")).join("");
  if(actual!==pin)throw Error("registry digest mismatch");
  return JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(raw));
}
const sourceLink=url=>'<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+esc(url)+'</a>';
function render(doc,focus=false){
  const direct=doc.direct_matches,matched=new Set(direct.relations.map(e=>e.id)),edges=doc.relations;
  const titles=new Map(doc.nodes.map(n=>[n.entity.id,n.entity.title]));
  const name=id=>esc(titles.get(id)||id);
  const edge=e=>'<article class="impact-edge" data-edge-id="'+esc(e.id)+'"><h4>'+name(e.subject)+' <span class="impact-predicate">— '+esc(e.predicate)+' →</span> '+name(e.object)+'</h4><p><code>'+esc(e.subject)+' → '+esc(e.object)+'</code></p><p>Recorded basis: '+esc(e.basis)+(matched.has(e.id)?' · <span class="impact-direct">Exact URL match</span>':'')+'</p><p>'+esc(e.notes)+'</p><ul>'+e.source_urls.map(u=>'<li>'+sourceLink(u)+'</li>').join("")+'</ul></article>';
  const allEdges=new Map([...direct.relations,...edges].map(e=>[e.id,e]));
  const html='<p class="eyebrow">EXACT LOOKUP · '+esc(doc.status)+'</p><h2>'+esc(doc.query.value)+'</h2>'+
    '<p class="impact-status">'+(doc.status==="no_exact_match"?"No exact match in this reviewed snapshot.":doc.status==="truncated"?"Truncated at edge expansion limit; results are partial.":'Found '+doc.claims.length+' connected claim '+(doc.claims.length===1?'record':'records')+' and '+edges.length+' neighborhood '+(edges.length===1?'edge':'edges')+' within '+doc.query.hops+' '+(doc.query.hops===1?'hop':'hops')+'.')+'</p>'+
    '<h3>Direct source matches</h3><p>'+direct.entity_ids.length+' exact entity/claim IDs or entity URLs · '+direct.relations.length+' exact relation URLs · '+direct.evidence.length+' exact evidence records.</p>'+
    direct.evidence.map(e=>'<p class="impact-direct">'+esc(e.evidence_id)+' · '+esc(e.type)+' · '+esc(e.claim_id)+' · '+sourceLink(e.url)+'</p>').join("")+
    '<p>Seeds: '+esc(doc.seed_entity_ids.join(", ")||"none")+'</p><details><summary>Connected entities ('+doc.nodes.length+')</summary><ul>'+doc.nodes.map(n=>'<li><a href="./graph.html?entity='+encodeURIComponent(n.entity.id)+'">'+esc(n.entity.title)+'</a> · '+esc(n.entity.type)+' · '+esc(n.entity.id)+' · distance '+n.distance+(n.entity.canonical_url?' · '+sourceLink(n.entity.canonical_url):'')+'</li>').join("")+'</ul></details><h3>Recorded directed relationships</h3>'+
    ([...allEdges.values()].sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0).map(edge).join("")||"<p>No recorded edges returned within this selection.</p>")+
    '<h3>Connected claim context</h3><p>These are distinct recorded claim statements and evidence descriptions; connectivity is not scientific support or contradiction.</p>'+
    doc.claims.map(c=>{const d=c.discovery;const status=d.assessment?.details?.comparison_status;
      return '<article class="impact-claim" data-claim-id="'+esc(c.claim_entity_id)+'"><h4>'+esc(d.title)+'</h4><p><code>'+esc(c.claim_entity_id)+'</code> · context distance '+c.distance+' · '+esc(d.record_status)+'</p>'+
      '<p><strong>Exact claim:</strong> '+esc(d.claim)+'</p><p><strong>Scope:</strong> '+esc(d.scope)+'</p>'+
      (status?'<p>Archived comparison target status: <strong class="impact-comparison">'+esc(status)+'</strong>. This is not a scientific truth badge.</p>':'')+
      '<p>Formal assessment: '+esc(d.assessment.formal_verification)+' · reproduction: '+esc(d.assessment.independent_reproduction)+'</p>'+
      '<details><summary>Recorded evidence and limitations</summary><ul>'+d.evidence.map(e=>'<li><strong>'+esc(e.id)+'</strong> ('+esc(e.type)+'): '+esc(e.supports)+' · '+sourceLink(e.url)+'</li>').join("")+'</ul><ul>'+d.limitations.map(l=>'<li>'+esc(l)+'</li>').join("")+'</ul></details>'+
      '<p><a href="./?record='+encodeURIComponent(c.claim_entity_id)+'">Open claim dossier ↗</a></p></article>';}).join("")+
    '<details><summary>Snapshot and query limits</summary><ul>'+doc.limitations.map(l=>'<li>'+esc(l)+'</li>').join("")+'</ul><p>Canonical records: 0 in this reviewed snapshot; not a truth judgment.</p><ul>'+Object.entries(doc.source_sha256).map(([n,p])=>'<li>'+esc(n)+' <code>'+esc(p)+'</code></li>').join("")+'</ul></details><button id="impact-download" type="button">Download exact query JSON</button>';
  $("#impact-result").innerHTML=html;$("#impact-download").addEventListener("click",()=>{const blob=new Blob([JSON.stringify(doc,null,2)+"\n"],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="source-impact.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
  if(focus)$("#impact-result").focus();
}
async function load(){
  try{
    const docs=Object.fromEntries(await Promise.all(Object.entries(api.PINS).map(async([n,p])=>[n,await checked(n,p)])));
    if(docs["verification-records.json"].verification_records.length!==0)throw Error("canonical snapshot unavailable");
    const data={entities:docs["entities.json"].entities,relations:docs["relations.json"].relations,discoveries:docs["discoveries.json"].discoveries};
    const suggest=()=>{const kind=$("#impact-kind").value;let values=[];
      if(kind==="entity")values=data.entities.map(e=>e.id);
      if(kind==="claim")values=data.entities.filter(e=>e.type==="claim").flatMap(e=>[e.id,e.discovery_id]);
      if(kind==="evidence")values=data.discoveries.flatMap(d=>d.evidence.map(e=>e.id));
      if(kind==="url")values=[...data.entities.map(e=>e.canonical_url).filter(Boolean),...data.relations.flatMap(e=>e.source_urls),...data.discoveries.flatMap(d=>d.evidence.map(e=>e.url))];
      $("#impact-suggestions").replaceChildren(...[...new Set(values)].sort().map(v=>{const opt=document.createElement("option");opt.value=v;return opt;}));};
    const run=(focus=false)=>{try{render(api.query(data,$("#impact-kind").value,$("#impact-value").value,Number($("#impact-hops").value)),focus);}catch(e){$("#impact-result").textContent="Query unavailable: "+e.message;if(focus)$("#impact-result").focus();}};
    $("#impact-kind").addEventListener("change",suggest);$("#impact-form").addEventListener("submit",e=>{e.preventDefault();run(true);});
    document.querySelectorAll("[data-kind]").forEach(b=>b.addEventListener("click",()=>{$("#impact-kind").value=b.dataset.kind;$("#impact-value").value=b.dataset.value;$("#impact-hops").value=b.dataset.hops;suggest();run(true);}));
    const params=new URLSearchParams(location.search),kind=params.get("kind"),value=params.get("value");
    if(["entity","claim","evidence","url"].includes(kind)&&value!==null&&value.length<=2048){$("#impact-kind").value=kind;$("#impact-value").value=value;}
    $("#source-load").textContent="Reviewed registry bytes match. No external source fetched or scientific method executed.";$("#impact-content").hidden=false;suggest();run();
  }catch(e){$("#source-load").textContent="";$("#impact-content").hidden=true;$("#source-error").hidden=false;$("#source-error").textContent="Source impact unavailable; reviewed registry bytes could not be verified. No relationships inferred.";}
}
load();
