#!/usr/bin/env python3
"""Outcome-blind, predeclared raw-data Q-map comparison for EXP-019 WP-C."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import io
import platform
from contextlib import redirect_stdout
from pathlib import Path

# Direct script execution sets sys.path[0] to scripts/, not the repository root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from gwpy.timeseries import TimeSeries

from scripts.analyze_gw150914_background import (
    estimate_per_record_psds,
    read_long_strain,
    select_common_controls,
    whiten_window,
)
from scripts.analyze_gw150914_exp017 import paired_zero_lag_morphology_from_maps
from scripts.analyze_gw150914_exp014_qmap_coincidence import BANDS, band_trace
from scripts.exp019_deterministic_correlation import pearson_correlation_fsum
from scripts.independent_qtransform import independent_q_transform
from scripts.prepare_gw150914_exp015_controls import select_evenly_spaced_centres
from scripts.analyze_gw150914_exp018_calibration import download_file

EXPECTED_FIRST_GPS = 1126080512
EXPECTED_SOURCE_HASHES = {
    # Filled from the pinned, outcome-blind EXP-018 preflight manifest at runtime.
}
SAMPLE_RATE = 4096
HALF_CONTEXT = 4.0
HALF_OUTPUT = 0.30
Q_RANGE = (4.0, 64.0)
F_RANGE = (20.0, 300.0)
MISMATCH = 0.2
TIME_RESOLUTION = 0.002
FREQUENCY_RESOLUTION = 1.0
# Fixed positions in the ordered 92-control list, selected before map inspection.
CONTROL_POSITIONS = (0, 45, 91)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_preflight(path: Path) -> dict:
    payload = json.loads(path.read_text())
    if payload.get("experiment") != "EXP-018" or payload.get("outcome_blind") is not True:
        raise ValueError("invalid or non-outcome-blind preflight")
    if payload.get("qmaps_computed") != 0 or payload.get("psds_computed") != 0 or payload.get("correlations_computed") != 0:
        raise ValueError("preflight contains numerical outcomes")
    rows = {int(row["gps_start"]): row for row in payload["records"]}
    if EXPECTED_FIRST_GPS not in rows:
        raise ValueError("predeclared first sample record missing from preflight")
    checksums = {}
    for line in payload["source_checksums"]:
        digest, filename = line.split("  ", 1)
        detector, gps_text = filename.split("-", 1)
        gps = int(gps_text.split(".", 1)[0])
        checksums.setdefault(gps, {})[detector] = digest
    return {"payload": payload, "rows": rows, "checksums": checksums}


def compare_one(record: dict, psd: dict, center: float, detector: str) -> dict:
    fs = float(record["sample_rate_hz"])
    context_start = center - HALF_CONTEXT
    i0 = int(round((context_start - float(record["gps_start"])) * fs))
    i1 = i0 + int(2 * HALF_CONTEXT * fs)
    raw = record["values"][i0:i1]
    if len(raw) != int(2 * HALF_CONTEXT * fs) or not np.isfinite(raw).all():
        raise ValueError(f"{detector} invalid context at {center}")
    whitened = whiten_window(raw, fs, psd)
    target = (center - HALF_OUTPUT, center + HALF_OUTPUT)

    independent, itimes, ifreqs, iq = independent_q_transform(
        whitened, fs, context_start, target,
        qrange=Q_RANGE, frange=F_RANGE, mismatch=MISMATCH,
        time_resolution=TIME_RESOLUTION, frequency_resolution=FREQUENCY_RESOLUTION,
    )
    reference = TimeSeries(whitened, sample_rate=fs, t0=context_start).q_transform(
        qrange=Q_RANGE, frange=F_RANGE, outseg=target,
        whiten=False, norm=False, mismatch=MISMATCH,
        tres=TIME_RESOLUTION, fres=FREQUENCY_RESOLUTION,
    )
    expected = np.asarray(reference.value, dtype=np.float64)
    rtimes = np.asarray(reference.times.value, dtype=np.float64)
    rfreqs = np.asarray(reference.frequencies.value, dtype=np.float64)
    if expected.shape == (len(rtimes), len(rfreqs)):
        expected = expected.T
    np.testing.assert_array_equal(itimes, rtimes)
    np.testing.assert_array_equal(ifreqs, rfreqs)
    if independent.shape != expected.shape:
        raise AssertionError(f"shape mismatch: independent={independent.shape}, reference={expected.shape}")
    scale = max(float(np.max(np.abs(expected))), 1e-30)
    rms_scale = max(float(np.sqrt(np.mean(expected**2))), 1e-30)
    difference = independent - expected
    denom = float(np.linalg.norm(independent.ravel()) * np.linalg.norm(expected.ravel()))
    corr = float(np.dot(independent.ravel(), expected.ravel()) / denom) if denom else float("nan")
    return {
        "detector": detector,
        "center_gps": float(center),
        "shape": list(independent.shape),
        "time_axis_exact": True,
        "frequency_axis_exact": True,
        "selected_q_independent": iq,
        "max_absolute_error": float(np.max(np.abs(difference))),
        "max_relative_to_reference_scale": float(np.max(np.abs(difference)) / scale),
        "normalized_rms_error": float(np.sqrt(np.mean(difference**2)) / rms_scale),
        "flattened_map_cosine_similarity": corr,
        "all_finite": bool(np.isfinite(independent).all() and np.isfinite(expected).all()),
    }, (independent, itimes, ifreqs), (expected, rtimes, rfreqs)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--preflight", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--baseline-results", type=Path, required=True)
    parser.add_argument("--independent-results", type=Path, required=True)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text())
    baseline_payload = json.loads(args.baseline_results.read_text())
    independent_payload = json.loads(args.independent_results.read_text())
    baseline_windows = {row["window_id"]: row for row in baseline_payload["window_results"]}
    independent_windows = {row["window_id"]: row for row in independent_payload["window_results"]}
    runtime_buffer = io.StringIO()
    with redirect_stdout(runtime_buffer):
        np.show_runtime()
    runtime_fingerprint = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "numpy": np.__version__,
        "numpy_runtime": runtime_buffer.getvalue(),
    }
    selected = manifest["selected_records"]
    item = next((row for row in selected if int(row["gps_start"]) == EXPECTED_FIRST_GPS), None)
    if item is None:
        raise ValueError("predeclared first selected record not found in frozen manifest")
    preflight = read_preflight(args.preflight)
    expected_hashes = preflight["checksums"][EXPECTED_FIRST_GPS]

    args.data_dir.mkdir(parents=True, exist_ok=True)
    paths = {d: args.data_dir / f"{d}-{EXPECTED_FIRST_GPS}.hdf5" for d in ("H1", "L1")}
    try:
        for detector in ("H1", "L1"):
            download_file(
                item[f"{detector}_hdf5_url"], paths[detector],
                progress_path=None, gps_start=EXPECTED_FIRST_GPS, detector=detector,
            )
            actual_hash = sha256_file(paths[detector])
            if actual_hash != expected_hashes[detector]:
                raise ValueError(f"{detector} source checksum does not match frozen preflight")
        records = {d: read_long_strain(paths[d]) for d in ("H1", "L1")}
        for detector, record in records.items():
            if record["metadata"].get("Detector") != detector:
                raise ValueError(f"{detector} detector metadata mismatch")
            if int(round(record["gps_start"])) != EXPECTED_FIRST_GPS:
                raise ValueError(f"{detector} GPS start mismatch")
        if round(records["H1"]["gps_start"], 6) != round(records["L1"]["gps_start"], 6):
            raise ValueError("H1/L1 GPS starts differ")

        eligible = sorted(float(row[2]) for row in select_common_controls(
            [records["H1"]], [records["L1"]], max_controls_per_record=128
        ))
        if len(eligible) < 92:
            raise ValueError(f"only {len(eligible)} eligible controls")
        chosen = select_evenly_spaced_centres(eligible, 92)
        centres = [float(chosen[index]["center_gps"]) for index in CONTROL_POSITIONS]
        psds = {
            d: estimate_per_record_psds([records[d]])[round(records[d]["gps_start"], 6)]
            for d in ("H1", "L1")
        }

        comparisons = []
        paired_maps = []
        for center in centres:
            independent_maps = {}
            reference_maps = {}
            for detector in ("H1", "L1"):
                metrics, independent_map, reference_map = compare_one(
                    records[detector], psds[detector], center, detector
                )
                comparisons.append(metrics)
                independent_maps[detector] = independent_map
                reference_maps[detector] = reference_map
            independent_morphology = paired_zero_lag_morphology_from_maps(independent_maps)
            reference_morphology = paired_zero_lag_morphology_from_maps(reference_maps)
            independent_correlations = {
                band: float(value["zero_lag"])
                for band, value in independent_morphology["band_trace_correlations"].items()
            }
            reference_correlations = {
                band: float(value["zero_lag"])
                for band, value in reference_morphology["band_trace_correlations"].items()
            }
            if independent_correlations != reference_correlations:
                raise AssertionError(
                    f"independent and reference band-trace correlations differ at {center}: "
                    f"{independent_correlations} != {reference_correlations}"
                )

            position = centres.index(center)
            window_id = f"exp018-{EXPECTED_FIRST_GPS}-{CONTROL_POSITIONS[position] + 1:03d}"
            if window_id not in baseline_windows or window_id not in independent_windows:
                raise ValueError(f"stored baseline/independent result missing {window_id}")
            stored_baseline = baseline_windows[window_id]["zero_lag_correlations"]
            stored_independent = independent_windows[window_id]["zero_lag_correlations"]
            deterministic_reference = {}
            deterministic_independent = {}
            for band, (low, high) in BANDS.items():
                h_ref, l_ref = reference_maps["H1"], reference_maps["L1"]
                h_ind, l_ind = independent_maps["H1"], independent_maps["L1"]
                reference_value = pearson_correlation_fsum(
                    band_trace(h_ref[0], h_ref[2], low, high),
                    band_trace(l_ref[0], l_ref[2], low, high),
                )
                independent_value = pearson_correlation_fsum(
                    band_trace(h_ind[0], h_ind[2], low, high),
                    band_trace(l_ind[0], l_ind[2], low, high),
                )
                if reference_value != independent_value:
                    raise AssertionError(
                        f"deterministic correlation differs for identical reference/independent maps: {band}"
                    )
                deterministic_reference[band] = reference_value
                deterministic_independent[band] = independent_value

            paired_maps.append({
                "window_id": window_id,
                "center_gps": center,
                "legacy_numpy_corrcoef": independent_correlations,
                "stored_baseline_corrcoef": stored_baseline,
                "stored_independent_corrcoef": stored_independent,
                "legacy_matches_stored_baseline": {
                    band: independent_correlations[band] == stored_baseline[band] for band in BANDS
                },
                "legacy_matches_stored_independent": {
                    band: independent_correlations[band] == stored_independent[band] for band in BANDS
                },
                "deterministic_fsum_reference": deterministic_reference,
                "deterministic_fsum_independent": deterministic_independent,
                "deterministic_reference_independent_exact": True,
                "legacy_band_trace_correlations_exact_between_transforms": True,
            })

        summary = {
            "experiment": "EXP-019",
            "work_package": "WP-C",
            "status": "raw_data_subset_compared",
            "selection": {
                "selection_rule": "first frozen sample record by manifest order; first, middle, and last positions of the deterministic 92-control GPS-order quantile list",
                "record_gps_start": EXPECTED_FIRST_GPS,
                "control_positions_zero_based": list(CONTROL_POSITIONS),
                "control_centres_gps": centres,
                "outcome_blind_subset_selection": True,
                "replacement_records": False,
            },
            "source_provenance": {
                d: {"sha256": sha256_file(paths[d]), "matches_frozen_preflight": True}
                for d in ("H1", "L1")
            },
            "runtime_fingerprint": runtime_fingerprint,
            "analysis": {
                "sample_rate_hz": SAMPLE_RATE,
                "context_seconds": 8,
                "qrange": list(Q_RANGE),
                "frange_hz": list(F_RANGE),
                "mismatch": MISMATCH,
                "time_resolution_s": TIME_RESOLUTION,
                "frequency_resolution_hz": FREQUENCY_RESOLUTION,
                "whitening": "same frozen EXP-018 per-record PSD and whiten_window function; transform implementations receive identical whitened samples",
                "map_comparisons": comparisons,
                "paired_window_comparisons": paired_maps,
                "correlation_diagnostic": "Compares legacy NumPy corrcoef on this runner with frozen baseline and independent scalar outputs; also computes fixed-order math.fsum Pearson values on both bit-identical reference/independent maps. The deterministic method is diagnostic only and does not silently replace the frozen primary statistic.",
            },
            "interpretation": "This is a predeclared three-window, one-record numerical subset comparison. It is not a full-sample independent reproduction and makes no astrophysical significance claim.",
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        print(json.dumps({
            "status": summary["status"],
            "record_gps_start": EXPECTED_FIRST_GPS,
            "centres": centres,
            "comparisons": comparisons,
        }, indent=2))
    finally:
        for path in paths.values():
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
