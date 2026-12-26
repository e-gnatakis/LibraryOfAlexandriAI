"""Actual symbolic certificate and independent verifier, with repinned negative controls."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_sophie_germain as f
import claim_research_packet as p
from inspect_evidence import checked,read_json
PIN="f9f09ecec43634c6f03e0a7550100996e5f96837cf6ffcba6e5f25975260a5d7"

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--axiom-source",required=True,type=Path);args=parser.parse_args()
    a=args.axiom_source.resolve()
    result=f.verify(PIN,a)
    assert result["status"]=="ACTUAL_REPLAY_CONSISTENT"
    assert [r["actual_outcome"] for r in result["cases"]]==["ACCEPTED","REJECTED","INCONCLUSIVE"]
    assert [r["independent_certificate_verified"] for r in result["cases"]]==[True,True,False]
    assert [r["actual_creation_exit"] for r in result["cases"]]==[0,0,1]
    print("PASS actual identity certificate, false certificate and resource nonproof")
    design=read_json(checked(ROOT,f.BASE+"design.json",f.DESIGN_PIN))
    cases={row["case"]:row for row in design["cases"]}
    def check(name,raw,path,expected):
        path.write_bytes(raw)
        base,env=f.command(a,cases[name],"verify")
        result=subprocess.run(base+["--certificate",str(path),"--certificate-sha256",p.digest(raw)],
                              cwd=a,env=env,capture_output=True,timeout=60)
        assert result.returncode==expected,(result.stdout,result.stderr)
        if expected:assert not result.stdout
        return result.stdout
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/"repinned.json"
        cert=json.loads((ROOT/f.BASE/"identity/certificate.json").read_bytes())
        cert["left_terms"][0]["coefficient"]["num"]=5
        check("identity",p.encode(cert),target,2)
        print("PASS repinned forged coefficient rejected by independent integer verifier")
        cert=json.loads((ROOT/f.BASE/"false-control/certificate.json").read_bytes())
        cert["counterexample"]["right"]["num"]=7
        check("false-control",p.encode(cert),target,2)
        print("PASS repinned forged witness rejected by independent exact evaluator")
        cert=json.loads((ROOT/f.BASE/"false-control/certificate.json").read_bytes())
        cert["counterexample"]["assignment"]={"x":{"num":1,"den":1},"y":{"num":1,"den":1}}
        cert["counterexample"]["left"]={"num":5,"den":1}
        cert["counterexample"]["right"]={"num":6,"den":1}
        legitimate=json.loads(check("false-control",p.encode(cert),target,0))
        assert legitimate["verified_outcome"]=="REJECTED"
        print("PASS independently evaluated alternative real witness rejected equality")
        raw=(ROOT/f.BASE/"resource-nonproof/creation.json").read_bytes()
        check("resource-nonproof",raw,target,2)
        print("PASS resource nonproof cannot be supplied as a certificate")

if __name__=="__main__":main()
