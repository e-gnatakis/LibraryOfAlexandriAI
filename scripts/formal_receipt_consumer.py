#!/usr/bin/env python3
"""Verify a pinned formal plan 0.7/receipt 0.2 with reviewed AXIOM, no producer."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from inspect_evidence import checked, read_json, require

AXIOM_COMMIT="fe466f2fcfc254cbe952bc64b8ab13d1afc35679"
AXIOM_TREE="744b2faaa157656e71eac109526de58d03fc025e"
PLAN_SCHEMA="d2bd2d6fa358babc382bb8c215df21cb078548168e18b1b4d7a2f01073b49982"
RECEIPT_SCHEMA="5efc61b52d24c6dfdeb52c02b8ad6ffd405662101c9a7c8635f75c5d2077b52b"
VERIFY_FORMAT="AXIOM-PLAN-RECEIPT-VERIFICATION/0.2"
FALSE_FLAGS=("received_receipt_paths_accessed","producer_authenticated","scientific_truth_established","canonical_promotion_authorized")
MAX_RESULT=65536


def directory(path):
    path=Path(os.path.abspath(path))
    require(path.is_dir() and path.resolve()==path,"expected explicit non-symlinked local directory")
    return path


def pin_input(path,pin,limit=16*1024*1024):
    require(isinstance(pin,str) and re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent SHA-256 pin")
    path=Path(os.path.abspath(path))
    require(path.resolve()==path,"symlinked receipt input")
    raw=checked(path.parent,path.name,pin)
    require(0<len(raw)<=limit,"receipt input byte bound")
    return path


def check_backend(path):
    path=directory(path)
    def git(*args):
        return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(git("rev-parse","--show-toplevel")==str(path)
            and git("rev-parse","HEAD")==AXIOM_COMMIT
            and git("rev-parse","HEAD^{tree}")==AXIOM_TREE
            and all(row.startswith("H ") for row in git("ls-files","-v").splitlines())
            and not git("-c","core.fsmonitor=false","-c","core.untrackedCache=false","status","--porcelain","--ignored","--untracked-files=all"),
            "expected clean exact reviewed AXIOM checkout, including no ignored files")
    checked(path,"src/axiom/schemas/check-plan-0.7.schema.json",PLAN_SCHEMA)
    checked(path,"src/axiom/schemas/plan-receipt-0.2.schema.json",RECEIPT_SCHEMA)
    return path


def checked_result(raw,plan_pin,report_pin,receipt_pin):
    require(0<len(raw)<=MAX_RESULT,"native result byte bound")
    d=read_json(raw)
    expected={"format":VERIFY_FORMAT,"status":"CONSISTENT","plan_sha256":plan_pin,
              "report_sha256":report_pin,"receipt_sha256":receipt_pin,"plan_schema_sha256":PLAN_SCHEMA,
              "receipt_schema_sha256":RECEIPT_SCHEMA,"executed_steps_recomputed":True,
              **{name:False for name in FALSE_FLAGS}}
    require(set(d)==set(expected)|{"plan_status","plan_exit_code","counts"},"native output fields differ")
    for key,value in expected.items():
        require(type(d[key]) is type(value) and d[key]==value,"native output pins/scope mismatch")
    counts=d["counts"]
    require(type(counts) is dict and set(counts)=={"executed","not_run"} and
            all(type(n) is int and n>=0 for n in counts.values()) and sum(counts.values())>0,
            "invalid actual counts")
    blocked=counts["not_run"]>0
    require(type(d["plan_exit_code"]) is int and d["plan_exit_code"]==int(blocked)
            and d["plan_status"]==("COMPLETED_WITH_NOT_RUN" if blocked else "ALL_EXPECTATIONS_MET"),
            "native status/count mismatch")
    return d


def verify(axiom_source,artifact_root,plan,plan_pin,report,report_pin,receipt,receipt_pin):
    """Inputs/roots are explicit, independently selected by caller, never read from a receipt."""
    source=check_backend(axiom_source)
    root=directory(artifact_root)
    plan=pin_input(plan,plan_pin)
    report=pin_input(report,report_pin)
    receipt=pin_input(receipt,receipt_pin,MAX_RESULT)
    # Use reviewed native module only. No path, command or expected status is
    # parsed from any received receipt by this consumer.
    env={k:v for k,v in os.environ.items() if not k.startswith("PYTHON")}
    env.update(PYTHONPATH=str(source/"src"),PYTHONDONTWRITEBYTECODE="1",PYTHONNOUSERSITE="1")
    argv=[sys.executable,"-B","-s","-m","axiom.plan_receipt","verify","--receipt-version","0.2",
          "--root",str(root),"--plan",str(plan),"--plan-sha256",plan_pin,
          "--plan-schema-sha256",PLAN_SCHEMA,"--report",str(report),"--report-sha256",report_pin,
          "--receipt-schema-sha256",RECEIPT_SCHEMA,"--receipt",str(receipt),"--receipt-sha256",receipt_pin]
    actual=subprocess.run(argv,cwd=source,env=env,capture_output=True,timeout=90)
    require(actual.returncode==0,"actual AXIOM formal receipt replay refused")
    result=checked_result(actual.stdout,plan_pin,report_pin,receipt_pin)
    check_backend(source)
    for path,pin,limit in ((plan,plan_pin,16*1024*1024),(report,report_pin,16*1024*1024),(receipt,receipt_pin,MAX_RESULT)):
        pin_input(path,pin,limit)
    return {"format":"LIBRARY-FORMAL-RECEIPT-CONSUMER/0.1","status":"ACTUAL_REPLAY_CONSISTENT",
            "axiom_commit":AXIOM_COMMIT,"axiom_tree":AXIOM_TREE,"native_verification_sha256":sha256(actual.stdout).hexdigest(),
            "native_verification":result,"received_receipt_paths_accessed":False,"registry_mutated":False,
            "source_mapping_recomputed":False,"raw_measurement_replication":False,
            "scientific_truth_established":False,"producer_authenticated":False,"canonical_promotion_authorized":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--axiom-source",required=True,type=Path)
    parser.add_argument("--artifact-root",required=True,type=Path)
    for name in ("plan","report","receipt"):
        parser.add_argument("--"+name,required=True,type=Path)
        parser.add_argument("--"+name+"-sha256",required=True)
    a=parser.parse_args()
    try:
        result=verify(a.axiom_source,a.artifact_root,a.plan,a.plan_sha256,a.report,a.report_sha256,a.receipt,a.receipt_sha256)
        print(json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False))
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Formal receipt consumer refused: "+str(exc)+"\n")


if __name__=="__main__":
    main()
