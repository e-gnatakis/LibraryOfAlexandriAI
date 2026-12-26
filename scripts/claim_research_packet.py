#!/usr/bin/env python3
"""Build/check a bounded fixed-profile Palmer research packet, never intake code."""
import argparse
import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys

from inspect_evidence import ROOT, checked, read_local, read_json, require
from export_claim_evidence import export_claim
from query_graph import query
from auxiliary_claim_catalog import PALMER, PREFIX, ARCHIVE, palmer_bundle
from analyze_palmer_penguin_mass import calculate

FORMAT="LIBRARY-CLAIM-RESEARCH-PACKET/0.1"
MAX_PACKET=1024*1024
MAX_ARTIFACT=128*1024
PATH_QUERY=("artifact-palmer-penguins-report","dataset-palmer-penguins-raw")
PREDICATES=("supports","depends_on","contains")
EXPECTED_EDGES=("rel-palmer-report-supports-claim","rel-palmer-claim-depends-on-inputs","rel-palmer-snapshot-contains-dataset")
DATA="data/palmer-penguins/"
SOURCE_PINS={
    DATA+"penguins_raw.csv":"144f623143c9360fd77322a4f86acb06dc198814dbd2669724c63e6457b907bd",
    DATA+"UPSTREAM_DESCRIPTION":"71ffb68cb47285e2ea534da56b2e9af4532148542a063868c38646bd8c990a31",
    DATA+"design.json":"98792b04f13d406aeaeb56a0c8fab232b43f03965c6bd1430736326b87aea923",
    DATA+"result.json":"561ad242c3a9ddca36c864307bea7f1a0fd03afea3a9ca9092f3a98243de45fb",
}
GENERATOR_FILES=("scripts/claim_research_packet.py","scripts/query_graph.py","scripts/export_claim_evidence.py",
                 "scripts/auxiliary_claim_catalog.py","scripts/analyze_palmer_penguin_mass.py")
CANONICAL_PIN="c6fb299ba3b5878911cf6e6bea01a9425db286b48a47547e8467c4a979383f0a"


def digest(raw):return sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(",",":")).encode("utf-8")+b"\n"


def artifact(path,raw):
    require(0<len(raw)<=MAX_ARTIFACT,"local artifact outside byte bound")
    return {"path":path,"sha256":digest(raw),"size_bytes":len(raw),"raw_base64":base64.b64encode(raw).decode("ascii")}


def build(claim):
    require(claim==PALMER,"unsupported exact claim profile")
    canonical=checked(ROOT,"registry/verification-records.json",CANONICAL_PIN)
    require(read_json(canonical)["verification_records"]==[],"expected empty canonical registry")
    dossier=export_claim(claim)
    require(dossier["claim_entity"]["id"]==claim and dossier["canonical_records_for_claim"]==[]
            and dossier["canonical_records_in_registry"]==0 and dossier["preserved_replay"] is None,
            "unexpected claim or canonical boundary")
    graph=query(ROOT/"registry",*PATH_QUERY,PREDICATES,max_hops=3,max_paths=5)
    require(graph["status"]=="found" and graph["complete_within_bounds"] and len(graph["paths"])==1
            and tuple(e["id"] for e in graph["paths"][0]["relations"])==EXPECTED_EDGES,
            "reviewed graph path differs")
    registry_pins={x["path"]:x["sha256"] for x in dossier["registry_sources"]}
    require(all(registry_pins["registry/"+p]==h for p,h in graph["source_sha256"].items()),
            "graph and dossier source snapshots differ")
    files={path:checked(ROOT,path,pin) for path,pin in SOURCE_PINS.items()}
    descriptor,archived=palmer_bundle()
    for logical,raw in archived.items():
        name=logical.removeprefix(PREFIX)
        path="experiments/rational-palmer/replay.json" if name=="replay.json" else ARCHIVE+name
        require(logical.startswith(PREFIX) and path not in files,"unexpected reviewed artifact mapping")
        files[path]=raw
    require(len(files)==18,"unexpected artifact set")
    # Execute only the known local calculation over the pinned raw CSV, never
    # a received program or path. The AXIOM archive is preserved, not reexecuted.
    recomputed=calculate(ROOT/(DATA+"penguins_raw.csv"))
    require(recomputed==read_json(files[DATA+"result.json"]),"descriptive calculation differs from pinned result")
    require(all(digest(read_local(ROOT,path))==digest(raw) for path,raw in files.items()),"local artifact changed during export")
    require(checked(ROOT,"registry/verification-records.json",CANONICAL_PIN)==canonical,"canonical snapshot changed")
    result={"format":FORMAT,"profile":"LIBRARY-PALMER-RESEARCH/0.1","claim_id":claim,
            "claim_dossier":dossier,"graph_query":graph,"auxiliary_descriptor":descriptor,
            "artifacts":[artifact(path,raw) for path,raw in sorted(files.items())],
            "generator_sha256":{path:digest(read_local(ROOT,path)) for path in GENERATOR_FILES},
            "local_descriptive_calculation":{"status":"MATCHES_PINNED_RESULT","source_rows":recomputed["source_rows"],
                "complete_rows":recomputed["complete_rows"],"excluded_rows":recomputed["excluded_rows"],
                "result_sha256":SOURCE_PINS[DATA+"result.json"]},
            "canonical_records":0,"canonical_promotion_authorized":False,
            "axiom_replay_performed":False,"raw_measurement_replication":False,
            "population_inference_performed":False,"causal_inference_performed":False,"scientific_truth_established":False,
            "limitations":["Fixed reviewed Palmer profile, not arbitrary archive intake.",
                "Raw CC0 source and archived AXIOM records are preserved; only local sample calculation is recomputed.",
                "A graph path records existing edges, not inference, causation or scientific proof.",
                "Verification compares exact bytes against a separately trusted matching local checkout and independent packet pin."]}
    raw=encode(result)
    require(len(raw)<=MAX_PACKET,"packet exceeds byte bound")
    return raw


