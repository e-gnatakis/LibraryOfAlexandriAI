# EXP-018 Adversarial Methodological Review

**Date:** 16 December 2026  
**Status:** Corrected provenance verifier and exact pipeline replay passed in run #49936416732; independent Q-transform reproduction and external review remain open. This is not an external peer review or an independent regeneration of the GWOSC analysis.

## Executive assessment

The frozen sample design and finite-population interval are internally coherent on inspection. An independent exact-rational implementation reproduces the reported zero-exceedance interval: 0–25 of 746 records (0–3.351%) for the equal-tail 95% interval, and an upper limit of 20/746 (2.681%) for the one-sided exact 95% bound.

The review found three verification/provenance defects. All three have been corrected in code and regression checks, and the EXP-018 workflow now runs the strengthened artifact verifier. The numerical result itself has not been falsified by this static review. The corrected full workflow has now completed successfully; its preserved artifact passed 742/742 verifier checks.

## Scope inspected

- Frozen finite-frame and sample-selection implementation.
- Selection lock and its commit chronology.
- Outcome-blind eligibility preflight.
- Fixed-K numerical analysis driver and inherited control-selection helper.
- Hypergeometric interval implementation.
- Result-artifact verifier and GitHub Actions workflow.
- EXP-018 protocol and results report.

## Findings

### AR-01 — Stale 96-control metadata in the generated selection manifest

**Severity:** Moderate  
**Status:** Resolved in code; regression test added.

The selection script's generated `analysis_contract` still declared 96 fixed controls per record, even though the final protocol, preflight, and numerical driver use 92. The actual numerical driver enforced 92, so this was a provenance/manifest inconsistency rather than evidence that the completed analysis used 96.

The manifest now distinguishes the requested maximum of 96 from the final fixed count of 92, records the outcome-blind preflight rule, and describes the 92-control statistic. A test checks those fields.

### AR-02 — Artifact verifier did not independently require all Q-map digests to be unique

**Severity:** Moderate  
**Status:** Resolved in code.

The earlier verifier compared the number of unique digests to the artifact's own reported uniqueness count. A self-consistent but incorrect count could therefore pass. The verifier now requires exactly 18,400 distinct Q-map digests and checks all reported correlations for finiteness and the valid correlation range [-1, 1].

### AR-03 — Interval verification reused the analysis implementation

**Severity:** High for the claimed independence of verification  
**Status:** Resolved in code; pending workflow execution.

The earlier structural verifier imported the same hypergeometric helper used by the analysis driver. Recomputing the interval with the same implementation was not an independent arithmetic check.

The verifier now performs its own hypergeometric-tail calculations using exact integer combinations and rational arithmetic (`fractions.Fraction`), without importing the analysis helper. The workflow invokes this verifier after the numerical analysis and preserves its report in the run artifact.

### AR-04 — Raw Q-map arrays are not preserved for direct later inspection

**Severity:** Open limitation  
**Status:** Disclosed; independent regeneration remains necessary.

The analysis streams source files one H1/L1 pair at a time, verifies their hashes against the frozen preflight, computes Q maps, records their digests, and deletes the temporary Q-map arrays. The result artifact therefore preserves Q-map hashes and derived values, not the arrays themselves.

This is efficient and reproducible in principle, but a reviewer cannot inspect the exact Q-map arrays from the artifact alone. Independent reproduction must re-download the frozen GWOSC source records and regenerate the maps with the pinned code and dependencies.

### AR-05 — Random-seed entropy provenance is asserted, not cryptographically attested

**Severity:** Open limitation  
**Status:** Disclosed.

The selection lock was committed at 11:14:29 UTC; the selection implementation followed at 11:14:31 UTC. The numerical eligibility preflight and full strain analysis occurred later. This chronology is consistent with freezing the sample before inspecting the new strain outcomes.

The repository cannot independently prove that the 256-bit seed was generated from operating-system entropy. The SHA-256 rank procedure is a reproducible pseudorandom implementation of sampling without replacement, conditional on the seed having been generated independently and uniformly. The exact hypergeometric interval relies on that sampling-design premise.

### AR-06 — The benchmark and primary band are informed by prior exploration

**Severity:** Known design limitation  
**Status:** Disclosed in the protocol and results.

The 20–300 Hz band and 0.8607 benchmark were informed by earlier EXP-008–017 work. EXP-018 is therefore not a blind discovery. Its zero-lag H1/L1 band-trace correlation is a fixed descriptive morphology statistic, not a matched-filter statistic, coherent network detection statistic, event p-value, false-alarm probability, or false-alarm rate per unit time.

## Independent statistical cross-check

A separate exact-rational calculation of the hypergeometric tails reproduces:

- Finite frame: 746 records.
- Sample: 100 records without replacement.
- Observed exceedances: 0.
- Equal-tail exact 95% interval: 0–25 population records, or 0–3.351%.
- One-sided exact 95% upper bound: 20/746, or 2.681%.

The same interval-inversion construction was exhaustively checked over small finite populations (N from 5 through 30, all sample sizes and all possible population-success counts); its minimum achieved coverage in that check was approximately 95.02%. This checks the interval inversion logic, not the scientific validity of the GWOSC inputs or the sampling-frame construction.

