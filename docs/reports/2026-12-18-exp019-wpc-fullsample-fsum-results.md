# EXP-019 WP-C full-sample fsum diagnostic

Date: 2026-12-18  
Workflow run: [#50177150003](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50177150003)  
Branch: `exp019-wpc-fullsample-fsum-diagnostic`  
Commit analyzed: `7d9981379485ac0f3ceac0352a115789d57b6364`

## Result

The full frozen 100-record sample completed successfully. The independent pipeline processed all 9,200 paired windows and produced a parallel fixed-order Python `math.fsum` Pearson-correlation diagnostic for every window in all three bands.

The result artifact passed the independent result verifier:

- 742/742 structural, provenance, design, and endpoint checks passed.
- 100/100 selected records and 9,200/9,200 paired windows.
- 18,400 detector Q-map digests and 200 source-file SHA-256 values.
- Frozen sample seed reproduced exactly: `e8b2406b98dbd6c05bbfde2c6a6e26e777dd97a050d9c374b2c309d208b7f638`.
- 0/100 record-level exceedances of the frozen primary benchmark.
- Equal-tail exact finite-frame 95% interval: 0–25 of 746 records, or [0, 3.351206%].
- One-sided exact 95% finite-frame upper bound: 20/746, or 2.680965%.

The original `numpy.corrcoef` statistic and EXP-018 primary endpoint were not changed. The fsum values are a diagnostic sidecar only.

## Numerical comparison

The independent full-sample comparison against the preserved EXP-018 baseline reports:

| Band | Windows | Bitwise-equal NumPy correlations | Maximum absolute difference |
|---|---:|---:|---:|
| 20–300 Hz | 9,200 | 902 | 1.4432899320127035e-15 |
| 178–180 Hz | 9,200 | 853 | 5.551115123125783e-16 |
| 54–55 Hz | 9,200 | 955 | 1.1102230246251565e-15 |

All 18,400 Q-map archive digests, all 9,200 window identities, all 200 source hashes, the frozen sample seed, all primary exceedance flags, and the finite-frame interval match exactly. The scalar correlations and some record maxima are not bitwise identical. No tolerance was applied.

The new fsum sidecar was also compared offline against both archived scalar result sets. It is not bitwise identical to either `numpy.corrcoef` result, as expected for a different summation procedure. Its maximum absolute displacement from the baseline values is 8.881784197001252e-16 (20–300 Hz), 4.440892098500626e-16 (178–180 Hz), and 7.771561172376096e-16 (54–55 Hz). Across the 9,200 windows, fsum is closer to the historical baseline than the independent NumPy scalar in 4,917 / 4,801 / 4,950 windows for the three bands respectively (ties excluded from those counts). This is descriptive only; it does not establish that fsum reproduces the historical algorithm.

## Runtime fingerprint

The successful run captured:

- Python 3.12.16; NumPy 2.5.5.
- Linux x86_64 runner.
- NumPy OpenBLAS 0.3.34.237.2, four threads, pthreads, SkylakeX dispatch.
- SciPy OpenBLAS 0.3.31.dev, four threads, pthreads, SkylakeX dispatch.
- `threadpoolctl` 3.8.0.

The original baseline job log confirms the same Python 3.12.16, NumPy 2.5.5, and SciPy 1.18.1 package versions, and the same Ubuntu 26.04 image family. However, the baseline used runner image release `20261129.15.1`, while this independent run used `20261214.36.1`. The baseline did not preserve an equivalent BLAS/CPU/thread-pool fingerprint, so the backend and hardware configuration cannot be compared directly. Package-version mismatch is therefore not supported as the explanation; runner-image, CPU dispatch, BLAS build/configuration, or reduction-order variation remain plausible but unproven causes.

## Important limitation

The diagnostic computes fsum on the independent run's maps. The historical baseline artifact preserves Q-map digests and scalar correlations, not the Q-map arrays. The exact matching Q-map digests establish byte-identical archived map outputs, but the baseline fsum values were not separately computed from a retained baseline array set. Therefore, this run alone does not constitute an empirical cross-run fsum reproduction.

## Artifact serialization correction

The workflow run itself and its 742-check verifier passed. Post-run inspection found that the comparison JSON writer emitted a literal escaped newline suffix, making that one comparison artifact invalid JSON despite the underlying comparison data being present. This does not affect the independent result JSON, fsum diagnostic, or verifier. The writer has been corrected in commit `811ae6523fc6cf64fadcbe59ec1a6f0002909fc4`; the follow-up workflow is expected to confirm valid JSON serialization. No scientific result is upgraded on the basis of that code correction.

## WP-C disposition

**WP-C remains partial.** Full-sample independent Q-map and provenance agreement is reproduced; scalar roundoff remains unresolved. The fsum sidecar and runtime fingerprint improve diagnosis but do not yet identify the precise cause or provide an independently repeated full-sample fsum result.

Next controlled step: compare the fsum method across a second execution using the same frozen sample and map digests, while preserving the original `numpy.corrcoef` endpoint unchanged. If full arrays are not retained, the second run must regenerate and hash the maps again; do not infer missing arrays from digests.
