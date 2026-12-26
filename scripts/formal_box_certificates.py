#!/usr/bin/env python3
"""Archive and replay the fixed exact bivariate independent certificates."""
import argparse, os, re, subprocess, sys
from pathlib import Path
import claim_research_packet as p
import formal_box_cover as formal
from inspect_evidence import ROOT,checked,read_json,require
BASE="experiments/formal-box-cover-certificates/"
REPORT=BASE+"association.json"
DEMO_PIN="ed5ec09f04245f69e624757b291cdcaf77be9fc0fd8f711596f26c64a9a93e4f"
CERTIFIER="f75fc2f1754dacf6502a4b3e24033d2991bdcf76"
TREE="26b726ae8a3a5fc51eef1173b2f0b0cfee501202"
CERT_SCHEMA="d7c59997ca50f0fb5883e4fcc2f1a9052a780f1f9c21f663fd2545cbde0f3fd2"
PINS={"product-square":{"certificate.json":"679d08f3422221ca5a6a7e1658d09e547c60f63a91905a0ab2a97ef6df62ce2b","verification.json":"09ff45c99636e92bf4227a1a08b5de982246f0bf209fd4f465caea83bac44e28"},
      "false-negative":{"certificate.json":"2bcde08776584d18db36cd0ee1aff9b2113af6265c033e085d78d3809fd63b0e","verification.json":"02c6bfcd682725983451c8dc9e27754fd8fccec776f2f74f11bee7b6f1b1b7da"},
      "non-dyadic-root":{"creation.json":"fd334e6990d7e91ff623d3963169f0aae756aa90091dd884ee4c58dbc4238b09"}}

def archive():
    original=checked(ROOT,formal.REPORT,DEMO_PIN)
    require(original==formal.archive(),"original exact box demonstration differs")
    rows=[]
    for case in formal.design()["cases"]:
        name=case["case"];status=case["expected_status"];nonproof=status=="INCONCLUSIVE"
        report=read_json(checked(ROOT,formal.BASE+name+"-report.json",formal.PINS[name]))
        files={file:checked(ROOT,BASE+name+"/"+file,pin) for file,pin in PINS[name].items()}
        row={"case":name,"original_assertion_sha256":case["assertion_sha256"],"original_report_sha256":formal.PINS[name],
             "status":status,"certificate_issued":not nonproof,"independent_verification":None,
             "artifacts":[{"path":BASE+name+"/"+file,"sha256":PINS[name][file],"size_bytes":len(raw)} for file,raw in files.items()]}
        if nonproof:
            creation=read_json(files["creation.json"])
            require(creation["status"]=="INCONCLUSIVE" and creation["certificate_issued"] is False
                  and creation["resource_limit"]==report["resource_limit"]=="subdivision_depth_limit"
                  and creation["assertion_sha256"]==case["assertion_sha256"]
                  and creation["nonnegativity_established"] is False and creation["canonical_promotion_authorized"] is False
                  and not (ROOT/(BASE+name+"/certificate.json")).exists(),"known-true nonproof cannot issue certificate")
        else:
            cert=read_json(files["certificate.json"]);verified=read_json(files["verification.json"])
            require(cert["assertion_sha256"]==case["assertion_sha256"] and cert["assertion_schema_sha256"]==formal.SCHEMA
                   and cert["certificate_schema_sha256"]==CERT_SCHEMA and cert["claim_id"]=="library-box-"+name
                   and cert["status"]==status and all(cert[k]==report[k] for k in ("box","variables","root_tensor_coefficients","counterexample")),
                    "certificate does not bind original exact box evidence")
            if status=="ACCEPTED":
                require(cert["leaves"]==[{k:v for k,v in leaf.items() if k!="status"} for leaf in report["leaves"]],"certificate tensor cover differs from original")
            else:require(cert["leaves"] is None,"refutation cannot contain proof cover")
            require(verified["assertion_sha256"]==case["assertion_sha256"] and verified["assertion_schema_sha256"]==formal.SCHEMA
                and verified["certificate_schema_sha256"]==CERT_SCHEMA and verified["certificate_sha256"]==PINS[name]["certificate.json"]
                and verified["status"]=="CERTIFICATE_VALID" and verified["verified_outcome"]==status
                and verified["nonnegativity_established"]==(status=="ACCEPTED") and verified["scientific_truth_established"] is False
                and verified["canonical_promotion_authorized"] is False and verified["producer_authenticated"] is False,"unexpected verified certificate scope")
            row.update(independent_verification="CERTIFICATE_VALID",independent_integer_operations=verified["independent_integer_operations"],
                       nonnegativity_established=verified["nonnegativity_established"])
        rows.append(row)
    return p.encode({"format":"LIBRARY-FORMAL-BOX-CERTIFICATES/0.1","scope":formal.design()["scope"],
      "original_demonstration_sha256":DEMO_PIN,"original_design_sha256":formal.DESIGN_PIN,
      "certificate_commit":CERTIFIER,"certificate_tree":TREE,"assertion_schema_sha256":formal.SCHEMA,
      "certificate_schema_sha256":CERT_SCHEMA,"cases":rows,"actual_certificate_recomputed_by_export":False,
      "portable_cvr_issued":False,"canonical_records":0,"canonical_promotion_authorized":False,
      "scientific_truth_established":False,"producer_authenticated":False,
      "limitations":["Established formal inequality demonstration, not new discovery.",
        "REJECTED refutes the deliberately shifted inequality, not the original.",
        "Known-true INCONCLUSIVE is neither proof nor refutation and has no certificate."]})