def packet_bytes(path):
    # Only the caller-selected packet path is opened. Do not parse or follow
    # paths included in the packet body. Size bounded before and during read.
    flags=os.O_RDONLY|getattr(os,"O_BINARY",0)|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_NONBLOCK",0)
    initial=path.lstat()
    require(stat.S_ISREG(initial.st_mode) and initial.st_size<=MAX_PACKET,"packet not regular or exceeds byte bound")
    fd=os.open(path,flags)
    with os.fdopen(fd,"rb") as stream:
        st=os.fstat(stream.fileno())
        require(stat.S_ISREG(st.st_mode) and (st.st_dev,st.st_ino)==(initial.st_dev,initial.st_ino)
                and st.st_size<=MAX_PACKET,"packet changed or exceeds byte bound")
        raw=stream.read(MAX_PACKET+1)
    require(0<len(raw)<=MAX_PACKET,"packet empty or exceeds byte bound")
    return raw


def verify(claim,path,pin):
    require(claim==PALMER,"unsupported exact claim profile")
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independently trusted packet SHA-256")
    raw=packet_bytes(path)
    require(digest(raw)==pin,"packet SHA-256 mismatch")
    expected=build(claim)
    # Strict canonical byte equality deliberately rejects alternate encoding,
    # duplicate JSON keys, unsafe paths and all repinned body modifications.
    # No received JSON is parsed or path resolved.
    require(raw==expected,"packet differs from trusted local research snapshot")
    return {"format":FORMAT,"claim_id":claim,"status":"MATCHES_LOCAL_RESEARCH_SNAPSHOT",
            "packet_sha256":pin,"packet_size_bytes":len(raw),"checked_artifacts":18,
            "local_descriptive_calculation_recomputed":True,"received_paths_accessed":False,
            "axiom_replay_performed":False,"scientific_truth_established":False,
            "canonical_promotion_authorized":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for name in ("export","verify"):
        command=sub.add_parser(name);command.add_argument("claim")
        if name=="verify":
            command.add_argument("packet",type=Path);command.add_argument("--packet-sha256",required=True)
    args=parser.parse_args()
    try:
        raw=build(args.claim) if args.command=="export" else encode(verify(args.claim,args.packet,args.packet_sha256))
        sys.stdout.buffer.write(raw)
    except (OSError,ValueError,TypeError,KeyError) as exc:
        parser.exit(2,f"Research packet rejected: {exc}\n")


if __name__=="__main__":main()
