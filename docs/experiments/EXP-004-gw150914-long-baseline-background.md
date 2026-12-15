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
- L1, first segment: https://gwosc.org/archive/data/O1/1126170624/L-L1_LOSC_4_V1-1126256640-4096.hdf5
- H1, adjacent segment: https://gwosc.org/archive/data/O1/1126170624/H-H1_LOSC_4_V1-1126260736-4096.hdf5
- L1, adjacent segment: https://gwosc.org/archive/data/O1/1126170624/L-L1_LOSC_4_V1-1126260736-4096.hdf5
- [GWOSC 24-hour archive listing for H1](https://gwosc.org/archive/links/O1/H1/1126224017/1126310417/html/) and [L1](https://gwosc.org/archive/links/O1/L1/1126224017/1126310417/html/).
- Pinned 32-second v3 references used for the overlap check: H1 and L1, GPS start 1126259447; SHA-256 values are the same ones pinned in EXP-003.

The two matched 4096-second file pairs begin at GPS 1126256640 and 1126260736, respectively, and are contiguous. The overlapping 32-second event segment is compared directly against the pinned v3 references; this avoids assuming that similarly timed files from different release labels are byte-identical.

| Detector | GPS start | Bytes | SHA-256 |
|---|---:|---:|---|
| H1 | 1126256640 | 130,159,479 | 30ad150a40c911e24652f2ffc2f8e7a92bb60d579531dde3160f475bb306c41a |
| L1 | 1126256640 | 120,033,701 | b6896cb749931cfc0c35fb01e750f1c4e6847830122f9afa5640ebc78e97f384 |
| H1 | 1126260736 | 130,163,634 | dbe78f86a93f8a6791deb531c1365b9ce134a752e56971204640c04260502177 |
| L1 | 1126260736 | 122,190,791 | 56b209815a4019ea09e6a5259897bc131087477fa59a041c5bdd49f8432093c6 |

The O1 release is distributed under CC BY 4.0; retain the GWOSC attribution and acknowledgement.

The archive listing reports 100% DATA for H1 and 95.4% for L1 in the first pair; in the adjacent pair it reports 100% for H1 and 96.6% for L1. The downloaded L1 files contain NaN samples (4.614% in the first file and 3.442% in the adjacent file). These gaps must be excluded, not interpolated into apparently valid strain.

## Method

1. Download two matched, contiguous pairs of official 4096-second, 4 kHz HDF5 files; verify the first pair's API-reported byte sizes and preserve SHA-256 hashes for all four files.
2. Download the pinned 32-second GWOSC v3 event files, verify their EXP-003 SHA-256 values, and compare the overlapping 131,072 samples in each detector.
3. Decode the HDF5 1 Hz data-quality and hardware-injection masks. Require DATA, CBC_CAT1, and CBC_CAT2 to pass throughout each eight-second context.
4. Reject any event or control context containing a non-finite strain sample.
5. Estimate a detector-specific fixed PSD as the median of one-second Hann periodograms from finite, data-quality-passing seconds across both 4096-second records.
6. Apply that same detector PSD to whiten every equal-length eight-second context. Do not re-estimate or re-normalize the spectrum independently for each event/control window.
7. Compute the GWpy 4.2.0 multi-Q transform with Q=4–64, 20–300 Hz, norm=False, 0.002-second time resolution, and 1 Hz frequency resolution. Extract the maximum raw Q energy only within the central 0.6-second target window.
8. Evaluate the event and up to 128 deterministic control windows per matched file interval, nominally 32 seconds apart. Use identical control GPS centers for H1 and L1. Skip contexts failing either detector's finite-sample or data-quality checks and exclude controls within 16 seconds of the event.
9. Report the event's rank and the fraction of sampled controls whose maximum is at least as large. This is a descriptive sample statistic only.

## Executed result

The initial single-segment analysis passed in [run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49513970630) and repeat [run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514058481), producing 121 common controls. The extended, two-segment analysis passed in [run #13](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49515492387), with all six dedicated numerical tests passing. The overlapping 32-second v3 comparison and checksums also passed in [run #8](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514646710). Repository validation passed in [run #292](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49515492778).

The two-segment analysis retained **244 common valid control windows**: 121 from the first file pair (GPS 1126256640) and 123 from the adjacent pair (GPS 1126260736). The same control centers were used for H1 and L1, with 32-second nominal spacing and identical 0.6-second target windows.

- H1: event maximum raw Q energy 4.23218e-7 at 73 Hz; largest sampled control 3.96983e-7; event/control-maximum ratio **1.066**. No sampled control equalled or exceeded the event. The event is about 6.6% above the largest sampled control.
- L1: event maximum raw Q energy 1.76502e-7 at 180 Hz; largest sampled control 1.90496e-7; event/control-maximum ratio **0.927**. One of 244 controls exceeded the event, so the event ranks **2nd**, not 1st.
- The strongest H1 control was similar in both segments (3.96052e-7 and 3.96983e-7). The strongest L1 control came from the second segment (1.90496e-7), substantially above the largest control in the first segment (1.03861e-7). This is evidence that the sampled background varies over time; it is not evidence that the control is a gravitational-wave event.
- Event peak times were 15.99 ms before the chosen center in H1 and 3.99 ms before it in L1. These Q-map maxima are not inter-detector arrival-time estimates. The peak frequencies also differ, so this statistic alone does not establish a coherent two-detector signal.
- The combined PSD used 8,190 valid one-second segments for H1 and 7,862 for L1. H1 had no NaN samples in either file. L1 had NaN fractions of 4.614% and 3.442% in the first and adjacent files, respectively; invalid contexts were excluded.
- The L1 NO_CW_HW_INJ flag was unset for all 4,096 seconds in both files, while the H1 flag was set throughout both. The L1 continuous-wave injection condition therefore remains present in the event and background sample.
- The 131,072-sample overlap comparison found correlation 1.0 for H1 and 0.9999999999999996 for L1. Relative RMS differences were 2.8394e-12 (H1) and 2.8544e-12 (L1); maximum absolute differences were 6.13e-30 and 1.57e-29. The excerpts are not bitwise identical, but agree to near numerical precision. This does not establish identity of the complete files.

The empirical exceedance counts are 0/244 for H1 and 1/244 for L1. The sample resolution is approximately 1/244 (0.41%). These are descriptive ranks, not p-values, calibrated tail probabilities, false-alarm rates, or detection significance. In particular, L1's event is not the largest sampled Q peak, and H1's 6.6% margin is modest. The expanded sample therefore does **not** establish a strong two-detector Q-transform separation.
## Hardware injections

The L1 injection mask is retained and reported. The O1 data release records a continuous-wave hardware-injection condition in L1. This analysis does not silently remove that component or assume that a line is absent. Because the same long record supplies the PSD and the controls, the persistent condition is represented in both event and background windows, but nonstationarity and any event-time change still require separate investigation.

## Acceptance criteria

- The official data files pass size checks and are recorded by SHA-256.
- The event context passes finite-sample and required DQ checks in both detectors.
- At least 50 common, valid control windows are available across the matched file intervals, with the per-segment counts recorded.
- Every compared window has the same duration, context length, Q range, frequency range, resolution, whitening PSD convention, and raw-energy normalization.
- Results are emitted as machine-readable JSON and a background histogram.
- Unit tests cover DQ rejection, invalid-window exclusion, multi-segment selection, fixed-PSD whitening, release-overlap comparison, and descriptive-rank semantics.

## Interpretation limits

- A sampled-window exceedance fraction is not a p-value, false-alarm probability, false-alarm rate, or detection significance.
- The selected windows are not guaranteed to be statistically independent or stationary; 32-second spacing reduces overlap but does not establish independence. The much larger L1 control in the adjacent segment demonstrates that background variability matters.
- The L1 continuous-wave injection condition remains present and is not removed.
- The overlapping 32-second event excerpts agree to relative RMS differences of approximately 2.8e-12 but are not bitwise identical; the full 4096-second and 32-second files are not claimed to be identical.
- This is not matched filtering, parameter estimation, an independent astrophysical detection, or a proof of source origin.

## Implementation

- Analysis: scripts/analyze_gw150914_background.py
- Tests: tests/test_gw150914_background.py
- Workflow: .github/workflows/reproduce-gw150914-background.yml


## Three-segment extension — run #14

The analysis was extended with a third matched 4096-second O1 H1/L1 file pair beginning at GPS 1126309888, approximately 13.65 hours after the first pair. The successful [three-segment workflow run #14](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49516122979) downloaded all six official files, passed the dedicated tests, completed the Q-transform analysis, and preserved JSON results and a plot in artifact `16867483399`.

The extension retained **372 common valid control windows**: 121 from GPS 1126256640, 123 from GPS 1126260736, and 128 from GPS 1126309888. The combined fixed PSD used 12,284 valid one-second segments for H1 and 11,958 for L1.

| Diagnostic | H1 | L1 |
|---|---:|---:|
| Event maximum raw Q energy | 4.59980e-7 at 73 Hz | 1.79544e-7 at 180 Hz |
| Largest of 372 control peaks | 4.43375e-7 | 2.22757e-7 |
| Event / largest-control ratio | **1.037** | **0.806** |
| Controls at or above event | 0 / 372 | 1 / 372 |
| Descriptive rank | 1st | 2nd |

The H1 event remains the largest sampled value, but its margin over the largest control is now only **3.7%**, down from 6.6% in the two-segment sample. The L1 event remains second; its largest control is about 24.1% above the event. These are ranks in this selected sample, not calibrated tail probabilities or significance estimates.

The third segment's maximum control was lower than the maxima in the first two segments for both detectors: H1 2.81904e-7 and L1 1.22381e-7. This reinforces the need to model temporal variation rather than treating pooled windows as identically distributed. It does not by itself identify the cause of the variation.

All three L1 files have the `NO_CW_HW_INJ` flag unset throughout, so the continuous-wave hardware-injection condition remains present across all three records. The third H1 file has a mixed `NO_BURST_HW_INJ` flag (set for 4094 of 4096 seconds); the other reported H1 injection flags are set throughout. The third L1 file has no NaN samples; the first two retain NaN fractions of 4.614% and 3.442%, with invalid contexts excluded. The six source-file SHA-256 values are preserved in the run artifact's `data/exp004/SHA256SUMS`.

## Independent full-workflow reproduction — run #20

The complete three-segment workflow was executed again from a fresh GitHub Actions runner in [run #20](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637225669). All stages succeeded: dependency installation, dedicated numerical tests, download of all official GWOSC files, quality-aware Q-transform analysis, and artifact preservation.

The new run independently downloaded the same six H1/L1 4096-second files and two 32-second v3 reference files. All eight SHA-256 values match the prior run #14 manifest. The new machine-readable exp004-results.json is byte-for-byte identical to run #14, with SHA-256 `1eae3a0f037e2fd45e908c612c9df3cac82651bf7f9509a35ec258ff2caac29d`. The SHA-256 manifest is also byte-for-byte identical. The new artifact is `exp004-gw150914-background`, artifact ID `16925692637`, archive SHA-256 `9f029e8cb0529bc5a2736a12ba63692902b95d72115b75433124b4fd89292839`.

This establishes repeatability of this specific fixed-input analysis and software environment across two separate workflow executions. It does not strengthen the astrophysical interpretation, remove the persistent L1 injection condition, or convert the descriptive ranks into calibrated significance.

**Updated conclusion:** adding a distant third segment further reduces H1's already modest event/control margin and leaves L1 below one sampled background peak. EXP-004 therefore does not demonstrate a strong two-detector Q-transform separation. The pooled 372-window exceedance counts (0/372 H1, 1/372 L1) remain descriptive only: the windows are not established as independent or stationary, and this analysis is not a p-value, false-alarm rate, matched-filter significance, parameter estimation, or independent detection.
