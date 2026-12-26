"""Actual #49 exact report replay and repinned altered tensor/scope rejection."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_box_cover as f
import claim_research_packet as p
PIN="ed5ec09f04245f69e624757b291cdcaf77be9fc0fd8f711596f26c64a9a93e4f"
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--axiom-source",required=True,type=Path);args=parser.parse_args()
    a=args.axiom_source.resolve()
    result=f.verify(PIN,a);assert [r["status"] for r in result["cases"]]==["ACCEPTED","REJECTED","INCONCLUSIVE"]
    print("PASS actual exact bivariate report replay against frozen independent tensor oracle")
    cases=f.design()["cases"]
    with tempfile.TemporaryDirectory() as tmp:
        altered=Path(tmp)/"report.json"
        def run(case,change):
            original=ROOT/(f.BASE+case["case"]+"-report.json")
            doc=json.loads(original.read_bytes());change(doc)
            raw=json.dumps(doc,sort_keys=True,separators=(",",":")).encode()+b"\n";altered.write_bytes(raw)
            argv,env=f.command(a,case)
            result=subprocess.run(argv+["--compare-report",str(altered),"--report-sha256",p.digest(raw)],cwd=a,env=env,capture_output=True,timeout=60)
            assert result.returncode==2 and not result.stdout,(result.returncode,result.stdout,result.stderr)
        run(cases[0],lambda d:d["leaves"][0]["coefficients"][0][0].update(num=99))
        run(cases[0],lambda d:d["leaves"].pop(0))
        run(cases[1],lambda d:d["counterexample"]["value"].update(num=1))
        run(cases[2],lambda d:d.update(nonnegativity_established=True,status="ACCEPTED"))
        print("PASS four repinned false tensor, missing branch, false witness and nonproof-promotion negatives")
if __name__=="__main__":main()
