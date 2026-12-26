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

## Current implementation status and acceptance crosswalk

The **local read-only discovery workflow** described above is implemented.
It is not a hosted research service, independently validated universal
knowledge base, or completed scientific verification project. The
registry currently contains 38 repository records, 69 entities, 35
sourced relations and nine candidate claim/comparison records; canonical
verification records are zero, which is not a scientific failure verdict.

The following executable checks support the local v0.1 acceptance
requirements. The [actual current-registry acceptance test](../tests/test_mvp_acceptance.py)
uses real registry content rather than only synthetic fixtures.

| v0.1 requirement | Current evidence |
| --- | --- |
| AlphaEvolve title and arXiv ID lookup | Actual real-record search in `test_mvp_acceptance.py`; title/identifier CLI tests in `test_search_registry.py`. |
| AlphaFold primary vs independent assessment | Real distinct IDs, types, sources and CASP14 scope in `test_mvp_acceptance.py`. Identified assessment is not Library replication. |
| Claim scope and limitations | Actual claim dossiers, all-record coverage in `test_claim_evidence_export.py`, keyboard and narrow-screen Explorer in `explorer-browser.cjs`. |
| Relationship source, basis and reachable endpoint | Actual source-impact and directed graph tests in `test_source_impact.py`, `test_graph_query.py`; existing graph and source-impact browser navigation tests. |
| Unknown/unassessed vs negative | Actual archived EXP-019 statuses versus unassessed AlphaEvolve in `test_mvp_acceptance.py`; exact-target vs topic-only evidence comparison in `test_claim_comparison.py`. |
| Invalid JSON, duplicate IDs and dangling endpoint rejection | `test_mvp_acceptance.py`, `test_registry_schema.py`, `test_registry_invariants.py`, and exact duplicate detection. |
| Local search/inspection without paid APIs or keys | Existing local CLI and static Explorer, actual local HTTP claim export/consumer tests; source-impact and claim comparison read only pinned local bytes. |

### Implemented local capabilities

- Versioned JSON registry contracts, schema and validation, exact
  search, record inspection and graph traversal.
- Static [Research Explorer](../web/index.html), [Knowledge Graph](../web/graph.html),
  [Source Impact](../examples/source-impact/README.md), and
  [claim comparison](../examples/claim-comparison/README.md). The browser search now shows the literal matching field paths
  without changing existing rankings; the [search explainability checks](../examples/search-explainability/README.md)
  cover selected text contrast and keyboard/mobile labels. Responsive
  keyboard/width browser tests are part of CI, not a complete screen
  reader or accessibility conformance audit.
- Local read-only versioned [claim evidence export](CLAIM_EVIDENCE_EXPORT.md),
  v0.1–0.3 static claim API and pin-verifying clients, and
  [workflow archive API](WORKFLOW_ARCHIVE_API.md), with actual local HTTP
  tests. The [loopback query API](../examples/local-query-api/README.md) exposes the existing validated query functions dynamically with actual local HTTP parity and negative controls. The [safe local launcher](../examples/safe-launcher/README.md) combines the browser and query service with explicitly pinned assets only; no repository root serving. These are **not publicly hosted endpoints**.
- Exact scoped noncanonical scientific arithmetic, formal examples,
  reproduction artifacts, portable evidence and actual replay tools.
  Archived summary views do not execute or approve underlying claims.

### Outstanding before a broader public research infrastructure

- Versioning and migration policy for public data/graph contracts,
  hosted read-only API hardening and deployment (no public hosted
  deployment claimed), broader source discovery and contributor review.
- Complete repository-source and license component audits, remaining
  third-party dataset/file rights, and the Library's own license and
  contribution reuse policy. Presence of a public source is not
  redistribution permission.
- Expand source coverage and immutable pinpoint evidence across scientific
  domains; reviewed/adopted claim admission is separate from candidate
  discovery; independent scientific review and replication remain open
  where recorded. No production scientific truth claims.
- Full accessibility and screen-reader testing, deployment operations,
  and sustained independent user/researcher feedback.

These are product milestones, not a completion percentage or a
substitute for independent review. The free-first local workflow remains
usable independently of any hosted service.
