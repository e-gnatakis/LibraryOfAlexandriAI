#!/usr/bin/env python3
"""Reproducible, deliberately narrow GW150914 H1/L1 timing cross-correlation.

This is not a matched-filter search or a significance calculation. It estimates
the relative lag of the released calibrated strain series in a declared window.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np
from scipy.signal import butter, correlate, correlation_lags, filtfilt, iirnotch, sosfiltfilt, spectrogram, welch

EXPECTED_FS = 4096.0
EXPECTED_START = 1126259447.0
EVENT_GPS = 1126259462.422
EVENT_OFFSET = EVENT_GPS - EXPECTED_START
EXPECTED_SHA256 = {
    "H1": "c5ea87beced5094b56b4d694f3a36e6d59f74d3a46e546b980a6a199d1f252a9",
    "L1": "9d65bde82f7ec035bea4c02228bce4acb3dcaae774c047edce71ef2ad64f1cc4",
}
EXPECTED_LAG_SAMPLES = 30

# O1 CW hardware-injection tracks listed by GWOSC (frequencies at O1 start).
# This pre-registered sensitivity set includes only tracks inside 20–300 Hz.
# It does not claim every track was active in L1 at this exact event time.
CW_INJECTION_FREQUENCIES_HZ = (
    26.3424843778, 31.4247618087, 38.519630125,
    52.8083243585, 108.857159395, 146.214262349,
    191.088971845, 265.575560658,
)
CW_NOTCH_Q = 1000.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_strain(path: Path) -> tuple[np.ndarray, float, float, dict]:
    with h5py.File(path, "r") as handle:
        if "strain/Strain" not in handle:
            raise ValueError(f"{path}: missing strain/Strain dataset")
        dataset = handle["strain/Strain"]
        values = np.asarray(dataset[...], dtype=np.float64)
        xstart = dataset.attrs.get("Xstart")
        xspacing = dataset.attrs.get("Xspacing")
        if xstart is None or xspacing is None:
            raise ValueError(f"{path}: strain dataset lacks Xstart/Xspacing attributes")
        gps_start = float(xstart)
        dt = float(xspacing)
        meta = {}
        if "meta" in handle:
            for key in ("Detector", "GPSstart", "Duration", "UTCstart"):
                if key in handle["meta"]:
                    item = handle["meta"][key][()]
                    meta[key] = item.decode() if isinstance(item, bytes) else np.asarray(item).tolist()
        quality = {}
        if "quality/simple/DQmask" in handle and "quality/simple/DQShortnames" in handle:
            quality["dq_names"] = [x.decode() if isinstance(x, bytes) else str(x) for x in handle["quality/simple/DQShortnames"][()]]
            quality["dq_mask"] = np.asarray(handle["quality/simple/DQmask"][...], dtype=np.uint32).tolist()
        if "quality/injections/Injmask" in handle and "quality/injections/InjShortnames" in handle:
            quality["inj_names"] = [x.decode() if isinstance(x, bytes) else str(x) for x in handle["quality/injections/InjShortnames"][()]]
            quality["inj_mask"] = np.asarray(handle["quality/injections/Injmask"][...], dtype=np.uint32).tolist()
        meta["quality"] = quality
        fs = 1.0 / dt
        if not np.isfinite(values).all():
            raise ValueError(f"{path}: strain contains non-finite samples")
        if len(values) < int(30 * fs):
            raise ValueError(f"{path}: expected a 32-second strain series")
        return values, gps_start, fs, meta


def bandpass(values: np.ndarray, fs: float, low: float, high: float) -> np.ndarray:
    if not (0 < low < high < fs / 2):
        raise ValueError("invalid bandpass frequencies")
    sos = butter(4, [low, high], btype="bandpass", fs=fs, output="sos")
    return sosfiltfilt(sos, values)



def notch_lines(values: np.ndarray, fs: float, frequencies: tuple[float, ...], q: float = CW_NOTCH_Q) -> np.ndarray:
    """Apply zero-phase narrow notches at a pre-declared set of line frequencies."""
    result = np.asarray(values, dtype=np.float64).copy()
    if q <= 0:
        raise ValueError("notch Q must be positive")
    for frequency in frequencies:
        if not (0 < frequency < fs / 2):
            raise ValueError(f"invalid notch frequency: {frequency}")
        b, a = iirnotch(frequency, q, fs=fs)
        result = filtfilt(b, a, result)
    return result



def whiten(values: np.ndarray, fs: float) -> np.ndarray:
    """Whiten with a Welch PSD estimated from the released 32-second series."""
    frequencies, psd = welch(values, fs=fs, nperseg=int(fs), noverlap=int(fs // 2), scaling="density")
    fft_frequencies = np.fft.rfftfreq(len(values), d=1.0 / fs)
    interpolated = np.interp(fft_frequencies, frequencies, psd)
    floor = max(float(np.max(interpolated)) * 1e-12, np.finfo(float).tiny)
    spectrum = np.fft.rfft(values)
    return np.fft.irfft(spectrum / np.sqrt(np.maximum(interpolated, floor)), n=len(values))


def lag_estimate(h: np.ndarray, l: np.ndarray, fs: float, max_lag_s: float = 0.010) -> dict:
    if len(h) != len(l) or len(h) < 16:
        raise ValueError("correlation inputs must have equal, nontrivial lengths")
    h = h - np.mean(h)
    l = l - np.mean(l)
    denom = np.linalg.norm(h) * np.linalg.norm(l)
    if denom == 0:
        raise ValueError("zero-energy correlation window")
    corr = correlate(h, l, mode="full", method="fft") / denom
    lags = correlation_lags(len(h), len(l), mode="full")
    allowed = np.abs(lags) <= int(round(max_lag_s * fs))
    candidates = np.flatnonzero(allowed)
    idx = candidates[np.argmax(np.abs(corr[allowed]))]
    lag = int(lags[idx])
    # scipy correlate(h, l): positive lag means H1 is later than L1.
    return {
        "lag_samples": lag,
        "lag_ms_h1_minus_l1": 1000.0 * lag / fs,
        "signed_correlation": float(corr[idx]),
        "absolute_correlation": float(abs(corr[idx])),
        "polarity": "same" if corr[idx] >= 0 else "inverted",
    }


def require_quality(meta: dict, windows: list[tuple[float, float]], label: str) -> dict:
    quality = meta.get("quality", {})
    names, masks = quality.get("dq_names"), quality.get("dq_mask")
    if not names or not masks:
        raise ValueError(f"{label}: missing GWOSC data-quality mask or bit names")
    required = ("DATA", "CBC_CAT1", "CBC_CAT2")
    missing = [name for name in required if name not in names]
    if missing:
        raise ValueError(f"{label}: missing required DQ flags: {missing}")
    checked = []
    for start, stop in windows:
        first = max(0, int(np.floor(start)))
        last = min(len(masks), int(np.ceil(stop)))
        if first >= last:
            raise ValueError(f"{label}: quality interval outside mask coverage")
        passed = {}
        for name in required:
            bit = names.index(name)
            passed[name] = all((int(value) & (1 << bit)) != 0 for value in masks[first:last])
        if not all(passed.values()):
            raise ValueError(f"{label}: data-quality failure in {start:.3f}-{stop:.3f}s: {passed}")
        checked.append({"window_seconds": [start, stop], "passed": passed})
    return {"checked_windows": checked}



def summarize_injections(meta: dict, label: str) -> dict:
    """Decode the GWOSC 1 Hz injection-absence bitmask without hiding mixed intervals."""
    quality = meta.get("quality", {})
    names, masks = quality.get("inj_names"), quality.get("inj_mask")
    if not names or not masks:
        raise ValueError(f"{label}: missing GWOSC hardware-injection mask or bit names")
    if len(names) > 32:
        raise ValueError(f"{label}: injection mask defines more than 32 bits")
    flags = {}
    for bit, name in enumerate(names):
        passed = [(int(value) & (1 << bit)) != 0 for value in masks]
        if all(passed):
            state = "no_injection_all"
        elif not any(passed):
            state = "injection_present_all"
        else:
            state = "mixed"
        flags[name] = {
            "state": state,
            "pass_seconds": int(sum(passed)),
            "total_seconds": len(passed),
        }
    return {
        "distinct_mask_values": sorted({int(value) for value in masks}),
        "flags": flags,
    }




def spectrogram_ridge(values: np.ndarray, fs: float, time_window: tuple[float, float],
                      frequency_band: tuple[float, float] = (20.0, 300.0)) -> dict:
    """Return a coarse per-frame maximum-power ridge for exploratory visualization only."""
    if values.ndim != 1 or len(values) < 512:
        raise ValueError("ridge input must be a one-dimensional series of at least 512 samples")
    t0, t1 = time_window
    f0, f1 = frequency_band
    if not (0 <= t0 < t1 <= len(values) / fs and 0 < f0 < f1 < fs / 2):
        raise ValueError("invalid ridge time or frequency bounds")
    frequencies, times, power = spectrogram(
        values, fs=fs, window="hann", nperseg=512, noverlap=480,
        detrend="constant", scaling="density", mode="psd",
    )
    keep_f = (frequencies >= f0) & (frequencies <= f1)
    keep_t = (times >= t0) & (times <= t1)
    if not np.any(keep_f) or not np.any(keep_t):
        raise ValueError("requested ridge region is not represented in spectrogram")
    local_power = power[keep_f][:, keep_t]
    peak_indices = np.argmax(local_power, axis=0)
    ridge_hz = frequencies[keep_f][peak_indices]
    return {
        "time_seconds": times[keep_t].tolist(),
        "frequency_hz": ridge_hz.tolist(),
        "method": "maximum PSD bin per spectrogram frame; exploratory, not a signal track estimator",
    }



def continuity_constrained_ridge(
    values: np.ndarray,
    fs: float,
    time_window: tuple[float, float],
    frequency_band: tuple[float, float] = (30.0, 300.0),
    *,
    nperseg: int = 256,
    noverlap: int = 224,
    max_slope_hz_s: float = 2500.0,
    smoothness: float = 0.35,
) -> dict:
    """Track a locally significant, frequency-continuous path through a spectrogram.

    Log power is robustly standardized per frequency against the full input
    series. Dynamic programming maximizes excess power subject to a slope bound.
    This is exploratory, not a calibrated gravitational-wave signal estimator.
    """
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 1 or len(values) < nperseg:
        raise ValueError("ridge input must be one-dimensional and at least nperseg long")
    if nperseg < 64 or noverlap < 0 or noverlap >= nperseg:
        raise ValueError("invalid spectrogram segment or overlap")
    if max_slope_hz_s <= 0 or smoothness < 0:
        raise ValueError("max slope must be positive and smoothness nonnegative")
    t0, t1 = time_window
    f0, f1 = frequency_band
    if not (0 <= t0 < t1 <= len(values) / fs and 0 < f0 < f1 < fs / 2):
        raise ValueError("invalid ridge time or frequency bounds")

    frequencies, times, power = spectrogram(
        values, fs=fs, window="hann", nperseg=nperseg, noverlap=noverlap,
        detrend="constant", scaling="density", mode="psd",
    )
    keep_f = (frequencies >= f0) & (frequencies <= f1)
    keep_t = (times >= t0) & (times <= t1)
    if np.count_nonzero(keep_f) < 3 or np.count_nonzero(keep_t) < 3:
        raise ValueError("requested ridge region has insufficient resolution")

    log_power = np.log(np.maximum(power[keep_f], np.finfo(float).tiny))
    baseline = np.median(log_power, axis=1, keepdims=True)
    mad = np.median(np.abs(log_power - baseline), axis=1, keepdims=True)
    scale = np.maximum(1.4826 * mad, 1e-6)
    evidence = np.clip((log_power - baseline) / scale, -4.0, 8.0)[:, keep_t]

    ridge_frequencies = frequencies[keep_f]
    ridge_times = times[keep_t]
    frame_dt = float(np.median(np.diff(ridge_times)))
    max_step = max_slope_hz_s * frame_dt
    n_freq, n_frames = evidence.shape
    dp = np.full((n_freq, n_frames), -np.inf, dtype=np.float64)
    back = np.full((n_freq, n_frames), -1, dtype=np.int32)
    dp[:, 0] = evidence[:, 0]

    for frame in range(1, n_frames):
        for current in range(n_freq):
            delta = ridge_frequencies[current] - ridge_frequencies
            allowed = np.flatnonzero(np.abs(delta) <= max_step + 1e-9)
            if allowed.size == 0:
                continue
            penalty = smoothness * (delta[allowed] / max(max_step, 1e-12)) ** 2
            candidates = dp[allowed, frame - 1] - penalty
            best = int(np.argmax(candidates))
            previous = int(allowed[best])
            dp[current, frame] = candidates[best] + evidence[current, frame]
            back[current, frame] = previous

    path = np.empty(n_frames, dtype=np.int32)
    path[-1] = int(np.argmax(dp[:, -1]))
    for frame in range(n_frames - 1, 0, -1):
        previous = back[path[frame], frame]
        if previous < 0:
            raise ValueError("no continuous ridge path under declared slope bound")
        path[frame - 1] = previous

    tracked = ridge_frequencies[path]
    diffs = np.diff(tracked)
    return {
        "time_seconds": ridge_times.tolist(),
        "frequency_hz": tracked.tolist(),
        "mean_standardized_excess_power": float(np.mean(evidence[path, np.arange(n_frames)])),
        "frequency_span_hz": float(np.ptp(tracked)),
        "positive_step_fraction": float(np.mean(diffs > 0)) if len(diffs) else 0.0,
        "negative_step_fraction": float(np.mean(diffs < 0)) if len(diffs) else 0.0,
        "frequency_time_correlation": float(np.corrcoef(ridge_times, tracked)[0, 1]) if len(tracked) > 2 and np.std(tracked) > 0 else 0.0,
        "parameters": {
            "nperseg": nperseg, "noverlap": noverlap,
            "max_slope_hz_per_second": max_slope_hz_s,
            "smoothness": smoothness, "frequency_band_hz": [f0, f1],
        },
        "method_warning": "Exploratory dynamic-programming ridge; not a calibrated signal track, matched filter, or significance estimator.",
    }


def write_time_frequency_plot(h1: np.ndarray, l1: np.ndarray, fs: float, output: Path) -> None:
    """Save a two-detector whitened spectrogram around the GW150914 event."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if h1.shape != l1.shape or h1.ndim != 1 or len(h1) < int(fs):
        raise ValueError("plot inputs must be equal-length one-dimensional strain arrays")
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True, constrained_layout=True)
    time_window = (EVENT_OFFSET - 0.8, EVENT_OFFSET + 0.8)
    for axis, values, detector in zip(axes, (h1, l1), ("H1", "L1")):
        frequencies, times, power = spectrogram(
            values, fs=fs, window="hann", nperseg=512, noverlap=480,
            detrend="constant", scaling="density", mode="psd",
        )
        keep_f = (frequencies >= 20.0) & (frequencies <= 300.0)
        keep_t = (times >= time_window[0]) & (times <= time_window[1])
        if not np.any(keep_f) or not np.any(keep_t):
            raise ValueError("spectrogram does not cover the requested event window")
        db = 10.0 * np.log10(np.maximum(power[keep_f][:, keep_t], np.finfo(float).tiny))
        low, high = np.percentile(db, (5, 99.5))
        mesh = axis.pcolormesh(times[keep_t], frequencies[keep_f], db, shading="auto", vmin=low, vmax=high)
        ridge = continuity_constrained_ridge(values, fs, time_window, (30.0, 300.0))
        axis.plot(ridge["time_seconds"], ridge["frequency_hz"], linewidth=0.8, label="Continuity-constrained ridge (exploratory)")
        axis.axvline(EVENT_OFFSET, linestyle="--", linewidth=1.0, label="GW150914 GPS epoch")
        axis.set_ylabel("Frequency (Hz)")
        axis.set_title(f"{detector}: whitened strain spectrogram")
        axis.legend(loc="upper left")
        fig.colorbar(mesh, ax=axis, label="Power (dB, relative)")
    axes[-1].set_xlabel("Seconds from file GPS start")
    fig.suptitle("GW150914 H1/L1 time-frequency view (20–300 Hz)")
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160)
    plt.close(fig)



