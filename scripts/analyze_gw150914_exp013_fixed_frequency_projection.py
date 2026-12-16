#!/usr/bin/env python3
"""EXP-013: fixed-frequency coherent projections on EXP-011's exact 0.6 s windows."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

try:
    from .analyze_gw150914_background import CONTEXT_HALF_WIDTH, EVENT_GPS, WINDOW_HALF_WIDTH, read_long_strain, window_is_valid
    from .analyze_gw150914_exp012_line_catalog import parse_weird_comb_lines, validate_reference_catalog
except ImportError:
    from analyze_gw150914_background import CONTEXT_HALF_WIDTH, EVENT_GPS, WINDOW_HALF_WIDTH, read_long_strain, window_is_valid
    from analyze_gw150914_exp012_line_catalog import parse_weird_comb_lines, validate_reference_catalog

TARGETS = {
    "event": ("event", EVENT_GPS),
    "candidate-1129730048-L1-extreme": ("candidate-1129730048", 1129732720.0),
    "candidate-1135869952-L1-extreme": ("candidate-1135869952", 1135873488.0),
}
LOCAL_OFFSETS_SECONDS = (-64.0, -32.0, 32.0, 64.0)
REFERENCE_FREQUENCIES_HZ = {
    "L1_O1_comb_54_1Hz": 54.1,
    "L1_O1_comb_178_7Hz": 178.7,
    "L1_O1_comb_179_2Hz": 179.2,
    "O1_CW_injection_comparison": 52.8083243585,
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def coherent_amplitude(values: np.ndarray, fs: float, frequency_hz: float) -> float:
    """Hann-weighted single-frequency sinusoid amplitude estimate over one fixed window."""
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 1 or not np.isfinite(values).all():
        raise ValueError("projection input must be finite one-dimensional data")
    if frequency_hz <= 0 or frequency_hz >= fs / 2:
        raise ValueError("projection frequency must lie between DC and Nyquist")
    window = np.hanning(len(values))
    weighted_mean = float(np.sum(values * window) / np.sum(window))
    centered = values - weighted_mean
    times = np.arange(len(values), dtype=np.float64) / fs
    coefficient = np.sum(window * centered * np.exp(-2j * np.pi * frequency_hz * times))
    return float(2.0 * abs(coefficient) / np.sum(window))


def template_overlap(fs: float, duration_seconds: float, first_hz: float, second_hz: float) -> float:
    count = int(round(fs * duration_seconds))
    window = np.hanning(count)
    times = np.arange(count, dtype=np.float64) / fs
    first = np.exp(2j * np.pi * first_hz * times)
    second = np.exp(2j * np.pi * second_hz * times)
    return float(abs(np.sum(window * first * np.conjugate(second))) / np.sum(window))


def injection_flags(record: dict, center_gps: float) -> dict:
    quality = record["metadata"]["quality"]
    names, masks = quality["inj_names"], quality["inj_mask"]
    first = max(0, int(np.floor(center_gps - 0.5 - record["gps_start"])))
    last = min(len(masks), int(np.ceil(center_gps + 0.5 - record["gps_start"])))
    selected = masks[first:last]
    return {
        name: {
            "set_seconds": int(np.count_nonzero((selected & (1 << bit)) != 0)),
            "total_seconds": int(len(selected)),
        }
        for bit, name in enumerate(names)
    }


def projection_metrics(values: np.ndarray, fs: float, frequency_hz: float) -> dict:
    main = coherent_amplitude(values, fs, frequency_hz)
    lower = coherent_amplitude(values, fs, frequency_hz - 2.0)
    upper = coherent_amplitude(values, fs, frequency_hz + 2.0)
    sideband_mean = (lower + upper) / 2.0
    return {
        "reference_frequency_hz": float(frequency_hz),
        "coherent_amplitude": main,
        "coherent_power": float(main ** 2),
        "sideband_minus_2hz_amplitude": lower,
        "sideband_plus_2hz_amplitude": upper,
        "mean_sideband_amplitude": float(sideband_mean),
        "line_to_sideband_amplitude_ratio": float(main / sideband_mean) if sideband_mean > 0 else None,
    }


def analyse(records: list[tuple[str, Path, Path]], l1_catalog: Path) -> dict:
    catalog_frequencies = parse_weird_comb_lines(l1_catalog)
    verified = validate_reference_catalog(catalog_frequencies)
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
                start = center - WINDOW_HALF_WIDTH
                i0 = int(round((start - record["gps_start"]) * fs))
                count = int(round(2 * WINDOW_HALF_WIDTH * fs))
                window = record["values"][i0:i0 + count]
                if len(window) != count or not np.isfinite(window).all():
                    raise ValueError(f"invalid 0.6-second target window: {window_label}/{detector}")
                projections = {
                    label: projection_metrics(window, fs, frequency)
                    for label, frequency in REFERENCE_FREQUENCIES_HZ.items()
                }
                results.append({
                    "target_group": target_label,
                    "source_record": source_label,
                    "role": role,
                    "window": window_label,
                    "center_gps": center,
                    "detector": detector,
                    "source_file": record["file"],
                    "source_sha256": record["sha256"],
                    "target_window_gps": [center - WINDOW_HALF_WIDTH, center + WINDOW_HALF_WIDTH],
                    "injection_flags": injection_flags(record, center),
                    "projections": projections,
                })

    comparisons = {}
    for target_label in TARGETS:
        for detector in ("H1", "L1"):
            target = next(x for x in results if x["target_group"] == target_label and x["role"] == "target" and x["detector"] == detector)
            controls = [x for x in results if x["target_group"] == target_label and x["role"] == "local-control" and x["detector"] == detector]
            by_frequency = {}
            for line_label in REFERENCE_FREQUENCIES_HZ:
                target_power = target["projections"][line_label]["coherent_power"]
                control_powers = [x["projections"][line_label]["coherent_power"] for x in controls]
                maximum = max(control_powers) if control_powers else None
                by_frequency[line_label] = {
                    "target_coherent_power": target_power,
                    "local_control_coherent_powers": control_powers,
                    "maximum_local_control": maximum,
                    "target_to_max_local_control_ratio": float(target_power / maximum) if maximum and maximum > 0 else None,
                }
            comparisons[f"{target_label}/{detector}"] = by_frequency

    overlap_178_7_179_2 = template_overlap(4096.0, 0.6, 178.7, 179.2)
    return {
        "experiment": "EXP-013",
        "title": "Same-window fixed-frequency projection cross-check of O1 L1 comb features",
        "status": "computed_descriptive_fixed_frequency_projections",
        "line_catalog": {
            "file": l1_catalog.name,
            "sha256": sha256(l1_catalog),
            "verified_weird_comb_entries_hz": verified,
        },
        "input_records": {
            label: {
                detector: {"file": record["file"], "gps_start": record["gps_start"], "sha256": record["sha256"], "bytes": record["bytes"]}
                for detector, record in pair.items()
            }
            for label, pair in loaded.items()
        },
        "targets": {label: {"source_record": source, "center_gps": center} for label, (source, center) in TARGETS.items()},
        "reference_frequencies_hz": REFERENCE_FREQUENCIES_HZ,
        "method": {
            "window": "same 0.6-second interval as EXP-011 Q-transform target window",
            "projection": "Hann-weighted complex sinusoid projection at each fixed frequency; amplitude estimate 2*abs(weighted complex coefficient)/sum(Hann weights)",
            "sidebands": "fixed +/-2 Hz projections are descriptive local references, not independent noise estimates",
            "frequency_resolution_caveat": "The 178.7 and 179.2 Hz templates are not independently resolved in 0.6 seconds; normalized Hann-weighted template overlap is reported.",
            "no_intervention": "no line notching, subtraction, or injection removal",
        },
        "template_overlap_178_7_vs_179_2": overlap_178_7_179_2,
        "results": results,
        "target_to_local_control_comparisons": comparisons,
        "excluded_windows": excluded,
        "interpretation_limits": [
            "The targets were selected after EXP-010/011/012; this is not a blind test.",
            "A fixed-frequency projection is not a calibrated matched-filter statistic or significance estimate.",
            "The 178.7 and 179.2 Hz templates are highly correlated over 0.6 seconds and cannot be treated as independently resolved.",
            "Sideband projections are descriptive only.",
            "Hardware-injection conditions remain present where flags indicate them.",
            "No p-value, false-alarm probability, false-alarm rate, or calibrated significance is estimated.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", nargs=3, action="append", metavar=("LABEL", "H1_HDF5", "L1_HDF5"), required=True)
    parser.add_argument("--l1-line-catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("exp013-results.json"))
    args = parser.parse_args()
    result = analyse([(label, Path(h1), Path(l1)) for label, h1, l1 in args.record], args.l1_line_catalog)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "contexts": len(result["results"]),
        "excluded_windows": len(result["excluded_windows"]),
        "template_overlap_178_7_vs_179_2": result["template_overlap_178_7_vs_179_2"],
        "output": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()
