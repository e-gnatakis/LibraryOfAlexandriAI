# Registry schema guide

The JSON registries are the machine-readable source of truth. They use UTF-8, stable IDs, ISO dates, and no comments or trailing commas. The normative machine-readable definitions are in `schema.json`.

## Files

### `repositories.json`

A catalogue of research repositories and tools. Each record has:
- `id`, `type`, `title`, `canonical_url`, and `owner`;
- `description`, `areas`, and `resource_type`;
- `record_status`;
- a scoped `license` object;
- `source_urls`, `last_checked`, and `review_notes`.

License status values: `unknown`, `confirmed`, `mixed`, and `confirmed_with_restrictions`. License components must identify their scope, SPDX identifier where applicable, and source URL. Restricted datasets or model artifacts must be described separately from repository code.

### `entities.json`

Typed nodes in the knowledge graph. Supported types include `repository`, `paper`, `claim`, `artifact`, `dataset`, `experiment`, `review`, `person`, and `organization`. Every entity has a stable ID, type, title, and canonical URL when one exists.

### `relations.json`

Typed, sourced edges between entity IDs. Both endpoints must exist. Each relation requires an ID, subject, predicate, object, source URL, and basis.

### `discoveries.json`

Precise scientific claims, not general repository descriptions. Each record includes:
- stable ID, title, exact claim, scope, and research areas;
- first public date where established;
- contributors and attributed AI role where known;
- publication status and Library record status as separate fields;
- evidence records with stable IDs, type, URL, source date, and what they support;
- separate assessment dimensions;
- limitations and dated status history.

## Controlled values

Use the status vocabularies defined in `../docs/METHODOLOGY.md`. Unknown information must remain `unknown`, `not_assessed`, or `not_recorded` as appropriate.

## Validation boundary

The validator checks JSON parsing, required fields, unique IDs, controlled values, and graph referential integrity. It cannot determine whether a scientific claim is true, whether a license interpretation is legally correct, or whether a source actually supports a claim. Those require human and technical review.
