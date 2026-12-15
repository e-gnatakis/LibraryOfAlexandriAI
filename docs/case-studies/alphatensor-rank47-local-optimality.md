# Case study: Local optimality barriers around rank-47 schemes over F₂

**Record:** `alphatensor-rank47-local-optimality-depth18`  
**Status:** Preprint claim; Library has reproduced one AlphaTensor depth-18 certificate, but has not reproduced the full theorem or Lean development  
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

The paper formalizes Theorems 3.1(a), 1.1 and 7.10 and local optimality through depth 16 in Lean 4; the depth-17 and depth-18 checks use compiled `native_decide` evaluations. The paper states that the kernel checks the formal lemmas, certificate-checker soundness, and enumeration soundness, while the trusted base for compiled evaluations also includes the Lean compiler and runtime. The proof of local optimality to depth 8 for every equivalent decomposition is kernel-only.

The formalization does not cover the pairwise inequivalence of the five schemes, their automorphism-group orders, distinctness of their factors, or that the Lean data for AT47 and KM47 match the published schemes. Those are explicitly stated boundaries, not reasons to discard the formal result.

The author explicitly discloses substantial generative-AI contributions: AI tools helped with the conceptual approach and central technical work, including finding and proving results, the peeling lemma, enumeration and certification methods, programs, certificate checkers, Lean formalization, and error checking. The author states that they take full responsibility for the paper. This is the author's contribution statement, not an independent audit.

The paper describes a combination of:

- a peeling lemma;
- substitution methods;
- a refinement called substitution over subspaces with lifting;
- SAT-based certificates for difficult subsets;
- independently checked post-processing certificates and selected in-line certificates.

The formalization has important stated boundaries:

1. The pairwise inequivalence of the five schemes is not itself formalized.
2. The correspondence between the Lean data for AlphaTensor and Kauers–Moosbauer and the published schemes is not itself formalized.
3. Some Lean evaluations use compiled decision procedures, so the trusted base includes the compiler for those checks.

The Library checked the v2.0 source ZIP MD5 and ZIP integrity, inspected the README, license files, build scripts, and checker specification, and executed the archived C++ checker against the AlphaTensor depth-18 certificate. The reproduced run processed 175,777,921 nodes and 175,252,609 rank computations, peeled 288,336 terms, and reported one valid block with zero invalid blocks in 508.91 seconds ([Library CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498795483)). This is a reproduction of one certificate only; the Library has not reproduced the full theorem, all five schemes, or the Lean development.

## 5. Reproducibility archive

The author provides a versioned [Zenodo v2.0 archive](https://zenodo.org/records/23652770), containing:

- five rank-47 decompositions (AT47, KM47, C3, C4, C5);
- enumeration and certification programs;
- independently written certificate checkers in Python and C++;
- Lean 4 development archives;
- selected large substitution and DAG certificates;
- result tables, build/check instructions, and SHA-256 manifests.

The archive README and license files were downloaded and inspected by a non-executing GitHub Actions workflow. The scope is explicit: all Python/C/C++/header/shell programs and scripts are Apache-2.0; decompositions, certificates, result tables, specifications, documentation, and the separate data-record files are CC-BY-4.0. The archive's ZIP integrity and published MD5 were checked by the Library. This is a source-integrity check, not execution of its research code.

The archive description reports that every stored substitution certificate passes its checker and that the four difficult C3 DAG certificates pass the DAG checker with LRAT proofs checked by `lrat-check`. It also reports regeneration and checking of 14,229,154 post-processing certificates. These are source-reported outcomes; the Library has not yet rerun them.

The archive lists the AlphaTensor depth-18 certificate `set2_at47.cert.zst` (22.0 MB compressed; Zenodo MD5 `a3fa8b0b0eae16f5ba5ce5bf77913f1a`). Its uncompressed certificate is about 4.26 GB and the source reports 175,777,921 nodes in 473 seconds on one core. The published uncompressed SHA-256 is `d2ac1a180375008a44788e3cc2555355a8f49e083f89775b23bbf9f8a7ff9179`. The Library reproduced this one certificate: 175,777,921 nodes, 175,252,609 rank computations, 288,336 terms peeled, 508.91 seconds, one valid block, zero invalid blocks. The differing elapsed times are not a benchmark because environments differ.

## 6. What it does not prove

- It does not prove that the tensor rank is 47.
- It does not rule out a rank-46 decomposition that is substantially different from the five known rank-47 classes.
- It does not improve the global lower bound of 39.
- It does not imply anything directly about real or complex matrix multiplication.
- It does not establish a hardware-speed improvement or an XOR-gate optimum.

## 7. Relation to the Library's current rank interval

The Library currently records:

[
39 leq R_{\mathbb{F}_2}(\langle 4,4,4\rangle) leq 47.
]

The rank-39 lower bound comes from Wu and Peng's separate preprint. The rank-47 upper bound is witnessed by the AlphaTensor factorization, which this Library has checked using two in-house exact implementations and the independent Matrix Multiplication Catalog Java verifier.

Tomar's local-optimality result does not tighten either endpoint. It constrains the geometry of the search space between them.

## 8. Recommended next experiments

1. Retrieve the exact versioned source bundle and identify the Lean project revision and all external dependencies.
2. Reproduce the formal build in a pinned environment, recording compiler, Lean, Mathlib, and SAT-checker versions.
3. Inspect the five scheme data files and verify their correspondence to the published AlphaTensor and Kauers–Moosbauer artifacts.
4. Independently test the overlap statement on available rank-47 schemes.
5. Design rank-46 searches that deliberately avoid the forbidden local-replacement neighborhoods, rather than spending compute on local moves already excluded by the theorem.

## 8. Sources

- Tomar, *Local optimality of rank-47 schemes for 4×4 matrix multiplication over F₂*, [Hexagon version 2](https://hexagonmath.org/2611.00375v2).
- [Zenodo version 4 preprint archive](https://doi.org/10.5281/zenodo.24645836).\n- [Zenodo v2.0 code, Lean, and certificate archive](https://zenodo.org/records/23652770).
- Fawzi et al., *Discovering faster matrix multiplication algorithms with reinforcement learning*, [Nature 2022](https://doi.org/10.1038/s41586-022-05172-4).
- Wu and Peng, *Lower bounds of 32 and 39 for binary matrix multiplication*, [preprint version 1.1.0](https://hexagonmath.org/pdf/2612.00461v1).
