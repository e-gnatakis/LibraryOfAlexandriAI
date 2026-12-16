#!/usr/bin/env python3
"""EXP-012: time-resolved spectral comparison with official O1 L1 comb lines."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.signal import periodogram

try:
    from .analyze_gw150914_background import (
        CONTEXT_HALF_WIDTH, EVENT_GPS, FS, read_long_strain, window_is_valid,
    )
except ImportError:
    from analyze_gw150914_background import (
        CONTEXT_HALF_WIDTH, EVENT_GPS, FS, read_long_strain, window_is_valid,
    )

TARGETS = {
    "event": ("event", EVENT_GPS),
    "candidate-1129730048-L1-extreme": ("candidate-1129730048", 1129732720.0),
    "candidate-1135869952-L1-extreme": ("candidate-1135869952", 1135873488.0),
}
LOCAL_OFFSETS_SECONDS = (-64.0, -32.0, 32.0, 64.0)
REFERENCE_LINES_HZ = {
    "L1_O1_comb_54_1Hz": 54.1,
    "L1_O1_comb_178_7Hz": 178.7,
    "L1_O1_comb_179_2Hz": 179.2,
    "O1_CW_injection_comparison": 52.8083243585,
}
TIME_BANDS_HZ = {
    "L1_comb_54Hz": (53.1, 55.1),
    "L1_comb_178_179Hz": (177.7, 180.2),
    "O1_CW_injection_comparison": (51.8, 53.8),
}
EXPECTED_WEIRD_COMB_LINES = (54.1, 178.7, 179.2)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_weird_comb_lines(path: Path) -> list[float]:
    """Parse the official L1 line catalog's entries explicitly marked as weird-comb lines."""
    frequencies = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("%"):
            continue
        data, _, comment = raw.partition("%")
        fields = data.split()
        if len(fields) >= 7 and "Line in the weird comb" in comment:
            try:
                frequencies.append(float(fields[0]))
            except ValueError:
                continue
    return frequencies


def validate_reference_catalog(frequencies: list[float], expected=EXPECTED_WEIRD_COMB_LINES) -> dict:
    matched = {}
    for value in expected:
        candidates = [item for item in frequencies if abs(item - value) < 1e-8]
        if len(candidates) != 1:
            raise ValueError(f"expected exactly one weird-comb catalog entry at {value} Hz; found {len(candidates)}")
        matched[str(value)] = candidates[0]
    return matched


def spectrum_at_references(values: np.ndarray, fs: float, references=REFERENCE_LINES_HZ) -> dict:
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 1 or not np.isfinite(values).all():
        raise ValueError("periodogram input must be finite one-dimensional data")
    freqs, power = periodogram(values, fs=fs, window="hann", detrend="constant", scaling="density")
    df = float(freqs[1] - freqs[0])
    result = {}
    for label, target in references.items():
        nearest = int(np.argmin(np.abs(freqs - target)))
        local = np.flatnonzero(np.abs(freqs - target) <= 0.25 + 1e-12)
        if not len(local):
            local = np.array([nearest])
        peak_index = int(local[np.argmax(power[local])])
        band = np.flatnonzero(np.abs(freqs - target) <= 0.5 + 1e-12)
        result[label] = {
            "reference_frequency_hz": float(target),
            "nearest_bin_frequency_hz": float(freqs[nearest]),
            "nearest_bin_psd": float(power[nearest]),
            "local_peak_frequency_hz": float(freqs[peak_index]),
            "local_peak_psd": float(power[peak_index]),
            "local_peak_offset_hz": float(freqs[peak_index] - target),
            "integrated_band_power": float(np.sum(power[band]) * df),
            "frequency_resolution_hz": df,
        }
    return result


