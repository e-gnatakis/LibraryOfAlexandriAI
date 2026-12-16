#!/usr/bin/env python3
"""EXP-011: targeted, injection-aware Q-map inspection of EXP-010 extreme windows.

This is a descriptive time-frequency morphology study. It does not estimate
significance, remove injections, or alter the pre-registered EXP-010 results.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter

try:
    from .analyze_gw150914_background import (
        CONTEXT_HALF_WIDTH, EVENT_GPS, FREQUENCY_RANGE, Q_RANGE,
        WINDOW_HALF_WIDTH, estimate_per_record_psds, read_long_strain,
        whiten_window, window_is_valid,
    )
except ImportError:
    from analyze_gw150914_background import (
        CONTEXT_HALF_WIDTH, EVENT_GPS, FREQUENCY_RANGE, Q_RANGE,
        WINDOW_HALF_WIDTH, estimate_per_record_psds, read_long_strain,
        whiten_window, window_is_valid,
    )

TARGETS = {
    "event": EVENT_GPS,
    "candidate-1129730048-L1-extreme": 1129732720.0,
    "candidate-1135869952-L1-extreme": 1135873488.0,
}
LOCAL_OFFSETS_SECONDS = (-64.0, -32.0, 32.0, 64.0)
BANDS_HZ = {"narrowband-54-55Hz": (54.0, 55.0), "event-neighbourhood-178-180Hz": (178.0, 180.0), "event-H1-73Hz": (72.0, 74.0)}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def select_local_centres(target_center: float, offsets=LOCAL_OFFSETS_SECONDS) -> list[float]:
    """Return deterministic nearby control centres, excluding the target itself."""
    return [float(target_center + offset) for offset in offsets]


def q_transform_map(record: dict, psd: dict, center_gps: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return the unmodified GWpy Q map and its coordinate arrays."""
    from gwpy.timeseries import TimeSeries

    fs = record["sample_rate_hz"]
    context_start = center_gps - CONTEXT_HALF_WIDTH
    context_stop = center_gps + CONTEXT_HALF_WIDTH
    i0 = int(round((context_start - record["gps_start"]) * fs))
    i1 = int(round((context_stop - record["gps_start"]) * fs))
    raw = record["values"][i0:i1]
    expected = int(2 * CONTEXT_HALF_WIDTH * fs)
    if len(raw) != expected or not np.isfinite(raw).all():
        raise ValueError(f"invalid or incomplete Q-transform context at GPS {center_gps}")
    whitened = whiten_window(raw, fs, psd)
    series = TimeSeries(whitened, sample_rate=fs, t0=context_start)
    target = (center_gps - WINDOW_HALF_WIDTH, center_gps + WINDOW_HALF_WIDTH)
    qmap = series.q_transform(
        qrange=Q_RANGE,
        frange=FREQUENCY_RANGE,
        outseg=target,
        whiten=False,
        norm=False,
        mismatch=0.2,
        tres=0.002,
        fres=1.0,
    )
    power = np.asarray(qmap.value, dtype=np.float64)
    times = np.asarray(qmap.times.value, dtype=np.float64)
    frequencies = np.asarray(qmap.frequencies.value, dtype=np.float64)
    if power.shape == (len(times), len(frequencies)):
        power = power.T
    if power.shape != (len(frequencies), len(times)) or not power.size:
        raise ValueError(f"unexpected Q-map shape {power.shape}")
    if not np.isfinite(power).all():
        raise ValueError("Q-map contains non-finite values")
    return power, times, frequencies


def top_local_peaks(power: np.ndarray, times: np.ndarray, frequencies: np.ndarray, limit: int = 12) -> list[dict]:
    """Extract spatially separated local maxima; never flatten the Q map to one scalar."""
    if power.ndim != 2 or power.shape != (len(frequencies), len(times)):
        raise ValueError("power must have shape (frequency, time)")
    if not np.isfinite(power).all():
        raise ValueError("power must be finite")
    local = maximum_filter(power, size=(5, 5), mode="nearest")
    indices = np.argwhere((power == local) & (power > 0))
    indices = sorted(indices, key=lambda pair: float(power[tuple(pair)]), reverse=True)
    selected: list[tuple[int, int]] = []
    peaks: list[dict] = []
    for fi, ti in indices:
        if any(abs(int(fi) - old_f) < 5 and abs(int(ti) - old_t) < 5 for old_f, old_t in selected):
            continue
        selected.append((int(fi), int(ti)))
        peaks.append({
            "energy": float(power[fi, ti]),
            "frequency_hz": float(frequencies[fi]),
            "gps": float(times[ti]),
        })
        if len(peaks) >= limit:
            break
    return peaks


