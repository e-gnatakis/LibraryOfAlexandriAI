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

This is an early prototype. It is not a hosted service, does not crawl external sources, and does not infer or verify scientific claims. Search and path discovery run in the browser over the checked-in JSON files. Path discovery returns one shortest path according to registry order; it is not an exhaustive enumeration of all paths. Browser end-to-end and accessibility testing remain future work.
