# Research Explorer

A lightweight, read-only browser interface for the Library registries.

## Run locally

From the repository root, start Python's built-in static server:

```bash
python -m http.server 8000
```

Open http://localhost:8000/web/.

The browser loads the four JSON registries directly from ../registry/. No package installation, build step, API key, database, or external JavaScript dependency is required.

## Interfaces

- **Research Explorer** — search and inspect claims, papers, repositories, artifacts, evidence, limitations, and record metadata.
- **Knowledge Graph** — open http://localhost:8000/web/graph.html to explore registered entities and sourced relationships. Filter by text or entity type, select nodes to focus their one-hop neighbourhood, inspect directed predicate labels, source URLs and relation bases, navigate to connected entities, and discover shortest recorded directed evidence paths between any two entities.

- **Evidence Review** — open http://localhost:8000/web/evidence-review.html to search experimental records by claim, source or theorem and filter by recorded verdict. Inspect exact scope, hashes, review obligations and limitations; the canonical count is separate. The static view is derived from the pinned inspector with `python scripts/sync_evidence_review.py` (use `--check` to verify freshness). Pending EXP020 candidates offer a downloadable unsigned review decision template; see the [offline scope validation instructions](../experiments/exp020-lean/README.md#offline-scoped-reviewer-decision-packet). It performs no browser proof/replay or scientific approval.

## Current capabilities

- Search record titles, IDs, source URLs, claim text, descriptions, and other registered fields.
- Filter by record type.
- Inspect scientific claims, evidence descriptions, assessment dimensions, limitations, and status history.
- Inspect repository descriptions and scoped license information.
- Explore directed, explicitly sourced relationships without inferring similarity or endorsement.
- Inspect relation predicates, bases, notes, and source URLs from the graph.
- Find a shortest directed path between two registered entities using only explicit subject → object relationships; inspect the basis, notes, and source URLs for every step.
- Distinguish a missing recorded path from proof that no scientific relationship exists.
- Open primary and supporting sources in a new tab; non-HTTP(S) URLs are not treated as links.

This is an early prototype. It is not a hosted service, does not crawl external sources, and does not infer or verify scientific claims. Search and path discovery run in the browser over the checked-in JSON files. Path discovery returns one shortest path according to registry order; it is not an exhaustive enumeration of all paths. Full screen-reader and accessibility review remains open.

## Navigation checks

Each repository occupies one row. Both stable IDs resolve to that row. Discovery records link to claims by `discovery_id`. Open a claim in the graph and use **Inspect evidence and limitations** to return. Pinpoint text, positions, fragments or XPath appear when available. Missing selectors are explicitly labelled.

Run `node --test tests/*.test.cjs` from the repository root. The optional browser test needs Playwright Core and a Chrome or Chromium executable. Serve the root with `python3 -m http.server 8039 --bind 127.0.0.1` and run `CHROMIUM=/path/to/chrome node tests/explorer-browser.cjs` in a second terminal. The test visits only the local server.

With the same local server, run `CHROMIUM=/path/to/chrome node tests/evidence-review-browser.cjs` for desktop/mobile Evidence Review navigation.
