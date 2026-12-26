"""Actual #41 source mapping and backend replay for complete and blocked archives."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PINS={"complete":"72a8e571740d9d78619d5d0986dfcbae62162fadadd1f6deaa74fe361be1adb6",
      "blocked":"5bf5104a92f7f36643aef3daa0855750e4ead612de493026a7f5856deb7b47c1"}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--axiom-source",required=True,type=Path);args=parser.parse_args()
    for variant,pin in PINS.items():
        raw=subprocess.check_output([sys.executable,"-B",str(ROOT/"scripts/source_bound_workflow.py"),"verify",variant,
            str(ROOT/"experiments/source-bound-workflow"/variant/"packet.json"),"--packet-sha256",pin,
            "--axiom-source",str(args.axiom_source.resolve())],timeout=90)
        result=json.loads(raw);actual=result["actual_replay"]
        assert result["status"]=="ACTUAL_SOURCE_BOUND_REPLAY_CONSISTENT"
        assert actual["all_source_mappings_recomputed"] and actual["eligible_backends_reexecuted"]
        assert actual["counts"]=={"mapped":6,"executed":6 if variant=="complete" else 5,"not_run":0 if variant=="complete" else 1}
        assert actual["actual_exit_code"]==(0 if variant=="complete" else 1)
        assert not result["canonical_promotion_authorized"] and not result["scientific_truth_established"]
        print("PASS actual source-bound",variant,actual["counts"],"exit",actual["actual_exit_code"])
if __name__=="__main__":main()
