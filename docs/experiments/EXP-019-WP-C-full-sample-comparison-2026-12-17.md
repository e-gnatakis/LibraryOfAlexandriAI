# EXP-019 WP-C Full-Sample Comparison — 17 December 2026

**Status:** exact Q-map reproduction across the full sample; downstream scalar roundoff discrepancy remains unresolved.  
**Protocol:** [EXP-019](EXP-019-independent-reproduction-exp018.md)  
**Independent run:** [#50106118469](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50106118469)  
**Baseline artifact:** [17067707828](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49936416732/artifacts/17067707828)  
**Independent result artifact:** [17145327088](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50106118469/artifacts/17145327088)  
**Machine-readable comparison:** [full-sample-comparison.json](../../data/exp019-independent/full-sample-comparison.json)

## 1. What was compared

The preserved EXP-018 baseline result JSON was compared against the independent full-sample result JSON from EXP-019. The independent run completed the frozen design:

- 100 frozen O1 H1/L1 source-record pairs;
- 92 paired controls per record;
- 9,200 paired windows;
- 18,400 detector Q maps;
- 200 checksum-verified source HDF5 files.

The source artifact archive digests and workflow IDs are preserved in the machine-readable comparison.

## 2. Exact matches

| Item | Result |
|---|---:|
| Record identities | 100/100 exact |
| Window identities and metadata | 9,200/9,200 exact |
| H1 Q-map archive digests | 9,200/9,200 exact |
| L1 Q-map archive digests | 9,200/9,200 exact |
| Total detector Q-map digests | 18,400/18,400 exact |
| Source SHA-256 checksums | 200/200 exact |
| Frozen sample seed | exact |
| Primary exceedance flags | 100/100 exact |
| Primary exceedance count | 0/100 in both |
| Exact finite-frame interval | identical |

The per-detector Q-map digest is the SHA-256 of the saved NPZ containing the power, time, and frequency arrays. Matching digests provide cryptographic evidence that the serialized Q-map outputs are byte-identical for all 18,400 detector maps.

**Conclusion:** the independent implementation reproduced the complete set of Q-map outputs bit-for-bit on the frozen sample.

## 3. Remaining scalar differences

The zero-lag band-trace correlation values are not bitwise identical. The full-sample comparison found:

| Band | Exact values | Non-exact values | Maximum absolute difference |
|---|---:|---:|---:|
| 20–300 Hz | 902/9,200 | 8,298 | 1.4432899320127035e-15 |
| 178–180 Hz | 853/9,200 | 8,347 | 5.551115123125783e-16 |
| 54–55 Hz | 955/9,200 | 8,245 | 1.1102230246251565e-15 |

Record-level band maxima also differ at floating-point scale. The maximum absolute differences are no larger than the corresponding window-level maximum for each band.

The primary record exceedance flags are unchanged: **0/100** records reach the frozen benchmark 0.8607 in both results. The exact finite-population interval is unchanged.

## 4. Interpretation

The strict comparator in workflow #50106118469 stopped at the first non-exact scalar correlation and therefore reported a failed job. The preserved independent result artifact nevertheless contains all 9,200 windows and all 18,400 Q-map digests. A complete post-run comparison of the two preserved JSON artifacts establishes that every Q-map digest, source checksum, window identity, and frozen design invariant matches.

This localizes the unresolved discrepancy to the scalar correlation/post-processing stage rather than the Q-transform output. The observed absolute differences are around (10^{-15}), but the exact numerical cause has not yet been isolated. Platform-dependent floating-point reduction behavior is a candidate explanation, not an established finding.

No tolerance has been applied after seeing the results. The scalar discrepancy remains open and must not be hidden by rounding.

## 5. Revised WP-C status

- **Independent Q-transform output:** full-sample exact match by all 18,400 saved Q-map archive digests.
- **Source provenance and frozen sample:** exact match.
- **Final scalar correlations and record maxima:** not bitwise exact; differences quantified above.
- **Primary finite-frame conclusion:** unchanged, 0/100 exceedances and identical exact interval.
- **WP-C overall:** partial pass; scalar post-processing equivalence remains unresolved.
- **WP-D:** independent sample-level data-quality and injection-mask audit has not yet run.

## 6. Next diagnostic

1. Inspect the correlation calculation used by `best_lag_correlation`, especially the `numpy.corrcoef` path and its reduction behavior.
2. Add a deterministic float64 Pearson-correlation implementation using a specified accumulation method, with synthetic tests and a frozen numerical contract.
3. Recompute the scalar statistics from a fresh run or a preserved Q-map dataset. Do not select a tolerance from the observed real-data differences.
4. Only then close WP-C or document a justified numerical-equivalence criterion.

This result does **not** establish astrophysical significance, a p-value, a false-alarm rate, or an independent event/observing-run replication.
