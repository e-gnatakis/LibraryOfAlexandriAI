"""Offline inspection of three pinned EXP-018/019 archived result ZIPs.

No raw strain is downloaded or reprocessed; no registry is modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import zipfile
from pathlib import Path

BANDS = ("178-180Hz", "20-300Hz", "54-55Hz")
PINS = {
    "baseline": (49936416732, 17067707828, "98a16ac90c97c91f67fb27123dc2a2d67b5168ad3c7b88bddd2bf121c033c157"),
    "earlier": (50177150003, 17178064671, "57124e2430393a8998019b29adee054a8687e22396fc1d4fd1dc16b52d7a92f8"),
    "followup": (50261894476, 17218191111, "0c1c453b84b74f0b6f05e31fed71ac671dd357c940699fd4f61c8fcefd96d3cd"),
}
PREFIX = "home/runner/work/LibraryOfAlexandriAI/LibraryOfAlexandriAI/"
IDENTITY = ("window_id", "record_gps_start", "center_gps")
MAP_FIELDS = ("H1_qmap_sha256", "L1_qmap_sha256", "lag_search_performed", "CW_injection_stratum")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def unique_object(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def read_member(z, name):
    key = PREFIX + name
    members = [v for v in z.infolist() if v.filename == key]
    require(len(members) == 1, "missing or duplicate member: " + name)
    require(members[0].file_size <= 8_000_000, "oversize member")
    return z.read(members[0])


def strict_json(data):
    return json.loads(data, object_pairs_hook=unique_object, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON constant")))


def load_archive(label, path):
    run, artifact, expected = PINS[label]
    require(path.is_file() and path.stat().st_size <= 3_000_000, "missing or oversize archive")
    raw = path.read_bytes()
    require(sha(raw) == expected, label + ": ZIP SHA-256 mismatch")
    import io
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        prefix = "exp018" if label == "baseline" else "exp019-independent"
        result = read_member(z, prefix + "-results.json")
        verification = read_member(z, prefix + "-verification.json")
        side = read_member(z, "exp019-fsum-diagnostic.json") if label != "baseline" else None
        comparison = read_member(z, "exp019-independent-comparison.json") if label != "baseline" else None
    v = strict_json(verification)
    require(v["checks_total"] == v["checks_passed"] == 742 and len(v["checks"]) == 742 and all(x["passed"] is True for x in v["checks"]), "archived verifier differs")
    comparison_parseable = None
    if comparison is not None:
        try:
            strict_json(comparison)
            comparison_parseable = True
        except ValueError:
            comparison_parseable = False
    return result, strict_json(result), strict_json(side) if side else None, {
        "run_id": run, "artifact_id": artifact, "zip_sha256": expected,
        "result_sha256": sha(result), "verification_sha256": sha(verification),
        "recorded_verifier_checks_passed": 742,
        "fsum_sidecar_sha256": sha(side) if side else None,
        "comparison_sha256": sha(comparison) if comparison else None,
        "comparison_json_parseable": comparison_parseable,
    }


def keyed(rows):
    require(isinstance(rows, list) and len(rows) == 9200, "window count differs")
    result = {}
    for row in rows:
        k = row["window_id"]
        require(k not in result, "duplicate window ID")
        result[k] = row
    return result


def measure(a, b, field_a, field_b):
    require(a.keys() == b.keys(), "different window keysets")
    result = {}
    for band in BANDS:
        exact, max_delta = 0, 0.0
        for key in sorted(a):
            first, second = a[key][field_a][band], b[key][field_b][band]
            require(type(first) in (float, int) and type(second) in (float, int) and math.isfinite(first) and math.isfinite(second), "invalid scalar")
            exact += struct.pack(">d", first) == struct.pack(">d", second)
            max_delta = max(max_delta, abs(first - second))
        result[band] = {"exact": exact, "different": len(a) - exact, "max_abs_difference": max_delta}
    return result


def fingerprint(side):
    f = side["runtime_fingerprint"]
    return {"python": f["python"], "numpy": f["numpy"], "threadpools": sorted(
        [{"internal_api": p["internal_api"], "architecture": p["architecture"], "version": p["version"], "num_threads": p["num_threads"]} for p in f["threadpools"]],
        key=lambda p: (p["internal_api"], p["architecture"], p["version"], p["num_threads"]))}


def audit(paths):
    base, a, _, ap = load_archive("baseline", paths[0])
    _, b, bs, bp = load_archive("earlier", paths[1])
    follow, c, cs, cp = load_archive("followup", paths[2])
    require(a["source_provenance"] == b["source_provenance"] == c["source_provenance"] and len(a["source_provenance"]) == 100, "source provenance differs")
    require(a["sampling_design"] == b["sampling_design"] == c["sampling_design"], "sampling design differs")
    require(bs["selection_seed_hex"] == cs["selection_seed_hex"] == a["sampling_design"]["selection_seed_hex"], "seed differs")
    require(bs["primary_endpoint_snapshot"] == cs["primary_endpoint_snapshot"], "primary endpoint differs")
    require(bs["primary_statistic_changed"] is False and cs["primary_statistic_changed"] is False, "statistic changed")
    x, y, z, s, t = map(keyed, (a["window_results"], b["window_results"], c["window_results"], bs["windows"], cs["windows"]))
    require(x.keys() == y.keys() == z.keys() == s.keys() == t.keys(), "window identities differ")
    for k in x:
        for field in IDENTITY:
            require(x[k][field] == y[k][field] == z[k][field] == s[k][field] == t[k][field], "window identity metadata differs")
        for field in MAP_FIELDS:
            require(x[k][field] == y[k][field] == z[k][field], "window provenance differs")
        for detector in ("H1", "L1"):
            digest = x[k][detector + "_qmap_sha256"]
            require(len(digest) == 64 and len(bytes.fromhex(digest)) == 32, "invalid recorded digest")
    for q in (a, b, c):
        require(len(q["record_results"]) == 100, "record count differs")
    require(
        [(r["record_gps_start"], r["primary_exceedance"]) for r in a["record_results"]]
        == [(r["record_gps_start"], r["primary_exceedance"]) for r in b["record_results"]]
        == [(r["record_gps_start"], r["primary_exceedance"]) for r in c["record_results"]],
        "record endpoints differ",
    )
    return {
        "profile": "EXP019-FOLLOWUP-ARCHIVE-AUDIT/0.1",
        "archives": {"baseline": ap, "earlier": bp, "followup": cp},
        "windows": len(x), "recorded_qmap_digests_matching_all_three_runs": len(x) * 2,
        "baseline_followup_result_bytes_equal": base == follow,
        "legacy_baseline_vs_earlier": measure(x, y, "zero_lag_correlations", "zero_lag_correlations"),
        "legacy_baseline_vs_followup": measure(x, z, "zero_lag_correlations", "zero_lag_correlations"),
        "fsum_earlier_vs_followup": measure(s, t, "diagnostic_fsum_correlations", "diagnostic_fsum_correlations"),
        "archived_runtime": {"earlier": fingerprint(bs), "followup": fingerprint(cs)},
        "limitations": [
            "Pinned result archive recheck, not a new raw-strain or Q-map calculation.",
            "Matching recorded hashes are not direct possession of underlying Q-map arrays.",
            "Identical archived fsum scalars across these two runs do not establish universal bitwise reproducibility.",
            "BLAS dispatch differs between recorded runtimes but causal explanation remains unproven.",
            "Earlier comparison JSON is malformed; direct result and sidecar JSON are compared instead.",
            "No scientific claim promoted; no registry changes.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("earlier", type=Path)
    parser.add_argument("followup", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(audit((args.baseline, args.earlier, args.followup)), sort_keys=True, indent=2, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, zipfile.BadZipFile, OverflowError) as exc:
        parser.exit(2, f"audit rejected: {exc}\n")


if __name__ == "__main__":
    main()
