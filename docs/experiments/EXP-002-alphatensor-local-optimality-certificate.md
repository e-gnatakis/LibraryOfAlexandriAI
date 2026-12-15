# EXP-002 — Reproduce the AlphaTensor local-optimality depth-18 certificate

**Status:** reproduced successfully in Library CI; one AlphaTensor depth-18 certificate block valid, zero invalid  
**Type:** formal/computational certificate reproduction  
**Target:** one 18-term subset of the AlphaTensor rank-47 scheme over F₂  
**Claim being checked:** the rank of the sum of the selected 18 rank-one terms is at least 18

## 1. Why this experiment

The local-optimality paper proves that five known rank-47 schemes are locally optimal to depth 18. This experiment does not attempt to reproduce the entire theorem. It starts with one concrete certificate for an 18-term subset of the AlphaTensor scheme.

A valid certificate establishes that the selected subset's tensor sum has rank at least 18. Since it is expressed as a sum of 18 rank-one terms, its rank is then exactly 18.

This is one component of the larger local-optimality proof, not a proof of local optimality for every subset.

## 2. Pinned sources and artifacts

**Source paper:** Tomar, *Local optimality of rank-47 schemes for 4×4 matrix multiplication over F₂*, [current Hexagon version](https://hexagonmath.org/2611.00375v2).

**Code and Lean archive:** [Zenodo v2.0 release](https://zenodo.org/records/23652770).

- Code archive: `mm444-f2-local-optimality-code-v2.0.zip`
- Published MD5: `53f5b467f7aaa24c4381b42b85d1198a`
- Data archive file: `set2_at47.cert.zst`
- Compressed size: 22.0 MB
- Published MD5: `a3fa8b0b0eae16f5ba5ce5bf77913f1a`
- Uncompressed SHA-256 from the archive manifest: `d2ac1a180375008a44788e3cc2555355a8f49e083f89775b23bbf9f8a7ff9179`
- Target scheme: `repo/schemes/at47.txt`
- Certificate format: peeled substitution
- Target subset, zero-based term order: `13 20 28 40 44 14 18 15 17 19 26 24 43 45 32 36 37 34`

The paper's data manifest reports 175,777,921 nodes processed in 473 seconds on one core. The Library reproduction completed successfully; its measured elapsed time was 508.91 seconds on the GitHub Actions runner. These timings are not a performance comparison because the hardware and environment differ.

## 3. Reproduction run

The Library has already downloaded the v2.0 code archive in CI, verified its published MD5, tested ZIP integrity, inspected the README, license files, build scripts, and checker specification, and confirmed the scoped licenses: Apache-2.0 for programs/scripts and CC-BY-4.0 for schemes, certificates, result tables, specifications, and documentation. The C++ `checker_peel` implementation and the Python reference checker were inspected. The C++ checker reads the scheme and certificate files, performs F₂ rank calculations, and emits a validity summary; source inspection found no shell execution, network calls, or file mutation in the checker.

The Library completed the pinned reproduction in [EXP-002 CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498795483).

The workflow:
1. Downloaded the pinned Zenodo v2.0 code archive and verified its published MD5.
2. Downloaded `set2_at47.cert.zst` and verified its published MD5.
3. Verified the uncompressed certificate SHA-256 against the published manifest: `d2ac1a180375008a44788e3cc2555355a8f49e083f89775b23bbf9f8a7ff9179`.
4. Built the archived C++ checker with C++17.
5. Stream-decompressed the certificate into `checker_peel`.
6. Required one valid certificate block and zero invalid blocks.

**Observed checker output:**

```text
4257712945 bytes, 175777923 lines, 175777921 nodes,
175252609 rank computations, 288336 terms peeled,
508.91 s, 8.4 MB/s
block 1 line 1 valid
blocks 1 valid 1 invalid 0
```

The reproduction therefore validates this one archived AlphaTensor certificate. The 508.91-second runtime is an environment-specific observation, not a benchmark against the paper's 473-second report.

## 4. Expected interpretation

The successful run reproduces the archived checker result for this one AlphaTensor subset. It would not independently establish the full depth-18 theorem, because the theorem quantifies over all subsets of size at most 18 and all five schemes.

A failed run must be preserved as a discrepancy. Do not silently patch the checker or certificate; first isolate whether the cause is an environment issue, input corruption, build difference, or mathematical/checker disagreement.

## 5. Safety and reproducibility boundary

The archive is public research code. The Library first inspected the archive without execution, then ran the pinned checker in an ephemeral GitHub Actions runner. No paid infrastructure, external API key, or persistent service was required.

## 6. What remains outside this experiment

- Rebuilding the full Lean 4 formalization.
- Rechecking the three other large substitution certificates and four DAG certificates.
- Reproducing all 14,229,154 post-processing certificate checks.
- Proving local optimality to depth 19.
- Proving the global rank is 47.

