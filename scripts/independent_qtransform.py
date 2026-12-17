"""Independent NumPy/SciPy tiled Q-transform; no GWpy runtime dependency."""
from __future__ import annotations
from math import ceil, exp, log, pi, sqrt
import numpy as np
from scipy.interpolate import InterpolatedUnivariateSpline, RectBivariateSpline

def _delta(mismatch):
    return 2.0 * sqrt(mismatch / 3.0)

def _q_values(qrange, mismatch):
    dm = _delta(mismatch)
    cumulative = log(qrange[1] / qrange[0]) / sqrt(2.0)
    count = max(ceil(cumulative / dm), 1)
    step = cumulative / count
    return [qrange[0] * exp(sqrt(2.0) * step * (i + 0.5)) for i in range(count)]

def _plane_frequencies(q, frange, duration, mismatch):
    low, high = frange
    cumulative = log(high / low) * sqrt(2.0 + q*q) / 2.0
    count = max(1, ceil(cumulative / _delta(mismatch)))
    step = cumulative / count
    resolution = 1.0 / duration
    result, previous = [], None
    for i in range(count):
        centre = low * exp(2.0 / sqrt(2.0 + q*q) * (i + 0.5) * step)
        centre = (centre // resolution) * resolution
        if centre != previous:
            result.append(float(centre))
        previous = centre
    return np.asarray(result, dtype=np.float64)

def _tile_power(spectrum, q, frequency, duration, sampling, mismatch):
    qprime = q / sqrt(11.0)
    half = int(frequency / qprime * duration)
    offsets = np.arange(-half, half + 1, dtype=np.int64)
    indices = np.rint(offsets + 1.0 + frequency * duration).astype(np.int64)
    if indices.min() < 0 or indices.max() >= spectrum.size:
        raise ValueError("Q tile requests Fourier bins outside the spectrum")
    ntiles_value = duration * 2.0 * pi * frequency / q / _delta(mismatch)
    ntiles = 2 ** ceil(log(ntiles_value, 2.0))
    x = (offsets / duration) * qprime / frequency
    scale = ntiles / (duration * sampling) * sqrt(315.0 * qprime / (128.0 * frequency))
    window = (1.0 - x*x)**2 * scale
    selected = spectrum[indices] * window
    padding = ntiles - selected.size
    if padding < 0:
        raise ValueError("Q tile window exceeds transform length")
    left, right = int((padding - 1) / 2.0), int((padding + 1) / 2.0)
    padded = np.pad(selected, (left, right))
    analytic = np.fft.ifft(np.fft.ifftshift(padded))
    return analytic.real**2 + analytic.imag**2

def independent_q_transform(samples, sample_rate, epoch, outseg, *,
                             qrange=(4.0,64.0), frange=(20.0,300.0),
                             mismatch=0.2, time_resolution=0.002,
                             frequency_resolution=1.0):
    """Return frequency-by-time unnormalised power and selected Q.

    Q-plane selection uses the full input context. Output cropping is later.
    Input samples must already have been whitened by the caller.
    """
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim != 1 or x.size < 8 or not np.isfinite(x).all():
        raise ValueError("samples must be finite one-dimensional data")
    duration = x.size / float(sample_rate)
    spectrum = np.fft.rfft(x) / x.size
    spectrum[1:] *= 2.0
    qs = _q_values(qrange, mismatch)
    low, high = map(float, frange)
    if low == 0:
        low = 50.0 * max(qs) / (2.0*pi*duration)
    high = min(high, sample_rate/2.0/(1.0 + sqrt(11.0)/min(qs)))
    if not 0 < low < high:
        raise ValueError("invalid frequency range")
    best_peak, best_rows, best_freqs, best_q = -np.inf, None, None, None
    for q in qs:
        freqs = _plane_frequencies(q, (low,high), duration, mismatch)
        rows = [_tile_power(spectrum,q,float(f),duration,sample_rate,mismatch) for f in freqs]
        peak = max(float(np.max(row)) for row in rows)
        if peak > best_peak:
            best_peak, best_rows, best_freqs, best_q = peak, rows, freqs, q
    start, stop = map(float, outseg)
    if not start < stop or start < epoch or stop > epoch + duration + 1e-9:
        raise ValueError("outseg must lie within the input context")
    times = np.arange(start, stop, time_resolution, dtype=np.float64)
    row_grid = np.empty((times.size, len(best_freqs)), dtype=np.float64)
    for j, row in enumerate(best_rows):
        source_times = epoch + np.arange(row.size, dtype=np.float64)*(duration/row.size)
        row_grid[:,j] = InterpolatedUnivariateSpline(source_times,row)(times)
    outfreq = np.arange(low,high,frequency_resolution,dtype=np.float64)
    power = RectBivariateSpline(times,best_freqs,row_grid)(times,outfreq).T
    power = np.asarray(power,dtype=np.float64)
    if not np.isfinite(power).all():
        raise ValueError("non-finite independent Q map")
    return power,times,outfreq,float(best_q)
