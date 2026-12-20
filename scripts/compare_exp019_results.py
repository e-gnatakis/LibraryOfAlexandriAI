#!/usr/bin/env python3
"""Compare preserved EXP-018 baseline and EXP-019 independent result JSON files."""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import struct
import sys
from pathlib import Path

BANDS = ("20-300Hz", "178-180Hz", "54-55Hz")
DETECTORS = ("H1", "L1")
WINDOW_IDENTITY_FIELDS = (
    "window_id",
    "record_gps_start",
    "center_gps",
    "CW_injection_stratum",
    "lag_search_performed",
)


def binary64(value):
    """Compare decoded binary64 including the sign of zero."""
    if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > 1:
        raise ValueError("expected a finite correlation in [-1, 1]")
    return struct.pack(">d", value)


def _check_design(result):
    windows, records = result["window_results"], result["record_results"]
    if not windows or not records:
        raise ValueError("empty sample")
    ids = set()
    for entry in result["source_provenance"].values():
        for detector in DETECTORS:
            if not re.fullmatch(r"[a-f0-9]{64}", entry[detector]["sha256"]):
                raise ValueError("invalid source digest")
    for row in windows:
        if any(row.get(key) is None for key in WINDOW_IDENTITY_FIELDS):
            raise ValueError("missing window identity")
        if not isinstance(row["window_id"], str) or not row["window_id"].strip():
            raise ValueError("invalid window ID")
        for detector in DETECTORS:
            if not re.fullmatch(r"[a-f0-9]{64}", row[f"{detector}_qmap_sha256"]):
                raise ValueError("invalid Q-map digest")
        if row["window_id"] in ids:
            raise ValueError("duplicate window ID")
        ids.add(row["window_id"])
        if type(row["lag_search_performed"]) is not bool:
            raise ValueError("invalid lag flag")
    starts = {r["record_gps_start"] for r in records}
    if (len(starts) != len(records) or starts != {w["record_gps_start"] for w in windows}
            or set(map(str, starts)) != set(result["source_provenance"])):
        raise ValueError("inconsistent record identities")
    if any(type(start) is not int for start in starts):
        raise ValueError("invalid GPS start")
    if any(type(r["primary_exceedance"]) is not bool for r in records):
        raise ValueError("invalid exceedance flag")
    count = result["primary_endpoint"]["sample_record_exceedances"]
    if type(count) is not int or count != sum(r["primary_exceedance"] for r in records):
        raise ValueError("inconsistent exceedance count")


def _band_comparison(expected_rows, actual_rows, value_getter):
    absolute = []
    matches = 0
    for expected, actual in zip(expected_rows, actual_rows, strict=True):
        a, b = value_getter(expected), value_getter(actual)
        matches += binary64(a) == binary64(b)
        absolute.append(abs(b - a))
    return {
        "count": len(absolute),
        "bitwise_equal": matches,
        "non_equal": len(absolute) - matches,
        "maximum_absolute_difference": max(absolute, default=0.0),
        "median_absolute_difference": statistics.median(absolute) if absolute else 0.0,
    }