def producer(path):
    path=path.resolve()
    def git(*args):return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git("rev-parse","HEAD")==CERTIFIER and git("rev-parse","HEAD^{tree}")==TREE and not git("status","--porcelain"),"expected clean exact AXIOM certificate backend")
    checked(path,"src/axiom/schemas/bivariate-nonnegativity-0.1.schema.json",formal.SCHEMA)
    checked(path,"src/axiom/schemas/bivariate-nonnegativity-certificate-0.1.schema.json",CERT_SCHEMA)
    return path
def command(path,case,action):
    args=[sys.executable,"-B","-m","axiom.box_certificate",action,str(ROOT/(formal.BASE+case["case"]+"-assertion.json")),
          "--input-sha256",case["assertion_sha256"],"--schema-sha256",formal.SCHEMA,"--certificate-schema-sha256",CERT_SCHEMA]
    if action=="create":args+=["--expect-status",case["expected_status"]]
    return args,dict(os.environ,PYTHONPATH=str(path/"src"),PYTHONDONTWRITEBYTECODE="1")
def replay(path):
    path=producer(path);rows=[]
    for case in formal.design()["cases"]:
        name=case["case"];nonproof=case["expected_status"]=="INCONCLUSIVE"
        args,env=command(path,case,"create");result=subprocess.run(args,cwd=path,env=env,capture_output=True,timeout=60)
        file="creation.json" if nonproof else "certificate.json"
        require(result.returncode==(1 if nonproof else 0) and result.stdout==checked(ROOT,BASE+name+"/"+file,PINS[name][file]),"actual certificate generation differs")
        if not nonproof:
            args,env=command(path,case,"verify")
            raw=subprocess.check_output(args+["--certificate",str(ROOT/(BASE+name+"/certificate.json")),"--certificate-sha256",PINS[name]["certificate.json"]],cwd=path,env=env,timeout=60)
            require(raw==checked(ROOT,BASE+name+"/verification.json",PINS[name]["verification.json"]),"actual independent certificate verification differs")
        rows.append({"case":name,"status":case["expected_status"],"actual_creation_exit":result.returncode,"independent_certificate_verified":not nonproof})
    return rows
def verify(pin,path):
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent association digest")
    raw=checked(ROOT,REPORT,pin);require(raw==archive(),"association differs from reviewed local archive")
    rows=replay(path);require(raw==archive(),"local archive changed")
    return {"format":"LIBRARY-FORMAL-BOX-CERTIFICATES-REPLAY/0.1","status":"ACTUAL_REPLAY_CONSISTENT","association_sha256":pin,"cases":rows,
      "canonical_promotion_authorized":False,"scientific_truth_established":False,"producer_authenticated":False}
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("export");v=sub.add_parser("verify");v.add_argument("--association-sha256",required=True);v.add_argument("--axiom-source",required=True,type=Path)
    args=parser.parse_args()
    try:sys.stdout.buffer.write(archive() if args.command=="export" else p.encode(verify(args.association_sha256,args.axiom_source)))
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:parser.exit(2,f"Box certificate association rejected: {exc}\n")
if __name__=="__main__":main()
