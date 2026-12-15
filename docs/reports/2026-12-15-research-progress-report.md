# Research Progress Report — 15 December 2026

**Project:** Library of AlexandriAI  
**Reporting scope:** current repository state and the AlphaTensor F₂ reproducibility programme  
**Repository:** https://github.com/e-gnatakis/LibraryOfAlexandriAI

## Executive summary

The Library has moved beyond a catalogue-only prototype. Its first mathematical pilot now contains a verified rank-47 construction for 4×4 matrix multiplication over F₂, two exact in-house verification implementations, a third-party Java symbolic verifier, and a reproduced set of finite computational checks supporting a separate published lower-bound argument.

The current mathematical interval recorded by the project is:

**39 ≤ R_F₂(⟨4,4,4⟩) ≤ 47.**

The lower endpoint comes from the Wu–Peng preprint; the upper endpoint comes from the AlphaTensor rank-47 factorization. The interval is not closed. In particular, rank 47 has not been proved optimal.

A further preprint by Tomar proves local optimality to depth 18 for five known rank-47 schemes, including AlphaTensor. The Library has downloaded and integrity-checked its v2.0 reproducibility archive, inspected its licenses and checker source, and started reproducing one concrete AlphaTensor depth-18 certificate. That final checker execution remains **in progress**, not passed.

## 1. Repository inventory

| Item | Current count | Interpretation |
|---|---:|---|
| Repository candidates | 27 | Identified resources; not all fully audited |
| Scientific discovery records | 5 | Specific claims with evidence and limitations |
| Typed entities | 43 | Papers, claims, repositories, artifacts, etc. |
| Sourced relations | 21 | Explicitly recorded relationships |
| Automated unit tests | 20 | 9 registry-search tests + 11 tensor-factorization tests |

