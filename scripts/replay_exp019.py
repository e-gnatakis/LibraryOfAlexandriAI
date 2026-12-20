"""Recompare two preserved result files under two separate equality targets."""
import argparse
from hashlib import sha256
import io
import json
import lzma
from pathlib import Path
import struct
import zipfile

import compare_exp019_results as legacy
from validate_registry import load, verification_record_errors

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "experiments/exp019-replay/audit.json"
PRODUCER = "c11d4050ad28351cc7414a2448c99f2cc124db17"
PRESERVED = (("baseline.json.xz", "fa96505478ef6b193031c4fada1c9fe949c187b0c9c615b78fd83ba8aa14204c"),
             ("independent.json.xz", "4a0ac0819a640d8bef7cfbcb2edd69d8e708f020ce43c1f3577005129a31b012"))
INPUTS = (
    ("exp018-results.json", "98a16ac90c97c91f67fb27123dc2a2d67b5168ad3c7b88bddd2bf121c033c157",
     "7cf6f76a1ccb30286cfd3b68b837ee36ebae9593f0a33d71dcc49ca5134ac5c7"),
    ("exp019-independent-results.json", "ead0e202566e7c6e917e2d088c90c16ecc432f299a3d686564b7f7221a0a4d0c",
     "1f69f2b218c4e326e229124d7ef10fe7cd9e65c2643b78288d391fdedd2f2d7e"),
)
TARGETS = {
    "qmaps": ("All 18,400 corresponding H1 and L1 Q-map archive digests in the frozen "
              "EXP-018 and EXP-019 WP-C outputs agree.", 18400),
    "correlations": ("All 27,600 corresponding zero-lag correlations in the three bands of the "
                     "frozen EXP-018 and EXP-019 WP-C outputs have identical binary64 encodings.", 27600),
}


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def read_source(path, spec):
    name, archive_hash, member_hash = spec
    raw = path.read_bytes()
    if digest(raw) != archive_hash:
        raise ValueError("unexpected archive for " + name)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        matches = [item for item in z.infolist() if Path(item.filename).name == name]
        if len(matches) != 1:
            raise ValueError("expected one " + name)
        data = z.read(matches[0])
    if digest(data) != member_hash:
        raise ValueError("wrong result digest")
    return data


def observations(document, mode):
    for row in document["window_results"]:
        key = row["window_id"] + "/"
        if mode == "qmaps":
            for detector in ("H1", "L1"):
                yield key + detector, bytes.fromhex(row[detector + "_qmap_sha256"])
        elif mode == "correlations":
            for band in ("20-300Hz", "178-180Hz", "54-55Hz"):
                yield key + band, struct.pack(">d", row["zero_lag_correlations"][band])
        else:
            raise ValueError("unknown projection")


def preserved():
    outputs = []
    for (name, compressed_hash), spec in zip(PRESERVED, INPUTS, strict=True):
        raw = (ARCHIVE.parent / name).read_bytes()
        if digest(raw) != compressed_hash:
            raise ValueError("unexpected compressed file " + name)
        data = lzma.decompress(raw)
        if digest(data) != spec[2]:
            raise ValueError("unexpected result file " + name)
        outputs.append(data)
    return outputs


def run(paths=None):
    from axiom.exact import run as compare
    raw = (preserved() if paths is None else
           [read_source(path, spec) for path, spec in zip(paths, INPUTS, strict=True)])
    docs = [json.loads(data, object_pairs_hook=unique) for data in raw]
    result = legacy.compare_results(*docs)
    if (result["counts"]["records"] != 100 or result["counts"]["paired_windows"] != 9200
            or result["counts"]["window_identity_metadata_exact"] != 9200
            or result["counts"]["source_sha256_exact"] != 200
            or docs[0]["sampling_design"] != docs[1]["sampling_design"]
            or result["status"] == "full_sample_mismatch"):
        raise ValueError("unaligned samples, sources or endpoints")
    checks = {}
    for mode, (statement, count) in TARGETS.items():
        record, report = compare(
            observations(docs[0], mode), observations(docs[1], mode),
            expected_count=count, statement=statement.encode(), claim_kind="library_entity",
            claim_id="claim-exp019-" + mode, projection=Path(__file__).read_bytes(),
            reference_bytes=raw[0], candidate_bytes=raw[1], source_commit=PRODUCER)
        checks[mode] = {"record": record, "report": json.loads(report)}
    return {"checks": checks, "comparison": result,
            "comparator_sha256": digest(Path(legacy.__file__).read_bytes())}


