# EXP-008 — GW150914 full-O1 segment-local PSD candidate pilot

**Status:** full-data reproduction and downstream per-record time-slide analysis completed  
**Domain:** gravitational-wave data analysis  
**Target:** GW150914 event interval plus two widely separated O1 background candidate intervals  
**Source:** official GWOSC O1 4 kHz, 4096-second H1/L1 strain files

## Research question

Does the segment-local PSD and quality-screening workflow validated in EXP-007 operate consistently on two additional, widely separated O1 intervals selected by the EXP-006 metadata survey? Do their per-sample quality flags and hardware-injection masks support treating them as interchangeable background records?

This is a background-method pilot, not a search for another astrophysical event. The two candidate intervals do not contain a target event selected by this experiment.

## Selected intervals

| Role | GPS start | EXP-006 selection |
|---|---:|---|
| Event reference | 1126256640 | Existing event-containing interval |
| Early candidate | 1127002112 | Widely spaced, 100% metadata duty cycle in H1/L1 |
| Late candidate | 1137242112 | Widely spaced, 100% metadata duty cycle in H1/L1 |

Each record is 4096 seconds at 4096 Hz. The six full strain files were downloaded again from official GWOSC endpoints during the workflow. The 32-second event v3 files were also downloaded and checked against pinned SHA-256 values to preserve the EXP-007 overlap-compatibility check.

## Method

- Use the EXP-007 per-record PSD method: detector-specific median of valid one-second Hann periodograms inside each 4096-second record.
- Use the same Q-transform configuration: GWpy 4.2.0 multi-Q, Q=4–64, 20–300 Hz, 0.002-second time resolution, 1 Hz frequency resolution.
- Use 0.6-second target windows with eight-second quality context.
- Require finite samples and DATA, CBC_CAT1, and CBC_CAT2 flags throughout each context.
- Select common H1/L1 control centres within each exact matching source interval, nominally 32 seconds apart, up to 128 per record.
- Rank raw Q-energy peaks only within their own source record. Do not pool raw energies across independently normalized records.
- Run the existing EXP-005 time-slide method with 16 nonzero shifts from −256 to +256 seconds in 32-second increments, with exact-GPS and same-file pairing only.

## Data quality and PSD coverage

All three records passed the per-sample finite-data and required quality-flag selection for the retained common control windows. Candidate-file NaN fractions are zero in both detectors. The event L1 file retains the previously observed 4.614% NaN fraction; invalid contexts are excluded.

| Detector | Event record | Early candidate | Late candidate |
|---|---:|---:|---:|
| H1 valid PSD seconds | 4095 | 4094 | 4096 |
| L1 valid PSD seconds | 3907 | 4096 | 4092 |
| Common valid control windows | 121 | 128 | 128 |

The candidate segments therefore provide 128 common valid windows each, compared with 121 in the event interval.

## Hardware-injection flags

The five decoded injection-mask classes were inspected for every record.

- Event interval: H1 has all five `NO_*_HW_INJ` flags set throughout. L1 has `NO_CW_HW_INJ` unset throughout; the continuous-wave hardware-injection condition remains present.
- Early candidate (GPS 1127002112): all five `NO_*_HW_INJ` flags are set throughout in both H1 and L1.
- Late candidate (GPS 1137242112): `NO_CW_HW_INJ` is unset throughout in both H1 and L1. The other four inspected flags are set throughout.

The early candidate is therefore the cleaner of these two additional intervals with respect to the inspected injection masks. The late candidate must remain separately labelled as a CW-injection-present interval; it must not be silently pooled with the early candidate as if detector conditions were equivalent.

## Within-record control distributions

There are 377 common valid control windows in total: 121 in the event interval and 128 in each candidate interval. The following raw Q-energy summaries are reported separately for each detector and record. Raw energies are not directly compared across records or detectors.

