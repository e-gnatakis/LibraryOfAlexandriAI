const state={entities:[],relations:[],selected:null,query:"",type:"all"};
const $=s=>document.querySelector(s);
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const palette={paper:"#2563eb",claim:"#d97706",repository:"#0f766e",artifact:"#7c3aed",dataset:"#be185d",review:"#64748b",person:"#475569",default:"#475569"};
function layout(nodes,edges){
 const n=nodes.length,pos=new Map();nodes.forEach((d,i)=>{const a=2*Math.PI*i/n;pos.set(d.id,{x:500+330*Math.cos(a),y:350+245*Math.sin(a),vx:0,vy:0})});
 const links=edges.filter(e=>pos.has(e.subject)&&pos.has(e.object));
 for(let step=0;step<360;step++){const forces=new Map(nodes.map(d=>[d.id,{x:0,y:0}]));
  for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){const a=pos.get(nodes[i].id),b=pos.get(nodes[j].id),dx=a.x-b.x,dy=a.y-b.y,dist=Math.max(1,Math.hypot(dx,dy)),f=1500/(dist*dist);forces.get(nodes[i].id).x+=dx/dist*f;forces.get(nodes[i].id).y+=dy/dist*f;forces.get(nodes[j].id).x-=dx/dist*f;forces.get(nodes[j].id).y-=dy/dist*f}
  for(const e of links){const a=pos.get(e.subject),b=pos.get(e.object),dx=b.x-a.x,dy=b.y-a.y,dist=Math.max(1,Math.hypot(dx,dy)),f=(dist-150)*0.012;forces.get(e.subject).x+=dx/dist*f;forces.get(e.subject).y+=dy/dist*f;forces.get(e.object).x-=dx/dist*f;forces.get(e.object).y-=dy/dist*f}
  for(const d of nodes){const p=pos.get(d.id),f=forces.get(d.id);f.x+=(500-p.x)*0.002;f.y+=(350-p.y)*0.002;p.vx=(p.vx+f.x)*0.82;p.vy=(p.vy+f.y)*0.82;p.x=Math.max(48,Math.min(952,p.x+p.vx));p.y=Math.max(48,Math.min(652,p.y+p.vy))}
 }return pos;
}
function visible(){return state.entities.filter(e=>(state.type==="all"||e.type===state.type)&&(!state.query||[e.title,e.id,e.type,(e.areas||[]).join(" ")].join(" ").toLowerCase().includes(state.query)))}
function render(){const nodes=visible(),ids=new Set(nodes.map(n=>n.id)),edges=state.relations.filter(e=>ids.has(e.subject)&&ids.has(e.object)),pos=layout(nodes,edges),svg=$("#graph");
 svg.innerHTML='<g class="edges">'+edges.map(e=>{const a=pos.get(e.subject),b=pos.get(e.object);return '<line class="edge" x1="'+a.x+'" y1="'+a.y+'" x2="'+b.x+'" y2="'+b.y+'"><title>'+esc(e.predicate)+'</title></line>'}).join("")+'</g><g class="nodes">'+nodes.map(n=>{const p=pos.get(n.id),r=state.selected===n.id?11:8;return '<g class="node '+(state.selected===n.id?"selected":"")+'" transform="translate('+p.x+' '+p.y+')" tabindex="0" role="button" aria-label="Open '+esc(n.title)+'" data-node="'+esc(n.id)+'"><circle r="'+r+'" fill="'+(palette[n.type]||palette.default)+'"></circle><text x="13" y="4">'+esc(n.title.length>25?n.title.slice(0,23)+"…":n.title)+'</text></g>'}).join("")+'</g>';
 $("#graph-count").textContent=nodes.length+" entities · "+edges.length+" sourced relations";$("#empty").hidden=nodes.length>0;
 if(state.selected&&ids.has(state.selected))showDetails(state.selected);else if(!ids.has(state.selected))$("#details").innerHTML='<p class="muted">Select a node to inspect its evidence trail and connected records.</p>';
}
function showDetails(id){const e=state.entities.find(x=>x.id===id);if(!e)return;state.selected=id;const rels=state.relations.filter(r=>r.subject===id||r.object===id);
 const related=rels.map(r=>{const outgoing=r.subject===id,other=state.entities.find(x=>x.id===(outgoing?r.object:r.subject));return '<li><span class="predicate">'+(outgoing?"→ ":"← ")+esc(r.predicate)+'</span> <button class="related" data-node="'+esc(other?.id||"")+'">'+esc(other?.title||"Unknown endpoint")+'</button><p>'+esc(r.basis||"Basis not recorded")+'</p>'+(r.source_urls||[]).map(u=>'<a href="'+esc(u)+'" target="_blank" rel="noopener noreferrer">Source ↗</a>').join(" ")+'</li>'}).join("");
 $("#details").innerHTML='<p class="eyebrow">'+esc(e.type||"entity")+'</p><h2>'+esc(e.title)+'</h2><code>'+esc(e.id)+'</code>'+(e.description?'<p>'+esc(e.description)+'</p>':"")+'<p class="muted">'+esc((e.areas||[]).join(" · ")||"Research areas not recorded")+'</p>'+(e.canonical_url?'<p><a href="'+esc(e.canonical_url)+'" target="_blank" rel="noopener noreferrer">Canonical source ↗</a></p>':"")+'<h3>Registered relationships ('+rels.length+')</h3>'+(rels.length?'<ul class="relation-list">'+related+'</ul>':'<p class="muted">No sourced relationships recorded.</p>');
}
async function load(){try{const [a,b]=await Promise.all([fetch("../registry/entities.json"),fetch("../registry/relations.json")]);if(!a.ok||!b.ok)throw Error("Registry files could not be loaded.");const x=await a.json(),y=await b.json();state.entities=x.entities||[];state.relations=y.relations||[];$("#type-filter").innerHTML='<option value="all">All entity types</option>'+[...new Set(state.entities.map(e=>e.type).filter(Boolean))].sort().map(t=>'<option value="'+esc(t)+'">'+esc(t)+'</option>').join("");render()}catch(e){$("#error").hidden=false;$("#error").textContent=e.message+" Run a local server from the repository root: python -m http.server 8000."}}
$("#search").addEventListener("input",e=>{state.query=e.target.value.trim().toLowerCase();render()});
$("#type-filter").addEventListener("change",e=>{state.type=e.target.value;render()});
$("#graph").addEventListener("click",e=>{const g=e.target.closest("[data-node]");if(g){state.selected=g.dataset.node;render()}});
$("#graph").addEventListener("keydown",e=>{const g=e.target.closest("[data-node]");if(g&&(e.key==="Enter"||e.key===" ")){e.preventDefault();state.selected=g.dataset.node;render()}});
$("#details").addEventListener("click",e=>{const b=e.target.closest("[data-node]");if(b){state.selected=b.dataset.node;render()}});
load();