# EXP-016 — Full Eligible O1 Cross-Detector Control Census

**Date:** 16 December 2026  
**Status:** Completed descriptive census; see [results report](EXP-016-results-2026-12-16.md)  
**Parent:** [EXP-015](EXP-015-gw150914-o1-cross-detector-control-study.md) and its [results report](EXP-015-results-2026-12-16.md)

## Objective

Replace EXP-015's 16 evenly spaced controls per source record with every eligible common H1/L1 control centre in the same eleven frozen GWOSC O1 source records. The event-reference window remains a separately classified observation and is not counted as a control.

This experiment tests whether the descriptive cross-detector Q-map morphology observed in EXP-015 remains unusual relative to a much denser census of eligible windows in the same selected source records. It does not expand the source-record population and is not a random sample of all O1.

## Frozen source population and expected scale

The source records and their GPS starts are identical to EXP-015. Each record contributes at most 128 predeclared candidate centres on the inherited GPS grid:

- Event record: 1126256640.
- Candidate records: 1127002112, 1127690240, 1129037824, 1129730048, 1130475520, 1131765760, 1133129728, 1134497792, 1135869952, and 1137242112.

EXP-015's validated common-control selection identified 1,358 eligible paired centres across these records, with per-record counts 121, 128, 126, 116, 128, 128, 101, 127, 128, 127, and 128. These are all eligible centres on the existing finite candidate grid (128 GPS-spaced candidate centres per 4096-second record, subject to the inherited event exclusion and DATA/CBC_CAT1/CBC_CAT2 quality masks); they are not every mathematically possible sliding 0.6-second window. EXP-016 recomputed eligibility from the downloaded source data rather than trusting these counts as inputs. The completed workflow found 1,358 paired controls plus one separate event-reference window, or 1,359 paired windows and 2,718 detector Q maps; the counts match the pre-run expectation. See the [full results report](EXP-016-results-2026-12-16.md).

## Methods

- Reuse the EXP-015 finite-sample and DATA/CBC_CAT1/CBC_CAT2 common H1/L1 quality-selection rules.
- Reuse the inherited 128-position GPS candidate grid per 4096-second source record, including its fixed spacing and event-exclusion rule; retain every centre on that grid that passes the paired quality masks. No quantile subsampling is performed. This is a census of the predeclared candidate grid, not a continuous-time scan.
- Reuse the same detector-specific, per-record PSD estimation and GWpy Q-transform settings as EXP-015.
- Preserve exact H1/L1 coordinate matching without interpolation or resampling.
- Keep the predeclared 178–180 Hz, 20–300 Hz, and 54–55 Hz band-trace comparisons, with zero-lag correlation primary and the ±10 ms maximum secondary.
- Preserve per-window injection-mask classifications and source-file SHA-256 values.
- Compute and record a SHA-256 digest for every generated compressed Q-map, but do not retain all 2,718 NPZ files in the workflow artifact. This avoids an estimated multi-gigabyte artifact; the full per-window numerical summaries, map digests, source checksums, and selection manifest remain in the result JSON. The Q maps can be regenerated from the frozen source files and pinned software environment.

## Analysis plan

Report the event-reference position against:
1. all eligible paired controls;
2. the same CW-injection-status stratum;
3. the event source record, separately;
4. matched injection strata with the event source record excluded;
5. per-record distributions, to expose heterogeneity hidden by pooled summaries.

The [results report](EXP-016-results-2026-12-16.md) records counts, medians, ranges, maxima, empirical exceedance counts as descriptive counts only, per-record distributions, and the complete injection-stratum table. Exceedance fractions are not converted into p-values or false-alarm estimates.

## Interpretation limits

- The eleven source records are preselected by earlier exploratory work and are not a representative random sample of O1.
- Windows within a record share noise conditions and PSD estimates; temporal dependence remains.
- Frequency bands were informed by EXP-011 through EXP-015, so this is not a blind confirmation.
- Injection flags describe operating conditions; they do not establish the cause of any morphology.
- No p-value, false-alarm probability, false-alarm rate, calibrated significance, or detection claim is an intended deliverable.

## Definition of done

The experiment met its completion criteria: all 1,358 eligible centres are accounted for; all 2,718 detector maps were generated with finite values, matching H1/L1 grids, and recorded digests; source hashes and the selection manifest are preserved; regression tests passed; the full GitHub Actions workflow succeeded; and the results report documents the expanded descriptive comparison and its limitations.