def compare_results(baseline: dict, independent: dict) -> dict:
    _check_design(baseline)
    _check_design(independent)
    expected_windows = baseline["window_results"]
    actual_windows = independent["window_results"]
    expected_records = baseline["record_results"]
    actual_records = independent["record_results"]
    if len(expected_windows) != len(actual_windows):
        raise ValueError("window result counts differ")
    if len(expected_records) != len(actual_records):
        raise ValueError("record result counts differ")

    window_identity_exact = sum(
        all(type(expected[key]) is type(actual[key]) and expected[key] == actual[key]
            for key in WINDOW_IDENTITY_FIELDS)
        for expected, actual in zip(expected_windows, actual_windows)
    )

    qmap_exact = {
        detector: sum(
            expected[f"{detector}_qmap_sha256"] == actual[f"{detector}_qmap_sha256"]
            for expected, actual in zip(expected_windows, actual_windows)
        )
        for detector in DETECTORS
    }

    band_correlations = {
        band: _band_comparison(
            expected_windows,
            actual_windows,
            lambda row, key=band: row["zero_lag_correlations"][key],
        )
        for band in BANDS
    }

    record_band_maxima = {
        band: _band_comparison(
            expected_records,
            actual_records,
            lambda row, key=band: row["band_record_maxima"][key]["maximum"],
        )
        for band in BANDS
    }

    primary_record_maxima_exact = sum(
        binary64(expected["primary_record_maximum"]) == binary64(actual["primary_record_maximum"])
        for expected, actual in zip(expected_records, actual_records)
    )
    primary_exceedances_exact = sum(
        expected["primary_exceedance"] == actual["primary_exceedance"]
        for expected, actual in zip(expected_records, actual_records)
    )

    source_hashes_exact = 0
    source_hashes_total = 0
    source_keys_match = set(baseline["source_provenance"]) == set(independent["source_provenance"])
    if source_keys_match:
        for gps, expected_record in baseline["source_provenance"].items():
            actual_record = independent["source_provenance"][gps]
            for detector in DETECTORS:
                source_hashes_total += 1
                source_hashes_exact += (
                    expected_record[detector]["sha256"] == actual_record[detector]["sha256"]
                )

    seed_exact = (
        baseline["sampling_design"]["selection_seed_hex"]
        == independent["sampling_design"]["selection_seed_hex"]
    )
    primary_count_exact = (
        baseline["primary_endpoint"]["sample_record_exceedances"]
        == independent["primary_endpoint"]["sample_record_exceedances"]
    )
    interval_exact = (
        baseline["primary_endpoint"]["exact_finite_population_interval_95"]
        == independent["primary_endpoint"]["exact_finite_population_interval_95"]
    )

    all_qmaps_exact = all(
        qmap_exact[detector] == len(expected_windows) for detector in DETECTORS
    )
    provenance_exact = (
        source_keys_match
        and source_hashes_total > 0
        and source_hashes_exact == source_hashes_total
        and seed_exact
    )
    design_exact = (
        window_identity_exact == len(expected_windows)
        and all(a["record_gps_start"] == b["record_gps_start"]
                for a, b in zip(expected_records, actual_records))
        and primary_count_exact
        and interval_exact
        and primary_exceedances_exact == len(expected_records)
    )
    all_correlations_exact = all(
        item["non_equal"] == 0 for item in band_correlations.values()
    )
    all_record_maxima_exact = all(
        item["non_equal"] == 0 for item in record_band_maxima.values()
    ) and primary_record_maxima_exact == len(expected_records)

    if all_qmaps_exact and provenance_exact and design_exact and all_correlations_exact and all_record_maxima_exact:
        status = "exact_full_sample_match"
    elif all_qmaps_exact and provenance_exact and design_exact:
        status = "exact_qmaps_scalar_difference"
    else:
        status = "full_sample_mismatch"

    return {
        "experiment": "EXP-019",
        "comparison": "preserved EXP-018 baseline versus independent full-sample result",
        "status": status,
        "counts": {
            "records": len(expected_records),
            "paired_windows": len(expected_windows),
            "window_identity_metadata_exact": window_identity_exact,
            "H1_qmap_digests_exact": qmap_exact["H1"],
            "L1_qmap_digests_exact": qmap_exact["L1"],
            "detector_qmap_digests_exact_total": sum(qmap_exact.values()),
            "source_sha256_exact": source_hashes_exact,
            "source_sha256_total": source_hashes_total,
            "primary_record_maxima_exact": primary_record_maxima_exact,
            "primary_exceedance_flags_exact": primary_exceedances_exact,
        },
        "band_correlations": band_correlations,
        "record_band_maxima": record_band_maxima,
        "invariants": {
            "all_qmaps_exact": all_qmaps_exact,
            "source_provenance_exact": provenance_exact,
            "frozen_sample_seed_exact": seed_exact,
            "primary_exceedance_count_exact": primary_count_exact,
            "finite_population_interval_exact": interval_exact,
        },
        "primary_endpoint": {
            "baseline_sample_exceedances": baseline["primary_endpoint"]["sample_record_exceedances"],
            "independent_sample_exceedances": independent["primary_endpoint"]["sample_record_exceedances"],
            "baseline_interval": baseline["primary_endpoint"]["exact_finite_population_interval_95"],
            "independent_interval": independent["primary_endpoint"]["exact_finite_population_interval_95"],
        },
        "interpretation": (
            "All detector Q-map archive digests, window identities, source hashes, and frozen design "
            "invariants match exactly. At least one correlation or record maximum differs. No numerical cause is inferred. "
            "No post-hoc tolerance was applied."
            if status == "exact_qmaps_scalar_difference"
            else "See status and per-field comparison details."
        ),
        "limitations": [
            "The result JSON retains Q-map SHA-256 digests, not the full Q-map arrays.",
            "A matching archive digest is cryptographic evidence of byte-identical saved NPZ content, not a substitute for preserving the arrays themselves.",
            "No numerical tolerance is applied by this comparator.",
            "A non-exact scalar comparison remains unresolved even when the Q-map digests match.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--independent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    independent = json.loads(args.independent.read_text(encoding="utf-8"))
    report = compare_results(baseline, independent)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "counts": report["counts"],
        "output": str(args.output),
    }, indent=2), flush=True)
    return 0 if report["status"] == "exact_full_sample_match" else 1


if __name__ == "__main__":
    sys.exit(main())
