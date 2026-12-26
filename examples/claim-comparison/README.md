# Exact claim comparison workspace v0.1

Compare two or three exact recorded claims without assigning a scientific
score, equivalence, or truth verdict. This is a separate read-only
comparison profile. It does not modify the scientific registry, canonical
records, source graph or historical claim APIs.

The [frozen targets](frozen-targets.json) were selected by hand from the
actual reviewed graph and archive summaries before implementation, at
commit [f2a1be0](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/f2a1be0b3e0f565bb3706938a425cb45564a4c12).
They distinguish direct evidence URLs, exact staged target and topic-only
records, separate auxiliary cases, directed path outcomes and rejected
unknown/duplicate aliases.

## Real comparisons worth inspecting

- **AlphaEvolve and AlphaTensor:** the complex 4×4 construction (48
  multiplications) and the F₂ 4×4 construction (47) concern different
  coefficient fields. The comparison does not call either superior on
  the basis of these counts. AlphaTensor's archived proposed theorem
  candidates and deliberately rejected control remain topic-only,
  not canonical verification of the full discovery.
- **EXP-019 comparison targets:** both cite the same two literally
  identical artifact URLs. Their evidence IDs and exact statements
  differ; the Q-map equality check accepted and the scalar equality
  check rejected. This is not a contradiction between the mathematical
  statements, nor a new raw strain analysis.
- **Rank 39 lower bound, rank 47 upper bound, local depth-18 constraint:**
  the exact lower-bound edge constrains the lower side of the interval;
  the exact local-optimality edge constrains search near the construction.
  Neither is an assertion of global rank optimality.
- **NOAA and Palmer:** auxiliary descriptive arithmetic assertions and
  deliberately false controls are distinct scoped checks; annual
  published CO₂ means and the observed penguin sample do not become
  scientifically comparable. No original field measurements or
  population-level inference are verified by the page.

## Human Explorer

Serve repository root locally:
```sh
python -m http.server 8039 --bind 127.0.0.1
```

Open [Compare Claims](../../web/claim-comparison.html) at
`http://127.0.0.1:8039/web/claim-comparison.html`, or start from a claim
dossier and select another claim. The page checks exact bytes of the
five registry files and three reviewed archive summaries. It exposes
each claim's exact text, scope, publication status, assessment
dimensions, evidence, and limitations alongside exact target versus
topic-only archive entries, auxiliary controls and source links.

The archive summaries are independently pinned descriptions, not
fresh backend execution or verification of their underlying files.
For that, open the original claim dossier and underlying evidence.
On a narrow phone, claim cards stack in their selected order.

For every pair, the page displays exact shared evidence URLs with
separate per-claim evidence IDs, and bounded directed paths in each
endpoint order. A no-path result or no shared URL is only about the
reviewed snapshot, not an absence of scientific relationship. Download
the exact same structured comparison JSON used by the page.

## Agent/CLI

```sh
python scripts/claim_comparison.py claim-exp019-qmaps claim-exp019-correlations
python scripts/claim_comparison.py alphaevolve-4x4-complex-matmul-48 claim-alphatensor-4x4-f2-rank47
python scripts/claim_comparison.py claim-alphatensor-f2-rank-lower-bound-39 claim-alphatensor-4x4-f2-rank47 claim-alphatensor-rank47-local-optimality-depth18
```

The stable result format is `LIBRARY-CLAIM-COMPARISON/0.1`. Accepts two or
three distinct exact entity or discovery IDs, depth 1–4 (default 3),
up to 10 returned paths and 500 edge expansions **per ordered pair**.
Unknown IDs, duplicate aliases, malformed selections or changed/missing
snapshot data fail closed. Truncation is explicit. No graph inference,
scientific comparability assessed, truth verdict or canonical admission.
