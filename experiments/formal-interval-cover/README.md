# Formal whole-interval nonnegativity: a shifted square

This is an established elementary inequality demonstration, **not a new
scientific discovery**. It compares exact sufficient proof, concrete
refutation and explicit bounded nonproof on the entire closed interval
[0,1]. It is not finite-grid sampling or a proof inferred from samples.

```text
(4x−1)² ≥ 0 for every x in [0,1].
```

It is true because it is a square. The independently frozen demonstration
also shows how an exact computational proof can certify every point of the
interval using a Bernstein cover. The [design](design.json), ASTs, hand
coefficients and expected witness were committed before execution
(SHA-256 `97f3ea1feeca8fb4b8099a873f27582eb8ff0a81f4bdba959ea60420272c4d21`).

## Sufficient proof on the whole interval

For the squared polynomial (kx−1)² on [a,b], let A=ka−1 and B=kb−1.
Substitute x=a+(b−a)t for t in [0,1]. The degree-two Bernstein coefficients
are exactly [A², AB, B²]. The basis functions (1−t)², 2t(1−t), t²
are nonnegative and sum to one on the whole interval. Nonnegative
coefficients therefore suffice to prove the polynomial nonnegative on
that subinterval, including endpoints. A negative coefficient alone does
not imply a negative polynomial value.

The initial coefficients for (4x−1)² on [0,1] are [1,−3,9], so they do
not directly certify. Exact subdivision gives:

| Closed subinterval | Hand-derived coefficients |
|---|---|
| [0, 1/4] | [1, 0, 0] |
| [1/4, 1/2] | [0, 0, 1] |
| [1/2, 1] | [1, 3, 9] |

All three leaves are certified and form a gap-free cover. The actual
independent certificate verifier matches all three exact coefficient
vectors and validates the whole closed interval.

## Explicit controls

| Case | Actual outcome | Evidence |
|---|---|---|
| [Quarter-root square](quarter-root-square-assertion.json) | ACCEPTED | 3 certified leaves; independent certificate valid |
| [False negative control](false-negative-assertion.json) | REJECTED | Exact x=1/4 yields −1/4; independent certificate valid as refutation |
| [Known-true non-dyadic root](non-dyadic-root-assertion.json) | INCONCLUSIVE | 7 leaves: 6 certified, 1 unresolved; no certificate |

The false control subtracts 1/4 from the square. A second genuine exact
witness x=3/16 yields −3/16 and also independently refutes it. A negative
witness, not a negative Bernstein coefficient, establishes rejection.

The non-dyadic root polynomial (3x−1)² is known true, but root 1/3 is
strictly inside [21/64,11/32] at depth six. Its Bernstein coefficients
there are [1/4096, −1/2048, 1/1024]; the sufficient coefficient test
cannot certify that leaf. The exact partition covers [0,1], but a complete
partition is **not a complete proof when a leaf is unresolved**. No actual
negative point was found. The checker returns INCONCLUSIVE; certificate
creation exits 1 with no certificate. This is a conservative implementation
limit, not a false rejection of the inequality.

## Pinned actual producer and independent certificate verifier

- Actual interval producer AXIOM [#46](https://github.com/e-gnatakis/AXIOM/commit/5fe572c19b43e614fbcb058559d7f5d462ee5f62),
  tree `1a970a3fc688d159015b21380a9e6c93f621feb5`.
- Actual independent certificate AXIOM [#47](https://github.com/e-gnatakis/AXIOM/commit/292c5d5449aa3438758250264987e7bdb14107b8),
  tree `fcf6e10daf80d3fa671d1242fb534fc1d35c00ad`.
- Assertion schema SHA-256 `ede1a57b7da8d7cf8d4736fb1fabdd2a4becb7d790c49a72da8cf9a498f0a9af`.
- Certificate schema SHA-256 `9cf041aa918c3a7e2dffbc58e0eb5567725d9f21747ff7743905683b54848f23`.

The #46 producer uses exact Fraction expansion and de Casteljau
subdivision. The #47 independent verifier uses integer common-denominator
expansion and direct per-leaf exact affine substitution/Bernstein
conversion, independently verifies the sorted dyadic cover and directly
evaluates a rational negative witness. Both share bounded syntax
validation. We also independently compare all accepted and unresolved
report leaves against the pre-frozen simple square formula above.

| Artifact | SHA-256 |
|---|---|
| [Accepted certificate](quarter-root-square/certificate.json) | `bdecaae31bcfb1d9d74f64f2bfa374bf427a5fb7c6b32100292dc3598e1333f2` |
| [Rejected certificate](false-negative/certificate.json) | `b9a4ef866dd0056b7393bec87cda5742d05531e6af18f8d1c8db3b542edf581d` |
| [Nonproof creation result](non-dyadic-root/creation.json) | `9b0c051c620d4d806afdd89b7d24015b946b719fcd463738fd151cd6421459f9` |

Independent integer verification returned CERTIFICATE_VALID / ACCEPTED,
803 integer operations; CERTIFICATE_VALID / REJECTED, 275 integer
operations. Valid refutation is not an accepted proof of the false
statement. No canonical record, new scientific result, or producer
authentication is claimed.

## Inspect or actually reproduce

[Machine-readable demonstration](demonstration.json), exact SHA-256
`2bfc24414eeb930ba67a30a0354058ab86adb86a4e5fc5a196e557e5ecfbb4ea`.

```sh
python scripts/formal_interval_cover.py export
git clone https://github.com/e-gnatakis/AXIOM.git /tmp/axiom-interval
git -C /tmp/axiom-interval checkout --detach 5fe572c19b43e614fbcb058559d7f5d462ee5f62
git clone https://github.com/e-gnatakis/AXIOM.git /tmp/axiom-interval-cert
git -C /tmp/axiom-interval-cert checkout --detach 292c5d5449aa3438758250264987e7bdb14107b8
python scripts/formal_interval_cover.py verify \
  --demonstration-sha256 2bfc24414eeb930ba67a30a0354058ab86adb86a4e5fc5a196e557e5ecfbb4ea \
  --producer-source /tmp/axiom-interval --certificate-source /tmp/axiom-interval-cert
```

Export checks fixed archive bytes and the independent hand-derived cover;
it does not execute AXIOM. Verify uses an independently pinned report and
exact clean backend revisions, executes both producer and certificate
creation/verification, and compares exact previously archived bytes.
No arbitrary received source path or code is followed.

```sh
python tests/test_formal_interval_cover.py
python examples/integrated_demo/test_formal_interval_cover_replay.py \
  --producer-source /tmp/axiom-interval --certificate-source /tmp/axiom-interval-cert
```

The actual integration rejects independently repinned gapped cover, false
leaf/root coefficient, false witness, and nonproof supplied as a certificate.
It also independently verifies a genuine alternative rational negative
witness without admitting it as a different original pinned archive.
Existing graph, registry, API and research/workflow packets are unchanged.
