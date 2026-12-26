"""Recheck actual caller-owned exact pinned upstream bytes, and reject tamper/missing."""
import argparse,sys,tempfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import license_inventory as f
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--source-dir",type=Path,required=True);args=parser.parse_args()
    assert f.recheck(args.source_dir)["files_checked"]==8
    print("PASS eight actual raw source byte and line-marker checks")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for i in range(8):shutil.copyfile(args.source_dir/str(i),d/str(i))
        p=d/"0";raw=p.read_bytes();p.write_bytes(raw+b" ")
        try:f.recheck(d)
        except ValueError:pass
        else:raise AssertionError("altered source accepted")
        p.write_bytes(raw);(d/"7").unlink()
        try:f.recheck(d)
        except (ValueError,OSError):pass
        else:raise AssertionError("missing source accepted")
    print("PASS actual altered and missing source bytes rejected")
if __name__=="__main__":main()
