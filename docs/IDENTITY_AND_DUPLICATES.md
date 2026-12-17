# Record identity and duplicate detection

## Purpose

The Library must identify records conservatively without collapsing distinct scientific objects. A paper, a claim reported by that paper, a dataset, and a software repository may legitimately share a source URL while remaining different entities.

## Identity precedence

1. **Typed external identifier:** DOI for scholarly works; arXiv identifier for preprints; later namespaces may include ORCID, ROR, accession identifiers, and repository-specific IDs.
2. **Canonical resource URL:** normalized URL, interpreted together with the record type.
3. **Stable Library ID:** the permanent local reference used by relations. A title is never a primary identity key.

External identifiers are type-aware. The same DOI on a `paper` and a `claim` does not make them duplicates. An arXiv version suffix does not create a new work identity. GitHub owner/repository paths are case-insensitive for identity matching and a trailing `.git` suffix is ignored.

## External scholarly identifiers\n\nEntity records may carry an `external_ids` object. The registry schema defines DOI, arXiv, ORCID, and ROR formats; additional namespaces remain possible as non-empty strings. Current paper entities carry explicit identifiers where a DOI or arXiv ID is directly represented by their canonical primary-source URL. Four of the six current paper entities have a DOI or arXiv identifier recorded. The two Hexagon Math preprints are not assigned inferred DOI/arXiv IDs; their source URLs remain canonical URLs until an authoritative identifier is established.\n\n## Duplicate policy

- An exact collision is reported only when two or more records of the same type share a normalized typed external identifier or canonical URL.
- A repository represented in both `repositories.json` and `entities.json` is reported as an **expected cross-collection mirror**, not as a duplicate error. These records currently serve separate catalogue and graph roles.
- Shared source/evidence URLs are not identity keys.
- Similar titles and fuzzy matches are not auto-merged. They require human review and additional evidence.
- The detector is read-only. It never merges, deletes, renames, or rewrites records.
- Any future merge must preserve aliases, relation endpoints, provenance, source history, and the superseded record's stable ID.

## Run

```bash
python scripts/detect_duplicates.py
python scripts/detect_duplicates.py --json
python -m unittest discover -s tests -v
```

The current detector intentionally checks high-confidence exact identities only. It is not a scholarly entity-resolution system and does not infer that similarly titled works are the same work.
