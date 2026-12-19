# Open-source adoption review — 19 December 2026

## Scope

This review extends the 17 December ecosystem scan using current GitHub trending snapshots and direct inspection of upstream repository license files. It is an adoption shortlist, not a security audit or an endorsement of scientific claims.

## Selected resources and license checks

| Resource | License checked at upstream | Library use | Disposition |
|---|---|---|---|
| [Z3](https://github.com/Z3Prover/z3) | MIT — [LICENSE.txt](https://github.com/Z3Prover/z3/blob/master/LICENSE.txt) | Constraint checks and counterexample search for AXIOM; catalogue as verification infrastructure | Candidate record added; use behind a narrow adapter. |
| [Lean 4](https://github.com/leanprover/lean4) | Apache-2.0 — [LICENSE](https://github.com/leanprover/lean4/blob/master/LICENSE) | Kernel-checked formal proofs and mathematical formalization | Candidate record added; pin toolchain and imports. |
| [Anthropic formal-math](https://github.com/anthropics/formal-math) | Apache-2.0 — [LICENSE](https://github.com/anthropics/formal-math/blob/main/LICENSE) | Reference formalizations and integration test examples | Candidate record added; inspect each subproject before reuse. |
| [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) | MIT — [LICENSE](https://github.com/UKGovernmentBEIS/inspect_ai/blob/main/LICENSE) | Reproducible evaluation of AI-assisted metadata extraction and citation grounding | Candidate record added; datasets and model inference have separate terms/costs. |
| [RO-Crate](https://github.com/researchobject/ro-crate) | Apache-2.0 — [LICENSE](https://github.com/researchobject/ro-crate/blob/main/LICENSE) | Portable experiment and evidence provenance exports | Candidate record added; prototype export only. |
| [OpenAlex Guts](https://github.com/ourresearch/openalex-guts) | MIT — [LICENSE](https://github.com/ourresearch/openalex-guts/blob/main/LICENSE) | Understand or optionally reproduce metadata-ingestion pipeline | Candidate record added; OpenAlex data/API terms are separate. |
| [Rattle / AnTT](https://github.com/anthropics/rattle) | Apache-2.0 at repository root — [LICENSE](https://github.com/anthropics/rattle/blob/main/LICENSE); separate third-party notices | Research preview for verified systems programming and dependent-type proof checking | Candidate record added; research-only, not maintained, not accepting contributions, and explicitly not security audited. Do not use for production or untrusted code. The Library's separate EXP-020-A/B/C pilot already passed within a narrowly declared mathematical scope; that result does not promote the repository record or justify production use. |

All seven entries were added as **candidate** records to the repository and entity registries. A confirmed code license does not mean the tool has passed a technical review, that its dependencies are all permissively licensed, or that its datasets/models carry the same license.

## Trending projects reviewed

GitHub trending snapshots for 19 December show strong activity around coding-agent orchestration, agent memory, developer workflows, and security scanning. The most relevant candidates were:

- [Superpowers](https://github.com/obra/superpowers), MIT: useful as an optional development workflow, not a Library runtime dependency.
- [Orca](https://github.com/stablyai/orca), MIT: useful orchestration ideas, but practical use relies on external model subscriptions; do not make it part of the zero-cost core.
- [Hindsight](https://github.com/hindsightai/hindsight), MIT: interesting agent-memory research, but not required for the Library's canonical registry and creates additional privacy/retention decisions.
- [Trivy](https://github.com/aquasecurity/trivy), Apache-2.0: useful security/SBOM tooling for project CI, but not a scientific knowledge resource; track it in engineering infrastructure rather than the Library's scientific repository catalogue.

Trending evidence: [weekly GitHub trend report](https://git-homed.org/digest/github-trending-week-51-2026), [19 December daily archive](https://ageshio.dev/archive/2026-12-19/), and [19 December trending report](https://luongnv.com/news/trending/reports/2026-12-19.html). Popularity is a discovery signal only, never evidence of correctness or quality.

## Adoption map

- **AXIOM:** Z3 first for SMT/constraints; Lean 4 first for stable kernel-checked proof integration; Trivy for security scanning when CI exists. Study Rattle/AnTT only as a pinned experimental comparison, not as the production trust anchor. Keep Superpowers external and optional. No third-party source code is copied by this review.
- **Library:** keep Crossref/OpenAlex as replaceable metadata sources; use Inspect AI only for a fixed, human-reviewed evaluation set; prototype RO-Crate for one completed experiment; retain JSON registries as canonical.
- **NOEMA:** no language or protocol change is justified by these repositories. OpenUI-style compact serialization can be a comparative experiment, not a dependency or design replacement.

## Explicit non-adoptions and open checks

- No Rattle/AnTT production integration: the upstream README labels it an unmaintained research preview, not security audited, and unsuitable for production or untrusted code. The documented trusted base includes kernels, serializer, elaborator, caches, native extensions and toolchain; use only for isolated research after a separate threat-model review.
- No Hindsight integration until a concrete, consented memory use case and retention model exist.
- No Orca dependency while zero-cost model execution cannot be guaranteed.
- No GROBID or pySHACL code integration in this pass because the direct license-file retrieval was inconclusive; revisit after confirming the exact upstream license and dependency scope.
- No paid API, cloud service, or hosted model is added as a required dependency.
- The Library project-wide license remains undecided. These metadata entries do not select or imply a license for the Library itself.

## What changed in this review

- Added seven source-backed candidate records to `registry/repositories.json` and matching typed repository entities to `registry/entities.json`.
- No external code, dataset, model weights, or private material was copied into the Library.
- No registry record is promoted to `reviewed`; candidate status is intentionally retained until technical evaluation and source-specific provenance checks are complete.

**Review date:** 2026-12-19.
