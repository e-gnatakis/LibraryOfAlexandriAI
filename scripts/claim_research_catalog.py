#!/usr/bin/env python3
"""Explicit local catalog of two reviewed claim research packet profiles."""
import argparse
from pathlib import Path
import re
import sys

import claim_research_packet as palmer
from analyze_noaa_co2_decades import calculate
from auxiliary_claim_evidence import CLAIM as NOAA, PREFIX, ARCHIVE, known_bundle
from export_claim_evidence import export_claim
from inspect_evidence import ROOT, checked, read_local, read_json, require
from query_graph import query

FORMAT=palmer.FORMAT
PROFILE="LIBRARY-NOAA-RESEARCH/0.1"
DATA="data/noaa-co2/"
PINS={
    DATA+"co2_annmean_gl.csv":"7b40c6d4f208baa44259e6baafaaa3f878c6e51db3dd77b08055379f35ad0d7c",
    DATA+"co2_mm_gl.csv":"d6621deed45dd49827e479b3b243ec7f13fb3f8ae2caec8d428a65cb5fdf150b",
    DATA+"result.json":"21092c7eb3e503aec589a4e7628ebc47b2995d2d2f247e51d751ecef86290faa",
    DATA+"README.md":"364b77ed47aaee6bea0a4ca34889752c72e910fa8b1c512bc75da50b272bec6d",
    "experiments/finite-noaa/design.json":"f6ef3bd063666336c66dd1a24edc7096454617f69daad8adca9d2f9d5332b908",
}
GENERATOR_FILES=("scripts/claim_research_catalog.py","scripts/claim_research_packet.py","scripts/query_graph.py",
                 "scripts/export_claim_evidence.py","scripts/auxiliary_claim_evidence.py","scripts/analyze_noaa_co2_decades.py")
PATH_QUERY=("artifact-noaa-global-co2-report","dataset-noaa-global-co2")
EDGES=("rel-noaa-report-supports-claim","rel-noaa-claim-depends-on-inputs","rel-noaa-snapshot-contains-dataset")


def build_noaa(claim):
    require(claim==NOAA,"unsupported exact NOAA claim")
    canonical=checked(ROOT,"registry/verification-records.json",palmer.CANONICAL_PIN)
    require(read_json(canonical)["verification_records"]==[],"expected empty canonical registry")
    dossier=export_claim(claim)
    require(dossier["claim_entity"]["id"]==claim and dossier["canonical_records_for_claim"]==[]
            and dossier["canonical_records_in_registry"]==0 and dossier["preserved_replay"] is None,
            "unexpected claim or canonical boundary")
    graph=query(ROOT/"registry",*PATH_QUERY,palmer.PREDICATES,max_hops=3,max_paths=5)
    require(graph["status"]=="found" and graph["complete_within_bounds"] and len(graph["paths"])==1
            and tuple(e["id"] for e in graph["paths"][0]["relations"])==EDGES,"reviewed NOAA graph path differs")
    registry_pins={x["path"]:x["sha256"] for x in dossier["registry_sources"]}
    require(all(registry_pins["registry/"+p]==h for p,h in graph["source_sha256"].items()),
            "graph and dossier source snapshots differ")
    files={path:checked(ROOT,path,pin) for path,pin in PINS.items()}
    descriptor,archived=known_bundle()
    for logical,raw in archived.items():
        name=logical.removeprefix(PREFIX)
        path="experiments/finite-noaa/replay.json" if name=="replay.json" else ARCHIVE+name
        require(logical.startswith(PREFIX) and path not in files,"unexpected reviewed artifact mapping")
        files[path]=raw
    require(len(files)==13,"unexpected NOAA artifact set")
    # Only the trusted local numerical analysis is executed.
    recomputed=calculate(ROOT/(DATA+"co2_annmean_gl.csv"),ROOT/(DATA+"co2_mm_gl.csv"))
    require(recomputed==read_json(files[DATA+"result.json"]),"descriptive calculation differs from pinned result")
    require(all(palmer.digest(read_local(ROOT,path))==palmer.digest(raw) for path,raw in files.items()),
            "local artifact changed during export")
    require(checked(ROOT,"registry/verification-records.json",palmer.CANONICAL_PIN)==canonical,"canonical snapshot changed")
    result={"format":FORMAT,"profile":PROFILE,"claim_id":claim,"claim_dossier":dossier,
            "graph_query":graph,"auxiliary_descriptor":descriptor,
            "artifacts":[palmer.artifact(path,raw) for path,raw in sorted(files.items())],
            "generator_sha256":{path:palmer.digest(read_local(ROOT,path)) for path in GENERATOR_FILES},
            "local_descriptive_calculation":{"status":"MATCHES_PINNED_RESULT",
                 "periods":recomputed["periods"],"published_annual_values":20,"published_monthly_values":240,
                 "annual_difference_ppm":recomputed["annual"]["difference_ppm"],
                 "monthly_equal_weight_difference_ppm":recomputed["monthly"]["difference_ppm"],
                 "result_sha256":PINS[DATA+"result.json"]},
            "canonical_records":0,"canonical_promotion_authorized":False,
            "axiom_replay_performed":False,"raw_measurement_replication":False,
            "population_inference_performed":False,"causal_inference_performed":False,"scientific_truth_established":False,
            "limitations":["Fixed reviewed NOAA published aggregate profile, not arbitrary archive intake.",
                "Published annual and monthly means are distinct processed aggregates, not raw measurements.",
                "Only local descriptive annual/monthly arithmetic is recomputed; archived finite AXIOM cases are preserved.",
                "A graph path records existing edges, not inference, causation or scientific proof.",
                "Verification compares exact bytes against a separately trusted matching local checkout and independent packet pin."]}
    raw=palmer.encode(result)
    require(len(raw)<=palmer.MAX_PACKET,"packet exceeds byte bound")
    return raw


