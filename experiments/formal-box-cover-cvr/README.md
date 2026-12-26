# Portable exact bivariate proof and refutation

These are actual portable Common Verification Records (CVR/0.1) generated
with clean AXIOM revision
[7b3d9dcdbccfd78732ff55f01a7a2122a0eec242](https://github.com/e-gnatakis/AXIOM/tree/7b3d9dcdbccfd78732ff55f01a7a2122a0eec242).
They preserve the original [frozen bivariate demonstration](../formal-box-cover/README.md)
and [independent certificates](../formal-box-cover-certificates/README.md)
byte for byte. The CVR adds exact artifact and schema bindings, declared
producer revision and timestamps; these declarations do not authenticate
the producer, identity, or historical time.

| Exact statement over [0,1] × [−1,1] | Outcome | Portable record |
| --- | --- | --- |
| (4x−1)²(2y+1)² ≥ 0 | ACCEPTED, complete exact 11-leaf tensor cover | [CVR](product-square/record.json) |
| (4x−1)²(2y+1)²−1/4 ≥ 0 | REJECTED, x=1/4,y=0 gives −1/4 | [CVR](false-negative/record.json) |
| (3x−1)²(2y+1)² ≥ 0 | INCONCLUSIVE at depth eight, known true but unresolved by bounded method | No certificate or CVR |

These demonstrate established elementary mathematics, not new scientific
discoveries or empirical verification. A counterexample rejects the
altered inequality, not the original. The Library validates the common
schema but explicitly denies canonical claim and backend admission.

## Inspect or actually replay

From Library root, export the [association](association.json), which
checks the reviewed local archive without executing the backend:

```sh
python scripts/formal_box_cvr.py export
```

With a separately obtained clean checkout of the exact reviewed AXIOM
commit and an independently known association digest, actually recheck
both certificates and reconstruct both historical CVRs:

```sh
python scripts/formal_box_cvr.py verify --association-sha256 8fe0d3ebf30d3b167942fa2a6c06cda37350e2cd67e208f1cffb0ca21526810f --axiom-source /path/to/axiom
```

Expected ACTUAL_RECHECK_CONSISTENT, ACCEPTED and REJECTED in that order.
Nonnegativity is established only for the first statement. The verifier
checks the exact source tree, three AXIOM schema pins, Library schema and
original evidence. No paths from an incoming record are followed.
An archive inspection is not a replay; this CLI runs an actual local
backend. The original demonstration, graph, APIs and canonical registry
remain unchanged. A differently timestamped genuine CVR would have a
different digest and is not the reviewed archive.
