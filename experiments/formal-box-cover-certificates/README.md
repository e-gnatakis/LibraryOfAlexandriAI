# Independent certificates for exact bivariate box evidence

The [original fixed bivariate demonstration](../formal-box-cover/README.md)
already established the product-square tensor cover using the direct endpoint
formula and an exact AXIOM producer. Here the independent AXIOM certificate
verifier checks the original polynomial by separately expanding an integer
common-denominator polynomial, computing each monomial's direct Bernstein
vector along each axis and summing the tensor products. It reconstructs
the exact box endpoints from each leaf's path, checks all branches, and
checks the entire nonnegative cover. No finite-grid extrapolation.

| Statement on [0,1] × [−1,1] | Independently verified outcome | Evidence |
| --- | --- | --- |
| (4x−1)²(2y+1)² ≥ 0 | CERTIFICATE_VALID / ACCEPTED, 11 leaves, 18,136 integer operations | [certificate](product-square/certificate.json), [verification](product-square/verification.json) |
| (4x−1)²(2y+1)²−1/4 ≥ 0 | CERTIFICATE_VALID / REJECTED, x=1/4,y=0 gives −1/4, 1,702 integer operations | [certificate](false-negative/certificate.json), [verification](false-negative/verification.json) |
| (3x−1)²(2y+1)² ≥ 0 | INCONCLUSIVE, creation exit 1, no certificate | [creation result](non-dyadic-root/creation.json) |

The last inequality is known true, but the bounded method did not prove
it. The rejected certificate validates an actual refutation of the altered
inequality, not a proof of nonnegativity. Six altered or repinned inputs were
rejected; another genuine negative witness, x=1/2,y=−1/2, correctly verifies
a refutation. These are established formal inequalities, not scientific
discoveries, and no portable CVR or canonical record was issued.

## Inspect or independently replay

The [association](association.json) links exact original assertion and
report pins and new certificate/verification file pins. From Library root:

```sh
python scripts/formal_box_certificates.py export
```

This checks reviewed local archive bytes and the original independent
direct endpoint oracle; it does not rerun AXIOM. Actual replay requires
a separately obtained clean checkout of AXIOM commit
[f75fc2f1754dacf6502a4b3e24033d2991bdcf76](https://github.com/e-gnatakis/AXIOM/tree/f75fc2f1754dacf6502a4b3e24033d2991bdcf76)
and independently known association digest:

```sh
python scripts/formal_box_certificates.py verify --association-sha256 aa3fc62b3e6a0fc07b0d191c99ae807d89ef243a82aeeb4c0c51b4eb9445aa8a --axiom-source /path/to/axiom
```

Expected ACTUAL_REPLAY_CONSISTENT, creation exit 0/0/1, independent
verification only for the first two cases. Source revision/tree and both
schemas are pinned. The original demonstration, graph, APIs and
canonical registry are unchanged; source/producer identity is not
authenticated.
