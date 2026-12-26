"""Actual finite CVR integration and repinned tamper checks using a trusted AXIOM checkout."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "experiments/finite-noaa/archive"
SCRIPT = ROOT / "scripts/finite_noaa_transfer.py"
MANIFEST_PIN = "53b0a543c56719575a3f7ee018e7a7c11e52181da1c20db69ec83d83efab2033"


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
    print("PASS archived accepted and negative finite CVRs replay byte-identically")
    with tempfile.TemporaryDirectory() as tmp:
        for mode, marker in (("report",b"report differs from independently recomputed"),
                             ("record",b"record differs from independently reconstructed")):
            target = Path(tmp)/mode
            shutil.copytree(ARCHIVE,target)
            manifest_path=target/"manifest.json"
            manifest=json.loads(manifest_path.read_bytes())
            record_path=target/"negative/record.json"
            record=json.loads(record_path.read_bytes())
            if mode=="report":
                report_path=target/"negative/report.json"
                report=json.loads(report_path.read_bytes())
                # Keep independent counts, status and witness; mutate an otherwise
                # plausible field, then re-pin report and record completely.
                report["producer_authenticated"]=True
                data=canonical(report)
                report_path.write_bytes(data)
                manifest["files"]["negative/report.json"]=digest(data)
                record["verification"]["report"]["sha256"]=digest(data)
            else:
                record["trust_assumptions"].append("Fabricated reviewer approval")
            del record["record_id"]
            record["record_id"]="cvr:finite:"+digest(canonical(record))
            data=canonical(record)
            record_path.write_bytes(data)
            manifest["files"]["negative/record.json"]=digest(data)
            raw=canonical(manifest)
            manifest_path.write_bytes(raw)
            result=subprocess.run(base+["--archive",str(target),"--manifest-sha256",digest(raw)],capture_output=True,timeout=60)
            assert result.returncode==2 and not result.stdout and marker in result.stderr, result.stderr
            print(f"PASS repinned {mode} alteration rejected by actual AXIOM replay")
    assert canonical_before == (ROOT/"registry/verification-records.json").read_bytes()


if __name__=="__main__":
    main()
