# Project Status

**Last updated:** 2026-12-15  
**Source of truth:** checked items in [Roadmap](ROADMAP.md), plus the verified repository inventory below.

This dashboard reports progress by phase. It deliberately does **not** combine phases into one overall percentage: the tasks differ substantially in size and importance.

## Roadmap progress

| Phase | Completed | Progress | Current state |
|---|---:|---|---|
| 1. Reliable foundation | 4 / 7 | `██████░░░░` 57% | Core structure, evidence model, validator and CI exist; source-by-source audit remains. |
| 2. Evidence-led catalogue | 2 / 6 | `███░░░░░░░` 33% | Initial 26-repository catalogue and three case studies exist; deeper coverage and audits remain. |
| 3. Library v0.1 discovery workflow | 6 / 7 | `█████████░` 86% | Local CLI search/inspection, relation traversal, browser prototype and tests exist; registry contract stabilization remains. |
| 4. Research knowledge graph | 0 / 4 | `░░░░░░░░░░` 0% | Not started as a dedicated phase. Existing typed entities and sourced relations are groundwork, not completion of this phase. |
| 5. Reproducibility and analysis | 1 / 4 | `███░░░░░░░` 25% | First exact reproduction now passes CI; independent review and cross-field analysis remain. |
| 6. Open research infrastructure | 0 / 4 | `░░░░░░░░░░` 0% | Not started. |

Percentages are simple completed-checklist-item counts within each phase, rounded to the nearest whole percent. They are planning indicators, not measures of scientific quality or project value. Phase 4–6 counts reflect the currently defined roadmap work items; add or split tasks only by updating the roadmap and this dashboard together.

## Current inventory

| Resource | Current count |
|---|---:|
| Repository records | 26 |
| Scientific discovery records | 3 |
| Typed entities | 36 |
| Sourced relations | 15 |
| Automated tests | 20 |

Counts describe the current checked-in inventory, not the number of fully audited or independently verified records. Repository entries remain candidates unless their record status says otherwise.

## Active work

The first end-to-end pilot, [EXP-001: AlphaTensor F₂ rank-47 reproduction](experiments/EXP-001-alphatensor-rank47-reproduction.md), now passes two distinct exact Python verification methods in GitHub Actions: coefficient expansion and basis-input evaluation. Both check all 4,096 output bits. The ProofXiv source and a separately maintained Matrix Multiplication Catalog export agree element-by-element for U/V/W. The external Matrix Multiplication Catalog Java verifier now passes; reproduction of the separate lower-bound paper's companion scripts and final provenance review remain.


1. **AlphaTensor artifact verification — blocked on safe artifact retrieval:** the official repository publishes `factorizations_f2.npz`; its README documents loading the NPZ through NumPy object deserialization. The Library will not enable pickle loading on an untrusted artifact. Upstream issue #21 includes a legacy `/user-attachments/files/` ZIP link containing a JSON export, but the available GitHub attachment downloader does not accept that legacy URL form. The issue's 2026-12-14 comment additionally reports a 166-XOR circuit after invertible basis changes and says an independent coefficient check passed; this remains a contributor-reported result, not a Library verification. The independent `solven-eu/matmulcatalog` project is now indexed in the Library as a candidate research resource. Its README documents an AlphaTensor F₂ rank-47 JSON scheme (`alphatensor_F2-4x4x4_m47_a340.json`) in the separate `matmulcatalog_schemes` data repository and describes exact verification tooling. The data repository README establishes the expected path as `schemes/known/section4/alphatensor_F2-4x4x4_m47_a340.json`; the main repository mounts that data repository at `src/main/resources/catalog/`. The exact submodule commit and file bytes have not yet been retrieved through the connected GitHub file API, so this remains a documented retrieval lead, not an acquired artifact. Next: retrieve that JSON from the pinned data-repository revision, record its source commit and SHA-256, inspect its field/shape conventions, adapt only the input mapping if needed, and run our own checker against all 4,096 tensor coefficients.
2. **Repository audit:** inspect candidate records against canonical upstream sources, especially license scope, artifact availability, and source versions.
3. **v0.1 completion:** stabilize the registry contract and improve browser-side record inspection.

## Definition of done

A roadmap item is marked complete only when its stated deliverable exists in the repository and its relevant checks pass. A tool existing does not mean every external artifact has been verified with it. A paper being peer-reviewed does not mean the Library independently reproduced its result.

## Updating this dashboard

When a roadmap checkbox changes:
1. Update the corresponding phase count and bar here.
2. Update the inventory only from checked-in registry data or completed test runs.
3. Keep unfinished, blocked, and externally unverified work visibly unfinished.
4. Do not calculate a single overall percentage unless a future roadmap defines explicit task weights.