def sliding_band_envelopes(values: np.ndarray, fs: float, context_start_gps: float, hop_seconds: float = 0.25) -> dict:
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 1 or not np.isfinite(values).all():
        raise ValueError("envelope input must be finite one-dimensional data")
    window_samples = int(round(fs))
    hop_samples = int(round(fs * hop_seconds))
    if len(values) < window_samples or hop_samples <= 0:
        raise ValueError("insufficient data or invalid hop")
    result = {}
    for label, (low, high) in TIME_BANDS_HZ.items():
        times = []
        powers = []
        for start in range(0, len(values) - window_samples + 1, hop_samples):
            segment = values[start:start + window_samples]
            freqs, psd = periodogram(
                segment, fs=fs, window="hann", detrend="constant", scaling="density"
            )
            mask = (freqs >= low) & (freqs <= high)
            times.append(context_start_gps + (start + window_samples / 2) / fs)
            powers.append(float(np.sum(psd[mask]) * (freqs[1] - freqs[0])))
        array = np.asarray(powers, dtype=np.float64)
        maximum_index = int(np.argmax(array))
        median = float(np.median(array))
        result[label] = {
            "band_hz": [float(low), float(high)],
            "times_gps": [float(x) for x in times],
            "band_power": [float(x) for x in powers],
            "maximum": float(array[maximum_index]),
            "median": median,
            "maximum_to_median_ratio": float(array[maximum_index] / median) if median > 0 else None,
            "time_of_maximum_gps": float(times[maximum_index]),
        }
    return result


def injection_flags(record: dict, center_gps: float) -> dict:
    quality = record["metadata"]["quality"]
    names, masks = quality["inj_names"], quality["inj_mask"]
    first = max(0, int(np.floor(center_gps - CONTEXT_HALF_WIDTH - record["gps_start"])))
    last = min(len(masks), int(np.ceil(center_gps + CONTEXT_HALF_WIDTH - record["gps_start"])))
    chosen = masks[first:last]
    return {
        name: {
            "set_seconds": int(np.count_nonzero((chosen & (1 << bit)) != 0)),
            "total_seconds": int(len(chosen)),
        }
        for bit, name in enumerate(names)
    }