def verify(audit):
    """Check links and internal consistency. Replay with original files to test the projections."""
    if audit["comparator_sha256"] != digest(Path(legacy.__file__).read_bytes()):
        raise ValueError("changed comparison code")
    comparison = audit["comparison"]
    counts = comparison["counts"]
    matches = {"qmaps": counts["detector_qmap_digests_exact_total"],
               "correlations": sum(comparison["band_correlations"][band]["bitwise_equal"]
                                   for band in legacy.BANDS)}
    if set(audit["checks"]) != set(TARGETS):
        raise ValueError("missing or unexpected target")
    records = [check["record"] for check in audit["checks"].values()]
    errors = verification_record_errors(
        {"schema_version": "0.1", "last_updated": "2026-12-21", "verification_records": records},
        load("verification-record.schema.json"), load("entities.json")["entities"])
    if errors:
        raise ValueError(str(errors))
    for mode, (statement, count) in TARGETS.items():
        check = audit["checks"][mode]
        report, record = check["report"], dict(check["record"])
        rid = record.pop("record_id")
        if rid != "cvr:exact:" + digest(canonical(record)):
            raise ValueError("record digest mismatch")
        v = record["verification"]
        expected = "ACCEPTED" if matches[mode] == count else "REJECTED"
        if (record["claim"]["reference"] != {"kind": "library_entity", "value": "claim-exp019-" + mode}
                or record["claim"]["statement_digest"] != digest(statement.encode())
                or record["provenance"]["source_commit"] != PRODUCER
                or v["method"] != "reproduction" or v["backend"]["name"] != "AXIOM exact pairs"
                or v["configuration"] != [{"path": "projection", "sha256": digest(Path(__file__).read_bytes())}]
                or v["subject"] != [{"path": role + ".bin", "role": role, "sha256": spec[2]}
                                    for role, spec in zip(("reference", "candidate"), INPUTS)]
                or v["report"]["sha256"] != digest(canonical(report))
                or report["format"] != "AXIOM-EXACT-PAIRS/0.1"
                or report["expected_count"] != count or report["matched"] != matches[mode]
                or report["mismatched"] != count - matches[mode]
                or (report["first_difference"] is None) != (expected == "ACCEPTED")
                or v["status"] != expected or report["status"] != expected):
            raise ValueError("record, source or report mismatch for " + mode)


def replay_view(audit):
    # Execution times and IDs change between runs. Verify those before excluding them.
    view = json.loads(canonical(audit))
    for check in view["checks"].values():
        record = check["record"]
        del record["created_at"], record["record_id"]
        del record["verification"]["started_at"], record["verification"]["completed_at"]
    return canonical(view)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", nargs=2, type=Path, metavar=("BASELINE_ZIP", "INDEPENDENT_ZIP"))
    parser.add_argument("--save", type=Path, help="write a new experimental record instead of comparing")
    args = parser.parse_args()
    audit = run(args.archives)
    verify(audit)
    if args.save:
        with args.save.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps(audit, indent=2, sort_keys=True) + "\n")
    else:
        original = json.loads(ARCHIVE.read_bytes(), object_pairs_hook=unique)
        verify(original)
        if replay_view(original) != replay_view(audit):
            raise ValueError("replay differs from archived comparison")
    for mode, check in audit["checks"].items():
        print(mode, check["report"])


if __name__ == "__main__":
    main()
