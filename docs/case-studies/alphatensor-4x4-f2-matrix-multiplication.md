# Case study: AlphaTensor and 4×4 matrix multiplication over F₂

**Record:** `alphatensor-4x4-f2-rank47`  
The record remains a candidate. [EXP-020-G](../../experiments/exp020-lean/source/README.md) checked the original 4×4 F₂ array and linked it to the archived Lean statement.

## 1. Claim

Fawzi et al. report that AlphaTensor discovered a rank-47 tensor decomposition for multiplying two 4×4 matrices over the finite field F₂ (arithmetic modulo 2). This improves on the 49 scalar multiplications used by the two-level Strassen construction in that same setting.

The coefficient domain is essential. This is not a 47-multiplication algorithm over the real or complex numbers. It is also not, by itself, a new asymptotic matrix multiplication exponent for those fields.

## 2. Primary sources

1. **Peer-reviewed paper:** [Fawzi et al., *Discovering faster matrix multiplication algorithms with reinforcement learning*](https://doi.org/10.1038/s41586-022-05172-4), *Nature* 610, 47–53 (2022).
2. **Official companion repository:** [google-deepmind/alphatensor](https://github.com/google-deepmind/alphatensor).
3. **Released algorithm data:** [AlphaTensor algorithms directory](https://github.com/google-deepmind/alphatensor/tree/main/algorithms).
4. **Open full text:** [PubMed Central full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC9534758/).

The paper formulates matrix multiplication as a tensor-decomposition problem and describes the discovered algorithms as provably correct. The companion repository publishes factorizations, including files for arithmetic modulo 2, as well as notebooks and supporting code.

## 3. What the record supports

- The peer-reviewed paper reports a 47-multiplication construction for 4×4 matrix multiplication over F₂.
- The comparison is with 49 multiplications for two levels of Strassen's algorithm in the same finite-field setting.
- The official repository makes algorithm factorization data available for inspection.
- The paper also studies standard arithmetic, structured bilinear operations, and hardware-specific runtime optimization; these are separate results and should receive separate records if catalogued.

## 4. What this Library has not established

- The record does not establish that rank 47 is optimal.
- The F₂ result does not imply the same multiplication count over ℝ or ℂ.
- The finite 4×4 result does not alone establish a new asymptotic exponent over ℝ or ℂ.
- The Library has not reproduced the paper's hardware benchmarks.

These are explicit limits on this Library's assessment, not objections to the published result.

## 5. Evidence assessment

| Dimension | Current assessment | Meaning |
|---|---|---|
| Publication | Peer-reviewed paper identified | The primary result appears in *Nature*. |
| Algorithm artifact | Available | The official repository publishes factorization data. |
| Correctness basis | Exact tensor identity | Two Python checks agree on the published array. |
| Formal verification | [EXP-020-F](../../experiments/exp020-lean/README.md) | Lean covers arbitrary sums of matrix units for the fixed masks. |
| Independent reproduction | [EXP-001](../experiments/EXP-001-alphatensor-rank47-reproduction.md) and EXP-020-G | The fixtures reproduce all 47 ordered terms. The source comparison runs outside Lean. |
| Optimality | Not established | A rank-47 construction is an upper bound, not a proof of minimality. |
| Domain | F₂ only for this claim | Do not transfer the multiplication count to ℝ or ℂ. |

## 6. Relation to the AlphaEvolve 48-multiplication result

The Library separately records AlphaEvolve's 48-multiplication construction for 4×4 complex matrix multiplication. The two results are not competing claims about the same algebraic problem:

- **AlphaTensor:** 47 multiplications over F₂.
- **AlphaEvolve:** 48 multiplications over ℂ.

The coefficient field changes the tensor and the admissible decompositions. The records must remain distinct rather than being merged into a simplistic leaderboard.

## 7. Existing community verification work

An open issue in the official AlphaTensor repository contains a contributor submission reporting an exact tensor verifier and a 178-XOR implementation of the released rank-47 factorization. A comment dated 2026-12-14 reports a 166-XOR circuit after changing the factor basis, with a stated coefficient-by-coefficient check. These are community-reported results in an open issue, not an official release or a global optimality result. The Library has not independently downloaded, executed, or reviewed the submitted package. See [upstream issue #21](https://github.com/google-deepmind/alphatensor/issues/21).

## 8. Next verification step

An independent reviewer should inspect the source conversion, theorem and evidence before any change in review status. Record the review scope, reviewer and date.

## 9. Registry links

- [Repository catalogue](../../registry/repositories.json)
- [Discovery record](../../registry/discoveries.json)
- [Entities](../../registry/entities.json)
- [Relations](../../registry/relations.json)
- [Methodology](../METHODOLOGY.md)
- [Exact F₂ tensor verifier](../verification/EXACT_TENSOR_VERIFIER.md)


## 10. Matrix Multiplication Catalog

The [solven-eu/matmulcatalog](https://github.com/solven-eu/matmulcatalog) project documents a scheme named `alphatensor_F2-4x4x4_m47_a340.json` in its separate [matmulcatalog_schemes data repository](https://github.com/solven-eu/matmulcatalog_schemes). Its README describes dense factor matrices `u`, `v`, and `w`, the F₂ field marker, and an exact residual verifier for small schemes.

The Library checked the pinned JSON export against both the ProofXiv text and the published DeepMind array. The [Java verifier run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495323892) accepted the catalog scheme and rejected a corrupted copy. Redistribution terms for the separate extractions remain under review.