def q_transform_window(
    values: np.ndarray,
    fs: float,
    gps_start: float,
    window_gps: tuple[float, float],
    *,
    qrange: tuple[float, float] = (4.0, 64.0),
    frequency_range: tuple[float, float] = (20.0, 300.0),
) -> dict:
    """Compute a GWpy multi-Q map and return compact, reproducible diagnostics."""
    from gwpy.timeseries import TimeSeries

    values = np.asarray(values, dtype=np.float64)
    start, stop = window_gps
    if values.ndim != 1 or len(values) < int(fs * 4):
        raise ValueError("Q-transform input must be a one-dimensional series of at least four seconds")
    if not (gps_start <= start < stop <= gps_start + len(values) / fs):
        raise ValueError("Q-transform output window lies outside the supplied GPS series")
    if not (0 < frequency_range[0] < frequency_range[1] < fs / 2):
        raise ValueError("invalid Q-transform frequency range")
    if not (0 < qrange[0] < qrange[1]):
        raise ValueError("invalid Q range")

    series = TimeSeries(values, sample_rate=fs, t0=gps_start)
    qmap = series.q_transform(
        qrange=qrange,
        frange=frequency_range,
        outseg=window_gps,
        whiten=False,
        norm="median",
        mismatch=0.2,
        tres=0.002,
        fres=1.0,
    )
    power = np.asarray(qmap.value, dtype=np.float64)
    times = np.asarray(qmap.times.value, dtype=np.float64)
    frequencies = np.asarray(qmap.frequencies.value, dtype=np.float64)
    if power.ndim != 2 or power.shape not in ((len(frequencies), len(times)), (len(times), len(frequencies))):
        raise ValueError(f"GWpy returned unexpected Q-transform shape {power.shape}; frequency count={len(frequencies)}, time count={len(times)}")
    if power.shape == (len(times), len(frequencies)):
        power = power.T
    if not power.size or not np.isfinite(power).all():
        raise ValueError("GWpy Q-transform returned empty or non-finite power")
    peak_index = np.unravel_index(int(np.argmax(power)), power.shape)
    peak_frequency = float(frequencies[peak_index[0]])
    peak_time = float(times[peak_index[1]])
    column_peaks = np.max(power, axis=0)
    return {
        "window_gps": [start, stop],
        "time_seconds_from_file_start": [float(times[0] - gps_start), float(times[-1] - gps_start)],
        "frequency_range_hz": list(frequency_range),
        "q_range": list(qrange),
        "shape_frequency_by_time": [int(power.shape[0]), int(power.shape[1])],
        "peak_normalized_energy": float(power[peak_index]),
        "peak_frequency_hz": peak_frequency,
        "peak_gps": peak_time,
        "peak_seconds_from_event": peak_time - EVENT_GPS,
        "median_column_peak_energy": float(np.median(column_peaks)),
        "p95_column_peak_energy": float(np.percentile(column_peaks, 95)),
        "method": "GWpy multi-Q transform; input pre-whitened with Library Welch whitening; Q-transform internal whitening disabled; median normalization",
    }



