(function(root,factory){
  const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;
  root.LibrarySourceImpact=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
  "use strict";
  const PINS={"schema.json":"cc0d772b6def8d4df43af83e27ebd2ef76ebc5fa0b4fb3663457725d73ea49f2",
    "entities.json":"2c6ce7c3a54939608ab6e2cd5ba1192c042bf360c1fae336d894a504e7ee0f7c",
    "relations.json":"acbf0e2f1fc355f2552d31783c171bc1932ae147bfda6d058ceca9dde73464e1",
    "discoveries.json":"8399191dc00a37973a6f5f3ee955a091ac87d72d3fbc9f1cd3a85279283fe8e6",
    "verification-records.json":"c6fb299ba3b5878911cf6e6bea01a9425db286b48a47547e8467c4a979383f0a"};
  const LIMITS=["Traversal may follow either incident direction for discovery; every edge retains its original subject, predicate, object and source.",
    "A connected claim is context, not a claim that the selected source proves or contradicts it.",
    "No exact match or missing neighborhood edge is limited to this reviewed snapshot and query bounds.",
    "Registered evidence descriptions and edge predicates are reported, not adjudicated or generalized.",
    "No source content is fetched, no scientific method executed, and no new canonical record admitted."];
  function require(ok,msg){if(!ok)throw Error(msg);}
  const byId=(a,b)=>a.id<b.id?-1:a.id>b.id?1:0;
  function query(data,kind,value,hops=1,max_expansions=500){
    require(["entity","claim","evidence","url"].includes(kind)&&typeof value==="string"&&/^[!-~]{1,2048}$/.test(value)&&!/[\r\n]/.test(value),"invalid exact query");
    require(Number.isInteger(hops)&&hops>=0&&hops<=4&&Number.isInteger(max_expansions)&&max_expansions>=1&&max_expansions<=500,"query bounds outside supported range");
    if(kind==="url"){require(/^https?:\/\/[A-Za-z0-9.-]+(?:[/?#][!-~]*)?$/.test(value),"expected exact HTTP(S) URL");}
    const entities=new Map(data.entities.map(e=>[e.id,e])),relations=[...data.relations].sort(byId);
    const discoveries=new Map(data.discoveries.map(d=>[d.id,d])),claims=new Map(data.entities.filter(e=>e.type==="claim").map(e=>[e.id,e.discovery_id]));
    let matched_entities=[],matched_edges=[],matched_evidence=[];
    if(kind==="entity")matched_entities=entities.has(value)?[value]:[];
    else if(kind==="claim")matched_entities=[...claims].filter(([id,d])=>value===id||value===d).map(([id])=>id).sort();
    else if(kind==="url"){
      matched_entities=[...entities].filter(([,e])=>e.canonical_url===value).map(([id])=>id).sort();
      matched_edges=relations.filter(e=>e.source_urls.includes(value));
    }
    if(kind==="url"||kind==="evidence"){
      const key=kind==="url"?"url":"id";
      for(const [id,d] of claims)for(const e of discoveries.get(d).evidence)if(e[key]===value)matched_evidence.push({claim_id:id,discovery_id:d,evidence_id:e.id,url:e.url,type:e.type});
      matched_evidence.sort((a,b)=>a.claim_id===b.claim_id?(a.evidence_id<b.evidence_id?-1:a.evidence_id>b.evidence_id?1:0):(a.claim_id<b.claim_id?-1:1));
    }
    const seeds=[...new Set([...matched_entities,...matched_edges.flatMap(e=>[e.subject,e.object]),...matched_evidence.map(e=>e.claim_id)])].sort();
    const distance=new Map(seeds.map(id=>[id,0])),queue=[...seeds],incident=new Map(),reached=new Map();let reason=null;
    for(const e of relations)for(const id of new Set([e.subject,e.object])){if(!incident.has(id))incident.set(id,[]);incident.get(id).push(e);}
    for(let i=0;i<queue.length&&!reason;i++){
      const id=queue[i];if(distance.get(id)>=hops)continue;
      for(const e of incident.get(id)||[]){
        if(reached.has(e.id))continue;
        if(reached.size>=max_expansions){reason="expansion_limit";break;}
        reached.set(e.id,e);const other=id===e.subject?e.object:e.subject;
        if(!distance.has(other)){distance.set(other,distance.get(id)+1);queue.push(other);}
      }
    }
    const ids=[...distance.keys()].sort();
    return {format:"LIBRARY-SOURCE-IMPACT/0.1",query:{kind,value,hops,max_expansions},source_sha256:PINS,
      status:reason?"truncated":seeds.length?"found":"no_exact_match",truncation_reason:reason,complete_within_bounds:!reason,expansions:reached.size,
      direct_matches:{entity_ids:matched_entities,relations:matched_edges,evidence:matched_evidence},seed_entity_ids:seeds,
      nodes:ids.map(id=>({distance:distance.get(id),entity:entities.get(id)})),relations:[...reached.values()].sort(byId),
      claims:ids.filter(id=>claims.has(id)).map(id=>({claim_entity_id:id,distance:distance.get(id),discovery:discoveries.get(claims.get(id))})),
      canonical_records:0,relation_inference_performed:false,scientific_truth_established:false,canonical_promotion_authorized:false,limitations:LIMITS};
  }
  return {PINS,query};
});
