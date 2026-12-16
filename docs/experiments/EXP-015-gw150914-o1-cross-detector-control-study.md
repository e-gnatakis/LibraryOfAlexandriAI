# EXP-015 — Larger O1 Cross-Detector Control Study

**Status:** protocol specified; implementation and execution pending  
**Date:** 2026-12-16  
**Parent:** [EXP-006](EXP-006-gw150914-full-o1-background-candidate-survey.md), [EXP-008](EXP-008-gw150914-o1-candidate-pilot.md), [EXP-009](EXP-009-gw150914-o1-expanded-candidate-pilot.md), [EXP-010](EXP-010-gw150914-o1-remaining-candidates.md), [EXP-011](EXP-011-gw150914-targeted-qmap-morphology.md), [EXP-014](EXP-014-gw150914-qmap-coincidence-audit.md)

## Objective

Measure how often paired H1/L1 O1 control windows show time-frequency morphology resembling the paired cross-detector alignment observed in the GW150914 reference window in EXP-014. Expand from four nearby controls per selected target to a pre-specified, systematically sampled set spanning all ten EXP-006 candidate records, while retaining a separate event-record control stratum.

This is a descriptive morphology study over a deliberately selected set of O1 records. It is not a random sample of all O1, a matched-filter search, a calibrated background estimate, or a detection-significance calculation.

## Frozen source records

Use the ten candidate GPS starts selected by the EXP-006 full-O1 metadata survey:

| Candidate | GPS start |
|---:|---:|
| 1 | 1127002112 |
| 2 | 1127690240 |
| 3 | 1129037824 |
| 4 | 1129730048 |
| 5 | 1130475520 |
| 6 | 1131765760 |
| 7 | 1133129728 |
| 8 | 1134497792 |
| 9 | 1135869952 |
| 10 | 1137242112 |

Each source record is the matching official GWOSC O1 H1/L1 4 kHz, 4096-second strain pair. The event reference record at GPS 1126256640 is retained as a distinct reference/control stratum, not counted among the ten candidate records.

The source-record selection is inherited from EXP-006's deterministic farthest-point metadata heuristic. It is not random and must not be described as representative of the full O1 run.

## Control-window selection — fixed before Q-map inspection

1. Reuse the exact sample-quality and common-centre eligibility rules established in EXP-008/009/010: finite eight-second context and DATA, CBC_CAT1, and CBC_CAT2 passing throughout in both detectors; require exact common H1/L1 GPS centres within the same source record.
2. Exclude the event target centre from the event-record control list.
3. Sort eligible centres by GPS time independently within each source record.
4. Select exactly 16 centres per source record by deterministic, evenly spaced index selection across the complete sorted list. For a list of length N, select indices given by rounding 16 equally spaced positions from 0 through N−1. Fail if fewer than 16 eligible centres exist or if rounding produces duplicate indices.
5. Apply this selection to the ten candidate records and the event-record controls: 11 strata × 16 centres = **176 paired control windows**. Preserve the full eligible-centre count, selected indices, and exact GPS centres in the output.
6. Selection must use only GPS ordering and pre-existing validity masks. Do not select, reject, or replace a centre based on Q-map power, frequency, correlation, injection interpretation, or any result from EXP-011/014.
7. Keep the event reference target window as a separately labelled reference observation. Do not include it among the 176 controls.

This systematic sample reduces the concentration of controls around individual targets, but does not make windows statistically independent or turn the selected source records into a random O1 sample.

## Injection-condition stratification

For each selected paired window and each detector, inspect all five existing `NO_*_HW_INJ` flags over the full eight-second context. Preserve the per-flag state and classify the `NO_CW_HW_INJ` condition as:

- `absent`: the absence flag is set throughout the context;
- `present`: the absence flag is unset throughout the context;
- `mixed`: the flag changes within the context;
- `unknown`: the mask is missing, malformed, or cannot be aligned to the context.

Do not infer that a record is injection-free from archive duty cycle. Report H1 and L1 classifications separately and retain the four paired combinations plus mixed/unknown cases. Never merge injection strata silently. Injection flags identify operating conditions; they do not prove that a particular time-frequency feature was caused by an injection.

