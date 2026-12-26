#!/usr/bin/env python3
"""Fixed reviewed NOEMA declarations linked to actual AXIOM numerical checks."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from fractions import Fraction
import claim_research_packet as p
import mixed_workflow_catalog as mixed
from inspect_evidence import ROOT,checked,read_json,require

BASE="experiments/noema-quantity-bridge/"
REPORT=BASE+"association.json"
NOEMA_COMMIT="8aedb8acb75c5f14256f22d388f7bb84249efcfd"
NOEMA_TREE="72d9a643a1e8650b6f595f35c5af775438c03782"
ORIGINAL_DECODER="fd58ae299d4b4b6663f381c36595d98ae73b83f0"
AXIOM_COMMIT="eef9f8d103ac648abe369f669e1c176fb8cb068f"
AXIOM_TREE="045a9665d539989f41fd04f80e7cc58057fdc2a6"
PINS={
    "palmer":{"declaration.sx":"b0e0be2ea8cc8c61ed738ff1f62acc56160453b4fc7ac31dc28647fdbcc18aa0",
              "normalized.json":"f8568e2a3b620794d97d3e25e103bfe908e1505061c5d33e882bdff57dd79e2b",
              "axiom-result.json":"52f2eddf62a7312fd81c192c98c424703748942e79080bebef98b9ccf7890459"},
    "noaa":{"declaration.sx":"e63c7a77f399e695cee3c20e40a16c21955d58b23983c987bf7d0bf0a3d74e22",
            "normalized.json":"38d89146bca1fb199f212a16f92aa13426697b17bdfa8b0ccf76d8c65647ae4a",
            "axiom-result.json":"86a49b84202b5eaf8e53116c3c28781d5c17b60bc7969351cede6e87b4e0a8fe"},
}
CLAIM_ROOT="experiments/source-bound-workflow/claims/examples/library-plans/"
PROFILE={
    "palmer":{"step":"rational-palmer-adelie-accepted","context_claim":mixed.PALMER,
        "reported_source":"data/palmer-penguins/result.json","reported_source_sha256":"561ad242c3a9ddca36c864307bea7f1a0fd03afea3a9ca9092f3a98243de45fb",
        "claim":CLAIM_ROOT+"palmer-claim-adelie-accepted.json","claim_sha256":"705d6ce4614dfa51c62331e770fc74f4edb84aa27761359a215f84327e854f09",
        "source":"data/palmer-penguins/penguins_raw.csv","source_sha256":"144f623143c9360fd77322a4f86acb06dc198814dbd2669724c63e6457b907bd",
        "mapping_schema_sha256":"c534502d081871e1fdaca95bbab9abd5bb30e5a4483ac335f83a2e78d82bb14a",
        "assertion_schema_sha256":"7af8427855059ffa150dd057cf32e2198d0b5e9b6d8dcd29dccee7504c756e73",
        "declaration_origin":"public_authored_NOEMA_PR60_Palmer_demo",
        "origin_path":"experiments/discourse-02/examples/palmer-reported-quantity.sx",
        "origin_commit":NOEMA_COMMIT,"origin_repository":"https://github.com/e-gnatakis/Noema"},
    "noaa":{"step":"finite-noaa-accepted","context_claim":mixed.NOAA,
        "reported_source":"data/noaa-co2/result.json","reported_source_sha256":"21092c7eb3e503aec589a4e7628ebc47b2995d2d2f247e51d751ecef86290faa",
        "claim":CLAIM_ROOT+"noaa-annual-claim-accepted.json","claim_sha256":"5f71b62823486674aeabf0e5efa55c099b14deabcea92dc4252e2432ebac7a65",
        "source":"data/noaa-co2/co2_annmean_gl.csv","source_sha256":"7b40c6d4f208baa44259e6baafaaa3f878c6e51db3dd77b08055379f35ad0d7c",
        "mapping_schema_sha256":"d1ff13f2ef38a1fb79557de91764e8c7eba730654a7b481abb9500ffd2bb4035",
        "assertion_schema_sha256":"1af292a1c72d4835797201d6a86a4013ac63edf5ff5125ab8e6de82ab5117129",
        "declaration_origin":"separately_authored_AXIOM_PR42_NOAA_declaration",
        "origin_path":"docs/NOEMA_QUANTITY_BRIDGE_0.1.md","origin_commit":AXIOM_COMMIT,"origin_repository":"https://github.com/e-gnatakis/AXIOM"},
}


def association():
    mappings=mixed.source_mapping();rows=[]
    for context,profile in PROFILE.items():
        local={name:checked(ROOT,BASE+context+"/"+name,pin) for name,pin in PINS[context].items()}
        normalized=read_json(local["normalized.json"]);result=read_json(local["axiom-result.json"])
        source=mappings[profile["step"]]
        for key in ("reported_source","claim","source"):
            checked(ROOT,profile[key],profile[key+"_sha256"])
        assertion=source["artifact"]
        checked(ROOT,assertion["path"],assertion["sha256"])
        statement=normalized["records"][2]
        require(normalized["profile"]=="NOEMA-DISCOURSE/0.2" and normalized["context"]==context
                and statement["type"]=="claim" and statement["actor"]=="Library" and statement["mode"]=="reported"
                and statement["certainty"]=="certain" and statement["statement"]["uncertainty"]=={"kind":"not-stated"}
                and statement["statement"]==result["reported_quantity"],"reported quantity/scope differs")
        mapping=result["raw_source_mapping"]
        require(result["context"]==context and result["status"]==mapping["status"]=="ACCEPTED"
                and result["typed_claim_byte_match"] is True and mapping["assertion_byte_match"] is True
                and result["normalized_sha256"]==PINS[context]["normalized.json"]
                and result["reported_source_sha256"]==profile["reported_source_sha256"]
                and result["typed_claim_sha256"]==profile["claim_sha256"]
                and result["reported_source_url"]==normalized["records"][1]["url"]
                and mapping["source_sha256"]==profile["source_sha256"]==source["source_sha256"]
                and mapping["assertion_sha256"]==assertion["sha256"] and mapping["claim_id"]==source["claim_id"]
                and all(result[k] is False for k in ("authorization_established","canonical_promotion_authorized",
                         "reported_actor_authenticated","scientific_truth_established"))
                and mapping["raw_measurement_replication"] is False,"unexpected adapter binding/scope")
        value=result["reported_quantity"]["value"];num=Fraction(int(value["numerator"]),int(value["denominator"]))
        if context=="palmer":
            require(num==Fraction(49250,73) and mapping["sample"]["actual_difference_g"]=={"num":49250,"den":73}
                    and mapping["rational_result"]["status"]=="ACCEPTED","unexpected Palmer exact check")
        else:
            require(num==Fraction(26939,500) and num*1000==mapping["actual_difference_millippm"]==53878
                    and mapping["finite_result"]["status"]=="ACCEPTED","unexpected NOAA exact conversion/check")
        rows.append({"context":context,"library_claim_context_only":profile["context_claim"],"axiom_local_claim_id":source["claim_id"],
            "declaration_origin":profile["declaration_origin"],"origin_commit":profile["origin_commit"],
            "origin_repository":profile["origin_repository"],"origin_path":profile["origin_path"],
            "artifacts":[{"path":BASE+context+"/"+name,"sha256":PINS[context][name],"size_bytes":len(raw)} for name,raw in local.items()],
            "source_report":{"path":profile["reported_source"],"sha256":profile["reported_source_sha256"],"reported_url":result["reported_source_url"]},
            "source":{"path":profile["source"],"sha256":profile["source_sha256"]},
            "typed_claim":{"path":profile["claim"],"sha256":profile["claim_sha256"]},"assertion":assertion,
            "reported_quantity":result["reported_quantity"],"archived_adapter_status":result["status"],
            "typed_claim_byte_match":True,"assertion_byte_match":True,"reported_certainty_is_report_only":True,
            "scientific_truth_established":False,"canonical_promotion_authorized":False})
    return p.encode({"format":"LIBRARY-NOEMA-QUANTITY-ASSOCIATION/0.1","rows":rows,
        "noema_decoder_revision":NOEMA_COMMIT,"noema_decoder_tree":NOEMA_TREE,"original_palmer_decoder_revision":ORIGINAL_DECODER,
        "axiom_adapter_revision":AXIOM_COMMIT,"axiom_adapter_tree":AXIOM_TREE,"actual_replay_performed_by_export":False,
        "canonical_records":0,"canonical_promotion_authorized":False,"scientific_truth_established":False,
        "raw_measurement_replication":False,"producer_authenticated":False,
        "limitations":["Reviewed association is claim context only, not a graph relation or canonical binding.",
            "Not-stated uncertainty is not zero; reported certainty does not mean physical truth.",
            "Two exact literal declarations, not general language interpretation or model superiority."]})


def producer(path,commit,tree,label):
    path=path.resolve()
    def git(*args):return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git("rev-parse","HEAD")==commit and git("rev-parse","HEAD^{tree}")==tree
            and not git("status","--porcelain"),"expected clean exact "+label+" checkout")
    return path


def adapter_command(context,axiom):
    profile=PROFILE[context];source=mixed.source_mapping()[profile["step"]]
    args=[sys.executable,"-B","-m","axiom.noema_claim",
          "--normalized",str(ROOT/(BASE+context+"/normalized.json")),"--normalized-sha256",PINS[context]["normalized.json"]]
    for key in ("reported_source","claim","source"):
        flag=key.replace("_","-")
        args += ["--"+flag,str(ROOT/profile[key]),"--"+flag+"-sha256",profile[key+"_sha256"]]
    args += ["--assertion",str(ROOT/source["artifact"]["path"]),"--assertion-sha256",source["artifact"]["sha256"],
             "--mapping-schema-sha256",profile["mapping_schema_sha256"],"--assertion-schema-sha256",profile["assertion_schema_sha256"]]
    return args,dict(os.environ,PYTHONPATH=str(axiom/"src"),PYTHONDONTWRITEBYTECODE="1")


def replay(noema,axiom):
    n=producer(noema,NOEMA_COMMIT,NOEMA_TREE,"NOEMA #60")
    a=producer(axiom,AXIOM_COMMIT,AXIOM_TREE,"AXIOM #42")
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1")
    rows=[]
    for context,profile in PROFILE.items():
        wire=checked(ROOT,BASE+context+"/declaration.sx",PINS[context]["declaration.sx"])
        if context=="palmer":
            require(wire==checked(n,profile["origin_path"],PINS[context]["declaration.sx"]),"public NOEMA authored wire differs")
        else:
            upstream=(a/profile["origin_path"]).read_text()
            require(wire==upstream.split("```text\n",1)[1].split("```",1)[0].encode(),"separately authored NOAA declaration differs")
        raw=subprocess.check_output([sys.executable,"-B",str(n/"experiments/discourse-02/quantity_cli.py"),"decode"],
                                     input=wire,cwd=n,env=env,timeout=30)
        require(raw==checked(ROOT,BASE+context+"/normalized.json",PINS[context]["normalized.json"]),"actual NOEMA normalized bytes differ")
        upstream_name="noema-palmer-adelie.json" if context=="palmer" else "noema-noaa-annual.json"
        require(raw==checked(a,"examples/library-plans/"+upstream_name,PINS[context]["normalized.json"]),
                "normalized projection differs from reviewed AXIOM input")
        if context=="palmer":
            require(raw==checked(n,"experiments/discourse-02/examples/palmer-reported-quantity.json",PINS[context]["normalized.json"]),
                    "normalized projection differs from public NOEMA report")
        args,backend_env=adapter_command(context,a)
        output=subprocess.check_output(args,cwd=a,env=backend_env,timeout=60)
        require(output==checked(ROOT,BASE+context+"/axiom-result.json",PINS[context]["axiom-result.json"]),
                "actual AXIOM adapter result differs from independently reviewed bytes")
        rows.append({"context":context,"actual_noema_decoder_reexecuted":True,
                     "actual_axiom_adapter_reexecuted":True,"normalized_sha256":p.digest(raw),
                     "axiom_result_sha256":p.digest(output),"status":"ACCEPTED"})
    return rows


def verify(pin,noema,axiom):
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent association report SHA-256")
    raw=checked(ROOT,REPORT,pin)
    require(raw==association(),"association differs from reviewed local evidence")
    rows=replay(noema,axiom)
    require(raw==association(),"local association changed during replay")
    return {"format":"LIBRARY-NOEMA-QUANTITY-ASSOCIATION-VERIFICATION/0.1","status":"ACTUAL_REPLAY_CONSISTENT",
        "association_sha256":pin,"rows":rows,"scientific_truth_established":False,"canonical_promotion_authorized":False,
        "received_paths_accessed":False,"producer_authenticated":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("export")
    v=sub.add_parser("verify");v.add_argument("--association-sha256",required=True);v.add_argument("--noema-source",required=True,type=Path);v.add_argument("--axiom-source",required=True,type=Path)
    args=parser.parse_args()
    try:
        raw=association() if args.command=="export" else p.encode(verify(args.association_sha256,args.noema_source,args.axiom_source))
        sys.stdout.buffer.write(raw)
    except (OSError,ValueError,TypeError,KeyError,IndexError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"NOEMA quantity association rejected: {exc}\n")

if __name__=="__main__":main()
