# EXP-019 WP-C Correlation Diagnostic — 2026-12-18

## Status

A predeclared raw-data diagnostic completed successfully in GitHub Actions run [#50163220488](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50163220488).

Artifact: `exp019-wpc-raw-qtransform-subset` (artifact ID `17167846128`).

This is a three-window, one-record diagnostic, not a full-sample independent reproduction.

## What was checked

The diagnostic selected the first record in the frozen 100-record EXP-018 sample and the first, middle, and last positions (0, 45, 91) of its frozen 92-control list. H1/L1 source HDF5 checksums matched the frozen preflight.

For all six detector maps:

- Shape was 280 × 300.
- Time and frequency axes matched exactly.
- Maximum absolute Q-map difference was exactly 0.0.
- The independent and GWpy maps were bit-identical for the compared values.

The stored full-sample EXP-019 artifact had already been independently compared with the frozen EXP-018 baseline: all 18,400 detector Q-map archive digests, 9,200 window identities, 200 source hashes, and the frozen sample seed matched exactly.

## Correlation result

For each of the three predeclared paired windows and each of the three bands (20–300 Hz, 178–180 Hz, 54–55 Hz):

1. The current runner's legacy `numpy.corrcoef` value exactly matched the frozen EXP-018 baseline scalar.
2. It did not exactly match the scalar stored by the earlier EXP-019 independent full-sample run.
3. The fixed-order `math.fsum` Pearson implementation returned exactly the same value for the GWpy map and the independent map.

Example, first paired window, 20–300 Hz:

- Frozen EXP-018 baseline: `-0.2631952711482144`
- Current runner `numpy.corrcoef`: `-0.2631952711482144`
- Earlier EXP-019 stored scalar: `-0.26319527114821467`
- `math.fsum` on both bit-identical maps: `-0.26319527114821445`

The deterministic implementation is still diagnostic only. It has not replaced the historical EXP-018 statistic.

## Runtime evidence and limits

The diagnostic runner reported:

- Python 3.12.16
- NumPy 2.5.5
- Linux x86_64, Azure runner region westus2
- NumPy SIMD baseline X86_V2; X86_V3 detected
- `np.show_runtime()` could not report thread-pool / BLAS details because `threadpoolctl` was not installed.

The earlier independent full-sample workflow (#50106118469) processed all 100 records, 9,200 paired windows, and 18,400 Q-maps, then exited with failure at the strict exact-scalar comparison on the first window. Therefore its numerical analysis completed, but its exact-comparison gate did not pass.

The new subset result shows that region alone is not an adequate explanation: a westus2 runner reproduced the historical baseline scalar exactly. The evidence is consistent with small floating-point reduction differences in the scalar-correlation path, but the exact cause (for example, CPU dispatch, BLAS implementation, or reduction ordering) is not established. The earlier runner's full numerical runtime fingerprint is not available in the preserved result artifact.

## Decision

- Preserve all historical EXP-018 and EXP-019 scalar values unchanged.
- Do not introduce a tolerance or silently redefine the primary statistic.
- Keep WP-C classified as a partial pass: full-sample Q-map equality is established; exact scalar reproduction remains unresolved.
- Next diagnostic: add `math.fsum` correlations as a separate, explicitly non-primary output to the full 9,200-window pipeline. Capture `threadpoolctl` / BLAS runtime details. Compare the deterministic values across the same frozen maps while leaving legacy correlations and the EXP-018 endpoint untouched.
- Only consider a canonical deterministic statistic for future experiments after its full-sample behavior, edge cases, and scientific interpretation have been documented and independently checked.
