# EXP-005 — GW150914 time-slide coincidence background

**Status:** executed and reproduced in dedicated GitHub Actions runs #1 and #2 from the pinned EXP-004 result artifact  
**Type:** detector-coincidence background diagnostic  
**Domain:** gravitational-wave data analysis  
**Target:** GW150914, H1 and L1

## Research question

Does the event-centred H1/L1 Q-transform activity remain unusual when the two detectors are paired at deliberately non-physical relative times, while retaining each detector's own measured strain and noise?

This is a diagnostic extension of EXP-003 and EXP-004. It is not a matched-filter search, a calibrated false-alarm-rate calculation, or an independent detection.

## Motivation

EXP-004 compared the event with 372 same-time, common-valid off-source windows. Its event-to-largest-control ratios were 1.037 for H1 and 0.806 for L1. The H1 event ranked first; the L1 event ranked second. These marginal detector results do not by themselves establish that the two detectors show an unusually coincident feature.

Time slides test a different question: whether detector features line up more strongly at the physical event time than when one detector is deliberately shifted relative to the other by much more than the inter-site light-travel time.

## Frozen design decisions

1. Reuse the pinned, hash-verified official GWOSC O1 H1/L1 strain segments and the exact quality-screening rules from EXP-004. Do not silently substitute data releases or alter the event interval.
2. Keep H1 and L1 preprocessing detector-specific. Use the existing fixed-PSD whitening and identical Q-transform parameters from EXP-004; do not estimate a new PSD for each window.
3. Require DATA, CBC_CAT1, and CBC_CAT2 to pass throughout each full eight-second context in both detectors, and reject any context containing non-finite strain.
4. Preserve hardware-injection masks in the output. In particular, the L1 continuous-wave injection condition is present in all three EXP-004 segments. Do not describe the data as injection-free.
5. Define a per-detector window statistic before combining detectors: the maximum raw Q-transform energy in the same central 0.6-second target window. Retain the component H1 and L1 values for every pair.
6. Build time slides only from valid, matched-duration windows within the same matched file interval. Do not circularly wrap across file boundaries or across missing/invalid windows.
7. Use relative shifts substantially larger than the approximately 10 ms inter-site light-travel time. The initial implementation should use integer multiples of the existing 32-second control cadence, with both positive and negative offsets, and should record the exact GPS centers paired.
8. Exclude zero-lag pairs from the time-slide background. Keep the physical zero-lag event pair separate and label it explicitly.
9. Do not treat overlapping or reused windows as statistically independent. Report the number of unique detector windows, the number of pairs, shift values, and reuse counts.
10. Predefine a coincidence statistic that does not compare uncalibrated raw H1 and L1 energies directly. The preferred first diagnostic is the minimum of the two detector-specific empirical percentile ranks, with each detector's rank mapping derived from its own valid single-detector window distribution and documented tie handling.
11. Report the observed zero-lag coincidence statistic against the empirical time-slide distribution, but label the result exploratory. The finite, correlated, non-stationary sample and persistent L1 injection prevent interpreting it as a calibrated p-value, false-alarm probability, or false-alarm rate.
12. Include negative controls and unit tests for shift direction, exact GPS pairing, invalid-window exclusion, no boundary wrap, zero-lag exclusion, and deterministic output.

## First implementation

