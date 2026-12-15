# Case study: Local optimality barriers around rank-47 schemes over F₂

**Record:** `alphatensor-rank47-local-optimality-depth18`  
**Status:** Candidate research claim from a preprint; Library has not reproduced its Lean development  
**Author:** Tejasvi Singh Tomar  
**Current version:** Hexagon v2, 29 November 2026  
**Version archive:** [Zenodo version 4](https://doi.org/10.5281/zenodo.24645836)  
**Primary record:** https://hexagonmath.org/2611.00375v2

## 1. Research question

The AlphaTensor construction gives an upper bound of 47 for the tensor rank of 4×4 matrix multiplication over F₂. The lower bound currently recorded by this Library is 39. A natural question is whether a rank-46 construction can be obtained by making a small local modification to one of the known rank-47 schemes.

Tomar's preprint studies precisely this local-replacement question.

## 2. Main claim

The paper proves that five pairwise inequivalent rank-47 decompositions over F₂ are locally optimal to depth 18. The five classes include:

- the AlphaTensor scheme;
- the Kauers–Moosbauer scheme;
- other publicly available rank-47 schemes known to the author;
- one additional scheme discovered in the author's flip-graph searches.

Here, local optimality to depth 18 means that no subset of at most 18 rank-one terms can be replaced by fewer rank-one terms while preserving the combined tensor contribution of that subset.

The paper derives the consequence that any rank-46 decomposition shares at most 28 terms with any of these five rank-47 classes.

## 3. Why this matters

This is a meaningful restriction on local search.

A strategy that starts from AlphaTensor's 47 terms and repeatedly tries to replace a small group of terms with fewer terms cannot reach rank 46 through a replacement involving 18 or fewer terms. A rank-46 candidate must differ substantially from each of the five listed schemes: it can share at most 28 terms with any one of them.

This does **not** show that rank 46 is impossible. It says that a successful rank-46 construction, if one exists, cannot be a small local repair of one of these known decompositions.

## 4. Proof and verification status

The author reports that local optimality to depth 18 is also proved in Lean 4. The paper describes a combination of:

- a peeling lemma;
- substitution methods;
- a refinement called substitution over subspaces with lifting;
- SAT-based certificates for difficult subsets;
- independently checked post-processing certificates and selected in-line certificates.

The formalization has important stated boundaries:

1. The pairwise inequivalence of the five schemes is not itself formalized.
2. The correspondence between the Lean data for AlphaTensor and Kauers–Moosbauer and the published schemes is not itself formalized.
3. Some Lean evaluations use compiled decision procedures, so the trusted base includes the compiler for those checks.

The Library has not yet downloaded or executed the Lean development. The result remains a preprint claim in this registry.

## 5. What it does not prove

- It does not prove that the tensor rank is 47.
- It does not rule out a rank-46 decomposition that is substantially different from the five known rank-47 classes.
- It does not improve the global lower bound of 39.
- It does not imply anything directly about real or complex matrix multiplication.
- It does not establish a hardware-speed improvement or an XOR-gate optimum.

## 6. Relation to the Library's current rank interval

The Library currently records:

[
39 leq R_{\mathbb{F}_2}(\langle 4,4,4\rangle) leq 47.
]

The rank-39 lower bound comes from Wu and Peng's separate preprint. The rank-47 upper bound is witnessed by the AlphaTensor factorization, which this Library has checked using two in-house exact implementations and the independent Matrix Multiplication Catalog Java verifier.

Tomar's local-optimality result does not tighten either endpoint. It constrains the geometry of the search space between them.

## 7. Recommended next experiments

1. Retrieve the exact versioned source bundle and identify the Lean project revision and all external dependencies.
2. Reproduce the formal build in a pinned environment, recording compiler, Lean, Mathlib, and SAT-checker versions.
3. Inspect the five scheme data files and verify their correspondence to the published AlphaTensor and Kauers–Moosbauer artifacts.
4. Independently test the overlap statement on available rank-47 schemes.
5. Design rank-46 searches that deliberately avoid the forbidden local-replacement neighborhoods, rather than spending compute on local moves already excluded by the theorem.

## 8. Sources

- Tomar, *Local optimality of rank-47 schemes for 4×4 matrix multiplication over F₂*, [Hexagon version 2](https://hexagonmath.org/2611.00375v2).
- [Zenodo version 4 archive](https://doi.org/10.5281/zenodo.24645836).
- Fawzi et al., *Discovering faster matrix multiplication algorithms with reinforcement learning*, [Nature 2022](https://doi.org/10.1038/s41586-022-05172-4).
- Wu and Peng, *Lower bounds of 32 and 39 for binary matrix multiplication*, [preprint version 1.1.0](https://hexagonmath.org/pdf/2612.00461v1).
