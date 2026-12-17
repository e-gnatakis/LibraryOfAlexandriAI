#!/usr/bin/env python3
"""Run the frozen EXP-018 sample with an independent Q-transform implementation."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from scripts import analyze_gw150914_exp018_calibration as exp018
from scripts.analyze_gw150914_background import whiten_window
from scripts.independent_qtransform import independent_q_transform


def independent_q_transform_map(record: dict, psd: dict, center_gps: float):
    fs = float(record["sample_rate_hz"])
    context_half = 4.0
    context_start = center_gps - context_half
    i0 = int(round((context_start - float(record["gps_start"])) * fs))
    i1 = int(round((center_gps + context_half - float(record["gps_start"])) * fs))
    raw = record["values"][i0:i1]
    expected_samples = int(2 * context_half * fs)
    if len(raw) != expected_samples or not np.isfinite(raw).all():
        raise ValueError(f"invalid or incomplete independent Q-transform context at GPS {center_gps}")
    # Deliberately retain the frozen EXP-018 whitening input while replacing
    # only the Q-transform implementation, so this experiment isolates WP-C.
    whitened = whiten_window(raw, fs, psd)
    target = (center_gps - 0.30, center_gps + 0.30)
    power, times, frequencies, _selected_q = independent_q_transform(
        whitened,
        fs,
        context_start,
        target,
        qrange=(4.0, 64.0),
        frange=(20.0, 300.0),
        mismatch=0.2,
        time_resolution=0.002,
        frequency_resolution=1.0,
    )
    if power.shape != (len(frequencies), len(times)) or not np.isfinite(power).all():
        raise ValueError(f"invalid independent Q-map at GPS {center_gps}")
    return power, times, frequencies


def compare(baseline: dict, independent: dict) -> dict:
    expected_records = baseline["record_results"]
    actual_records = independent["record_results"]
    expected_windows = baseline["window_results"]
    actual_windows = independent["window_results"]
    if len(expected_records) != 100 or len(actual_records) != 100:
        raise AssertionError("record count differs from frozen 100-record design")
    if len(expected_windows) != 9200 or len(actual_windows) != 9200:
        raise AssertionError("paired-window count differs from frozen 9,200-window design")

    exact_band_values = {band: 0 for band in ("20-300Hz", "178-180Hz", "54-55Hz")}
    exact_qmap_pairs = 0
    for expected, actual in zip(expected_windows, actual_windows):
        for key in ("window_id", "record_gps_start", "center_gps", "CW_injection_stratum", "lag_search_performed"):
            if expected[key] != actual[key]:
                raise AssertionError(f"window identity/metadata mismatch for {expected.get('window_id')}: {key}")
        for band in exact_band_values:
            if expected["zero_lag_correlations"][band] != actual["zero_lag_correlations"][band]:
                raise AssertionError(
                    f"{band} correlation mismatch at {expected['window_id']}: "
                    f"{expected['zero_lag_correlations'][band]} != {actual['zero_lag_correlations'][band]}"
                )
            exact_band_values[band] += 1
        for detector in ("H1", "L1"):
            if expected[f"{detector}_qmap_sha256"] != actual[f"{detector}_qmap_sha256"]:
                raise AssertionError(f"{detector} Q-map digest mismatch at {expected['window_id']}")
        exact_qmap_pairs += 1

    exact_record_maxima = 0
    for expected, actual in zip(expected_records, actual_records):
        if expected["record_gps_start"] != actual["record_gps_start"]:
            raise AssertionError("record identity mismatch")
        if expected["primary_record_maximum"] != actual["primary_record_maximum"]:
            raise AssertionError(f"primary record maximum mismatch at {expected['record_gps_start']}")
        if expected["band_record_maxima"] != actual["band_record_maxima"]:
            raise AssertionError(f"band record maxima mismatch at {expected['record_gps_start']}")
        if expected["primary_exceedance"] != actual["primary_exceedance"]:
            raise AssertionError(f"primary exceedance mismatch at {expected['record_gps_start']}")
        exact_record_maxima += 1

    for detector in ("H1", "L1"):
        for gps in independent["source_provenance"]:
            if baseline["source_provenance"][gps][detector]["sha256"] != independent["source_provenance"][gps][detector]["sha256"]:
                raise AssertionError(f"{detector} source checksum mismatch at GPS {gps}")

    if baseline["sampling_design"]["selection_seed_hex"] != independent["sampling_design"]["selection_seed_hex"]:
        raise AssertionError("frozen sample seed changed")
    if baseline["primary_endpoint"]["sample_record_exceedances"] != independent["primary_endpoint"]["sample_record_exceedances"]:
        raise AssertionError("primary record exceedance count changed")
    if baseline["primary_endpoint"]["exact_finite_population_interval_95"] != independent["primary_endpoint"]["exact_finite_population_interval_95"]:
        raise AssertionError("exact finite-population interval changed")

    return {
        "status": "exact_full_sample_match",
        "records_exact": exact_record_maxima,
        "paired_windows_exact": exact_qmap_pairs,
        "band_correlations_exact": exact_band_values,
        "detector_qmap_digests_exact": exact_qmap_pairs * 2,
        "source_sha256_files_exact": 200,
        "selection_seed_exact": True,
        "primary_exceedance_count_exact": True,
        "finite_population_interval_exact": True,
        "interpretation": "Exact full-sample computational reproduction of the frozen EXP-018 descriptive statistic using an independently implemented Q-transform and the same frozen per-record PSD/whitening path. This is not an astrophysical p-value, false-alarm rate, or detection-significance estimate.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--eligibility-manifest", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--checksums-output", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--progress-file", type=Path, required=True)
    parser.add_argument("--baseline-results", type=Path, required=True)
    parser.add_argument("--comparison-output", type=Path, required=True)
    args = parser.parse_args()

    # Patch only the transform function used by the frozen EXP-018 driver.
    # All selection, validity, PSD, whitening, statistic, and provenance logic
    # remains unchanged and is separately documented as shared/frozen.
    exp018.q_transform_map = independent_q_transform_map
    exp018.analyse(
        args.manifest,
        args.eligibility_manifest,
        args.data_dir,
        args.checksums_output,
        args.output,
        args.work_dir,
        args.progress_file,
    )

    baseline = json.loads(args.baseline_results.read_text())
    independent = json.loads(args.output.read_text())
    report = compare(baseline, independent)
    args.comparison_output.parent.mkdir(parents=True, exist_ok=True)
    args.comparison_output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
