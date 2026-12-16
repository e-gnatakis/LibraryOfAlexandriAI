# EXP-009 — Expanded O1 segment-local PSD and time-slide pilot

**Status:** completed; reproducible artifacts preserved  
**Date:** 2026-12-16  
**Primary data source:** GWOSC O1, 4 kHz, 4096-second H1/L1 strain files  
**Analysis:** GWpy 4.2.0 multi-Q transform, Q=4–64, 20–300 Hz, per-record detector-specific PSD  
**Scope:** event-containing record plus four widely separated O1 candidate records

## Objective

Extend the segment-local PSD and time-slide workflow validated in EXP-007/008 to five matched O1 H1/L1 intervals. The purpose is to test whether the earlier descriptive event-versus-background ordering persists across a broader, explicitly quality-screened sample, while retaining per-record normalization and injection-condition labels.

This is an exploratory Q-transform background diagnostic. It is not a matched-filter search, calibrated false-alarm calculation, p-value, detection significance, or independent gravitational-wave detection.

## Pinned execution and artifacts

- Full-data workflow: [EXP-009 run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704787520)
- Time-slide workflow: [EXP-009 time-slide run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49707768193)
- Repository validation after workflow implementation: [validation run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49707768163)
- Full-data artifact ID: `16956103573`; ZIP SHA-256: `6763e801d2555455296a42bd08638c8f16cfcb1365f1de41681954b30a158bc0`.
- Full-data result JSON SHA-256: `ee2b4db0e7b372795ef89a86b4a9eb13d689347c2deadbf7fad1b7112e05038e`.
- Time-slide artifact ID: `16958422476`; ZIP SHA-256: `61a9b3448734a5acb782f9bd84e525f4f73b5d44da85093f25f447a52d49dfd3`.
- Time-slide result JSON SHA-256: `2af5b9c8b5c48ebd6ec855a80500463c4fed3f9a2235250fd33a85a2582cc9b3`.
- The time-slide workflow verified both the downloaded artifact ZIP and the extracted source result JSON against these pinned hashes before analysis.
- All 13 deterministic time-slide tests passed.

The shared segment-local analysis implementation still labels its internal source result as EXP-007; EXP-009 is the five-record data extension and its separately named, hash-pinned workflow/artifact. The time-slide output carries the EXP-009 label. No Q-transform values were altered during time-slide post-processing.

## Source intervals

All records are official GWOSC O1 H1/L1 4096-second, 4096-Hz files. The event-containing interval is retained as the reference; the other four were selected from the EXP-006 full-O1 metadata survey.

| Role | GPS start | Common valid controls |
|---|---:|---:|
| Event reference | 1126256640 | 121 |
| Early candidate (EXP-008) | 1127002112 | 128 |
| Candidate | 1127690240 | 126 |
| Candidate | 1129037824 | 116 |
| Candidate | 1133129728 | 127 |
| **Total** | **5 records** | **618** |

Controls use exact common GPS centers in both detectors, a 0.6-second target window and 8-second context. A control is retained only when samples are finite and DATA, CBC_CAT1, and CBC_CAT2 are valid across the full context. Invalid windows are excluded; the event is excluded from the control set.

### Data quality and PSD support

All five H1 records have zero NaN fraction. The event L1 record has a 4.614% NaN fraction; the four candidate L1 records have zero NaN fraction. Invalid contexts are not used.

Valid one-second PSD segments by record:

| GPS start | H1 valid seconds | L1 valid seconds |
|---:|---:|---:|
| 1126256640 | 4095 | 3907 |
| 1127002112 | 4094 | 4096 |
| 1127690240 | 4095 | 4095 |
| 1129037824 | 3736 | 4096 |
| 1133129728 | 4094 | 4096 |
| **Total** | **20114** | **20290** |

Each detector/record PSD is the median of valid one-second Hann periodograms from that same 4096-second record. Q-transform windows are whitened with the PSD belonging to their source record. Raw Q-energy values are not pooled across records as if the noise were stationary.

The overlapping 32-second event reference excerpts match the 4096-second event-record samples with correlation 1.0 in both detectors, but are not bitwise identical. Relative RMS differences are approximately 2.84e-12 (H1) and 2.85e-12 (L1), with maximum absolute differences 6.13e-30 and 1.57e-29 respectively.

## Injection-condition strata

The NO_*_HW_INJ flags are interpreted as absence flags: an unset NO_CW_HW_INJ flag indicates a continuous-wave hardware-injection condition in that record.

| GPS start | H1 CW injection flag | L1 CW injection flag | Other inspected injection flags |
|---:|---|---|---|
| 1126256640 (event) | absent | **present** | Clear throughout |
| 1127002112 | absent | absent | Clear throughout |
| 1127690240 | absent | absent | Clear throughout |
| 1129037824 | absent | **present** | Clear throughout |
| 1133129728 | **present** | **present** | Clear throughout |

