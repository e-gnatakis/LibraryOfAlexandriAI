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
from scipy.signal import butter, correlate, correlation_lags, sosfiltfilt

EXPECTED_FS = 4096.0
EXPECTED_START = 1126259447.0
EVENT_OFFSET = 15.4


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


def analyze(h1_path: Path, l1_path: Path) -> dict:
    h, h_start, h_fs, h_meta = read_strain(h1_path)
    l, l_start, l_fs, l_meta = read_strain(l1_path)
    if not np.isclose(h_fs, EXPECTED_FS) or not np.isclose(l_fs, EXPECTED_FS):
        raise ValueError(f"expected {EXPECTED_FS} Hz; got H1={h_fs}, L1={l_fs}")
    if not np.isclose(h_start, EXPECTED_START, atol=1e-6) or not np.isclose(l_start, EXPECTED_START, atol=1e-6):
        raise ValueError(f"unexpected GPS start: H1={h_start}, L1={l_start}")
    if len(h) != len(l):
        raise ValueError("H1/L1 sample counts differ")

    fs = h_fs
    # Fixed window spanning the inspiral, merger, and early ringdown around the event time supplied by the GWOSC event record.
    # This is intentionally a local timing check, not a discovery search.
    window = (EVENT_OFFSET - 0.50, EVENT_OFFSET + 0.30)
    start, stop = (int(round(t * fs)) for t in window)
    results = []
    for low, high in ((35.0, 350.0), (40.0, 300.0), (50.0, 250.0)):
        hf = bandpass(h, fs, low, high)[start:stop]
        lf = bandpass(l, fs, low, high)[start:stop]
        results.append({
            "band_hz": [low, high],
            **lag_estimate(hf, lf, fs),
        })

    # Off-source control windows use the same filter and lag search.
    control = []
    hf_all = bandpass(h, fs, 35.0, 350.0)
    lf_all = bandpass(l, fs, 35.0, 350.0)
    for a, b in ((3.0, 5.0), (7.0, 9.0), (20.0, 22.0), (25.0, 27.0)):
        i, j = int(a * fs), int(b * fs)
        control.append({"window_seconds": [a, b], **lag_estimate(hf_all[i:j], lf_all[i:j], fs)})

    return {
        "experiment": "EXP-003",
        "event": "GW150914",
        "data": {
            "H1": {"file": h1_path.name, "bytes": h1_path.stat().st_size, "sha256": sha256(h1_path), "gps_start": h_start, "sample_rate_hz": h_fs, "samples": len(h), "metadata": h_meta},
            "L1": {"file": l1_path.name, "bytes": l1_path.stat().st_size, "sha256": sha256(l1_path), "gps_start": l_start, "sample_rate_hz": l_fs, "samples": len(l), "metadata": l_meta},
        },
        "method": {
            "filter": "4th-order Butterworth, zero-phase SOS bandpass",
            "event_window_seconds_from_file_start": list(window),
            "lag_search_ms": [-10.0, 10.0],
            "lag_convention": "positive H1-minus-L1 means H1 is later and L1 arrived first",
            "bands_hz": [[35, 350], [40, 300], [50, 250]],
            "warning": "Cross-correlation is a narrow timing diagnostic, not a matched-filter significance test.",
        },
        "event_window_estimates": results,
        "off_source_controls": control,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--h1", type=Path, required=True)
    parser.add_argument("--l1", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("exp003-results.json"))
    args = parser.parse_args()
    result = analyze(args.h1, args.l1)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
