# Component license and provenance inventory

The [machine-readable inventory](inventory.json) covers all 38 registered
repositories and their 59 recorded component declarations. The current
registry records 21 confirmed, 16 mixed and one confirmed-with-restrictions
repository license statuses. These are **recorded metadata**, not legal
permission to reuse software, datasets, model weights, papers, or files.
All component rows have exact recorded source commit/URL and scope;
no combined repository-wide license or Library project license is assigned.

## Actual prioritized inspection

The [original targets](frozen-targets.json) were frozen before retrieval
at [e300063](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/e30006366df13fcd4d46d50d5c204c3e504a2099).
Eight raw public files were retrieved at exact commit URLs and their full
SHA-256 and line-locator hashes checked; 10 components have selected
source inspections, 49 remain explicitly metadata-only. Full upstream
texts are not bundled. The [inspection report](source-inspection.json)
retains exact bytes/digests, markers and concise findings. The
[follow-up targets](followup-targets.json) preserve the original
unsuccessful literal CC-BY marker for the catalog documentation, then
separately check its actual spaced spelling; no retrospective rewriting
of the original check.

| Resource | Recorded distinctions inspected |
| --- | --- |
| Materials Discovery | Apache notebook/code declaration versus CC-BY-NC materials database. |
| Matrix Multiplication Catalog | MIT root software license, CC-BY documentation/data declaration, separately NC-SA paper; imported schemes retain their own terms. |
| OpenPhysics Bench | Apache code declaration, separate access-form task-package terms not inspected. |
| Anneal | Alternative first-party terms, separate upstream third-party notices and unresolved NOASSERTION. |
| Rattle | Apache root license, separate NOTICE points to third-party license files; individual terms remain unresolved NOASSERTION. |

The selected source files contain declaration markers or root license
text; marker matching is not a legal analysis of their full terms.
Dataset access, third-party notices, particular files, dependency terms
and permitted reuse still require review. The Library's own license
and contributor reuse policy remain owner decisions.

## Human and agent commands

From Library root:
```sh
python scripts/license_inventory.py inventory
python scripts/license_inventory.py review --query NOASSERTION
python scripts/license_inventory.py review --query recorded_noncommercial_expression
python scripts/license_inventory.py inventory --query matmulcatalog
```

The stable result format is `LIBRARY-COMPONENT-LICENSE-INVENTORY/0.1`,
SHA-256 `cc2bb974130dcbe0169dc17d2509802066b14d66c0cdee4a6ec99e7e3aa4d24c`
for the complete archived inventory. Filtering is literal case-insensitive
substring matching across recorded resource/component/flags, not a reuse
recommendation. Inventory commands inspect pinned local records and do
not contact external sources.

To independently recheck the selected actual source byte observations,
download the eight fixed public source URLs listed in the pinned
inspection report into a caller-owned directory, named by each
`cache_file` (0 through 7). The report is local and exact pinned,
but review source URLs independently before retrieval. Then run:

```sh
python scripts/license_inventory.py recheck --source-dir /path/to/source-cache
python examples/integrated_demo/test_license_inventory_replay.py --source-dir /path/to/source-cache
```

Expected eight exact full-byte and line-marker checks, with altered or
missing input rejected. Actual selected source retrieval and replay were
performed; normal CI tests immutable inventory metadata and synthetic
byte controls without fetching upstream text. This is intentionally a
read-only provenance audit, not a fresh approval, source identity
authentication or endorsement of the resources.
