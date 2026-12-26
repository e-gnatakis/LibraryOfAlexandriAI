#!/usr/bin/env python3
"""Exact bounded closed-interval nonnegativity demonstration and replay."""
import argparse
from fractions import Fraction
import os
from pathlib import Path
import re
import subprocess
import sys
import claim_research_packet as p
from inspect_evidence import ROOT,checked,read_json,require

BASE="experiments/formal-interval-cover/"
REPORT=BASE+"demonstration.json"
DESIGN_PIN="97f3ea1feeca8fb4b8099a873f27582eb8ff0a81f4bdba959ea60420272c4d21"
PRODUCER="5fe572c19b43e614fbcb058559d7f5d462ee5f62"
PRODUCER_TREE="1a970a3fc688d159015b21380a9e6c93f621feb5"
CERTIFIER="292c5d5449aa3438758250264987e7bdb14107b8"
CERTIFIER_TREE="fcf6e10daf80d3fa671d1242fb534fc1d35c00ad"
SCHEMA="ede1a57b7da8d7cf8d4736fb1fabdd2a4becb7d790c49a72da8cf9a498f0a9af"
CERT_SCHEMA="9cf041aa918c3a7e2dffbc58e0eb5567725d9f21747ff7743905683b54848f23"
PINS={
    "quarter-root-square":{"report.json":"c18e0043154f4a1d186bbbc1723efff115afe2b5a3181152ed47c1fcd341f109",
        "certificate.json":"bdecaae31bcfb1d9d74f64f2bfa374bf427a5fb7c6b32100292dc3598e1333f2",
        "verification.json":"1187cdc9a5ec5708feb529395275961516b343e0fea63c83dfdd8e9c0ff8007e"},
    "false-negative":{"report.json":"d3175dd8376c1935f9e86184d46c13bca4826390b4f49aba54aa9947de74786e",
        "certificate.json":"b9a4ef866dd0056b7393bec87cda5742d05531e6af18f8d1c8db3b542edf581d",
        "verification.json":"949af943c45b28c23e704abb9802013afc03226f62044eaf82cd65d6c15f22fe"},
    "non-dyadic-root":{"report.json":"5ac6505bb9cfcebbd034ab19b660d45e3e1bdda701327ca2a4c35f6861bba7b3",
        "creation.json":"9b0c051c620d4d806afdd89b7d24015b946b719fcd463738fd151cd6421459f9"}
}


def rat(x):return Fraction(x["num"],x["den"])


def check_leaves(expected,actual,k):
    require(len(expected)==len(actual),"leaf count differs from frozen cover")
    previous=Fraction(0)
    for frozen,leaf in zip(expected,actual,strict=True):
        a,b=rat(leaf["lower"]),rat(leaf["upper"]);l,r=k*a-1,k*b-1
        coefficients=[l*l,l*r,r*r]
        require(a==previous and b>a and [rat(x) for x in leaf["coefficients"]]==coefficients
                and all(leaf[key]==frozen[key] for key in ("lower","upper","coefficients")),
                "leaf differs from independently hand-derived exact affine Bernstein conversion")
        require((leaf.get("status","BERNSTEIN_NONNEGATIVE")=="BERNSTEIN_NONNEGATIVE")==frozen["certified"]
                and (min(coefficients)>=0)==frozen["certified"],"leaf proof status differs")
        previous=b
    require(previous==1,"whole interval cover incomplete")


