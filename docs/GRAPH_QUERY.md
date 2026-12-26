# Bounded directed evidence paths (0.1)

A claim, piece of code, paper or dataset can have several distinct sourced
relationships. A path is an ordered list of **already recorded** relations,
not a new relation or causal explanation. This read-only CLI complements
the browser's shortest-path view and the existing search/related/impact CLI.
It requires the normal Library validation dependencies.

## Follow real paths

```sh
python scripts/query_graph.py artifact-palmer-penguins-report dataset-palmer-penguins-raw \
  --predicate supports --predicate depends_on --predicate contains
```

The current graph returns three explicit edges: the report supports the
observed sample arithmetic claim; the claim depends on the pinned input
artifact; that artifact contains the raw dataset. The report does not
thereby establish scientific or population-level truth. Each edge includes
its recorded ID, predicate, basis, notes and source links.

The same EXP-019 replay artifact has two distinct comparison targets:

```sh
python scripts/query_graph.py artifact-exp019-replay claim-exp019-qmaps --predicate supports
python scripts/query_graph.py artifact-exp019-replay claim-exp019-correlations --predicate contradicts
```

These edges are not an overall verdict: one concerns exact keys/digests,
the other binary64 scalar equality, and the latter records unresolved
numerical cause. A `contradicts` filter only finds a recorded edge of that
type; the query does not adjudicate or newly identify contradictions.

A narrow AlphaTensor lower-bound source has a two-hop recorded path:

```sh
python scripts/query_graph.py paper-wu-peng-binary-matmul-lower-bounds-2026 \
  claim-alphatensor-4x4-f2-rank47 --json
```

The path preserves `proves_lower_bound_for` and
`constrains_lower_side_of_interval_for` separately. It does not construct
a transitive proof of global rank optimality.

## Exact selection and bounds

Use exact entity IDs, not fuzzy names or discovery aliases; use
`scripts/search_registry.py` or the Explorer to find these IDs.
Repeated `--predicate` values define a union of allowed predicates at
each hop, not a required ordered sequence. If no predicate is supplied,
all supported recorded types may be traversed. Traversal only follows
subject → object, never implicit reverse edges. The same source and
target ID gives a zero-hop path, not a relationship.

The deterministic breadth-first traversal returns simple paths (no repeated
nodes), shortest first, with relation-ID sorting as the tie-break.
Default caps are 4 hops, 20 returned paths and 5,000 edge expansions;
permitted limits are 1–6, 1–50 and 1–5,000 respectively. Each examined
outgoing edge counts as one expansion even when skipped because it would
repeat a node. Bounds limit search, not scientific scope.

- `found`: at least one path and traversal complete within supplied
  filters and hop bounds.
- `no_path_within_filters`: no path found within those constraints;
  does not establish that no relation exists elsewhere.
- `truncated`: an expansion cap stopped traversal or an additional
  matching path exceeded the output cap. May contain zero or more paths;
  do not interpret as exhaustive.

Unknown IDs, unknown predicates, bad limits and invalid graph sources fail
with nonzero exit; valid no-path and truncated results exit zero.
No network call, graph mutation, canonical admission or independent source
review is performed.

## Source integrity and machine-readable use

`--json` returns the complete original node and edge objects for each path,
query selectors, actual source SHA-256 values, status, bounds and limitation
flags. The local schema and graph records are validated, including unique
identities, endpoint typing and nonempty HTTP(S) provenance. Source hashes
identify the exact locally read bytes, not authenticated authorship or
independently validated scientific truth.

For an independently trusted checkout, optionally pin **all three**
input files. These are the exact graph bytes from #59 merge
`b998961056b34ccf9afee108f969b85a67f8dc0e`:

```sh
python scripts/query_graph.py artifact-palmer-penguins-report dataset-palmer-penguins-raw --json \
  --expect schema.json=cc0d772b6def8d4df43af83e27ebd2ef76ebc5fa0b4fb3663457725d73ea49f2 \
  --expect entities.json=2c6ce7c3a54939608ab6e2cd5ba1192c042bf360c1fae336d894a504e7ee0f7c \
  --expect relations.json=acbf0e2f1fc355f2552d31783c171bc1932ae147bfda6d058ceca9dde73464e1
```

Missing or changed expected pins fail closed; a later legitimate registry
revision may need a new independently reviewed pin set. Without expected
pins the output explicitly says they were not checked. Computing a digest
from untrusted received contents does not grant trust.

Local regression: `python tests/test_graph_query.py`. It covers actual
source paths, exact edge equality, filtered and reverse no-path results,
deterministic alternate paths, cycle and bound handling, pin mismatch and
repinned malformed relations. This CLI does not alter versioned API
exports or any graph relations.
