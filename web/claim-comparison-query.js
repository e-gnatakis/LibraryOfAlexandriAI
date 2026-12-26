(function(root,factory){const api=factory(typeof module==="object"&&module.exports?require("./source-impact-query.js"):root.LibrarySourceImpact);
  if(typeof module==="object"&&module.exports)module.exports=api;root.LibraryClaimComparison=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(source){
  "use strict";
  const ARCHIVES={"web/evidence-review.json":"713b0cc588b8d52406a6d16009ef782ae9b27307c93a3e4cfab80c6bb5e3fd05",
    "web/auxiliary-review.json":"d644578b79afa823ce1ef5810250029a6daa2dc46a4a492ffedb520e162cbcb5",
    "web/palmer-auxiliary-review.json":"4a2fc7c210b0a6d878de516b8adddb891323ba01e87990c8c22d85fbf1555870"};
  const LIMITS=["Side-by-side recorded statements are not necessarily comparable in domain, method, population or units.",
    "Shared exact URL means only that both claim dossiers cite the same literal URL; evidence IDs and descriptions remain separate.",
    "Paths contain original recorded directed relations only; no inferred inverse, compatibility, contradiction or causality.",
    "Archive summaries are pinned local descriptions; this comparison does not replay checks or reverify their underlying files.",
    "Unknown, not assessed, not applicable, not performed and rejected are distinct; absence of a selected archive summary is not a negative result.",
    "No score, scientific truth verdict or canonical promotion is produced."];
  function require(ok,msg){if(!ok)throw Error(msg);}
  const byId=(a,b)=>a.id<b.id?-1:a.id>b.id?1:0;
  function route(entities,edges,start,end,hops,max_paths,max_expansions){
    const outgoing=new Map();
    for(const e of [...edges].sort(byId)){if(!outgoing.has(e.subject))outgoing.set(e.subject,[]);outgoing.get(e.subject).push(e);}
    const queue=[{current:start,nodes:[start],trail:[]}],results=[];let expansions=0,reason=null;
    for(let i=0;i<queue.length&&!reason;i++){
      const {current,nodes,trail}=queue[i];
      if(current===end){if(results.length===max_paths){reason="path_limit";break;}results.push({nodes:nodes.map(id=>entities.get(id)),relations:trail,hops:trail.length});continue;}
      if(trail.length>=hops)continue;
      for(const edge of outgoing.get(current)||[]){
        if(expansions>=max_expansions){reason="expansion_limit";break;}expansions++;
        if(!nodes.includes(edge.object))queue.push({current:edge.object,nodes:[...nodes,edge.object],trail:[...trail,edge]});
      }
    }
    return {start,end,paths:results,status:reason?"truncated":results.length?"found":"no_path_within_filters",truncation_reason:reason,expansions,complete_within_bounds:!reason};
  }
  function compare(data,selectors,hops=3,max_paths=10,max_expansions=500){
    require(Array.isArray(selectors)&&selectors.length>=2&&selectors.length<=3&&selectors.every(s=>typeof s==="string"&&s.length>=1&&s.length<=256),"choose two or three exact claim IDs");
    require(Number.isInteger(hops)&&hops>=1&&hops<=4&&Number.isInteger(max_paths)&&max_paths>=1&&max_paths<=10&&Number.isInteger(max_expansions)&&max_expansions>=1&&max_expansions<=500,"query bounds outside supported range");
    const entities=new Map(data.entities.map(e=>[e.id,e])),discoveries=new Map(data.discoveries.map(d=>[d.id,d])),claims=new Map(data.entities.filter(e=>e.type==="claim").map(e=>[e.id,e.discovery_id]));
    const ids=[];
    for(const selector of selectors){const matches=[...claims].filter(([id,d])=>selector===id||selector===d).map(([id])=>id);
      require(matches.length===1,"unknown or ambiguous exact claim ID");require(!ids.includes(matches[0]),"duplicate resolved claim ID");ids.push(matches[0]);}
    const project=r=>Object.fromEntries(["id","claim_id","topic_navigation_id","title","scope","recorded_status","review_status","claim_relation","counts","limitations","report_sha256","digest_note"].map(k=>[k,r[k]]));
    const rows=ids.map(id=>{
      const a=data.auxiliary.find(r=>r.claim_id===id);
      return {claim:entities.get(id),discovery:discoveries.get(claims.get(id)),
        staged_exact_target:data.review.records.filter(r=>r.claim_id===id).map(project),
        staged_topic_only:data.review.records.filter(r=>r.topic_navigation_id===id&&r.claim_id!==id).map(project),
        auxiliary_archived_cases:a?a.cases.map(c=>({case:c.case,status:c.status,record_id:c.record_id,scope:c.case.includes("negative")?"synthetic negative control":"archived descriptive arithmetic assertion"})):[],
        canonical_records:0};
    });
    const pairs=[];
    for(let i=0;i<ids.length;i++)for(let j=i+1;j<ids.length;j++){
      const a=ids[i],b=ids[j],left=rows[i].discovery.evidence,right=rows[j].discovery.evidence;
      const shared=[...new Set(left.map(e=>e.url).filter(u=>right.some(e=>e.url===u)))].sort();
      const overlap=shared.map(u=>({url:u,left_evidence_ids:left.filter(e=>e.url===u).map(e=>e.id).sort(),right_evidence_ids:right.filter(e=>e.url===u).map(e=>e.id).sort()}));
      pairs.push({left_claim_id:a,right_claim_id:b,shared_exact_evidence_urls:overlap,
        direct_relations:data.relations.filter(e=>(e.subject===a&&e.object===b)||(e.subject===b&&e.object===a)).sort(byId),
        forward:route(entities,data.relations,a,b,hops,max_paths,max_expansions),reverse:route(entities,data.relations,b,a,hops,max_paths,max_expansions)});
    }
    return {format:"LIBRARY-CLAIM-COMPARISON/0.1",query:{claim_ids:ids,hops,max_paths,max_expansions},
      registry_source_sha256:source.PINS,archive_summary_sha256:ARCHIVES,claims:rows,pairs,
      archive_replayed:false,scientific_comparability_assessed:false,relation_inference_performed:false,
      scientific_truth_established:false,canonical_promotion_authorized:false,limitations:LIMITS};
  }
  return {ARCHIVES,compare};
});
