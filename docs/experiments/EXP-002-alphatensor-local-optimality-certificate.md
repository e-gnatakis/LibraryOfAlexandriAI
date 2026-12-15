# EXP-002 — Reproduce the AlphaTensor local-optimality depth-18 certificate

**Status:** source archive MD5, ZIP integrity, and every internal SHA-256 verified; Apache-2.0/CC-BY-4.0 scope confirmed; C++ checker implementation inspected; AlphaTensor certificate verification is running in CI  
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

The paper's data manifest reports that this certificate passed the author's C++ `checker_peel`, with 175,777,921 nodes processed in 473 seconds on one core. This is the expected result to reproduce, not a result already obtained by this Library.

## 3. Reproduction run

The Library has already downloaded the v2.0 code archive in CI, verified its published MD5, tested ZIP integrity, inspected the README, license files, build scripts, and checker specification, and confirmed the scoped licenses: Apache-2.0 for programs/scripts and CC-BY-4.0 for schemes, certificates, result tables, specifications, and documentation. The C++ `checker_peel` implementation and the Python reference checker were inspected. The C++ checker reads the scheme and certificate files, performs F₂ rank calculations, and emits a validity summary; source inspection found no shell execution, network calls, or file mutation in the checker.

The Library has started the pinned CI reproduction (currently running in [EXP-002 CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498795483); the certificate-check step has not yet completed):

1. Download the pinned Zenodo v2.0 code archive and verify its published MD5.
2. Download `set2_at47.cert.zst` and verify its published MD5.
3. Check archive SHA-256 manifests.
4. Build the C++17 `checker_peel` from the archived source using the documented portable flags.
5. Stream-decompress the certificate into the checker, avoiding a multi-gigabyte intermediate file:

```bash
zstd -dc set2_at47.cert.zst | checker_peel schemes/at47.txt /dev/stdin
```

6. Require one valid certificate block and zero invalid blocks.
7. Record runner image, compiler version, checker binary hash, elapsed time, memory use if available, and exact logs.

## 4. Expected interpretation

A successful run would independently reproduce the archived checker result for this one AlphaTensor subset. It would not independently establish the full depth-18 theorem, because the theorem quantifies over all subsets of size at most 18 and all five schemes.

A failed run must be preserved as a discrepancy. Do not silently patch the checker or certificate; first isolate whether the cause is an environment issue, input corruption, build difference, or mathematical/checker disagreement.

## 5. Safety and reproducibility boundary

The archive is public research code. The Library's inspection workflow downloaded it, checked the published archive MD5, tested ZIP integrity, and inspected the README, license files, build scripts, and checker specification. It did **not** execute the research code.

Execution is a separate step and is using a pinned, ephemeral GitHub Actions runner. No paid infrastructure, external API key, or persistent service is required.

## 6. What remains outside this experiment

- Rebuilding the full Lean 4 formalization.
- Rechecking the three other large substitution certificates and four DAG certificates.
- Reproducing all 14,229,154 post-processing certificate checks.
- Proving local optimality to depth 19.
- Proving the global rank is 47.

