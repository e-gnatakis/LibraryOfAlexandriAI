# EXP-019 WP-C full-sample reproduction and fsum diagnostic

Date: 2026-12-18  
Primary successful workflow: [#50261894476](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50261894476)  
Earlier diagnostic workflow: [#50177150003](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50177150003)  
Branch: `exp019-wpc-fullsample-fsum-diagnostic`

## Executive result

The follow-up full-sample independent reproduction completed successfully and achieved an **exact full-sample match** against the frozen EXP-018 baseline. This resolves the prior WP-C scalar-comparison blocker for the frozen sample.

Workflow #50261894476 ran on commit `811ae6523fc6cf64fadcbe59ec1a6f0002909fc4` and completed with conclusion `success`.

## Verified full-sample results

The downloaded artifact `exp019-independent-full-sample-results` (artifact ID `17218191111`) was inspected directly. All four JSON result files parse successfully, including the comparison JSON whose newline serialization had been corrected.

- Independent verifier: **742/742 checks passed**.
- 100/100 frozen records and 9,200/9,200 paired windows.
- 18,400/18,400 detector Q-map digests match the preserved baseline.
- 9,200/9,200 window identity metadata match.
- 200/200 source-file SHA-256 values match.
- Frozen sample seed matches exactly: `e8b2406b98dbd6c05bbfde2c6a6e26e777dd97a050d9c374b2c309d208b7f638`.
- 9,200/9,200 scalar correlations are bitwise equal in **each** of the three bands.
- 100/100 record-level maxima are bitwise equal in each of the three bands.
- 100/100 primary exceedance flags match.
- Exact finite-frame interval matches.
- Primary exceedances: 0/100.

The comparison artifact reports `status: exact_full_sample_match`, with maximum absolute scalar difference **0.0** for all three bands. No tolerance was applied.

## Primary endpoint

The frozen primary statistic remains unchanged: maximum zero-lag H1/L1 band-trace correlation over 92 controls per record in the 20–300 Hz band, with the fixed event-reference benchmark 0.8607.

- 0/100 sampled record maxima reached the benchmark.
- Equal-tail exact 95% finite-population interval: 0–25 of 746 records, or [0, 3.351206%].
- One-sided exact 95% finite-population upper bound: 20/746, or 2.680965%.

This is a finite-frame prevalence statement for the specified record-level statistic. It is not an event p-value, false-alarm rate, or astrophysical significance claim.

## What changed since the previous run

Workflow #50177150003 completed the same full-sample calculation and preserved all 18,400 Q-map digests, source hashes, window identities, and primary exceedance outcomes, but its scalar correlations differed from the historical baseline by up to approximately 1.44e-15. It also introduced a parallel fixed-order Python `math.fsum` diagnostic sidecar and runtime fingerprint.

The follow-up #50261894476 ran the historical NumPy correlation path unchanged and matched the baseline scalar correlations bit-for-bit across all 9,200 windows. Its runtime fingerprint reports Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, and OpenBLAS thread pools using Haswell architecture dispatch. The earlier #50177150003 run reported SkylakeX dispatch.

This is evidence that the earlier tiny roundoff discrepancy was not a stable property of the independent transform or frozen data: a subsequent full-sample execution reproduced the baseline exactly. However, the precise causal mechanism behind the earlier discrepancy is **not proven**. CPU dispatch, runner image, BLAS implementation/configuration, and floating-point reduction order remain possible contributors. Do not claim any one of these as the established cause.

## fsum sidecar disposition

The `math.fsum` diagnostic remains separate from the historical statistic. In #50261894476 it was computed for all 9,200 windows, and `primary_statistic_changed` is false. It is not needed to establish the exact baseline match, and it has not been shown to reproduce bit-for-bit across two independent fsum executions on the same retained arrays. It remains a diagnostic aid, not a replacement statistic.

## WP-C disposition

**WP-C: PASS for the frozen full-sample reproduction criterion.**

The independent Q-transform output, provenance, all scalar correlations, record maxima, primary flags, and finite-frame interval now match the frozen baseline exactly over the full 100-record sample. The strict comparison passed with zero tolerance.

Open diagnostic question: why the earlier #50177150003 execution showed tiny scalar differences while #50261894476 did not. This unresolved explanation does not invalidate the successful exact reproduction in #50261894476, but should remain documented rather than retroactively attributed to a specific runtime component.

## Scope and limitations

- The result covers the frozen 100-record sample drawn from the 746-record finite frame, with 92 paired controls per record.
- It does not establish a new astrophysical discovery or a general false-alarm rate.
- The independent run retains Q-map hashes rather than the full Q-map arrays; exact digest agreement is strong byte-integrity evidence for the archived map outputs.
- The fsum sidecar is diagnostic only and does not change the predeclared endpoint.
