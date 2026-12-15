# Library v0.1 — Product boundary

## Purpose

Library v0.1 turns the existing evidence registry into a usable research-discovery workflow. It should help a researcher or AI agent move from a question to a traceable map of relevant claims, publications, research repositories, artifacts, and relationships.

The first release is a read-only discovery and inspection tool. It is not an autonomous scientist and does not decide whether a claim is true.

## Primary user journey

1. **Ask a research question.** A user enters a topic, technical phrase, DOI, arXiv identifier, repository URL, or known entity name.
2. **Retrieve matching records.** Search returns matching claims, papers, repositories, datasets, artifacts, reviews, and case studies from the public registry.
3. **Inspect evidence.** Each result exposes its exact scope, source links, publication status, record status, artifact availability, formal-verification status, independent-review status, reproduction status, and stated limitations when recorded.
4. **Follow relationships.** Users can move from a claim to the paper reporting it, the repository implementing or accompanying it, verification artifacts, independent assessments, and related claims.
5. **Identify gaps.** The interface explicitly shows missing evidence and unknown fields rather than silently filling them in.

## v0.1 functional requirements

### Search

- Search the local, version-controlled registry; no paid search API is required.
- Support exact identifier and URL lookup as well as case-insensitive text matching.
- Search across entity titles, IDs, descriptions where available, research areas, claim text, and source URLs.
- Return the record type and stable ID with every result.
- Make the matching reason inspectable (for example: title match, identifier match, claim-text match, or related entity).
- Do not use stars, citations, institutional prestige, or popularity as a proxy for scientific quality.

### Result view

A result must show, where applicable:

- title, stable ID, record type, and canonical source;
- research areas and scope;
- publication status and Library record status as separate fields;
- evidence dimensions separately, never as one aggregate truth score;
- primary sources and the specific point each source supports;
- artifacts and their availability;
- limitations, disputes, corrections, and status history.

Missing information must be labelled unknown, not assessed, or not recorded according to the schema. A field that does not apply must not be presented as a failure.

### Relationship exploration

- Display only relations present in the registry and passing referential-integrity validation.
- Show predicate, direction, source URL, and basis for each edge.
- Allow navigation to both endpoint records.
- Visually distinguish reported-by, implements, accompanies, supports, challenges, corrects, reproduces, and other predicates; never infer an edge from topical similarity alone.
- Candidate cross-disciplinary connections, if introduced later, must be labelled as suggestions and kept separate from sourced relations.

### Data export

- Keep JSON registries as the canonical source of truth.
- Provide machine-readable downloads or command-line output before considering a hosted database.
- Preserve stable IDs and source URLs in exports.

## Minimum acceptance tests

A v0.1 implementation is acceptable when:

1. A user can find the AlphaEvolve 4×4 complex-matrix claim by its title and by arXiv ID 2506.13131.
2. A user can find the AlphaFold 2 CASP14 claim and distinguish the primary paper from the independent CASP14 assessment.
3. Opening a claim exposes its scope and limitations, not just its headline.
4. Following a relation shows its source and basis and reaches an existing entity.
5. Unknown or unassessed evidence is visibly different from negative evidence.
6. Invalid JSON, duplicate IDs, and dangling relation endpoints are rejected by validation.
7. Search and inspection work from a local checkout with free tools and without API keys.

## Explicit non-goals for v0.1

- No claim that the Library independently verifies every indexed result.
- No autonomous generation or publication of scientific discoveries.
- No opaque scientific credibility score or popularity ranking.
- No user accounts, social network, marketplace, paid tier, advertisements, or sponsored placement.
- No paid hosted database, proprietary API, or mandatory cloud service.
- No large-scale web crawler before source quality, deduplication, and review workflows are established.

## Implementation sequence

1. Stabilize and document the registry contract.
2. Build a small local search and inspection command over the JSON files.
3. Add tests for identifier lookup, text search, evidence display, and relation traversal.
4. Add a lightweight static or local browser interface only after the command-line workflow is reliable.
5. Publish a read-only API/export only when the data contract and usage patterns are stable.

## Current implementation status

This document specifies the intended product boundary. The repository currently contains versioned JSON registries, case studies, a JSON Schema, a standard-library validator, a local command-line search and record-inspection tool, sourced relation traversal, and an early static browser explorer. GitHub Actions checks registry validity, the Python search tests, and browser JavaScript syntax. A hosted search service, visual graph explorer, public API, and automated external-source discovery are not yet implemented.
