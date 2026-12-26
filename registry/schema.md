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

For the GitHub catalogue, keep unreviewed sources marked unknown. For a revision-specific review, set `license.source_commit` to the full GitHub commit SHA. Every recorded component must then link to a file at that revision in the same repository and its unfragmented URL must appear in `source_urls`. The current GitHub inventory test requires a revision for existing classified entries. Component scopes are limited to the named materials. A root license cannot resolve the terms of every external dependency, model or dataset.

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

## Discovery schema 3.0

This is a breaking change from 2.0. Consumers should read the named fields under `assessment` and move domain-specific annotations to `assessment.details`. These annotations may be strings or booleans. The controlled fields separate the publication claim, formal verification and reproduction scope.

| Reproduction scope | Required evidence type |
|---|---|
| `preserved_output_comparison` | `library_preserved_output_comparison` |
| `not_performed` | Empty reference list |
| `author_checks` | `library_reproduction_of_author_verification_scripts` |
| `single_certificate` | `library_certificate_replay` |
| `factorization_identity` | `library_exact_reproduction` |

`reproduction_evidence_ids` and `formal_evidence_ids` resolve within the same discovery. An author-reported formalization cites a research preprint in this version. A scoped Library check cites a dated `library_scoped_formal_check`. Other formal states have empty references. Extend the schema and validator together when adding new evidence classes. History is chronological and its final status agrees with the current record.

Repository graph nodes mirror the catalogue's canonical URL, status, research areas, license status and last check date. Graph traversal uses the entity ID. A discovery resolves through the explicit claim foreign key.

## Library-derived calculations

Use `assessment.author_claim = library_derived` for explicitly scoped Library arithmetic or analysis of published data, not an attributed author claim. Preserve source evidence and limitations. A local calculation is not independent raw-data reproduction or canonical admission.

## Comparison targets and dependencies

The discovery collection can also express a testable equality with
`assessment.author_claim` set to `comparison_target`. Its statement is the
question under test. Read `assessment.details.comparison_status` together
with the evidence and scope. The inventory counts these targets separately.

A `depends_on` edge points from a claim to a necessary input artifact or
claim. Cycles are invalid. Run `python scripts/search_registry.py --impact ID`
to follow only these edges in reverse. Each affected claim has one shortest
sourced trail and requires reassessment if the input changes. No verdict
propagates. The `supports` and `contradicts` edges point from an artifact to
the precise claim assessed. Register a contradiction only when the evidence
directly conflicts with the statement. A failed proof alone is insufficient.
