#!/usr/bin/env python3
"""Replay and inspect the fixed bivariate exact product-square demonstration."""
import argparse, os, re, subprocess, sys
from pathlib import Path
from fractions import Fraction as F
import claim_research_packet as p
from inspect_evidence import ROOT,checked,read_json,require
from formal_box_oracle import ROOT_BOX,coeff,matrixwire,expected
BASE="experiments/formal-box-cover/"
REPORT=BASE+"demonstration.json"
DESIGN_PIN="9da8ad4dee558a13fa8a9eeb5472ed071736c245b039eb72d53e1dcd7023fa2c"
PRODUCER="3318a6cb322136971e997c5514ec558b52e01c23"
TREE="ea5443cdbbfb8b058bd25f3d16b4cc55164e3258"
SCHEMA="fe1e5286267f7c3ddc34248f8d6a2030f56f8f5dcf821dbd256eda3ecef7735f"
PINS={"product-square":"a16140567015e6f9e8aa0f5e12526ab868eee3b52cbf199a5900d90f86ff35a6",
      "false-negative":"6e5179611ea0962998b398ca4e4997c864f75116a3ae59828096cfa79936c98e",
      "non-dyadic-root":"06a8d279a5bcb20b163fc6fb5d55fb2727c359acb3b6864a395d80738cbe8403"}
def rat(v):return F(v["num"],v["den"])
def design():
    d=read_json(checked(ROOT,BASE+"design.json",DESIGN_PIN))
    require(d["producer_commit"]==PRODUCER and d["producer_tree"]==TREE and d["schema_sha256"]==SCHEMA,"wrong frozen design")
    return d

def archive():
    checked(ROOT,"registry/verification-records.json",p.CANONICAL_PIN)
    rows=[]
    for case in design()["cases"]:
        name=case["case"];status=case["expected_status"];k=case["k"];negative=status=="REJECTED"
        assertion=checked(ROOT,BASE+name+"-assertion.json",case["assertion_sha256"])
        data=checked(ROOT,BASE+name+"-report.json",PINS[name]);report=read_json(data)
        require(report["assertion_sha256"]==case["assertion_sha256"] and report["schema_sha256"]==SCHEMA and report["status"]==status
            and report["root_tensor_coefficients"]==case["root_tensor_coefficients"]==matrixwire(coeff(k,ROOT_BOX,F(1,4) if negative else F(0)))
            and report["nonnegativity_established"]==(status=="ACCEPTED") and not report["canonical_promotion_authorized"]
            and not report["scientific_truth_established"] and not report["producer_authenticated"],"unexpected exact box outcome")
        if negative:
            w=report["counterexample"];x,y=(rat(w["assignment"][v]) for v in ("x","y"));value=(k*x-1)**2*(2*y+1)**2-F(1,4)
            require(w==case["expected_witness"] and 0<=x<=1 and -1<=y<=1 and value==rat(w["value"])<0
                and report["leaves"] is None and not report["coverage_complete"],"wrong actual exact refutation")
            certified=unresolved=0
        else:
            require(report["leaves"]==case["expected_leaves"]==expected(k) and report["coverage_complete"]
                and report["counterexample"] is None,"direct affine tensor partition differs")
            certified=sum(l["status"]=="BERNSTEIN_NONNEGATIVE" for l in report["leaves"])
            unresolved=len(report["leaves"])-certified
            require((unresolved==0)==(status=="ACCEPTED"),"unresolved leaf cannot prove")
        require(report["resource_limit"]==("subdivision_depth_limit" if status=="INCONCLUSIVE" else None),"unexpected limit")
        rows.append({"case":name,"status":status,"certified_leaves":certified,"unresolved_leaves":unresolved,
            "coverage_complete":report["coverage_complete"],"nonnegativity_established":report["nonnegativity_established"],
            "arithmetic_operations":report["arithmetic_operations"],"counterexample":report["counterexample"],
            "assertion":{"path":BASE+name+"-assertion.json","sha256":case["assertion_sha256"],"size_bytes":len(assertion)},
            "report":{"path":BASE+name+"-report.json","sha256":PINS[name],"size_bytes":len(data)}})
    return p.encode({"format":"LIBRARY-FORMAL-BOX-COVER/0.1","scope":design()["scope"],"design_sha256":DESIGN_PIN,
      "producer_commit":PRODUCER,"producer_tree":TREE,"schema_sha256":SCHEMA,"cases":rows,
      "actual_backend_replayed_by_export":False,"independent_portable_certificate_issued":False,"canonical_records":0,
      "canonical_promotion_authorized":False,"scientific_truth_established":False,"producer_authenticated":False,
      "limitations":["Established formal inequality demonstration, not new discovery.","Full nonnegative tensor cover proves the entire closed rectangle.","An unresolved leaf is neither proof nor refutation.","Independent direct endpoint formula comparison is not a portable certificate."]})
def producer(path):
    path=path.resolve()
    def git(*args):return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git("rev-parse","HEAD")==PRODUCER and git("rev-parse","HEAD^{tree}")==TREE and not git("status","--porcelain"),"expected clean exact AXIOM backend")
    checked(path,"src/axiom/schemas/bivariate-nonnegativity-0.1.schema.json",SCHEMA)
    return path
def command(path,case):
    return [sys.executable,"-B","-m","axiom.bernstein_box",str(ROOT/(BASE+case["case"]+"-assertion.json")),
      "--input-sha256",case["assertion_sha256"],"--schema-sha256",SCHEMA,"--expect-status",case["expected_status"]],dict(os.environ,PYTHONPATH=str(path/"src"),PYTHONDONTWRITEBYTECODE="1")
def replay(path):
    path=producer(path);rows=[]
    for case in design()["cases"]:
        name=case["case"];args,env=command(path,case)
        raw=subprocess.check_output(args,cwd=path,env=env,timeout=60)
        require(raw==checked(ROOT,BASE+name+"-report.json",PINS[name]),"actual bivariate report differs")
        rows.append({"case":name,"actual_producer_reexecuted":True,"status":read_json(raw)["status"]})
    return rows
def verify(pin,path):
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent demonstration digest")
    raw=checked(ROOT,REPORT,pin);require(raw==archive(),"demonstration differs from reviewed local archive")
    rows=replay(path);require(raw==archive(),"local archive changed")
    return {"format":"LIBRARY-FORMAL-BOX-COVER-REPLAY/0.1","status":"ACTUAL_REPLAY_CONSISTENT","demonstration_sha256":pin,
      "cases":rows,"canonical_promotion_authorized":False,"scientific_truth_established":False,"producer_authenticated":False}
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("export");v=sub.add_parser("verify");v.add_argument("--demonstration-sha256",required=True);v.add_argument("--axiom-source",required=True,type=Path)
    args=parser.parse_args()
    try:sys.stdout.buffer.write(archive() if args.command=="export" else p.encode(verify(args.demonstration_sha256,args.axiom_source)))
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:parser.exit(2,f"Box demonstration rejected: {exc}\n")
if __name__=="__main__":main()
