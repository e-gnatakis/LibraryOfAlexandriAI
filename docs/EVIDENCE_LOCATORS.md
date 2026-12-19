# Evidence locators and claim traceability

**Status:** locator schema v0.1  
**Scope:** source-level pinpointing for evidence attached to scientific discovery records.

## Design principle

A source URL identifies a resource. It does not identify the exact part of that resource that supports, contradicts, or contextualizes a claim. A discovery record should therefore distinguish:

1. the source resource (`evidence.url`);
2. the exact source fragment (`evidence.locator`);
3. the Library's explanation of its relevance (`evidence.supports`);
4. the discovery's assessment state (`record_status` and `assessment`).

A locator is a navigation aid, not proof that the cited passage entails the claim. Human or independently reproducible assessment is still required.

## Selector vocabulary

The v0.1 schema follows the selector patterns in the W3C Web Annotation Data Model:

| Selector | Required fields | Intended use |
|---|---|---|
| `TextQuoteSelector` | `exact` | A short, normalized quotation; optional `prefix` and `suffix` disambiguate repeated text. |
| `TextPositionSelector` | `start`, `end` | Character range in normalized text; start is inclusive and end is exclusive. |
| `FragmentSelector` | `value` | A media/document fragment, such as a PDF page fragment or a section fragment. |
| `XPathSelector` | `value` | A structural locator for XML/HTML resources where a stable path exists. |

The W3C model defines TextQuoteSelector and TextPositionSelector for selecting specific text ranges. TextPositionSelector is brittle when the source representation changes; pair it with a stable source version or digest where possible. TextQuoteSelector can disambiguate repeated matches with prefix/suffix context, but exact text should be kept to the minimum needed and must not reproduce large copyrighted passages.

Official references:
- [W3C Web Annotation Data Model](https://www.w3.org/TR/annotation-model/)
- [W3C Web Annotation Vocabulary](https://www.w3.org/TR/annotation-vocab/)

## JSON representation

A locator is optional while a discovery remains a candidate. The schema validates any locator that is present.

```json
{
  "id": "ev-example-paper",
  "type": "primary_manuscript",
  "url": "https://example.org/paper",
  "supports": "The authors report the measured result under the stated benchmark.",
  "locator": {
    "type": "TextQuoteSelector",
    "exact": "a short source passage",
    "prefix": "immediately before ",
    "suffix": " immediately after"
  }
}
```

For a text position, the character range must satisfy `0 <= start < end`. The W3C convention treats `start` as inclusive and `end` as exclusive.

## Review gate

- Candidate discoveries may have no exact locator yet. Their evidence remains provisional.
- A discovery cannot be changed to `reviewed` unless at least one evidence item has an exact locator.
- A locator does not itself establish support, contradiction, reproducibility, or formal proof.
- Do not invent page numbers, quotations, source revisions, or line ranges. Inspect the primary source before adding a locator.
- When a source has multiple versions, record the exact version or immutable revision in the evidence record as a separate provenance improvement; do not treat a mutable `main` branch URL as an immutable snapshot.

## Current migration state

As of 2026-12-19, the registry contains five candidate discoveries and 20 evidence records. Seventeen records have source-inspected exact locators; three remain intentionally unlocated:

- `ev-tomar-rank47-local-optimality-zenodo`
- `ev-tomar-local-optimality-code-data-archive`
- `ev-tomar-local-optimality-source-archive-integrity`

All five discoveries remain `candidate`. The locator audit does not promote scientific status: a locator improves navigation and traceability but does not establish that a passage entails a claim, nor does it independently reproduce an artifact. Continue by inspecting the remaining primary archive materials and adding selectors only when the exact source fragment has been verified.
