#!/usr/bin/env python3
"""Actual portable noncanonical CVRs for the classical algebra demonstration."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import claim_research_packet as p
import formal_sophie_germain as formal
from inspect_evidence import ROOT,checked,read_json,read_local,require
from validate_registry import check_canonical_admission,verification_record_errors

BASE="experiments/formal-sophie-germain-cvr/"
REPORT=BASE+"association.json"
DEMO_PIN="f9f09ecec43634c6f03e0a7550100996e5f96837cf6ffcba6e5f25975260a5d7"
AXIOM_COMMIT="c4c32a6b171cc405500964e53735e5f5953860ba"
AXIOM_TREE="bd537e40fdc0610a38a68e2da23711246058ca2e"
CVR_SCHEMA="a7460f4a781caa37b77a34f0395c0dc0be32fb5b198b7e60ac272d163f352e4b"
LIB_SCHEMA="2f85bb8e9fa5c19d5e32d321fdbfcf9490c0d943179a864d7da857a5d0dba705"
PINS={
    "identity":{"record.json":"214894523d7caef474b659417c56ef6c0e09f245620a46c137120859f314204d",
                "recheck.json":"ce2f1d3555755172a7c13da8f90cf986c5555c24d55fa9d8bcf0e5f693769c8a"},
    "false-control":{"record.json":"80a4493e83602c90081f3525255bd69e7ba9ad2fdedfca8d2f8ca08f7de6e99f",
                     "recheck.json":"c584c113423338991786c03a1f5d8c9bff0cd64b910e241f9dee974c5220679e"}
}


def cases():
    design=read_json(checked(ROOT,formal.BASE+"design.json",formal.DESIGN_PIN))
    return {row["case"]:row for row in design["cases"]}


def pins(name):
    case=cases()[name]
    return {"assertion.json":case["assertion_sha256"],"certificate.json":formal.PINS[name]["certificate.json"],
            "report.json":formal.PINS[name]["verification.json"],"record.json":PINS[name]["record.json"]}


def association():
    old=checked(ROOT,formal.REPORT,DEMO_PIN)
    require(old==formal.archive(),"original formal demonstration differs")
    checked(ROOT,"registry/verification-records.json",p.CANONICAL_PIN)
    schema=read_json(checked(ROOT,"registry/verification-record.schema.json",LIB_SCHEMA))
    entities=read_json(read_local(ROOT,"registry/entities.json"))["entities"]
    rows=[]
    for name in PINS:
        expected=pins(name)
        files={file:checked(ROOT,BASE+name+"/"+file,pin) for file,pin in expected.items()}
        for file,original in (("assertion.json",name+"-assertion.json"),("certificate.json",name+"/certificate.json"),
                              ("report.json",name+"/verification.json")):
            require(files[file]==checked(ROOT,formal.BASE+original,expected[file]),"portable export differs from original formal archive")
        record=read_json(files["record.json"])
        recheck_raw=checked(ROOT,BASE+name+"-recheck.json",PINS[name]["recheck.json"])
        recheck=read_json(recheck_raw)
        status=cases()[name]["expected_status"]
        claim_id="library-sophie-germain-"+name
        require(record["claim"]["reference"]=={"kind":"axiom_claim","value":claim_id}
                and record["claim"]["statement_digest"]==expected["assertion.json"]
                and record["verification"]["method"]=="formal_proof"
                and record["verification"]["status"]==status
                and record["provenance"]["source_commit"]==AXIOM_COMMIT
                and record["verification"]["report"]["sha256"]==expected["report.json"]
                and recheck["record_id"]==record["record_id"] and recheck["recorded_status"]==status
                and recheck["consistent"] is True and recheck["independent_certificate_recomputed"] is True
                and recheck["polynomial_identity_established"]==(status=="ACCEPTED")
                and recheck["producer_authenticated"] is False
                and recheck["canonical_promotion_authorized"] is False,"unexpected formal CVR identity or scope")
        require(all(recheck[key+"_sha256"]==expected[key+".json"] for key in ("assertion","certificate","report","record")),
                "portable report artifact pins differ")
        doc={"schema_version":"0.1","last_updated":"2026-12-26","verification_records":[record]}
        require(not verification_record_errors(doc,schema,entities),"portable Library CVR schema rejected")
        require(bool(verification_record_errors(doc,schema,entities,require_library_claim=True)),"unexpected canonical claim mapping")
        try:check_canonical_admission(record,{})
        except ValueError:pass
        else:raise ValueError("unexpected canonical formal backend admission")
        rows.append({"case":name,"axiom_local_claim_id":claim_id,"recorded_status":status,"record_id":record["record_id"],
            "classification":"established_formal_algebra_demonstration" if status=="ACCEPTED" else "deliberately_false_control",
            "polynomial_identity_established":status=="ACCEPTED","portable_library_schema_valid":True,
            "canonical_binding_denied":True,"canonical_backend_admission_denied":True,
            "artifacts":[{"path":BASE+name+"/"+file,"sha256":pin,"size_bytes":len(files[file])} for file,pin in expected.items()],
            "archived_recheck":{"path":BASE+name+"-recheck.json","sha256":PINS[name]["recheck.json"]}})
    require(not (ROOT/(BASE+"resource-nonproof")).exists(),"nonproof must not have portable CVR")
    return p.encode({"format":"LIBRARY-FORMAL-ALGEBRA-CVR-ASSOCIATION/0.1","formal_scope":"Q[x,y] classical Sophie Germain identity and synthetic refutation",
        "original_demonstration_sha256":DEMO_PIN,"original_design_sha256":formal.DESIGN_PIN,
        "axiom_record_commit":AXIOM_COMMIT,"axiom_record_tree":AXIOM_TREE,
        "axiom_cvr_schema_sha256":CVR_SCHEMA,"library_cvr_schema_sha256":LIB_SCHEMA,
        "rows":rows,"resource_nonproof":{"status":"INCONCLUSIVE","certificate_issued":False,"cvr_issued":False},
        "actual_cvr_recomputed_by_export":False,"canonical_records":0,"canonical_promotion_authorized":False,
        "scientific_truth_established":False,"producer_authenticated":False,
        "limitations":["Established formal algebra demonstration, not a novel scientific discovery.",
            "REJECTED is a counterexample to the altered equality, not a proof of it.",
            "Declared timestamps and producer revision are not historical authentication."]})


def producer(path):
    path=path.resolve()
    def git(*args):return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git("rev-parse","HEAD")==AXIOM_COMMIT and git("rev-parse","HEAD^{tree}")==AXIOM_TREE
            and not git("status","--porcelain"),"expected clean exact AXIOM #45 backend")
    for name,pin in {"polynomial-identity-0.1.schema.json":formal.SCHEMA,
                "polynomial-identity-certificate-0.1.schema.json":formal.CERT_SCHEMA,"verification-record-0.1.schema.json":CVR_SCHEMA}.items():
        checked(path,"src/axiom/schemas/"+name,pin)
    return path


def command(path,name):
    expected=pins(name)
    local=ROOT/(BASE+name)
    args=[sys.executable,"-B","-m","axiom.identity_record","recheck",str(local/"assertion.json"),
          "--input-sha256",expected["assertion.json"],"--schema-sha256",formal.SCHEMA,
          "--certificate",str(local/"certificate.json"),"--certificate-sha256",expected["certificate.json"],
          "--certificate-schema-sha256",formal.CERT_SCHEMA,"--cvr-schema-sha256",CVR_SCHEMA,
          "--claim-id","library-sophie-germain-"+name,"--source-commit",AXIOM_COMMIT,"--expect-status",cases()[name]["expected_status"],
          "--record",str(local/"record.json"),"--record-sha256",expected["record.json"],
          "--report",str(local/"report.json"),"--report-sha256",expected["report.json"]]
    return args,dict(os.environ,PYTHONPATH=str(path/"src"),PYTHONDONTWRITEBYTECODE="1")


def replay(axiom):
    path=producer(axiom);results=[]
    for name in PINS:
        args,env=command(path,name)
        raw=subprocess.check_output(args,cwd=path,env=env,timeout=60)
        require(raw==checked(ROOT,BASE+name+"-recheck.json",PINS[name]["recheck.json"]),"actual independent CVR recheck differs")
        result=read_json(raw)
        results.append({"case":name,"actual_cvr_rechecked":True,"recorded_status":result["recorded_status"],
                        "record_id":result["record_id"],"polynomial_identity_established":result["polynomial_identity_established"]})
    return results


def verify(pin,axiom):
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent association digest")
    raw=checked(ROOT,REPORT,pin)
    require(raw==association(),"association differs from reviewed local archive")
    rows=replay(axiom)
    require(raw==association(),"local formal association changed during replay")
    return {"format":"LIBRARY-FORMAL-ALGEBRA-CVR-RECHECK/0.1","status":"ACTUAL_RECHECK_CONSISTENT","association_sha256":pin,
            "rows":rows,"canonical_promotion_authorized":False,"scientific_truth_established":False,
            "producer_authenticated":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("export")
    v=sub.add_parser("verify");v.add_argument("--association-sha256",required=True);v.add_argument("--axiom-source",required=True,type=Path)
    args=parser.parse_args()
    try:
        raw=association() if args.command=="export" else p.encode(verify(args.association_sha256,args.axiom_source))
        sys.stdout.buffer.write(raw)
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"Formal CVR association rejected: {exc}\n")

if __name__=="__main__":main()
