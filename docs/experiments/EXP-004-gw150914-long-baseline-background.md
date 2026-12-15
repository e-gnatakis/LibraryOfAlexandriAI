# EXP-004 — GW150914 long-baseline Q-transform background characterization

**Status:** implementation and full-data reproduction pending  
**Type:** observational-data analysis / time-frequency background comparison  
**Domain:** gravitational-wave astrophysics  
**Target:** GW150914, H1 and L1

## Research question

How does the event-centred Q-transform peak compare with a larger, quality-screened sample of equal-duration windows from the surrounding 4096-second GWOSC strain record?

This experiment extends EXP-003's 32-second timing and Q-transform pilot. It is designed to replace the four-window descriptive comparison with a longer-baseline, reproducible sample. It is not designed to calculate a calibrated false-alarm rate.

## Data

The official GWOSC event strain-file API lists 4096-second, 4 kHz HDF5 records for both detectors:

- API: https://gwosc.org/api/v2/events/GW150914/strain-files?format=api
- H1: https://gwosc.org/archive/data/O1/1126170624/H-H1_LOSC_4_V1-1126256640-4096.hdf5
- L1: https://gwosc.org/archive/data/O1/1126170624/L-L1_LOSC_4_V1-1126256640-4096.hdf5

Both files begin at GPS 1126256640. The official API reports file sizes of 130,159,479 bytes (H1) and 120,033,701 bytes (L1). The O1 release is distributed under CC BY 4.0; retain the GWOSC attribution and acknowledgement.

The API reports a 100% duty cycle for H1 and 95.3857421875% for L1. The L1 file contains NaN samples. These gaps must be excluded, not interpolated into apparently valid strain.

## Method

1. Download the two official 4096-second, 4 kHz HDF5 files; verify the API-reported byte sizes and preserve SHA-256 hashes.
2. Decode the HDF5 1 Hz data-quality and hardware-injection masks. Require DATA, CBC_CAT1, and CBC_CAT2 to pass throughout each eight-second context.
3. Reject any event or control context containing a non-finite strain sample.
4. Estimate a detector-specific fixed PSD as the median of one-second Hann periodograms from finite, data-quality-passing seconds across the full record.
5. Apply that same detector PSD to whiten every equal-length eight-second context. Do not re-estimate or re-normalize the spectrum independently for each event/control window.
6. Compute the GWpy 4.2.0 multi-Q transform with Q=4–64, 20–300 Hz, norm=False, 0.002-second time resolution, and 1 Hz frequency resolution. Extract the maximum raw Q energy only within the central 0.6-second target window.
7. Evaluate the event and up to 128 deterministic control windows nominally 32 seconds apart. Use identical control GPS centers for H1 and L1. Skip contexts failing either detector's finite-sample or data-quality checks and exclude controls within 16 seconds of the event.
8. Report the event's rank and the fraction of sampled controls whose maximum is at least as large. This is a descriptive sample statistic only.

## Hardware injections

The L1 injection mask is retained and reported. The O1 data release records a continuous-wave hardware-injection condition in L1. This analysis does not silently remove that component or assume that a line is absent. Because the same long record supplies the PSD and the controls, the persistent condition is represented in both event and background windows, but nonstationarity and any event-time change still require separate investigation.

## Acceptance criteria

- The official data files pass size checks and are recorded by SHA-256.
- The event context passes finite-sample and required DQ checks in both detectors.
- At least 50 common, valid control windows are available.
- Every compared window has the same duration, context length, Q range, frequency range, resolution, whitening PSD convention, and raw-energy normalization.
- Results are emitted as machine-readable JSON and a background histogram.
- Unit tests cover DQ rejection, invalid-window exclusion, and fixed-PSD whitening.

## Interpretation limits

- A sampled-window exceedance fraction is not a p-value, false-alarm probability, false-alarm rate, or detection significance.
- The selected windows are not guaranteed to be statistically independent or stationary; 32-second spacing reduces overlap but does not establish independence.
- The L1 continuous-wave injection condition remains present and is not removed.
- The 4096-second O1 archive is not asserted to be byte-identical to the separate 32-second GWOSC v3 files used in EXP-003.
- This is not matched filtering, parameter estimation, an independent astrophysical detection, or a proof of source origin.

## Implementation

- Analysis: scripts/analyze_gw150914_background.py
- Tests: tests/test_gw150914_background.py
- Workflow: .github/workflows/reproduce-gw150914-background.yml
