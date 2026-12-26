"""Actual pinned NOEMA/AXIOM integration and repinned adapter rejection."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import noema_quantity_association as q
PIN="ad906686c7ebe4eff680655fc0903ed8a4ee3f2de5c22eb7aca06e45ff1d972c"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--axiom-source",required=True,type=Path);parser.add_argument("--noema-source",required=True,type=Path)
    args=parser.parse_args()
    a=args.axiom_source.resolve();n=args.noema_source.resolve()
    result=q.verify(PIN,n,a)
    assert result["status"]=="ACTUAL_REPLAY_CONSISTENT" and len(result["rows"])==2
    assert all(r["actual_noema_decoder_reexecuted"] and r["actual_axiom_adapter_reexecuted"] and r["status"]=="ACCEPTED" for r in result["rows"])
    print("PASS exact NOEMA decoded and AXIOM result bytes for both literal reports")
    def attack(base,env,flag,raw,file):
        file.write_bytes(raw)
        altered=list(base);altered[altered.index("--"+flag)+1]=str(file)
        altered[altered.index("--"+flag+"-sha256")+1]=sha256(raw).hexdigest()
        result=subprocess.run(altered,cwd=a,env=env,capture_output=True,timeout=60)
        assert result.returncode==2 and not result.stdout,result.stdout
        print("PASS repinned",flag,"alteration rejected by actual AXIOM")
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/"changed.json"
        base,env=q.adapter_command("palmer",a)
        normalized=json.loads((ROOT/q.BASE/"palmer/normalized.json").read_bytes())
        normalized["records"][2]["statement"]["uncertainty"]={"kind":"unknown"}
        attack(base,env,"normalized",json.dumps(normalized).encode(),target)
        normalized=json.loads((ROOT/q.BASE/"palmer/normalized.json").read_bytes())
        normalized["records"][2]["statement"]["value"]["numerator"]="49251"
        attack(base,env,"normalized",json.dumps(normalized).encode(),target)
        source=(ROOT/q.PROFILE["palmer"]["source"]).read_bytes()+b"\n"
        attack(base,env,"source",source,target)
        report=json.loads((ROOT/q.PROFILE["palmer"]["reported_source"]).read_bytes())
        report["species"][0]["male_minus_female_mean_g"]="49251/73"
        attack(base,env,"reported-source",json.dumps(report).encode(),target)
        claim=json.loads((ROOT/q.PROFILE["palmer"]["claim"]).read_bytes())
        claim["claim_id"]="different-claim"
        attack(base,env,"claim",json.dumps(claim).encode(),target)
        base,env=q.adapter_command("noaa",a)
        normalized=json.loads((ROOT/q.BASE/"noaa/normalized.json").read_bytes())
        normalized["records"][2]["statement"]["unit"]="millippm"
        attack(base,env,"normalized",json.dumps(normalized).encode(),target)

if __name__=="__main__":main()
