# Library of AlexandriAI

**An open, bilingual, evidence-first knowledge base for scientific research, discoveries, proofs, data, and tools.**

[Ελληνική έκδοση](README.el.md) · [Methodology](docs/METHODOLOGY.md) · [Registry schema](registry/schema.md) · [Contributing](CONTRIBUTING.md)

## Mission

Library of AlexandriAI is an open, interdisciplinary scientific knowledge library. It does more than collect links: it connects papers, claims, repositories, datasets, code, experiments, formal proofs, reviews, and corrections so that the path from a scientific statement to its evidence can be inspected.

The long-term goal is to make useful cross-disciplinary connections discoverable without confusing a similarity, correlation, or AI-generated suggestion with a scientific result.

## Scope

Mathematics and logic; physics and astronomy; chemistry, biology, medicine, and materials science; Earth and climate sciences; AI for Science; scientific software, datasets, benchmarks, simulators, and laboratory infrastructure; independent reviews, replications, negative results, corrections, and disputes.

## Evidence, not popularity

The library is not a leaderboard and does not certify truth. It distinguishes what authors claim, what papers state, which artifacts are available, what has been formally checked, what has been independently reviewed or reproduced, and what remains uncertain.

A public GitHub repository is not automatically open-source: its license must be checked. A verification notebook is not an independent reproduction until someone outside the originating work has run and assessed it.

## Knowledge graph

- registry/repositories.json — repository catalogue.
- registry/discoveries.json — specific scientific claims and evidence.
- registry/entities.json — typed entities such as papers, claims, repositories, and artifacts.
- registry/relations.json — sourced links between those entities.
- registry/schema.md — field definitions and conventions.

This structure can grow into a scientific knowledge graph while keeping every relationship traceable to a source.

## Free-first infrastructure

The project is designed to operate without investment or paid infrastructure. GitHub hosts the source of truth and version history; public scholarly metadata APIs and official repositories are preferred; Python's standard library is enough for the initial validation workflow; local analysis can use free, open-source tools such as DuckDB, NetworkX, and Lean.

No paid API, cloud service, or subscription is a requirement for the core catalogue. Optional services may be documented later, but the library must remain usable without them. Never commit API keys or personal credentials.

## Current state

The initial 14 repository candidates were checked for public GitHub existence and non-archived status on 2026-12-15. This is an availability check, not a full technical review. Licenses remain unknown unless an official license file or project statement was inspected; mixed licenses are recorded explicitly.

The first case study records AlphaEvolve's reported 48-multiplication algorithm for 4×4 complex matrix multiplication. The paper and author-provided verification notebook are linked. The Library has not independently executed the notebook, formally verified the result, or reproduced it. See docs/case-studies/alphaevolve-4x4-matrix-multiplication.md.

## Principles

1. Open access first.
2. Provenance first: every important claim and relationship points to a source.
3. Granular evidence: publication, formal proof, independent review, and reproduction are separate.
4. Preserve corrections, disputes, negative results, and failures.
5. Interdisciplinary by design, without treating a suggested connection as a discovery.
6. No pay-to-rank or sponsored placement.
7. Bilingual access in English and Greek.
8. No fabricated certainty: unknown means unknown.

## License

The project-wide license has not yet been selected. External records retain their own licenses and terms. Do not assume that catalogued content may be copied or redistributed.
