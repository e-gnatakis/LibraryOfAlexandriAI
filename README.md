# Library of AlexandriAI

![Library of AlexandriAI — Knowledge without borders](assets/brand/library-banner.svg)

[Status & progress](docs/PROJECT_STATUS.md) · [Open-source adoption review](docs/reports/2026-12-19-open-source-adoption-review.md) · [Project-state sync](docs/reports/2026-12-18-project-state-sync.md) · [Research Explorer](web/README.md) · [How to inspect a claim](#inspect-a-claim-locally) · [Methodology](docs/METHODOLOGY.md) · [Evidence model](docs/EVIDENCE_LOCATORS.md) · [Roadmap](docs/ROADMAP.md) · [Contributing](CONTRIBUTING.md)

[GW150914 output replay and discrepancies](experiments/exp019-replay/README.md) · [EXP-020 proof checks and archived evidence](experiments/exp020-lean/README.md)

<details>
<summary>Earlier reviews and gravitational-wave experiments</summary>

- [Project progress & technical/scientific audit — 17 Dec 2026](docs/reports/2026-12-17-project-progress-and-audit.md)
- [EXP-016 full O1 census — protocol](docs/experiments/EXP-016-gw150914-full-o1-control-census.md)
- [EXP-016 results — 16 Dec 2026](docs/experiments/EXP-016-results-2026-12-16.md)
- [EXP-017 O1 holdout results — 16 Dec 2026](docs/experiments/EXP-017-results-2026-12-16.md)
- [EXP-018 record-level calibration results](docs/experiments/EXP-018-results-2026-12-16.md)
- [EXP-018 protocol](docs/experiments/EXP-018-gw150914-record-level-o1-calibration.md)
- [EXP-019 full-sample WP-C comparison](docs/experiments/EXP-019-WP-C-full-sample-comparison-2026-12-17.md)
- [EXP-015 O1 cross-detector results — 16 Dec 2026](docs/experiments/EXP-015-results-2026-12-16.md)
- [Research progress report — 16 Dec 2026](docs/reports/2026-12-16-research-progress-report.md)
- [Project audit — 16 Dec 2026](docs/reports/2026-12-16-project-audit.md)
- [Research Explorer](web/README.md)
- [Product specification](docs/MVP.md)
- [First reproducibility pilot](docs/experiments/EXP-001-alphatensor-rank47-reproduction.md)
- [Rank-47 local optimality](docs/case-studies/alphatensor-rank47-local-optimality.md)
- [EXP-002 certificate reproduction](docs/experiments/EXP-002-alphatensor-local-optimality-certificate.md)
- [GW150914 timing reproduction](docs/experiments/EXP-003-gw150914-open-strain.md)
- [GW150914 case study](docs/case-studies/gw150914-open-strain-timing.md)
- [Methodology](docs/METHODOLOGY.md)
- [Metadata enrichment](docs/METADATA_ENRICHMENT.md)
- [Open-source ecosystem scan](docs/reports/2026-12-17-open-source-ecosystem-scan.md)
- [Registry schema](registry/schema.md)
- [Evidence locators](docs/EVIDENCE_LOCATORS.md)
- [Contributing](CONTRIBUTING.md)
- [Roadmap](docs/ROADMAP.md)

</details>

## Project progress

See the [live project status dashboard](docs/PROJECT_STATUS.md) for phase-by-phase progress bars, current inventory, active work, and completion criteria. Progress is reported per phase rather than as a misleading single overall percentage. The latest [external review response](docs/reports/2026-12-17-external-review-follow-up.md) maps each criticism to implemented changes and remaining verification gates.

## Mission

Library of AlexandriAI is an open, interdisciplinary index and knowledge graph for scientific research. It connects precise scientific claims to papers, repositories, datasets, code, experiments, formal proofs, independent reviews, replications, corrections, and disputes.

The aim is not to become the largest link collection. It is to make the provenance and evidential status of scientific knowledge inspectable, and to help researchers discover useful cross-disciplinary connections without mistaking similarity or an AI-generated suggestion for a scientific result.

## Scope

<table>
<tr>
<td align="center"><img src="assets/categories/mathematics.svg" width="112" alt="Geometric construction representing mathematics and logic"><br><strong>Mathematics &amp; Logic</strong></td>
<td align="center"><img src="assets/categories/physics.svg" width="112" alt="Orbital paths representing physics and astronomy"><br><strong>Physics &amp; Astronomy</strong></td>
<td align="center"><img src="assets/categories/life-sciences.svg" width="112" alt="Double helix representing life sciences"><br><strong>Life Sciences</strong></td>
</tr>
<tr>
<td align="center"><img src="assets/categories/chemistry.svg" width="112" alt="Molecular lattice representing chemistry and materials"><br><strong>Chemistry &amp; Materials</strong></td>
<td align="center"><img src="assets/categories/earth.svg" width="112" alt="Globe representing earth and climate science"><br><strong>Earth &amp; Climate</strong></td>
<td align="center"><img src="assets/categories/ai-science.svg" width="112" alt="Connected nodes representing AI for science"><br><strong>AI for Science</strong></td>
</tr>
</table>

- Mathematics, logic, and formal methods
- Physics, astronomy, and quantum science
- Chemistry, biology, medicine, and materials science
- Earth, climate, and environmental sciences
- AI for Science and computational discovery
- Scientific software, datasets, benchmarks, simulators, and laboratory infrastructure
- Replications, negative results, corrections, reviews, and disputes

## Evidence before endorsement

The Library does not certify truth and is not a popularity ranking. It distinguishes:
- what an author or team claims;
- what a publication actually states;
- which artifacts are available;
- what has been formally checked, and under which assumptions;
- what has been independently reviewed or reproduced;
- what remains disputed, unknown, or untested.

Peer review, formal verification, empirical replication, and artifact availability are different evidence dimensions. None should be collapsed into a single "verified" badge.

## Explore the knowledge graph

Open the [local Knowledge Graph](web/graph.html) to navigate typed research entities and explicitly sourced relationships. The explorer supports text/type filtering, directed relationship labels, one-hop neighbourhood focus, and inspection of relation bases, notes, source links, and record status. Its evidence-path finder discovers shortest recorded directed paths between entities and exposes the provenance of every step; it never invents missing edges. It is a read-only view over the checked-in JSON registries and does not certify scientific claims. See [web/README.md](web/README.md) for local run instructions.

## Knowledge model

- `registry/repositories.json` — catalogue of research repositories and tools.
- `registry/discoveries.json` — precise scientific claims and their evidence.
- `registry/entities.json` — typed records for papers, claims, repositories, artifacts, and other entities.
- `registry/relations.json` — sourced relationships between entities.
- `registry/schema.json` — machine-readable JSON Schema.
- `docs/case-studies/` — deeper evidence-led examinations of selected claims.
- `docs/verification/` — reproducible verification tools, test boundaries, and artifact provenance.

The registries are deliberately plain JSON so they can be inspected, versioned, reused, and processed without a database or paid service.

## Free-first operation

The core project requires no investment:
- GitHub stores the source records and their complete version history.
- Public scholarly sources and official project repositories are preferred.
- Registry validation uses a pinned, open-source JSON Schema validator plus explicit Python semantic checks.
- Local analysis can use free and open-source tools such as DuckDB, NetworkX, and Lean when justified.

No paid API, hosted database, cloud subscription, or commercial AI provider is required to use or maintain the core catalogue. Optional integrations must never become dependencies. Never commit API keys, credentials, private data, or restricted research material.

## Initial contents and limitations

The [generated project inventory](docs/PROJECT_STATUS.md) counts catalogue entries, typed entities and sourced relationships. Candidate resources await review. License status is recorded separately and must be checked at the correct scope. Some datasets or model artifacts may have separate access terms from the code repository.

| Case | What the Library can currently support |
|---|---|
| [AlphaEvolve](docs/case-studies/alphaevolve-4x4-complex-matrix-multiplication.md) | The authors report 48 multiplications for complex 4×4 matrices. The notebook has not been rerun here. |
| [AlphaFold 2](docs/case-studies/alphafold2-casp14-structure-prediction.md) | Primary and independent assessments concern CASP14. The Library has not reproduced the benchmark. |
| [AlphaTensor](docs/case-studies/alphatensor-4x4-f2-matrix-multiplication.md) | Two Python checks and a Java verifier agree on the supplied 47-term factorization over F₂. [EXP-020](experiments/exp020-lean/README.md) covers one coefficient, a packed identity and [all 256 basis pairs](experiments/exp020-lean/evidence/50606046735/basis/project/Challenge.lean). [The bilinear proof](experiments/exp020-lean/evidence/50685170744/bilinear/project/Challenge.lean) extends the equality to arbitrary sums of matrix units. [EXP-020-G](experiments/exp020-lean/source/README.md) reconstructed the Lean input from the original DeepMind data. Optimality remains open. |
| [Reported lower bound of 39](docs/case-studies/binary-matrix-multiplication-lower-bound-39.md) | [Run 49495663689](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495663689) reproduced the authors’ pinned Python and C++ computations. An independent proof remains outside that scope. |
| [Local optimality](docs/case-studies/alphatensor-rank47-local-optimality.md) | [EXP-002](docs/experiments/EXP-002-alphatensor-local-optimality-certificate.md) replayed one certificate. The depth-18 result across all five schemes remains an author claim here. |
| [GW150914](docs/case-studies/gw150914-open-strain-timing.md) | Nine cross-correlation configurations gave a +7.324 ms lag on pinned H1/L1 excerpts. The continuous-wave hardware injection in L1 has an unquantified contribution. This is a timing study only. |

## Current GW150914 holdout study

[EXP-017](docs/experiments/EXP-017-gw150914-independent-o1-holdout.md) completed a preselected ten-record O1 H1/L1 source holdout. Across 1,248 eligible paired controls, none reached the frozen EXP-016 primary 20–300 Hz zero-lag event-reference benchmark (0.8607); the maximum control was 0.8038. This is a descriptive source-record holdout within O1, not a fully blind discovery or calibrated significance test. See the [full results and limitations](docs/experiments/EXP-017-results-2026-12-16.md).

## EXP-018 O1 calibration — completed

The full numerical workflow completed successfully in [run #49794487848](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49794487848). Across 100 frozen O1 H1/L1 source-record pairs, all 9,200 paired controls and 18,400 finite detector Q maps were processed; all 200 source files passed SHA-256 checks. **Zero of 100 record-level maxima** in the fixed 20–300 Hz band reached the event-reference benchmark 0.8607. For the defined finite frame of 746 metadata-qualified records, the exact equal-tail 95% hypergeometric interval is 0–25 records (0–3.351%); the one-sided exact 95% upper bound is 2.681%. This is a finite-frame prevalence calibration, not a p-value, false-alarm rate, or detection significance. See the [EXP-018 results](docs/experiments/EXP-018-results-2026-12-16.md), [protocol](docs/experiments/EXP-018-gw150914-record-level-o1-calibration.md), and [outcome-blind preflight run #49791093128](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49791093128).

## Inspect a claim locally

A minimal read-only command-line workflow is available with Python's standard library. From the repository root, search for a topic, inspect a complete claim record, or traverse its sourced relations:

```bash
python scripts/search_registry.py "AlphaEvolve"
python scripts/search_registry.py 2506.13131 --type paper
python scripts/search_registry.py "protein structure" --json
python scripts/search_registry.py --related claim-alphaevolve-4x4-48
python scripts/search_registry.py --impact artifact-exp019-baseline
python scripts/search_registry.py --show alphafold2-casp14-structure-accuracy
```

The search command reports which fields matched; record inspection exposes the claim, evidence, status, and limitations; relation traversal shows only explicitly sourced links. To validate the complete local registry and its cross-record invariants, run `python scripts/validate_registry.py`. The [Research Explorer](web/README.md) provides a lightweight browser interface, and the [exact-arithmetic F₂ verifier](docs/verification/EXACT_TENSOR_VERIFIER.md) demonstrates a deeper computational check. These tools read versioned files directly and require no paid service. This remains an early local prototype, not a hosted search service or public API.

To audit the five archived EXP-020 verification records against their pinned
local manifests, regenerated inputs and reviewed experiment bindings:

```bash
python scripts/audit_exp020_archive.py
```

The JSON report checks four recorded acceptances and the intentionally rejected
negative control. It does not rerun Lean, retrieve the original CI artifacts,
establish scientific truth or change the canonical verification registry.
See the [EXP-020 archive audit](experiments/exp020-lean/README.md#offline-archive-audit).

Prepare the review docket, then independently reconstruct it for comparison:

```bash
python scripts/audit_exp020_archive.py --review-bundle > exp020-review-bundle.json
python scripts/audit_exp020_archive.py --check-review-bundle exp020-review-bundle.json
```

This supplies four records for independent review and preserves the rejected
control separately. The explicit review gates must not be interpreted as
satisfied, and no canonical promotion is authorized.

The review preflight also identifies missing canonical claim references and
Lean bindings. Supply the original run ZIPs, where available, to independently
check their bytes and the complete preserved subset:

```bash
python scripts/audit_exp020_archive.py --review-preflight
python scripts/audit_exp020_archive.py --review-preflight --origin-zip-dir /path/to/original-zips
```

See the [25 December origin review](docs/verification/EXP020_ORIGIN_REVIEW_2026-12-25.md)
for the three historical run and artifact identities, actual checks and open gates.



## Principles

1. Provenance first: every important claim and relationship points to a source.
2. Granular evidence: publication, formal proof, independent review, and reproduction remain separate.
3. Preserve uncertainty, disagreement, corrections, negative results, and failures.
4. Interdisciplinary by design, without promoting suggested connections to discoveries.
5. Equal standards for established institutions, independent researchers, and AI-assisted work.
6. No pay-to-rank, sponsored placement, or popularity-based scientific status.
7. Unknown means unknown; never fabricate certainty.
8. Keep the core usable with free tools and without paid infrastructure.

## Project license

The project-wide license has not yet been selected. External records retain their own licenses and access terms. Cataloguing a resource does not grant permission to copy or redistribute it.
