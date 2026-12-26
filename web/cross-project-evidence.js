"use strict";
const PIN="f41fd736ac8f4ad397173bd3928f3085fb2e43fbca9a55cbc36bcc24b400ff1c";
const PROFILES=["formal-affine-bundle","noema-cnf-bridge","codata-rounding-axiom","palmer-flipper-axiom"];
const STATUSES=["ACCEPTED","REJECTED","INCONCLUSIVE"];
const $=s=>document.querySelector(s);
function filter(doc,profile,status){
 if(profile&&!PROFILES.includes(profile)||status&&!STATUSES.includes(status))throw Error("unsupported filter");
 return doc.profiles.filter(p=>!profile||p.profile===profile).map(p=>({...p,cases:p.cases.filter(c=>!status||c.status===status)})).filter(p=>p.cases.length);
}
if(typeof module!=="undefined")module.exports={filter};
function add(parent,tag,text,cls){const node=document.createElement(tag);if(text!==undefined)node.textContent=text;if(cls)node.className=cls;parent.append(node);return node;}
function line(parent,label,value){const p=add(parent,"p");add(p,"strong",label+": ");p.append(document.createTextNode(value??"not supplied"));return p;}
function artifact(parent,label,revision,path,sha){
 if(!/^[a-f0-9]{40}$/.test(revision)||!/^[a-f0-9]{64}$/.test(sha)||!/^experiments\/[a-z0-9-]+\/[a-zA-Z0-9._-]+$/.test(path))throw Error("invalid pinned artifact");
 const p=line(parent,label,path);const a=add(p,"a"," · View pinned archive on GitHub ↗");a.href="https://github.com/e-gnatakis/LibraryOfAlexandriAI/blob/"+revision+"/"+path;a.target="_blank";a.rel="noopener noreferrer";line(parent,label+" SHA-256",sha);
}
function details(parent,d){for(const [k,v] of Object.entries(d)){if(v!==null)line(parent,k.replaceAll("_"," "),typeof v==="object"?JSON.stringify(v):String(v));}}
function render(doc){
 const out=$("#results");out.replaceChildren();let count=0;
 for(const p of filter(doc,$("#profile").value,$("#status").value)){
 const card=add(out,"article",undefined,"candidate");card.dataset.profile=p.profile;add(card,"h2",p.title);
 line(card,"Archived replay","Previously executed; not rerun here");line(card,"AXIOM revision",p.axiom_commit);if(p.noema_commit)line(card,"NOEMA revision",p.noema_commit);
 artifact(card,"Association",p.library_revision,p.association.path,p.association.sha256);
 artifact(card,"Actual recheck archive",p.library_revision,p.recheck.path,p.recheck.sha256);
 if(p.candidate){line(card,"Candidate",p.candidate.id);line(card,"Candidate review",p.candidate.review_status);line(card,"Generic intake",p.candidate.intake_calculation);const ul=add(card,"ul",undefined,"obligations");for(const v of p.candidate.open_obligations)add(ul,"li","OPEN: "+v);}
 else line(card,"Candidate review","Not a scientific candidate; formal example");
 for(const v of p.limitations)add(card,"p",v,"limits");
 for(const c of p.cases){count++;const b=add(card,"section",undefined,"block");b.dataset.case=c.id;add(b,"h3",c.id);add(b,"span",c.status,"badge");line(b,"Literal assertion",c.literal_claim);line(b,"Origin",c.origin.replaceAll("_"," "));line(b,"Scoped result",c.established);line(b,"Method",c.method_outcome.replaceAll("_"," "));details(b,c.detail);line(b,"Source SHA-256",c.source_sha256);artifact(b,"Native report",p.library_revision,c.report_path,c.report_sha256);}
 }
 $("#result-status").textContent=count+" matching scoped assertions.";
}
async function load(){try{
 const r=await fetch("./cross-project-evidence.json",{redirect:"error",cache:"no-store"});if(!r.ok||!crypto.subtle||!r.body)throw Error("unavailable");const reader=r.body.getReader(),chunks=[];let total=0;try{for(;;){const {done,value}=await reader.read();if(done)break;total+=value.length;if(total>65536){await reader.cancel();throw Error("too large");}chunks.push(value);}}finally{reader.releaseLock();}const raw=new Uint8Array(total);let offset=0;for(const c of chunks){raw.set(c,offset);offset+=c.length;}
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",raw)),x=>x.toString(16).padStart(2,"0")).join("");if(hash!==PIN)throw Error("pin mismatch");const doc=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(raw));if(doc.format!=="LIBRARY-CROSS-PROJECT-EVIDENCE/0.1"||JSON.stringify(doc.profiles.map(p=>p.profile))!==JSON.stringify(PROFILES)||doc.current_export_backend_execution!==false||doc.canonical_promotion_authorized!==false||doc.scientific_truth_established!==false||doc.source_authentication_established!==false)throw Error("scope mismatch");
 const select=$("#profile");for(const p of doc.profiles){const op=add(select,"option",p.title);op.value=p.profile;}
 select.addEventListener("change",()=>render(doc));$("#status").addEventListener("change",()=>render(doc));$("#clear").addEventListener("click",()=>{select.value="";$("#status").value="";render(doc);select.focus();});
 $("#download").addEventListener("click",()=>{const url=URL.createObjectURL(new Blob([raw],{type:"application/json"})),a=document.createElement("a");a.href=url;a.download="cross-project-evidence.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
 render(doc);$("#controls").hidden=false;$("#results").hidden=false;$("#load-status").textContent="Pinned catalog bytes verified. Archived replay, not live backend execution.";
 }catch(e){$("#controls").hidden=true;$("#results").hidden=true;$("#results").replaceChildren();$("#load-status").textContent="";$("#load-error").hidden=false;$("#load-error").textContent="Cross-project evidence unavailable: exact pinned archive could not be verified.";}}
if(typeof document!=="undefined")load();