The registry validator and documentation workflow most recently passed in [GitHub Actions run #162](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49499411205).

## 2. AlphaTensor rank-47 reproduction — EXP-001

**Target:** exact bilinear tensor rank of 4×4 matrix multiplication over F₂.

Completed checks:

1. Preserved the ProofXiv plain-text factorization with its content-address hash checked in CI.
2. Compared the U/V/W factor arrays element-by-element with a separately maintained Matrix Multiplication Catalog JSON export.
3. Verified all 4,096 tensor coefficients over F₂ using the Library's coefficient-expansion implementation.
4. Independently checked all 256 pairs of matrix-unit inputs and all 4,096 output bits using a second implementation.
5. Deliberately corrupted factors and confirmed both in-house verifiers reject them.
6. Ran the Matrix Multiplication Catalog Java `SymbolicVerifier` on the pinned catalog representation: it accepted the valid scheme and rejected a one-bit-corrupted copy.

Relevant runs:
- [Exact factorization and basis checks — run #103](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49494985316)
- [External Java verifier — run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495323892)

**Established:** the supplied rank-47 factors implement the 4×4 matrix multiplication tensor exactly over F₂.

**Not established:** global rank optimality, lower XOR circuit complexity, hardware speedup, or a result over the real or complex fields.

**Open provenance item:** the Library has not independently byte-compared the extracted text factorization with the original DeepMind NPZ. The NPZ contains Python object data; the project has deliberately avoided unsafe pickle loading. Redistribution rights for the extracted artifact still require a source-specific determination.

## 3. Lower bound 39 — Wu and Peng

The preprint *Lower bounds of 32 and 39 for binary matrix multiplication* states:

- R_F₂(⟨3,4,4⟩) ≥ 32
- R_F₂(⟨4,4,4⟩) ≥ 39

The Library pinned the companion repository and inputs, then executed the authors' Python and C++ finite-check programs in CI. The C++ check examined 80,096,448 candidate unions across three cases, with zero survivors. [External verification run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495663689) passed.

This is a reproduction of the authors' finite computational checks from pinned code and inputs. It is not an independent derivation of the paper's theorem, and the paper remains a preprint record.

## 4. Local optimality to depth 18 — Tomar

Tomar's preprint states that five pairwise inequivalent rank-47 decompositions over F₂, including AlphaTensor, are locally optimal to depth 18. It further derives that any rank-46 decomposition can share at most 28 terms with each of those five classes.

This constrains local search. It does **not** prove rank 47 is globally optimal and does not exclude a rank-46 decomposition substantially different from the five known classes.

### Archive audit completed

The Library's non-executing archive inspection workflow:

- verified the published MD5 of the v2.0 source ZIP;
- tested ZIP integrity;
- checked the internal SHA-256 manifest;
- inspected the README, license files, build instructions, checker specification, and Python/C++ checker sources;
- recorded Apache-2.0 scope for programs/scripts and CC-BY-4.0 scope for schemes, certificates, result tables, specifications, and documentation.

[Archive inspection CI run #4](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498589353) passed.

### EXP-002 certificate reproduction in progress

The project selected the archived AlphaTensor `set2_at47.cert.zst` certificate for one 18-term subset.

- Compressed certificate MD5 verified.
- Uncompressed SHA-256 verified.
- C++17 checker built successfully.
- The checker execution is currently running in [EXP-002 CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498795483).

**Current status: pending.** The checker has not yet returned its required summary of one valid block and zero invalid blocks. No successful reproduction is claimed.

Even a successful run would reproduce this one certificate only. It would not by itself reproduce the full depth-18 theorem, all five schemes, or the Lean formalization.

## 5. Project maturity and progress

The repository includes:

- versioned JSON registries and a JSON Schema;
- a standard-library Python validator and CI;
- a read-only CLI for registry search, record inspection, and relation traversal;
- a lightweight browser research explorer prototype;
- methodology, roadmap, status dashboard, verification documentation, and evidence-led case studies.

The core remains free-first and does not depend on a paid database, hosted search service, or commercial API. The browser explorer is a local prototype, not a deployed public search service. The project-wide license has not yet been selected; external records retain their own license and access terms.

### Phase progress

Progress is measured by checked roadmap deliverables, not by a single overall score:

| Phase | Completed | Progress |
|---|---:|---:|
| Reliable foundation | 4 / 7 | 57% |
| Evidence-led catalogue | 3 / 6 | 50% |
| Library v0.1 discovery workflow | 6 / 7 | 86% |
| Research knowledge graph | 0 / 4 | 0% |
| Reproducibility and analysis | 2 / 5 | 40% |
| Open research infrastructure | 0 / 4 | 0% |

These are planning indicators, not scientific-quality scores.

## 6. Risks and limitations

1. **Scientific scope:** all rank statements in this pilot concern exact bilinear tensor rank over F₂ unless a source explicitly states a valid extension.
2. **Preprint status:** the rank-39 and local-optimality papers are recorded as preprints, not peer-reviewed results.
3. **Reproduction boundary:** rerunning author-provided finite scripts or one certificate is not equivalent to independently proving the associated theorem.
4. **Artifact provenance:** the AlphaTensor source-factorization license and byte-level NPZ comparison remain open.
5. **Coverage:** 27 repository candidates are not 27 fully audited resources.
6. **Product maturity:** the CLI and local browser explorer are prototypes; there is no hosted public API or deployed discovery service.
7. **Formalization:** the full Lean development and all of the local-optimality certificates have not yet been rebuilt and checked by the Library.

## 7. Next actions

1. Finish EXP-002 and preserve the full logs, runtime, compiler version, checker binary hash, and result.
2. If successful, independently inspect the certificate-to-scheme mapping and add a negative/corruption test where the format permits.
3. Correctly distinguish certificate reproduction from reproduction of the complete theorem in the registry and case study.
4. Complete AlphaTensor factorization provenance and license review without unsafe NPZ deserialization.
5. Design rank-46 searches that respect the depth-18 local-optimality result rather than repeatedly testing local replacements already ruled out.
6. Expand the catalogue only when records have traceable sources, scoped licenses, and explicit evidence boundaries.

## 8. Primary references

- Fawzi et al., *Discovering faster matrix multiplication algorithms with reinforcement learning*, Nature (2022), https://doi.org/10.1038/s41586-022-05172-4
- Wu and Peng, *Lower bounds of 32 and 39 for binary matrix multiplication*, https://hexagonmath.org/pdf/2612.00461v1
- Tomar, *Local optimality of rank-47 schemes for 4×4 matrix multiplication over F₂*, https://hexagonmath.org/2611.00375v2
- Tomar reproducibility archive, Zenodo v2.0, https://zenodo.org/records/23652770

---

**Bottom line:** Library of AlexandriAI has a real, reproducible exact-mathematics pilot and a growing evidence graph. The rank-47 construction is verified; the rank-39 lower-bound companion computations have been reproduced; the local-optimality archive is integrity-checked; and one deeper certificate check is running. The central mathematical question remains open: where in the interval [39,47] does the true rank lie?
