# Evidence locator baseline audit — 18 December 2026

**Repository:** `e-gnatakis/LibraryOfAlexandriAI`  
**Audited branch:** `main`  
**Audited files:** `registry/discoveries.json`, `registry/schema.json`, `scripts/validate_registry.py`, `tests/test_registry_schema.py`  
**Purpose:** measure locator population and inspect the existing locator model and enforcement before proposing changes.

## Result

The registry contains **5 discovery records and 20 evidence records**. All 20 evidence records have a source URL and a `supports` description, but **0/20 currently contain a locator**.

| Measure | Result |
|---|---:|
| Discovery records | 5 |
| Evidence records | 20 |
| Evidence records with source URL | 20 |
| Evidence records with a `supports` description | 20 |
| Evidence records with a populated locator | 0 |
| Evidence records requiring locator enrichment | 20 |

This is a **data-population gap**, not an absence of locator infrastructure.

## Important correction: locator support already exists

Inspection of the current `main` branch shows that the project already has a typed selector model in `registry/schema.json`. The `evidence` definition has an optional `locator` field referencing `#/$defs/selector`. The selector currently supports:

- `TextQuoteSelector` — requires an `exact` text value, with optional `prefix` and `suffix`;
- `TextPositionSelector` — requires non-negative integer `start` and `end`;
- `FragmentSelector` — requires a non-empty `value`;
- `XPathSelector` — requires a non-empty `value`.

The validator in `scripts/validate_registry.py` additionally checks that a `TextPositionSelector` has `end > start`. It also requires a discovery marked `reviewed` to have at least one evidence item with a locator.

Therefore, the earlier proposal to define a typed locator model from scratch was unnecessary. The correct next step is to **assess and extend the existing selector model only where real source types require it**, then populate the existing field from inspected sources.

## Current enforcement and remaining gaps

- `locator` is optional for every evidence record in the JSON Schema.
- The semantic validator requires at least one locator only when a discovery is marked `reviewed`; it does not require every evidence item to have one.
- The five current discoveries have no populated locators, and their current status allows them to pass without one.
- The existing selector set does not yet express every useful research locator directly (for example, structured page/section/theorem references, notebook cell identifiers, code path plus line range, or workflow artifact/log references).
- The inspected `tests/test_registry_schema.py` covers general schema enforcement, but its visible test cases do not exercise all selector variants, invalid selector combinations, or the reviewed-discovery locator rule. Dedicated positive and negative tests should be added before tightening enforcement.

## Recommended implementation

1. **Keep the existing `evidence.locator` field and selector structure.** Do not create a competing locator property or duplicate source URL data.
2. **Map real source needs to the existing selectors first.** A stable quoted passage can use `TextQuoteSelector`; an in-document fragment can use `FragmentSelector`; a stable position or XPath may be appropriate where the source format supports it.
3. **Extend only for demonstrated gaps.** If page/theorem/table/equation, notebook cell, source-code line range, or workflow artifact references cannot be represented unambiguously, add a documented typed selector or structured source-location object with tests. Avoid a generic untyped string.
4. **Preserve source version separately from location.** Use immutable commits, DOI/preprint versions, archive identifiers, or workflow run/artifact IDs. A locator identifies a position inside a source; a version identifier fixes which source revision is being cited.
5. **Add targeted validator tests.** Cover each supported selector, missing required selector fields, invalid ranges, unsupported selector types, and the rule for reviewed discoveries.
6. **Enrich records only from the actual source.** Never infer page numbers, quotations, anchors, line numbers, notebook cells, or run artifacts from the existing `supports` summary.
7. **Tighten policy progressively.** Keep candidate records usable while the 20 current items are being enriched; require locators for newly added evidence or for reviewed status only after the rule and migration process are tested.

## Proposed acceptance criteria

- Each evidence item used to justify a reviewed claim has a source-appropriate locator, or a documented and reviewed reason why a stable internal locator is unavailable.
- The locator schema and semantic validator agree, and all selector types have positive and negative tests.
- Repository/code evidence points to immutable commits and concrete paths/line ranges where possible.
- Paper evidence points to the relevant page, section, theorem, figure, table, equation, or quoted passage.
- Workflow evidence identifies the run and, where relevant, the artifact or log section.
- Source version and source location are not conflated.
- CI reports missing locators without silently rewriting evidence records.

## Scope and limitations

This was a structural audit of the five discovery records and the existing locator implementation on `main`. It did not re-open all 20 sources or judge whether each source substantively supports its associated claim. It did not modify registry data, schema, validator, or tests.

**Decision:** treat exact locator population and selector test coverage as priorities. Reuse the existing model; extend it only after source-specific requirements are demonstrated.