def q_transform_background_comparison(
    values: np.ndarray,
    fs: float,
    gps_start: float,
) -> dict:
    """Compare the event Q-energy peak with four predeclared off-source windows."""
    event_window = (EVENT_GPS - 0.30, EVENT_GPS + 0.30)
    control_starts = (3.0, 7.0, 20.0, 25.0)
    event = q_transform_window(values, fs, gps_start, event_window)
    controls = [
        q_transform_window(
            values, fs, gps_start,
            (gps_start + start, gps_start + start + 0.60),
        )
        for start in control_starts
    ]
    control_peaks = [item["peak_normalized_energy"] for item in controls]
    maximum_control = max(control_peaks)
    ratio = event["peak_normalized_energy"] / maximum_control if maximum_control > 0 else None
    return {
        "event": event,
        "off_source_controls": controls,
        "event_peak_to_max_control_peak_ratio": ratio,
        "event_peak_exceeds_all_controls": bool(event["peak_normalized_energy"] > maximum_control),
        "interpretation_warning": "This is a descriptive maximum-energy comparison across five fixed windows, not a false-alarm probability, p-value, or detection significance estimate. The four controls are not a population model.",
    }


def write_q_transform_plot(
    h1: np.ndarray,
    l1: np.ndarray,
    fs: float,
    gps_start: float,
    output: Path,
) -> dict:
    """Write event-centred H1/L1 Q-transform panels and return map diagnostics."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    event_window = (EVENT_GPS - 0.30, EVENT_GPS + 0.30)
    maps = {
        "H1": q_transform_window(h1, fs, gps_start, event_window),
        "L1": q_transform_window(l1, fs, gps_start, event_window),
    }
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True, constrained_layout=True)
    for axis, (detector, values) in zip(axes, (("H1", h1), ("L1", l1))):
        series = __import__("gwpy.timeseries", fromlist=["TimeSeries"]).TimeSeries(
            values, sample_rate=fs, t0=gps_start
        )
        qmap = series.q_transform(
            qrange=(4.0, 64.0), frange=(20.0, 300.0),
            outseg=event_window, whiten=False, norm="median",
            mismatch=0.2, tres=0.002, fres=1.0,
        )
        power = np.asarray(qmap.value, dtype=np.float64)
        times = np.asarray(qmap.times.value, dtype=np.float64) - EVENT_GPS
        frequencies = np.asarray(qmap.frequencies.value, dtype=np.float64)
        mesh = axis.pcolormesh(times, frequencies, power.T, shading="auto")
        axis.set_yscale("log")
        axis.set_ylim(20.0, 300.0)
        axis.set_ylabel("Frequency (Hz)")
        axis.set_title(f"{detector}: GWpy multi-Q normalized energy")
        fig.colorbar(mesh, ax=axis, label="Normalized Q energy")
    axes[-1].set_xlabel("Seconds from GW150914 GPS epoch")
    fig.suptitle("GW150914 H1/L1 Q-transform (20–300 Hz, Q=4–64)")
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160)
    plt.close(fig)
    return {
        "file": output.name,
        "event_window_gps": list(event_window),
        "frequency_range_hz": [20.0, 300.0],
        "q_range": [4.0, 64.0],
        "detectors": maps,
        "warning": "Q-transform energy is a time-frequency diagnostic, not a detection statistic or calibrated significance estimate.",
    }


def analyze(h1_path: Path, l1_path: Path) -> dict:
    h, h_start, h_fs, h_meta = read_strain(h1_path)
    l, l_start, l_fs, l_meta = read_strain(l1_path)
    if not np.isclose(h_fs, EXPECTED_FS) or not np.isclose(l_fs, EXPECTED_FS):
        raise ValueError(f"expected {EXPECTED_FS} Hz; got H1={h_fs}, L1={l_fs}")
    if not np.isclose(h_start, EXPECTED_START, atol=1e-6) or not np.isclose(l_start, EXPECTED_START, atol=1e-6):
        raise ValueError(f"unexpected GPS start: H1={h_start}, L1={l_start}")
    if len(h) != len(l):
        raise ValueError("H1/L1 sample counts differ")
    if h_meta.get("Detector") != "H1" or l_meta.get("Detector") != "L1":
        raise ValueError(f"detector metadata mismatch: H1={h_meta.get('Detector')}, L1={l_meta.get('Detector')}")
    h_sha, l_sha = sha256(h1_path), sha256(l1_path)
    if h_sha != EXPECTED_SHA256["H1"] or l_sha != EXPECTED_SHA256["L1"]:
        raise ValueError(f"source file SHA-256 mismatch: H1={h_sha}, L1={l_sha}")

    fs = h_fs
    # Three equal-duration windows around the event test sensitivity to
    # small changes in the analysis boundaries.
    windows = [
        (EVENT_OFFSET - 0.18, EVENT_OFFSET + 0.02),
        (EVENT_OFFSET - 0.15, EVENT_OFFSET + 0.05),
        (EVENT_OFFSET - 0.12, EVENT_OFFSET + 0.08),
    ]

    control_starts = (3.0, 7.0, 20.0, 25.0)
    duration = windows[1][1] - windows[1][0]
    all_quality_windows = windows + [(a, a + duration) for a in control_starts]
    h_quality = require_quality(h_meta, all_quality_windows, "H1")
    l_quality = require_quality(l_meta, all_quality_windows, "L1")

    # Estimate each detector's noise spectrum from its full released series,
    # whiten in the frequency domain, then apply zero-phase bandpasses.
    hw = whiten(h, fs)
    lw = whiten(l, fs)
    filtered = {}
    for low, high in ((20.0, 300.0), (30.0, 300.0), (40.0, 300.0)):
        filtered[(low, high)] = (bandpass(hw, fs, low, high), bandpass(lw, fs, low, high))

    # Pre-registered sensitivity experiment: notch the published O1 CW tracks
    # in L1 only, then repeat the exact same windows, bands and lag search.
    l_notched = notch_lines(lw, fs, CW_INJECTION_FREQUENCIES_HZ)
    filtered_notched = {
        (low, high): (bandpass(hw, fs, low, high), bandpass(l_notched, fs, low, high))
        for low, high in ((20.0, 300.0), (30.0, 300.0), (40.0, 300.0))
    }

    results = []
    for window in windows:
        start, stop = (int(round(t * fs)) for t in window)
        for (low, high), (hf_all, lf_all) in filtered.items():
            hf, lf = hf_all[start:stop], lf_all[start:stop]
            results.append({
                "window_seconds_from_file_start": list(window),
                "band_hz": [low, high],
                **lag_estimate(hf, lf, fs),
            })

    # Four equal-duration off-source controls use the broadest passband.
    control = []
    hf_all, lf_all = filtered[(20.0, 300.0)]
    for a in control_starts:
        i, j = int(round(a * fs)), int(round((a + duration) * fs))
        control.append({"window_seconds": [a, a + duration], **lag_estimate(hf_all[i:j], lf_all[i:j], fs)})

    notched_results = []
    for window in windows:
        start, stop = (int(round(t * fs)) for t in window)
        for (low, high), (hf_all, lf_all) in filtered_notched.items():
            hf, lf = hf_all[start:stop], lf_all[start:stop]
            notched_results.append({
                "window_seconds_from_file_start": list(window),
                "band_hz": [low, high],
                **lag_estimate(hf, lf, fs),
            })

    notched_control = []
    hf_all, lf_all = filtered_notched[(20.0, 300.0)]
    for a in control_starts:
        i, j = int(round(a * fs)), int(round((a + duration) * fs))
        notched_control.append({"window_seconds": [a, a + duration], **lag_estimate(hf_all[i:j], lf_all[i:j], fs)})

    event_lags = {item["lag_samples"] for item in results}
    if event_lags != {EXPECTED_LAG_SAMPLES}:
        raise ValueError(f"event lag stability gate failed: expected {EXPECTED_LAG_SAMPLES} samples in all 9 cases, got {sorted(event_lags)}")
    if not all(item["polarity"] == "inverted" for item in results):
        raise ValueError("expected inverted relative H1/L1 polarity in all event windows")
    if min(item["absolute_correlation"] for item in results) <= max(item["absolute_correlation"] for item in control):
        raise ValueError("event-window correlation does not separate from off-source controls")

    return {
        "experiment": "EXP-003",
        "event": "GW150914",
        "data": {
            "H1": {"file": h1_path.name, "bytes": h1_path.stat().st_size, "sha256": h_sha, "gps_start": h_start, "sample_rate_hz": h_fs, "samples": len(h), "metadata": h_meta},
            "L1": {"file": l1_path.name, "bytes": l1_path.stat().st_size, "sha256": l_sha, "gps_start": l_start, "sample_rate_hz": l_fs, "samples": len(l), "metadata": l_meta},
        },
        "data_quality": {"H1": h_quality, "L1": l_quality},
        "hardware_injections": {
            "H1": summarize_injections(h_meta, "H1"),
            "L1": summarize_injections(l_meta, "L1"),
        },
        "method": {
            "whitening": "frequency-domain whitening using a Welch PSD (1 s segments, 50% overlap) estimated from each full 32 s detector series",
            "filter": "4th-order Butterworth, zero-phase SOS bandpass after whitening",
            "event_gps": EVENT_GPS,
            "event_windows_seconds_from_file_start": [list(window) for window in windows],
            "lag_search_ms": [-10.0, 10.0],
            "lag_convention": "positive H1-minus-L1 means H1 is later and L1 arrived first",
            "bands_hz": [[20, 300], [30, 300], [40, 300]],
            "expected_lag_samples_reproduction_gate": EXPECTED_LAG_SAMPLES,
            "warning": "Cross-correlation is a narrow timing diagnostic, not a matched-filter significance test.",
        },
        "event_window_estimates": results,
        "off_source_controls": control,
        "cw_line_mitigation_sensitivity": {
            "scope": "L1-only narrow notches at published O1 CW injection track frequencies; sensitivity diagnostic, not proof every track was active at GW150914",
            "source": "GWOSC O1 pulsar injection parameters",
            "frequencies_hz": list(CW_INJECTION_FREQUENCIES_HZ),
            "q": CW_NOTCH_Q,
            "filter": "second-order IIR notch applied with forward-backward zero-phase filtering to whitened L1 strain before the same bandpasses",
            "event_window_estimates": notched_results,
            "off_source_controls": notched_control,
            "interpretation_warning": "Compare against the unnotched estimates; this intervention can also remove astrophysical signal power near the listed frequencies.",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--h1", type=Path, required=True)
    parser.add_argument("--l1", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("exp003-results.json"))
    parser.add_argument("--plot", type=Path, default=Path("gw150914-time-frequency.png"))
    parser.add_argument("--qplot", type=Path, default=Path("gw150914-q-transform.png"))
    args = parser.parse_args()
    result = analyze(args.h1, args.l1)
    h, h_start, fs, _ = read_strain(args.h1)
    l, _, _, _ = read_strain(args.l1)
    write_time_frequency_plot(whiten(h, fs), whiten(l, fs), fs, args.plot)
    plot_window = (EVENT_OFFSET - 0.8, EVENT_OFFSET + 0.8)
    result["time_frequency_plot"] = {"file": args.plot.name, "frequency_band_hz": [20.0, 300.0], "event_window_seconds_from_file_start": list(plot_window), "description": "Whitened H1/L1 spectrogram with continuity-constrained exploratory ridge overlays; not a matched-filter or significance result.", "continuity_ridge": {"H1": continuity_constrained_ridge(whiten(h, fs), fs, plot_window), "L1": continuity_constrained_ridge(whiten(l, fs), fs, plot_window)}}
    h_white, l_white = whiten(h, fs), whiten(l, fs)
    result["q_transform"] = write_q_transform_plot(h_white, l_white, fs, h_start, args.qplot)
    result["q_transform"]["background_comparison"] = {
        "H1": q_transform_background_comparison(h_white, fs, h_start),
        "L1": q_transform_background_comparison(l_white, fs, h_start),
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