def verify_noaa(claim,path,pin):
    require(claim==NOAA,"unsupported exact NOAA claim")
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independently trusted packet SHA-256")
    raw=palmer.packet_bytes(path)
    require(palmer.digest(raw)==pin,"packet SHA-256 mismatch")
    require(raw==build_noaa(claim),"packet differs from trusted local research snapshot")
    return {"format":FORMAT,"claim_id":claim,"status":"MATCHES_LOCAL_RESEARCH_SNAPSHOT",
            "packet_sha256":pin,"packet_size_bytes":len(raw),"checked_artifacts":13,
            "local_descriptive_calculation_recomputed":True,"received_paths_accessed":False,
            "axiom_replay_performed":False,"scientific_truth_established":False,"canonical_promotion_authorized":False}


CATALOG={
    palmer.PALMER:("LIBRARY-PALMER-RESEARCH/0.1","examples/research_packets/palmer.json",18,palmer.build,palmer.verify),
    NOAA:(PROFILE,"examples/research_packets/noaa.json",13,build_noaa,verify_noaa),
}


def entry(claim):
    require(claim in CATALOG,"unsupported exact claim profile")
    return CATALOG[claim]


def listing():
    profiles=[]
    for claim,(profile,path,count,build,_) in sorted(CATALOG.items()):
        raw=build(claim)
        profiles.append({"claim_id":claim,"profile":profile,"format":FORMAT,"example_path":path,
                         "local_generated_packet_sha256":palmer.digest(raw),"packet_size_bytes":len(raw),
                         "artifact_count":count,"example_matches_current_snapshot":palmer.packet_bytes(ROOT/path)==raw})
    return {"format":"LIBRARY-CLAIM-RESEARCH-CATALOG/0.1","profiles":profiles,
            "independent_packet_pin_established":False,"canonical_promotion_authorized":False,
            "limitations":["Local generated digests are discovery metadata, not independent trust or publisher authentication."]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("list")
    for name in ("export","verify"):
        command=sub.add_parser(name);command.add_argument("claim")
        if name=="verify":
            command.add_argument("packet",type=Path);command.add_argument("--packet-sha256",required=True)
    args=parser.parse_args()
    try:
        if args.command=="list":
            raw=palmer.encode(listing())
        elif args.command=="export":
            raw=entry(args.claim)[3](args.claim)
        else:
            raw=palmer.encode(entry(args.claim)[4](args.claim,args.packet,args.packet_sha256))
        sys.stdout.buffer.write(raw)
    except (OSError,ValueError,TypeError,KeyError) as exc:
        parser.exit(2,f"Research catalog rejected: {exc}\n")


if __name__=="__main__":main()
