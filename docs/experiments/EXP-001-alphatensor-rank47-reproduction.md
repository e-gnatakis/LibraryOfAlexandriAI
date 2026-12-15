# EXP-001 — Independent verification of AlphaTensor F₂⟨4,4,4⟩ rank 47

**Status:** two in-house exact methods, the independent Matrix Multiplication Catalog Java SymbolicVerifier, and the companion finite checks for the rank-39 lower-bound preprint all pass CI  
**Type:** exact computational reproduction  
**Domain:** algebraic complexity / bilinear algorithms  
**Target:** 4×4 matrix multiplication over the finite field F₂  
**Claim under test:** the published AlphaTensor factorization has rank 47 and reconstructs the matrix-multiplication tensor exactly.

## 1. Research question

Does the exact, publicly released factorization associated with AlphaTensor's reported rank-47 construction satisfy the 4×4 matrix-multiplication tensor identity over F₂ when independently parsed and checked by this Library?

This experiment tests the supplied artifact, not the historical authorship or the global optimality of rank 47.

## 2. Why this is the first pilot

- The target is mathematically precise and finite.
- All arithmetic is exact in F₂; no floating-point tolerance is involved.
- The full tensor identity has 4,096 coefficients and can be exhaustively checked.
- The result is small enough for a transparent, standard-library implementation.
- The experiment tests the complete path from source provenance to a reproducible computational result.

## 3. Hypothesis and falsification

**H1:** after a documented, semantics-preserving conversion to the Library's input convention, the source factorization has rank 47 and passes every tensor coefficient check.

**H0 / failure conditions:** the artifact cannot be authenticated, its field or shape differs from the stated target, conversion requires an undocumented mathematical change, the rank is not 47, or any tensor coefficient differs.

A retrieval failure is not evidence against the mathematical claim; it means the experiment remains blocked.

## 4. Mathematical check

For each rank term r, the supplied factor matrices U, V, W define one bilinear contribution. The verifier checks:

```
sum_r U[i*4+k,r] V[k'*4+j,r] W[i'*4+j',r]
  = 1  iff  k=k', i=i', and j=j'  (mod 2)
```