The early candidate is the cleanest of the four additional intervals for the inspected injection flags. The two later intervals with a CW-injection condition are retained as separate strata, not treated as interchangeable with injection-absent intervals. These flags describe the full source records; they do not establish which individual spectral tracks contribute to any particular 0.6-second window.

## Q-transform event-versus-control comparison

The event is ranked only against controls in its own source record. Both detectors rank the event first among the 121 common valid event-record controls.

| Detector | Event peak frequency | Event / maximum same-record control | Controls at or above event |
|---|---:|---:|---:|
| H1 | 73 Hz | 1.0253× | 0 / 121 |
| L1 | 179 Hz | 1.9398× | 0 / 121 |

The H1 margin is small (about 2.5%); it should not be described as a strong separation from the event-record background. The L1 ratio is larger, but the event-record L1 CW-injection condition remains present and its effect has not been isolated.

The control peak-energy distributions vary substantially across records, especially in L1. This supports record-local PSD estimation and per-record summaries rather than pooling raw energies.

## Time-slide analysis

The time-slide postprocessor pairs H1 at time (t) with L1 at (t+Delta t), using nonzero offsets of ±32, ±64, …, ±256 seconds. Pairing is allowed only within the exact same source-file interval. There is no circular wrap and no cross-file pairing. Detector-specific midrank percentiles are computed against controls from the same source record; the coincidence statistic is the minimum of the two detector percentiles.

- Total: **9,310** exact-GPS, same-file pairs across 16 nonzero shifts.
- Pair counts by source interval: 1,848; 1,976; 1,912; 1,630; and 1,944.
- Unique H1/L1 windows used: 618 per detector.
- Maximum reuse: 16 times per detector window.
- Event H1 percentile: 1.0000.
- Event L1 percentile: 1.0000.
- Event joint statistic: **1.0000**.
- Maximum constructed time-slide joint statistic: **0.98047**.
- Pairs at or above the event statistic: **0 / 9,310**.

Per-record time-slide joint-statistic distributions:

| GPS start | Pairs | Median | 95th percentile | 99th percentile | Maximum |
|---:|---:|---:|---:|---:|---:|
| 1126256640 (event) | 1848 | 0.29339 | 0.77810 | 0.90107 | 0.96281 |
| 1127002112 | 1976 | 0.29297 | 0.76953 | 0.91992 | 0.98047 |
| 1127690240 | 1912 | 0.28968 | 0.77381 | 0.90079 | 0.97222 |
| 1129037824 | 1630 | 0.29741 | 0.75431 | 0.87500 | 0.96983 |
| 1133129728 | 1944 | 0.29528 | 0.78346 | 0.90157 | 0.98031 |

The result shows that the event outranks the constructed time-slide pairs under this particular within-record ranking procedure. It does **not** establish a calibrated probability or significance: the pairs are dependent because windows are reused up to 16 times; empirical ranks are coarse (116–128 controls per detector per record); the control cadence is finite; temporal nonstationarity is not fully modelled; and CW injection remains present in L1 for the event and two candidate records, and in H1 for the final candidate record.

## Interpretation and boundaries

1. The event's within-record detector ranks remain at the top after extending the pilot to five source intervals.
2. The H1 event-versus-control amplitude margin is small; its rank should not be mistaken for a large physical separation.
3. Per-record noise distributions differ, so within-record normalization is necessary and raw cross-record energy pooling is inappropriate.
4. Injection-present records remain explicitly identified. No causal attribution to hardware injection is made.
5. The 9,310 pairs are not 9,310 independent trials. Zero observed exceedances is not a p-value, false-alarm probability, false-alarm rate, or calibrated detection significance.
6. This is not a matched-filter search, parameter-estimation run, reproduction of the LIGO/Virgo/KAGRA detection pipeline, or independent detection.

## Reproduction commands

The full-data workflow invokes the existing background analyzer in `per-record` PSD mode with the event interval and four additional matched H1/L1 records. The time-slide workflow consumes the pinned full-data artifact, verifies both artifact and result hashes, then runs:

```bash
python scripts/analyze_gw150914_time_slides.py \
  --input source/exp009/exp009-results.json \
  --output exp009-time-slide-results.json \
  --experiment-label EXP-009
```

The 13 deterministic tests cover midrank ties, positive/negative shifts, exact GPS pairing, same-file restrictions, edge behavior, empty inputs, duplicate keys, window reuse, and within-record ranking/summaries.

## Next steps

- Extend in controlled batches to further EXP-006 candidates, prioritizing records with clean injection masks and high duty cycle while retaining injection-present strata.
- Add a larger and more carefully designed background with temporal dependence addressed explicitly.
- Compare against an independently implemented statistic or a documented matched-filter result before making any significance-related claim.
- Consider a sensitivity analysis for the shift grid and control cadence.
