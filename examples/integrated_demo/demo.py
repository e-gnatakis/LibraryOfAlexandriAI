#!/usr/bin/env python3
"""Deterministic local three-project demonstration; never a live agent exchange."""
import argparse
import hashlib
import re
import types
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from check_exp019_router import run as inspect_replay, AXIOM_COMMIT
from inspect_evidence import checked, read_json, HANDOFF, PINS, require

NOEMA_COMMIT = "e43e4bfc24946d397eb6ee61a7c9fefec5a2017e"
NOEMA_TREE = "f15b1a3f3417ac8d8288852aa4765e3caea36dda"
CODEC = "experiments/coordination-03/coord_v03.py"
CODEC_SHA256 = "4dd3c40912c99a87ee554aa2a16317bf3c0bcdd50f7b8d116b7632268f0c808f"
LIBRARY_BASE = "92ec058054efc23428c21075283a540b3f8d7027"


def load_codec(source, *, commit=NOEMA_COMMIT, tree=NOEMA_TREE):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(source), *args],
                                       text=True, timeout=30).strip()
    require(git("rev-parse", "HEAD") == commit and
            git("rev-parse", "HEAD^{tree}") == tree and
            not git("status", "--porcelain"), "expected clean pinned NOEMA checkout")
    verified = checked(source, CODEC, CODEC_SHA256)
    # Load EXACT reviewed source bytes, not a potentially stale local pyc.
    # This is fixed executable project code, never a received message.
    codec = types.ModuleType("integrated_coord_v03")
    sys.modules[codec.__name__] = codec
    exec(compile(verified, CODEC, "exec"), codec.__dict__)
    return codec


def demo(axiom_source, noema_source, replay_dir, record_pins=None):
    codec = load_codec(noema_source.resolve())
    replay_dir = replay_dir.resolve()
    index = read_json(checked(ROOT, HANDOFF, PINS[HANDOFF]))
    # Default to historical CVRs; regenerated CVRs require explicit local
    # pins reviewed independently of the received result envelope.
    if record_pins is None:
        record_pins = {mode: target["observed_record_sha256"]
                       for mode, target in index["comparisons"].items()}
    require(set(record_pins) == set(index["comparisons"]) and
            all(re.fullmatch(r"[0-9a-f]{64}", x) for x in record_pins.values()),
            "expected complete record digest pins")
    def check_records():
        for mode, target in index["comparisons"].items():
            checked(replay_dir, f"{mode}/replay/record.json", record_pins[mode])
    check_records()
    evidence = inspect_replay(axiom_source, replay_dir)
    check_records()
    rows = evidence["comparisons"]
    require(evidence["canonical_promotion_authorized"] is False and
            evidence["truth_established"] is False, "unexpected authority")
    for mode, row in rows.items():
        require(row["record_sha256"] == record_pins[mode] and
                row["canonical_verification_records"] == 0 and
                all(row[k] is False for k in ("canonical_promotion_authorized",
                                            "truth_established", "proofs_executed",
                                            "producer_authenticated")), "unexpected evidence scope")
    session = codec.Session("exp019-demo", ("reader", "inspector"))
    request = dict(context=session.context, message="m1", act="q1", speaker="reader",
                   recipient="inspector", op="request", target="EXP-019 preserved observations",
                   constraints=["Read-only exact replay", "No canonical promotion", "No scientific proof"])
    limits = [
        "Q-map counts compare recorded digest strings, not underlying arrays.",
        "Correlation counts compare stored binary64 values exactly; cause unresolved.",
        "Q-map comparison ACCEPTED; correlation comparison REJECTED.",
        "Complete means inspection completed, not claim accepted.",
        "CVR timestamp identity is not authentication.",
        "No raw strain, proof, authentication, scientific truth or canonical promotion.",
        "Deterministic local demonstration; not a live agent exchange."
    ]
    reply = dict(context=session.context, message="m2", act="r1", speaker="inspector",
                 recipient="reader", op="reply", reply_to="q1", status="complete",
                 counts=[dict(label=mode + " exact matches", passed=rows[mode]["matched"],
                              total=rows[mode]["expected"]) for mode in ("qmaps", "correlations")],
                 artifacts=[dict(role=mode + " report", algorithm="sha256",
                                 digest=rows[mode]["report_sha256"]) for mode in ("qmaps", "correlations")],
                 sources=["https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/" + LIBRARY_BASE,
                          "https://github.com/e-gnatakis/AXIOM/commit/" + AXIOM_COMMIT],
                 limitations=limits, blockers=[])
    hello = session.hello()
    frames = [codec.encode(m, session) for m in (request, reply)]
    negotiated = codec.Session.from_hello(hello)
    decoded = codec.validate_exchange(negotiated, frames)
    require(decoded == [request, reply] and
            [codec.encode(m, negotiated) for m in decoded] == frames,
            "NOEMA exact normalized roundtrip failed")
    cold = "\n".join([hello, *frames]).encode("utf-8")
    return dict(format="LIBRARY-INTEGRATED-DEMO/0.1", deterministic_local_demo=True,
                live_agent_exchange=False, noema_commit=NOEMA_COMMIT, codec_sha256=CODEC_SHA256,
                library_base=LIBRARY_BASE, evidence=evidence, decoded=decoded,
                hello=hello, frames=frames, wire_utf8_hex=cold.hex(),
                warm_bytes=len("\n".join(frames).encode("utf-8")), cold_bytes=len(cold),
                wire_sha256=hashlib.sha256(cold).hexdigest(),
                roundtrip_equal=True, canonical_promotion_authorized=False, truth_established=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--axiom-source", required=True, type=Path)
    parser.add_argument("--noema-source", required=True, type=Path)
    parser.add_argument("--replay-dir", required=True, type=Path)
    parser.add_argument("--qmap-record-pin")
    parser.add_argument("--correlation-record-pin")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        pins = None
        if args.qmap_record_pin is not None or args.correlation_record_pin is not None:
            require(bool(args.qmap_record_pin and args.correlation_record_pin), "both record pins required")
            pins = {"qmaps": args.qmap_record_pin, "correlations": args.correlation_record_pin}
        result = demo(args.axiom_source, args.noema_source, args.replay_dir, pins)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"Integrated demo failed: {exc}\n")
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("AXIOM replay + Library evidence inspection + NOEMA coordination 0.3")
        for mode, row in result["evidence"]["comparisons"].items():
            print(f"{mode}: {row['matched']}/{row['expected']} exact matches; "
                  f"{row['mismatched']} differ; comparison {row['recorded_status']}")
            print(f"  historical CVR byte identity: {row['historical_observed_record_bytes_match']}")
            print(f"  report SHA-256: {row['report_sha256']}")
        print(f"NOEMA roundtrip: exact; warm {result['warm_bytes']} B, cold {result['cold_bytes']} B")
        print(result["hello"], *result["frames"], sep="\n")
        print("No canonical promotion or scientific proof. Local scripted exchange only.")


if __name__ == "__main__":
    main()
