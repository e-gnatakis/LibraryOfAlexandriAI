#!/usr/bin/env python3
"""Compare exact claim dossiers without inferring scientific compatibility."""
import argparse
import json
from pathlib import Path
import sys
from inspect_evidence import ROOT,checked,read_json,require
import source_impact
from query_graph import paths
ARCHIVES={"web/evidence-review.json":"713b0cc588b8d52406a6d16009ef782ae9b27307c93a3e4cfab80c6bb5e3fd05",
          "web/auxiliary-review.json":"d644578b79afa823ce1ef5810250029a6daa2dc46a4a492ffedb520e162cbcb5",
          "web/palmer-auxiliary-review.json":"4a2fc7c210b0a6d878de516b8adddb891323ba01e87990c8c22d85fbf1555870"}
MAX_HOPS=4;MAX_PATHS=10;MAX_EXPANSIONS=500
LIMITS=["Side-by-side recorded statements are not necessarily comparable in domain, method, population or units.",
        "Shared exact URL means only that both claim dossiers cite the same literal URL; evidence IDs and descriptions remain separate.",
        "Paths contain original recorded directed relations only; no inferred inverse, compatibility, contradiction or causality.",
        "Archive summaries are pinned local descriptions; this comparison does not replay checks or reverify their underlying files.",
        "Unknown, not assessed, not applicable, not performed and rejected are distinct; absence of a selected archive summary is not a negative result.",
        "No score, scientific truth verdict or canonical promotion is produced."]
def snapshot(root=ROOT):
    data=source_impact.snapshot(root/"registry")
    docs={file:read_json(checked(root,file,pin)) for file,pin in ARCHIVES.items()}
    review=docs["web/evidence-review.json"]
    require(review["format"]=="LIBRARY-EVIDENCE-REVIEW/0.1" and review["canonical_verification_records"]==0 and review["canonical_promotion_authorized"] is False,"unexpected evidence review summary")
    aux=[docs[file] for file in ("web/auxiliary-review.json","web/palmer-auxiliary-review.json")]
    require([d["claim_id"] for d in aux]==["claim-noaa-marine-co2-decade-contrast","claim-palmer-penguin-sample-body-mass"]
            and all(d["canonical_promotion_authorized"] is False and d["raw_measurement_replication"] is False and d["replay_performed_by_ui"] is False for d in aux),"unexpected auxiliary summary")
    return {**data,"review":review,"auxiliary":aux}

def compare(data,selectors,hops=3,max_paths=MAX_PATHS,max_expansions=MAX_EXPANSIONS):
    require(isinstance(selectors,(list,tuple)) and 2<=len(selectors)<=3 and all(isinstance(s,str) and 1<=len(s)<=256 for s in selectors),"choose two or three exact claim IDs")
    require(type(hops) is int and 1<=hops<=MAX_HOPS and type(max_paths) is int and 1<=max_paths<=MAX_PATHS and type(max_expansions) is int and 1<=max_expansions<=MAX_EXPANSIONS,"query bounds outside supported range")
    entities={e["id"]:e for e in data["entities"]};discoveries={d["id"]:d for d in data["discoveries"]}
    claims={id:e["discovery_id"] for id,e in entities.items() if e["type"]=="claim"}
    ids=[]
    for selector in selectors:
        matches=[id for id,d in claims.items() if selector in (id,d)]
        require(len(matches)==1,"unknown or ambiguous exact claim ID")
        require(matches[0] not in ids,"duplicate resolved claim ID")
        ids.append(matches[0])
    rows=[]
    def project(r):
        return {key:r[key] for key in ("id","claim_id","topic_navigation_id","title","scope","recorded_status","review_status","claim_relation","counts","limitations","report_sha256","digest_note")}
    for id in ids:
        d=discoveries[claims[id]]
        exact=[project(r) for r in data["review"]["records"] if r["claim_id"]==id]
        topic=[project(r) for r in data["review"]["records"] if r["topic_navigation_id"]==id and r["claim_id"]!=id]
        a=[r for r in data["auxiliary"] if r["claim_id"]==id]
        auxiliary=[] if not a else [{"case":c["case"],"status":c["status"],"record_id":c["record_id"],
            "scope":"synthetic negative control" if "negative" in c["case"] else "archived descriptive arithmetic assertion"} for c in a[0]["cases"]]
        rows.append({"claim":entities[id],"discovery":d,"staged_exact_target":exact,"staged_topic_only":topic,
                     "auxiliary_archived_cases":auxiliary,"canonical_records":0})
    pairs=[]
    for i,a in enumerate(ids):
        for j in range(i+1,len(ids)):
            b=ids[j];left=rows[i]["discovery"]["evidence"];right=rows[j]["discovery"]["evidence"]
            shared=sorted({e["url"] for e in left}&{e["url"] for e in right})
            overlap=[{"url":u,"left_evidence_ids":sorted(e["id"] for e in left if e["url"]==u),
                                  "right_evidence_ids":sorted(e["id"] for e in right if e["url"]==u)} for u in shared]
            def route(start,end):
                return {"start":start,"end":end,**paths(entities,data["relations"],start,end,(),hops,max_paths,max_expansions)}
            pairs.append({"left_claim_id":a,"right_claim_id":b,"shared_exact_evidence_urls":overlap,
              "direct_relations":sorted((e for e in data["relations"] if (e["subject"],e["object"]) in ((a,b),(b,a))),key=lambda e:e["id"]),
              "forward":route(a,b),"reverse":route(b,a)})
    return {"format":"LIBRARY-CLAIM-COMPARISON/0.1","query":{"claim_ids":ids,"hops":hops,"max_paths":max_paths,"max_expansions":max_expansions},
            "registry_source_sha256":source_impact.PINS,"archive_summary_sha256":ARCHIVES,"claims":rows,"pairs":pairs,
            "archive_replayed":False,"scientific_comparability_assessed":False,"relation_inference_performed":False,
            "scientific_truth_established":False,"canonical_promotion_authorized":False,"limitations":LIMITS}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("claims",nargs="+");parser.add_argument("--hops",type=int,default=3)
    parser.add_argument("--max-paths",type=int,default=MAX_PATHS);parser.add_argument("--max-expansions",type=int,default=MAX_EXPANSIONS)
    args=parser.parse_args()
    try:print(json.dumps(compare(snapshot(),args.claims,args.hops,args.max_paths,args.max_expansions),ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError) as exc:parser.exit(2,f"Claim comparison rejected: {exc}\n")
if __name__=="__main__":main()