def summarize_qmap(power: np.ndarray, times: np.ndarray, frequencies: np.ndarray, center_gps: float) -> dict:
    peaks = top_local_peaks(power, times, frequencies)
    band_maxima = {}
    for label, (low, high) in BANDS_HZ.items():
        mask = (frequencies >= low) & (frequencies <= high)
        if not np.any(mask):
            band_maxima[label] = None
            continue
        sub = power[mask, :]
        index = np.unravel_index(int(np.argmax(sub)), sub.shape)
        band_freqs = frequencies[mask]
        band_maxima[label] = {
            "energy": float(sub[index]),
            "frequency_hz": float(band_freqs[index[0]]),
            "gps": float(times[index[1]]),
            "offset_from_center_ms": float((times[index[1]] - center_gps) * 1000.0),
        }
    return {
        "maximum": peaks[0] if peaks else None,
        "top_local_peaks": peaks,
        "band_maxima": band_maxima,
        "map_shape_frequency_by_time": [int(power.shape[0]), int(power.shape[1])],
        "median_energy": float(np.median(power)),
        "p95_energy": float(np.percentile(power, 95)),
        "p99_energy": float(np.percentile(power, 99)),
    }


def injection_context_summary(record: dict, center_gps: float) -> dict:
    quality = record["metadata"]["quality"]
    names = quality["inj_names"]
    masks = quality["inj_mask"]
    first = max(0, int(np.floor(center_gps - CONTEXT_HALF_WIDTH - record["gps_start"])))
    last = min(len(masks), int(np.ceil(center_gps + CONTEXT_HALF_WIDTH - record["gps_start"])))
    selected = masks[first:last]
    flags = {}
    for bit, name in enumerate(names):
        count = int(np.count_nonzero((selected & (1 << bit)) != 0))
        flags[name] = {"set_seconds": count, "total_seconds": len(selected)}
    return {"context_gps": [center_gps - CONTEXT_HALF_WIDTH, center_gps + CONTEXT_HALF_WIDTH], "flags": flags}


