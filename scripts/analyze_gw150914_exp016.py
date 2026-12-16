#!/usr/bin/env python3
"""EXP-016: Q-map morphology across every eligible paired control in frozen O1 records."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

try:
    from .analyze_gw150914_background import (
        estimate_per_record_psds, read_long_strain, select_common_controls,
        window_is_valid,
    )
    from .analyze_gw150914_exp011 import q_transform_map
    from .analyze_gw150914_exp014_qmap_coincidence import (
        BANDS, band_trace, best_lag_correlation,
        counterpart_peak_neighbourhood, trace_summary,
    )
    from .prepare_gw150914_exp015_controls import (
        build_selection_manifest, classify_injection_flags, select_evenly_spaced_centres,
    )
except ImportError:
    from analyze_gw150914_background import (
        estimate_per_record_psds, read_long_strain, select_common_controls,
        window_is_valid,
    )
    from analyze_gw150914_exp011 import q_transform_map
    from analyze_gw150914_exp014_qmap_coincidence import (
        BANDS, band_trace, best_lag_correlation,
        counterpart_peak_neighbourhood, trace_summary,
    )
    from prepare_gw150914_exp015_controls import (
        build_selection_manifest, classify_injection_flags, select_evenly_spaced_centres,
    )

EVENT_RECORD_START = 1126256640
EVENT_REFERENCE_GPS = 1126259462.422
GRID_TIME_ATOL_SECONDS = 1e-6
GRID_FREQUENCY_ATOL_HZ = 1e-9
CANDIDATE_STARTS = (
    1127002112, 1127690240, 1129037824, 1129730048, 1130475520,
    1131765760, 1133129728, 1134497792, 1135869952, 1137242112,
)
EXPECTED_STARTS = (EVENT_RECORD_START, *CANDIDATE_STARTS)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def detector_map_summary(power: np.ndarray, times: np.ndarray, frequencies: np.ndarray, center_gps: float) -> dict:
    power = np.asarray(power, dtype=np.float64)
    times = np.asarray(times, dtype=np.float64)
    frequencies = np.asarray(frequencies, dtype=np.float64)
    if power.ndim != 2 or power.shape != (len(frequencies), len(times)):
        raise ValueError("Q-map must have frequency-by-time shape")
    if not power.size or not np.isfinite(power).all():
        raise ValueError("Q-map must be non-empty and finite")
    fi, ti = np.unravel_index(int(np.argmax(power)), power.shape)
    peak = {
        "energy": float(power[fi, ti]),
        "frequency_hz": float(frequencies[fi]),
        "gps": float(times[ti]),
        "offset_from_center_ms": float((times[ti] - center_gps) * 1000.0),
    }
    bands = {}
    for label, (low, high) in BANDS.items():
        trace = band_trace(power, frequencies, low, high)
        index = int(np.argmax(trace))
        freq_mask = (frequencies >= low) & (frequencies <= high)
        sub = power[freq_mask, :]
        local_index = np.unravel_index(int(np.argmax(sub)), sub.shape)
        band_frequencies = frequencies[freq_mask]
        bands[label] = {
            "maximum": float(trace[index]),
            "maximum_frequency_hz": float(band_frequencies[local_index[0]]),
            "maximum_gps": float(times[index]),
            "maximum_offset_ms": float((times[index] - center_gps) * 1000.0),
            "trace": trace_summary(trace, times, center_gps),
        }
    return {
        "global_peak": peak,
        "bands": bands,
        "map_shape_frequency_by_time": [int(power.shape[0]), int(power.shape[1])],
        "median_energy": float(np.median(power)),
        "p95_energy": float(np.percentile(power, 95)),
        "p99_energy": float(np.percentile(power, 99)),
    }


def _matched_axis_indices(
    h1_axis: np.ndarray, l1_axis: np.ndarray, tolerance: float, axis_name: str
) -> tuple[np.ndarray, np.ndarray, float]:
    """Match monotonically increasing coordinates without interpolation."""
    h1_axis = np.asarray(h1_axis, dtype=np.float64)
    l1_axis = np.asarray(l1_axis, dtype=np.float64)
    if h1_axis.ndim != 1 or l1_axis.ndim != 1 or not len(h1_axis) or not len(l1_axis):
        raise ValueError(f"{axis_name} coordinates must be non-empty 1-D arrays")
    if np.any(np.diff(h1_axis) <= 0) or np.any(np.diff(l1_axis) <= 0):
        raise ValueError(f"{axis_name} coordinates must be strictly increasing")
    h_indices, l_indices, differences = [], [], []
    j = 0
    for i, value in enumerate(h1_axis):
        while j < len(l1_axis) and l1_axis[j] < value - tolerance:
            j += 1
        candidates = [k for k in (j - 1, j) if 0 <= k < len(l1_axis)]
        if not candidates:
            continue
        best = min(candidates, key=lambda k: abs(float(l1_axis[k] - value)))
        delta = abs(float(l1_axis[best] - value))
        if delta <= tolerance:
            h_indices.append(i)
            l_indices.append(best)
            differences.append(delta)
            j = best + 1
    if not h_indices:
        raise ValueError(f"no common {axis_name} coordinates within tolerance {tolerance:g}")
    return np.asarray(h_indices, dtype=int), np.asarray(l_indices, dtype=int), float(max(differences))


def paired_morphology_summary(
    h1_power: np.ndarray,
    l1_power: np.ndarray,
    h1_times: np.ndarray,
    l1_times: np.ndarray,
    h1_frequencies: np.ndarray,
    l1_frequencies: np.ndarray,
    center_gps: float,
) -> dict:
    h1_power = np.asarray(h1_power, dtype=np.float64)
    l1_power = np.asarray(l1_power, dtype=np.float64)
    if h1_power.shape != (len(h1_frequencies), len(h1_times)):
        raise ValueError("H1 Q-map dimensions do not match its coordinate arrays")
    if l1_power.shape != (len(l1_frequencies), len(l1_times)):
        raise ValueError("L1 Q-map dimensions do not match its coordinate arrays")
    h_time_idx, l_time_idx, time_grid_max_abs_diff = _matched_axis_indices(
        h1_times, l1_times, GRID_TIME_ATOL_SECONDS, "time"
    )
    h_freq_idx, l_freq_idx, frequency_grid_max_abs_diff = _matched_axis_indices(
        h1_frequencies, l1_frequencies, GRID_FREQUENCY_ATOL_HZ, "frequency"
    )
    time_coverage = len(h_time_idx) / min(len(h1_times), len(l1_times))
    frequency_coverage = len(h_freq_idx) / min(len(h1_frequencies), len(l1_frequencies))
    if time_coverage < 0.95 or frequency_coverage < 0.95:
        raise ValueError(
            "insufficient common H1/L1 Q-map grid coverage: "
            f"time={time_coverage:.3%}, frequency={frequency_coverage:.3%}"
        )
    # Align only bins whose physical coordinates agree within the stated
    # tolerance. Unmatched edge bins are dropped; no interpolation is used.
    h1_power = h1_power[np.ix_(h_freq_idx, h_time_idx)]
    l1_power = l1_power[np.ix_(l_freq_idx, l_time_idx)]
    common_times = h1_times[h_time_idx]
    common_frequencies = h1_frequencies[h_freq_idx]
    dt = float(np.median(np.diff(common_times)))
    correlations = {}
    for label, (low, high) in BANDS.items():
        h_trace = band_trace(h1_power, common_frequencies, low, high)
        l_trace = band_trace(l1_power, common_frequencies, low, high)
        correlations[label] = {
            "zero_lag": best_lag_correlation(h_trace, l_trace, dt, max_lag_ms=0.0)["best"],
            "max_over_plus_minus_10ms": best_lag_correlation(
                h_trace, l_trace, dt, max_lag_ms=10.0
            )["best"],
        }
    h_index = np.unravel_index(int(np.argmax(h1_power)), h1_power.shape)
    l_index = np.unravel_index(int(np.argmax(l1_power)), l1_power.shape)
    h_peak = {
        "gps": float(common_times[h_index[1]]),
        "frequency_hz": float(common_frequencies[h_index[0]]),
    }
    l_peak = {
        "gps": float(common_times[l_index[1]]),
        "frequency_hz": float(common_frequencies[l_index[0]]),
    }
    return {
        "zero_lag_is_primary": True,
        "grid_comparison": {
            "time_max_abs_difference_seconds": time_grid_max_abs_diff,
            "frequency_max_abs_difference_hz": frequency_grid_max_abs_diff,
            "time_tolerance_seconds": GRID_TIME_ATOL_SECONDS,
            "frequency_tolerance_hz": GRID_FREQUENCY_ATOL_HZ,
            "matched_time_bins": int(len(h_time_idx)),
            "matched_frequency_bins": int(len(h_freq_idx)),
            "time_bins_discarded_h1": int(len(h1_times) - len(h_time_idx)),
            "time_bins_discarded_l1": int(len(l1_times) - len(l_time_idx)),
            "frequency_bins_discarded_h1": int(len(h1_frequencies) - len(h_freq_idx)),
            "frequency_bins_discarded_l1": int(len(l1_frequencies) - len(l_freq_idx)),
            "time_coverage_fraction_of_smaller_grid": float(time_coverage),
            "frequency_coverage_fraction_of_smaller_grid": float(frequency_coverage),
            "resampling_performed": False,
            "alignment_method": "monotonic coordinate intersection within tolerance; unmatched edge bins dropped; no interpolation",
        },
        "band_trace_correlations": correlations,
        "L1_peak_neighbourhood_in_H1": counterpart_peak_neighbourhood(
            h1_power, common_times, common_frequencies, l_peak
        ),
        "H1_peak_neighbourhood_in_L1": counterpart_peak_neighbourhood(
            l1_power, common_times, common_frequencies, h_peak
        ),
        "absolute_global_peak_frequency_difference_hz": abs(
            h_peak["frequency_hz"] - l_peak["frequency_hz"]
        ),
        "absolute_global_peak_time_difference_ms": abs(h_peak["gps"] - l_peak["gps"]) * 1000.0,
    }


def paired_morphology_from_maps(maps: dict, center_gps: float) -> dict:
    """Pair detector maps without relying on tuple unpacking argument order."""
    return paired_morphology_summary(
        h1_power=maps["H1"][0],
        l1_power=maps["L1"][0],
        h1_times=maps["H1"][1],
        l1_times=maps["L1"][1],
        h1_frequencies=maps["H1"][2],
        l1_frequencies=maps["L1"][2],
        center_gps=center_gps,
    )


def _injection_payload(record: dict) -> dict:
    quality = record["metadata"]["quality"]
    return {
        "gps_start": float(record["gps_start"]),
        "inj_names": list(quality["inj_names"]),
        "inj_mask": [int(value) for value in quality["inj_mask"]],
    }


def analyse(records: list[tuple[str, Path, Path]], output_dir: Path, *, controls_per_record: int | None = None, experiment: str = "EXP-016", save_qmaps: bool = False) -> dict:
    if len(records) != 11:
        raise ValueError(f"expected exactly 11 frozen source records; received {len(records)}")
    labels = [label for label, _, _ in records]
    if len(set(labels)) != len(labels):
        raise ValueError("source record labels must be unique")

    output_dir.mkdir(parents=True, exist_ok=True)
    selection_inputs = []
    provenance = {}
    paired_windows = []
    qmap_count = 0
    seen_starts = set()

    for label, h1_path, l1_path in records:
        h1 = read_long_strain(h1_path)
        l1 = read_long_strain(l1_path)
        if h1["metadata"].get("Detector") != "H1" or l1["metadata"].get("Detector") != "L1":
            raise ValueError(f"{label}: detector metadata mismatch")
        start = round(float(h1["gps_start"]), 6)
        if start != round(float(l1["gps_start"]), 6):
            raise ValueError(f"{label}: H1/L1 source GPS starts differ")
        if start not in EXPECTED_STARTS or start in seen_starts:
            raise ValueError(f"{label}: unexpected or duplicate source GPS start {start}")
        seen_starts.add(start)

        common = select_common_controls([h1], [l1], max_controls_per_record=128)
        eligible = sorted(float(item[2]) for item in common)
        chosen = select_evenly_spaced_centres(eligible, controls_per_record)
        h1_inj = _injection_payload(h1)
        l1_inj = _injection_payload(l1)
        selection_inputs.append({
            "gps_start": start,
            "eligible_common_centres_gps": eligible,
            "detectors": {"H1": h1_inj, "L1": l1_inj},
        })

        provenance[str(int(start))] = {
            "label": label,
            "role": "event-reference-record" if int(start) == EVENT_RECORD_START else "candidate-control-record",
            "H1": {"file": h1["file"], "sha256": h1["sha256"], "bytes": h1["bytes"], "nan_fraction": h1["nan_fraction"]},
            "L1": {"file": l1["file"], "sha256": l1["sha256"], "bytes": l1["bytes"], "nan_fraction": l1["nan_fraction"]},
            "eligible_common_center_count": len(eligible),
            "H1_psd_valid_seconds": None,
            "L1_psd_valid_seconds": None,
        }

        h1_psd = estimate_per_record_psds([h1])[start]
        l1_psd = estimate_per_record_psds([l1])[start]
        provenance[str(int(start))]["H1_psd_valid_seconds"] = h1_psd["valid_seconds"]
        provenance[str(int(start))]["L1_psd_valid_seconds"] = l1_psd["valid_seconds"]

        windows = [
            (f"control-{int(start)}-{index:02d}", item["center_gps"], "control")
            for index, item in enumerate(chosen, start=1)
        ]
        if int(start) == EVENT_RECORD_START:
            windows.append(("event-reference", EVENT_REFERENCE_GPS, "event-reference"))
        for window_id, center, role in windows:
            if not (window_is_valid(h1, center) and window_is_valid(l1, center)):
                raise ValueError(f"{window_id}: selected paired window failed the finite/DQ validity checks")
            maps = {}
            detector_summaries = {}
            for detector, record, psd in (("H1", h1, h1_psd), ("L1", l1, l1_psd)):
                power, times, frequencies = q_transform_map(record, psd, center)
                map_path = output_dir / f"{window_id}__{detector}.npz"
                np.savez_compressed(map_path, power=power, times=times, frequencies=frequencies)
                map_digest = sha256(map_path)
                if not save_qmaps:
                    map_path.unlink()
                maps[detector] = (power, times, frequencies)
                detector_summaries[detector] = {
                    "source_file": record["file"],
                    "source_sha256": record["sha256"],
                    "qmap_file": map_path.name if save_qmaps else None,
                    "qmap_sha256": map_digest,
                    "injection_context": classify_injection_flags(
                        h1_inj if detector == "H1" else l1_inj, center
                    ),
                    "summary": detector_map_summary(power, times, frequencies, center),
                }
                qmap_count += 1
            paired = paired_morphology_from_maps(maps, center)
            paired_windows.append({
                "window_id": window_id,
                "role": role,
                "record_label": label,
                "record_gps_start": start,
                "center_gps": float(center),
                "H1": detector_summaries["H1"],
                "L1": detector_summaries["L1"],
                "paired_morphology": paired,
            })
        del h1, l1

    missing = sorted(set(EXPECTED_STARTS) - seen_starts)
    if missing:
        raise ValueError(f"missing frozen source records: {missing}")

    manifest = build_selection_manifest(selection_inputs, count_per_record=controls_per_record, experiment=experiment)
    for item in manifest["records"]:
        key = str(int(item["record_gps_start"]))
        item["source"] = provenance[key]
        item["role"] = provenance[key]["role"]
    manifest["event_reference_target"] = {
        "center_gps": EVENT_REFERENCE_GPS,
        "record_gps_start": EVENT_RECORD_START,
        "role": "separate-reference-observation-not-included-in-control-count",
    }
    manifest["source_provenance"] = provenance

    expected_controls = sum(len(item["eligible_common_centres_gps"]) if controls_per_record is None else controls_per_record for item in selection_inputs)
    expected_windows = expected_controls + 1
    if len(paired_windows) != expected_windows or qmap_count != 2 * expected_windows:
        raise ValueError(
            f"expected {expected_windows} paired windows / {2 * expected_windows} Q maps; got {len(paired_windows)} / {qmap_count}"
        )
    return {
        "experiment": experiment,
        "title": ("Full eligible O1 cross-detector Q-map morphology census" if experiment == "EXP-016" else "Larger O1 cross-detector Q-map morphology control study"),
        "status": "computed_descriptive_cross_detector_morphology",
        "selection_manifest": manifest,
        "method": {
            "source": "official GWOSC O1 H1/L1 4 kHz, 4096-second strain files",
            "psd": "detector-specific median of finite, DATA/CBC_CAT1/CBC_CAT2-passing one-second Hann periodograms, estimated separately for each source record",
            "q_transform": "GWpy 4.2.0; Q=4–64; 20–300 Hz; 0.002 s time resolution; 1 Hz frequency resolution; 8 s context; 0.6 s target",
            "selection": ("all eligible common paired-control centres from each of 11 frozen source records; event reference target separately included" if controls_per_record is None else f"{controls_per_record} evenly spaced GPS-order centres from all valid common paired controls in each of 11 source records; event reference target separately included"),
            "injection": "all NO_*_HW_INJ flags reported per detector over the full 8 s context; no notching, subtraction, or removal",
            "primary_alignment_measure": "zero-lag Pearson correlation of H1/L1 maximum-power band traces",
            "secondary_alignment_measure": "maximum Pearson correlation over ±10 ms; selected lag reported",
            "bands_hz": BANDS,
            "map_storage": ("compressed NPZ Q maps hashed during computation but not retained; summary JSON preserves hashes; exact H1/L1 grids required" if not save_qmaps else "full compressed NPZ Q maps with SHA-256; exact H1/L1 grids required"),
        },
        "source_record_count": 11,
        "paired_control_window_count": expected_controls,
        "event_reference_window_count": 1,
        "paired_window_count_including_event_reference": len(paired_windows),
        "qmap_count": qmap_count,
        "windows": paired_windows,
        "interpretation_limits": [
            "The ten candidate records were selected by EXP-006's deterministic metadata heuristic and are not a random sample of all O1.",
            "Controls are drawn from preselected O1 records; temporal dependence within a source record remains possible.",
            "The frequency bands were informed by EXP-011 through EXP-014; this is not a blind independent confirmation.",
            "Per-record detector-specific PSD normalization prevents raw Q energies from being pooled across detectors or records.",
            "Zero-lag correlation is the primary descriptive measure; the ±10 ms maximum is secondary and includes a lag-selection effect.",
            "No p-value, false-alarm probability, false-alarm rate, calibrated significance, or detection claim is produced.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", nargs=3, action="append", metavar=("LABEL", "H1_HDF5", "L1_HDF5"), required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("exp016-qmaps"))
    parser.add_argument("--output", type=Path, default=Path("exp016-results.json"))
    args = parser.parse_args()
    result = analyse([(label, Path(h1), Path(l1)) for label, h1, l1 in args.record], args.output_dir)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "source_records": result["source_record_count"],
        "paired_controls": result["paired_control_window_count"],
        "event_reference": result["event_reference_window_count"],
        "paired_windows": result["paired_window_count_including_event_reference"],
        "qmaps": result["qmap_count"],
        "output": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()
