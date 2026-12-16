#!/usr/bin/env python3
"""Independent structural and arithmetic audit for an EXP-018 result artifact."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from fractions import Fraction
from math import comb
from pathlib import Path

FRAME_SIZE = 746
SAMPLE_SIZE = 100
CONTROLS_PER_RECORD = 92
EXPECTED_QMAPS = SAMPLE_SIZE * CONTROLS_PER_RECORD * 2
EXPECTED_SOURCE_FILES = SAMPLE_SIZE * 2
BENCHMARK = 0.8607
PRIMARY_BAND = "20-300Hz"
PREFLIGHT_RUN_ID = 49791093128
PREFLIGHT_ARTIFACT_ID = 16996369029
PREFLIGHT_SHA256 = "adbdfd7237fba5040c20664da613114e2b3757586580d01728d442b2075f8560"
PREFLIGHT_JSON_SHA256 = "c3a71772286d6548358e281a09215ba30f12711deb80c4c88afb2fb4fd17c68b"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _hypergeometric_cdf_fraction(x: int, N: int, K: int, n: int) -> Fraction:
    if x < 0:
        return Fraction(0, 1)
    if x >= n:
        return Fraction(1, 1)
    lo, hi = max(0, n - (N - K)), min(x, n, K)
    if hi < lo:
        return Fraction(0, 1)
    numerator = sum(comb(K, j) * comb(N - K, n - j) for j in range(lo, hi + 1))
    return Fraction(numerator, comb(N, n))


def _hypergeometric_sf_ge_fraction(x: int, N: int, K: int, n: int) -> Fraction:
    if x <= 0:
        return Fraction(1, 1)
    if x > n or x > K:
        return Fraction(0, 1)
    lo, hi = max(x, n - (N - K)), min(n, K)
    if lo > hi:
        return Fraction(0, 1)
    numerator = sum(comb(K, j) * comb(N - K, n - j) for j in range(lo, hi + 1))
    return Fraction(numerator, comb(N, n))


def _independent_exact_interval(N: int, n: int, x: int, confidence: float = 0.95) -> dict:
    tail = Fraction(1, 40) if confidence == 0.95 else Fraction(1, 1) * Fraction.from_float((1.0 - confidence) / 2.0)
    lower = [K for K in range(N + 1) if _hypergeometric_sf_ge_fraction(x, N, K, n) >= tail]
    upper = [K for K in range(N + 1) if _hypergeometric_cdf_fraction(x, N, K, n) >= tail]
    lo, hi = (min(lower) if lower else 0), (max(upper) if upper else N)
    return {
        "method": "equal_tail_exact_hypergeometric_inversion",
        "sampling_design": "simple_random_sample_without_replacement",
        "confidence_level": confidence,
        "population_size": N,
        "sample_size": n,
        "observed_sample_successes": x,
        "estimated_population_successes": N * x / n,
        "sample_proportion": x / n,
        "population_successes_interval": [lo, hi],
        "population_proportion_interval": [lo / N, hi / N],
        "iid_assumption": False,
    }


def _independent_exact_upper(N: int, n: int, x: int, confidence: float = 0.95) -> dict:
    alpha = Fraction(1, 20) if confidence == 0.95 else Fraction.from_float(1.0 - confidence)
    candidates = [K for K in range(N + 1) if _hypergeometric_cdf_fraction(x, N, K, n) >= alpha]
    upper = max(candidates) if candidates else 0
    return {
        "method": "one_sided_exact_hypergeometric_inversion",
        "confidence_level": confidence,
        "population_successes_upper": upper,
        "population_proportion_upper": upper / N,
        "iid_assumption": False,
    }


def verify(results_path: Path, checksums_path: Path, lock_path: Path, eligibility_manifest_path: Path) -> dict:
    result = json.loads(results_path.read_text(encoding="utf-8"))
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    preflight_bytes = eligibility_manifest_path.read_bytes()
    preflight = json.loads(preflight_bytes.decode("utf-8"))
    checks = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        checks.append({"check": name, "passed": bool(condition), "detail": detail})
        if not condition:
            raise ValueError(f"{name} failed: {detail}")

    check("experiment identity", result.get("experiment") == "EXP-018")
    check("completed status", result.get("status") == "completed_record_level_calibration")
    sample = result["sampling_design"]
    check("finite frame", sample.get("frame_size") == FRAME_SIZE)
    check("sample size", sample.get("sample_size") == SAMPLE_SIZE)
    check("frozen sample seed", sample.get("selection_seed_hex") == lock.get("selection_seed_hex"))
    check("sampling without replacement", sample.get("design") == "simple random sample without replacement by pre-generated seed and SHA-256 rank")
    check("fixed K", sample.get("fixed_controls_per_record") == CONTROLS_PER_RECORD)

    check("preflight JSON SHA-256", hashlib.sha256(preflight_bytes).hexdigest() == PREFLIGHT_JSON_SHA256)
    check("preflight identity", preflight.get("experiment") == "EXP-018")
    check("preflight stage", preflight.get("stage") == "eligibility_only_preflight")
    check("preflight outcome blind", preflight.get("outcome_blind") is True)
    check("preflight computes no outcomes", all(preflight.get(k) == 0 for k in ("psds_computed", "qmaps_computed", "correlations_computed")))
    check("preflight sample size", preflight.get("sample_size") == SAMPLE_SIZE)
    check("preflight fixed K", preflight.get("fixed_controls_per_record") == CONTROLS_PER_RECORD)
    check("preflight selection seed", preflight.get("selection_seed_hex") == lock.get("selection_seed_hex"))

    preflight_result = result["eligibility_preflight"]
    check("preflight run", preflight_result.get("workflow_run_id") == PREFLIGHT_RUN_ID)
    check("preflight artifact", preflight_result.get("artifact_id") == PREFLIGHT_ARTIFACT_ID)
    check("preflight artifact hash", preflight_result.get("artifact_sha256") == PREFLIGHT_SHA256)
    check("preflight result outcome blind", preflight_result.get("outcome_blind") is True)
    check("preflight minimum", preflight_result.get("minimum_eligible_centres") == CONTROLS_PER_RECORD)

    records = result.get("record_results", [])
    windows = result.get("window_results", [])
    expected_starts = [int(x) for x in lock["selected_gps_starts"]]
    record_starts = [int(x["record_gps_start"]) for x in records]
    check("record count", len(records) == SAMPLE_SIZE)
    check("record identities", record_starts == expected_starts)
    check("window count", len(windows) == SAMPLE_SIZE * CONTROLS_PER_RECORD)

    grouped: dict[int, list[dict]] = {start: [] for start in expected_starts}
    ids = set()
    qmap_hashes = []
    for row in windows:
        start = int(row["record_gps_start"])
        if start not in grouped:
            raise ValueError(f"window references unexpected record {start}")
        if row["window_id"] in ids:
            raise ValueError(f"duplicate window id {row['window_id']}")
        ids.add(row["window_id"])
        grouped[start].append(row)
        for key in ("H1_qmap_sha256", "L1_qmap_sha256"):
            digest = row.get(key, "")
            if not isinstance(digest, str) or not HEX64.fullmatch(digest):
                raise ValueError(f"invalid Q-map digest in {row.get('window_id')}: {key}")
            qmap_hashes.append(digest)
        corr = row.get("zero_lag_correlations", {})
        if PRIMARY_BAND not in corr or not isinstance(corr[PRIMARY_BAND], (int, float)):
            raise ValueError(f"missing primary correlation in {row.get('window_id')}")
        for band, value in corr.items():
            if not isinstance(value, (int, float)) or not math.isfinite(float(value)) or not -1.0 <= float(value) <= 1.0:
                raise ValueError(f"invalid correlation for {row.get('window_id')} in {band}: {value}")
    check("unique window ids", len(ids) == len(windows))
    check("Q-map hash count", len(qmap_hashes) == EXPECTED_QMAPS)
    check("all Q-map digests unique", len(set(qmap_hashes)) == EXPECTED_QMAPS)
    check("Q-map uniqueness summary", result["integrity"].get("unique_detector_qmap_digests") == EXPECTED_QMAPS)

    primary_values = []
    for record in records:
        start = int(record["record_gps_start"])
        rows = grouped[start]
        check(f"{start}: exactly K windows", len(rows) == CONTROLS_PER_RECORD)
        primary = [float(row["zero_lag_correlations"][PRIMARY_BAND]) for row in rows]
        maximum = max(primary)
        check(f"{start}: primary maximum", abs(maximum - float(record["primary_record_maximum"])) <= 1e-12)
        check(f"{start}: exceedance flag", bool(maximum >= BENCHMARK) == bool(record["primary_exceedance"]))
        check(f"{start}: window exceedances", sum(x >= BENCHMARK for x in primary) == record["window_exceedances_primary"])
        for band, summary in record["band_record_maxima"].items():
            values = [float(row["zero_lag_correlations"][band]) for row in rows]
            check(f"{start}: {band} maximum", abs(max(values) - float(summary["maximum"])) <= 1e-12)
        primary_values.append(maximum)

    endpoint = result["primary_endpoint"]
    exceedances = sum(value >= BENCHMARK for value in primary_values)
    check("primary band", endpoint.get("band") == PRIMARY_BAND)
    check("frozen event benchmark", endpoint.get("event_reference_benchmark") == BENCHMARK)
    check("record exceedance count", endpoint.get("sample_record_exceedances") == exceedances)
    check("record exceedance fraction", abs(endpoint.get("sample_record_exceedance_fraction", -1) - exceedances / SAMPLE_SIZE) <= 1e-12)
    ci = _independent_exact_interval(FRAME_SIZE, SAMPLE_SIZE, exceedances, 0.95)
    upper = _independent_exact_upper(FRAME_SIZE, SAMPLE_SIZE, exceedances, 0.95)
    check("exact two-sided hypergeometric interval", endpoint.get("exact_finite_population_interval_95") == ci)
    check("exact one-sided hypergeometric upper bound", endpoint.get("one_sided_exact_finite_population_upper_95") == upper)

    checksum_lines = [line for line in checksums_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    preflight_checksum_lines = [line for line in preflight.get("source_checksums", []) if line.strip()]
    check("source checksum count", len(checksum_lines) == EXPECTED_SOURCE_FILES)
    check("preflight source checksum count", len(preflight_checksum_lines) == EXPECTED_SOURCE_FILES)
    check("analysis source checksums match frozen preflight", sorted(checksum_lines) == sorted(preflight_checksum_lines))
    source_pairs = {}
    for line in checksum_lines:
        digest, filename = line.split("  ", 1)
        if not HEX64.fullmatch(digest):
            raise ValueError(f"invalid source SHA-256: {filename}")
        detector, suffix = filename.split("-", 1)
        start = int(suffix.split(".", 1)[0])
        source_pairs.setdefault(start, set()).add(detector)
    check("source checksum record set", set(source_pairs) == set(expected_starts))
    check("two detector files per record", all(v == {"H1", "L1"} for v in source_pairs.values()))

    integrity = result["integrity"]
    check("integrity paired controls", integrity.get("paired_windows_processed") == SAMPLE_SIZE * CONTROLS_PER_RECORD)
    check("integrity Q-map count", integrity.get("detector_qmaps_hashed") == EXPECTED_QMAPS)
    check("integrity source count", integrity.get("source_files_checksum_verified") == EXPECTED_SOURCE_FILES)
    check("Q-map arrays not retained", integrity.get("qmap_arrays_retained") is False)

    return {
        "experiment": "EXP-018",
        "status": "verified" if all(item["passed"] for item in checks) else "failed",
        "checks_passed": sum(item["passed"] for item in checks),
        "checks_total": len(checks),
        "record_count": len(records),
        "paired_control_count": len(windows),
        "detector_qmap_hash_count": len(qmap_hashes),
        "source_file_checksum_count": len(checksum_lines),
        "sample_record_exceedances": exceedances,
        "finite_population_interval_95": ci["population_proportion_interval"],
        "one_sided_finite_population_upper_95": upper["population_proportion_upper"],
        "checks": checks,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--checksums", type=Path, required=True)
    parser.add_argument("--selection-lock", type=Path, required=True)
    parser.add_argument("--eligibility-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = verify(args.results, args.checksums, args.selection_lock, args.eligibility_manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "checks"}, indent=2))
    if report["status"] != "verified":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