| GPS start | Detector | Median | p95 | p99 | Maximum |
|---:|---|---:|---:|---:|---:|
| 1126256640 | H1 | 4.7011×10⁻⁸ | 1.3000×10⁻⁷ | 2.9302×10⁻⁷ | 4.2732×10⁻⁷ |
| 1126256640 | L1 | 4.2725×10⁻⁸ | 6.4012×10⁻⁸ | 8.1294×10⁻⁸ | 9.5556×10⁻⁸ |
| 1127002112 | H1 | 5.1356×10⁻⁸ | 1.9013×10⁻⁷ | 2.6574×10⁻⁷ | 3.7895×10⁻⁷ |
| 1127002112 | L1 | 7.3759×10⁻⁸ | 3.1955×10⁻⁷ | 5.3727×10⁻⁷ | 8.8489×10⁻⁷ |
| 1137242112 | H1 | 4.9634×10⁻⁸ | 2.4062×10⁻⁷ | 2.8376×10⁻⁷ | 3.2012×10⁻⁷ |
| 1137242112 | L1 | 1.7312×10⁻⁷ | 4.0050×10⁻⁷ | 5.2939×10⁻⁷ | 5.5757×10⁻⁷ |

The L1 control distribution differs substantially across the selected records. This is a practical reason to retain per-record normalization and injection-condition stratification rather than assume a stationary pooled background.

## Per-record time-slide background

The downstream time-slide run uses the per-record percentile ranks. Its output summarizes the joint statistic (minimum of H1 and L1 midrank percentiles) separately for each source record.

| GPS start | Role | Controls per detector | Pairs | Joint median | Joint p95 | Joint p99 | Maximum |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1126256640 | Event interval | 121 | 1848 | 0.29339 | 0.77810 | 0.90107 | 0.96281 |
| 1127002112 | Early candidate | 128 | 1976 | 0.29297 | 0.76953 | 0.91992 | 0.98047 |
| 1137242112 | Late candidate | 128 | 1976 | 0.30859 | 0.76953 | 0.87891 | 0.98047 |

Across all three records there are 5,800 exact-GPS, same-file time-slide pairs. Each window is reused up to 16 times. The event has H1 and L1 within-record percentiles of 1.0000 and joint statistic 1.0000; no constructed pair reaches it. This is a descriptive comparison only. Reused windows make pairs dependent, and the per-record empirical distributions are small and temporally correlated. The zero-exceedance count is not a p-value, false-alarm probability, false-alarm rate, or calibrated significance estimate.

## Reproduction and artifacts

- Full-data candidate pilot: [EXP-008 workflow run #49703781533](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703781533), successful.
- Per-record time-slide reproduction: [run #49704412587](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704412587), successful; 13 deterministic tests passed.
- Repository validation after the implementation: [run #49704412272](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704412272), successful.
- Full-data artifact ID: `16956353008`; ZIP SHA-256: `465377a500569587366c92c8c771ee1d23f48b89913a9b8f962d6693e52ea2de`.
- Full-data result JSON SHA-256: `edcb1b89161c9265807d00c34e574aad137eb668e01f864e5d4482e9e12cad09`.
- Time-slide artifact ID: `16956543110`; ZIP SHA-256: `da532111cd98f35576e33f5c8f80bbd68eadca05d8fd57cb1eef99daa687af15`.
- Time-slide result JSON SHA-256: `79d10d234a065c0578ee087f2bd8dd7640013f1766c6ca3f8f6e1dfa815313d0`.

## Interpretation boundary

The pilot confirms that the per-record PSD, sample-quality, injection-mask, and within-record time-slide workflow can be applied to two additional O1 intervals. It also confirms that nominally 100%-duty metadata candidates can have different injection conditions, and that detector background distributions differ across selected records. The candidate intervals are controls, not additional astrophysical events. The analysis is not matched filtering, parameter estimation, a calibrated false-alarm study, or an independent detection.

## Next experiment

Extend the pilot in controlled batches to additional EXP-006 candidates. Preserve per-record PSDs, sample-level quality masks, injection-condition labels, and per-record background summaries. Before any pooled interpretation, stratify or exclude intervals with incompatible hardware-injection conditions and investigate temporal non-stationarity. Do not turn the growing number of time-slide pairs into an assumed independent-trial count.
