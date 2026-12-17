# Project progress and technical/scientific audit — 17 December 2026

**Repository:** `e-gnatakis/LibraryOfAlexandriAI`  
**Audited revision:** `642be1c4124b7f6adfd3f6758ac00f5928776c76`  
**Default branch:** `main`  
**Scope:** repository structure, registries, validation code, tests/CI, research workflows, reproducibility claims, metadata enrichment, and roadmap consistency.

## Executive summary

The Library has moved beyond a link catalogue. It now contains a typed research graph, evidence-oriented claim records, local discovery interfaces, metadata suggestion tooling, exact mathematical verification workflows, and a substantial gravitational-wave reproducibility programme.

The repository is technically healthy at the latest general CI revision: workflow run [#50135801856](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50135801856) passed. Its test log reports **92 tests run, 9 skipped, 0 failures**; registry validation, README/SVG validation, duplicate detection, and JavaScript syntax checks also passed.

However, a green general CI run is not equivalent to a full system audit or scientific validation. The most important gaps are:
1. the JSON Schema is not enforced by CI;
2. evidence records do not yet point to exact passages, page/line/figure/table/data locators;
3. the project has no declared repository-wide license;
4. source-by-source license and freshness review remains incomplete;
5. the browser explorer has no automated end-to-end/accessibility suite;
6. EXP-019's full independent Q-transform comparison completed its calculations but failed the final exact scalar comparison by a floating-point difference of approximately (2.8\times10^{-16}); WP-D remains open;
7. the live Crossref/OpenAlex/arXiv enrichment workflow exists but has not yet been triggered.

The Library should remain classified as an **early-stage, evidence-first research infrastructure prototype**, not a production scientific authority or hosted service.

## 1. Repository snapshot and inventory

At the audited revision:
- 174 paths in the recursive repository tree.
- 30 GitHub Actions workflow files.
- 27 repository records.
- 43 typed entities.
- 21 sourced relations.
- 5 scientific discovery/claim records.
- 20 evidence records across those five claims.
- 19 test modules.
- Latest general CI: 92 tests run, 9 skipped, all executed tests passed.
- Repository metadata reports no declared license; no project-wide license file is present in the tree.

Repository catalogue license statuses:
- 13 confirmed;
- 8 mixed;
- 5 unknown;
- 1 confirmed with restrictions.

These are catalogue metadata statuses, not a legal opinion. The project still needs a source-by-source review of repository, dataset, model, and dependency terms.

## 2. Roadmap checkpoint dashboard

The existing phase bars are retained as planning indicators. They count roadmap checklist items and must not be interpreted as scientific quality scores.

| Phase | Published progress | Current interpretation |
|---|---:|---|
| 1. Reliable foundation | 4/7 — 57% | Core structure, evidence model, custom validator, and CI exist. License, source audit, schema enforcement, and immutable source snapshots remain. |
| 2. Evidence-led catalogue | 3/6 — 50% | 27 repositories and five claim records exist, with selected interdisciplinary case studies. Breadth, negative results, corrections, and disputes need expansion. |
| 3. Discovery workflow v0.1 | 6/7 — 86% | CLI, local search, record inspection, relation traversal, and static browser explorer exist. Contract stabilization and browser E2E/accessibility remain. |
| 4. Research knowledge graph | 3/6 — 50% | Graph explorer, type-aware duplicate detection, and initial typed scholarly identifiers exist. Coverage and provenance versioning remain. |
| 5. Reproducibility and analysis | 6/7 — 86% | Exact tensor verification and extensive GW150914 experiments exist. EXP-019 independent reproduction, WP-D, formal-proof integration, and external review remain. |
| 6. Open research infrastructure | 0/4 — 0% | Stable export/API, contributor infrastructure, and optional AI-assisted triage are future work. |

Do not publish a single aggregate project percentage. Phase completion is not commensurable with scientific maturity.

## 3. Technical and coding audit

### 3.1 Passed checks

Latest general CI run [#50135801856](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50135801856):
- registry validation: passed;
- README image-reference and SVG asset validation: passed;
- exact typed-identity duplicate scan: passed;
- Python unittest discovery: 92 run, 9 skipped, 0 failures;
- `node --check web/app.js`: passed;
- `node --check web/graph.js`: passed.

The current tree includes focused tests for duplicate detection, metadata enrichment, metadata review rendering, search, tensor factorization, and multiple GW150914 analysis stages. Specialized scientific workflows install their numerical dependencies separately from the lightweight general CI.

### 3.2 Findings requiring work

**High — JSON Schema not enforced.**  
`registry/schema.json` declares JSON Schema Draft 2020-12 structures, but `.github/workflows/validate.yml` does not invoke a JSON Schema validator. The active `scripts/validate_registry.py` performs custom standard-library checks. This means the checked-in schema can drift from actual accepted data without CI detecting it.

**High — evidence lacks exact locators.**  
The five current discovery records contain 20 evidence records, but none contains a pinpoint locator such as page, section, paragraph, quote span, figure/table, dataset coordinate, or code line. A URL plus a prose summary of what it supports is useful provenance, but it is not yet claim-to-evidence traceability.

**High — no project-wide license.**  
GitHub reports `license: null`; no top-level LICENSE file exists. Do not select a license without the owner's decision. Until then, the reuse terms for the Library's own code and content remain unclear.

**Medium — custom validator coverage is narrower than the schema suggests.**  
The current validator checks basic IDs, URLs, dates, status enums, evidence IDs, and relation endpoints. It does not enforce the JSON Schema, exact evidence locators, predicate subject/object type constraints, a complete cross-collection identity contract, or source-version snapshots. Its URL check is a lightweight HTTP(S)-prefix check rather than full URI validation.

**Medium — browser verification is incomplete.**  
The static explorer and graph JavaScript pass syntax checks. This does not test browser rendering, navigation, keyboard interaction, screen-reader semantics, responsive behavior, or actual loading of registry files. Browser E2E and accessibility testing remain open.

**Medium — metadata enrichment has not had a live end-to-end run.**  
The read-only Crossref/OpenAlex/arXiv adapters, fixture tests, review renderer, and manual `workflow_dispatch` workflow are present. The workflow is not part of ordinary CI and has not yet been triggered. Therefore live provider retrieval and artifact generation are not yet certified end-to-end.

**Medium — CI environment drift.**  
The general validation workflow uses Python `3.x` rather than a fixed minor version; the latest run used Python 3.15.2. Numerical research workflows have used a separately pinned environment. Keep the lightweight compatibility job, but add an explicit reproducibility environment for supported Python versions and record exact dependency versions in research artifacts.

**Low — project status documentation is stale in places.**  
The dashboard still reports 90 test methods and older workflow/audit counts; the current general CI reports 92 tests run (9 skipped), and the current repository tree contains 30 workflow files. EXP-019 documents also disagree about whether WP-C has started: the latest full-sample run exists and failed its final comparison. Refresh the dashboard and experiment status after the next audit correction.

## 4. Scientific evidence and reproducibility audit

### 4.1 Exact matrix multiplication over F₂

**Strongest completed computational result.**
- A rank-47 factorization for 4×4 matrix multiplication over F₂ is checked by two in-house exact verifiers.
- The coefficient verifier checks all 4,096 tensor coefficients; the matrix-unit verifier checks all 256 basis input pairs and all output bits.
- Both reject deliberately corrupted factors.
- The independent Matrix Multiplication Catalog Java SymbolicVerifier accepted the valid scheme and rejected a corrupted copy.
- A separate preprint supplies a lower bound of 39, giving (39 \le R_{\mathbb F_2}(\langle4,4,4\rangle) \le 47).

**Boundary:** rank 47 is an upper bound, not a proof of optimality. The rank-39 result is a preprint theorem, not an independently derived proof by the Library. The authors' companion finite checks were reproduced from pinned code; that is not the same as independently proving their theorem.

### 4.2 Rank-47 local-optimality certificate

One depth-18 certificate was reproduced: 175,777,921 nodes, 175,252,609 rank computations, 288,336 terms peeled, one valid block, zero invalid blocks.

**Boundary:** this is one certificate, not a reproduction of the complete theorem, all five schemes, or a global rank-47 lower bound.

### 4.3 GW150914 programme

The Library has developed a multi-stage analysis of public GWOSC O1 H1/L1 strain, with source hashes, frozen selections, data-quality masks, injection caveats, and increasingly demanding background controls.

EXP-018's finite-frame calibration:
- 100 frozen records;
- 92 paired controls per record;
- 9,200 paired windows and 18,400 detector Q maps;
- 0/100 record maxima at or above the fixed benchmark 0.8607;
- exact equal-tail 95% finite-frame interval: 0–25 of 746 records (0–3.351%);
- one-sided exact 95% upper bound: 20/746 (2.681%).

This describes the prevalence of a fixed record-level statistic in the stated finite frame. It is **not** an event p-value, false-alarm rate, astrophysical detection significance, or proof of astrophysical origin.

### 4.4 EXP-019 independent reproduction — active blocker

Work packages:
- WP-A provenance closure: passed.
- WP-B exact replay of the frozen EXP-018 implementation: passed.
- WP-C independent Q-transform: synthetic fixtures passed; the predeclared raw-data subset passed exactly; the full 100-record run processed all 9,200 paired windows and 18,400 Q maps, but the final comparator failed on the first reported 20–300 Hz scalar mismatch:
  `-0.2631952711482144 != -0.26319527114821467`
  (absolute difference approximately (2.8\times10^{-16})).
- WP-D independent sample-level data-quality and injection-mask audit: not yet completed.

The full-sample WP-C failure must not be hidden by rounding or by relaxing tolerances after seeing the result. Inspect the preserved artifact, locate the numerical source (operation order, accumulation, dtype, or platform), establish a defensible comparison policy, freeze it, then rerun. Until then, independent full-sample reproduction is **not certified**.

## 5. Metadata and knowledge-graph work

Implemented:
- read-only Crossref and OpenAlex DOI metadata suggestions;
- arXiv Atom adapter with batched identifiers and version normalization;
- source response digests and unreviewed-suggestion status;
- human-readable review renderer with field differences, provider disagreement flags, and retrieval errors;
- manually triggered live workflow that uploads JSON and Markdown review artifacts.

The canonical registry is not silently rewritten. This is the correct design. The next step is a live run and human review, not automatic metadata acceptance.

The graph contains 43 entities and 21 sourced relations. Duplicate detection is conservative and read-only; the current scan reports zero exact same-type collision groups and 27 expected cross-collection repository mirrors.

## 6. Future plan — prioritized execution

### P0 — Close audit blockers before adding breadth
1. Add JSON Schema validation to CI using a pinned, free validator, or extend the standard-library validator so schema and implementation cannot silently diverge.
2. Add cross-registry invariants: global ID policy, relation predicate domain/range, discovery-to-claim entity consistency, and external identifier uniqueness.
3. Add a claim-to-evidence locator model with exact source fragments and immutable source/version references.
4. Decide the Library's own license and contribution/reuse policy; do not infer or choose it automatically.
5. Refresh `docs/PROJECT_STATUS.md` and EXP-019 status after correcting the WP-C description.

**Exit gate:** malformed schemas, dangling IDs, unsupported relation types, and unlocated evidence are caught by deterministic offline CI.

### P1 — Complete scientific reproducibility
1. Diagnose the EXP-019 WP-C one-ULP mismatch from the retained full-run artifact.
2. Freeze and document the numerical comparison policy before rerunning the full sample.
3. Complete WP-D independent mask and injection-flag audit.
4. Produce a final WP-A/B/C/D matrix with all failures and caveats retained.
5. Obtain targeted external review of the mathematical verifier and the GW analysis methodology where it can materially challenge assumptions.

**Exit gate:** independent full-sample computational reproduction and mask audit pass, or the disagreement is documented and the claim is explicitly downgraded.

### P2 — Improve research provenance
1. Add exact claim-to-evidence locators.
2. Add source revision, retrieval timestamp, content digest, and correction/retraction history.
3. Record negative results, disputed claims, failed reproductions, and superseded interpretations.
4. Add a small, curated set of high-quality records across underrepresented disciplines only after source review.

**Exit gate:** every high-priority claim can be followed from claim → exact evidence → source version → artifact/method → assessment.

### P3 — Stabilize the discovery product
1. Stabilize the registry contract and search behavior.
2. Add browser E2E and accessibility tests.
3. Test the graph on malformed and larger registries.
4. Keep the explorer static/local until a hosted service is justified.

**Exit gate:** the main user journey works in a browser and is keyboard-accessible, with no paid infrastructure dependency.

### P4 — Open research infrastructure
1. Prototype a RO-Crate/Workflow Run RO-Crate export for one completed experiment.
2. Add read-only export/API only after the data contract stabilizes.
3. Establish contributor review and dispute/correction workflows.
4. Evaluate optional AI-assisted triage against a small human-curated benchmark; no model may self-certify claims.

**Exit gate:** another researcher can inspect, export, and reproduce a selected record without privileged access or a paid provider.

## 7. Recommended immediate order

The next work session should continue with **P1.1: isolate the EXP-019 scalar correlation discrepancy** and **P1.2: execute the WP-D sample-level mask audit**. P0.1–P0.3 infrastructure gates are now implemented; do not expand the catalogue or build a hosted platform before the scientific reproduction gates are closed.

## 8. Audit conclusion

The project has real substance: exact mathematical verification, carefully scoped physics experiments, provenance-aware metadata tooling, and a usable local knowledge graph. Its strongest quality is that it already records limitations instead of overstating results.

The main weakness is now structural: evidence and validation are not yet strict enough to make every claim independently traceable from the interface down to an exact source fragment and reproducible artifact. Fixing that is the highest-leverage next step.

**Overall classification:** promising early-stage research infrastructure; core CI green; selected mathematical checks independently cross-verified; GW150914 descriptive calibration reproduced but independent signal-processing reproduction remains open; not yet production-ready or a scientific certification authority.


## Audit follow-up — 17 December 2026

The P0.1 schema-enforcement checkpoint was implemented after this audit snapshot.

- Added pinned `jsonschema==4.26.0` in `requirements-ci.txt`.
- Updated `scripts/validate_registry.py` to validate all four canonical registry documents against Draft 2020-12 using a format checker, before applying the existing semantic/cross-reference checks.
- Added six focused tests in `tests/test_registry_schema.py`: all canonical registries validate, the schema itself is valid, and malformed required fields, entity types, dates, and unexpected relation properties are rejected.
- Updated `.github/workflows/validate.yml` to install the pinned dependency and enforce schema validation on every pull request and push.
- The first CI attempt exposed a real defect in the schema: root-level `additionalProperties: false` conflicted with the top-level `oneOf` registry variants. This was corrected by moving strict additional-property enforcement to the four concrete registry definitions, where it belongs.
- Final CI run [#50138289448](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50138289448) passed. It reports 98 tests run, 9 skipped, 0 failures; schema validation, semantic registry checks, README/SVG validation, duplicate detection, and both JavaScript syntax checks passed.

**P0.1 status: complete.** This does not close the separate evidence-locator, relation-domain/range, license, browser E2E/accessibility, or EXP-019 findings.


### P0.2 — Cross-registry identity and relation contract

Implemented and passed in general CI [#50138939115](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50138939115).

- The schema now constrains relation predicates to an explicit vocabulary.
- The semantic validator enforces allowed subject/object entity-type pairs for all 14 current predicates.
- Repository records and repository-type entities must have a one-to-one canonical-URL mirror.
- Claim entities now carry explicit `discovery_id` foreign keys. The validator enforces a one-to-one mapping between claim entities and discovery records.
- Added six invariant tests, including negative cases for missing mirrors, missing claim foreign keys, invalid relation endpoint types, and unknown predicates.
- The first strict pass surfaced two claim/discovery identifier differences. Rather than silently normalizing IDs or assuming a naming convention, the records now state the relationship explicitly.

Final general CI: 104 tests run, 9 skipped, 0 failures. JSON Schema, semantic registry validation, duplicate detection, and both JavaScript syntax checks passed.

**P0.2 status: complete.**


### P0.3 — Evidence locator model

Implemented a first locator contract, documented in [EVIDENCE_LOCATORS.md](../EVIDENCE_LOCATORS.md), using W3C Web Annotation selector patterns:
- `TextQuoteSelector` with `exact` and optional `prefix`/`suffix`;
- `TextPositionSelector` with non-negative, non-empty start/end range;
- `FragmentSelector` with a fragment value;
- `XPathSelector` with a structural path.

The JSON Schema validates selector shapes; semantic validation checks that text-position end is greater than start. A discovery cannot be promoted to `reviewed` without at least one exact evidence locator. Existing candidate records are intentionally left unlocated until the primary sources are inspected; no page references or quotations were fabricated.

W3C references: [Web Annotation Data Model](https://www.w3.org/TR/annotation-model/) and [Web Annotation Vocabulary](https://www.w3.org/TR/annotation-vocab/).

CI [#50139285198](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50139285198) passed: 110 tests run, 9 skipped, 0 failures.

**P0.3 status: locator contract implemented; evidence population remains open.**


### P1.1 — EXP-019 full-sample artifact inspection

The full-sample artifacts from [run #50106118469](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50106118469) were downloaded and compared directly. The independent implementation produced exact archive-digest matches for all 18,400 H1/L1 Q maps; all 9,200 window identities, all 200 source hashes, and the frozen sample seed also match. Primary exceedance flags (0/100) and the exact finite-frame interval are unchanged.

The strict comparator failed because final scalar correlations were not bitwise identical. Across all three bands, maximum absolute differences range from 5.55e-16 to 1.44e-15. The exact numerical cause is not established; no post-hoc tolerance was introduced. The discrepancy is isolated to scalar correlation/post-processing rather than the serialized Q-map outputs. See [WP-C full-sample comparison](../experiments/EXP-019-WP-C-full-sample-comparison-2026-12-17.md) and [machine-readable report](../../data/exp019-independent/full-sample-comparison.json).

**WP-C status:** independent full-sample Q-map reproduction passed; scalar post-processing equivalence remains unresolved. Next: specify and test deterministic correlation arithmetic before deciding whether a new comparison run is required. WP-D remains open.


### P1.1 tooling — full-sample artifact comparator

Added `scripts/compare_exp019_results.py` and four focused tests. The comparator evaluates all records and windows, reports per-band scalar differences and Q-map digest equality, and does not apply a post-hoc numerical tolerance. It preserves a diagnostic status when Q maps match exactly but scalar post-processing differs. General CI [#50140210410](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50140210410) passed: 114 tests run, 9 skipped, 0 failures.

**Next scientific step:** isolate the floating-point behavior in `numpy.corrcoef`/correlation reduction and establish a deterministic comparison method on synthetic traces before changing any acceptance criterion. WP-D remains open.
