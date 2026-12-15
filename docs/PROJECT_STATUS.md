# Project Status

**Last updated:** 2026-12-15  
**Source of truth:** checked items in [Roadmap](ROADMAP.md), plus the checked-in registries and CI runs.

This dashboard reports progress by phase. It does not combine phases into one overall percentage.

## Roadmap progress

| Phase | Completed | Progress | Current state |
|---|---:|---|---|
| 1. Reliable foundation | 4 / 7 | `██████░░░░` 57% | Core structure, evidence model, validator, and CI exist; source-by-source and license audits remain. |
| 2. Evidence-led catalogue | 3 / 6 | `█████░░░░░` 50% | Initial interdisciplinary repository set and six evidence-led case studies exist; broader scientific coverage remains. |
| 3. Library v0.1 discovery workflow | 6 / 7 | `█████████░` 86% | CLI search/inspection, relation traversal, browser prototype, and tests exist; registry contract stabilization remains. |
| 4. Research knowledge graph | 0 / 4 | `░░░░░░░░░░` 0% | Dedicated graph exploration, duplicate detection, external identifiers, and provenance versioning remain open. |
| 5. Reproducibility and analysis | 5 / 7 | `███████░░░` 71% | Exact factorization and certificate reproductions are recorded; EXP-003 recovers a stable H1/L1 timing lag and EXP-004 adds a quality-screened long-baseline Q-transform background comparison. Formal proof integration and independent external review remain open. |
| 6. Open research infrastructure | 0 / 4 | `░░░░░░░░░░` 0% | Stable public data/API and contributor infrastructure are future work. |

Percentages count completed checklist items within each phase; they are planning indicators, not measures of scientific quality.

## Current inventory

| Resource | Count |
|---|---:|
| Repository records | 27 |
| Scientific discovery records | 5 |
| Typed entities | 43 |
| Sourced relations | 21 |
| Automated tests | 46 |

Counts describe checked-in records, not the number of fully audited or independently verified resources.

## Active scientific pilot

[EXP-001: AlphaTensor F₂ rank-47 reproduction](experiments/EXP-001-alphatensor-rank47-reproduction.md)

- The ProofXiv text factorization is preserved with its published content-address hash checked by CI.
- Its U/V/W arrays agree element-by-element with the separately maintained Matrix Multiplication Catalog JSON export.
- The Library's coefficient-expansion verifier checks all 4,096 tensor coefficients over F₂.
- A second in-house verifier checks all 256 matrix-unit input pairs and all 4,096 output bits.
- Both in-house methods reject deliberately corrupted factors.
- The independent Matrix Multiplication Catalog Java SymbolicVerifier returned `OK F2 : exact in F2` on the pinned catalog scheme and rejected a one-bit-corrupted copy. See [external verification CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495323892).
- A separate December 2026 preprint proves a lower bound of 39. Together with the rank-47 construction, the recorded interval is **39 ≤ R_F₂(⟨4,4,4⟩) ≤ 47**. See the [rank-39 case study](case-studies/binary-matrix-multiplication-lower-bound-39.md).
- A separate preprint proves local optimality to depth 18 for five rank-47 schemes and bounds the overlap of any rank-46 scheme with each at 28 terms. This constrains local search but is not a global lower bound. See [local-optimality case study](case-studies/alphatensor-rank47-local-optimality.md). Its v2.0 archive has been downloaded, hash-checked, ZIP-tested, and inspected; the Library reproduced one AlphaTensor depth-18 certificate in [EXP-002 CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498795483): 175,777,921 nodes, 175,252,609 rank computations, 288,336 terms peeled, one valid block, zero invalid blocks. This is not a reproduction of the full theorem or all five schemes.
- The authors' companion exact Python/C++ checks for the lower-bound proof passed in [external verification CI run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495663689), using pinned code and hash-checked inputs. The C++ finite check rejected all 80,096,448 candidate unions across its three cases.

## Cross-disciplinary reproduction — GW150914

