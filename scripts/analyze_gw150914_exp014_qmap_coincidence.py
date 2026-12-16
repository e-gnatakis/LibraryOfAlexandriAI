#!/usr/bin/env python3
"""EXP-014: inspect EXP-011 Q-map concentration and paired H1/L1 coincidence."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

BANDS = {"54-55Hz": (54.0, 55.0), "178-180Hz": (178.0, 180.0), "20-300Hz": (20.0, 300.0)}
MAX_LAG_MS = 10.0
TIME_NEIGHBOURHOOD_MS = 10.0
FREQUENCY_NEIGHBOURHOOD_HZ = 1.0


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def longest_true_run(mask: np.ndarray) -> int:
    longest = current = 0
    for value in np.asarray(mask, dtype=bool):
        if value:
            current += 1
            longest = max(longest, current)
        else:
            current = 0
    return longest


def band_trace(power: np.ndarray, frequencies: np.ndarray, low: float, high: float) -> np.ndarray:
    power = np.asarray(power, dtype=np.float64)
    frequencies = np.asarray(frequencies, dtype=np.float64)
    if power.ndim != 2 or power.shape[0] != len(frequencies):
        raise ValueError("power must have shape (frequency, time)")
    mask = (frequencies >= low) & (frequencies <= high)
    if not np.any(mask):
        raise ValueError(f"no Q-map frequency bins in {low}-{high} Hz")
    return np.max(power[mask, :], axis=0)


def trace_summary(trace: np.ndarray, times: np.ndarray, center_gps: float, threshold_fraction: float = 0.5) -> dict:
    trace = np.asarray(trace, dtype=np.float64)
    times = np.asarray(times, dtype=np.float64)
    if trace.ndim != 1 or len(trace) != len(times) or not np.isfinite(trace).all():
        raise ValueError("trace and times must be finite one-dimensional arrays of equal length")
    if len(times) < 2:
        raise ValueError("at least two time samples are required")
    dt = float(np.median(np.diff(times)))
    index = int(np.argmax(trace))
    threshold = float(np.max(trace) * threshold_fraction)
    above = trace >= threshold
    return {
        "maximum": float(trace[index]),
        "median": float(np.median(trace)),
        "maximum_to_median_ratio": float(np.max(trace) / np.median(trace)) if np.median(trace) > 0 else None,
        "time_of_maximum_gps": float(times[index]),
        "time_of_maximum_offset_ms": float((times[index] - center_gps) * 1000.0),
        "threshold_fraction": threshold_fraction,
        "total_duration_above_threshold_ms": float(np.count_nonzero(above) * dt * 1000.0),
        "longest_contiguous_duration_above_threshold_ms": float(longest_true_run(above) * dt * 1000.0),
    }


def best_lag_correlation(first: np.ndarray, second: np.ndarray, dt_seconds: float, max_lag_ms: float = MAX_LAG_MS) -> dict:
    first = np.asarray(first, dtype=np.float64)
    second = np.asarray(second, dtype=np.float64)
    if first.ndim != 1 or second.ndim != 1 or len(first) != len(second) or len(first) < 3:
        raise ValueError("correlation traces must be equal-length one-dimensional arrays")
    max_lag = int(np.floor((max_lag_ms / 1000.0) / dt_seconds + 1e-9))
    values = []
    for lag in range(-max_lag, max_lag + 1):
        if lag < 0:
            a, b = first[-lag:], second[:len(second) + lag]
        elif lag > 0:
            a, b = first[:len(first) - lag], second[lag:]
        else:
            a, b = first, second
        if len(a) < 3 or np.std(a) == 0 or np.std(b) == 0:
            corr = None
        else:
            corr = float(np.corrcoef(a, b)[0, 1])
        values.append({"lag_ms": float(lag * dt_seconds * 1000.0), "correlation": corr})
    valid = [item for item in values if item["correlation"] is not None]
    best = max(valid, key=lambda item: item["correlation"]) if valid else None
    return {"best": best, "all_lags": values}


def counterpart_peak_neighbourhood(
    other_power: np.ndarray, times: np.ndarray, frequencies: np.ndarray, peak: dict
) -> dict:
    time_mask = np.abs(times - peak["gps"]) <= TIME_NEIGHBOURHOOD_MS / 1000.0 + 1e-12
    frequency_mask = np.abs(frequencies - peak["frequency_hz"]) <= FREQUENCY_NEIGHBOURHOOD_HZ + 1e-12
    if not np.any(time_mask) or not np.any(frequency_mask):
        raise ValueError("counterpart neighbourhood has no grid samples")
    local = other_power[np.ix_(frequency_mask, time_mask)]
    value = float(np.max(local))
    global_max = float(np.max(other_power))
    return {
        "counterpart_neighbourhood_maximum": value,
        "counterpart_global_maximum": global_max,
        "fraction_of_counterpart_global_maximum": value / global_max if global_max > 0 else None,
        "time_tolerance_ms": TIME_NEIGHBOURHOOD_MS,
        "frequency_tolerance_hz": FREQUENCY_NEIGHBOURHOOD_HZ,
    }


def load_map(root: Path, item: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    matches = list(root.rglob(item["qmap_file"]))
    if len(matches) != 1:
        raise FileNotFoundError(f"expected exactly one {item['qmap_file']}, found {len(matches)}")
    path = matches[0]
    actual_hash = sha256(path)
    if actual_hash != item["qmap_sha256"]:
        raise ValueError(f"Q-map SHA-256 mismatch for {item['qmap_file']}")
    with np.load(path, allow_pickle=False) as archive:
        power = np.asarray(archive["power"], dtype=np.float64)
        times = np.asarray(archive["times"], dtype=np.float64)
        frequencies = np.asarray(archive["frequencies"], dtype=np.float64)
    if power.shape != (len(frequencies), len(times)) or not np.isfinite(power).all():
        raise ValueError(f"invalid Q-map arrays in {item['qmap_file']}")
    return power, times, frequencies


def analyse(artifact_dir: Path) -> dict:
    summaries_path = artifact_dir / "exp011-results.json"
    if not summaries_path.exists():
        matches = list(artifact_dir.rglob("exp011-results.json"))
        if len(matches) != 1:
            raise FileNotFoundError("EXP-011 result JSON not found uniquely in artifact directory")
        summaries_path = matches[0]
    source = json.loads(summaries_path.read_text(encoding="utf-8"))
    maps = {}
    map_metadata = {}
    for item in source["results"]:
        power, times, frequencies = load_map(artifact_dir, item)
        maps[(item["window"], item["detector"])] = (power, times, frequencies)
        map_metadata[(item["window"], item["detector"])] = item

    paired = {}
    for window in sorted({item["window"] for item in source["results"]}):
        if (window, "H1") not in maps or (window, "L1") not in maps:
            raise ValueError(f"missing detector pair for {window}")
        h_power, h_times, h_freqs = maps[(window, "H1")]
        l_power, l_times, l_freqs = maps[(window, "L1")]
        if not np.array_equal(h_times, l_times) or not np.array_equal(h_freqs, l_freqs):
            raise ValueError(f"H1/L1 grids differ for {window}")
        center = float(map_metadata[(window, "H1")]["center_gps"])
        detector_summary = {}
        for detector, power in (("H1", h_power), ("L1", l_power)):
            global_index = np.unravel_index(int(np.argmax(power)), power.shape)
            peak = {
                "energy": float(power[global_index]),
                "frequency_hz": float(h_freqs[global_index[0]]),
                "gps": float(h_times[global_index[1]]),
            }
            band_summaries = {}
            for band, (low, high) in BANDS.items():
                trace = band_trace(power, h_freqs, low, high)
                band_summaries[band] = trace_summary(trace, h_times, center)
            detector_summary[detector] = {
                "global_peak": peak,
                "global_peak_offset_ms": float((peak["gps"] - center) * 1000.0),
                "bands": band_summaries,
                "source_qmap_sha256": map_metadata[(window, detector)]["qmap_sha256"],
            }
        h_peak = detector_summary["H1"]["global_peak"]
        l_peak = detector_summary["L1"]["global_peak"]
        paired[window] = {
            "center_gps": center,
            "H1": detector_summary["H1"],
            "L1": detector_summary["L1"],
            "L1_peak_in_H1_neighbourhood": counterpart_peak_neighbourhood(h_power, h_times, h_freqs, l_peak),
            "H1_peak_in_L1_neighbourhood": counterpart_peak_neighbourhood(l_power, l_times, l_freqs, h_peak),
            "cross_detector_band_trace_correlations": {},
        }
        for band, (low, high) in BANDS.items():
            h_trace = band_trace(h_power, h_freqs, low, high)
            l_trace = band_trace(l_power, l_freqs, low, high)
            dt = float(np.median(np.diff(h_times)))
            paired[window]["cross_detector_band_trace_correlations"][band] = best_lag_correlation(h_trace, l_trace, dt)

    return {
        "experiment": "EXP-014",
        "title": "Q-map morphology and paired H1/L1 coincidence audit",
        "status": "computed_descriptive_qmap_coincidence",
        "input_experiment": source.get("experiment"),
        "input_result_json_sha256": sha256(summaries_path),
        "input_qmap_count": len(source["results"]),
        "paired_window_count": len(paired),
        "analysis": {
            "bands_hz": BANDS,
            "counterpart_neighbourhood": {"time_ms": TIME_NEIGHBOURHOOD_MS, "frequency_hz": FREQUENCY_NEIGHBOURHOOD_HZ},
            "cross_correlation_lags_ms": [-MAX_LAG_MS, MAX_LAG_MS],
            "duration_threshold": "50 percent of each trace's own maximum",
            "no_significance": "descriptive only; no p-value, FAR, or detection significance",
        },
        "windows": paired,
        "interpretation_limits": [
            "The source windows were selected after earlier exploratory analyses and this is not a blind test.",
            "H1 and L1 use detector-specific PSD whitening; their raw Q energies are not directly comparable.",
            "Counterpart neighbourhood ratios and short-trace correlations are descriptive, not calibrated detection statistics.",
            "A low coincidence score does not rule out an astrophysical signal; a high score does not establish one.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("exp014-results.json"))
    args = parser.parse_args()
    result = analyse(args.artifact_dir)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "qmaps": result["input_qmap_count"],
        "paired_windows": result["paired_window_count"],
        "output": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()
