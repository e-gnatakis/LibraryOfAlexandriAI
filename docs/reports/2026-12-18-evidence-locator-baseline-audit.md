# Evidence locator baseline audit — 18 December 2026

**Repository:** `e-gnatakis/LibraryOfAlexandriAI`  
**Audited branch:** `main`  
**Audited file:** `registry/discoveries.json`  
**Purpose:** establish the current evidence-locator gap before designing a migration or stricter validation.

## Result

The registry contains **5 discovery records and 20 evidence records**. All 20 evidence records have a source URL and a short `supports` description, but **0/20 contain an exact source locator**.

For this audit, an exact locator means at least one source-specific pointer such as a page or page range, section/subsection, paragraph, line range, stable HTML anchor, notebook cell, code path plus line range, or a quoted text fragment with enough context to locate it. A URL to an entire paper, repository, or notebook is not an exact locator.

| Measure | Result |
|---|---:|
| Discovery records | 5 |
| Evidence records | 20 |
| Evidence records with source URL | 20 |
| Evidence records with a `supports` description | 20 |
| Evidence records with an exact locator | 0 |
| Evidence records requiring locator enrichment | 20 |

The evidence records cover different source types, including peer-reviewed papers, preprints, official repositories, notebooks, author verification material, independent assessments, and Library-run reproductions. A single locator format will therefore not fit every source.

## Interpretation

This is a **traceability gap**, not proof that the underlying claims are false or unsupported. The current records identify relevant sources and describe what each source is said to support, but a reader may still need to search manually inside a source to verify the particular statement.

The gap matters most for:
- numerical or theorem-level claims that depend on a particular theorem, table, figure, or equation;
- reproducibility claims that depend on a particular workflow run, artifact, commit, file, or verification output;
- claims supported by repositories whose contents can change over time;
- claims that combine several sources with different evidential roles.

## Recommended implementation

1. **Define a typed locator model before editing the 20 records.** Support source-appropriate locator kinds rather than forcing every source into page numbers.
2. **Keep the locator attached to each evidence record.** Suggested fields include a locator kind, a stable locator value, an optional short verbatim excerpt, and a source-version identifier (commit, DOI version, archive version, or retrieval snapshot).
3. **Separate source identity from source location.** Keep the canonical source URL, and add a locator that points inside that source. Do not treat a repository homepage as evidence for a specific code result.
4. **Enrich records from the actual source.** Never infer page numbers, line numbers, quotations, or anchors from memory or from the current `supports` summary.
5. **Validate progressively.** Begin with a report-only audit; then require locators for newly added evidence; finally migrate existing records in reviewed batches.
6. **Preserve honest exceptions.** Some dynamic resources may not offer stable internal locators. In those cases, record the limitation and preserve a versioned snapshot or immutable commit/archive reference rather than inventing a locator.

## Proposed acceptance criteria

- Every new evidence record either has a valid source-specific locator or an explicit, reviewed reason why a stable internal locator is unavailable.
- Locator types are validated against a documented schema.
- Repository/code evidence points to immutable commits and concrete paths where possible.
- Paper evidence points to the relevant page, section, theorem, figure, table, equation, or quoted passage.
- Workflow evidence identifies the run and, where relevant, the artifact or log section.
- CI reports missing locators without silently rewriting evidence records.

## Scope and limitations

This was a structural audit of the five discovery records in `registry/discoveries.json` on `main`. It did not re-open all 20 sources or judge whether each source substantively supports its associated claim. It also did not modify any evidence record or change the registry schema.

**Decision:** treat exact evidence locators as a priority traceability improvement. Design the data model first; enrich only after checking each source directly.
