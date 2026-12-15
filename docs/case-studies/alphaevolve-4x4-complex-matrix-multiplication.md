# Case study: AlphaEvolve and 4×4 complex matrix multiplication

**Record:** `alphaevolve-4x4-complex-matmul-48`  
**Assessment:** Candidate claim record; primary manuscript and author-provided verification material identified. Independent reproduction by this Library has not been performed.

## 1. Claim

The AlphaEvolve paper reports an algorithm that multiplies two 4×4 complex-valued matrices using 48 scalar multiplications. The paper compares this with the 49 scalar multiplications required by the recursive Strassen construction for this setting.

This is a finite-dimensional bilinear algorithm result. It must not be confused with a claim that the asymptotic matrix multiplication exponent `ω` has been improved, or that 48 is the optimal rank for this problem.

## 2. Primary sources

1. **Primary manuscript:** [Novikov et al., *AlphaEvolve: A coding agent for scientific and algorithmic discovery*](https://arxiv.org/abs/2506.13131) (2025).
2. **Official AlphaEvolve repository:** [google-deepmind/alphaevolve](https://github.com/google-deepmind/alphaevolve).
3. **Official results companion:** [google-deepmind/alphaevolve_results](https://github.com/google-deepmind/alphaevolve_results).
4. **Author-provided notebook:** [mathematical_results.ipynb](https://github.com/google-deepmind/alphaevolve_results/blob/main/mathematical_results.ipynb).

The companion repository describes the notebook as containing mathematical results from the paper and corresponding code for checking their correctness. The notebook is an author-provided verification artifact, not an independent replication.

## 3. What the record supports

- The authors report a 48-multiplication construction for 4×4 complex matrix multiplication.
- The reported comparison is with the 49-multiplication recursive Strassen construction in this setting.
- A public companion notebook is provided as verification material.
- The mathematical setting matters: AlphaTensor's 47-multiplication result is over the finite field `F₂`, which is a different algebraic setting and is not a direct contradiction.

## 4. What this Library has not established

- The Library has not executed the notebook.
- The Library has not independently reconstructed or checked all tensor/decomposition identities.
- No independent reproduction is recorded in this case study.
- No formal proof assistant verification is recorded.
- The record does not establish that 48 is optimal.
- The record does not establish a new asymptotic bound on `ω`.

These are explicit limits, not claims that the result is incorrect.

## 5. Evidence assessment

| Dimension | Current assessment | Meaning |
|---|---|---|
| Primary publication | Preprint identified | The authors' manuscript is available. |
| Artifact availability | Available | The official companion repository and notebook are public. |
| Formal verification | Not assessed | No proof-assistant verification is claimed here. |
| Independent review | Not recorded | No independent review is included in this record. |
| Independent reproduction | Not performed by this Library | The notebook has not been independently run and assessed here. |
| Optimality | Not established | A construction with 48 multiplications does not prove no construction with fewer exists. |

## 6. Next verification steps

1. Pin the exact paper version and notebook commit used for assessment.
2. Inspect the notebook's relevant section and identify the exact decomposition and coefficient domain.
3. Reimplement a minimal independent checker using exact arithmetic, not floating-point tolerances.
4. Test every tensor identity and include negative tests that must fail under a deliberately modified coefficient.
5. Have an independent reviewer inspect the checker, inputs, and result.
6. Record the checker source, environment, hashes, outputs, reviewer, and date before changing any evidence status.

The Library must not upgrade the claim's evidence status merely because an AI assistant or another catalogue says it has been checked.

## 7. Registry links

- [Repository catalogue](../../registry/repositories.json)
- [Discovery record](../../registry/discoveries.json)
- [Entities](../../registry/entities.json)
- [Relations](../../registry/relations.json)
- [Methodology](../METHODOLOGY.md)
