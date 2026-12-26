# Source-centric evidence discovery (reviewed snapshot 0.1)

A conventional directed graph path requires two entity IDs. Source impact
lets a human or agent start with **one** exact entity, claim/discovery,
evidence ID or recorded URL, then explore incident relationships in either
direction. Returned relations retain their original subject, predicate,
object, basis, notes and source URLs. Nothing adds an inverse edge,
transitive conclusion, inferred support or causal relationship.

The independently selected [frozen query targets](frozen-targets.json)
were committed before implementing the lookup at
[3be07d0](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/3be07d05a9269989531b5e7d7ea0bde163e22c24).
They pin five exact reviewed registry files, real graph roles and unknown
query controls.

## Real examples

- **EXP-019 comparison artifact:** supports the Q-map equality comparison
  (18,400 digests agree), contradicts the different scalar equality target
  (24,890 of 27,600 binary64 values differ). The relationships do not
  contradict each other, and no new raw strain analysis runs here.
- **Wu/Peng lower-bound source:** the recorded lower-bound claim connects
  to the AlphaTensor upper-bound construction. A recorded lower bound of
  39 and upper bound of 47 are not equality or rank optimality.
- **Palmer dataset:** reverse incident traversal discovers the sample
  body-mass claim through the pinned archive, without changing the
  original `contains` and `depends_on` directions; the exact published
  sample comparison is not population inference.
- **NOAA evidence ID:** directly locates the recorded annual aggregate
  evidence and its claim; the source is published annual means, not new
  measurement replication.

## Human Explorer

Serve the repository locally with `python -m http.server 8039 --bind 127.0.0.1`,
open [Source Impact](../../web/source-impact.html) at
`http://127.0.0.1:8039/web/source-impact.html`, or choose a node in the
Knowledge Graph and click **Discover source impact**. The browser checks
all five exact registry files before exposing results; altered or missing
files give an unavailable state, not unverified relationships.
The page does not fetch remote research URLs. Source links are user-driven.

The controls support exact entity ID, discovery/claim ID, unique evidence
ID or exact URL, context depth 0–4, and up to 500 incident edge
expansions. Depth zero returns direct match seeds without neighborhood
traversal. An exact URL may match a canonical entity URL, a relation's
source list or a claim evidence record; these separate matches are
explicit in the output, and their recorded endpoints become seeds.
Download the machine-readable result directly from the page.

## Agent/CLI

From repository root:

```sh
python scripts/source_impact.py entity artifact-exp019-replay
python scripts/source_impact.py entity paper-wu-peng-binary-matmul-lower-bounds-2026 --hops 2
python scripts/source_impact.py evidence ev-noaa-annual --hops 0
python scripts/source_impact.py claim noaa-marine-co2-decade-contrast
python scripts/source_impact.py entity artifact-exp019-replay --max-expansions 1
```

The stable result format is `LIBRARY-SOURCE-IMPACT/0.1`. Exact ASCII
IDs/URLs are required, not substring or normalized URL matching. This
profile is intentionally tied to its reviewed registry snapshot: a
different snapshot fails closed and needs a separately reviewed profile.
No match is explicit, truncation is explicit, and the original graph
and claim APIs are unchanged. Connected claim cards expose the full
registered claim, scope, assessment, evidence and limitations; no
statement gains scientific or canonical approval through discovery.