def analyse(records: list[tuple[str, Path, Path]], l1_catalog: Path, h1_catalog: Path) -> dict:
    parsed = parse_weird_comb_lines(l1_catalog)
    verified_lines = validate_reference_catalog(parsed)
    loaded = {}
    for label, h1_path, l1_path in records:
        if label in loaded:
            raise ValueError(f"duplicate record label: {label}")
        h1, l1 = read_long_strain(h1_path), read_long_strain(l1_path)
        if h1["metadata"].get("Detector") != "H1" or l1["metadata"].get("Detector") != "L1":
            raise ValueError(f"{label}: detector metadata mismatch")
        if round(h1["gps_start"], 6) != round(l1["gps_start"], 6):
            raise ValueError(f"{label}: H1/L1 GPS starts do not match")
        loaded[label] = {"H1": h1, "L1": l1}

    results, excluded = [], []
    for target_label, (source_label, target_center) in TARGETS.items():
        if source_label not in loaded:
            raise ValueError(f"missing source record {source_label}")
        centers = [(target_label, float(target_center), "target")]
        centers.extend(
            (f"{target_label}-local-{int(offset):+d}s", float(target_center + offset), "local-control")
            for offset in LOCAL_OFFSETS_SECONDS
        )
        for window_label, center, role in centers:
            pair = loaded[source_label]
            if not (window_is_valid(pair["H1"], center) and window_is_valid(pair["L1"], center)):
                excluded.append({"window": window_label, "center_gps": center, "reason": "paired DQ/finite-context check failed"})
                if role == "target":
                    raise ValueError(f"target window failed paired validity: {window_label}")
                continue
            for detector in ("H1", "L1"):
                record = pair[detector]
                fs = int(record["sample_rate_hz"])
                start = center - CONTEXT_HALF_WIDTH
                i0 = int(round((start - record["gps_start"]) * fs))
                i1 = i0 + int(2 * CONTEXT_HALF_WIDTH * fs)
                context = record["values"][i0:i1]
                if len(context) != int(2 * CONTEXT_HALF_WIDTH * fs) or not np.isfinite(context).all():
                    raise ValueError(f"incomplete context in {window_label}/{detector}")
                full_spectrum = spectrum_at_references(context, fs)
                envelopes = sliding_band_envelopes(context, fs, start)
                results.append({
                    "target_group": target_label,
                    "source_record": source_label,
                    "role": role,
                    "window": window_label,
                    "center_gps": center,
                    "detector": detector,
                    "source_file": record["file"],
                    "source_sha256": record["sha256"],
                    "context_gps": [start, center + CONTEXT_HALF_WIDTH],
                    "eight_second_spectrum": full_spectrum,
                    "sliding_one_second_envelopes": envelopes,
                    "injection_flags": injection_flags(record, center),
                })

    local_comparisons = {}
    for target_label in TARGETS:
        for detector in ("H1", "L1"):
            target = next(x for x in results if x["target_group"] == target_label and x["role"] == "target" and x["detector"] == detector)
            controls = [x for x in results if x["target_group"] == target_label and x["role"] == "local-control" and x["detector"] == detector]
            by_line = {}
            for line_label in REFERENCE_LINES_HZ:
                target_power = target["eight_second_spectrum"][line_label]["integrated_band_power"]
                control_values = [x["eight_second_spectrum"][line_label]["integrated_band_power"] for x in controls]
                maximum = max(control_values) if control_values else None
                by_line[line_label] = {
                    "target_integrated_band_power": target_power,
                    "local_control_integrated_band_powers": control_values,
                    "maximum_local_control": maximum,
                    "target_to_max_local_control_ratio": float(target_power / maximum) if maximum and maximum > 0 else None,
                }
            local_comparisons[f"{target_label}/{detector}"] = by_line

    return {
        "experiment": "EXP-012",
        "title": "Time-resolved spectral cross-check of O1 L1 comb-line frequencies",
        "status": "computed_descriptive_spectral_comparison",
        "line_catalogs": {
            "L1": {"file": l1_catalog.name, "sha256": sha256(l1_catalog), "verified_weird_comb_entries_hz": parsed, "required_entries_verified_hz": verified_lines},
            "H1": {"file": h1_catalog.name, "sha256": sha256(h1_catalog)},
        },
        "input_records": {
            label: {
                detector: {"file": rec["file"], "gps_start": rec["gps_start"], "sha256": rec["sha256"], "bytes": rec["bytes"]}
                for detector, rec in pair.items()
            }
            for label, pair in loaded.items()
        },
        "targets": {label: {"source_record": source, "center_gps": center} for label, (source, center) in TARGETS.items()},
        "reference_lines_hz": REFERENCE_LINES_HZ,
        "method": {
            "eight_second_periodogram": "unwhitened Hann periodogram; 0.125 Hz frequency-bin spacing; nearest-bin, local-peak, and integrated-band measures",
            "time_envelope": "sliding one-second Hann periodograms at 0.25-second hops; integrated band power over fixed bands",
            "local_controls": "paired windows at -64, -32, +32, +64 seconds in the same source record",
            "no_intervention": "no notching, line subtraction, injection removal, or retrospective frequency masking",
        },
        "results": results,
        "target_to_local_control_comparisons": local_comparisons,
        "excluded_windows": excluded,
        "interpretation_limits": [
            "The targets were selected after EXP-010/011 and this is not a blind test.",
            "A frequency match to a line catalog does not prove that the time-local peak was caused by that line.",
            "The O1 CW injection flag indicates the injection condition, not the identity of a particular spectral feature.",
            "Nearby controls may be temporally correlated; these comparisons are descriptive.",
            "No p-value, false-alarm probability, false-alarm rate, or calibrated significance is estimated.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", nargs=3, action="append", metavar=("LABEL", "H1_HDF5", "L1_HDF5"), required=True)
    parser.add_argument("--l1-line-catalog", type=Path, required=True)
    parser.add_argument("--h1-line-catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("exp012-results.json"))
    args = parser.parse_args()
    result = analyse(
        [(label, Path(h1), Path(l1)) for label, h1, l1 in args.record],
        args.l1_line_catalog, args.h1_line_catalog,
    )
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "contexts": len(result["results"]),
        "excluded_windows": len(result["excluded_windows"]),
        "catalog_entries_verified": len(result["line_catalogs"]["L1"]["required_entries_verified_hz"]),
        "output": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()
