# EXP-004 — GW150914 long-baseline Q-transform background characterization

**Status:** completed bounded descriptive reproduction; not a calibrated significance analysis  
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
- Pinned 32-second v3 references used for the overlap check: H1 and L1, GPS start 1126259447; SHA-256 values are the same ones pinned in EXP-003.

Both 4096-second files begin at GPS 1126256640. The overlapping 32-second event segment is compared directly against the pinned v3 references; this avoids assuming that similarly timed files from different release labels are byte-identical. The official API reports file sizes of 130,159,479 bytes (H1) and 120,033,701 bytes (L1). The O1 release is distributed under CC BY 4.0; retain the GWOSC attribution and acknowledgement.

The API reports a 100% duty cycle for H1 and 95.3857421875% for L1. The L1 file contains NaN samples. These gaps must be excluded, not interpolated into apparently valid strain.

## Method

1. Download the two official 4096-second, 4 kHz HDF5 files; verify the API-reported byte sizes and preserve SHA-256 hashes.
2. Download the pinned 32-second GWOSC v3 event files, verify their EXP-003 SHA-256 values, and compare the overlapping 131,072 samples in each detector.
3. Decode the HDF5 1 Hz data-quality and hardware-injection masks. Require DATA, CBC_CAT1, and CBC_CAT2 to pass throughout each eight-second context.
4. Reject any event or control context containing a non-finite strain sample.
5. Estimate a detector-specific fixed PSD as the median of one-second Hann periodograms from finite, data-quality-passing seconds across the full record.
6. Apply that same detector PSD to whiten every equal-length eight-second context. Do not re-estimate or re-normalize the spectrum independently for each event/control window.
7. Compute the GWpy 4.2.0 multi-Q transform with Q=4–64, 20–300 Hz, norm=False, 0.002-second time resolution, and 1 Hz frequency resolution. Extract the maximum raw Q energy only within the central 0.6-second target window.
8. Evaluate the event and up to 128 deterministic control windows nominally 32 seconds apart. Use identical control GPS centers for H1 and L1. Skip contexts failing either detector's finite-sample or data-quality checks and exclude controls within 16 seconds of the event.
9. Report the event's rank and the fraction of sampled controls whose maximum is at least as large. This is a descriptive sample statistic only.

## Executed result

The full 4096-second H1/L1 analysis completed successfully in [run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49513970630) and repeat [run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514058481). The pinned 32-second v3 overlap comparison, including checksum verification, passed in [run #8](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514646710). All dedicated numerical tests passed, and the final run preserved the JSON, histogram, and SHA-256 manifest. Repository-wide validation passed in [run #274](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514058529) and [run #283](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514646582).

- **121 common valid control windows** were retained for both detectors, with nominal 32-second spacing and identical 0.6-second target windows.
- H1: event maximum raw Q energy 4.38117e-7 at 73 Hz; largest sampled control 4.27322e-7; event/control-maximum ratio **1.025**. No control equalled or exceeded the event, but the event is only about 2.5% above the largest sampled control.
- L1: event maximum raw Q energy 1.85355e-7 at 179 Hz; largest sampled control 9.55556e-8; event/control-maximum ratio **1.940**. No sampled control equalled or exceeded the event.
- Event peak times were 15.99 ms before the chosen center in H1 and 3.99 ms before it in L1. These Q-map maxima are not inter-detector arrival-time estimates. The peak frequencies also differ, so this statistic alone does not establish a coherent two-detector signal.
- H1 supplied 4,095 valid one-second PSD segments and had no NaN samples. L1 supplied 3,907 valid PSD segments and had a 4.614% NaN fraction; invalid contexts were excluded.
- The L1 NO_CW_HW_INJ flag was unset for all 4,096 seconds, while the H1 flag was set throughout. The L1 continuous-wave injection condition therefore remains present in both the event and background sample.
- The 131,072-sample overlap comparison found correlation 1.0 for H1 and 0.9999999999999996 for L1. Relative RMS differences were 2.8394e-12 (H1) and 2.8544e-12 (L1); maximum absolute differences were 6.13e-30 and 1.57e-29, respectively. The excerpts are not bitwise identical, but they agree to near numerical precision over the overlapping event segment. This does not establish identity of the complete 4096-second and 32-second files.

The zero sampled exceedance count has a finite empirical resolution of approximately 1/121 (0.83%). It is not a p-value or a calibrated tail probability. In particular, H1's 2.5% margin over the largest sampled control is modest and should not be described as strong separation.

## Hardware injections

The L1 injection mask is retained and reported. The O1 data release records a continuous-wave hardware-injection condition in L1. This analysis does not silently remove that component or assume that a line is absent. Because the same long record supplies the PSD and the controls, the persistent condition is represented in both event and background windows, but nonstationarity and any event-time change still require separate investigation.

## Acceptance criteria

- The official data files pass size checks and are recorded by SHA-256.
- The event context passes finite-sample and required DQ checks in both detectors.
- At least 50 common, valid control windows are available.
- Every compared window has the same duration, context length, Q range, frequency range, resolution, whitening PSD convention, and raw-energy normalization.
- Results are emitted as machine-readable JSON and a background histogram.
- Unit tests cover DQ rejection, invalid-window exclusion, fixed-PSD whitening, release-overlap comparison, and descriptive-rank semantics.

## Interpretation limits

- A sampled-window exceedance fraction is not a p-value, false-alarm probability, false-alarm rate, or detection significance.
- The selected windows are not guaranteed to be statistically independent or stationary; 32-second spacing reduces overlap but does not establish independence.
- The L1 continuous-wave injection condition remains present and is not removed.
- The overlapping 32-second event excerpts agree to relative RMS differences of approximately 2.8e-12 but are not bitwise identical; the full 4096-second and 32-second files are not claimed to be identical.
- This is not matched filtering, parameter estimation, an independent astrophysical detection, or a proof of source origin.

## Implementation

- Analysis: scripts/analyze_gw150914_background.py
- Tests: tests/test_gw150914_background.py
- Workflow: .github/workflows/reproduce-gw150914-background.yml
