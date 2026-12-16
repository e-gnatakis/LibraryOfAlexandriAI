# EXP-017 — Independent O1 Record Holdout for GW150914 Cross-Detector Morphology

**Date frozen:** 16 December 2026  
**Status:** Completed descriptive holdout analysis (16 December 2026)  
**Parent:** [EXP-016 full O1 census](EXP-016-gw150914-full-o1-control-census.md) and [results](EXP-016-results-2026-12-16.md)  
**Results:** [EXP-017 completed results report](EXP-017-results-2026-12-16.md)

## 1. Research question

Does the broad-band H1/L1 Q-map morphology benchmark observed in the GW150914 event-reference window remain above the control distribution in O1 source records that were not used in EXP-008 through EXP-016?

This is a **source-record holdout** within the same O1 observing run and the same two detectors. It is not a new event, a new detector, or an independent observing run. The holdout is intended to test whether the descriptive comparison generalizes beyond the eleven records previously examined.

## 2. Frozen source population and selection

The selection input is the full-run EXP-006 metadata survey artifact:

- Workflow run: [EXP-006 full-run survey #3](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49639189330)
- Artifact ID: `16927220862`
- Artifact SHA-256: `f3bed4e55dbb8bf7dfe5e3b3e10295f039ca71f5800e2338b18248e157f8c36d`
- Candidate JSON SHA-256: `395c3dab4c6f7f1d6240a6b5f2a7d9d85ab3551eca449416303d6a1e183b19a0`
- H1 archive metadata SHA-256: `c747c0b79f34d8c88cab0522966298794f033ae5444c82b0d51d65374dafb914`
- L1 archive metadata SHA-256: `e9c3a5c221210a791a36a7c859603ce486e210fbe76dbe7d2adfc127b10c7af3`

The metadata survey contains 1,330 exact matched H1/L1 intervals; 766 meet the pre-existing minimum-detector archive duty-cycle screen of at least 90%. The eleven previously analyzed records are excluded, leaving 756 eligible candidate records.

Ten records were selected before any new strain, data-quality, injection-mask, PSD, or Q-map inspection:

1. Divide the GPS-start range of the 756 remaining candidates into ten equal-width GPS-time strata.
2. Within each stratum, rank candidates by the lexicographic SHA-256 digest of the literal ASCII string `EXP-017-v1|<gps_start>`.
3. Select the first candidate that does not overlap any of the eleven previously analyzed 4096-second records or any record already selected in this holdout.
4. Require the existing metadata screen to show at least 90% archive duty cycle in both detectors.
5. Freeze the resulting ten starts in [the selection manifest](../../data/exp017/selection-manifest.json).

The ten selected records all have 100% archive duty cycle in both detectors. This archive-level metadata screen is not a substitute for per-sample quality validation.

| Stratum | GPS start | UTC start | Candidate pool |
|---:|---:|---|---:|
| 0 | 1126649856 | 2015-09-18 22:17:19 | 68 |
| 1 | 1127718912 | 2015-10-01 07:14:55 | 99 |
| 2 | 1129070592 | 2015-10-16 22:42:55 | 96 |
| 3 | 1129979904 | 2015-10-27 11:18:07 | 66 |
| 4 | 1131642880 | 2015-11-15 17:14:23 | 76 |
| 5 | 1132744704 | 2015-11-28 11:18:07 | 61 |
| 6 | 1132937216 | 2015-11-30 16:46:39 | 93 |
| 7 | 1134575616 | 2015-12-19 15:53:19 | 77 |
| 8 | 1135489024 | 2015-12-30 05:36:47 | 74 |
| 9 | 1136275456 | 2016-01-08 08:03:59 | 46 |

The complete candidate-selection procedure is implemented in `scripts/select_gwosc_o1_exp017_holdout.py`. It verifies the frozen candidate JSON digest, population counts, deterministic hash ranking, non-overlap, and exact selected starts.

## 3. Primary benchmark and outcomes

The fixed primary benchmark is the EXP-016 event-reference zero-lag H1/L1 maximum-power band-trace correlation in 20–300 Hz:

`r_event = 0.8607`

This threshold is frozen; it must not be re-estimated or tuned using the holdout controls. The primary outcome is the number and fraction of eligible holdout controls whose zero-lag 20–300 Hz correlation is greater than or equal to 0.8607, accompanied by the complete control distribution and per-record summaries.

Secondary descriptive outcomes are the corresponding zero-lag correlations in 178–180 Hz and 54–55 Hz, using the frozen EXP-016 event-reference benchmarks 0.3496 and 0.7630. No new frequency bands, lag maximization, or threshold optimization will be introduced after viewing holdout results.

These benchmarks and bands were informed by earlier exploratory work. Therefore, this is a preselected **record-level holdout check**, not a fully blind discovery or independent replication of the frequency-band hypothesis.

## 4. Signal processing and quality controls

- Download the ten frozen official GWOSC O1 H1/L1 4096-second, 4096 Hz HDF5 records.
- Preserve source URLs, byte sizes, and SHA-256 checksums.
- Use the established EXP-015/016 strain-reading and finite-sample checks.
- Recompute DATA, CBC_CAT1, and CBC_CAT2 eligibility on the inherited 128-position candidate grid.
- Select every common H1/L1 centre passing the paired quality masks; do not subsample eligible centres.
- Estimate detector-specific PSDs locally within each 4096-second source record. Do not pool PSDs across months of O1.
- Reuse the pinned GWpy 4.2.0 Q-transform settings and exact H1/L1 coordinate matching without interpolation or resampling.
- Preserve all injection-mask states per selected window. Injection flags describe operating conditions; they do not establish causation.
- Compute SHA-256 digests for every compressed H1/L1 Q map during processing. Preserve per-window summaries, map digests, source hashes, and the complete selection manifest. The large NPZ maps may be omitted from the final artifact if their digests and regeneration provenance are retained.

The inherited candidate grid contains up to 128 GPS-spaced centres per 4096-second record. The final control count is determined by the recomputed paired quality masks; it is not assumed to be exactly 1,280.

## 5. Analysis and reporting

Report, without inferential conversion:

1. The number of eligible controls per record and in total.
2. The pooled distribution (minimum, quartiles, median, 95th percentile, maximum) of the primary 20–300 Hz correlation.
3. The number of controls at or above the frozen event benchmark 0.8607.
4. The same descriptive quantities for the two secondary bands and their frozen event benchmarks.
5. Per-record distributions to expose heterogeneity.
6. Injection-status strata and data-quality exclusions.
7. Source checksums, map digest counts, exact grid-matching diagnostics, and workflow provenance.
8. Any failed downloads, invalid windows, or deviations from protocol.

Do not calculate or label empirical exceedance fractions as p-values, false-alarm probabilities, false-alarm rates, or calibrated significance. The selected records are a deterministic stratified sample, windows within records are dependent, and the source pool itself is selected by metadata coverage. No detection claim is an intended deliverable.

## 6. Interpretation limits

- The ten records are selected from the same O1 run and the same H1/L1 detectors.
- They are a deterministic stratified holdout sample, not a random representative sample of all O1.
- The archive duty-cycle screen does not guarantee sample-level data quality.
- Controls within each record are temporally dependent and share record-local noise and PSD estimates.
- Frequency bands, Q-map methods, and the event benchmark were informed by EXP-008 through EXP-016.
- The primary benchmark comes from the earlier event reference; this is a comparison against a frozen descriptive value, not a new event observation.
- Injection flags are not causal explanations.
- No p-value, FAR, calibrated significance, or detection conclusion will be reported.

## 7. Definition of done

EXP-017 is complete. All ten frozen source pairs were downloaded and checksum-verified; sample-level quality and injection masks were recorded; all 1,248 eligible paired centres were processed; all 2,496 Q-map digests and source provenance were preserved; regression tests and the full workflow passed; and the [results report](EXP-017-results-2026-12-16.md) records the distributions, exclusions, injection strata, and interpretation limits.
