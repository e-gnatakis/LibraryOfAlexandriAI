# EXP-010 — Remaining full-O1 candidate batch

**Status:** executed successfully; results inspected; provenance metadata correction in follow-up validation  
**Date:** 2026-12-16  
**Primary data source:** GWOSC O1, 4 kHz, 4096-second H1/L1 strain files  
**Analysis:** existing GWpy 4.2.0 multi-Q pipeline with detector- and record-specific PSDs  
**Scope:** GW150914 event record plus the five EXP-006 high-duty-cycle candidates not yet analyzed in EXP-008/009

## Objective

Complete the first-pass strain analysis of the five remaining widely separated candidates selected by the EXP-006 full-O1 metadata survey. EXP-008/009 already analyzed the event record and five of the ten metadata-selected candidate intervals (four in EXP-009 and the late candidate in EXP-008). EXP-010 analyzes the other five without changing the existing Q-transform method.

This is an exploratory background diagnostic. It is not a matched-filter search, calibrated false-alarm calculation, p-value, detection significance, or independent gravitational-wave detection.

## Candidate selection and provenance

The candidates below are the five entries in the EXP-006 `selected_pairs` list that are not among the EXP-008/009 analyzed starts.

The EXP-006 workflow artifact is ID `16927220862`, ZIP SHA-256 `f3bed4e55dbb8bf7dfe5e3b3e10295f039ca71f5800e2338b18248e157f8c36d`. Its `exp006-fullrun-candidates.json` SHA-256 is `395c3dab4c6f7f1d6240a6b5f2a7d9d85ab3551eca449416303d6a1e183b19a0`. All five selected intervals have 100% metadata archive duty cycle in both detectors. This is a coarse archive-level screen, not proof of valid strain samples or clean injection conditions.

| Role | GPS start | H1 archive duty cycle | L1 archive duty cycle |
|---|---:|---:|---:|
| Remaining candidate A | 1129730048 | 100% | 100% |
| Remaining candidate B | 1130475520 | 100% | 100% |
| Remaining candidate C | 1131765760 | 100% | 100% |
| Remaining candidate D | 1134497792 | 100% | 100% |
| Remaining candidate E | 1135869952 | 100% | 100% |

The event interval at GPS 1126256640 remains the reference record. The previously analyzed EXP-008/009 candidate starts are 1127002112, 1127690240, 1129037824, 1133129728, and 1137242112; they are not duplicated in this batch.

## Analysis protocol

1. Download the official GWOSC H1 and L1 4096-second O1 HDF5 files for the event interval and all five candidate intervals.
2. Record SHA-256 hashes for every downloaded source file before analysis. Verify the pinned 32-second event reference files against their established SHA-256 values.
3. Validate detector identity, 4096 Hz sample rate, 4096-second duration, 1 Hz data-quality masks, and 1 Hz injection masks. Reject malformed files.
4. For every candidate and detector, inspect the sample-level DATA, CBC_CAT1, and CBC_CAT2 flags; report NaN fractions and the number of valid one-second PSD segments.
5. Retain only exact common H1/L1 GPS control centers whose full 8-second context is finite and passes all required data-quality flags. The event window is excluded from controls.
6. Estimate a separate detector-specific PSD for each 4096-second record using the median of valid one-second Hann periodograms from that record alone. Never pool raw Q-transform energies across records.
7. Reuse the existing Q-transform configuration unchanged: Q=4–64, 20–300 Hz, 0.002-second time resolution, 1 Hz frequency resolution, 0.6-second target window and 8-second context.
8. Preserve injection masks as explicit per-record strata. In particular, an unset `NO_CW_HW_INJ` flag means a continuous-wave hardware-injection condition is present. Do not silently label such records as injection-free or merge strata without analysis.
9. Construct the existing 16 nonzero time slides (−256 to −32 seconds and +32 to +256 seconds), requiring exact same-file GPS pairing. Do not include zero lag, cross-file pairing, or circular wrap.
10. Report pair counts, unique windows, maximum reuse, and per-record background distributions. Reused windows make time-slide pairs dependent; pair count is not an independent-trial count.

