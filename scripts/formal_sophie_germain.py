#!/usr/bin/env python3
"""Known classical factorization demonstration, actual AXIOM #44 replay."""
import argparse
from fractions import Fraction
import os
from pathlib import Path
import re
import subprocess
import sys
import claim_research_packet as p
from inspect_evidence import ROOT,checked,read_json,require

BASE="experiments/formal-sophie-germain/"
REPORT=BASE+"demonstration.json"
DESIGN_PIN="4dbcd105f7343271cb12de803602857945e1da632902434eb7fd555795615c0b"
AXIOM_COMMIT="63375f704a2fd1aada98b216b22aa1dcd1fd1494"
AXIOM_TREE="2df226f1c8d9f2e48aea587867a57038a3c49bd3"
SCHEMA="90570c13b8f23206efb35671e95f3d021575b8513a6598793356777fa5a3beb2"
CERT_SCHEMA="a32cf479c230963f7e0ec8d3c9d5f280ba2aebe33538b7cbf49e4699bdffa4cb"
PINS={"identity":{"certificate.json":"65c516626e7f4e402ae4d15c296bff687211accce65728cec9eb847f3942602a",
                  "verification.json":"9ad7f706a6a1dee51e7d9156fb5d687bfee49dd494c1656de10244637e8a749e"},
      "false-control":{"certificate.json":"2bf4becf006b5a65be68816a1dfcc0ae32477ec4f607b1485991b693c419e602",
                       "verification.json":"cbff872b3e3e197e4bb3b0a177c3e77364ccb0b8f8ffab22fc954ba9e8d71032"},
      "resource-nonproof":{"creation.json":"987912cb8f1b9da0c3d4e3f23ff037b31348f77082e0b33eea320213e32c9aa5"}}


def terms(value):
    rows={}
    for term in value:
        powers=term["powers"];key=tuple(powers.get(x,0) for x in ("x","y"))
        require(set(powers)<={"x","y"} and key not in rows,"unknown/duplicate monomial")
        coeff=term["coefficient"];rows[key]=Fraction(coeff["num"],coeff["den"])
    return rows


def pair(value):return Fraction(value["num"],value["den"])


def archive():
    design=read_json(checked(ROOT,BASE+"design.json",DESIGN_PIN))
    require(design["axiom_commit"]==AXIOM_COMMIT and design["axiom_tree"]==AXIOM_TREE
            and design["assertion_schema_sha256"]==SCHEMA and design["certificate_schema_sha256"]==CERT_SCHEMA,
            "unexpected reviewed design")
    checked(ROOT,"registry/verification-records.json",p.CANONICAL_PIN)
    rows=[]
    for case in design["cases"]:
        name=case["case"]
        assertion=checked(ROOT,BASE+name+"-assertion.json",case["assertion_sha256"])
        files={file:checked(ROOT,BASE+name+"/"+file,pin) for file,pin in PINS[name].items()}
        row={"case":name,"assertion":{"path":BASE+name+"-assertion.json","sha256":case["assertion_sha256"],"size_bytes":len(assertion)},
             "archived_outcome":case["expected_status"],"artifacts":[{"path":BASE+name+"/"+f,"sha256":p.digest(raw),"size_bytes":len(raw)}
                                                                    for f,raw in files.items()]}
        if name=="resource-nonproof":
            result=read_json(files["creation.json"])
            require(result["status"]=="INCONCLUSIVE" and result["certificate_issued"] is False
                    and result["resource_limit"]==case["expected_limit"] and result["polynomial_identity_established"] is False
                    and not (ROOT/(BASE+name+"/certificate.json")).exists(),"resource case must not issue certificate")
            row.update(certificate_issued=False,resource_limit=result["resource_limit"],identity_established=False)
        else:
            cert=read_json(files["certificate.json"]);verdict=read_json(files["verification.json"])
            require(cert["assertion_sha256"]==case["assertion_sha256"] and cert["status"]==case["expected_status"]
                    and verdict["status"]=="CERTIFICATE_VALID" and verdict["verified_outcome"]==case["expected_status"]
                    and verdict["certificate_sha256"]==PINS[name]["certificate.json"]
                    and verdict["canonical_promotion_authorized"] is False and verdict["scientific_truth_established"] is False,
                    "unexpected certificate scope")
            # Independent pre-execution hand-derived complete monomial maps;
            # normalize omitted zero powers, not the producer computation.
            require(all(terms(cert[k])==terms(case[k]) for k in ("left_terms","right_terms","difference_terms")),
                    "certificate differs from independently derived polynomial coefficients")
            if name=="identity":
                require(cert["counterexample"] is None and verdict["polynomial_identity_established"] is True,
                        "unexpected identity certificate")
            else:
                w=cert["counterexample"];x,y=pair(w["assignment"]["x"]),pair(w["assignment"]["y"])
                lhs=x**4+4*y**4;rhs=(x*x-2*x*y+2*y*y)*(x*x+2*x*y+3*y*y)
                require(lhs==pair(w["left"]) and rhs==pair(w["right"]) and lhs!=rhs
                        and verdict["polynomial_identity_established"] is False,
                        "false control witness fails independent explicit formula")
            row.update(certificate_issued=True,identity_established=verdict["polynomial_identity_established"],
                       independent_verification=verdict["status"],independent_integer_operations=verdict["independent_integer_operations"],
                       counterexample=cert["counterexample"],coefficient_maps_match_frozen_design=True,
                       left_terms=case["left_terms"],right_terms=case["right_terms"],difference_terms=case["difference_terms"])
        rows.append(row)
    return p.encode({"format":"LIBRARY-FORMAL-ALGEBRA-DEMONSTRATION/0.1","topic":design["topic"],"ring":design["ring"],
        "identity":design["identity"],"direct_derivation":design["direct_derivation"],"design_sha256":DESIGN_PIN,
        "axiom_commit":AXIOM_COMMIT,"axiom_tree":AXIOM_TREE,"assertion_schema_sha256":SCHEMA,"certificate_schema_sha256":CERT_SCHEMA,
        "cases":rows,"actual_axiom_replayed_by_export":False,"classification":"established_elementary_algebra_demonstration",
        "canonical_records":0,"canonical_promotion_authorized":False,"scientific_truth_established":False,
        "producer_authenticated":False})