def archive():
    design=read_json(checked(ROOT,BASE+"design.json",DESIGN_PIN))
    require(design["producer_commit"]==PRODUCER and design["producer_tree"]==PRODUCER_TREE
            and design["certificate_commit"]==CERTIFIER and design["certificate_tree"]==CERTIFIER_TREE
            and design["assertion_schema_sha256"]==SCHEMA and design["certificate_schema_sha256"]==CERT_SCHEMA,
            "unexpected reviewed design")
    checked(ROOT,"registry/verification-records.json",p.CANONICAL_PIN)
    rows=[]
    for case in design["cases"]:
        name=case["case"];status=case["expected_status"]
        assertion=checked(ROOT,BASE+name+"-assertion.json",case["assertion_sha256"])
        files={file:checked(ROOT,BASE+name+"/"+file,pin) for file,pin in PINS[name].items()}
        report=read_json(files["report.json"])
        require(report["status"]==status and report["assertion_sha256"]==case["assertion_sha256"]
                and report["nonnegativity_established"]==(status=="ACCEPTED") and not report["canonical_promotion_authorized"],
                "unexpected exact interval outcome")
        row={"case":name,"assertion":{"path":BASE+name+"-assertion.json","sha256":case["assertion_sha256"],"size_bytes":len(assertion)},
             "archived_outcome":status,"coverage_complete":report["coverage_complete"],
             "nonnegativity_established":report["nonnegativity_established"],
             "artifacts":[{"path":BASE+name+"/"+f,"sha256":p.digest(raw),"size_bytes":len(raw)} for f,raw in files.items()]}
        if status!="REJECTED":
            require(report["root_bernstein_coefficients"]==case["initial_coefficients"]
                    and report["coverage_complete"] and report["counterexample"] is None,"unexpected initial coefficients or coverage")
            check_leaves(case["expected_leaves"],report["leaves"],4 if status=="ACCEPTED" else 3)
            row["leaves"]=report["leaves"]
        else:
            w=report["counterexample"]
            xx=rat(w["assignment"]["x"]);value=(4*xx-1)**2-Fraction(1,4)
            require(0<=xx<=1 and value==rat(w["value"])==Fraction(-1,4) and xx==rat(case["expected_witness"]["x"])
                    and report["leaves"] is None and not report["coverage_complete"],"direct false-control witness differs")
            row["counterexample"]=w
        if status=="INCONCLUSIVE":
            creation=read_json(files["creation.json"])
            require(creation["status"]=="INCONCLUSIVE" and creation["certificate_issued"] is False
                    and creation["resource_limit"]==report["resource_limit"]=="subdivision_depth_limit"
                    and not (ROOT/(BASE+name+"/certificate.json")).exists(),"known-true nonproof must have no certificate")
            unresolved=[x for x in report["leaves"] if x["status"]=="UNRESOLVED"]
            require(len(unresolved)==1 and all(unresolved[0][k]==case["expected_unresolved_region"][k] for k in ("lower","upper")),
                    "unexpected unresolved region")
            row.update(certificate_issued=False,resource_limit=creation["resource_limit"],unresolved_region=unresolved[0])
        else:
            cert=read_json(files["certificate.json"]);verified=read_json(files["verification.json"])
            require(cert["status"]==status and cert["assertion_sha256"]==case["assertion_sha256"]
                    and cert["root_bernstein_coefficients"]==report["root_bernstein_coefficients"]
                    and verified["status"]=="CERTIFICATE_VALID" and verified["verified_outcome"]==status
                    and verified["certificate_sha256"]==PINS[name]["certificate.json"]
                    and verified["nonnegativity_established"]==(status=="ACCEPTED")
                    and verified["scientific_truth_established"] is False and verified["canonical_promotion_authorized"] is False,
                    "unexpected independent certificate scope")
            if status=="ACCEPTED":check_leaves(case["expected_leaves"],cert["leaves"],4)
            else:require(cert["leaves"] is None and cert["counterexample"]==report["counterexample"],"unexpected negative certificate")
            row.update(certificate_issued=True,independent_verification=verified["status"],
                       independent_integer_operations=verified["independent_integer_operations"])
        rows.append(row)
    return p.encode({"format":"LIBRARY-FORMAL-INTERVAL-COVER/0.1","scope":design["scope"],"design_sha256":DESIGN_PIN,
        "producer_commit":PRODUCER,"producer_tree":PRODUCER_TREE,"certificate_commit":CERTIFIER,"certificate_tree":CERTIFIER_TREE,
        "assertion_schema_sha256":SCHEMA,"certificate_schema_sha256":CERT_SCHEMA,"cases":rows,
        "actual_backend_replayed_by_export":False,"canonical_records":0,"canonical_promotion_authorized":False,
        "scientific_truth_established":False,"producer_authenticated":False,
        "limitations":["Established elementary formal inequality, not a new discovery.",
                       "Nonnegative Bernstein cover proves the entire closed interval; no finite-grid extrapolation.",
                       "Complete partition with an unresolved leaf is not a proof or counterexample."]})


