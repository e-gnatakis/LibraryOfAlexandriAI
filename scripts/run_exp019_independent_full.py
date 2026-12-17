#!/usr/bin/env python3
"""Run the frozen EXP-018 sample with an independent Q-transform implementation."""
from __future__ import annotations

import argparse
import io
import json
import platform
import sys
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from threadpoolctl import threadpool_info

from scripts import analyze_gw150914_exp018_calibration as exp018
from scripts.analyze_gw150914_background import whiten_window
from scripts.analyze_gw150914_exp014_qmap_coincidence import BANDS, band_trace
from scripts.exp019_deterministic_correlation import pearson_correlation_fsum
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


def capture_runtime_fingerprint() -> dict:
    runtime_buffer = io.StringIO()
    with redirect_stdout(runtime_buffer):
        np.show_runtime()
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "numpy": np.__version__,
        "numpy_runtime": runtime_buffer.getvalue(),
        "threadpoolctl_version": __import__("threadpoolctl").__version__,
        "threadpools": threadpool_info(),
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
    parser.add_argument("--diagnostic-output", type=Path, required=True)
    args = parser.parse_args()

    runtime_fingerprint = capture_runtime_fingerprint()
    fsum_rows = []
    original_morphology = exp018.paired_zero_lag_morphology_from_maps

    def morphology_with_fsum_diagnostic(maps: dict) -> dict:
        # Keep the frozen morphology implementation and primary statistic
        # unchanged; add a separate deterministic diagnostic sidecar only.
        result = original_morphology(maps)
        values = {}
        for band, (low, high) in BANDS.items():
            h_trace = band_trace(maps["H1"][0], maps["H1"][2], low, high)
            l_trace = band_trace(maps["L1"][0], maps["L1"][2], low, high)
            values[band] = pearson_correlation_fsum(h_trace, l_trace)
        fsum_rows.append(values)
        return result

    # Patch only the transform and wrap morphology to collect parallel
    # diagnostics. Selection, validity, PSD, whitening, legacy statistic,
    # provenance and endpoint logic remain frozen.
    exp018.q_transform_map = independent_q_transform_map
    exp018.paired_zero_lag_morphology_from_maps = morphology_with_fsum_diagnostic
    exp018.analyse(
        args.manifest,
        args.eligibility_manifest,
        args.data_dir,
        args.checksums_output,
        args.output,
        args.work_dir,
        args.progress_file,
    )

    independent = json.loads(args.output.read_text())
    windows = independent["window_results"]
    if len(windows) != 9200 or len(fsum_rows) != 9200:
        raise AssertionError(
            f"expected 9,200 paired windows and fsum diagnostics; got {len(windows)} and {len(fsum_rows)}"
        )
    diagnostic = {
        "experiment": "EXP-019",
        "work_package": "WP-C",
        "status": "diagnostic_sidecar_complete",
        "primary_statistic_changed": False,
        "selection_seed_hex": independent["sampling_design"]["selection_seed_hex"],
        "window_count": len(windows),
        "diagnostic_method": "fixed-order Python binary64 math.fsum Pearson correlation",
        "runtime_fingerprint": runtime_fingerprint,
        "windows": [
            {
                "window_id": window["window_id"],
                "record_gps_start": window["record_gps_start"],
                "center_gps": window["center_gps"],
                "diagnostic_fsum_correlations": values,
            }
            for window, values in zip(windows, fsum_rows)
        ],
        "primary_endpoint_snapshot": {
            "sample_record_exceedances": independent["primary_endpoint"]["sample_record_exceedances"],
            "exact_finite_population_interval_95": independent["primary_endpoint"]["exact_finite_population_interval_95"],
            "one_sided_exact_finite_population_upper_95": independent["primary_endpoint"]["one_sided_exact_finite_population_upper_95"],
        },
        "interpretation": (
            "Parallel diagnostic only. Historical NumPy correlations and the EXP-018 primary endpoint "
            "are untouched. These values do not establish cross-run reproducibility until compared "
            "against a second independently executed fsum sidecar over the same frozen maps."
        ),
    }
    args.diagnostic_output.parent.mkdir(parents=True, exist_ok=True)
    args.diagnostic_output.write_text(json.dumps(diagnostic, indent=2, sort_keys=True) + "\n")

    baseline = json.loads(args.baseline_results.read_text())
    # This strict historical exact-scalar comparison is intentionally retained.
    # If floating-point scalar values still differ, the workflow fails at this
    # gate while its always-uploaded artifacts preserve the full diagnostic.
    report = {
        "status": "diagnostic_generated_before_legacy_exact_gate",
        "legacy_comparison": "pending strict compare()",
        "diagnostic_windows": len(fsum_rows),
    }
    args.comparison_output.parent.mkdir(parents=True, exist_ok=True)
    args.comparison_output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

    # Run the existing strict comparison without changing its acceptance rule.
    from scripts.compare_exp019_results import compare_results
    compare_results(baseline, independent)


if __name__ == "__main__":
    main()
