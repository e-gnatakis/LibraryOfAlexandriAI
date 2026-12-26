"""Actual #46/#47 interval demo replay and independent certificate attacks."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_interval_cover as f
import claim_research_packet as p
from inspect_evidence import checked,read_json
PIN="2bfc24414eeb930ba67a30a0354058ab86adb86a4e5fc5a196e557e5ecfbb4ea"

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--producer-source",required=True,type=Path)
    parser.add_argument("--certificate-source",required=True,type=Path);args=parser.parse_args()
    prod=args.producer_source.resolve();cert=args.certificate_source.resolve()
    result=f.verify(PIN,prod,cert)
    assert [r["actual_outcome"] for r in result["cases"]]==["ACCEPTED","REJECTED","INCONCLUSIVE"]
    assert [r["independent_certificate_verified"] for r in result["cases"]]==[True,True,False]
    print("PASS actual entire interval proof, exact counterexample and known-true depth-limit nonproof")
    design=read_json(checked(ROOT,f.BASE+"design.json",f.DESIGN_PIN));cases={x["case"]:x for x in design["cases"]}
    def check(name,raw,path,expected):
        path.write_bytes(raw)
        base,env=f.command(cert,cases[name],"verify")
        result=subprocess.run(base+["--certificate",str(path),"--certificate-sha256",p.digest(raw)],cwd=cert,env=env,capture_output=True,timeout=60)
        assert result.returncode==expected,(result.stdout,result.stderr)
        if expected:assert not result.stdout
        return result.stdout
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/"repinned.json"
        def accepted():return json.loads((ROOT/f.BASE/"quarter-root-square/certificate.json").read_bytes())
        def rejected():return json.loads((ROOT/f.BASE/"false-negative/certificate.json").read_bytes())
        d=accepted();d["leaves"].pop(1)
        check("quarter-root-square",p.encode(d),target,2)
        print("PASS repinned gapped cover rejected")
        d=accepted();d["leaves"][0]["coefficients"][0]["num"]=2
        check("quarter-root-square",p.encode(d),target,2)
        print("PASS repinned altered leaf coefficient rejected")
        d=accepted();d["root_bernstein_coefficients"][0]["num"]=2
        check("quarter-root-square",p.encode(d),target,2)
        print("PASS repinned altered root coefficient rejected")
        d=rejected();d["counterexample"]["value"]["num"]=-2
        check("false-negative",p.encode(d),target,2)
        print("PASS repinned false witness value rejected")
        d=rejected();d["counterexample"]["assignment"]["x"]={"num":3,"den":16}
        d["counterexample"]["value"]={"num":-3,"den":16}
        alt=json.loads(check("false-negative",p.encode(d),target,0))
        assert alt["verified_outcome"]=="REJECTED"
        print("PASS alternative genuine negative witness x=3/16 => -3/16")
        check("non-dyadic-root",(ROOT/f.BASE/"non-dyadic-root/creation.json").read_bytes(),target,2)
        print("PASS depth-limit nonproof cannot be supplied as certificate")
if __name__=="__main__":main()
