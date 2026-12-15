# Exact tensor-decomposition verifier over F₂

This tool independently checks whether three binary factor matrices encode the
matrix-multiplication tensor over the finite field F₂.

## Input format

Provide a UTF-8 JSON object with three row-major matrices:

- `U`: (n²) × R left-encoder matrix
- `V`: (n²) × R right-encoder matrix
- `W`: (n²) × R output-decoder matrix

Each column is one rank-one term. Every coefficient must be the integer 0 or 1.
For every choice of input entries A[i,k], B[k',j], and output entry C[i',j'],
the checker verifies the exact tensor coefficient identity

```
sum_r U[i*n+k,r] * V[k'*n+j,r] * W[i'*n+j',r]
  = 1  iff  k = k', i = i', and j = j'   (mod 2)
```

All  n⁶  coefficients are checked using Python integer operations and XOR.
No floating-point arithmetic, third-party packages, network access, or pickle
deserialization is used.

## Run

```bash
python scripts/verify_tensor_factorization.py factorization.json --expected-rank 47
```

A successful run reports the matrix dimension, rank, number of coefficients
checked, field, and exact-match result. For 4×4 matrices it checks all 4,096
tensor coefficients.

## Current validation boundary

The Library now has two mathematically equivalent but algorithmically distinct exact checks:

1. `scripts/verify_tensor_factorization.py` expands and checks each tensor coefficient.
2. `scripts/verify_tensor_basis_products.py` evaluates every pair of matrix-unit inputs and compares the complete output bit-vector.

The second method checks 256 basis-input pairs and all 16 output bits for each pair (4,096 bits total), using a different contraction order and output packing. Both methods are exercised against the AlphaTensor factors. The suite also includes:
- a schoolbook 2×2 decomposition as a known positive fixture;
- deliberately corrupted and malformed fixtures as negative tests; and
- the retrieved AlphaTensor 4×4 F₂ rank-47 text artifact, with a SHA-256 assertion, documented W-coordinate transpose, exhaustive 4,096-coefficient check, and one-bit corruption control.

The source parser is `scripts/convert_alphatensor_text.py`; the preserved source is `experiments/fixtures/alphatensor-4x4-f2-rank47.txt`. A second data representation from `solven-eu/matmulcatalog_schemes` is preserved at `experiments/fixtures/alphatensor-matmulcatalog-scheme.json`; its U/V/W arrays are compared element-by-element with the ProofXiv source in the test suite. The parser transposes W's 4×4 coordinate because the source paper specifies the scheme with transposed C. The regression test exercises the parser and this verifier directly. GitHub Actions run [#89](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49494235968) passed on 2026-12-15 for commit `a71180bd2d6a50a4cfa58cdaed2060fceaf25620`. It ran the SHA-256 assertion, parser, exhaustive Python verifier, and one-bit corruption control as part of the test suite. This verifies the supplied factorization's exact tensor identity over F₂; rank optimality and execution of an external third-party verifier remain open. The second catalog representation agrees element-by-element. GitHub Actions run [#103](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49494985316) passed with both exact verification methods, both source-format paths, and corruption controls. The Matrix Multiplication Catalog's Java verifier has been inspected but not yet executed by this Library.

The official AlphaTensor repository distributes `factorizations_f2.npz`.
Its accompanying notebook uses NumPy object loading with pickle enabled.
This project deliberately does not load that file with `allow_pickle=True`.
The exact 4×4 factorization is now preserved as reviewable plain text, with its published content-address identifier checked by CI. The original upstream NPZ has not been independently downloaded or compared by this Library.

A contributor has separately posted a JSON factorization, an exact tensor
verifier, and a 178-XOR circuit in
[AlphaTensor issue #21](https://github.com/google-deepmind/alphatensor/issues/21).
A later comment reports a 166-XOR circuit using a different basis. These are
community contributions in an open issue, not an official AlphaTensor release
or a global XOR-optimality result. The Library has not independently run those
packages. The 178/166 figures count XOR gates in the linear stages, not total
runtime or all arithmetic operations.

## Scope

An exact tensor identity establishes that the supplied factors implement
matrix multiplication over F₂. It does not prove that the rank is minimal,
that the algorithm is faster on hardware, or that a result transfers to ℝ or ℂ.
