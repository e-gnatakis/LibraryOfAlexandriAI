"use strict";
const $=s=>document.querySelector(s),api=globalThis.LibraryClaimComparison,source=globalThis.LibrarySourceImpact;
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function checked(path,pin){
  const res=await fetch("../"+path,{redirect:"error"});if(!res.ok||!globalThis.crypto?.subtle)throw Error("snapshot unavailable");
  const reader=res.body?.getReader(),chunks=[];let size=0;if(!reader)throw Error("snapshot stream unavailable");
  try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>1048576){await reader.cancel();throw Error("snapshot too large");}chunks.push(value);}}finally{reader.releaseLock();}
  const raw=new Uint8Array(size);let offset=0;for(const c of chunks){raw.set(c,offset);offset+=c.byteLength;}
  const actual=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw))).map(n=>n.toString(16).padStart(2,"0")).join("");
  if(actual!==pin)throw Error("snapshot digest mismatch");return JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(raw));
}
const PRESETS={matrix:["claim-alphaevolve-4x4-48","claim-alphatensor-4x4-f2-rank47"],exp019:["claim-exp019-qmaps","claim-exp019-correlations"],rank:["claim-alphatensor-f2-rank-lower-bound-39","claim-alphatensor-4x4-f2-rank47","claim-alphatensor-rank47-local-optimality-depth18"],science:["claim-noaa-marine-co2-decade-contrast","claim-palmer-penguin-sample-body-mass"]};
const link=url=>'<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+esc(url)+'</a>';
const field=(label,value)=>'<p><strong>'+esc(label)+':</strong> '+esc(value??"not recorded")+'</p>';
function staged(rows,topic){
  if(!rows.length)return "<p>No selected archived summary for this category; not a negative result.</p>";
  return rows.map(r=>'<details class="compare-staged"><summary>'+esc(r.title)+' · '+esc(r.recorded_status)+'</summary>'+field("Recorded relationship",r.claim_relation)+field("Recorded scope",r.scope)+
    (r.counts?field("Preserved comparison",r.counts.matched+" matched / "+r.counts.expected+" expected; "+r.counts.mismatched+" mismatched"):"")+
    field("Review status",r.review_status)+field("Digest note",r.digest_note)+
    '<ul>'+r.limitations.map(l=>'<li>'+esc(l)+'</li>').join("")+'</ul></details>').join("");
}
function card(row){
  const d=row.discovery,a=d.assessment;
  return '<article class="compare-claim" data-claim-id="'+esc(row.claim.id)+'"><p class="eyebrow">'+esc(d.record_status)+'</p><h3>'+esc(d.title)+'</h3><p><code>'+esc(row.claim.id)+'</code></p>'+
    field("Exact statement",d.claim)+field("Scope",d.scope)+field("Publication",d.publication_status)+field("Author claim",a.author_claim)+
    field("Formal verification",a.formal_verification)+field("Independent reproduction",a.independent_reproduction)+
    (a.details?.comparison_status?field("Archived comparison target status",a.details.comparison_status):"")+
    '<details><summary>Recorded assessment details</summary>'+Object.entries(a.details||{}).map(([k,v])=>field(k,typeof v==="object"?JSON.stringify(v):v)).join("")+'</details>'+
    '<h4>Recorded evidence</h4><ul>'+d.evidence.map(e=>'<li><strong>'+esc(e.id)+'</strong> ('+esc(e.type)+'): '+esc(e.supports)+' · '+link(e.url)+'</li>').join("")+'</ul>'+
    '<h4>Limitations</h4><ul>'+d.limitations.map(l=>'<li>'+esc(l)+'</li>').join("")+'</ul>'+
    '<h4>Exact-target archived review</h4>'+staged(row.staged_exact_target,false)+
    '<h4>Topic-only archived candidates and controls</h4><p>Not the same claim; no canonical binding.</p>'+staged(row.staged_topic_only,true)+
    '<h4>Auxiliary descriptive arithmetic cases</h4>'+(row.auxiliary_archived_cases.length?row.auxiliary_archived_cases.map(c=>'<p class="compare-aux-case">'+esc(c.case)+' · <strong>'+esc(c.status)+'</strong> · '+esc(c.scope)+'</p>').join(""):"<p>No selected auxiliary archive summary; not a negative result.</p>")+
    '<p>Canonical records: 0 in reviewed registry; not a truth judgment.</p><p><a href="./?record='+encodeURIComponent(row.claim.id)+'">Open claim dossier and underlying evidence ↗</a></p></article>';
}
const edge=e=>'<li class="compare-edge" data-edge-id="'+esc(e.id)+'">'+esc(e.subject)+' <strong>— '+esc(e.predicate)+' →</strong> '+esc(e.object)+'<p>Basis: '+esc(e.basis)+' · '+esc(e.notes)+'</p><ul>'+e.source_urls.map(u=>'<li>'+link(u)+'</li>').join("")+'</ul></li>';
function route(r){
  return '<h4>'+esc(r.start)+' → '+esc(r.end)+'</h4><p class="compare-path-status">'+esc(r.status)+(r.complete_within_bounds?" · complete within stated bounds":" · partial; "+esc(r.truncation_reason))+'</p>'+
    (r.paths.length?r.paths.map(p=>'<ul>'+p.relations.map(edge).join("")+'</ul>').join(""):'<p>No directed path returned within these bounds; no claim about scientific compatibility.</p>');
}
function render(doc,focus=false){
  $("#compare-result").innerHTML='<p class="eyebrow">EXACT CLAIM COMPARISON · ARCHIVE SUMMARIES ONLY</p><h2>Recorded claims side by side</h2><p>No scientific comparability assessed. Check the exact scope of each claim; no common score is assigned.</p>'+
    '<div class="compare-columns" style="--columns:'+doc.claims.length+'">'+doc.claims.map(card).join("")+'</div><h2>Pairwise recorded connections</h2>'+
    doc.pairs.map(p=>'<article class="compare-pair"><h3>'+esc(p.left_claim_id)+' · '+esc(p.right_claim_id)+'</h3><h4>Shared exact evidence URLs</h4>'+
      (p.shared_exact_evidence_urls.length?p.shared_exact_evidence_urls.map(e=>'<p class="compare-shared">'+link(e.url)+'<br>Left evidence: '+esc(e.left_evidence_ids.join(", "))+'<br>Right evidence: '+esc(e.right_evidence_ids.join(", "))+'</p>').join(""):"<p>No exact shared evidence URL registered.</p>")+
      '<p>Shared URLs do not establish equivalent claims or findings.</p>'+route(p.forward)+route(p.reverse)+'</article>').join("")+
    '<details><summary>Snapshot and interpretation limits</summary><ul>'+doc.limitations.map(l=>'<li>'+esc(l)+'</li>').join("")+'</ul><ul>'+[...Object.entries(doc.registry_source_sha256),...Object.entries(doc.archive_summary_sha256)].map(([n,p])=>'<li>'+esc(n)+' <code>'+esc(p)+'</code></li>').join("")+'</ul></details><button id="compare-download" type="button">Download exact comparison JSON</button>';
  $("#compare-download").addEventListener("click",()=>{const blob=new Blob([JSON.stringify(doc,null,2)+"\n"],{type:"application/json"}),u=URL.createObjectURL(blob),a=document.createElement("a");a.href=u;a.download="claim-comparison.json";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);});
  if(focus)$("#compare-result").focus();
}
async function load(){
  try{
    const pins={...Object.fromEntries(Object.entries(source.PINS).map(([n,p])=>["registry/"+n,p])),...api.ARCHIVES};
    const docs=Object.fromEntries(await Promise.all(Object.entries(pins).map(async([n,p])=>[n,await checked(n,p)])));
    const data={entities:docs["registry/entities.json"].entities,relations:docs["registry/relations.json"].relations,discoveries:docs["registry/discoveries.json"].discoveries,review:docs["web/evidence-review.json"],auxiliary:[docs["web/auxiliary-review.json"],docs["web/palmer-auxiliary-review.json"]]};
    if(docs["registry/verification-records.json"].verification_records.length!==0||data.review.canonical_verification_records!==0)throw Error("canonical snapshot unavailable");
    const ids=data.entities.filter(e=>e.type==="claim").sort((a,b)=>a.title.localeCompare(b.title));
    for(const sel of ["#claim-one","#claim-two","#claim-three"]){const options=ids.map(e=>{const o=document.createElement("option");o.value=e.id;o.textContent=e.title;return o;});if(sel!=="#claim-one"){const o=document.createElement("option");o.value="";o.textContent=sel==="#claim-three"?"No third claim":"Choose another exact claim";options.unshift(o);}$(sel).replaceChildren(...options);}
    const select=values=>[$("#claim-one"),$("#claim-two"),$("#claim-three")].forEach((el,i)=>{el.value=values[i]||"";});
    const run=(focus=false)=>{try{render(api.compare(data,["#claim-one","#claim-two","#claim-three"].map(sel=>$(sel).value).filter(Boolean),Number($("#compare-hops").value)),focus);}catch(e){$("#compare-result").textContent="Comparison unavailable: "+e.message;if(focus)$("#compare-result").focus();}};
    $("#compare-form").addEventListener("submit",e=>{e.preventDefault();run(true);});
    document.querySelectorAll("[data-preset]").forEach(b=>b.addEventListener("click",()=>{select(PRESETS[b.dataset.preset]);run(true);}));
    const param=new URLSearchParams(location.search).get("claim"),match=ids.find(e=>e.id===param||e.discovery_id===param);select(match?[match.id]:PRESETS.matrix);
    $("#compare-content").hidden=false;$("#compare-load").textContent="Reviewed registry and archive summary bytes match. No underlying artifact replay or scientific assessment performed.";if(match)$("#compare-result").textContent="Choose another exact claim to compare.";else run();
  }catch(e){$("#compare-load").textContent="";$("#compare-content").hidden=true;$("#compare-error").hidden=false;$("#compare-error").textContent="Comparison unavailable; reviewed snapshot bytes could not be verified. No claim conclusions inferred.";}
}
load();