## Interpretation constraints

- The event's primary detector ranks remain within the event-containing source record.
- Each candidate interval supplies its own descriptive background distribution; no cross-record raw-energy pooling is allowed.
- Small per-record control samples produce coarse empirical ranks.
- Zero time-slide exceedances are not a p-value, false-alarm probability, false-alarm rate, or calibrated significance estimate.
- This experiment does not reproduce the LIGO/Virgo/KAGRA collaboration detection pipeline and cannot establish an independent detection.

## Execution

The dedicated workflow is `.github/workflows/reproduce-gw150914-exp010-remaining-o1-candidates.yml`. It runs the existing background and time-slide deterministic test suites, performs the six-record analysis, computes the time-slide summaries, and preserves machine-readable JSON plus source hashes.

The workflow uses the new `--no-plot` option so this experiment produces no plots or image artifacts. The scientific analysis and machine-readable outputs remain the deliverables.

## Execution results — 16 December 2026

The dedicated [EXP-010 workflow run #6](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49714410375) completed successfully. Its [machine-readable artifact](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49714410375/artifacts/16961278045) was downloaded and inspected.

### Data and control coverage

- Six matched 4096-second H1/L1 intervals were processed: the event record and all five remaining candidates.
- The analysis retained **733 exact common H1/L1 control centres**: event 121; candidates 128, 128, 101, 128, and 127.
- Per-record PSD-valid seconds totalled **24,481 for H1** and **24,387 for L1**.
- The event L1 file contained 4.614% NaNs overall; invalid contexts were excluded. The event context itself passed the finite-sample and required DQ checks.
- The overlapping 32-second event excerpts had correlations 1.0 (H1) and 0.9999999999999996 (L1) against the pinned v3 references, with relative RMS differences approximately 2.84e-12 and 2.85e-12. This is an overlap comparison, not proof that the full releases are identical.

### Event-record ranks

The event Q-transform maximum occurred at 73 Hz in H1 and 179 Hz in L1. The peak offsets from the event-window centre were −15.987 ms and −3.986 ms respectively.

Against the 121 controls in the event record, both detector peaks had within-record midrank percentile **1.0000**. The event-to-maximum-control ratios were 1.0253 (H1) and 1.9398 (L1), with zero controls at or above either event peak. These are sample ranks from a small, selected control set—not calibrated significance.

### Time-slide result

The downstream time-slide output contains **10,940 same-file nonzero-shift pairs** across 16 offsets. The event's within-record joint statistic is 1.0000; the maximum constructed slide statistic is 0.99609375, with zero observed pairs at or above the event. Each control window can be reused up to 16 times. Therefore 10,940 is a pair count, not an independent-trial count; the empirical zero-exceedance fraction is not a p-value, false-alarm probability, false-alarm rate, or calibrated significance estimate.

### Highest control-window peaks by source interval

The largest control-window peak in each record is listed below to identify follow-up targets. These are **within-record maxima**, not cross-record comparisons: each record has its own PSD normalization, so raw Q-energy magnitudes must not be ranked across different GPS intervals.

| Detector | GPS interval | Maximum control Q energy | Frequency | Control centre GPS |
|---|---:|---:|---:|---:|
| H1 | 1126256640 (event) | 4.2732e-7 | 51 Hz | 1126259792 |
| H1 | 1129730048 | 2.4722e-7 | 53 Hz | 1129732464 |
| H1 | 1130475520 | 3.6327e-7 | 51 Hz | 1130476976 |
| H1 | 1131765760 | 7.3071e-7 | 52 Hz | 1131766000 |
| H1 | 1134497792 | 3.3677e-7 | 53 Hz | 1134498864 |
| H1 | 1135869952 | 3.4818e-7 | 53 Hz | 1135873712 |
| L1 | 1126256640 (event) | 9.5556e-8 | 56 Hz | 1126259376 |
| L1 | 1129730048 | 4.3991e-6 | 54 Hz | 1129732720 |
| L1 | 1130475520 | 2.3277e-7 | 52 Hz | 1130477200 |
| L1 | 1131765760 | 7.2823e-7 | 54 Hz | 1131767696 |
| L1 | 1134497792 | 3.5819e-7 | 55 Hz | 1134501840 |
| L1 | 1135869952 | 5.3913e-6 | 178 Hz | 1135873488 |

The two L1 maxima at GPS 1129730048 and 1135869952 are the highest-priority inspection targets. The latter is near the 179 Hz event L1 peak in frequency, but it occurs in a different source interval with its own PSD and the same CW-injection flag condition. Frequency proximity alone is not evidence of a shared physical origin. The H1 maximum at GPS 1131765760 is also the largest H1 candidate-record control, but its raw energy is not directly comparable with the event-record value.

### Secondary inspection of the two largest L1 peaks

The top ten L1 control-window maxima in the GPS 1129730048 record cluster tightly at **54–55 Hz**. The first is 4.3991e-6 at 54 Hz; the next several are also in the 54–55 Hz band and remain above 2.2e-6. This repeated narrow frequency concentration across multiple control centres is consistent with a record-local narrowband contaminant, but the peak summaries alone do not identify its source.

The GPS 1135869952 L1 record behaves differently: its 178 Hz maximum is 5.3913e-6, while the next-highest control is 4.8870e-7 at 55 Hz. The 178 Hz peak is therefore an isolated outlier within that record's sampled controls. It occurs 234 ms before the control centre, near—but not equal to—the 179 Hz event L1 peak. The event peak is only about 4 ms from the event centre. The differing timing morphology and the different source interval mean frequency proximity is not evidence that these are the same phenomenon.

At the exact GPS centres of these two L1 maxima, the paired H1 windows peak at 235 Hz and 52 Hz respectively, rather than at the L1 peak frequencies. The current summaries therefore show no same-frequency H1/L1 coincidence at those centres. This is not a full cross-detector morphology test.

These observations refine the next experiment: inspect the raw time-frequency neighbourhoods of the 54–55 Hz cluster and the isolated 178 Hz peak; compare each with injection-aware spectral features and nearby controls; and retain detector-specific timing/frequency information. Do not remove bins, notch frequencies, or relabel data after seeing the peaks in the primary EXP-010 result.

### Injection-condition limitation

The injection masks are a major limitation, not a footnote:

- The event H1 record has `NO_CW_HW_INJ` set throughout.
- The event L1 record has `NO_CW_HW_INJ` unset throughout.
- All five candidate H1 records and all five candidate L1 records have `NO_CW_HW_INJ` unset throughout.

An unset `NO_CW_HW_INJ` flag denotes a continuous-wave hardware-injection condition. Consequently, every L1 interval and all five candidate H1 intervals retain that condition. They must not be described as clean, injection-free background. Some L1 candidate controls also contain unusually large Q-transform maxima; their physical cause has not been established.

### Interpretation

EXP-010 completes the planned first-pass analysis of the five remaining metadata-selected candidates. It does **not** establish that the event peak is astrophysical, does not remove or model the continuous-wave hardware injection, and does not provide a calibrated noise-background distribution. The next scientific step is to investigate injection-conditioned control strata and the extreme candidate windows without retrospectively changing the primary protocol or presenting dependent time slides as independent trials.

A follow-up code change corrects stale experiment labels in the machine-readable output: the background result now accepts the enclosing experiment identifier, and the time-slide result uses input-agnostic provenance text. The corrected [EXP-010 workflow run #11](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49717690650) passed its deterministic tests, six-record numerical analysis, time-slide calculation, and artifact upload. Its [artifact #16962343172](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49717690650/artifacts/16962343172) was inspected: both JSON outputs identify `EXP-010`, and the time-slide status is `computed_from_input_control_peak_records`. The reproduced output retained 10,940 pairs, event statistic 1.0000, maximum slide statistic 0.99609375, and zero event-or-above pairs. A further run is checking the final compatibility refinement that preserves legacy titles when no experiment label is supplied.

