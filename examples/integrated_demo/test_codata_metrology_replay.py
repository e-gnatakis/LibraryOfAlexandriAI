"""Actual official source bytes and exact numeric extraction recheck; no network."""
import argparse,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import codata_metrology as f
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--source-file",required=True,type=Path);args=parser.parse_args()
    assert f.verify_source(args.source_file)["rows_checked"]==3
    result=f.calculate();assert result["rounding_consistency"]=="OVERLAP" and result["negative_control"]=="DISJOINT"
    print("PASS exact official 2022 source bytes, row locators, values and stated uncertainties; rational rounding overlap/disjoint control")
    raw=args.source_file.read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"source.txt"
        for changed in (raw.replace(b"2022 CODATA adjustment",b"2018 CODATA adjustment"),raw.replace(b"1836.152 673 426",b"1836.152 674 426")):
            p.write_bytes(changed)
            try:f.verify_source(p)
            except ValueError:pass
            else:raise AssertionError("altered source accepted")
    print("PASS actual altered edition and ratio source bytes rejected")
if __name__=="__main__":main()
