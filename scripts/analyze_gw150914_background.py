#!/usr/bin/env python3
"""Long-baseline, quality-aware GW150914 Q-transform background comparison.

This is a descriptive time-frequency background study, not a matched-filter
search, false-alarm-rate calculation, or independent detection.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np
from scipy.signal import periodogram

GPS_START = 1126256640.0
EVENT_GPS = 1126259462.422
REFERENCE_START = 1126259447.0
REFERENCE_SHA256 = {
    "H1": "c5ea87beced5094b56b4d694f3a36e6d59f74d3a46e546b980a6a199d1f252a9",
    "L1": "9d65bde82f7ec035bea4c02228bce4acb3dcaae774c047edce71ef2ad64f1cc4",
}
FS = 4096.0
DURATION = 4096.0
CONTEXT_HALF_WIDTH = 4.0
WINDOW_HALF_WIDTH = 0.30
CONTROL_SPACING = 32.0
CONTROL_FIRST_CENTER = 16.0
CONTROL_CANDIDATES = 128
EVENT_EXCLUSION = 16.0
REQUIRED_DQ = ("DATA", "CBC_CAT1", "CBC_CAT2")
Q_RANGE = (4.0, 64.0)
FREQUENCY_RANGE = (20.0, 300.0)


def _decode(value):
    if isinstance(value, bytes):
        return value.decode()
    if isinstance(value, np.ndarray):
        if value.ndim == 0:
            return _decode(value.item())
        return [_decode(item) for item in value.tolist()]
    if isinstance(value, np.generic):
        return _decode(value.item())
    return value


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_long_strain(path: Path) -> dict:
    with h5py.File(path, "r") as handle:
        dataset = handle["strain/Strain"]
        values = np.asarray(dataset[...], dtype=np.float64)
        gps_start = float(dataset.attrs["Xstart"])
        fs = 1.0 / float(dataset.attrs["Xspacing"])
        meta = {}
        if "meta" in handle:
            for key in ("Detector", "GPSstart", "Duration", "UTCstart"):
                if key in handle["meta"]:
                    meta[key] = _decode(handle["meta"][key][()])
        quality = {}
        if "quality/simple/DQmask" in handle and "quality/simple/DQShortnames" in handle:
            quality["dq_names"] = [_decode(x) for x in handle["quality/simple/DQShortnames"][()]]
            quality["dq_mask"] = np.asarray(handle["quality/simple/DQmask"][...], dtype=np.uint32)
        if "quality/injections/Injmask" in handle and "quality/injections/InjShortnames" in handle:
            quality["inj_names"] = [_decode(x) for x in handle["quality/injections/InjShortnames"][()]]
            quality["inj_mask"] = np.asarray(handle["quality/injections/Injmask"][...], dtype=np.uint32)
        meta["quality"] = quality
    if values.ndim != 1 or len(values) != int(DURATION * FS):
        raise ValueError(f"{path}: expected exactly {int(DURATION * FS)} strain samples")
    if not np.isclose(fs, FS, atol=1e-9):
        raise ValueError(f"{path}: unexpected sample rate ({fs})")
    if not quality.get("dq_names") or len(quality.get("dq_mask", [])) != int(DURATION):
        raise ValueError(f"{path}: missing or malformed 1 Hz data-quality mask")
    if not quality.get("inj_names") or len(quality.get("inj_mask", [])) != int(DURATION):
        raise ValueError(f"{path}: missing or malformed 1 Hz injection mask")
    return {
        "values": values,
        "file": path.name,
        "gps_start": gps_start,
        "sample_rate_hz": fs,
        "metadata": meta,
        "sha256": sha256(path),
        "bytes": path.stat().st_size,
        "nan_fraction": float(np.mean(~np.isfinite(values))),
    }


def compare_segments(long_segment: np.ndarray, reference_segment: np.ndarray) -> dict:
    """Compare two same-rate, same-epoch strain excerpts without assuming equality."""
    long_segment = np.asarray(long_segment, dtype=np.float64)
    reference_segment = np.asarray(reference_segment, dtype=np.float64)
    if long_segment.ndim != 1 or reference_segment.ndim != 1 or long_segment.shape != reference_segment.shape:
        raise ValueError("overlapping strain excerpts must be equal-length one-dimensional arrays")
    if not np.isfinite(long_segment).all() or not np.isfinite(reference_segment).all():
        raise ValueError("overlapping strain excerpts must contain only finite samples")
    difference = long_segment - reference_segment
    reference_rms = float(np.sqrt(np.mean(reference_segment ** 2)))
    difference_rms = float(np.sqrt(np.mean(difference ** 2)))
    if np.std(long_segment) == 0 or np.std(reference_segment) == 0:
        correlation = None
    else:
        correlation = float(np.corrcoef(long_segment, reference_segment)[0, 1])
    return {
        "samples": int(len(long_segment)),
        "exact_match": bool(np.array_equal(long_segment, reference_segment)),
        "correlation": correlation,
        "relative_rms_difference": float(difference_rms / max(reference_rms, np.finfo(float).tiny)),
        "max_absolute_difference": float(np.max(np.abs(difference))),
    }


def compare_reference_segment(long_record: dict, reference_path: Path, detector: str) -> dict:
    if detector not in REFERENCE_SHA256:
        raise ValueError(f"unknown detector: {detector}")
    reference_hash = sha256(reference_path)
    if reference_hash != REFERENCE_SHA256[detector]:
        raise ValueError(f"{detector} 32-second reference SHA-256 mismatch: {reference_hash}")
    with h5py.File(reference_path, "r") as handle:
        dataset = handle["strain/Strain"]
        values = np.asarray(dataset[...], dtype=np.float64)
        start = float(dataset.attrs["Xstart"])
        fs = 1.0 / float(dataset.attrs["Xspacing"])
    if not np.isclose(start, REFERENCE_START, atol=1e-6) or not np.isclose(fs, FS, atol=1e-9):
        raise ValueError(f"{detector} reference has unexpected epoch or sample rate")
    if len(values) != int(32 * FS):
        raise ValueError(f"{detector} reference is not exactly 32 seconds")
    offset = int(round((start - long_record["gps_start"]) * fs))
    excerpt = long_record["values"][offset:offset + len(values)]
    if len(excerpt) != len(values):
        raise ValueError(f"{detector} long-record excerpt does not cover the reference interval")
    return {
        "reference_file": reference_path.name,
        "reference_sha256": reference_hash,
        "reference_gps_start": start,
        "long_record_gps_start": long_record["gps_start"],
        "comparison": compare_segments(excerpt, values),
        "interpretation_warning": "This compares overlapping strain samples; it does not establish that the full 4096-second and 32-second releases are otherwise identical.",
    }


def dq_passes(meta: dict, start_gps: float, stop_gps: float, gps_start: float = GPS_START) -> bool:
    quality = meta["quality"]
    names = quality["dq_names"]
    masks = quality["dq_mask"]
    if any(name not in names for name in REQUIRED_DQ):
        return False
    first = max(0, int(np.floor(start_gps - gps_start)))
    last = min(len(masks), int(np.ceil(stop_gps - gps_start)))
    if first >= last:
        return False
    for name in REQUIRED_DQ:
        bit = names.index(name)
        if not np.all((masks[first:last] & (1 << bit)) != 0):
            return False
    return True


def window_is_valid(record: dict, center_gps: float) -> bool:
    start = center_gps - CONTEXT_HALF_WIDTH
    stop = center_gps + CONTEXT_HALF_WIDTH
    if not dq_passes(record["metadata"], start, stop, gps_start=record["gps_start"]):
        return False
    values = record["values"]
    i0 = int(round((start - record["gps_start"]) * record["sample_rate_hz"]))
    i1 = int(round((stop - record["gps_start"]) * record["sample_rate_hz"]))
    return i0 >= 0 and i1 <= len(values) and np.isfinite(values[i0:i1]).all()


def _as_records(records) -> list[dict]:
    return [records] if isinstance(records, dict) else list(records)


def select_common_controls(
    h1_records,
    l1_records,
    max_controls_per_record: int = CONTROL_CANDIDATES,
) -> list[tuple[dict, dict, float]]:
    h1_records = _as_records(h1_records)
    l1_records = _as_records(l1_records)
    h1_by_start = {round(item["gps_start"], 6): item for item in h1_records}
    l1_by_start = {round(item["gps_start"], 6): item for item in l1_records}
    common_starts = sorted(set(h1_by_start) & set(l1_by_start))
    if not common_starts:
        raise ValueError("H1 and L1 have no matching GPS file intervals")
    selected = []
    for file_start in common_starts:
        h1_record = h1_by_start[file_start]
        l1_record = l1_by_start[file_start]
        count_for_record = 0
        for index in range(CONTROL_CANDIDATES):
            center = file_start + CONTROL_FIRST_CENTER + CONTROL_SPACING * index
            if abs(center - EVENT_GPS) <= EVENT_EXCLUSION:
                continue
            if window_is_valid(h1_record, center) and window_is_valid(l1_record, center):
                selected.append((h1_record, l1_record, center))
                count_for_record += 1
            if count_for_record >= max_controls_per_record:
                break
    return selected


def estimate_global_psd(records) -> dict:
    """Median PSD across valid one-second segments from all supplied records."""
    records = _as_records(records)
    spectra = []
    frequencies = None
    for record in records:
        values = record["values"]
        fs = int(record["sample_rate_hz"])
        quality = record["metadata"]["quality"]
        names = quality["dq_names"]
        masks = quality["dq_mask"]
        if any(name not in names for name in REQUIRED_DQ):
            raise ValueError(f"{record['file']}: required DQ flags are absent")
        bits = [names.index(name) for name in REQUIRED_DQ]
        for second, mask in enumerate(masks):
            if not all((int(mask) & (1 << bit)) != 0 for bit in bits):
                continue
            segment = values[second * fs:(second + 1) * fs]
            if len(segment) != fs or not np.isfinite(segment).all():
                continue
            frequencies, power = periodogram(
                segment, fs=fs, window="hann", detrend="constant", scaling="density"
            )
            spectra.append(power)
    if len(spectra) < 500:
        raise ValueError(f"only {len(spectra)} valid one-second PSD segments")
    psd = np.median(np.asarray(spectra, dtype=np.float64), axis=0)
    if not np.isfinite(psd).all() or np.any(psd <= 0):
        raise ValueError("global median PSD is non-finite or non-positive")
    return {
        "frequencies_hz": frequencies,
        "power": psd,
        "valid_seconds": len(spectra),
        "records": len(records),
        "method": "median of one-second Hann periodograms from finite, DQ-passing seconds across all supplied records",
    }


def estimate_per_record_psds(records) -> dict:
    """Estimate a detector-specific PSD from each source record independently."""
    records = _as_records(records)
    starts = [round(float(record["gps_start"]), 6) for record in records]
    if len(starts) != len(set(starts)):
        raise ValueError("per-record PSD input contains duplicate GPS start times")
    return {
        start: estimate_global_psd([record])
        for start, record in zip(starts, records)
    }


def whiten_window(values: np.ndarray, fs: float, psd: dict) -> np.ndarray:
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 1 or not np.isfinite(values).all():
        raise ValueError("whitening input must be finite one-dimensional data")
    frequencies = np.fft.rfftfreq(len(values), d=1.0 / fs)
    interpolated = np.interp(frequencies, psd["frequencies_hz"], psd["power"])
    floor = max(float(np.max(interpolated)) * 1e-12, np.finfo(float).tiny)
    spectrum = np.fft.rfft(values - np.mean(values))
    whitened = np.fft.irfft(spectrum / np.sqrt(np.maximum(interpolated, floor)), n=len(values))
    if not np.isfinite(whitened).all():
        raise ValueError("whitening produced non-finite samples")
    return whitened


def q_transform_peak(record: dict, psd: dict, center_gps: float) -> dict:
    from gwpy.timeseries import TimeSeries

    fs = record["sample_rate_hz"]
    context_start = center_gps - CONTEXT_HALF_WIDTH
    context_stop = center_gps + CONTEXT_HALF_WIDTH
    i0 = int(round((context_start - record["gps_start"]) * fs))
    i1 = int(round((context_stop - record["gps_start"]) * fs))
    raw = record["values"][i0:i1]
    if len(raw) != int(2 * CONTEXT_HALF_WIDTH * fs) or not np.isfinite(raw).all():
        raise ValueError("invalid or incomplete Q-transform context")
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
    if power.ndim != 2:
        raise ValueError(f"unexpected Q-transform shape {power.shape}")
    if power.shape == (len(times), len(frequencies)):
        power = power.T
    if power.shape != (len(frequencies), len(times)) or not power.size or not np.isfinite(power).all():
        raise ValueError(f"invalid Q-transform output shape or values: {power.shape}")
    index = np.unravel_index(int(np.argmax(power)), power.shape)
    return {
        "center_gps": float(center_gps),
        "record_gps_start": float(record["gps_start"]),
        "window_gps": list(target),
        "peak_energy_raw": float(power[index]),
        "peak_frequency_hz": float(frequencies[index[0]]),
        "peak_gps": float(times[index[1]]),
        "peak_offset_from_center_ms": float((times[index[1]] - center_gps) * 1000.0),
    }


def summarize_detector(
    event: dict, controls: list[dict], *, ranking_scope: str = "all-records"
) -> dict:
    by_record = {}
    for item in controls:
        key = str(int(item["record_gps_start"]))
        by_record.setdefault(key, []).append(item["peak_energy_raw"])
    segment_summary = {
        key: {
            "control_count": len(values),
            "maximum_control_peak_energy_raw": float(max(values)),
        }
        for key, values in by_record.items()
    }
    if ranking_scope == "event-record":
        event_record = str(int(event["record_gps_start"]))
        reference_values = by_record.get(event_record, [])
        if not reference_values:
            raise ValueError("no valid control windows in the event's source record")
    elif ranking_scope == "all-records":
        reference_values = [item["peak_energy_raw"] for item in controls]
        event_record = None
    else:
        raise ValueError("ranking_scope must be 'all-records' or 'event-record'")
    event_value = event["peak_energy_raw"]
    exceedances = sum(value >= event_value for value in reference_values)
    maximum = max(reference_values)
    return {
        "event": event,
        "control_segment_summary": segment_summary,
        "control_windows": controls,
        "control_count": len(controls),
        "ranking_scope": ranking_scope,
        "rank_reference_record_gps_start": event_record,
        "rank_reference_control_count": len(reference_values),
        "controls_at_or_above_event": int(exceedances),
        "empirical_exceedance_fraction": float(exceedances / len(reference_values)),
        "event_to_max_control_ratio": float(event_value / maximum) if maximum > 0 else None,
        "event_rank_1_is_loudest": int(1 + exceedances),
        "interpretation_warning": (
            "Descriptive rank among the sampled valid windows only. This is not a p-value, "
            "false-alarm probability, false-alarm rate, or calibrated detection significance."
        ),
    }


def injection_summary(record: dict) -> dict:
    quality = record["metadata"]["quality"]
    names = quality["inj_names"]
    masks = quality["inj_mask"]
    flags = {}
    for bit, name in enumerate(names):
        set_count = int(np.count_nonzero((masks & (1 << bit)) != 0))
        if set_count == len(masks):
            state = "flag_set_all_seconds"
        elif set_count == 0:
            state = "flag_unset_all_seconds"
        else:
            state = "mixed"
        flags[name] = {"set_seconds": set_count, "total_seconds": len(masks), "state": state}
    return flags


def write_plot(
    h1_summary: dict, l1_summary: dict, output: Path, *, psd_mode: str = "global"
) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    summaries = (("H1", h1_summary), ("L1", l1_summary))
    if psd_mode == "per-record":
        records = sorted(h1_summary["control_segment_summary"])
        fig, axes = plt.subplots(2, len(records), figsize=(5 * len(records), 8),
                                 constrained_layout=True, squeeze=False)
        for row, (label, summary) in enumerate(summaries):
            event = summary["event"]
            for col, record_key in enumerate(records):
                axis = axes[row][col]
                values = [
                    item["peak_energy_raw"] for item in summary["control_windows"]
                    if str(int(item["record_gps_start"])) == record_key
                ]
                axis.hist(values, bins=20)
                if record_key == str(int(event["record_gps_start"])):
                    axis.axvline(event["peak_energy_raw"], linestyle="--",
                                 linewidth=1.5, label="Event window")
                    axis.legend()
                axis.set_title(f"{label}, record {record_key}")
                axis.set_xlabel("Maximum raw Q-transform energy")
                axis.set_ylabel("Control-window count")
        fig.suptitle("GW150914 segment-local PSD: within-record background distributions")
    else:
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
        for axis, (label, summary) in zip(axes, summaries):
            controls = [x["peak_energy_raw"] for x in summary["control_windows"]]
            event_value = summary["event"]["peak_energy_raw"]
            axis.hist(controls, bins=24)
            axis.set_xlim(left=0.0, right=max(max(controls), event_value) * 1.10)
            axis.axvline(event_value, linestyle="--", linewidth=1.5, label="Event window")
            axis.set_title(f"{label}: event vs sampled controls")
            axis.set_xlabel("Maximum raw Q-transform energy")
            axis.set_ylabel("Control-window count")
            axis.legend()
        fig.suptitle("GW150914 long-baseline Q-transform background comparison")
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160)
    plt.close(fig)


def resolve_experiment_identity(psd_mode: str, experiment_label: str | None = None) -> tuple[str, str]:
    """Resolve the enclosing experiment label without changing the analysis method."""
    if psd_mode not in {"global", "per-record"}:
        raise ValueError("psd_mode must be 'global' or 'per-record'")
    default_label = "EXP-007" if psd_mode == "per-record" else "EXP-004"
    label = experiment_label or default_label
    if not isinstance(label, str) or not label.strip():
        raise ValueError("experiment_label must be a non-empty string")
    title = (
        "GW150914 segment-local PSD background characterization"
        if psd_mode == "per-record"
        else "GW150914 long-baseline Q-transform background characterization"
    )
    return label, f"{title} ({label})" if experiment_label else title


def analyze(
    h1_path: Path,
    l1_path: Path,
    output_plot: Path | None,
    reference_h1_path: Path | None = None,
    reference_l1_path: Path | None = None,
    extra_h1_paths: list[Path] | None = None,
    extra_l1_paths: list[Path] | None = None,
    psd_mode: str = "global",
    experiment_label: str | None = None,
) -> dict:
    if psd_mode not in {"global", "per-record"}:
        raise ValueError("psd_mode must be 'global' or 'per-record'")
    h1 = read_long_strain(h1_path)
    l1 = read_long_strain(l1_path)
    if h1["metadata"].get("Detector") != "H1" or l1["metadata"].get("Detector") != "L1":
        raise ValueError("detector metadata does not match the supplied files")
    if (reference_h1_path is None) != (reference_l1_path is None):
        raise ValueError("provide both 32-second reference files or neither")
    extra_h1_paths = extra_h1_paths or []
    extra_l1_paths = extra_l1_paths or []
    if len(extra_h1_paths) != len(extra_l1_paths):
        raise ValueError("provide matching numbers of extra H1 and L1 files")
    h1_records = [h1] + [read_long_strain(path) for path in extra_h1_paths]
    l1_records = [l1] + [read_long_strain(path) for path in extra_l1_paths]
    for detector, records in (("H1", h1_records), ("L1", l1_records)):
        starts = [round(item["gps_start"], 6) for item in records]
        if len(starts) != len(set(starts)):
            raise ValueError(f"{detector} has duplicate file start times")
        if any(item["metadata"].get("Detector") != detector for item in records):
            raise ValueError(f"{detector} file list contains mismatched detector metadata")
    if {round(item["gps_start"], 6) for item in h1_records} != {round(item["gps_start"], 6) for item in l1_records}:
        raise ValueError("H1/L1 extra files must have matching GPS start times")

    reference_compatibility = None
    if reference_h1_path is not None and reference_l1_path is not None:
        reference_compatibility = {
            "H1": compare_reference_segment(h1, reference_h1_path, "H1"),
            "L1": compare_reference_segment(l1, reference_l1_path, "L1"),
        }

    event_center = EVENT_GPS
    if not window_is_valid(h1, event_center) or not window_is_valid(l1, event_center):
        raise ValueError("the event context fails finite-sample or data-quality checks")

    controls = select_common_controls(h1_records, l1_records)
    if len(controls) < 50:
        raise ValueError(f"only {len(controls)} common valid control windows; at least 50 required")
    if psd_mode == "global":
        h_psd = estimate_global_psd(h1_records)
        l_psd = estimate_global_psd(l1_records)
        h_psd_by_start = {round(item["gps_start"], 6): h_psd for item in h1_records}
        l_psd_by_start = {round(item["gps_start"], 6): l_psd for item in l1_records}
    else:
        h_psd_by_start = estimate_per_record_psds(h1_records)
        l_psd_by_start = estimate_per_record_psds(l1_records)
        h_psd = h_psd_by_start[round(h1["gps_start"], 6)]
        l_psd = l_psd_by_start[round(l1["gps_start"], 6)]

    h_event = q_transform_peak(h1, h_psd_by_start[round(h1["gps_start"], 6)], event_center)
    l_event = q_transform_peak(l1, l_psd_by_start[round(l1["gps_start"], 6)], event_center)
    h_controls = []
    l_controls = []
    for h_record, l_record, center in controls:
        h_controls.append(q_transform_peak(
            h_record, h_psd_by_start[round(h_record["gps_start"], 6)], center
        ))
        l_controls.append(q_transform_peak(
            l_record, l_psd_by_start[round(l_record["gps_start"], 6)], center
        ))

    ranking_scope = "event-record" if psd_mode == "per-record" else "all-records"
    h_summary = summarize_detector(h_event, h_controls, ranking_scope=ranking_scope)
    l_summary = summarize_detector(l_event, l_controls, ranking_scope=ranking_scope)
    if output_plot is not None:
        write_plot(h_summary, l_summary, output_plot, psd_mode=psd_mode)

    def record_summary(record):
        return {
            "file": record["file"], "bytes": record["bytes"], "sha256": record["sha256"],
            "gps_start": record["gps_start"], "sample_rate_hz": record["sample_rate_hz"],
            "duration_seconds": DURATION, "nan_fraction": record["nan_fraction"],
        }

    control_counts_by_start = {}
    for _, _, center in controls:
        # Count by the containing source-file GPS start, not by an inferred cadence.
        source_start = next(
            start for start in sorted({item["gps_start"] for item in h1_records})
            if start <= center < start + DURATION
        )
        source_key = str(int(source_start))
        control_counts_by_start[source_key] = control_counts_by_start.get(source_key, 0) + 1

    psd_counts_by_record = {
        "H1": {str(int(start)): int(psd["valid_seconds"]) for start, psd in h_psd_by_start.items()},
        "L1": {str(int(start)): int(psd["valid_seconds"]) for start, psd in l_psd_by_start.items()},
    }

    resolved_experiment, resolved_title = resolve_experiment_identity(psd_mode, experiment_label)
    return {
        "experiment": resolved_experiment,
        "title": resolved_title,
        "event_gps": EVENT_GPS,
        "data": {
            "H1": [record_summary(item) for item in h1_records],
            "L1": [record_summary(item) for item in l1_records],
            "psd_valid_seconds": {
                "H1": (
                    sum(item["valid_seconds"] for item in h_psd_by_start.values())
                    if psd_mode == "per-record" else h_psd["valid_seconds"]
                ),
                "L1": (
                    sum(item["valid_seconds"] for item in l_psd_by_start.values())
                    if psd_mode == "per-record" else l_psd["valid_seconds"]
                ),
            },
            **(
                {"psd_valid_seconds_by_record": psd_counts_by_record}
                if psd_mode == "per-record" else {}
            ),
        },
        "sources": {
            "dataset": "GWOSC O1 4 kHz, 4096-second HDF5 strain",
            "api": "https://gwosc.org/api/v2/events/GW150914/strain-files?format=api",
            "license": "CC BY 4.0; retain GWOSC attribution and acknowledgement",
        },
        "quality": {
            "required_flags": list(REQUIRED_DQ),
            "event_context_seconds": [EVENT_GPS - CONTEXT_HALF_WIDTH, EVENT_GPS + CONTEXT_HALF_WIDTH],
            "common_control_count": len(controls),
            "control_count_by_record_gps_start": control_counts_by_start,
            "control_spacing_seconds": CONTROL_SPACING,
            "control_context_half_width_seconds": CONTEXT_HALF_WIDTH,
            "target_window_duration_seconds": 2 * WINDOW_HALF_WIDTH,
            "event_exclusion_seconds": EVENT_EXCLUSION,
            "selection": "same GPS control centers for both detectors in each matching file interval; require finite samples and DATA/CBC_CAT1/CBC_CAT2 across the full context",
        },
        "reference_compatibility": reference_compatibility,
        "hardware_injections": {
            "H1": [{"file": item["file"], "gps_start": item["gps_start"], "flags": injection_summary(item)} for item in h1_records],
            "L1": [{"file": item["file"], "gps_start": item["gps_start"], "flags": injection_summary(item)} for item in l1_records],
        },
        "method": {
            "whitening": (
                "per-record detector-specific PSD: median of valid one-second Hann periodograms "
                "within each 4096-second source record; event and control windows use the PSD "
                "of their own source record"
                if psd_mode == "per-record"
                else "fixed detector-specific PSD: median of valid one-second Hann periodograms across all supplied 4096-second records"
            ),
            "psd_mode": psd_mode,
            "cross_record_energy_comparison": (
                "Do not pool raw Q-energy values across records as if the noise were stationary; "
                "use within-record ranks or segment-conditioned comparisons."
                if psd_mode == "per-record"
                else "All records share one detector-specific PSD estimated across the supplied records."
            ),
            "q_transform": "GWpy 4.2.0 multi-Q; Q=4–64; 20–300 Hz; 0.002 s time resolution; 1 Hz frequency resolution",
            "normalization": (
                "norm=False; raw Q energy is ranked only against controls from the same source record"
                if psd_mode == "per-record"
                else "norm=False; compare raw Q energy after applying the same full-record-set PSD to every equal-duration window"
            ),
            "window": "0.6 s target interval with 8 s context",
            "background_sampling": "up to 128 deterministic candidate windows per matching file interval, nominally 32 s apart; invalid windows skipped",
        },
        "results": {"H1": h_summary, "L1": l_summary},
        "plot": output_plot.name if output_plot is not None else None,
        "limitations": [
            "The sampled windows are a descriptive background subset, not a calibrated noise population.",
            "Temporal nonstationarity and residual correlations are not fully modelled.",
            "The L1 continuous-wave hardware-injection condition is recorded in each file and is not removed.",
            "This is not matched filtering, a false-alarm-rate estimate, a p-value, parameter estimation, or an independent detection.",
            "The overlapping 32-second v3 comparison applies only to the event interval, not to the full 4096-second records.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--h1", type=Path, required=True)
    parser.add_argument("--l1", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("exp004-results.json"))
    parser.add_argument("--plot", type=Path, default=Path("gw150914-background.png"))
    parser.add_argument("--no-plot", action="store_true", help="Skip plot generation entirely; keep the run text/JSON-only.")
    parser.add_argument("--experiment-label", help="Enclosing experiment identifier for result provenance; defaults to EXP-004 or EXP-007 by PSD mode.")
    parser.add_argument("--reference-h1", type=Path)
    parser.add_argument("--reference-l1", type=Path)
    parser.add_argument("--extra-h1", type=Path, action="append", default=[])
    parser.add_argument("--extra-l1", type=Path, action="append", default=[])
    parser.add_argument(
        "--psd-mode", choices=("global", "per-record"), default="global",
        help="Use one PSD across all records (legacy default) or a separate PSD per source record.",
    )
    args = parser.parse_args()
    result = analyze(
        args.h1, args.l1, None if args.no_plot else args.plot, args.reference_h1, args.reference_l1,
        args.extra_h1, args.extra_l1, psd_mode=args.psd_mode,
        experiment_label=args.experiment_label
    )
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "control_count": result["quality"]["common_control_count"],
        "H1": {
            "event_peak": result["results"]["H1"]["event"]["peak_energy_raw"],
            "exceedances": result["results"]["H1"]["controls_at_or_above_event"],
            "ratio": result["results"]["H1"]["event_to_max_control_ratio"],
        },
        "L1": {
            "event_peak": result["results"]["L1"]["event"]["peak_energy_raw"],
            "exceedances": result["results"]["L1"]["controls_at_or_above_event"],
            "ratio": result["results"]["L1"]["event_to_max_control_ratio"],
        },
        "output": str(args.output),
        "plot": None if args.no_plot else str(args.plot),
    }, indent=2))


if __name__ == "__main__":
    main()
