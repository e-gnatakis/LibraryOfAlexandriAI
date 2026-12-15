# Registry schema guide

The JSON files are the machine-readable source of truth. Keep records valid JSON (UTF-8), use stable IDs, and do not add comments or trailing commas.

## repositories.json

Top-level object:
- `schema_version`: schema version string.
- `last_updated`: ISO date.
- `repositories`: array of repository records.

Repository record fields:
- `id`: stable unique identifier.
- `name`: display name.
- `url`: canonical repository URL.
- `owner`: GitHub owner or responsible organization.
- `description_en`, `description_el`: concise bilingual descriptions.
- `areas`: research areas.
- `resource_type`: e.g. `research_code`, `dataset`, `benchmark`, `formal_library`, `platform`.
- `status`: e.g. `candidate`, `reviewed`, `archived`, `unknown`.
- `license`: confirmed SPDX identifier or `unknown`.
- `primary_sources`: URLs to official documentation or papers.
- `last_checked`: ISO date.
- `notes`: qualification or review notes.

## discoveries.json

Top-level object:
- `schema_version`, `last_updated`, `discoveries`.

Discovery record fields:
- `id`: stable unique identifier.
- `title_en`, `title_el`: bilingual title.
- `claim`: precise claim, including scope and assumptions.
- `areas`: research areas.
- `first_public_date`: ISO date or `unknown`.
- `contributors`: authors/teams and AI contribution where known.
- `status`: lifecycle status from the methodology.
- `evidence`: array of evidence records, each with `type`, `url`, `date`, and `scope_or_outcome`.
- `limitations`: known caveats.
- `status_history`: dated events with source URLs.

Do not infer a discovery's status from the reputation of its authors or the existence of a repository.
