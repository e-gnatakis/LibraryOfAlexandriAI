#!/usr/bin/env python3
"""Explore exact reviewed source/claim neighborhoods, retaining original edge direction."""
import argparse
from collections import defaultdict,deque
from hashlib import sha256
import json
import re
from pathlib import Path
import sys
from urllib.parse import urlsplit
from inspect_evidence import ROOT,read_local,read_json,require
from query_graph import load_graph
from validate_registry import schema_errors

FORMAT="LIBRARY-SOURCE-IMPACT/0.1"
PINS={"schema.json":"cc0d772b6def8d4df43af83e27ebd2ef76ebc5fa0b4fb3663457725d73ea49f2",
      "entities.json":"2c6ce7c3a54939608ab6e2cd5ba1192c042bf360c1fae336d894a504e7ee0f7c",
      "relations.json":"acbf0e2f1fc355f2552d31783c171bc1932ae147bfda6d058ceca9dde73464e1",
      "discoveries.json":"8399191dc00a37973a6f5f3ee955a091ac87d72d3fbc9f1cd3a85279283fe8e6",
      "verification-records.json":"c6fb299ba3b5878911cf6e6bea01a9425db286b48a47547e8467c4a979383f0a"}
KINDS=("entity","claim","evidence","url")
LIMITS=["Traversal may follow either incident direction for discovery; every edge retains its original subject, predicate, object and source.",
        "A connected claim is context, not a claim that the selected source proves or contradicts it.",
        "No exact match or missing neighborhood edge is limited to this reviewed snapshot and query bounds.",
        "Registered evidence descriptions and edge predicates are reported, not adjudicated or generalized.",
        "No source content is fetched, no scientific method executed, and no new canonical record admitted."]
def snapshot(directory=ROOT/"registry"):
    raw={n:read_local(directory,n) for n in PINS}
    require({n:sha256(b).hexdigest() for n,b in raw.items()}==PINS,"reviewed source snapshot mismatch")
    schema=read_json(raw["schema.json"])
    entities,edges,_=load_graph(directory,{n:PINS[n] for n in ("schema.json","entities.json","relations.json")})
    disc=read_json(raw["discoveries.json"]);errors=schema_errors(disc,schema,"discoveries")
    require(not errors,"; ".join(errors[:3]))
    discoveries={d["id"]:d for d in disc["discoveries"]}
    require(len(discoveries)==len(disc["discoveries"]),"duplicate discovery identifier")
    claims={e["id"]:e.get("discovery_id") for e in entities.values() if e["type"]=="claim"}
    require(len(claims)==len(discoveries) and set(claims.values())==set(discoveries),"claim/discovery mapping mismatch")
    ids=set()
    for d in discoveries.values():
        for evidence in d["evidence"]:
            url=urlsplit(evidence["url"])
            require(evidence["id"] not in ids and url.scheme in ("https","http") and url.hostname,"duplicate evidence ID or invalid source URL")
            ids.add(evidence["id"])
    require(read_json(raw["verification-records.json"])["verification_records"]==[],"canonical snapshot is not reviewed empty")
    require(all(read_local(directory,n)==b for n,b in raw.items()),"registry changed during load")
    return {"entities":list(entities.values()),"relations":edges,"discoveries":list(discoveries.values())}

def query(data,kind,value,hops=1,max_expansions=500):
    require(kind in KINDS and isinstance(value,str) and re.fullmatch(r"[!-~]{1,2048}",value) is not None,"invalid exact query")
    require(type(hops) is int and 0<=hops<=4 and type(max_expansions) is int and 1<=max_expansions<=500,"query bounds outside supported range")
    if kind=="url":
        require(re.fullmatch(r"https?://[A-Za-z0-9.-]+(?:[/?#][!-~]*)?",value) is not None,"expected exact HTTP(S) URL")
    entities={e["id"]:e for e in data["entities"]}
    relations=sorted(data["relations"],key=lambda e:e["id"])
    discoveries={d["id"]:d for d in data["discoveries"]}
    claims={id:e["discovery_id"] for id,e in entities.items() if e["type"]=="claim"}
    matched_entities=[];matched_edges=[];matched_evidence=[]
    if kind=="entity": matched_entities=[value] if value in entities else []
    elif kind=="claim":matched_entities=sorted(id for id,d in claims.items() if value in (id,d))
    elif kind=="url":
        matched_entities=sorted(id for id,e in entities.items() if e.get("canonical_url")==value)
        matched_edges=[e for e in relations if value in e["source_urls"]]
    if kind in ("url","evidence"):
        key="url" if kind=="url" else "id"
        matched_evidence=sorted(({"claim_id":id,"discovery_id":d,"evidence_id":e["id"],"url":e["url"],"type":e["type"]}
            for id,d in claims.items() for e in discoveries[d]["evidence"] if e[key]==value),key=lambda e:(e["claim_id"],e["evidence_id"]))
    seeds=sorted(set(matched_entities)|{e[k] for e in matched_edges for k in ("subject","object")}|{e["claim_id"] for e in matched_evidence})
    distance={id:0 for id in seeds}
    queue=deque(seeds);incident=defaultdict(list)
    for edge in relations:
        for id in set((edge["subject"],edge["object"])):incident[id].append(edge)
    reached={};reason=None
    while queue and reason is None:
        id=queue.popleft()
        if distance[id]>=hops:continue
        for edge in incident[id]:
            if edge["id"] in reached:continue
            if len(reached)>=max_expansions:reason="expansion_limit";break
            reached[edge["id"]]=edge
            other=edge["object"] if id==edge["subject"] else edge["subject"]
            if other not in distance:distance[other]=distance[id]+1;queue.append(other)
    return {"format":FORMAT,"query":{"kind":kind,"value":value,"hops":hops,"max_expansions":max_expansions},
            "source_sha256":PINS,"status":"truncated" if reason else ("found" if seeds else "no_exact_match"),"truncation_reason":reason,
            "complete_within_bounds":reason is None,"expansions":len(reached),
            "direct_matches":{"entity_ids":matched_entities,"relations":matched_edges,"evidence":matched_evidence},"seed_entity_ids":seeds,
            "nodes":[{"distance":distance[id],"entity":entities[id]} for id in sorted(distance)],
            "relations":[reached[id] for id in sorted(reached)],
            "claims":[{"claim_entity_id":id,"distance":distance[id],"discovery":discoveries[claims[id]]} for id in sorted(distance) if id in claims],
            "canonical_records":0,"relation_inference_performed":False,"scientific_truth_established":False,
            "canonical_promotion_authorized":False,"limitations":LIMITS}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("kind",choices=KINDS);parser.add_argument("value")
    parser.add_argument("--hops",type=int,default=1);parser.add_argument("--max-expansions",type=int,default=500)
    args=parser.parse_args()
    try:print(json.dumps(query(snapshot(),args.kind,args.value,args.hops,args.max_expansions),ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError) as exc:parser.exit(2,f"Source impact query rejected: {exc}\n")
if __name__=="__main__":main()
