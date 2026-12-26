"""Actual independent two-variable exact certificate replay and repinned negatives."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_box_certificates as f
import claim_research_packet as p
PIN="aa3fc62b3e6a0fc07b0d191c99ae807d89ef243a82aeeb4c0c51b4eb9445aa8a"
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--axiom-source",required=True,type=Path);args=parser.parse_args()
    a=args.axiom_source.resolve()
    result=f.verify(PIN,a);assert [r["status"] for r in result["cases"]]==["ACCEPTED","REJECTED","INCONCLUSIVE"]
    assert [r["actual_creation_exit"] for r in result["cases"]]==[0,0,1]
    print("PASS independent bivariate certificate creation and verification exact; known true nonproof exit1")
    cases=f.formal.design()["cases"]
    with tempfile.TemporaryDirectory() as tmp:
        altered=Path(tmp)/"certificate.json"
        def run(case,change,expect=2,source="certificate.json"):
            original=ROOT/(f.BASE+case["case"]+"/"+source)
            doc=json.loads(original.read_bytes());change(doc)
            raw=json.dumps(doc,sort_keys=True,separators=(",",":")).encode()+b"\n";altered.write_bytes(raw)
            argv,env=f.command(a,case,"verify")
            result=subprocess.run(argv+["--certificate",str(altered),"--certificate-sha256",p.digest(raw)],cwd=a,env=env,capture_output=True,timeout=60)
            assert result.returncode==expect,(result.returncode,result.stdout,result.stderr)
            if expect==2:assert not result.stdout
            else:assert json.loads(result.stdout)["verified_outcome"]=="REJECTED"
        run(cases[0],lambda d:d["leaves"].pop(0))
        run(cases[0],lambda d:d["leaves"][0]["box"][0]["upper"].update(num=1,den=8))
        run(cases[0],lambda d:d["variables"].reverse())
        run(cases[0],lambda d:d["leaves"][0]["coefficients"][0][0].update(num=99))
        run(cases[1],lambda d:d["counterexample"]["value"].update(num=1))
        run(cases[2],lambda d:None,source="creation.json")
        # A distinct legitimate witness on the y-zero line has the same negative value.
        def alternate(d):d["counterexample"]["assignment"]={"x":{"num":1,"den":2},"y":{"num":-1,"den":2}}
        run(cases[1],alternate,expect=0)
        print("PASS six repinned gap, box, axis, tensor, witness/nonproof negatives and genuine alternate witness")
if __name__=="__main__":main()