def analyse(records: list[tuple[str, Path, Path]], output_dir: Path) -> dict:
    if not records:
        raise ValueError("at least one --record label H1-path L1-path tuple is required")
    loaded = {}
    for label, h1_path, l1_path in records:
        if label in loaded:
            raise ValueError(f"duplicate record label: {label}")
        h1 = read_long_strain(h1_path)
        l1 = read_long_strain(l1_path)
        if h1["metadata"].get("Detector") != "H1" or l1["metadata"].get("Detector") != "L1":
            raise ValueError(f"{label}: detector metadata mismatch")
        if round(h1["gps_start"], 6) != round(l1["gps_start"], 6):
            raise ValueError(f"{label}: H1/L1 GPS starts do not match")
        loaded[label] = {"H1": h1, "L1": l1}

    h1_psds = estimate_per_record_psds([item["H1"] for item in loaded.values()])
    l1_psds = estimate_per_record_psds([item["L1"] for item in loaded.values()])
    output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    exclusions = []
    for target_label, target_center in TARGETS.items():
        source_label = "event" if target_label == "event" else target_label.split("-L1-extreme")[0]
        if source_label not in loaded:
            raise ValueError(f"missing source record {source_label} for target {target_label}")
        h1_record = loaded[source_label]["H1"]
        l1_record = loaded[source_label]["L1"]
        centers = [(target_label, float(target_center), "target")]
        centers.extend(
            (f"{target_label}-local-{int(offset):+d}s", float(center), "local-control")
            for offset, center in zip(LOCAL_OFFSETS_SECONDS, select_local_centres(target_center))
        )
        for window_label, center, role in centers:
            if not (window_is_valid(h1_record, center) and window_is_valid(l1_record, center)):
                exclusions.append({"target": target_label, "window": window_label, "center_gps": center, "reason": "paired H1/L1 finite-sample or DATA/CBC_CAT1/CBC_CAT2 check failed"})
                if role == "target":
                    raise ValueError(f"required target window failed paired validity: {window_label}")
                continue
            for detector, record, psd in (
                ("H1", h1_record, h1_psds[round(h1_record["gps_start"], 6)]),
                ("L1", l1_record, l1_psds[round(l1_record["gps_start"], 6)]),
            ):
                power, times, frequencies = q_transform_map(record, psd, center)
                map_name = f"{window_label}__{detector}.npz".replace("+", "plus").replace("-", "minus")
                map_path = output_dir / map_name
                np.savez_compressed(map_path, power=power, times=times, frequencies=frequencies)
                results.append({
                    "target_group": target_label,
                    "source_record": source_label,
                    "role": role,
                    "window": window_label,
                    "center_gps": center,
                    "detector": detector,
                    "source_file": record["file"],
                    "source_sha256": record["sha256"],
                    "qmap_file": map_name,
                    "qmap_sha256": sha256(map_path),
                    "injection_context": injection_context_summary(record, center),
                    "summary": summarize_qmap(power, times, frequencies, center),
                })

    paired = {}
    for item in results:
        paired.setdefault(item["window"], {})[item["detector"]] = item["summary"]["maximum"]
    paired_summary = {}
    for window, detector_peaks in paired.items():
        if "H1" in detector_peaks and "L1" in detector_peaks:
            h, l = detector_peaks["H1"], detector_peaks["L1"]
            paired_summary[window] = {
                "H1_peak": h, "L1_peak": l,
                "absolute_peak_frequency_difference_hz": abs(h["frequency_hz"] - l["frequency_hz"]),
                "absolute_peak_time_difference_ms": abs(h["gps"] - l["gps"]) * 1000.0,
            }

    return {
        "experiment": "EXP-011",
        "title": "Targeted injection-aware time-frequency inspection of EXP-010 extreme windows",
        "status": "computed_descriptive_qmap_morphology",
        "input_records": {
            label: {
                detector: {"file": record["file"], "gps_start": record["gps_start"], "sha256": record["sha256"], "bytes": record["bytes"]}
                for detector, record in pair.items()
            }
            for label, pair in loaded.items()
        },
        "targets": TARGETS,
        "local_control_offsets_seconds": list(LOCAL_OFFSETS_SECONDS),
        "method": {
            "psd": "detector-specific median of finite, DATA/CBC_CAT1/CBC_CAT2-passing one-second Hann periodograms, estimated separately for each 4096-second source record",
            "q_transform": "GWpy 4.2.0; Q=4–64; 20–300 Hz; 0.002 s time resolution; 1 Hz frequency resolution; same 8 s context and 0.6 s target interval as EXP-010",
            "local_controls": "paired H1/L1 windows at fixed offsets -64, -32, +32, +64 seconds from each target; invalid paired windows are excluded and listed",
            "injection_handling": "No injection removal, notching, line subtraction, or retrospective frequency masking; per-window injection flags are reported",
            "qmap_preservation": "Each full unmodified frequency-by-time Q map is stored as a compressed NPZ with SHA-256; JSON contains local maxima and predeclared band summaries",
        },
        "results": results,
        "paired_detector_peak_summary": paired_summary,
        "excluded_windows": exclusions,
        "interpretation_limits": [
            "This is a targeted descriptive follow-up selected after EXP-010; it is not an independent or blind test.",
            "The local controls are nearby and may be temporally correlated; they are not independent trials.",
            "Per-record PSD normalization prevents raw Q-energy comparisons across source records.",
            "Peak frequency/time coincidence alone does not establish a common physical origin or astrophysical signal.",
            "Hardware-injection conditions remain present where the recorded flags indicate them.",
            "No p-value, false-alarm probability, false-alarm rate, or calibrated detection significance is estimated.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", nargs=3, action="append", metavar=("LABEL", "H1_HDF5", "L1_HDF5"), required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("exp011-qmaps"))
    parser.add_argument("--output", type=Path, default=Path("exp011-results.json"))
    args = parser.parse_args()
    result = analyse([(label, Path(h1), Path(l1)) for label, h1, l1 in args.record], args.output_dir)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "qmaps": len(result["results"]),
        "excluded_windows": len(result["excluded_windows"]),
        "output": str(args.output),
        "output_dir": str(args.output_dir),
    }, indent=2))


if __name__ == "__main__":
    main()
