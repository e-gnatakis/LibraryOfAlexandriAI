# Read-only scholarly metadata enrichment

## Purpose

`scripts/enrich_metadata.py` queries Crossref and OpenAlex for DOI-identified papers and arXiv's Atom API for arXiv-identified papers. It emits proposed metadata changes; it never edits `registry/entities.json` or any other canonical registry.

## Run

From the repository root:

```bash
python scripts/enrich_metadata.py
python scripts/enrich_metadata.py --output /tmp/library-metadata-suggestions.json
python scripts/render_metadata_review.py /tmp/library-metadata-suggestions.json --output /tmp/library-metadata-review.md
```

The command uses the public Crossref REST API, OpenAlex API, and arXiv Atom API. It requires network access only when explicitly run. No API key is required for these public metadata endpoints. Requests use a descriptive User-Agent and finite timeouts. arXiv identifiers are batched into one API request per run to avoid unnecessary repeated calls.

## Output and review rules

Each source response becomes a separate suggestion containing:
- Library entity ID and external identifier;
- source name and source-record URL/identifier;
- candidate field differences;
- SHA-256 digest of the normalized JSON response or raw arXiv Atom response;
- `review_status: unreviewed_suggestion`.

The report explicitly states `canonical_registry_modified: false`. A failed source is reported separately; other sources are still attempted. The command exits nonzero if any source request failed, so partial results must be inspected alongside the errors array.

The tool currently supports DOI and arXiv identifiers already present in paper records. It does not infer identifiers from titles, search for full text, assess whether a paper supports a scientific claim, or automatically update records. Authors, venues, publication types, years, categories, and journal references are metadata candidates, not evidence of scientific validity. arXiv version suffixes are normalized for lookup, while the returned source entry retains its versioned abstract URL.

## Human review view

Use `scripts/render_metadata_review.py` to convert the JSON suggestions into a Markdown review report. It groups candidates by Library entity, displays per-source field differences and response digests, preserves retrieval errors, and flags disagreement when sources suggest different values for the same field. It does not choose a winning source or approve any change.

## Tests

The test suite injects local fixture responses and performs no network calls:

```bash
python -m unittest discover -s tests -v
```

Live API calls are deliberately excluded from the validation CI to keep it deterministic, free-first, and independent of third-party uptime or rate limits. For an explicit live run, use **Actions → Live scholarly metadata enrichment → Run workflow**. The manually triggered workflow queries the current DOI/arXiv paper records and uploads a JSON + Markdown review package for seven days. It preserves partial output even if one provider fails; inspect the errors section before accepting any suggestion.

## Next extensions

- Add explicit source freshness and retrieval provenance to a reviewed metadata snapshot.
- Add a human-readable diff and conflict report for multiple sources.
- Extend to ORCID/ROR only after identifier resolution rules and source precedence are specified.
