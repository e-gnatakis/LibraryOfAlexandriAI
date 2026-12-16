#!/usr/bin/env python3
"""EXP-017: evaluate frozen O1 record holdout controls against EXP-016 benchmarks."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

try:
    from .analyze_gw150914_background import (
        estimate_per_record_psds, read_long_strain, select_common_controls, window_is_valid,
    )
    from .analyze_gw150914_exp011 import q_transform_map
    from .analyze_gw150914_exp014_qmap_coincidence import BANDS, band_trace, best_lag_correlation
    from .analyze_gw150914_exp016 import (
        _injection_payload, _matched_axis_indices, detector_map_summary,
    )
    from .prepare_gw150914_exp015_controls import (
        build_selection_manifest, classify_injection_flags, select_evenly_spaced_centres,
    )
except ImportError:
    from analyze_gw150914_background import (
        estimate_per_record_psds, read_long_strain, select_common_controls, window_is_valid,
    )
    from analyze_gw150914_exp011 import q_transform_map
    from analyze_gw150914_exp014_qmap_coincidence import BANDS, band_trace, best_lag_correlation
    from analyze_gw150914_exp016 import (
        _injection_payload, _matched_axis_indices, detector_map_summary,
    )
    from prepare_gw150914_exp015_controls import (
        build_selection_manifest, classify_injection_flags, select_evenly_spaced_centres,
    )

EXPECTED_STARTS = (
    1126649856, 1127718912, 1129070592, 1129979904, 1131642880,
    1132744704, 1132937216, 1134575616, 1135489024, 1136275456,
)
BENCHMARKS = {
    "20-300Hz": 0.8607,
    "178-180Hz": 0.3496,
    "54-55Hz": 0.7630,
}


def paired_zero_lag_morphology_from_maps(maps: dict) -> dict:
    """Compare only pre-registered zero-lag band traces; perform no lag search."""
    h1_power, h1_times, h1_frequencies = maps["H1"]
    l1_power, l1_times, l1_frequencies = maps["L1"]
    h_time, l_time, time_delta = _matched_axis_indices(
        h1_times, l1_times, 1e-6, "time"
    )
    h_freq, l_freq, frequency_delta = _matched_axis_indices(
        h1_frequencies, l1_frequencies, 1e-9, "frequency"
    )
    time_coverage = len(h_time) / min(len(h1_times), len(l1_times))
    frequency_coverage = len(h_freq) / min(len(h1_frequencies), len(l1_frequencies))
    if time_coverage < 0.95 or frequency_coverage < 0.95:
        raise ValueError("insufficient common H1/L1 Q-map coordinate coverage")
    common_times = np.asarray(h1_times)[h_time]
    common_frequencies = np.asarray(h1_frequencies)[h_freq]
    h1_aligned = np.asarray(h1_power)[np.ix_(h_freq, h_time)]
    l1_aligned = np.asarray(l1_power)[np.ix_(l_freq, l_time)]
    dt = float(np.median(np.diff(common_times)))
    correlations = {}
    for label, (low, high) in BANDS.items():
        h_trace = band_trace(h1_aligned, common_frequencies, low, high)
        l_trace = band_trace(l1_aligned, common_frequencies, low, high)
        result = best_lag_correlation(h_trace, l_trace, dt, max_lag_ms=0.0)["best"]
        if result is None:
            raise ValueError(f"{label}: zero-lag correlation is undefined")
        correlations[label] = {"zero_lag": float(result["correlation"])}
    return {
        "zero_lag_only": True,
        "lag_search_performed": False,
        "grid_comparison": {
            "matched_time_bins": int(len(h_time)),
            "matched_frequency_bins": int(len(h_freq)),
            "time_max_abs_difference_seconds": time_delta,
            "frequency_max_abs_difference_hz": frequency_delta,
            "resampling_performed": False,
        },
        "band_trace_correlations": correlations,
    }


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def summarize_values(values: list[float], benchmark: float) -> dict:
    array = np.asarray(values, dtype=np.float64)
    if array.ndim != 1 or not len(array) or not np.isfinite(array).all():
        raise ValueError("benchmark summary requires a non-empty finite vector")
    return {
        "count": int(len(array)),
        "minimum": float(np.min(array)),
        "q25": float(np.percentile(array, 25)),
        "median": float(np.median(array)),
        "q75": float(np.percentile(array, 75)),
        "p95": float(np.percentile(array, 95)),
        "maximum": float(np.max(array)),
        "frozen_event_benchmark": float(benchmark),
        "controls_at_or_above_benchmark": int(np.count_nonzero(array >= benchmark)),
        "descriptive_exceedance_fraction": float(np.count_nonzero(array >= benchmark) / len(array)),
        "inferential_probability_estimated": False,
    }


def analyse(manifest_path: Path, data_dir: Path, output_path: Path, work_dir: Path) -> dict:
    frozen = json.loads(manifest_path.read_text(encoding="utf-8"))
    records_spec = frozen.get("selected_records", [])
    starts = tuple(int(item["gps_start"]) for item in records_spec)
    if starts != EXPECTED_STARTS:
        raise ValueError(f"EXP-017 selection manifest mismatch: {starts}")
    if len(records_spec) != 10:
        raise ValueError("EXP-017 requires exactly ten frozen holdout records")

    work_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for item in records_spec:
        start = int(item["gps_start"])
        records.append((
            f"holdout-{start}",
            data_dir / f"H1-{start}.hdf5",
            data_dir / f"L1-{start}.hdf5",
        ))

    selection_inputs = []
    provenance = {}
    paired_windows = []
    qmap_digests = []
    total_eligible = 0

    for label, h1_path, l1_path in records:
        if not h1_path.is_file() or not l1_path.is_file():
            raise FileNotFoundError(f"{label}: missing H1/L1 source file")
        h1 = read_long_strain(h1_path)
        l1 = read_long_strain(l1_path)
        if h1["metadata"].get("Detector") != "H1" or l1["metadata"].get("Detector") != "L1":
            raise ValueError(f"{label}: detector metadata mismatch")
        start = round(float(h1["gps_start"]), 6)
        if start != round(float(l1["gps_start"]), 6):
            raise ValueError(f"{label}: H1/L1 source GPS starts differ")
        if int(start) != int(label.split("-")[-1]):
            raise ValueError(f"{label}: source GPS start does not match frozen selection")

        common = select_common_controls([h1], [l1], max_controls_per_record=128)
        eligible = sorted(float(item[2]) for item in common)
        chosen = select_evenly_spaced_centres(eligible, None)
        if not chosen:
            raise ValueError(f"{label}: no eligible paired control centres")
        total_eligible += len(chosen)
        h1_inj, l1_inj = _injection_payload(h1), _injection_payload(l1)
        selection_inputs.append({
            "gps_start": start,
            "eligible_common_centres_gps": eligible,
            "detectors": {"H1": h1_inj, "L1": l1_inj},
        })

        h1_psd = estimate_per_record_psds([h1])[start]
        l1_psd = estimate_per_record_psds([l1])[start]
        provenance[str(int(start))] = {
            "label": label,
            "role": "independent-record-holdout-control",
            "H1": {
                "file": h1["file"], "sha256": h1["sha256"], "bytes": h1["bytes"],
                "nan_fraction": h1["nan_fraction"], "psd_valid_seconds": h1_psd["valid_seconds"],
            },
            "L1": {
                "file": l1["file"], "sha256": l1["sha256"], "bytes": l1["bytes"],
                "nan_fraction": l1["nan_fraction"], "psd_valid_seconds": l1_psd["valid_seconds"],
            },
            "eligible_common_center_count": len(eligible),
        }

        for index, item in enumerate(chosen, start=1):
            center = float(item["center_gps"])
            window_id = f"holdout-{int(start)}-{index:03d}"
            if not (window_is_valid(h1, center) and window_is_valid(l1, center)):
                raise ValueError(f"{window_id}: selected paired window failed finite/DQ validity")
            maps = {}
            detector_summaries = {}
            for detector, record, psd, injection in (
                ("H1", h1, h1_psd, h1_inj), ("L1", l1, l1_psd, l1_inj)
            ):
                power, times, frequencies = q_transform_map(record, psd, center)
                map_path = work_dir / f"{window_id}__{detector}.npz"
                np.savez_compressed(map_path, power=power, times=times, frequencies=frequencies)
                digest = sha256(map_path)
                qmap_digests.append(digest)
                map_path.unlink()
                maps[detector] = (power, times, frequencies)
                detector_summaries[detector] = {
                    "source_file": record["file"],
                    "source_sha256": record["sha256"],
                    "qmap_file": None,
                    "qmap_sha256": digest,
                    "injection_context": classify_injection_flags(injection, center),
                    "summary": detector_map_summary(power, times, frequencies, center),
                }
            paired_windows.append({
                "window_id": window_id,
                "role": "holdout-control",
                "record_label": label,
                "record_gps_start": start,
                "center_gps": center,
                "H1": detector_summaries["H1"],
                "L1": detector_summaries["L1"],
                "paired_morphology": paired_zero_lag_morphology_from_maps(maps),
            })
        del h1, l1

    if total_eligible != len(paired_windows):
        raise ValueError("eligible-control and processed-window counts differ")
    if len(qmap_digests) != 2 * total_eligible:
        raise ValueError("Q-map digest count does not equal two maps per paired control")
    if any(len(value) != 64 for value in qmap_digests):
        raise ValueError("malformed Q-map SHA-256 digest")

    by_band = {}
    per_record = {}
    for band, benchmark in BENCHMARKS.items():
        values = [
            float(window["paired_morphology"]["band_trace_correlations"][band]["zero_lag"])
            for window in paired_windows
        ]
        by_band[band] = summarize_values(values, benchmark)
    for start in EXPECTED_STARTS:
        windows = [w for w in paired_windows if int(w["record_gps_start"]) == start]
        per_record[str(start)] = {
            "eligible_controls": len(windows),
            "bands": {
                band: summarize_values(
                    [float(w["paired_morphology"]["band_trace_correlations"][band]["zero_lag"]) for w in windows],
                    benchmark,
                )
                for band, benchmark in BENCHMARKS.items()
            },
        }

    injection_strata = {}
    for window in paired_windows:
        h = window["H1"]["injection_context"]["status"]
        l = window["L1"]["injection_context"]["status"]
        key = f"H1:{h}|L1:{l}"
        injection_strata[key] = injection_strata.get(key, 0) + 1

    selection_manifest = build_selection_manifest(
        selection_inputs, count_per_record=None, experiment="EXP-017"
    )
    for record in selection_manifest["records"]:
        key = str(int(record["record_gps_start"]))
        record["source"] = provenance[key]
        record["role"] = "independent-record-holdout-control"
    selection_manifest["source_provenance"] = provenance

    result = {
        "experiment": "EXP-017",
        "status": "completed-descriptive-holdout-analysis",
        "selection_manifest": frozen,
        "analysis_selection_manifest": selection_manifest,
        "source_provenance": provenance,
        "counts": {
            "frozen_source_records": len(records),
            "eligible_paired_controls": total_eligible,
            "paired_windows_processed": len(paired_windows),
            "detector_qmaps": len(qmap_digests),
            "qmap_sha256_digests": len(qmap_digests),
            "unique_qmap_sha256_digests": len(set(qmap_digests)),
        },
        "frozen_event_benchmarks_from_exp016": BENCHMARKS,
        "pooled_zero_lag_benchmark_comparisons": by_band,
        "per_record_zero_lag_comparisons": per_record,
        "cw_injection_status_strata": injection_strata,
        "interpretation": {
            "primary_band": "20-300Hz",
            "primary_event_benchmark": 0.8607,
            "exceedance_fractions_are_descriptive_only": True,
            "p_value_computed": False,
            "false_alarm_probability_computed": False,
            "false_alarm_rate_computed": False,
            "calibrated_significance_claimed": False,
            "detection_claimed": False,
        },
        "paired_windows": paired_windows,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"EXP-017 complete: {len(records)} records, {total_eligible} paired controls, "
        f"{len(qmap_digests)} Q-map digests"
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("data/exp017/selection-manifest.json"))
    parser.add_argument("--data-dir", type=Path, default=Path("data/exp017"))
    parser.add_argument("--output", type=Path, default=Path("exp017-results.json"))
    parser.add_argument("--work-dir", type=Path, default=Path("exp017-qmaps"))
    args = parser.parse_args()
    analyse(args.manifest, args.data_dir, args.output, args.work_dir)


if __name__ == "__main__":
    main()
