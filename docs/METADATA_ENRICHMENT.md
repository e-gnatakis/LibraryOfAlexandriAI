# Read-only scholarly metadata enrichment

## Purpose

`scripts/enrich_metadata.py` queries Crossref and OpenAlex for paper entities with a DOI. It emits proposed metadata changes; it never edits `registry/entities.json` or any other canonical registry.

## Run

From the repository root:

```bash
python scripts/enrich_metadata.py
python scripts/enrich_metadata.py --output /tmp/library-metadata-suggestions.json
```

The command uses the public Crossref REST API and OpenAlex API. It requires network access only when explicitly run. No API key is required for this initial public-API workflow. Network calls have a finite timeout and identify the client with a User-Agent.

## Output and review rules

Each source response becomes a separate suggestion containing:
- Library entity ID and DOI;
- source name and source-record URL/identifier;
- candidate field differences;
- SHA-256 digest of the normalized raw JSON response;
- `review_status: unreviewed_suggestion`.

The report explicitly states `canonical_registry_modified: false`. A failed source is reported separately; the other source is still attempted. The command exits nonzero if any source request failed, so partial results must be inspected alongside the errors array.

The tool currently handles DOI-identified paper records only. It does not infer DOIs from titles, does not search for full text, does not assess whether a paper supports a scientific claim, and does not automatically update records. Authors, venues, publication types, and years are metadata candidates, not evidence of scientific validity.

## Tests

The test suite injects local fixture responses and performs no network calls:

```bash
python -m unittest discover -s tests -v
```

Live API calls are deliberately excluded from CI to keep validation deterministic, free-first, and independent of third-party uptime or rate limits.

## Next extensions

- Add explicit source freshness and retrieval provenance to a reviewed metadata snapshot.
- Add arXiv metadata as a separate adapter.
- Add a human-readable diff and conflict report for multiple sources.
- Extend to ORCID/ROR only after identifier resolution rules and source precedence are specified.
