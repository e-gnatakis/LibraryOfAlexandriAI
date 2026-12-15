# Case study: AlphaTensor and 4×4 matrix multiplication over F₂

**Record:** `alphatensor-4x4-f2-rank47`  
**Assessment:** Candidate claim record; peer-reviewed primary paper and official algorithm repository identified. This Library has not independently checked the released factorization.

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

- The Library has not independently parsed and checked the released factorization file.
- No independent reproduction is recorded here.
- No proof-assistant formalization is recorded here.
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
| Correctness basis | Tensor decomposition described by authors as provably correct | This Library has not independently checked the released factorization. |
| Formal verification | Not assessed by this Library | No proof-assistant check is claimed. |
| Independent reproduction | Not performed by this Library | No independent rerun is recorded. |
| Optimality | Not established | A rank-47 construction is an upper bound, not a proof of minimality. |
| Domain | F₂ only for this claim | Do not transfer the multiplication count to ℝ or ℂ. |

## 6. Relation to the AlphaEvolve 48-multiplication result

The Library separately records AlphaEvolve's 48-multiplication construction for 4×4 complex matrix multiplication. The two results are not competing claims about the same algebraic problem:

- **AlphaTensor:** 47 multiplications over F₂.
- **AlphaEvolve:** 48 multiplications over ℂ.

The coefficient field changes the tensor and the admissible decompositions. The records must remain distinct rather than being merged into a simplistic leaderboard.

## 7. Existing community verification work

An open issue in the official AlphaTensor repository contains a contributor submission reporting an exact tensor verifier and a 178-XOR implementation of the released rank-47 factorization. A comment dated 2026-12-14 reports a 166-XOR circuit after changing the factor basis, with a stated coefficient-by-coefficient check. These are community-reported results in an open issue, not an official release or a global optimality result. The Library has not independently downloaded, executed, or reviewed the submitted package. See [upstream issue #21](https://github.com/google-deepmind/alphatensor/issues/21).

The Library has now added a separate standard-library Python verifier for JSON factor matrices. Its unit tests currently validate the verifier on a known 2×2 schoolbook decomposition and corrupted negative fixtures. The 4×4 rank-47 AlphaTensor artifact has **not** yet been run through this verifier.

## 8. Next verification steps

1. Pin the exact factorization file and repository commit used for assessment.
2. Write a small independent checker using exact arithmetic in F₂.
3. Verify that the tensor reconstructed from the 47 rank-one terms equals the 4×4 matrix-multiplication tensor.
4. Include negative tests by perturbing one factor and confirming that the checker rejects the altered decomposition.
5. Have an independent reviewer inspect the checker, inputs, and output.
6. Record hashes, code, environment, reviewer, and date before changing any evidence status.

## 9. Registry links

- [Repository catalogue](../../registry/repositories.json)
- [Discovery record](../../registry/discoveries.json)
- [Entities](../../registry/entities.json)
- [Relations](../../registry/relations.json)
- [Methodology](../METHODOLOGY.md)
- [Exact F₂ tensor verifier](../verification/EXACT_TENSOR_VERIFIER.md)


## 9. Additional independent catalog lead

The [solven-eu/matmulcatalog](https://github.com/solven-eu/matmulcatalog) project documents a scheme named `alphatensor_F2-4x4x4_m47_a340.json` in its separate [matmulcatalog_schemes data repository](https://github.com/solven-eu/matmulcatalog_schemes). Its README describes dense factor matrices `u`, `v`, and `w`, the F₂ field marker, and an exact residual verifier for small schemes.

This is a useful independent retrieval and cross-check lead. The Library has **not** retrieved the named JSON file, inspected its coefficients, or run either verifier on that file. The external catalog's description is therefore recorded as repository documentation, not as independent confirmation by this Library. Its README also states that imported schemes retain their upstream licenses; inspect the individual scheme metadata before reuse.