def producer(path,commit,tree,cert=False):
    path=path.resolve()
    def git(*args):return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git("rev-parse","HEAD")==commit and git("rev-parse","HEAD^{tree}")==tree
            and not git("status","--porcelain"),"expected clean exact AXIOM backend")
    checked(path,"src/axiom/schemas/polynomial-nonnegativity-0.1.schema.json",SCHEMA)
    if cert:checked(path,"src/axiom/schemas/polynomial-nonnegativity-certificate-0.1.schema.json",CERT_SCHEMA)
    return path


def command(path,case,action):
    module="axiom.bernstein_interval" if action=="report" else "axiom.bernstein_certificate"
    args=[sys.executable,"-B","-m",module]+([] if action=="report" else [action])+[
        str(ROOT/(BASE+case["case"]+"-assertion.json")),"--input-sha256",case["assertion_sha256"],"--schema-sha256",SCHEMA]
    if action!="report":args+=["--certificate-schema-sha256",CERT_SCHEMA]
    if action!="verify":args+=["--expect-status",case["expected_status"]]
    return args,dict(os.environ,PYTHONPATH=str(path/"src"),PYTHONDONTWRITEBYTECODE="1")


def replay(production,certificate):
    prod=producer(production,PRODUCER,PRODUCER_TREE);cert=producer(certificate,CERTIFIER,CERTIFIER_TREE,True)
    design=read_json(checked(ROOT,BASE+"design.json",DESIGN_PIN));rows=[]
    for case in design["cases"]:
        name=case["case"];args,env=command(prod,case,"report")
        raw=subprocess.check_output(args,cwd=prod,env=env,timeout=60)
        require(raw==checked(ROOT,BASE+name+"/report.json",PINS[name]["report.json"]),"actual whole-interval report differs")
        args,env=command(cert,case,"create")
        result=subprocess.run(args,cwd=cert,env=env,capture_output=True,timeout=60)
        nonproof=case["expected_status"]=="INCONCLUSIVE";file="creation.json" if nonproof else "certificate.json"
        require(result.returncode==(1 if nonproof else 0)
                and result.stdout==checked(ROOT,BASE+name+"/"+file,PINS[name][file]),"actual certificate generation differs")
        if not nonproof:
            args,env=command(cert,case,"verify")
            output=subprocess.check_output(args+["--certificate",str(ROOT/(BASE+name+"/certificate.json")),
                "--certificate-sha256",PINS[name]["certificate.json"]],cwd=cert,env=env,timeout=60)
            require(output==checked(ROOT,BASE+name+"/verification.json",PINS[name]["verification.json"]),
                    "actual independent certificate verification differs")
        rows.append({"case":name,"actual_producer_reexecuted":True,"actual_creation_exit":result.returncode,
                     "actual_outcome":case["expected_status"],"independent_certificate_verified":not nonproof,
                     "certificate_issued":not nonproof})
    return rows


def verify(pin,production,certificate):
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent demonstration SHA-256")
    raw=checked(ROOT,REPORT,pin);require(raw==archive(),"demonstration differs from reviewed local archive")
    rows=replay(production,certificate);require(raw==archive(),"local interval archive changed")
    return {"format":"LIBRARY-FORMAL-INTERVAL-COVER-REPLAY/0.1","status":"ACTUAL_REPLAY_CONSISTENT",
        "demonstration_sha256":pin,"cases":rows,"canonical_promotion_authorized":False,
        "scientific_truth_established":False,"producer_authenticated":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("export")
    v=sub.add_parser("verify");v.add_argument("--demonstration-sha256",required=True)
    v.add_argument("--producer-source",required=True,type=Path);v.add_argument("--certificate-source",required=True,type=Path)
    args=parser.parse_args()
    try:
        raw=archive() if args.command=="export" else p.encode(verify(args.demonstration_sha256,args.producer_source,args.certificate_source))
        sys.stdout.buffer.write(raw)
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"Interval demonstration rejected: {exc}\n")

if __name__=="__main__":main()
