"""Actual clean pinned AXIOM receipt reexecution for both Library variants."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
PINS={"complete":"f0edf52f118487563d42cc7fbeacdbb1d0937a913870bd55b6baf9d463849d5b",
      "blocked":"b4d78f41a90eced673163d347b16e0026bbdd93e80f4ff5767f91b84259dd9f9"}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--axiom-source",required=True,type=Path)
    args=parser.parse_args()
    base=[sys.executable,"-B",str(ROOT/"scripts/mixed_workflow_catalog.py"),"verify"]
    for variant,pin in PINS.items():
        path=ROOT/"experiments/mixed-workflow"/variant/"packet.json"
        result=json.loads(subprocess.check_output(base+[variant,str(path),"--packet-sha256",pin,
                "--axiom-source",str(args.axiom_source.resolve())],timeout=90))
        actual=result["actual_axiom_replay"]
        assert result["status"]=="ACTUAL_REPLAY_CONSISTENT"
        assert actual["status"]=="CONSISTENT" and actual["executed_steps_recomputed"]
        assert actual["counts"]=={"executed":6 if variant=="complete" else 5,"not_run":0 if variant=="complete" else 1}
        assert actual["plan_exit_code"]==(0 if variant=="complete" else 1)
        assert not result["canonical_promotion_authorized"] and not actual["producer_authenticated"]
        print("PASS actual",variant,"replay",actual["counts"],actual["plan_status"])

if __name__=="__main__":main()