## Fixed Q-map and morphology analysis

Use the established EXP-011 configuration without post-hoc tuning: GWpy 4.2.0 multi-Q, Q=4–64, 20–300 Hz, 0.002-second time resolution, 1 Hz frequency resolution, 0.6-second target window, and eight-second quality context. Estimate detector-specific PSDs within each source record using the established median of valid one-second Hann periodograms. Never pool raw Q energies across detectors or source records.

For every paired control and the event reference, preserve source-file hashes, PSD provenance, Q-map hashes, exact time/frequency grids, and all exclusions. Fail on mismatched H1/L1 grids rather than silently resampling.

Pre-specified descriptive outputs:

1. H1 and L1 global Q-map peak frequency, time offset, and within-map normalized peak location.
2. Maximum-power time traces in 54–55 Hz, 178–180 Hz, and 20–300 Hz.
3. H1/L1 Pearson correlation at **zero lag** for each band (primary descriptive alignment measure).
4. Maximum correlation over ±10 ms for each band as a secondary measure; report the selected lag and the full lag range, and do not treat the maximized value as if lag had been fixed.
5. Counterpart-detector power fractions within ±1 Hz and ±10 ms of the other detector's global peak, normalized only by that counterpart map's own maximum.
6. Trace duration above 50% of each trace's own maximum and the longest contiguous duration.
7. Per-record and per-injection-stratum distributions, counts, medians, quantiles, and maxima. Keep detector- and record-specific normalization explicit.

The three frequency bands are inherited from EXP-014 and were informed by earlier exploratory findings. Therefore the analysis is pre-specified relative to EXP-015 execution, but not a blind, independent confirmation of the earlier hypotheses.

## Dependence and interpretation rules

- The 176 paired controls are selected from eleven source records; the 16 windows within a record are temporally ordered and share a common noise environment. Do not assume independent trials.
- Do not turn the number of windows, band measurements, or lag evaluations into a p-value, false-alarm probability, false-alarm rate, or significance estimate.
- Report descriptive empirical ranks only with their exact denominator and record/injection stratum. Label them as descriptive ranks, not calibrated probabilities.
- Do not pool raw Q energies across independently estimated PSDs or across H1/L1.
- A strong paired morphology does not establish astrophysical origin. Weak paired morphology does not rule out an astrophysical signal.
- The ten candidate records were selected by EXP-006's deterministic metadata heuristic and the frequency bands were informed by EXP-011–014. Results cannot be generalized to all O1 or presented as a blind test.
- Do not alter EXP-010 through EXP-014 or retroactively change their outputs.

## Reproducibility and deliverables

The implementation will add a dedicated analysis script, deterministic unit tests, and a free-only GitHub Actions workflow. The workflow must pin the upstream EXP-008/009/010 input artifacts or their immutable source manifests, verify their hashes, re-download only the required official GWOSC strain files, and preserve:

- a machine-readable EXP-015 JSON result;
- selected-centre manifest with source-record and injection-stratum metadata;
- source HDF5 SHA-256 manifest;
- Q-map SHA-256 manifest;
- test output and workflow provenance.

The exact upstream artifact IDs, ZIP hashes, and extracted result hashes must be recorded in this document after they are verified during implementation. Do not invent or infer hashes.

## Q-map grid-alignment validation note — 16 December 2026

