# EXP-001 — Independent verification of AlphaTensor F₂⟨4,4,4⟩ rank 47

**Status:** blocked — source artifact retrieval  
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

## 8. Retrieval investigation and current blocker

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

### 8.4 Current status

The artifact retrieval path is better specified, but the provenance gate is still unmet: no raw factorization bytes, SHA-256, or pinned source file have been recorded. No rank-47 reproduction is claimed.

**Next action:** obtain the issue's JSON package through a supported attachment route or locate a plain-text export in a pinned repository commit; inspect its schema and hash before running any code.

## 9. Interpretation limits

A successful run establishes that this exact rank-47 factorization implements 4×4 matrix multiplication over F₂. It does not establish that rank 47 is minimal, that the scheme is faster on any hardware, or that it works over the real or complex numbers.
