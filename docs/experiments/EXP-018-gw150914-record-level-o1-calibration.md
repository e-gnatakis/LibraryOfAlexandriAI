# EXP-018 — Record-Level O1 Background Calibration

**Date:** 16 December 2026  
**Status:** Completed; 100-record calibration run and result-artifact integrity checks passed  
**Parent:** [EXP-017 independent O1 record holdout](EXP-017-gw150914-independent-o1-holdout.md) and [results](EXP-017-results-2026-12-16.md)  
**Selection lock:** [data/exp018/selection-manifest-lock.json](../../data/exp018/selection-manifest-lock.json)  
**Candidate source:** EXP-006 full O1 metadata survey, [workflow run #49639189330](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49639189330), artifact 16927220862.

## 1. Objective

EXP-018 changes the sampling unit from individual control windows to non-overlapping 4096-second H1/L1 source-record pairs. Its primary objective is to estimate, with a finite-population sampling interval, how common a record-level maximum at least as large as the fixed GW150914 event-reference benchmark is within a defined metadata-qualified O1 candidate frame.

This is calibration of a fixed descriptive statistic. It is not a new event search, independent event replication, or an estimate of an astrophysical false-alarm rate per unit time.

## 2. Frozen finite sampling frame

The source frame is derived from the immutable EXP-006 full-run candidate JSON:

- 1,330 matched H1/L1 O1 metadata intervals in the original survey.
- 766 intervals passed the EXP-006 metadata eligibility screen, including minimum H1/L1 archive duty cycle of at least 90% and the existing interval exclusion.
- The 11 previously analyzed EXP-008–016 source records and the 10 EXP-017 holdout records are excluded (21 records total).
- The resulting finite frame contains **746 eligible 4096-second record pairs**.
- All 746 starts are unique and non-overlapping; the minimum adjacent GPS-start gap is 4,096 seconds.
- The frame spans GPS starts 1126076416 through 1137238016.

The 746-record frame is the inferential population. It is not every possible time interval in O1 and does not include intervals that failed the original metadata screen.

## 3. Frozen random sample

A 256-bit seed was generated from the operating system's cryptographic random source before downloading or inspecting any new strain data:

**e8b2406b98dbd6c05bbfde2c6a6e26e777dd97a050d9c374b2c309d208b7f638**

Each frame record receives the SHA-256 rank of EXP-018-v1|seed|gps_start. The 100 lowest-ranked records form a simple random sample without replacement under the precommitted hash-ranking design. The selected records, rank digests, source URLs, and seed are frozen in the generated selection manifest. The compact selection lock records all 100 GPS starts and the seed. The sample covers all ten equal-width GPS-time strata, with counts [10, 15, 8, 13, 6, 8, 12, 13, 7, 8].

The selection excludes all 21 prior records. No selection decision uses strain values, quality-mask outcomes, PSDs, Q maps, or EXP-018 correlation results.

## 4. Fixed within-record opportunity count

Each selected record contributes exactly **92** paired H1/L1 control windows. The original 96-control design was rejected before full analysis because one selected record had only 94 eligible centres after the established masks. The failed run's 49 partially processed records are excluded completely; no partial numerical result is reused.

An outcome-blind eligibility-only preflight was run over all 100 frozen records ([successful workflow run #49791093128](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49791093128), artifact 16996369029). It downloaded and SHA-256 checked all 200 H1/L1 source files, recomputed the inherited 128-position candidate grid, and applied the established finite-sample and DATA/CBC_CAT1/CBC_CAT2 common H1/L1 validity masks. It computed no PSDs, Q maps, or correlations. The census found a minimum of **92** and maximum of **128** eligible common centres; counts: 92 (1 record), 94 (2), 104 (1), 111 (1), 113 (1), 116 (1), 117 (2), 119 (2), 120 (1), 121 (1), 122 (2), 123 (1), 125 (1), 126 (7), 127 (17), and 128 (59).

The common count is therefore fixed mechanically at min(96, minimum eligible count) = **92**, without inspecting scientific outcomes. The full preflight artifact is pinned by SHA-256 `adbdfd7237fba5040c20664da613114e2b3757586580d01728d442b2075f8560`. The numerical workflow retrieves this immutable artifact, verifies each source-file hash and the complete eligible-centre list against a fresh recomputation, and selects the same 92 evenly spaced GPS-order centres using the frozen EXP-015 helper.

1. Recompute the inherited 128-position GPS candidate grid from the downloaded source data.
2. Apply the established finite-sample and DATA/CBC_CAT1/CBC_CAT2 common H1/L1 quality masks.
3. Sort all eligible common centres by GPS time.
4. Select exactly 92 evenly spaced centres from the eligible list using the frozen EXP-015 helper.
5. If any selected record has fewer than 92 eligible common centres, fail the workflow. Do not replace it after inspecting strain data or Q maps.

This standardizes the number of within-record opportunities. The 92 windows are not treated as independent observations. The source record remains the sampling unit.

The amended workload is 100 source-record pairs, **9,200 paired control windows**, and **18,400 detector Q maps**.

## 5. Frozen primary endpoint

The primary band is **20–300 Hz**. The event-reference benchmark is fixed at **0.8607**, the EXP-016 GW150914 event-reference zero-lag H1/L1 band-trace correlation. No new threshold is fitted to EXP-018 data.

For each source record, compute the zero-lag H1/L1 band-trace correlation for each of its 92 selected windows. No lag search, frequency search, or threshold optimization is performed. The record-level statistic is the maximum of those 92 zero-lag correlations.

A source record is a primary exceedance if its record maximum is greater than or equal to 0.8607. The primary outcome is the number of exceedance records among the 100 sampled records.

The maximum over 92 windows deliberately incorporates the within-record multiple-opportunity effect. It asks whether a 4096-second record contains at least one control window reaching the event-reference benchmark under the fixed 92-window protocol.

## 6. Finite-population estimation

Let N=746 be the finite frame size, n=100 the simple-random-sample size, and x the number of sampled records whose 92-window maximum reaches the event benchmark.

- The point estimate of the finite-frame exceedance proportion is x/n.
- The estimated finite-frame number of exceedance records is N*x/n.
- Report an equal-tail **95% exact hypergeometric confidence interval** for the unknown number and proportion of exceedance records in the 746-record frame, obtained by inverting the hypergeometric sampling distribution for sampling without replacement.
- Also report the one-sided exact 95% upper confidence bound for the finite-frame proportion.

This is design-based inference for the stated finite sampling frame. It does not assume that windows within a record are independent or that source-record outcomes are IID. It depends on the frozen simple-random-sample design and the definition of the 746-record frame.

For scale, if the sample contains zero record-level exceedances, this design's equal-tail 95% interval has an upper endpoint of 25 records (25/746 = 3.35%); the one-sided exact 95% upper limit is 20/746 = 2.68%. These are precomputed properties of the frozen sampling design, not observed EXP-018 results.

The confidence interval is **not** a p-value, event false-alarm probability, false-alarm rate per unit time, or calibrated astrophysical detection significance. It cannot be generalized to all O1 intervals outside the defined frame or to other observing runs.

## 7. Secondary and diagnostic outputs

- Record-level maxima in 178–180 Hz and 54–55 Hz are descriptive secondary outputs only; no separate confirmatory inference is attached to them.
- Preserve all 9,200 window-level zero-lag correlations, centre GPS values, detector Q-map digests, and CW injection-condition classifications.
- Report the injection-condition stratum at each record's primary maximum and pooled window-level injection-condition counts.
- Preserve source HDF5 SHA-256 hashes, Q-map digests, eligibility counts, per-record maxima, and the complete finite-population interval calculation.
- Do not interpret injection flags as causal explanations.

## 8. Reproducibility and implementation

- Selection implementation: [scripts/select_gwosc_o1_exp018_calibration.py](../../scripts/select_gwosc_o1_exp018_calibration.py)
- Statistical helpers: [scripts/prepare_gw150914_exp018_calibration.py](../../scripts/prepare_gw150914_exp018_calibration.py)
- Analysis driver: [scripts/analyze_gw150914_exp018_calibration.py](../../scripts/analyze_gw150914_exp018_calibration.py)
- Selection/statistics tests: [tests/test_gwosc_o1_exp018_calibration.py](../../tests/test_gwosc_o1_exp018_calibration.py)
- Workflow: [.github/workflows/reproduce-gw150914-exp018-record-calibration.yml](../../.github/workflows/reproduce-gw150914-exp018-record-calibration.yml)

The successful [full numerical workflow run #49794487848](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49794487848) retrieved the immutable EXP-006 candidate artifact and outcome-blind preflight artifact from run #49791093128, reproduced the frozen sample lock, and passed inherited numerical regression tests. The analysis verifies that the preflight seed matches the sample lock, downloads and processes one H1/L1 source pair at a time, checks both source hashes against the preflight and decoded strain metadata, and recomputes the complete eligible-centre list before calculating any PSD or Q map. The list must match the preflight exactly. Temporary source files are deleted after each record. This keeps peak source-data storage to one pair rather than requiring all 200 HDF5 files simultaneously. It computes all 9,200 paired controls and uploads the result JSON and complete source checksum manifest. Q-map arrays are not retained; their per-window SHA-256 digests and numerical summaries are retained.

## 9. Interpretation limits

- Same O1 observing run and same H1/L1 detectors; not an independent event or observing-run replication.
- Finite metadata-qualified frame of 746 non-overlapping source records; not all possible O1 time.
- One simple random sample of 100 records; sampling uncertainty is quantified for this finite frame, but the result is not an astrophysical false-alarm rate.
- Ninety-two fixed windows per record; the record maximum is a block-level statistic, not a per-window probability.
- The frequency band and event benchmark were informed by earlier EXP-008–017 work; EXP-018 is not a blind discovery.
- Injection masks describe operating conditions, not causal origins.
- No p-value, FAR, calibrated detection significance, or detection claim is an intended deliverable.

## 10. Definition of done

EXP-018 is complete when the frozen 100-record sample is reproduced; all 200 source files pass checksum and metadata checks; all 100 records contribute exactly 92 valid paired controls; all 18,400 detector Q maps are finite and hashed; the record-level maxima and exact hypergeometric interval are computed; selection/statistical/regression tests pass; the full workflow succeeds; and the results report documents all deviations and limitations.

## 11. Observed results — 16 December 2026

The full numerical workflow completed successfully in [run #49794487848](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49794487848). Its artifact is `exp018-gw150914-record-level-o1-calibration` (ID 17001686936; archive SHA-256 `67c014bb04b974dbbae7bcf457166da785bf8dd62839cb9b657523a71d3138f2`).

- All 100 frozen records were processed, each with exactly 92 paired controls: **9,200 paired windows**.
- All **18,400 detector Q maps** were finite and individually hashed; all 18,400 digests are distinct. Q-map arrays were not retained.
- All **200 source HDF5 files** passed checksum verification against the outcome-blind preflight.
- No sampled record's 92-control maximum in the fixed 20–300 Hz band reached the event-reference benchmark 0.8607: **0/100 exceedance records**.
- Sample record-maximum distribution: minimum 0.29389, median 0.65989, 95th percentile 0.79481, maximum 0.81647.
- The observed sample exceedance fraction is 0%. The exact equal-tail 95% hypergeometric interval for the finite 746-record frame is **0–25 records**, or **0–3.351%**. The one-sided exact 95% upper bound is **20/746 = 2.681%**.
- The 9,200 windows are not treated as independent sampling units; the record is the unit in the finite-population design.

The interpretation is narrow: under this fixed 92-window statistic, none of the 100 sampled O1 records reached the event-reference benchmark. The design-based interval bounds the prevalence of such record-level exceedances in the specified 746-record metadata-qualified frame. It is not a p-value, false-alarm probability, false-alarm rate per unit time, calibrated astrophysical significance, or evidence that the GW150914 event is or is not astrophysical.

A post-run artifact inspection checked the 100-record identity list against the frozen selection lock, exactly 92 windows per record, per-record maxima against window values, finite correlations in [−1,1], all 18,400 unique Q-map digests, all 200 source-checksum entries, and the reported sample exceedance count and summary. The finite-population interval was recomputed from the exact hypergeometric inversion. These checks verified the downloaded artifact's internal consistency; they do not independently regenerate the Q maps from raw strain or replace an external scientific review.

The secondary frequency bands remain descriptive only. Injection flags are operating-condition metadata and are not causal explanations. The study remains within the same O1 observing run and H1/L1 detectors, and its benchmark and frequency band were informed by prior experiments.