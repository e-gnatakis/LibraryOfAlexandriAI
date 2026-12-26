# Portable whole-interval proof and refutation

These are actual portable Common Verification Records (CVR/0.1) generated
with the clean AXIOM revision
[e62487d1131d8d57eb6f4782ed351dfe4033c22d](https://github.com/e-gnatakis/AXIOM/tree/e62487d1131d8d57eb6f4782ed351dfe4033c22d)
from the [original interval demonstration](../formal-interval-cover/README.md).
The four-file exports retain the original assertion, certificate and
independently verified report **byte for byte**; the CVR adds the exact
artifact/schema bindings and a declared producer revision and timestamps.
Those declarations are not authenticated identities or historical proof.

| Exact statement over closed [0,1] | Outcome | Portable record |
| --- | --- | --- |
| (4x−1)² ≥ 0 | ACCEPTED, complete exact Bernstein cover | [CVR](quarter-root-square/record.json) |
| (4x−1)²−1/4 ≥ 0 | REJECTED, x=1/4 gives −1/4 | [CVR](false-negative/record.json) |
| (3x−1)² ≥ 0 | INCONCLUSIVE at depth six, known true but unresolved by this bounded method | No certificate or CVR |

These demonstrate established elementary mathematics, not new discoveries
or empirical verification. A counterexample rejects the altered
inequality; it is not a proof of nonnegativity. The Library validates the
common schema but explicitly denies canonical claim and backend admission.

## Inspect or actually replay

From Library root, export the [association](association.json), which
checks the reviewed local archive without executing the backend:

```sh
python scripts/formal_interval_cover_cvr.py export
```

With a separately obtained clean checkout of the exact reviewed AXIOM
commit and an independently known association digest, actually recheck
both certificates and reconstruct both CVRs:

```sh
python scripts/formal_interval_cover_cvr.py verify --association-sha256 ac6a8695934c0ebb619bf7f27293138fb61f419a643798729789cdb4b27d1ab0 --axiom-source /path/to/axiom
```

Expected outcome: ACTUAL_RECHECK_CONSISTENT, ACCEPTED and REJECTED in
that order; nonnegativity established only for the first statement.
The verifier checks exact source tree, three AXIOM schema pins, Library
schema, original evidence and local archive. It follows no received paths.
An archive inspection is not itself a replay; this CLI runs an actual
local backend. The registry remains unchanged and zero canonical CVRs.