- `scripts/analyze_gw150914_time_slides.py` consumes the detector-specific Q-transform peak records produced by EXP-004; it does not rerun Q transforms.
- It pairs H1 at GPS centre `t` with L1 at `t + shift`, using shifts from −256 to −32 seconds and +32 to +256 seconds in 32-second increments.
- Pairing requires an exact matching source-file GPS interval and exact sampled GPS centre. There is no circular wrap and no cross-file pairing.
- Detector-specific midrank percentiles use the complete corresponding single-detector control distribution; ties receive half weight. The joint statistic is the smaller of the two percentiles.
- The JSON output reports every pair, shift counts, interval counts, unique-window counts, maximum reuse, and the event's empirical exceedance fraction.
- `tests/test_gw150914_time_slides.py` covers tie handling, positive/negative shift direction, exact GPS pairing, file-boundary isolation, no wrap, zero-shift rejection, empty backgrounds, and window reuse.
- The EXP-004 workflow is configured to run the EXP-005 synthetic tests and postprocessor, then preserve `exp005-results.json` alongside the EXP-004 outputs. The latest full-data attempt ([run #17](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49631394635)) passed both EXP-004 and EXP-005 synthetic test steps but failed while downloading the official 4096-second GWOSC files; the Q-transform and time-slide steps were skipped. The workflow's doubled shell continuation was corrected in a later commit, but a fresh full-data run is still required.

## First computed result (2026-12-15)

The committed time-slide postprocessor was executed against the previously preserved, hash-verified EXP-004 three-segment result artifact (workflow run #14). This reuses the actual EXP-004 detector-specific Q-transform peak records; it does not rerun Q transforms or redownload strain.

- Valid control windows: 372 per detector.
- Shifts: −256, −224, −192, −160, −128, −96, −64, −32, +32, +64, +96, +128, +160, +192, +224, and +256 seconds.
- Valid same-file, exact-GPS time-slide pairs: **5,720** (1,848 from the first segment, 1,896 from the adjacent segment, and 1,976 from the distant segment).
- Event H1 midrank percentile: **1.0000**.
- Event L1 midrank percentile: **0.9973118**.
- Joint event statistic (minimum detector percentile): **0.9973118**.
- Largest time-slide joint statistic: **0.9825269**.
- Time-slide pairs at or above the event statistic: **0 / 5,720**.
- Unique H1/L1 windows used: 372 each; maximum reuse: 16 times per detector window.

The pooled time-slide coincidence-statistic distribution has median 0.28898, 95th percentile 0.77554, 99th percentile 0.89651, and maximum 0.98253. The negative-shift half has maximum 0.98253, while the positive-shift half has maximum 0.95833; this directional difference is recorded descriptively and is not assigned a physical interpretation. By source segment, the maximum statistics are 0.93145 (first), 0.98253 (adjacent), and 0.97984 (distant). The variation reinforces that the finite background is not a single stationary, independent sample.

### Segment-conditioned rank sensitivity

The first analysis pools each detector's marginal control distribution across the three source intervals. Because EXP-004 showed interval-to-interval background variation, a second sensitivity calculation now ranks each window only against controls from its own 4096-second source interval; the event is ranked against controls from the interval containing its GPS time.

- Segment-conditioned event H1 percentile: **1.0000**.
- Segment-conditioned event L1 percentile: **1.0000**.
- Segment-conditioned joint statistic: **1.0000**.
- Maximum segment-conditioned time-slide statistic: **0.98047**.
- Segment-conditioned time-slide pairs at or above the event: **0 / 5,720**.

This sensitivity calculation leaves the qualitative ordering unchanged: the event exceeds all constructed time-slide pairs under both pooled and source-interval-conditioned rank maps. It does not remove window reuse, increase the number of independent observations, or calibrate the empirical exceedance fraction. Per-interval reference distributions contain only 121–128 controls per detector and therefore have coarser empirical resolution. The result is a robustness check against one specific pooling choice, not a significance claim.

The segment-conditioned calculation is part of the same script and is covered by deterministic tests for correct event-interval selection and rejection when the event falls outside all available intervals. It passed in [EXP-005 CI run #4](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637488463), which also regenerated and preserved the result artifact.

The event statistic therefore exceeds every constructed nonzero time-slide pair in this finite sample. This is an exploratory coincidence result only. The 5,720 pairs are not independent trials: the same 372 windows per detector are reused across shifts, and the detector-specific rank maps are estimated from the same finite control samples. The observed zero exceedances must not be converted into a p-value, false-alarm probability, false-alarm rate, or calibrated significance. The persistent L1 continuous-wave injection caveat from EXP-004 remains.

The machine-readable output, including all 5,720 pair records, was preserved as `exp005-results-exact.json` in the session artifact. A clean full-data workflow rerun and repository artifact preservation are still required before marking EXP-005 complete.

## Dedicated reproducibility workflow

To avoid making a deterministic postprocessing experiment depend on repeatedly downloading six large GWOSC files, EXP-005 now has its own workflow: `.github/workflows/reproduce-gw150914-time-slides.yml`. It consumes the immutable EXP-004 run #20 artifact by artifact ID (itself byte-identical to run #14), verifies the downloaded ZIP SHA-256, records the extracted JSON SHA-256, runs the EXP-005 unit tests, computes the time slides, and preserves the machine-readable result plus source hash. The dedicated workflow passed in [run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49636845431), [run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637025646), [run #4](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637488463), and [run #5](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637873340). Run #5 is pinned to the independently reproduced EXP-004 run #20 artifact (archive SHA-256 `9f029e8cb0529bc5a2736a12ba63692902b95d72115b75433124b4fd89292839`), not the earlier run #14 artifact. The final EXP-005 JSON, including segment-conditioned sensitivity, has SHA-256 `78834ceddfcdd0fb8849c429080e3b1b9b32a4ae092b7b5bfaf4fe27c36c0098`; the run #5 artifact archive SHA-256 is `6ce4d498c791a31baa6c067aa4de8a30be5089166923a06434d78a3c00fcab0d`. The second run's artifact contains the complete 5,720-pair JSON, the source-result hash, the EXP-004 plot, and the original data SHA-256 manifest; its archive SHA-256 is `a1311e5b00c03107446b29d7fea9d2ecee60538dfb0a40d06aab0ffe43a3ad6b`. The regenerated JSON SHA-256 is `56ac6668d45d201c00189c05a9ca26b7829fa1d765899b1c7b7f94e33d076d6b` and is byte-for-byte identical to the first dedicated run's output. Repository validation passed in [run #322](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49636845365) and again in [run #324](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637025683).

## Analysis sequence

1. Extract and cache the per-detector Q-transform peak for every eligible window once. This avoids recomputing the same transform for every slide.
2. Construct a table keyed by detector, file interval, and GPS centre. Verify that every pair uses the same interval and that each component window passed its own quality and finite-data checks.
3. Compute detector-specific empirical percentile ranks using a documented convention (including ties); do not pool H1 and L1 energies.
4. Construct the zero-lag event pair and the allowed nonzero time-slide pairs from the frozen shift list.
5. Calculate the predeclared coincidence statistic for each pair and compare the zero-lag value with the slide distribution.
6. Repeat summaries by file interval and by shift direction to expose temporal asymmetry and background drift.
7. Preserve machine-readable JSON, a plot, input hashes, configuration, and test output.

## Interpretation limits

- A time slide is a diagnostic background construction, not a physical alternative universe or a substitute for a full LIGO/Virgo search pipeline.
- The available three 4096-second segments are a small sample. Reusing windows across shifts creates dependence; the number of pairs must never be presented as the number of independent trials.
- The per-detector Q-transform maximum is a broad time-frequency statistic, not a matched-filter signal-to-noise ratio.
- The persistent L1 continuous-wave hardware injection and time-varying detector noise remain potential confounders.
- No p-value, false-alarm probability, false-alarm rate, or detection significance will be claimed from this experiment.
- The experiment cannot establish an independent astrophysical detection or reproduce the collaboration's full detection analysis.

## Acceptance criteria

- The shift/pairing implementation is covered by deterministic synthetic tests.
- Every included pair has auditable detector-specific source windows and GPS centres.
- No pair crosses file intervals, wraps around an interval, uses an invalid context, or uses zero lag in the background.
- Results preserve marginal H1/L1 statistics alongside the joint statistic.
- The output and documentation explicitly disclose dependence, limited baseline, non-stationarity, and the L1 injection condition.
- The full-data workflow completes and preserves JSON, plot, and SHA-256 manifest before EXP-005 is marked executed.

## Sources and upstream work

- [EXP-003 — GW150914 open-strain timing reproduction](EXP-003-gw150914-open-strain.md)
- [EXP-004 — GW150914 long-baseline Q-transform background](EXP-004-gw150914-long-baseline-background.md)
- [GWOSC](https://gwosc.org/)
- [LIGO GW150914 detection-case report](https://dcc.ligo.org/public/0121/T1500506/010/GW150914caseS1.pdf)