All 4,096 choices of (i,k,k',j,i',j') are checked. The verifier must report dimension 4, rank 47, field F₂, and exact_match.

## 5. Provenance gate

Before execution, record:

- canonical source repository and immutable commit;
- exact file path and source license/provenance notice;
- raw artifact bytes and SHA-256;
- parser/conversion version and documented matrix orientation;
- whether the file is primary, author-provided, or a third-party mirror.

Do not deserialize untrusted Python pickle data. Prefer plain JSON or another non-executable representation.

## 6. Procedure

1. Retrieve the exact factorization from a pinned, traceable source.
2. Inspect its schema and field marker; confirm F₂ rather than infer the field from the filename.
3. Derive and document the mapping from source U/V/W storage to the Library's row-major factor matrices.
4. Convert without dropping, rounding, or recomputing coefficients.
5. Verify the converted dimensions and rank before tensor evaluation.
6. Run `python scripts/verify_tensor_factorization.py <artifact.json> --expected-rank 47`.
7. Add a negative control by flipping one factor coefficient and require rejection.
8. Compare against an independent verifier or the catalog's exact verification route.
9. Preserve command output, source hashes, environment details, and any discrepancies.

## 7. Acceptance criteria

The pilot is complete only if:

- provenance and SHA-256 are recorded;
- field, dimensions, rank, and storage convention are independently understood;
- all 4,096 tensor coefficients match exactly;
- the negative control fails as expected;
- a second verification route agrees or any disagreement is resolved;
- a report distinguishes exact correctness from optimality and runtime.

## 8. Retrieval investigation and verification status

The Library's verifier exists and its unit tests pass on a known 2×2 schoolbook decomposition and corrupted fixtures. That does not verify the AlphaTensor artifact.

### 8.1 Primary AlphaTensor data

The official AlphaTensor repository identifies `algorithms/factorizations_f2.npz` as the source collection. The NPZ contains Python object data; the catalog's importer uses NumPy with `allow_pickle=True`. We will not execute or deserialize that untrusted pickle merely to obtain the factorization.

### 8.2 Independent catalog lead

The independent [Matrix Multiplication Catalog](https://github.com/solven-eu/matmulcatalog) has a separate data repository, [matmulcatalog_schemes](https://github.com/solven-eu/matmulcatalog_schemes), mounted as a submodule. Its data README describes imported schemes under `schemes/known/`.

The catalog's importer source, [import_alphatensor_f2_npz.py](https://github.com/solven-eu/matmulcatalog/blob/1cb19604aceb5575d110688416f5857c7547a742/tools/import_alphatensor_f2_npz.py), documents a JSON naming pattern of `alphatensor-F2_{n}x{m}x{p}_r{rank}_aN.json`, a section directory based on the largest dimension, and an important W-matrix storage convention. Its import-time check samples five random input pairs; that is useful screening, not an exhaustive tensor-identity proof.

The repository README's `schemes/known/` description and the importer script's `schemes/sectionN/` output path do not identify a currently retrievable exact file path by themselves. Attempts to fetch the likely paths through the GitHub file API returned 404. The pinned submodule commit and the target file's raw bytes remain unresolved.

### 8.3 Community reproducibility package

AlphaTensor issue [#21](https://github.com/google-deepmind/alphatensor/issues/21) advertises `alphatensor_rank47_add178_submission.zip`. Its stated contents include the released factorization in JSON, a 178-XOR circuit, an exact tensor verifier, a fixed-span enumeration certificate, and reproduction instructions.

The attachment uses GitHub's legacy `user-attachments/files/` URL. The available attachment retrieval route rejected that URL format, and the archive has not been obtained or inspected. The issue's description is therefore a lead, not evidence that this Library has verified the package.

A comment added on 2026-12-14 reports a separate 166-XOR implementation at the same 47 bilinear products, with a stated 4,096/4,096 coefficient check. This is a community-reported circuit-cost result, not a rank-46 result, not a global XOR-optimality claim, and not a runtime benchmark. We have not independently rerun it.

### 8.4 Retrieved plain-text factorization candidate

A direct file link has now been located in the downloadable file set attached to the ProofXiv paper [Mod-4 obstructions for completing the rank-47 F₂ algorithms for 4×4 matrix multiplication](https://proofxiv.org/papers/e30bb664-4af4-4072-98ca-7b84c02e631a):

- **File:** `data/at444_f2_r47.txt`
- **Direct download:** https://files.proofxiv.org/api/v1/artifacts/7672f28059a586d377031b8e4e9141dcb1e4a24232c6c8084b5b573d3f988b0e
- **Content-address identifier / claimed SHA-256:** `7672f28059a586d377031b8e4e9141dcb1e4a24232c6c8084b5b573d3f988b0e`
- The file preview begins with `4 4 4 47`, followed by three factor-data lines.
- The paper's author states that this text scheme matches the original AlphaTensor NPZ scheme element-by-element and in the same order. This is useful provenance evidence, but it is still an author-provided extraction/mirror, not a file hosted by Google DeepMind.

The artifact was retrieved through a live text fetch and preserved in the repository at `experiments/fixtures/alphatensor-4x4-f2-rank47.txt`. The source text has four lines: header `4 4 4 47`, then three factor arrays of 752 binary coefficients each.

The source paper explicitly notes that its scheme is represented for the matrix-multiplication tensor with transposed C. The conversion script `scripts/convert_alphatensor_text.py` therefore transposes the 4×4 coordinate of W while preserving all coefficients and term order. No coefficient is recomputed or dropped.

A separate in-session implementation of the exact F₂ tensor identity tested both conventions:
- W as stored: rejected at coefficient 18 (first mismatch).
- W transposed into the Library's output-index convention: **all 4,096 of 4,096 coefficients matched**.

A second, separately maintained data source was then retrieved from `solven-eu/matmulcatalog_schemes`: `schemes/known/section4/4x4x4-r47-alphatensor_F2-258e5b7.json`. It is pinned here to data-repository commit `fa2ae5f8e81bbc70333ec1a3234a565020f53fc8` and Git blob `857b61f1e0b0d18b4d2e3401e7f4aebc5be95b8f`. Its `u`, `v`, and `w` arrays match the ProofXiv text arrays element-for-element and in the same term order; the catalog explicitly tags the scheme as `F2`, shape `[4,4,4]`, rank 47, and `verified: true`. The Library preserves this second representation at `experiments/fixtures/alphatensor-matmulcatalog-scheme.json`, and the test suite now checks the factor-by-factor equality. GitHub Actions run [#97](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49494579741) passed with this cross-source test included.

The catalog's codebase also contains a separate Java `SymbolicVerifier` with an F₂ path that checks the full trilinear identity using parity arithmetic. We inspected that implementation and its catalog spot-check test, but have **not** executed that Java verifier ourselves on this exact scheme. The catalog's scheduled `Verify catalog` run #334 on 2026-12-15 failed in the separate rank-claims step; the subsequent all-schemes verification step was skipped. We therefore do not count that workflow as an independent successful execution.

The repository now includes regression tests that:
1. recomputes SHA-256 over the committed source bytes and compares it with the published content-address identifier;
2. parses the text with the documented W transpose;
3. runs the Library's existing Python verifier at expected rank 47; and
4. flips one W coefficient and requires the tensor-coefficient verifier to reject it; and
5. checks the same factorization with the separate basis-product implementation, including a corruption control.

GitHub Actions **run #89** passed for commit `a71180bd2d6a50a4cfa58cdaed2060fceaf25620` on 2026-12-15. The run completed the registry validator, all Python unit tests (including the new AlphaTensor fixture and corruption control), and the browser JavaScript syntax check. The SHA-256 assertion passed, so the committed fixture bytes match the published content-address identifier. The run is available at https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49494235968.

**Result:** the Library's Python verifier has reproduced the exact rank-47 tensor identity for 4×4 matrix multiplication over F₂, checking all 4,096 coefficients. The deliberate one-bit corruption is rejected. This is an exact verification of the supplied factorization, not a proof that rank 47 is optimal.

The provenance chain is not yet complete: the artifact is an author-provided extraction hosted by ProofXiv, not the original DeepMind-hosted NPZ; we have not independently inspected the NPZ bytes, pinned the upstream source commit, or established a separate license statement for the extracted data. The paper's author reports element-by-element identity with the original AlphaTensor NPZ. We retain that as attributed provenance evidence, not as our own comparison.

### 8.5 Remaining work

The exact tensor identity is now verified by the Library's own Python implementation and CI. A second in-house verification implementation has now been added: `scripts/verify_tensor_basis_products.py`. Instead of expanding each tensor coefficient, it evaluates all 256 pairs of matrix-unit inputs, packs each 4×4 output as a 16-bit vector, and compares all 4,096 output bits against ordinary matrix multiplication. It is exercised both from the ProofXiv source and from a direct adapter for the Matrix Multiplication Catalog's rank-major/column-major JSON encoding. A one-bit corruption is rejected. GitHub Actions run [#103](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49494985316) passed.

The Matrix Multiplication Catalog's own Java `SymbolicVerifier` has now been executed from its pinned source commit `1cb19604aceb5575d110688416f5857c7547a742` against the pinned catalog JSON representation. It returned `OK F2 : exact in F2`. A one-bit-corrupted copy returned `FAIL F2 : F2 trilinear identity fails at 1 positions`, and the workflow required that rejection. GitHub Actions run [External AlphaTensor F2 verification #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495323892) passed. This is a genuine external implementation check, not just another implementation written by this Library.

A separate preprint by Wu and Peng (version 1.1.0, 2026-12-05) proves `R_F₂(⟨4,4,4⟩) ≥ 39`, narrowing the current interval to `[39,47]`. The Library has added its claim, paper, companion repository, and case study. The authors' companion exact Python/C++ verifiers have now been run from pinned commit `82f799d1eafba087d35d9af66ea36a0067ac3538` with hash-pinned upstream inputs. `verify_rectangular_bootstrap.py`, `verify_rank36.py`, `verify_rank37.py`, and the C++17 `verify_capped_333.cpp` all passed in GitHub Actions run [#2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495663689). The C++ run checked 80,096,448 candidate unions across three cases and found zero survivors. This reproduces the authors' published finite checks; it is not an independent derivation of their theorem.

Remaining: confirm the new companion-verifier CI run, complete the source extraction license/provenance audit, and preserve a final report distinguishing factorization correctness from rank optimality and implementation cost.

**Next action:** complete the original AlphaTensor extraction's provenance/license review, then investigate the remaining rank interval [39,47] without claiming optimality.

## 9. Interpretation limits

A successful run establishes that this exact rank-47 factorization implements 4×4 matrix multiplication over F₂. It does not establish that rank 47 is minimal, that the scheme is faster on any hardware, or that it works over the real or complex numbers.
