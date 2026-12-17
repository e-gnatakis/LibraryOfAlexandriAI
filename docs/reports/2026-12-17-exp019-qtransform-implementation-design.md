# EXP-019 WP-C — Independent Q-transform Implementation Design

**Date:** 17 December 2026  
**Status:** Mathematical specification implemented independently; five synthetic oracle fixtures passed; predeclared raw-data subset comparison pending.  
**Parent:** [EXP-019](../experiments/EXP-019-independent-reproduction-exp018.md)

## 1. Purpose and boundary

WP-C must independently reproduce the numerical Q-map definition used by the frozen EXP-018 pipeline, not merely produce a visually similar spectrogram. The independent module must not import GWpy or call `TimeSeries.q_transform` at runtime. GWpy 4.2.0 is permitted only as a test oracle on synthetic fixtures, before any real-data comparison. The production implementation should use independently authored NumPy/SciPy code and document every numerical convention.

This is not a request to copy GWpy source. GWpy is GPL-3.0-or-later, while the Library's project-wide license remains undecided. The independent implementation must be written from the mathematical specification and independently tested; source-code copying or porting is out of scope unless licensing is separately resolved. GWpy's public API describes its Q-transform as a tiled scan over Q planes followed by interpolation to a regular spectrogram ([GWpy Q-transform API](https://gwpy.readthedocs.io/en/stable/reference/gwpy.signal.qtransform/), [TimeSeries API](https://gwpy.readthedocs.io/en/stable/reference/gwpy.timeseries.TimeSeries/)).

## 2. Frozen call being reproduced

The existing EXP-018 path first extracts an 8-second, 4096-Hz context, applies the Library's existing detector-specific PSD whitening, then calls the GWpy transform with:

- `qrange=(4, 64)`, `frange=(20, 300)`, `mismatch=0.2`;
- `tres=0.002` seconds, `fres=1.0` Hz;
- `outseg=(centre-0.30, centre+0.30)`;
- `whiten=False`, `norm=False`.

The input to the independent transform is therefore the already-whitened 8-second vector. PSD estimation, interpolation, and whitening must initially be held identical to EXP-018 so WP-C isolates the Q-transform implementation.

## 3. Mathematical/numerical stages to implement independently

### 3.1 One-sided Fourier series

For an input vector of length N, duration T=N/f_s, reproduce the normalized one-sided real FFT convention:

\[
X_j=\frac{1}{N}\operatorname{rFFT}(x)_j,
\]

with positive-frequency bins (excluding DC) multiplied by two, matching the one-sided amplitude convention. The Nyquist-bin handling for even N must be checked against the pinned GWpy 4.2.0 synthetic oracle rather than guessed.

### 3.2 Q-plane bank

Define the tile mismatch spacing

\[
\delta_m=2\sqrt{m/3}.
\]

The plane bank uses `cumum=ln(Q_high/Q_low)/sqrt(2)`, `n_Q=max(ceil(cumum/delta_m),1)`, `delta_Q=cumum/n_Q`, and `Q_i=Q_low*exp(sqrt(2)*delta_Q*(i+1/2))`. For each plane, set `fcum=ln(f_high/f_low)*sqrt(2+Q^2)/2`, `n_f=max(ceil(fcum/delta_m),1)`, and `delta_f=fcum/n_f`. The centre of frequency tile `i` is the lower integer Fourier-bin multiple of `1/T` below `f_low*exp(2*(i+1/2)*delta_f/sqrt(2+Q^2))`; duplicate centres are removed. This integer-bin quantization is part of the target definition.

### 3.3 Frequency-domain tile and bi-square window

For each Q/frequency tile, define

\[
Q'=Q/\sqrt{11},\qquad
N_{\rm tiles}=2^{\lceil\log_2(2\pi T f/(Q\delta_m))\rceil},
\]

with half-width `h=int(f*T/Q')` and odd window length `2*h+1`. The bi-square window is

\[
W(k)=\left(1-x_k^2\right)^2
\frac{N_{\rm tiles}}{T f_s}
\sqrt{\frac{315Q'}{128f}},\qquad
x_k=\frac{(k/T)Q'}{f},
\]

on its finite support. The Fourier-bin indices are the rounded integer values of `k + 1 + f*T` for `k=-h,...,+h`. The padding length is `N_tiles-(2*h+1)`, split using the target's asymmetric left/right integer convention. The exact integer rounding, index offset into the one-sided Fourier vector, and asymmetric padding for odd/even padding lengths must be implemented and unit-tested explicitly.

### 3.4 Tile time series and Q-plane selection

Multiply the selected Fourier bins by the tile window, zero-pad to the prescribed power-of-two tile count, apply the frequency-order shift, and inverse FFT. With `norm=False`, the tile output is the squared complex magnitude, not median- or mean-normalized energy.

**Important selection detail:** the current EXP-018 call supplies no `gps` argument to GWpy. Consequently the Q-plane selection is made using the loudest tile over the complete 8-second input context; the requested 0.6-second `outseg` is applied later during interpolation. The independent implementation must preserve this order. Selecting the loudest plane only inside the 0.6-second target would change the algorithm.

### 3.5 Interpolation to the fixed grid

For the selected Q plane:

1. Interpolate each frequency-row energy series onto the 2-ms output time grid using a cubic interpolating spline (order 3) and the same endpoint convention.
2. Interpolate the resulting time-by-frequency surface onto the 1-Hz linear frequency grid from 20 Hz up to, but excluding, 300 Hz.
3. Return finite `float64` power with axes matching the frozen time and frequency coordinates. The existing analysis code transposes the returned time-by-frequency surface into frequency-by-time order.

The interpolation implementation and endpoint behaviour must be frozen from the pinned 4.2.0 reference and checked with exact axis assertions.

## 4. Synthetic acceptance suite — freeze before real data

Use deterministic, seeded fixtures at 4096 Hz and 8 seconds:

1. stationary sinusoids at selected frequencies inside the band;
2. a smooth chirp traversing the band;
3. a unit impulse away from the context edges;
4. stationary coloured noise with a declared analytic PSD shape;
5. a mixed chirp-plus-noise fixture to test plane selection.

For each fixture compare the independent implementation with GWpy 4.2.0 test-only output. Freeze tolerances before any EXP-018 raw-data subset is inspected. Compare axes, shapes, maximum absolute and relative errors, normalized RMS error, flattened-map correlation (diagnostic only), selected Q plane, peak coordinates, and the final band-trace correlation. A high map correlation alone is not sufficient. The independent implementation must not import GWpy; only the test module may instantiate the reference.

The synthetic test workflow must print and preserve the exact Python, NumPy, SciPy, and GWpy versions and the SHA-256 of the installed GWpy Q-transform source module. PyPI lists GWpy 4.2.0 as GPL-3.0-or-later and publishes a source-distribution SHA-256; its release page currently reports no package provenance attestation ([GWpy 4.2.0 release metadata](https://pypi.org/project/gwpy/4.2.0/)). Record the actual installed source hash rather than assuming a moving GitHub branch is identical to the release.

## 5. Real-data gate

Only after all synthetic fixtures pass may the implementation compare a predeclared deterministic subset from the frozen EXP-018 sample. Do not select the subset based on the observed Q-map outcomes. If the subset fails, report the exact stage and discrepancy; do not expand to all 18,400 maps or adjust tolerances after seeing the mismatch. If mathematical equivalence cannot be established, classify the result as an independent diagnostic rather than an independent reproduction.

## 6. Sources

- [GWpy Q-transform reference](https://gwpy.readthedocs.io/en/stable/reference/gwpy.signal.qtransform/) — tiled Q-plane and Q-tile API.
- [GWpy TimeSeries reference](https://gwpy.readthedocs.io/en/stable/reference/gwpy.timeseries.TimeSeries/) — `q_transform` arguments, output-grid interpolation, and normalization semantics.
- [GWpy 4.2.0 PyPI release](https://pypi.org/project/gwpy/4.2.0/) — exact release date, license, distribution hashes, and provenance metadata.

No numerical result or independent-reproduction claim is made by this design note.


## 7. Synthetic gate execution — 17 December 2026

The independent NumPy/SciPy implementation and five-fixture oracle suite passed [GitHub Actions run #50102899334](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50102899334). The tested environment was Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, and GWpy 4.2.0 as a test-only oracle. The installed GWpy Q-transform source SHA-256 was `21bf412ad6750a97f83ba3ae05af3ca722ef14f43a7391264c38b20d2715def4`.

The frozen acceptance limits were maximum relative-to-reference-scale map error below `2e-5` and normalized RMS error below `2e-6`, with exact time/frequency axes and finite outputs. All five fixtures passed. This does not yet validate the transform on O1 strain or the EXP-018 whitening/data path.

The next gate is a predeclared three-window comparison from the first record in the frozen EXP-018 sample. The H1/L1 source files must match the pinned outcome-blind preflight. A failure blocks expansion and must be investigated without changing the frozen tolerances.
