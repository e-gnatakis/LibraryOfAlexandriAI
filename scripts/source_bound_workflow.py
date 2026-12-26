#!/usr/bin/env python3
"""Fixed source-bound workflow archive and actual pinned AXIOM verifier."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import claim_research_packet as p
import mixed_workflow_catalog as mixed
import finite_noaa_transfer as finite
import rational_palmer_transfer as rational
from inspect_evidence import ROOT,checked,read_json,require

FORMAT="LIBRARY-SOURCE-BOUND-WORKFLOW/0.1"
BASE="experiments/source-bound-workflow/"
AXIOM_COMMIT="edf373eb7f90a143047f655361436a37d5c6374d"
AXIOM_TREE="a7718219132ea89243a5be16f1e672f768c226b1"
BINDING_SCHEMA="2ffa7ae8d58d75b005ea2103ac5cd473f8c759aaea05685305033527e189209f"
MAP_SCHEMAS={"annual-co2":"d1ff13f2ef38a1fb79557de91764e8c7eba730654a7b481abb9500ffd2bb4035",
             "palmer-mass":"c534502d081871e1fdaca95bbab9abd5bb30e5a4483ac335f83a2e78d82bb14a"}
PINS={"complete":{"bindings.json":"5a9797d81f184d3478b41132e26e4f7305a6ccb0d34f788f27047db95243deef",
                  "source-report.json":"1554c9243416ddc23f9421e5ce3aced7e6994579e080ed9e77696eed556867c5"},
      "blocked":{"bindings.json":"5369016d5774c2a457b4454e99dba15e3cd0124911a886d54068939aa540abd4",
                 "source-report.json":"216734f2295d94e287e11731a9701f43f0a93e44b1cffc4b41047a13cf13e141"}}
CLAIMS={
    "finite-noaa-negative":("noaa-annual-claim-negative.json","99941f4f5541ed4ddaedda1fe51dc650b123a1558b426896474b955efa6e6729"),
    "finite-noaa-accepted":("noaa-annual-claim-accepted.json","5f71b62823486674aeabf0e5efa55c099b14deabcea92dc4252e2432ebac7a65"),
    "rational-palmer-gentoo-synthetic-negative":("palmer-claim-gentoo-synthetic-negative.json","96ba0d0229605291d575d6c5fbbcb02794dd521ba7c13c64b548b7cfc4f77303"),
    "rational-palmer-adelie-accepted":("palmer-claim-adelie-accepted.json","705d6ce4614dfa51c62331e770fc74f4edb84aa27761359a215f84327e854f09"),
    "rational-palmer-chinstrap-accepted":("palmer-claim-chinstrap-accepted.json","e5c455f5e699c04f2466cf671be3ab1e893e5b8c3e3ab3eb1aea2fa8fb468be4"),
    "rational-palmer-gentoo-accepted":("palmer-claim-gentoo-accepted.json","641640262c75e8b504a2fcaaa35d154f02fea06c8d52977b0fa4f7b91ed315a9"),
}
CLAIM_PATH="examples/library-plans/"


def archive(variant):
    require(variant in PINS,"unknown reviewed source-bound variant")
    local={BASE+variant+"/"+name:checked(ROOT,BASE+variant+"/"+name,pin) for name,pin in PINS[variant].items()}
    report=read_json(local[BASE+variant+"/source-report.json"])
    binding=read_json(local[BASE+variant+"/bindings.json"])
    old_files,old_rows,_,counts,status=mixed.archive(variant)
    old_pins=mixed.PINS[variant]
    require(report["plan_report"]==read_json(old_files["report.json"])
            and report["plan_report_sha256"]==old_pins["report.json"]
            and report["plan_sha256"]==binding["plan_sha256"]==old_pins["plan.json"]
            and report["bindings_sha256"]==PINS[variant]["bindings.json"]
            and report["binding_schema_sha256"]==BINDING_SCHEMA
            and report["plan_schema_sha256"]==mixed.PLAN_SCHEMA,"source-bound report differs from original pinned plan/report")
    require(report["counts"]=={"mapped":6,**counts} and report["plan_status"]==status
            and all(report[k] is False for k in ("producer_authenticated","raw_measurement_replication",
                        "scientific_truth_established","canonical_promotion_authorized")),"unexpected source-bound scope")
    require(len(binding["bindings"])==len(report["mappings"])==len(old_rows)==len(CLAIMS),"unexpected binding set")
    bindings={b["step_id"]:b for b in binding["bindings"]}
    require(set(bindings)==set(CLAIMS),"unexpected exact typed claim IDs")
    nd,_=finite.fixed_design();pd,_=rational.fixed_design()
    for row,old in zip(report["mappings"],old_rows,strict=True):
        step=old["step_id"];b=bindings[step];name,pin=CLAIMS[step]
        claimpath=CLAIM_PATH+name
        claimraw=checked(ROOT,BASE+"claims/"+claimpath,pin)
        local[BASE+"claims/"+claimpath]=claimraw
        claim=read_json(claimraw)
        profile="annual-co2" if step.startswith("finite-noaa-") else "palmer-mass"
        sourcepath=nd["source_path"] if profile=="annual-co2" else pd["source_path"]
        require(row["id"]==step and row["claim_id"]==old["claim_id"]==claim["claim_id"]
                and row["profile"]==b["profile"]==profile
                and row["claim"]==b["claim"]=={"path":claimpath,"sha256":pin}
                and row["source"]==b["source"]=={"path":sourcepath,"sha256":old["source_sha256"]}
                and claim["source_sha256"]==old["source_sha256"]
                and row["assertion"]==old["artifact"] and b["assertion_sha256"]==old["artifact"]["sha256"]
                and row["mapping_schema_sha256"]==b["mapping_schema_sha256"]==MAP_SCHEMAS[profile]
                and row["assertion_schema_sha256"]==b["assertion_schema_sha256"]
                and row["mapping_status"]=="MATCHES_PINNED_ASSERTION"
                and row["backend_state"]==old["archived_state"]
                and row["backend_decision_status"]==old["archived_decision_status"],
                "source mapping differs from independently derived Library case")
        if profile=="annual-co2":
            require([r["mean_millippm"] for r in row["derived"]]==nd["annual_mean_millippm"]
                    and [r["observations"] for r in row["derived"]]==[10,10],"NOAA derived group arithmetic differs")
        else:
            case=next(x for x in pd["cases"] if x["assertion"]["claim_id"]==old["claim_id"])
            terms=case["assertion"]["conclusion"]["terms"]
            sums={x["name"]:x["min"]["num"] for x in case["assertion"]["variables"]}
            d=row["derived"]
            require(d["actual_difference_g"]==case["actual_difference_g"]
                    and d["male"]["sum_g"]==sums["male_sum"] and d["female"]["sum_g"]==sums["female_sum"]
                    and d["male"]["n"]==terms["male_sum"]["den"] and d["female"]["n"]==terms["female_sum"]["den"],
                    "Palmer derived group arithmetic differs")
    planpath=mixed.BASE+variant+"/plan.json"
    local[planpath]=old_files["plan.json"]
    require(len(local)==9,"unexpected source-bound transport set")
    return local,report


def build(variant):
    files,report=archive(variant)
    raw=p.encode({"format":FORMAT,"variant":variant,"axiom_revision":AXIOM_COMMIT,"axiom_tree":AXIOM_TREE,
        "binding_schema_sha256":BINDING_SCHEMA,"plan_schema_sha256":mixed.PLAN_SCHEMA,
        "archived_counts":report["counts"],"archived_plan_status":report["plan_status"],
        "legacy_plan_report_sha256":report["plan_report_sha256"],"mappings":report["mappings"],
        "library_claim_context_only":[mixed.NOAA,mixed.PALMER],
        "artifacts":[p.artifact(path,raw) for path,raw in sorted(files.items())],
        "source_mapping_recomputed_locally":True,"actual_axiom_replayed_by_export":False,
        "raw_measurement_replication":False,"scientific_truth_established":False,"producer_authenticated":False,
        "canonical_promotion_authorized":False,"canonical_records":0,
        "limitations":["Archive transport verifies original bytes and independently rederived local source cases, not backend replay.",
                       "All six source mappings match; NOT_RUN records no backend execution for that case.",
                       "Source-derived numerical assertions do not verify original measurements or scientific truth."]})
    require(len(raw)<=p.MAX_PACKET,"source-bound packet exceeds byte limit")
    return raw


def replay(variant,path):
    path=path.resolve()
    def git(*args):
        return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git("rev-parse","HEAD")==AXIOM_COMMIT and git("rev-parse","HEAD^{tree}")==AXIOM_TREE
            and not git("status","--porcelain"),"expected clean exact AXIOM #41 backend")
    for name,pin in {"source-bound-plan-0.1.schema.json":BINDING_SCHEMA,
                     "check-plan-0.6.schema.json":mixed.PLAN_SCHEMA,
                     "annual-mean-difference-0.1.schema.json":MAP_SCHEMAS["annual-co2"],
                     "palmer-sample-mass-difference-0.1.schema.json":MAP_SCHEMAS["palmer-mass"]}.items():
        checked(path,"src/axiom/schemas/"+name,pin)
    local=ROOT/(BASE+variant);pins=PINS[variant]
    env=dict(os.environ,PYTHONPATH=str(path/"src"),PYTHONDONTWRITEBYTECODE="1")
    argv=[sys.executable,"-B","-m","axiom.source_plan","--root",str(ROOT),"--claim-root",str(ROOT/(BASE+"claims")),
          "--plan",str(ROOT/(mixed.BASE+variant+"/plan.json")),"--plan-sha256",mixed.PINS[variant]["plan.json"],
          "--plan-schema-sha256",mixed.PLAN_SCHEMA,"--bindings",str(local/"bindings.json"),"--bindings-sha256",pins["bindings.json"],
          "--binding-schema-sha256",BINDING_SCHEMA,"--compare-report",str(local/"source-report.json"),
          "--report-sha256",pins["source-report.json"]]
    result=subprocess.run(argv,cwd=path,env=env,capture_output=True,timeout=60)
    expected_exit=0 if variant=="complete" else 1
    require(result.returncode==expected_exit and result.stdout==checked(ROOT,BASE+variant+"/source-report.json",pins["source-report.json"]),
            "actual source-bound replay failed or differs from reviewed report")
    return {"actual_exit_code":result.returncode,"source_report_sha256":p.digest(result.stdout),
            "counts":read_json(result.stdout)["counts"],"plan_report_sha256":read_json(result.stdout)["plan_report_sha256"],
            "all_source_mappings_recomputed":True,"eligible_backends_reexecuted":True}


def verify(variant,path,pin,axiom):
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent packet SHA-256")
    raw=p.packet_bytes(path)
    require(p.digest(raw)==pin,"source-bound packet SHA-256 mismatch")
    require(raw==build(variant),"source-bound packet differs from reviewed local archive")
    actual=replay(variant,axiom)
    require(raw==build(variant),"source-bound archive changed during replay")
    return {"format":FORMAT,"variant":variant,"status":"ACTUAL_SOURCE_BOUND_REPLAY_CONSISTENT",
        "packet_sha256":pin,"actual_replay":actual,"received_packet_paths_accessed":False,
        "raw_measurement_replication":False,"scientific_truth_established":False,"canonical_promotion_authorized":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("list")
    for name in ("export","verify"):
        command=sub.add_parser(name);command.add_argument("variant",choices=list(PINS))
        if name=="verify":
            command.add_argument("packet",type=Path);command.add_argument("--packet-sha256",required=True)
            command.add_argument("--axiom-source",required=True,type=Path)
    args=parser.parse_args()
    try:
        if args.command=="list":
            variants=[]
            for variant in PINS:
                raw=build(variant);doc=read_json(raw)
                variants.append({"variant":variant,"counts":doc["archived_counts"],"packet_sha256":p.digest(raw),
                                 "packet_size_bytes":len(raw),"archived_plan_status":doc["archived_plan_status"]})
            raw=p.encode({"format":"LIBRARY-SOURCE-BOUND-CATALOG/0.1","variants":variants,
                "actual_axiom_replayed_by_listing":False,"independent_packet_pin_established":False,"canonical_promotion_authorized":False})
        elif args.command=="export":raw=build(args.variant)
        else:raw=p.encode(verify(args.variant,args.packet,args.packet_sha256,args.axiom_source))
        sys.stdout.buffer.write(raw)
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"Source-bound workflow rejected: {exc}\n")

if __name__=="__main__":main()