The first full Q-map attempt (workflow run [#3](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49729117122)) downloaded all source records and passed all deterministic and inherited numerical tests, but stopped on the first paired window because the H1/L1 Q-map arrays had different shapes. This exposed an invalid assumption in the initial implementation: equal requested GWpy transform settings do not guarantee identical returned coordinate-array lengths.

The comparison now uses a monotonic coordinate intersection, with explicit tolerances of 1 microsecond in GPS time and 1 nanohertz in frequency. It compares only matched bins, reports maximum coordinate differences, matched coverage and discarded edge bins, and requires at least 95% coverage of the smaller grid on each axis. No interpolation or resampling is performed. Unit tests cover harmless endpoint-length differences, sub-microsecond GPS representation differences, and material coordinate mismatch. The full scientific run must pass before any Q-map findings are reported.

## Selection-manifest execution — 16 December 2026

The dedicated [manifest workflow run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49728554082) completed successfully. It downloaded all 22 official GWOSC H1/L1 4 kHz, 4096-second files, ran the inherited sample-quality checks, and generated the frozen selection manifest. The [workflow artifact #16966019483](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49728554082/artifacts/16966019483) has ZIP SHA-256 `d775aefe943eb032495ffd2a2509b022d93cd329d8b7edfbf053482fd40f25c6`; the manifest JSON SHA-256 is `180bcc1bbf2c7b16ba4d62460e507eeb3f2d6948c4b4db251a20ad6f06177768`.

### Validity and selected-centre counts

The eleven source records contain **1,358 eligible common H1/L1 control centres** after finite eight-second context and DATA/CBC_CAT1/CBC_CAT2 checks. Eligible counts by GPS start are 121 (event), 128, 126, 116, 128, 128, 101, 127, 128, 127, and 128. Exactly 16 GPS-order centres were selected from each record, yielding **176 paired controls**. The event reference at GPS 1126259462.422 is separately classified and is not included in the 176-control count.

All 22 downloaded files passed structural validation (4096 seconds at 4096 Hz with required 1 Hz DQ and injection masks). The event L1 file retains its known 4.614% NaN fraction; invalid contexts were excluded by the established finite-sample rule. The other twenty-one files have zero NaN fraction.

### Selected-control injection strata

Across the 176 selected paired controls, `NO_CW_HW_INJ` classifications are:

| H1 condition | L1 condition | Paired controls |
|---|---|---:|
| absent | absent | 32 |
| absent | present | 32 |
| present | absent | 0 |
| present | present | 112 |
| mixed or unknown in either detector | any | 0 |

The separate event-reference target has H1 CW injection absent and L1 CW injection present. All five `NO_*_HW_INJ` flags were preserved per selected detector/context in the manifest; the table above summarizes the primary CW flag only. These labels describe recorded operating conditions and do not attribute any Q-map feature to an injection.

This confirms that the candidate sample is injection-heterogeneous. The 112 both-present controls cannot be silently merged with the 32 both-absent controls or the 32 one-detector-present controls.

## Definition of done

EXP-015 is complete only when all 176 paired control windows and the separate event reference are either processed or explicitly excluded with reasons; all selected centres and source hashes are preserved; deterministic tests pass; the GitHub Actions workflow succeeds; the artifact is inspected; and the report distinguishes descriptive morphology from calibrated statistical evidence.

No p-value, FAR, detection significance, or independent detection claim is part of this experiment's deliverable.

## Completed execution and result report — 16 December 2026

The full workflow [run #49748864998](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49748864998) succeeded. It processed all 176 paired controls and the separate event reference, generated 354 full Q maps, and uploaded [artifact #16976800400](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49748864998/artifacts/16976800400). All 354 Q-map hashes were independently verified after download. Every map has shape 280 frequency bins × 300 time bins; all 177 H1/L1 pairs had exact matching grids, with no interpolation or bin discards.

The event-reference zero-lag H1/L1 band-trace correlations were 0.3496 (178–180 Hz), 0.8607 (20–300 Hz), and 0.7630 (54–55 Hz). One of the 176 controls exceeded the event in the 178–180 Hz zero-lag band; none exceeded it in the other two primary bands. The event exceeded all 16 same-source-record controls and all 32 controls matching its H1-absent/L1-present CW-injection status in all three primary bands. Event correlations maximized over ±10 ms exceeded all 176 controls in all three bands; these remain secondary lag-selected measures.

See the [EXP-015 results report](EXP-015-results-2026-12-16.md) for complete descriptive distributions, exact provenance hashes, injection strata, and interpretation limits. The computation is complete; the evidence remains exploratory. No p-value, false-alarm probability, false-alarm rate, calibrated significance, or detection claim is produced.