[EXP-003](experiments/EXP-003-gw150914-open-strain.md) is complete as a bounded timing reproduction. The official GWOSC v3 H1/L1 4 kHz files were downloaded and SHA-256 pinned in successful [full-data workflow run #26](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49510092126). All 19 GW150914 tests passed, metadata inspection and timing analysis completed, and JSON/PNG/SHA-256 artifacts were preserved. DATA, CBC_CAT1, and CBC_CAT2 passed in all analysis and control windows. Nine combinations of three event windows and three whitened passbands all returned **+7.32421875 ms** (H1 minus L1), with baseline absolute correlation 0.7168–0.7405. Four off-source controls had lower baseline peak absolute correlations (0.1223–0.2085). **Injection caveat:** the recorded injection masks are H1=31 and L1=23; the unset L1 `NO_CW_HW_INJ` bit means a continuous-wave hardware injection is present, as documented by GWOSC. A pre-registered L1-only notch sensitivity test at eight O1 CW reference frequencies (Q=1000) preserved the same 30-sample lag in all nine event configurations, while reducing event correlation amplitudes. Off-source controls changed in mixed directions. This quantifies sensitivity to one declared filtering intervention, but does not identify the active tracks at event time or prove the CW injection caused the correlation change. See the [GW150914 case study](case-studies/gw150914-open-strain-timing.md), [notch sensitivity CI run #17](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087245), and [successful repository validation #231](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087222). The accompanying spectrogram shows a localized broadband increase near the event in both detectors. A first continuity-constrained dynamic-programming ridge candidate passed synthetic tests but failed to recover a predominantly rising, detector-consistent event track on the full GWOSC data; it is recorded as a rejected diagnostic, not a chirp detection. A GWpy 4.2.0 multi-Q transform (Q=4–64, 20–300 Hz) now shows a compact upward-curving time-frequency feature in both detectors. Event maximum normalized Q energy was 114.75 (H1) and 63.76 (L1), versus maximum values of 14.70 and 12.79 across four fixed off-source controls (descriptive ratios 7.81× and 4.98×). These are not false-alarm probabilities or detection significance; the L1 CW injection remains unresolved. Full-data Q-transform run #37 and artifact preservation passed. EXP-004 now uses three matched 4096-second O1 H1/L1 file pairs and 372 common valid control windows (121, 123, and 128 by segment), with a fixed PSD estimated across all three records. The successful [three-segment workflow run #14](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49516122979) preserved machine-readable results and a plot. H1's event peak ranks first but is only 1.037× the largest sampled control (3.7% margin); L1 ranks second, with one control exceeding the event (event/max-control ratio 0.806). The distant third segment has lower control maxima in both detectors, demonstrating that pooled background tails vary by segment. All three L1 files retain the continuous-wave hardware-injection condition; the third H1 file has a mixed NO_BURST_HW_INJ flag. These 372-window ranks remain descriptive, not calibrated significance. See the [EXP-004 protocol and three-segment results](experiments/EXP-004-gw150914-long-baseline-background.md). The overlapping 32-second event excerpts in the O1 archive and pinned v3 files agree to relative RMS differences of 2.84e-12 (H1) and 2.85e-12 (L1), though they are not bitwise identical; see [release-comparison workflow run #8](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514646710). These are descriptive ranks, not calibrated significance. EXP-005 now has a dedicated reproducibility workflow and a reproduced result from the preserved EXP-004 run #14 artifact: 5,720 exact-GPS, same-file nonzero-shift pairs from 372 valid windows per detector; the event's minimum detector percentile is 0.99731, above the maximum slide statistic of 0.98253, with zero slide pairs at or above the event. Each detector window is reused up to 16 times, so these pairs are dependent and the zero-exceedance observation is not a p-value or calibrated significance. The dedicated [EXP-005 CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49636845431) verified the pinned EXP-004 artifact archive SHA-256, extracted source JSON SHA-256, passed all nine deterministic tests, regenerated the output JSON byte-for-byte, and preserved the result artifact. A second [EXP-005 CI run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637025646) passed again and preserved the complete result JSON, source-result hash, EXP-004 plot, and source SHA-256 manifest; the regenerated JSON was byte-for-byte identical. Registry validation passed in [run #324](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637025683). The upstream combined EXP-004 workflow's later retry [run #17](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49631394635) still failed because the GWOSC endpoint timed out before transferring data; this does not invalidate the already preserved successful EXP-004 run #14 or the standalone EXP-005 reproduction. See [EXP-005 protocol and reproduced result](experiments/EXP-005-gw150914-time-slide-background.md). Sub-sample timing uncertainty, broader background sampling, and a suitable calibrated noise-background model remain open. This is a timing and time-frequency diagnostic, not a matched-filter significance reproduction.

## Remaining work

1. Complete provenance and licensing review for the extracted AlphaTensor factorization; the original DeepMind NPZ has not been byte-compared by this Library.
2. Investigate the remaining rank interval [39,47] without claiming that the 47 upper bound is optimal.
3. Continue auditing repository licenses and primary-source coverage.
4. Stabilize the registry contract and browser inspection experience.
5. Extend EXP-005 beyond the three preserved segments, test sensitivity to shift-grid choices, and investigate a defensible treatment of temporal dependence and the persistent L1 continuous-wave injection before considering any calibrated significance estimate.
6. Expand the background analysis across more of the 24-hour O1 archive and investigate the strong L1 control in the adjacent segment and H1's modest margin; a calibrated significance estimate will require a suitable noise-background model.

Registry validation and the full automated test suite passed in [GitHub Actions run #250](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49511003410). The updated EXP-003 full-data workflow, including 19 GW tests, the rejected ridge diagnostic, and the GWpy multi-Q transform, passed in [run #27](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49511003358). EXP-004's long-baseline analysis and repeat run passed in [run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49513970630) and [run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514058481); repository validation after the numerical-test skip fix passed in [run #274](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514058529), [run #283](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514646582), and [run #292](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49515492778). The extended two-segment EXP-004 run #13 also passed its six dedicated numerical tests and full-data workflow; the subsequent provenance metadata update passed [run #293](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49515869526). The dedicated GW150914 notch-sensitivity reproduction passed in [EXP-003 CI run #17](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087245), and the complete full-data timing workflow passed in [EXP-003 run #26](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49510092126). See the [15 December 2026 research progress report](reports/2026-12-15-research-progress-report.md) for a consolidated audit of current evidence, experiments, limitations, and next actions.

## Definition of done

A roadmap item is complete only when its deliverable exists and its relevant checks pass. An external paper's reported computation is not a Library reproduction until the Library runs the pinned code and inputs itself.
