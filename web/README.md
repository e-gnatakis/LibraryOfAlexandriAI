# Research Explorer

A lightweight, read-only browser interface for the Library registries.

## Run locally

From the repository root, start Python's built-in static server:

```bash
python -m http.server 8000
```

Open http://localhost:8000/web/.

The browser loads the four JSON registries directly from ../registry/. No package installation, build step, API key, database, or external JavaScript dependency is required.

## Current capabilities

- Search record titles, IDs, source URLs, claim text, descriptions, and other registered fields.
- Filter by record type.
- Inspect scientific claims, evidence descriptions, assessment dimensions, limitations, and status history.
- Inspect repository descriptions and scoped license information.
- Follow registered, sourced relationships between graph entities.
- Open primary and supporting sources in a new tab.

This is an early prototype. It is not a hosted service, does not crawl external sources, and does not infer or verify scientific claims. Search is performed in the browser over the checked-in JSON files.
