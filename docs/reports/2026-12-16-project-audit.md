# Repository Audit — Library of AlexandriAI

**Audit date:** 2026-12-16  
**Repository:** [e-gnatakis/LibraryOfAlexandriAI](https://github.com/e-gnatakis/LibraryOfAlexandriAI)  
**Default branch:** `main`  
**Audit type:** repository structure, registry integrity, software/CI, scientific evidence boundaries, licensing, documentation, and interface review  
**Scope limitation:** this is a source-level and CI-artifact audit of the checked-in project. It is not a full external source-by-source re-review, security penetration test, formal certification, or independent scientific peer review.

## 1. Executive summary

The Library has progressed from a small research catalogue into an evidence-led, reproducible scientific knowledge prototype. The repository contains structured registries, a controlled evidence model, case studies, command-line search, a static browser explorer, exact finite-field verification, and reproducible gravitational-wave data-analysis workflows.

The strongest parts are its explicit separation of evidence dimensions, preservation of provenance, pinned artifacts, deterministic tests, and willingness to document negative or inconclusive diagnostics. The main weaknesses are governance and product maturity rather than a lack of activity: there is no project-wide license, the registry JSON Schema is not directly enforced by CI, repository-level source/license audits are incomplete, and the browser explorer has only syntax-level automated UI checks.

The audit also found and corrected a browser rendering defect: graph entities of type `repository` were being rendered as full repository catalogue records despite having a different data shape. The UI now distinguishes record origin from entity type and renders graph entities through the entity view.

**Overall assessment:** promising and technically substantive early-stage research infrastructure; not yet a stable public research platform or a comprehensive scientific index.

## 2. Repository snapshot

| Indicator | Audited value |
|---|---:|
| Public repository | Yes |
| Default branch | `main` |
| Tree entries | 79 (not truncated) |
| Repository records | 27 |
| Scientific claim records | 5 |
| Typed entities | 43 |
| Sourced relations | 21 |
| Evidence entries across claims | 20 |
| Test methods across six suites | 72 |
| GitHub Actions workflows | 13 |
| Open issues | 0 |
| Open pull requests | 0 |
| Stars / forks | 0 / 0 |
| Project-wide license | Not selected |
| GitHub description / topics | Empty / none |

The repository is a single-owner, very early-stage project. The absence of stars, forks, issues, or external contributors is not a quality judgement, but it means external adoption and independent review have not yet been demonstrated.

## 3. Registry and data audit

### 3.1 Inventory and classification

The current registry contains:

- 27 repository candidates;
- 5 scientific claim records;
- 43 typed graph entities: 27 repositories, 6 papers, 5 claims, 4 artifacts, and 1 dataset;
- 21 sourced relations;
- 20 evidence entries attached to the five claim records.

All 27 repository records currently have `record_status: candidate`. All five discovery records also have `record_status: candidate`. This is a conservative workflow state, not a judgement that the scientific work is false or unsupported. The project should define explicit review/approval criteria before transitioning records to `reviewed`.

All 27 repository records have `last_checked: 2026-12-15`. The current audit is dated 2026-12-16, but this audit did not independently revisit all 27 canonical sources; therefore the source dates have deliberately not been advanced.

### 3.2 License coverage

| Repository-record license status | Count |
|---|---:|
| Confirmed | 13 |
| Mixed | 8 |
| Confirmed with restrictions | 1 |
| Unknown | 5 |
| **Total** | **27** |

These statuses describe the recorded repository/license assessment and do not imply that every dataset, model weight, documentation file, or third-party artifact has the same terms.

**High-priority governance gap:** the Library itself still has no project-wide license. This makes reuse and contribution expectations ambiguous. A deliberate multi-scope policy may be more appropriate than one blanket license (for example, separate treatment of code, documentation, and original registry data), but the project owner must choose and approve it. Do not copy third-party materials merely because their repository is public.

### 3.3 Registry integrity

The current standard-library validator successfully checks:
- repository and entity ID formats and duplicate IDs within their respective collections;
- required repository fields and HTTP(S)-prefixed source URLs;
- ISO dates and controlled status values;
- repository license component metadata;
- relation endpoint existence and self-relations;
- evidence IDs, evidence URLs, source dates, and status history.

The validator is useful and lightweight, but it does not yet execute `registry/schema.json` as a JSON Schema validation step. It also does not fully enforce cross-collection identifier uniqueness, relation-ID format, URL parsing/host validity, canonical-source reachability, or source freshness. These are improvement opportunities, not evidence that current records are invalid.

## 4. Software and CI audit

### 4.1 Implemented software

- Read-only Python CLI for local text/identifier search, full-record inspection, and sourced relation traversal.
- Static browser Research Explorer that loads the versioned JSON registries directly.
- Standard-library registry validator.
- Exact arithmetic finite-field factorization verifiers.
- Reproducible GW150914 timing, Q-transform, background, segment-local PSD, and time-slide scripts.
- GitHub Actions for registry validation, numerical reproductions, artifact pinning, and metadata surveys.

The core catalogue and browser prototype do not require a paid database, hosted search service, or API key. The browser explorer is a local/static prototype, not a deployed public search service or API.

### 4.2 Automated tests and what CI actually runs

There are **72 test methods** across six test modules:

| Test suite | Methods |
|---|---:|
| GW150914 timing and signal diagnostics | 19 |
| GW150914 long-baseline background | 12 |
| GW150914 time-slides | 13 |
| Registry search | 9 |
| GWOSC candidate selection | 8 |
| Tensor factorization | 11 |
| **Total** | **72** |

The general registry-validation workflow intentionally runs without the heavier numerical Python dependencies. Its latest audited run completed successfully and reported **41 executed tests plus two module-level skips**: the 19 timing tests and 12 background tests are skipped in that lightweight job because NumPy is not installed there. Those numerical suites are exercised in the dedicated scientific workflows that install the required dependencies. Therefore, the accurate statement is not “all 72 tests run in every CI job”; test execution is split across the lightweight validation workflow and specialized reproduction workflows.

The general workflow also runs registry validation and `node --check web/app.js`. This is a syntax check, not a browser integration, accessibility, or end-to-end UI test. No test coverage percentage is currently measured.

### 4.3 Interface defect found and repaired

The browser explorer combines full repository records, graph entities, and scientific discoveries in one search result list. Before this audit, a graph entity with `type: repository` was incorrectly passed to the full repository renderer. Graph entities have a different schema and therefore could display misleading empty license/source fields.

The fix adds an explicit source-kind discriminator:
- full repository catalogue record → repository renderer;
- scientific discovery → discovery renderer;
- graph entity → entity renderer.

The result labels now distinguish a repository entity from a full repository record. The interface also gained a six-domain visual gallery, a compact brand mark and favicon, keyboard-focus styling, and reduced-motion handling. Browser end-to-end behaviour remains to be tested separately.

## 5. Scientific evidence audit

### 5.1 Finite-field matrix multiplication

The Library records an exact rank-47 bilinear decomposition for 4×4 matrix multiplication over (mathbb{F}_2), checked by two in-house exact implementations and the Matrix Multiplication Catalog's independent Java symbolic verifier. A one-bit-corrupted copy was rejected by the external verifier.

A separate preprint lower bound gives the interval:

[
39 le R_{mathbb{F}_2}(langle4,4,4angle) le 47.
]

Rank 47 is an upper bound, not a proof of optimality. The depth-18 local-optimality work is also bounded: the Library reproduced one AlphaTensor certificate, not the full theorem, all five schemes, or the complete Lean formalization. Provenance/licensing of the extracted factorization and byte-level comparison with the original DeepMind NPZ remain open.

### 5.2 GW150914 analysis

The GW150914 work has progressed through EXP-003 to EXP-009. The scope includes:
- a bounded H1/L1 timing reproduction with a stable +7.324 ms lag in the tested configurations;
- Q-transform event-versus-control diagnostics;
- long-baseline and full-O1 metadata surveys;
- segment-local PSD estimation;
- within-record time-slide comparisons across five matched O1 intervals.

EXP-009 used five 4096-second H1/L1 intervals and produced 618 common valid control windows. Its time-slide analysis generated 9,310 exact-GPS, same-file pairs across 16 nonzero shifts. The event's within-record detector ranks were 1.0000; the maximum constructed joint time-slide statistic was 0.98047.

These are exploratory empirical ranks, not calibrated p-values, false-alarm probabilities, false-alarm rates, or detection significance. Windows are reused up to 16 times, controls per record are limited, noise conditions vary between records, and continuous-wave hardware injection conditions remain present in selected L1/H1 records. No matched-filter significance reproduction or independent gravitational-wave detection is claimed.

## 6. Documentation and visual identity audit

### Strengths
- Methodology explicitly separates publication status, record status, artifact availability, formal verification, independent review, and reproduction.
- MVP defines a read-only discovery boundary and useful acceptance criteria.
- Roadmap and project status are maintained independently of scientific claims.
- EXP-001 through EXP-009 have experiment-level records; the 16 December progress report consolidates current research progress.

### Issues addressed in this audit
- README now links to the 16 December report and the repository audit.
- Added a coherent AlexandriAI visual identity: a blue/gold scholarly banner and six minimal scientific-domain SVG illustrations.
- Added the domain gallery to the browser explorer.
- Fixed the repository-entity rendering defect.
- Added visible keyboard-focus states and reduced-motion handling.

### Remaining presentation work
- Add a dedicated logo/mark and consistent favicon/social preview.
- Add browser screenshots to the README after verifying the rendered interface at desktop and mobile widths.
- Add a concise “How to cite / how to contribute / current limitations” entry point.
- Consider a small public demo dataset or static preview only after the current data contract is stable.

## 7. Findings and priorities

| ID | Priority | Finding | Status |
|---|---|---|---|
| AUD-01 | High | No project-wide license or contribution reuse policy | Open — owner decision required |
| AUD-02 | High | JSON Schema is not directly enforced in CI | Open |
| AUD-03 | High | Source-by-source repository and license audit incomplete | Open |
| AUD-04 | Medium | Browser graph-entity renderer used the wrong record view | Fixed in this audit |
| AUD-05 | Medium | README linked to an outdated progress report | Fixed in this audit |
| AUD-06 | Medium | Browser UI has syntax checks but no end-to-end/accessibility suite | Open |
| AUD-07 | Medium | All repository source checks share the same 2026-12-15 date | Open — re-check sources individually |
| AUD-08 | Medium | All repository and discovery records remain in candidate workflow state | Open — define review criteria |
| AUD-09 | Low | GitHub repository description and topics are empty | Open |
| AUD-10 | Low | Automated test coverage percentage is not measured | Open |

## 8. Recommended next actions

1. Decide and document the project-wide license model, keeping third-party resource licenses separate.
2. Add JSON Schema validation to CI and strengthen URL/ID validation without introducing a paid dependency.
3. Audit the 27 repository candidates against canonical sources, prioritizing the 5 unknown and 8 mixed license records.
4. Define a record-review checklist and promote records only after explicit evidence review.
5. Add browser functional and accessibility tests; verify the new domain gallery on desktop and mobile.
6. Continue scientific work only where it improves evidence quality; for GW150914, prioritize a defensible treatment of temporal dependence, injection conditions, and background calibration over merely increasing the number of segments.

## 9. Verification references

- [Latest repository validation run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49709675045)
- [EXP-009 full-data workflow](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704787520)
- [EXP-009 time-slide workflow](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49707768193)
- [Project methodology](../METHODOLOGY.md)
- [Project status](../PROJECT_STATUS.md)
- [Research progress report — 16 December 2026](2026-12-16-research-progress-report.md)

---

**Audit conclusion:** the Library has a credible evidence-first foundation and several real, reproducible technical results. The next maturity step is governance, stronger schema enforcement, systematic source review, and a tested public-facing interface — not a larger volume of unreviewed records.
