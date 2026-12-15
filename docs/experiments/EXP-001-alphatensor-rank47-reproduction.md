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

## 8. Current state and blocker

The Library's verifier exists and its unit tests pass on a known 2×2 schoolbook decomposition and corrupted fixtures. That does not verify the AlphaTensor artifact.

The independent Matrix Multiplication Catalog README identifies the data repository `solven-eu/matmulcatalog_schemes`, mounted as a submodule at `src/main/resources/catalog/` in the main project. Its data repository README says imported schemes live under `schemes/known/`. The specific AlphaTensor JSON file is documented by the main catalog, but the connected GitHub file API has not yet returned the file. The pinned submodule commit and file bytes therefore remain to be obtained.

**No rank-47 reproduction is claimed at this stage.**

## 9. Interpretation limits

A successful run establishes that this exact rank-47 factorization implements 4×4 matrix multiplication over F₂. It does not establish that rank 47 is minimal, that the scheme is faster on any hardware, or that it works over the real or complex numbers.
