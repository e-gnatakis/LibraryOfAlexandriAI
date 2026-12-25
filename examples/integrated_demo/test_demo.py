"""Offline acceptance checks, using explicitly supplied local inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("axiom-source", "noema-source", "replay-dir"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    base = [sys.executable, str(Path(__file__).with_name("demo.py")), "--json",
            "--axiom-source", str(args.axiom_source), "--noema-source", str(args.noema_source),
            "--replay-dir", str(args.replay_dir)]
    def run(*extra):
        return subprocess.run(base+list(map(str, extra)), capture_output=True, timeout=60)
    first, second = run(), run()
    assert first.returncode == second.returncode == 0, first.stderr
    assert first.stdout == second.stdout
    result = json.loads(first.stdout)
    assert result["roundtrip_equal"] and not result["live_agent_exchange"]
    assert not result["truth_established"] and not result["canonical_promotion_authorized"]
    rows = result["evidence"]["comparisons"]
    assert [(rows[k]["matched"], rows[k]["mismatched"]) for k in ("qmaps", "correlations")] == [(18400, 0), (2710, 24890)]
    wire = bytes.fromhex(result["wire_utf8_hex"])
    assert wire == "\n".join([result["hello"], *result["frames"]]).encode()
    assert len(wire) == 1243 and result["warm_bytes"] == 1190
    assert hashlib.sha256(wire).hexdigest() == result["wire_sha256"] == "b68d85280cfba8d40cc37dddbae3a74538bebcb1f6bc8050de4ab9c00feb1cdb"
    print("PASS deterministic actual 3-project replay and wire")
    result = run("--qmap-record-pin", "0"*64)
    assert result.returncode == 2 and not result.stdout
    print("PASS incomplete external pins rejected")
    result = run("--noema-source", str(args.axiom_source))
    assert result.returncode == 2 and not result.stdout
    print("PASS wrong NOEMA checkout rejected")
    with tempfile.TemporaryDirectory() as work:
        clone = Path(work)/"replay"
        shutil.copytree(args.replay_dir, clone)
        file = clone/"qmaps/replay/record.json"
        file.write_bytes(file.read_bytes()+b" ")
        result = run("--replay-dir", clone)
        assert result.returncode == 2 and not result.stdout
        print("PASS changed historical CVR rejected")
        shutil.copyfile(args.replay_dir/"qmaps/replay/record.json", file)
        report = clone/"correlations/replay/report.json"
        report.write_bytes(report.read_bytes()+b" ")
        result = run("--replay-dir", clone)
        assert result.returncode == 2 and not result.stdout
        print("PASS changed historical report rejected")


if __name__ == "__main__":
    main()
