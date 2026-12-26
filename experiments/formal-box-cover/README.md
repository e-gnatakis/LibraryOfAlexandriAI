# Exact product-square demonstration on a closed rectangle

This is an established elementary inequality, not a new scientific discovery.
The fixed box is [0,1] × [−1,1]. For any subrectangle [a,b] × [c,d], write
A=ka−1, B=kb−1, C=2c+1, D=2d+1. The degree (2,2) Bernstein tensor for
(kx−1)²(2y+1)² is the outer product of [A²,AB,B²] and [C²,CD,D²].
Each basis function is nonnegative, and together they sum to one on the
entire closed subrectangle. Nonnegative coefficients therefore prove
nonnegativity everywhere, rather than only on a sampled grid.
A negative coefficient alone is not a negative evaluation.

The [frozen design](design.json) contains the expected complete dyadic
partition and exact coefficients computed directly from endpoints
before AXIOM was executed, at Library commit
[3f3b217](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/3f3b217da46b2d87b80f356160d3bfc3ca75d253).
The actual AXIOM producer uses a different power-to-Bernstein conversion
and midpoint subdivision. All reported coefficient matrices, boxes and
leaf classifications match the independent direct formula.

| Exact statement | Actual outcome | Evidence |
| --- | --- | --- |
| (4x−1)²(2y+1)² ≥ 0 | ACCEPTED, 11 certified leaves covering both axes | [report](product-square-report.json) |
| (4x−1)²(2y+1)²−1/4 ≥ 0 | REJECTED, x=1/4,y=0 gives −1/4 | [report](false-negative-report.json) |
| (3x−1)²(2y+1)² ≥ 0 | INCONCLUSIVE, 36 partition leaves, 16 unresolved at depth eight | [report](non-dyadic-root-report.json) |

The last inequality is known true, but the bounded method did not prove
it. A complete partition containing unresolved leaves is not a proof.
The false example has an actual rational negative witness; it is not a
claim that the original inequality is false. No independent portable
certificate or canonical CVR has been issued for this demonstration.

## Inspect and replay

From Library root, inspect the [machine-readable demonstration](demonstration.json)
and reproduce the direct endpoint comparison without running AXIOM:

```sh
python scripts/formal_box_cover.py export
```

Actual replay requires a clean checkout of AXIOM commit
[3318a6cb322136971e997c5514ec558b52e01c23](https://github.com/e-gnatakis/AXIOM/tree/3318a6cb322136971e997c5514ec558b52e01c23)
and the independently known demonstration digest:

```sh
python scripts/formal_box_cover.py verify --demonstration-sha256 ed5ec09f04245f69e624757b291cdcaf77be9fc0fd8f711596f26c64a9a93e4f --axiom-source /path/to/axiom
```

The actual replay checks the exact producer revision and tree, schema and
assertions, all three raw report bytes, and then compares the frozen direct
oracle again. It does not execute from received paths. The current scientific
graph, claim APIs and registry are unchanged; no canonical admission.
