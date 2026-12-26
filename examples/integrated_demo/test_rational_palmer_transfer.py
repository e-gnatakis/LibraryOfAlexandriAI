"""Actual finite rational CVR integration and repinned tamper checks using a trusted AXIOM checkout."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "experiments/rational-palmer/archive"
SCRIPT = ROOT / "scripts/rational_palmer_transfer.py"
MANIFEST_PIN = "39068b7c1102c417e7974b079d4a0eea615d7ed3b923f53cdb9e447ff4fb2f9e"


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--axiom-source", required=True, type=Path)
    args = parser.parse_args()
    canonical_before = (ROOT / "registry/verification-records.json").read_bytes()
    base = [sys.executable,"-B",str(SCRIPT),"verify","--axiom-source",str(args.axiom_source.resolve())]
    original = subprocess.check_output(base+["--archive",str(ARCHIVE),"--manifest-sha256",MANIFEST_PIN])
    assert original == (ARCHIVE.parent/"replay.json").read_bytes()
    replay=json.loads(original)
    assert [c["status"] for c in replay["cases"]]==["ACCEPTED"]*3+["REJECTED"]
    assert replay["cases"][-1]["counterexample"]["conclusion_lhs"]=={"num":2848425,"den":3538}
    assert replay["canonical_records"]==0 and not replay["canonical_promotion_authorized"]
    print("PASS all four archived rational CVRs replay byte-identically")
    with tempfile.TemporaryDirectory() as tmp:
        for mode, marker in (("report",b"report differs from independently recomputed"),
                             ("record",b"record differs from independently reconstructed")):
            target = Path(tmp)/mode
            shutil.copytree(ARCHIVE,target)
            manifest_path=target/"manifest.json"
            manifest=json.loads(manifest_path.read_bytes())
            record_path=target/"gentoo-synthetic-negative/record.json"
            record=json.loads(record_path.read_bytes())
            if mode=="report":
                report_path=target/"gentoo-synthetic-negative/report.json"
                report=json.loads(report_path.read_bytes())
                # Keep independent counts, status and witness; mutate an otherwise
                # plausible field, then re-pin report and record completely.
                report["producer_authenticated"]=True
                data=canonical(report)
                report_path.write_bytes(data)
                manifest["files"]["gentoo-synthetic-negative/report.json"]=digest(data)
                record["verification"]["report"]["sha256"]=digest(data)
            else:
                record["trust_assumptions"].append("Fabricated reviewer approval")
            del record["record_id"]
            record["record_id"]="cvr:rational:"+digest(canonical(record))
            data=canonical(record)
            record_path.write_bytes(data)
            manifest["files"]["gentoo-synthetic-negative/record.json"]=digest(data)
            raw=canonical(manifest)
            manifest_path.write_bytes(raw)
            result=subprocess.run(base+["--archive",str(target),"--manifest-sha256",digest(raw)],capture_output=True,timeout=60)
            assert result.returncode==2 and not result.stdout and marker in result.stderr, result.stderr
            print(f"PASS repinned {mode} alteration rejected by actual AXIOM replay")
        target=Path(tmp)/"assertion"
        shutil.copytree(ARCHIVE,target)
        path=target/"gentoo-accepted-assertion.json"
        value=json.loads(path.read_bytes())
        value["conclusion"]["rhs"]={"num":1,"den":1}
        raw=canonical(value)
        path.write_bytes(raw)
        manifest_path=target/"manifest.json"
        manifest=json.loads(manifest_path.read_bytes())
        manifest["files"][path.name]=digest(raw)
        raw=canonical(manifest)
        manifest_path.write_bytes(raw)
        result=subprocess.run(base+["--archive",str(target),"--manifest-sha256",digest(raw)],capture_output=True,timeout=60)
        assert result.returncode==2 and not result.stdout and b"archived assertion differs from independent design" in result.stderr, result.stderr
        print("PASS repinned assertion differs from raw-data-derived design")
    assert canonical_before == (ROOT/"registry/verification-records.json").read_bytes()


if __name__=="__main__":
    main()
