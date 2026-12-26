#!/usr/bin/env python3
"""Archive and verify two exact Library/AXIOM mixed workflow receipt variants."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import claim_research_packet as packet
import finite_noaa_transfer as finite
import rational_palmer_transfer as rational
from auxiliary_claim_evidence import known_bundle, CLAIM as NOAA
from auxiliary_claim_catalog import palmer_bundle, PALMER
from inspect_evidence import ROOT, checked, read_json, read_local, require
from validate_registry import check_canonical_admission, verification_record_errors

FORMAT="LIBRARY-MIXED-WORKFLOW-PACKET/0.1"
BASE="experiments/mixed-workflow/"
AXIOM_COMMIT="25867260c04a4632bc97e950b706eb8e90d5b848"
AXIOM_TREE="f05a262275127a904bd5b0fc701616c6d39bcae6"
PLAN_SCHEMA="f41533e99180c7daf1cb203120e20329ccbc94b40eb74c9ea045a264f77a70f4"
RECEIPT_SCHEMA="9cb4ef54a6d3d40a20d7ff48362db822ac1691dd7bd30a6e4f3c3d75bd08922b"
PINS={
    "complete":{"plan.json":"8b77b870b8d68cf4036d0505c3e4d14cc5530100aa0385feaceecb982e1b5743",
                "report.json":"b78b524a788addc178189716d94202f0c0dc4ff4ad465d44ea423a845f820e90",
                "receipt.json":"a56dbc3a73da1e0ed73e07dc745a32fcb2c20c9a62eef1a2db7e5deba8e468c2"},
    "blocked":{"plan.json":"ac71b5d30051add36e7fd33e6bd0b62f0d492c9357f89cccd086064594aaf599",
               "report.json":"15ba391e3b3513d88ade53ce84d691870370d10853804584ab6d97940a56901c",
               "receipt.json":"610f130fd7c88cd9e5b291a48ba7fa979341829b9e2f277ac78197dfef5eefbe"},
}
BLOCK="rational-palmer-gentoo-accepted"


def source_mapping():
    """Only explicit reviewed local case paths; derive designs from pinned data."""
    schema=read_json(checked(ROOT,"registry/verification-record.schema.json",finite.LIB_SCHEMA))
    entities=read_json(read_local(ROOT,"registry/entities.json"))["entities"]
    canonical=checked(ROOT,"registry/verification-records.json",packet.CANONICAL_PIN)
    require(read_json(canonical)["verification_records"]==[],"expected empty canonical registry")
    mapping={}
    for claim,module,archive,prefix,method,load in (
        (NOAA,finite,"experiments/finite-noaa/archive/","auxiliary/noaa-finite/","replay-finite-record",known_bundle),
        (PALMER,rational,"experiments/rational-palmer/archive/","auxiliary/palmer-rational/","replay-rational-record",palmer_bundle)):
        design,design_pin=module.fixed_design()
        descriptor,files=load()
        for case in design["cases"]:
            name=case["case"]
            ref={}
            for role,path in (("artifact",name+"-assertion.json"),("record",name+"/record.json"),("report",name+"/report.json")):
                raw=files[prefix+path]
                ref[role]={"path":archive+path,"sha256":packet.digest(raw)}
            assertion=files[prefix+name+"-assertion.json"]
            require(assertion==module.encode(case["assertion"]) and packet.digest(assertion)==case["assertion_sha256"],
                    "workflow assertion differs from independently derived Library design")
            record=read_json(files[prefix+name+"/record.json"])
            require(record["claim"]["reference"]=={"kind":"axiom_claim","value":case["assertion"]["claim_id"]}
                    and record["verification"]["status"]==case["expected_status"],"local CVR binding or status differs")
            doc={"schema_version":"0.1","last_updated":"2026-12-26","verification_records":[record]}
            require(not verification_record_errors(doc,schema,entities),"portable Library CVR rejected")
            require(bool(verification_record_errors(doc,schema,entities,require_library_claim=True)),"unexpected canonical claim binding")
            try:check_canonical_admission(record,{})
            except ValueError:pass
            else:raise ValueError("unexpected canonical backend admission")
            step_id=("finite-noaa-" if module is finite else "rational-palmer-")+name
            mapping[step_id]={"method":method,**ref,"claim_id":case["assertion"]["claim_id"],"claim_kind":"axiom_claim",
                "source_commit":module.AXIOM_COMMIT,"expected_status":case["expected_status"],
                "source_claim_context_only":claim,"source_sha256":design["source_sha256"],"design_sha256":design_pin,
                "manifest_sha256":descriptor["manifest_sha256"],"synthetic_negative":case["synthetic_negative"],
                "portable_schema_valid":True,"canonical_admission_denied":True}
    require(len(mapping)==6,"unexpected source-case set")
    return mapping


def archive(variant):
    require(variant in PINS,"unknown reviewed workflow variant")
    files={name:checked(ROOT,BASE+variant+"/"+name,pin) for name,pin in PINS[variant].items()}
    plan,report,receipt=[read_json(files[name]) for name in ("plan.json","report.json","receipt.json")]
    mapping=source_mapping()
    require(len(plan["steps"])==len(report["steps"])==len(receipt["steps"])==6
            and {s["id"] for s in plan["steps"]}==mapping.keys(),"unexpected workflow case set")
    rows=[]
    for step,actual,saved in zip(plan["steps"],report["steps"],receipt["steps"],strict=True):
        known=mapping[step["id"]]
        for field in ("method","artifact","record","report","claim_id","claim_kind","source_commit","expected_status"):
            require(step[field]==known[field],"plan differs from independently derived source mapping")
        require(step["id"]==actual["id"]==saved["id"] and actual["decision_status"]==saved["decision_status"]
                and actual["state"]==saved["state"] and actual["blocked_by"]==saved["blocked_by"],
                "stored report and receipt step state differs")
        blocked=variant=="blocked" and step["id"]==BLOCK
        expected="NOT_RUN" if blocked else known["expected_status"]
        require(actual["decision_status"]==expected and actual["state"]==("NOT_RUN" if blocked else "EXECUTED"),
                "unexpected workflow decision")
        if blocked:
            require(actual["envelope"] is None and saved["envelope_sha256"] is None and actual["blocked_by"]==[
                {"step_id":"rational-palmer-gentoo-synthetic-negative","required_status":"ACCEPTED","observed_status":"REJECTED"}],
                "blocked step must retain exact prerequisite and no envelope")
        else:
            require(actual["blocked_by"]==[] and actual["envelope"] is not None
                    and actual["envelope"]["status"]=="CONSISTENT","unexpected executed envelope")
            result=actual["envelope"]["result"]
            require(result["recorded_status"]==known["expected_status"] and result["claim_id"]==known["claim_id"]
                    and result["assertion_sha256"]==known["artifact"]["sha256"]
                    and result["record_sha256"]==known["record"]["sha256"] and result["report_sha256"]==known["report"]["sha256"],
                    "executed envelope source binding differs")
            raw=json.dumps(actual["envelope"],sort_keys=True,separators=(",",":"),allow_nan=False).encode()
            require(packet.digest(raw)==saved["envelope_sha256"],"executed envelope digest differs")
        rows.append({"step_id":step["id"],**known,"archived_state":actual["state"],
                     "archived_decision_status":expected,"blocked_by":actual["blocked_by"]})
    outcomes=dict(Counter(row["archived_decision_status"] for row in rows))
    require(outcomes==({"ACCEPTED":4,"REJECTED":2} if variant=="complete" else {"ACCEPTED":3,"REJECTED":2,"NOT_RUN":1}),
            "unexpected archived decision counts")
    expected_counts={"executed":6 if variant=="complete" else 5,"not_run":0 if variant=="complete" else 1}
    expected_status="ALL_EXPECTATIONS_MET" if variant=="complete" else "COMPLETED_WITH_NOT_RUN"
    require(report["counts"]==receipt["counts"]==expected_counts and report["status"]==receipt["plan_status"]==expected_status
            and receipt["plan_exit_code"]==expected_counts["not_run"]
            and receipt["plan_schema_sha256"]==PLAN_SCHEMA and receipt["receipt_schema_sha256"]==RECEIPT_SCHEMA
            and receipt["executed_steps_recomputed"] is True
            and receipt["canonical_promotion_authorized"] is False
            and receipt["producer_authenticated"] is False
            and receipt["scientific_truth_established"] is False,"unexpected overall archived status")
    return files,rows,outcomes,expected_counts,expected_status


def build(variant):
    files,rows,outcomes,counts,status=archive(variant)
    raw=packet.encode({"format":FORMAT,"variant":variant,"axiom_replay_revision":AXIOM_COMMIT,"axiom_replay_tree":AXIOM_TREE,
        "plan_schema_sha256":PLAN_SCHEMA,"receipt_schema_sha256":RECEIPT_SCHEMA,
        "library_claim_context_only":[NOAA,PALMER],"archived_plan_status":status,"archived_counts":counts,
        "archived_decisions":outcomes,"source_case_mapping":rows,
        "artifacts":[packet.artifact(BASE+variant+"/"+name,raw) for name,raw in sorted(files.items())],
        "actual_workflow_replayed_by_export":False,"source_mapping_recomputed_locally":True,
        "raw_measurement_replication":False,"producer_authenticated":False,"scientific_truth_established":False,
        "canonical_records":0,"canonical_promotion_authorized":False,
        "limitations":["Historical archive transport only; actual verification separately reruns the fixed local plan.",
            "Expected synthetic REJECTED controls and deliberate NOT_RUN routing do not adjudicate scientific claims.",
            "Source claim references are contexts only, not canonical bindings or scientific dependencies."]})
    require(len(raw)<=packet.MAX_PACKET,"workflow packet exceeds byte bound")
    return raw


def replay(variant,path):
    path=path.resolve()
    def git(*args):
        return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git("rev-parse","HEAD")==AXIOM_COMMIT and git("rev-parse","HEAD^{tree}")==AXIOM_TREE
            and not git("status","--porcelain"),"expected clean exact AXIOM #38 backend")
    for name,pin in {"check-plan-0.6.schema.json":PLAN_SCHEMA,"plan-receipt-0.1.schema.json":RECEIPT_SCHEMA}.items():
        checked(path,"src/axiom/schemas/"+name,pin)
    pins=PINS[variant]; local=ROOT/(BASE+variant)
    env=dict(os.environ,PYTHONPATH=str(path/"src"),PYTHONDONTWRITEBYTECODE="1")
    argv=[sys.executable,"-B","-m","axiom.plan_receipt","verify","--root",str(ROOT),
          "--plan",str(local/"plan.json"),"--plan-sha256",pins["plan.json"],"--plan-schema-sha256",PLAN_SCHEMA,
          "--report",str(local/"report.json"),"--report-sha256",pins["report.json"],"--receipt-schema-sha256",RECEIPT_SCHEMA,
          "--receipt",str(local/"receipt.json"),"--receipt-sha256",pins["receipt.json"]]
    result=read_json(subprocess.check_output(argv,cwd=path,env=env,timeout=60))
    require(result["status"]=="CONSISTENT" and result["executed_steps_recomputed"] is True
            and result["plan_sha256"]==pins["plan.json"] and result["report_sha256"]==pins["report.json"]
            and result["receipt_sha256"]==pins["receipt.json"] and result["counts"]=={"executed":6 if variant=="complete" else 5,
                "not_run":0 if variant=="complete" else 1}
            and result["plan_exit_code"]==(0 if variant=="complete" else 1)
            and result["plan_status"]==("ALL_EXPECTATIONS_MET" if variant=="complete" else "COMPLETED_WITH_NOT_RUN")
            and all(result[k] is False for k in ("producer_authenticated","scientific_truth_established",
                    "canonical_promotion_authorized","received_receipt_paths_accessed")),"unexpected actual AXIOM replay")
    return result


def verify(variant,path,pin,axiom_source):
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent workflow packet SHA-256")
    raw=packet.packet_bytes(path)
    require(packet.digest(raw)==pin,"workflow packet SHA-256 mismatch")
    require(raw==build(variant),"workflow packet differs from reviewed local archive")
    actual=replay(variant,axiom_source)
    require(raw==build(variant),"workflow source changed during replay")
    return {"format":FORMAT,"variant":variant,"status":"ACTUAL_REPLAY_CONSISTENT","packet_sha256":pin,
            "actual_axiom_replay":actual,"received_packet_paths_accessed":False,"canonical_promotion_authorized":False,
            "scientific_truth_established":False,"raw_measurement_replication":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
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
                variants.append({"variant":variant,"archived_counts":doc["archived_counts"],"archived_decisions":doc["archived_decisions"],
                                 "local_generated_packet_sha256":packet.digest(raw),"packet_size_bytes":len(raw)})
            raw=packet.encode({"format":"LIBRARY-MIXED-WORKFLOW-CATALOG/0.1","variants":variants,
                "actual_workflow_replayed_by_listing":False,"independent_packet_pin_established":False,"canonical_promotion_authorized":False})
        elif args.command=="export":raw=build(args.variant)
        else:raw=packet.encode(verify(args.variant,args.packet,args.packet_sha256,args.axiom_source))
        sys.stdout.buffer.write(raw)
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"Mixed workflow rejected: {exc}\n")


if __name__=="__main__":main()
