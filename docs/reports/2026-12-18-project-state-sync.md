# Project state synchronization — 18 December 2026

## Purpose

This report consolidates the latest known work on LibraryOfAlexandriAI, records relevant decisions from the project's earlier planning discussion, and distinguishes completed evidence from pending pull requests and exploratory candidates. It is not a declaration that all open PRs have been merged.

## Project direction retained

The Library is an evidence-first, interdisciplinary scientific knowledge infrastructure—not a popularity-ranked link catalogue. Its core records connect claims to primary publications, source artifacts, datasets, code, experiments, formal proofs, independent reviews, replications, corrections and disputes.

The following earlier decisions remain in force:

- Keep canonical registries inspectable and version-controlled; external services may propose metadata changes but must not silently overwrite curated records.
- Separate author claims, publication status, formal verification, empirical reproduction, independent review, artifact availability and dispute status.
- Preserve uncertainty, negative results, failures, source versions and disagreement.
- Prefer free-first, provider-independent tools; no paid API, hosted LLM, database or cloud service may be required to read or validate the core Library.
- Do not infer scientific quality from repository popularity, citations or model scores.
- The project-wide license and contribution reuse policy remain undecided.

## Current registry update

Four repositories were added as candidate records on this synchronization branch:

| Repository | Potential contribution | Current disposition |
|---|---|---|
| [Anneal](https://github.com/google/anneal) | Lean-backed verification of Rust programs; receipts separate proven properties, assumptions and unchecked behavior. | Candidate only. Its README calls it alpha quality and says it is not yet a trustworthy oracle for program correctness. The root contains separate Apache-2.0, BSD and MIT license files, so the catalogue records mixed component licensing rather than relying only on the repository metadata's Apache-2.0 label. |
| [LeanDojo-v2](https://github.com/lean-dojo/LeanDojo-v2) | Lean repository tracing, theorem/proof-state/premise extraction, retrieval and AI-assisted theorem-prover research. | Candidate only. Training and hosted inference can require substantial compute or external services. |
| [Lean Copilot](https://github.com/lean-dojo/LeanCopilot) | Lean-integrated tactic suggestion, premise selection and proof search. | Candidate only. Model weights, local compute and optional cloud inference have separate requirements. |
| [Open Ontologies](https://github.com/fabio-rovai/open-ontologies) | Ontology change planning, validation and independently checkable certificates. | Candidate only. The README distinguishes its MIT engine from a hosted commercial platform; certificate semantics and trust boundary need inspection. |

[Formal Papers & PaperLib](https://github.com/google-deepmind/formal-papers) was already present in the repository catalogue. It is a useful source of Lean 4 formalizations, but each formalization still requires inspection of theorem statements, imported axioms, dependencies and the relationship between the formal statement and the source paper. A kernel-checked proof does not by itself establish that the formalized statement faithfully captures the scientific claim.

No new candidate is adopted as a project dependency. No third-party code is vendored. The catalogue contains 31 candidate repository records after these additions.

## EXP-019 — current scientific status

### WP-C: exact full-sample reproduction PASS

The latest full-sample run is [GitHub Actions run #50261894476](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50261894476).

- 100/100 frozen O1 H1/L1 source-record pairs.
- 9,200/9,200 paired control windows.
- 18,400/18,400 detector Q-map archive digests match the frozen baseline.
- 200/200 source SHA-256 checksums match.
- Frozen sample seed and window identities match.
- 9,200/9,200 scalar correlations are bitwise equal in each of the three bands.
- 100/100 record maxima and primary exceedance flags match.
- 0/100 record maxima reach the frozen 0.8607 benchmark.
- The exact finite-frame interval remains 0–25 of 746 records (0–3.3512064343%).

**Disposition:** WP-C passes the frozen full-sample reproduction criterion with exact equality; no post-hoc tolerance was used. The earlier diagnostic run #50177150003 showed scalar differences at approximately 10^-15, while run #50261894476 exactly matched the frozen baseline. The precise cause of that earlier discrepancy remains unknown. CPU dispatch, runner image, BLAS configuration and floating-point reduction order remain possible explanations, not established causes.

The result is a finite-frame prevalence calibration for the defined sampling design. It is not an event p-value, false-alarm rate, detection significance or astrophysical confirmation.

### WP-D: independent mask audit PASS

[Run #50141584418](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50141584418) passed. It checked 100/100 records, source HDF5 checksums (200/200), read and hashed data-quality and injection masks (200/200 each), reproduced frozen selected-control sets and matched 9,200/9,200 injection-stratum classifications. The preflight did not preserve raw mask vectors, so this is not described as direct vector-to-vector comparison against preflight arrays.

## Evidence locator audit

The selector infrastructure is already defined in `registry/schema.json`: `TextQuoteSelector`, `TextPositionSelector`, `FragmentSelector` and `XPathSelector`. The validator also enforces increasing text-position ranges and requires a locator for a discovery marked `reviewed`.

The outstanding issue is population and test coverage, not the absence of a locator model:

- Baseline audit: 0/20 evidence records had a locator.
- PR #4 adds six test methods covering supported selector variants and reviewed-discovery locator semantics.
- PR #5 adds a primary-source quote locator to the AlphaTensor Nature evidence record, taking that PR branch's coverage to 1/20.
- These PR changes remain pending review and are not represented as merged into main.

## EXP-020 — isolated AnTT / Rattle pilot

The project has an isolated protocol for evaluating AnTT, the dependent type theory / proof assistant component of [Anthropic Rattle](https://github.com/anthropics/rattle), pinned to upstream revision `3237c1496bb7566637d2bacf51c67d8c984d4e56`.

- PR #6 defines staged validation: toolchain/build and basic proof; a finite-field lemma over F₂; then one bounded coefficient identity from the frozen AlphaTensor rank-47 certificate.
- PR #7 adds a free GitHub-hosted runner smoke workflow with resource logging, ordinary checking, fresh-cache rechecking and artifact preservation.
- AnTT remains outside mandatory CI/runtime, no code is vendored, and no scientific record status is changed.
- The latest known workflow state at synchronization time was still compiling. No successful build, proof check or slow-kernel recheck is claimed.

The next decision depends on actual build logs and proof results. If the smoke test succeeds, proceed to the F₂ lemma; only after that should one bounded AlphaTensor coefficient identity be attempted. Stop if the build is not reproducible on free infrastructure, the trust base is unclear, or no material confidence gain is demonstrated.

## Pull-request inventory and repository hygiene

At the time of this report, PRs #1–#7 were open and unmerged:

| PR | Topic | State |
|---:|---|---|
| [#1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/1) | EXP-019 correlation diagnostic report | Open; not merged |
| [#2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/2) | EXP-019 exact full-sample reproduction follow-up | Open; not merged |
| [#3](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/3) | Evidence locator baseline audit | Open; not merged |
| [#4](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/4) | Evidence selector validation tests | Open; not merged |
| [#5](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/5) | AlphaTensor primary-source quote locator | Open; not merged |
| [#6](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/6) | EXP-020 AnTT pilot protocol | Open; not merged |
| [#7](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/7) | EXP-020 free-runner smoke workflow | Open; not merged |

This synchronization branch intentionally does not merge or close those PRs. Review the diffs and CI results, resolve overlapping documentation changes, then merge deliberately. The project-wide license remains unselected.

## Immediate next actions

1. Inspect completion logs and artifacts for the running AnTT smoke workflow; report actual build, proof and slow-kernel outcomes separately.
2. Review PRs #2–#7 for overlap and stale EXP-019 wording; retain one authoritative final WP-C report.
3. Merge only after review; do not treat open PR CI as proof that changes are on main.
4. Continue exact evidence-locator population for primary sources, without changing candidate claim statuses solely because a locator exists.
5. Prototype only one bounded use of Formal Papers/Mathlib or Open Ontologies after the AnTT smoke outcome is known; keep the two proof-assistant ecosystems distinct.
6. Keep the 31 repository records as candidates until each has a source-level technical and license review.

## Reproducibility and limitations

This report records the repository state and workflow outcomes available on 18 December 2026. Candidate repositories and upstream licenses can change; recheck exact revisions, dependency licenses, model/data terms and API limits before adoption. No scientific claim is promoted by this synchronization. No project-wide license is selected.