## Remaining review gates

1. Confirm the corrected EXP-018 GitHub Actions run completes, including the independent rational-arithmetic artifact verifier.
2. Inspect the preserved verification report and independently recompute the primary result from the frozen source records.
3. Have an external gravitational-wave data analyst review the frame construction, data-quality masks, Q-transform choices, and interpretation before making stronger scientific claims.

## Bottom line

No numerical or statistical error has been identified in the reported 0/100 result or its finite-frame interval by this static review. Three defects in the manifest/verifier chain were found and corrected. The result remains a narrow, exploratory calibration within the specified 746-record O1 frame; it is not evidence for or against the astrophysical origin of GW150914.

## Follow-up: execution observability and truncated-source recovery

A subsequent full EXP-018 rerun (workflow run #15, 49848476866) failed during source-record processing after 25 records. The completed job log identified the immediate cause: an HDF5 source download was truncated (70,095,226 bytes received while the file metadata declared 124,423,893 bytes); `h5py` then rejected the file. The earlier downloader treated any non-empty response as complete, so this corruption bypassed its retry loop.

Two implementation changes address this:

- `scripts/analyze_gw150914_exp018_calibration.py` now opens each downloaded source with `h5py` and traverses its HDF5 object metadata before accepting it. An invalid/truncated file raises inside the existing retry loop, is removed, and is downloaded again.
- The analysis emits timestamped structured `EXP018_PROGRESS` log events at record start, source-pair download, eligibility validation, PSD readiness, every five completed paired controls, record completion, and analysis completion. This replaces the previous single progress message after all 92 controls in a record.
- The workflow writes the same progress events to `/tmp/exp018-progress/progress.jsonl` and uploads that file in an `if: always()` step, including when numerical processing fails. This gives a durable partial execution trace after job completion.

Implementation commits:
- `cdc458d723e33af97f7d82c1c9201f1faac50a9f` — structured progress events and five-control heartbeats.
- `6bc30748dac8afb7f15406bfd0f4b6371e179f01` — upload the heartbeat log even after failure.
- `b071758328f2529711fe173b9d7e5fb8e9071681` — reject and retry invalid/truncated HDF5 downloads.

Validation status at report update: the new full run #18 (`49864932529`) has started. Its scientific regression tests and full numerical rerun are not yet confirmed successful. The progress-artifact upload and retry behavior must be checked in that run before calling this operational fix validated.

## Follow-up: GWOSC connection resets and retry hardening

The first heartbeat-enabled run (#18, `49864932529`) confirmed that observability works: the workflow uploaded artifact `exp018-progress-heartbeats` (ID `17032308743`) after numerical processing failed. The heartbeat log records two fully completed source records (184/9,200 paired windows; 368/18,400 detector Q-map digests) and identifies the third record as the failure point.

The second failure was distinct from the earlier truncated HDF5 file. GWOSC repeatedly reset the TLS connection while downloading the H1 source for GPS start `1126559744`; the previous eight-attempt retry budget was exhausted. The numerical regression tests and provenance/preflight steps had passed before this network failure.

Commit `40052816c802592636c0301389393f64af606320` hardens acquisition:
- increases the per-file retry budget from 8 to 12;
- increases the connection timeout from 180 to 300 seconds;
- uses a capped exponential backoff (5 seconds up to 60 seconds);
- downloads H1 and L1 sequentially rather than concurrently to reduce simultaneous pressure on the public GWOSC endpoint;
- logs each download attempt, retry reason, and successful HDF5 validation into both the live log and the progress JSONL artifact.

Full EXP-018 workflow run #19 (`49936416732`) has started on this commit. At the time of this report update, dependency installation is in progress; the new download policy and full 100-record analysis have not yet been validated. No new scientific result is claimed.


## Follow-up: corrected rerun and exact replay (17 December 2026)

Full workflow [run #49936416732](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49936416732) completed all eleven substantive steps. The new result artifact (ID 17067707828; SHA-256 `98a16ac90c97c91f67fb27123dc2a2d67b5168ad3c7b88bddd2bf121c033c157`) passed 742/742 artifact-verifier checks. It contains the frozen preflight JSON, selection lock and manifest, results, verification report, and source checksum manifest.

A post-download comparison against original EXP-018 artifact 17001686936 found exact equality for all 9,200 window identities and all three correlation bands (27,600/27,600 floating-point values), all 100 primary record maxima, all 18,400 Q-map digests, the 200 source hashes, and the frozen sample seed. The source checksums also match the 200 entries in the pinned outcome-blind preflight. The primary result remains 0/100 exceedance records; the finite-frame interval remains 0–25/746 (0–3.351%), with one-sided upper bound 20/746 (2.681%).

This closes the corrected provenance chain (EXP-019 WP-A) and passes exact replay of the same pipeline (WP-B). It does not yet satisfy independent signal-processing reproduction (WP-C), because the same Q-transform implementation was rerun. The independent Q-transform and synthetic validation gates, the sample-level mask audit (WP-D), and external gravitational-wave analyst review remain open. See [EXP-019 results](../experiments/EXP-019-results-2026-12-17.md).
