#!/usr/bin/env python3
"""Compare preserved EXP-018 baseline and EXP-019 independent result JSON files."""
from __future__ import annotations

import argparse
import json
import statistics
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


def _band_comparison(expected_rows, actual_rows, value_getter):
    differences = [
        float(value_getter(actual) - value_getter(expected))
        for expected, actual in zip(expected_rows, actual_rows)
    ]
    absolute = [abs(value) for value in differences]
    return {
        "count": len(differences),
        "bitwise_equal": sum(value == 0.0 for value in differences),
        "non_equal": sum(value != 0.0 for value in differences),
        "maximum_absolute_difference": max(absolute, default=0.0),
        "median_absolute_difference": statistics.median(absolute) if absolute else 0.0,
    }


def compare_results(baseline: dict, independent: dict) -> dict:
    expected_windows = baseline["window_results"]
    actual_windows = independent["window_results"]
    expected_records = baseline["record_results"]
    actual_records = independent["record_results"]
    if len(expected_windows) != len(actual_windows):
        raise ValueError("window result counts differ")
    if len(expected_records) != len(actual_records):
        raise ValueError("record result counts differ")

    window_identity_exact = sum(
        all(expected.get(key) == actual.get(key) for key in WINDOW_IDENTITY_FIELDS)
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
        expected["primary_record_maximum"] == actual["primary_record_maximum"]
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
        and source_hashes_total == 200
        and source_hashes_exact == source_hashes_total
        and seed_exact
    )
    design_exact = (
        window_identity_exact == len(expected_windows)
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
        status = "exact_qmaps_scalar_roundoff_difference"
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
            "invariants match exactly. The final scalar correlations and record maxima are not bitwise "
            "identical; their absolute differences are reported without applying a post-hoc tolerance. "
            "This isolates the remaining discrepancy to post-transform scalar processing, but does not "
            "yet identify its precise numerical cause."
            if status == "exact_qmaps_scalar_roundoff_difference"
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
