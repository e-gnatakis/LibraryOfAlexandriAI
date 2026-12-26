#!/usr/bin/env python3
"""Actual portable noncanonical CVRs for the closed-box inequality demonstration."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import claim_research_packet as p
import formal_box_cover as formal
import formal_box_certificates as certificates
from inspect_evidence import ROOT,checked,read_json,read_local,require
from validate_registry import check_canonical_admission,verification_record_errors

BASE="experiments/formal-box-cover-cvr/"
REPORT=BASE+"association.json"
CERT_ASSOCIATION_PIN="aa3fc62b3e6a0fc07b0d191c99ae807d89ef243a82aeeb4c0c51b4eb9445aa8a"
DEMO_PIN="ed5ec09f04245f69e624757b291cdcaf77be9fc0fd8f711596f26c64a9a93e4f"
AXIOM_COMMIT="7b3d9dcdbccfd78732ff55f01a7a2122a0eec242"
AXIOM_TREE="2b2b29c1a432186bb0d18dbcbb9d23f943c0b9fd"
CVR_SCHEMA="a7460f4a781caa37b77a34f0395c0dc0be32fb5b198b7e60ac272d163f352e4b"
LIB_SCHEMA="2f85bb8e9fa5c19d5e32d321fdbfcf9490c0d943179a864d7da857a5d0dba705"
PINS={
    "product-square":{"record.json":"c7fbab6801303de46c2796951ed2138a1440cb8ae930d7b822de61a6ee8a28be",
                "recheck.json":"960435738c01087c4e32c27d8755d44c15f4992e9c15577123c971aefa247152"},
    "false-negative":{"record.json":"4e0f42afd448dd3f22141adaf0ba13747ff4aa22079cfdd1244cbb85a5fa61d2",
                     "recheck.json":"fcad4867183f67d7621635e419f64eda026503c39c1345eb21c5cbd620645dd0"}
}


def cases():
    design=read_json(checked(ROOT,formal.BASE+"design.json",formal.DESIGN_PIN))
    return {row["case"]:row for row in design["cases"]}


def pins(name):
    case=cases()[name]
    return {"assertion.json":case["assertion_sha256"],"certificate.json":certificates.PINS[name]["certificate.json"],
            "report.json":certificates.PINS[name]["verification.json"],"record.json":PINS[name]["record.json"]}


def association():
    old=checked(ROOT,formal.REPORT,DEMO_PIN)
    require(old==formal.archive(),"original formal demonstration differs")
    require(checked(ROOT,certificates.REPORT,CERT_ASSOCIATION_PIN)==certificates.archive(),"original certificate association differs")
    checked(ROOT,"registry/verification-records.json",p.CANONICAL_PIN)
    schema=read_json(checked(ROOT,"registry/verification-record.schema.json",LIB_SCHEMA))
    entities=read_json(read_local(ROOT,"registry/entities.json"))["entities"]
    rows=[]
    for name in PINS:
        expected=pins(name)
        files={file:checked(ROOT,BASE+name+"/"+file,pin) for file,pin in expected.items()}
        for file,original in (("assertion.json",formal.BASE+name+"-assertion.json"),("certificate.json",certificates.BASE+name+"/certificate.json"),
                              ("report.json",certificates.BASE+name+"/verification.json")):
            require(files[file]==checked(ROOT,original,expected[file]),"portable export differs from original formal archive")
        record=read_json(files["record.json"])
        recheck_raw=checked(ROOT,BASE+name+"-recheck.json",PINS[name]["recheck.json"])
        recheck=read_json(recheck_raw)
        status=cases()[name]["expected_status"]
        claim_id="library-box-"+name
        require(record["claim"]["reference"]=={"kind":"axiom_claim","value":claim_id}
                and record["claim"]["statement_digest"]==expected["assertion.json"]
                and record["verification"]["method"]=="formal_proof"
                and record["verification"]["status"]==status
                and record["provenance"]["source_commit"]==AXIOM_COMMIT
                and record["verification"]["report"]["sha256"]==expected["report.json"]
                and recheck["record_id"]==record["record_id"] and recheck["recorded_status"]==status
                and recheck["consistent"] is True and recheck["independent_certificate_recomputed"] is True
                and recheck["nonnegativity_established"]==(status=="ACCEPTED")
                and recheck["scientific_truth_established"] is False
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
            "classification":"established_formal_box_demonstration" if status=="ACCEPTED" else "deliberately_false_control",
            "nonnegativity_established":status=="ACCEPTED","portable_library_schema_valid":True,
            "canonical_binding_denied":True,"canonical_backend_admission_denied":True,
            "artifacts":[{"path":BASE+name+"/"+file,"sha256":pin,"size_bytes":len(files[file])} for file,pin in expected.items()],
            "archived_recheck":{"path":BASE+name+"-recheck.json","sha256":PINS[name]["recheck.json"]}})
    require(not (ROOT/(BASE+"non-dyadic-root")).exists(),"nonproof must not have portable CVR")
    return p.encode({"format":"LIBRARY-FORMAL-BOX-CVR-ASSOCIATION/0.1","formal_scope":"Exact rational bivariate polynomial nonnegativity over closed [0,1] × [-1,1] and synthetic refutation",
        "original_demonstration_sha256":DEMO_PIN,"original_design_sha256":formal.DESIGN_PIN,"original_certificate_association_sha256":CERT_ASSOCIATION_PIN,
        "axiom_record_commit":AXIOM_COMMIT,"axiom_record_tree":AXIOM_TREE,
        "axiom_cvr_schema_sha256":CVR_SCHEMA,"library_cvr_schema_sha256":LIB_SCHEMA,
        "rows":rows,"resource_nonproof":{"status":"INCONCLUSIVE","certificate_issued":False,"cvr_issued":False},
        "actual_cvr_recomputed_by_export":False,"canonical_records":0,"canonical_promotion_authorized":False,
        "scientific_truth_established":False,"producer_authenticated":False,
        "limitations":["Established formal inequality demonstration, not a novel scientific discovery.",
            "REJECTED is a counterexample to the shifted inequality, not a proof of it.",
            "Declared timestamps and producer revision are not historical authentication."]})


def producer(path):
    path=path.resolve()
    def git(*args):return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git("rev-parse","HEAD")==AXIOM_COMMIT and git("rev-parse","HEAD^{tree}")==AXIOM_TREE
            and not git("status","--porcelain"),"expected clean exact AXIOM #51 backend")
    for name,pin in {"bivariate-nonnegativity-0.1.schema.json":formal.SCHEMA,
                "bivariate-nonnegativity-certificate-0.1.schema.json":certificates.CERT_SCHEMA,"verification-record-0.1.schema.json":CVR_SCHEMA}.items():
        checked(path,"src/axiom/schemas/"+name,pin)
    return path


def command(path,name):
    expected=pins(name)
    local=ROOT/(BASE+name)
    args=[sys.executable,"-B","-m","axiom.box_record","recheck",str(local/"assertion.json"),
          "--input-sha256",expected["assertion.json"],"--schema-sha256",formal.SCHEMA,
          "--certificate",str(local/"certificate.json"),"--certificate-sha256",expected["certificate.json"],
          "--certificate-schema-sha256",certificates.CERT_SCHEMA,"--cvr-schema-sha256",CVR_SCHEMA,
          "--claim-id","library-box-"+name,"--source-commit",AXIOM_COMMIT,"--expect-status",cases()[name]["expected_status"],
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
                        "record_id":result["record_id"],"nonnegativity_established":result["nonnegativity_established"]})
    return results


def verify(pin,axiom):
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent association digest")
    raw=checked(ROOT,REPORT,pin)
    require(raw==association(),"association differs from reviewed local archive")
    rows=replay(axiom)
    require(raw==association(),"local formal association changed during replay")
    return {"format":"LIBRARY-FORMAL-BOX-CVR-RECHECK/0.1","status":"ACTUAL_RECHECK_CONSISTENT","association_sha256":pin,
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
