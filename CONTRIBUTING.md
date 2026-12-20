# Contributing

Thank you for helping make scientific work easier to discover, inspect, and reproduce.

## Before submitting

- Search the registries to avoid duplicates.
- Prefer primary sources and stable canonical URLs.
- Check that the resource is within the Library's interdisciplinary scope.
- Do not strengthen an author's claim or infer evidence that the source does not provide.
- Preserve uncertainty, dissent, corrections, and negative results.

## Repository records

Add repository records to `registry/repositories.json`. Include:
- a stable lowercase, hyphen-separated ID;
- canonical URL and owner;
- concise English description;
- research areas and resource type;
- scoped license information, or `unknown`;
- record status and `last_checked`;
- primary source URLs and factual review notes.

A `candidate` means only that the resource was identified and merits inspection. It is not an endorsement or technical review.

## Entity and relation records

Add typed entities to `registry/entities.json` for papers, claims, repositories, artifacts, experiments, reviews, and other relevant objects. Use stable IDs.

Add relations to `registry/relations.json` only when both endpoint IDs exist. Every relation must have a controlled predicate, at least one source URL, and a concise basis. A relationship must not imply more than its predicate states.

## Scientific claim records

Add specific claims to `registry/discoveries.json`. Include the exact statement, scope, assumptions, primary sources, artifacts, separate evidence dimensions, limitations, and dated status history.

Keep separate:
- what the authors claim;
- what the publication says;
- what an artifact makes available;
- what has been formally checked;
- what independent reviewers have assessed;
- what has actually been reproduced.

Do not label a result optimal unless optimality is established. Do not treat AI-generated content as validated merely because an AI system produced it.

## Quality and style

- Use clear, neutral English.
- Use ISO dates (`YYYY-MM-DD`).
- Never fabricate citations, dates, licenses, review outcomes, or AI contributions.
- Do not upload copyrighted papers, restricted datasets, or model weights without permission.
- Never commit secrets, credentials, personal data, or unsafe executable payloads.
- Keep descriptions concise; put detailed analysis in a case study or review document.

## Validation

Run:

```bash
python3 scripts/validate_registry.py
```

The same standard-library-only validation runs automatically on pull requests. Validation checks structure and internal references; it does not verify scientific truth, license accuracy, or the contents of external URLs.

## Corrections

Open an issue or pull request with the source supporting the correction. Do not silently erase material disputes, failed replications, corrections, or withdrawn results. Preserve the history.

Inclusion in the Library is not endorsement.

## Evidence and release checks

Update each source record and its repository mirror together. Keep historical notes dated and correct the current scope in the evidence and limitations. Follow the [discovery contract](registry/schema.md) when changing an assessment. Include the run, inputs and limitations for each execution. Keep candidate records separate from reviewed claims.

After changing a checklist, registry or Python tests, run `python scripts/sync_project_status.py` and inspect the generated block. CI checks the counts. Keep experiment-specific fixtures and immutable evidence under `experiments/`. Keep shared registry validation independent of proof tools.

Identify the origin and license scope of code, data and quoted content separately. Link to third-party material when redistribution terms are unclear. A project-wide license decision is pending.