def producer(path):
    path=path.resolve()
    def git(*args):return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git("rev-parse","HEAD")==AXIOM_COMMIT and git("rev-parse","HEAD^{tree}")==AXIOM_TREE
            and not git("status","--porcelain"),"expected clean exact AXIOM #44 backend")
    checked(path,"src/axiom/schemas/polynomial-identity-0.1.schema.json",SCHEMA)
    checked(path,"src/axiom/schemas/polynomial-identity-certificate-0.1.schema.json",CERT_SCHEMA)
    return path


def command(path,case,action):
    base=[sys.executable,"-B","-m","axiom.identity_certificate",action,
          str(ROOT/(BASE+case["case"]+"-assertion.json")),"--input-sha256",case["assertion_sha256"],
          "--schema-sha256",SCHEMA,"--certificate-schema-sha256",CERT_SCHEMA]
    env=dict(os.environ,PYTHONPATH=str(path/"src"),PYTHONDONTWRITEBYTECODE="1")
    return base,env


def replay(axiom):
    path=producer(axiom)
    design=read_json(checked(ROOT,BASE+"design.json",DESIGN_PIN));rows=[]
    for case in design["cases"]:
        name=case["case"]
        base,env=command(path,case,"create")
        result=subprocess.run(base+["--expect-status",case["expected_status"]],cwd=path,env=env,capture_output=True,timeout=60)
        nonproof=name=="resource-nonproof"
        archived="creation.json" if nonproof else "certificate.json"
        require(result.returncode==(1 if nonproof else 0)
                and result.stdout==checked(ROOT,BASE+name+"/"+archived,PINS[name][archived]),"actual certificate generation differs")
        if not nonproof:
            base,env=command(path,case,"verify")
            output=subprocess.check_output(base+["--certificate",str(ROOT/(BASE+name+"/certificate.json")),
                "--certificate-sha256",PINS[name]["certificate.json"]],cwd=path,env=env,timeout=60)
            require(output==checked(ROOT,BASE+name+"/verification.json",PINS[name]["verification.json"]),
                    "actual independent certificate verification differs")
        rows.append({"case":name,"actual_creation_exit":result.returncode,"actual_outcome":case["expected_status"],
                     "independent_certificate_verified":not nonproof,"certificate_issued":not nonproof})
    return rows


def verify(pin,axiom):
    require(re.fullmatch(r"[a-f0-9]{64}",pin) is not None,"expected independent demonstration SHA-256")
    raw=checked(ROOT,REPORT,pin)
    require(raw==archive(),"demonstration differs from reviewed local archive")
    rows=replay(axiom)
    require(raw==archive(),"local demonstration changed during replay")
    return {"format":"LIBRARY-FORMAL-ALGEBRA-REPLAY/0.1","status":"ACTUAL_REPLAY_CONSISTENT",
        "demonstration_sha256":pin,"cases":rows,"canonical_promotion_authorized":False,
        "scientific_truth_established":False,"producer_authenticated":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("export")
    v=sub.add_parser("verify");v.add_argument("--demonstration-sha256",required=True);v.add_argument("--axiom-source",required=True,type=Path)
    args=parser.parse_args()
    try:
        raw=archive() if args.command=="export" else p.encode(verify(args.demonstration_sha256,args.axiom_source))
        sys.stdout.buffer.write(raw)
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"Formal demonstration rejected: {exc}\n")

if __name__=="__main__":main()
