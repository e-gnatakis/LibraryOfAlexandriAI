# EXP-001 — Exact verification of AlphaTensor F₂⟨4,4,4⟩ rank 47

**Status:** supplied rank-47 factorization passes two Library implementations and an independently maintained Java verifier; the companion finite checks for the rank-39 lower-bound preprint also pass CI.  
**Type:** exact computational reproduction  
**Domain:** algebraic complexity / bilinear algorithms  
**Target:** 4×4 matrix multiplication over F₂

## 1. Research questions

1. Does the supplied rank-47 factorization implement the 4×4 matrix-multiplication tensor exactly over F₂?
2. Do different verification implementations agree on the same factors?
3. What is the strongest lower bound currently recorded for this tensor rank?

This experiment verifies a concrete factorization and reproduces published finite checks. It does not prove that rank 47 is optimal.

## 2. Upper-bound artifact and provenance

The factorization source is the plain-text artifact attached to the ProofXiv paper [Mod-4 obstructions for completing the rank-47 F₂ algorithms for 4×4 matrix multiplication](https://proofxiv.org/papers/e30bb664-4af4-4072-98ca-7b84c02e631a):

- File: `data/at444_f2_r47.txt`
- Direct artifact: https://files.proofxiv.org/api/v1/artifacts/7672f28059a586d377031b8e4e9141dcb1e4a24232c6c8084b5b573d3f988b0e
- Published content-address identifier: `7672f28059a586d377031b8e4e9141dcb1e4a24232c6c8084b5b573d3f988b0e`
- Preserved Library fixture: `experiments/fixtures/alphatensor-4x4-f2-rank47.txt`

The source paper's author states that the text scheme matches the original AlphaTensor NPZ scheme element-by-element and in the same order. That statement is attributed provenance, not a byte-level comparison performed by this Library. The original DeepMind NPZ has not been independently downloaded or compared; its Python object serialization was deliberately not unpickled.

A second representation is preserved at `experiments/fixtures/alphatensor-matmulcatalog-scheme.json`, from `solven-eu/matmulcatalog_schemes` commit `fa2ae5f8e81bbc70333ec1a3234a565020f53fc8`, Git blob `857b61f1e0b0d18b4d2e3401e7f4aebc5be95b8f`. Its U/V/W arrays agree element-by-element and term-by-term with the ProofXiv text source. The catalog identifies the scheme as F₂, shape [4,4,4], rank 47.

The source uses a transposed-C convention. The parser `scripts/convert_alphatensor_text.py` applies the documented transpose to W when mapping into the Library's output-index convention. No coefficient is rounded, dropped, or recomputed.

**Remaining provenance gap:** the original NPZ bytes have not been compared against the extracted text file, and the extracted data's separate redistribution license has not yet been established.

## 3. Exact identity checks

### 3.1 Library verifier A — coefficient expansion

`scripts/verify_tensor_factorization.py` checks the tensor identity coefficient-by-coefficient over F₂. It checks all 4,096 coefficients and requires rank 47.

### 3.2 Library verifier B — basis-input evaluation

`scripts/verify_tensor_basis_products.py` evaluates all 256 pairs of matrix-unit inputs. Each product is compared as a complete 16-bit output vector, for 4,096 output bits total. This uses a different evaluation/contraction order from verifier A.

Both implementations are exercised using the ProofXiv text source. The basis-product verifier is also exercised from the Matrix Multiplication Catalog JSON representation.

### 3.3 Negative controls

Both Library implementations reject a deliberately corrupted factorization. The regression suite also checks source SHA-256, parser conventions, dimensions, field, and rank.

### 3.4 External Java verifier

The Matrix Multiplication Catalog's own `SymbolicVerifier` was compiled from pinned source commit `1cb19604aceb5575d110688416f5857c7547a742` and run against the catalog JSON export.

Observed output:

- Valid factorization: `OK F2 : exact in F2`
- One-bit-corrupted copy: `FAIL F2 : F2 trilinear identity fails at 1 positions`

The workflow requires both the positive result and the negative-control rejection. [GitHub Actions external verification run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495323892) passed.

This is an external implementation maintained in a separate project, not a third verifier written by this Library.

## 4. Lower bound and current interval

Wu and Peng, [Lower bounds of 32 and 39 for binary matrix multiplication](https://hexagonmath.org/pdf/2612.00461v1), version 1.1.0 dated 2026-12-05, prove:

- (R_{F_2}(\langle 3,4,4\rangle) \ge 32)
- (R_{F_2}(\langle 4,4,4\rangle) \ge 39)

Combined with the rank-47 construction, the current recorded interval is:

**(39 \le R_{F_2}(\langle 4,4,4\rangle) \le 47).**

The paper explicitly says that deciding whether a 39-term binary decomposition exists remains open. Rank 47 is not proved optimal.

### 4.1 Reproduction of the lower-bound paper's finite checks

The authors' companion repository was pinned to commit `82f799d1eafba087d35d9af66ea36a0067ac3538` (tag `v1.1.0`). Its scripts were run by this Library in [GitHub Actions external verification run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495663689), which passed.

Executed successfully:

- `verify_rectangular_bootstrap.py`
- `verify_rank36.py`
- `verify_rank37.py`
- C++17 `verify_capped_333.cpp)

The workflow fetched the input table from pinned upstream commit `22f87dd705718246e3256f4cb5b5bc47311eb53d` and checked its SHA-256 before the C++ run:

- `seeded334.tsv`: `550d5618f85ed581a6aadf0ae99be07a3d52f2c1768403987e3dac07c22f643e`
- `table_v2.tsv`: `06915f50549de2103b62200d0c5c63e9198ebf59a67275c8186efaa18560f792` (checked by the Python verifier)

The C++ check examined 77,109,685, 2,875,085, and 111,678 candidate unions in its three cases; all had zero survivors, for 80,096,448 total. This reproduces the authors' finite checks from pinned code and inputs. It is not a new proof independently derived by the Library, and the paper remains a preprint record.

## 5. CI and repository records

- Library exact tensor checks and factor-source comparison: [run #103](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49494985316).
- External Matrix Multiplication Catalog Java verifier: [run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495323892).
- Lower-bound paper's Python/C++ finite checks: [run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495663689).
- Registry and documentation validation after the latest research updates: [run #128](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495917027), passed.

Related records:

- [Rank-47 upper-bound case study](../case-studies/alphatensor-4x4-f2-matrix-multiplication.md)
- [Rank-39 lower-bound case study](../case-studies/binary-matrix-multiplication-lower-bound-39.md)
- [Exact tensor verifier documentation](../verification/EXACT_TENSOR_VERIFIER.md)

## 6. Interpretation and limitations

- The rank-47 factorization is an exact upper-bound witness over F₂.
- The lower-bound preprint gives 39; together they leave the interval [39,47].
- The lower-bound paper is a preprint, not a peer-reviewed publication in this record.
- Reproducing author-provided finite scripts is not the same as independently deriving the theorem.
- No proof that rank 47 is optimal has been established.
- No conclusion about real or complex matrix multiplication follows from this F₂ result.
- No hardware speed or XOR-gate optimality claim is established by this experiment.
- The community-reported 178-XOR and 166-XOR circuit submissions in AlphaTensor issue #21 have not been independently rerun by this Library.

## 7. Next work

1. Complete provenance and licensing review for the extracted upper-bound artifact; seek a safe, byte-level comparison with the official NPZ.
2. Study the remaining rank interval [39,47], including published local-optimality results and possible routes to stronger lower bounds.
3. Preserve all future independent checks, failed attempts, and discrepancies as separate evidence records.
