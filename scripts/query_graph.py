#!/usr/bin/env python3
"""Bounded directed relation paths over exact local Library graph records."""
import argparse
from collections import defaultdict, deque
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from inspect_evidence import ROOT, read_local, read_json, require
from validate_registry import RELATION_TYPE_PAIRS, schema_errors
from jsonschema.exceptions import SchemaError

SOURCES=("schema.json","entities.json","relations.json")
MAX_HOPS=6
MAX_PATHS=50
MAX_EXPANSIONS=5000


def load_graph(directory, expected=None):
    raw={name:read_local(directory,name) for name in SOURCES}
    pins={name:sha256(data).hexdigest() for name,data in raw.items()}
    if expected is not None:
        require(expected==pins,"trusted graph source digest mismatch")
    schema,entities_doc,relations_doc=[read_json(raw[name]) for name in SOURCES]
    for name,doc in (("entities",entities_doc),("relations",relations_doc)):
        errors=schema_errors(doc,schema,name)
        require(not errors,"; ".join(errors[:3]))
    nodes=entities_doc["entities"]; edges=relations_doc["relations"]
    require(len(nodes)<=10000 and len(edges)<=20000,"graph size exceeds local query limit")
    entities={e["id"]:e for e in nodes}
    require(len(entities)==len(nodes),"duplicate entity identifier")
    ids=set();triples=set()
    for edge in edges:
        eid,subject,predicate,obj=(edge[k] for k in ("id","subject","predicate","object"))
        require(eid not in ids and (subject,predicate,obj) not in triples,"duplicate relation identity")
        ids.add(eid);triples.add((subject,predicate,obj))
        require(subject in entities and obj in entities,"relation endpoint absent")
        require((entities[subject]["type"],entities[obj]["type"]) in RELATION_TYPE_PAIRS.get(predicate,set()),
                "relation predicate/endpoint types do not match")
        require(edge["basis"].strip() and all(urlsplit(url).scheme in ("http","https") and urlsplit(url).hostname
                for url in edge["source_urls"]),"relation basis or HTTP(S) source missing")
    return entities,edges,pins


def paths(entities,edges,start,end,predicates=(),max_hops=4,max_paths=20,max_expansions=MAX_EXPANSIONS):
    require(start in entities and end in entities,"unknown exact entity ID")
    require(1<=max_hops<=MAX_HOPS and 1<=max_paths<=MAX_PATHS and 1<=max_expansions<=MAX_EXPANSIONS,
            "query bound outside permitted range")
    allowed=set(predicates)
    require(allowed<=RELATION_TYPE_PAIRS.keys(),"unknown relation predicate filter")
    outgoing=defaultdict(list)
    for edge in sorted(edges,key=lambda r:r["id"]):
        if not allowed or edge["predicate"] in allowed:
            outgoing[edge["subject"]].append(edge)
    queue=deque([(start,(start,),())])
    results=[]; expansions=0; reason=None
    while queue and reason is None:
        current,nodes,trail=queue.popleft()
        if current==end:
            if len(results)==max_paths:
                reason="path_limit";break
            results.append({"nodes":[entities[n] for n in nodes],"relations":list(trail),"hops":len(trail)})
            continue
        if len(trail)>=max_hops:
            continue
        for edge in outgoing[current]:
            if expansions>=max_expansions:
                reason="expansion_limit";break
            expansions+=1
            target=edge["object"]
            if target not in nodes:  # no repeated nodes/cycles
                queue.append((target,(*nodes,target),(*trail,edge)))
    return {"paths":results,"status":"truncated" if reason else ("found" if results else "no_path_within_filters"),
            "truncation_reason":reason,"expansions":expansions,
            "complete_within_bounds":reason is None}


def query(directory,start,end,predicates=(),max_hops=4,max_paths=20,max_expansions=MAX_EXPANSIONS,expected=None):
    entities,edges,pins=load_graph(directory,expected)
    result=paths(entities,edges,start,end,predicates,max_hops,max_paths,max_expansions)
    return {"format":"LIBRARY-DIRECTED-PATH-QUERY/0.1",
            "query":{"start":start,"end":end,"predicates":sorted(set(predicates)),"max_hops":max_hops,
                     "max_paths":max_paths,"max_expansions":max_expansions,"direction":"recorded_subject_to_object"},
            "source_sha256":pins,"trusted_expected_pins_checked":expected is not None,**result,
            "relation_inference_performed":False,"causal_inference_performed":False,
            "scientific_truth_established":False,"canonical_promotion_authorized":False,
            "limitations":["Exact registered paths only; no inverse, transitive or causal assertion is inferred.",
                           "No-path result is limited to the exact snapshot and supplied filters/hop bound.",
                           "A recorded supports/contradicts edge is reported, not adjudicated or generalized.",
                           "Source hashes identify local bytes; trust and source content accuracy require separate review."]}


def text(result):
    q=result["query"]
    print(f'{result["status"]}: {q["start"]} -> {q["end"]} (max {q["max_hops"]} hops)')
    print(f'{len(result["paths"])} returned paths; {result["expansions"]} edge expansions; '
          f'complete within bounds: {str(result["complete_within_bounds"]).lower()}')
    if result["truncation_reason"]:print("Truncated:",result["truncation_reason"])
    for i,path in enumerate(result["paths"],1):
        print(f'Path {i}, {path["hops"]} hops:')
        if not path["relations"]:print("  Same exact node; no relation asserted.")
        for edge in path["relations"]:
            print(f'  {edge["subject"]} --{edge["predicate"]}--> {edge["object"]} [{edge["id"]}]')
            print("    Basis:",edge["basis"])
            if edge.get("notes"):print("    Notes:",edge["notes"])
            for source in edge["source_urls"]:print("    Source:",source)
    for name,pin in result["source_sha256"].items():print("SHA-256",name,pin)
    print("No inferred relation, causality, scientific truth or canonical promotion.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start",help="exact source entity ID")
    parser.add_argument("end",help="exact target entity ID")
    parser.add_argument("--predicate",action="append",default=[],choices=sorted(RELATION_TYPE_PAIRS))
    parser.add_argument("--max-hops",type=int,default=4)
    parser.add_argument("--max-paths",type=int,default=20)
    parser.add_argument("--max-expansions",type=int,default=MAX_EXPANSIONS)
    parser.add_argument("--expect",action="append",default=[],metavar="FILE=SHA256",help="Supply all three independently trusted input digests, or none.")
    parser.add_argument("--json",action="store_true")
    args=parser.parse_args()
    try:
        expected=None
        if args.expect:
            expected={}
            for item in args.expect:
                name,sep,pin=item.partition("=")
                require(sep and name in SOURCES and name not in expected and re.fullmatch(r"[a-f0-9]{64}",pin),
                        "invalid or duplicate expected source pin")
                expected[name]=pin
            require(set(expected)==set(SOURCES),"supply all three expected source pins")
        result=query(ROOT/"registry",args.start,args.end,args.predicate,args.max_hops,args.max_paths,args.max_expansions,expected)
        if args.json:print(json.dumps(result,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2))
        else:text(result)
    except (OSError,ValueError,TypeError,KeyError,SchemaError) as exc:
        parser.exit(2,f"Graph query rejected: {exc}\n")


if __name__=="__main__":
    main()
