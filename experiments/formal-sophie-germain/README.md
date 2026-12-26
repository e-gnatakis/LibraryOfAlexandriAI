# Formal algebra demonstration: the Sophie Germain identity

This is an established elementary algebra identity, **not a novel discovery**
or a scientific claim about the physical world. It is included separately
from the scientific registry, as a concrete formal-verification example.

For formal variables x, y over the rational polynomial ring Q[x,y]:

```text
x⁴ + 4y⁴ = (x² − 2xy + 2y²)(x² + 2xy + 2y²)
```

A direct elementary derivation uses the difference of squares:

```text
(x² + 2y²)² − (2xy)²
= x⁴ + 4x²y² + 4y⁴ − 4x²y²
= x⁴ + 4y⁴.
```

Thus equality is formal, not an extrapolation from finitely many sampled
assignments. The design is our original explicit encoding of this classical
identity; no external paper, recording, or computational proof is copied.

## Three independently frozen cases

The [design](design.json) (SHA-256
`4dbcd105f7343271cb12de803602857945e1da632902434eb7fd555795615c0b`)
and all three exact typed assertion ASTs and hand-derived coefficient maps
were committed before running the backend.

| Case | Expected and observed result | Certificate |
|---|---|---|
| [Identity](identity-assertion.json) | ACCEPTED, formal coefficient difference zero | Issued; independent certificate valid |
| [False control](false-control-assertion.json) | REJECTED, differs by −x²y² + 2xy³ − 2y⁴ | Issued; independent certificate valid as refutation |
| [Resource nonproof](resource-nonproof-assertion.json) | INCONCLUSIVE, degree_limit | **Not issued** |

The false control changes the second factor's coefficient of y² from 2
to 3. Its right-hand side expands to x⁴ + x²y² − 2xy³ + 6y⁴.
The actual witness is x=0, y=1: left 4, right 6. This is a deliberately
false equality. The independent alternative genuine witness x=1, y=1
also refutes it (left 5, right 6). A valid certificate of rejection is
not proof that the stated equality holds.

The resource control encodes the true identity x⁹=x⁹ as x⁸·x on both
sides. The implementation's intermediate degree cap is eight, so the
checker returns INCONCLUSIVE with no certificate and creation exit 1.
No conclusion about the identity is established by that run. It is
neither a counterexample nor a substitute for proof.

## Actual independent certificate evidence

The actual producer and verifier were the clean AXIOM
[#44 merged revision](https://github.com/e-gnatakis/AXIOM/commit/63375f704a2fd1aada98b216b22aa1dcd1fd1494)
`63375f704a2fd1aada98b216b22aa1dcd1fd1494`, tree
`2df226f1c8d9f2e48aea587867a57038a3c49bd3`.
The [certificate contract](https://github.com/e-gnatakis/AXIOM/blob/63375f704a2fd1aada98b216b22aa1dcd1fd1494/docs/POLYNOMIAL_IDENTITY_CERTIFICATE_0.1.md)
uses independently implemented coefficient expansion and verification
(the common-denominator integer implementation does not call the
producer's Fraction normalization or direct witness evaluator; both share
syntax validation).

- [Identity certificate](identity/certificate.json), SHA-256
  `65c516626e7f4e402ae4d15c296bff687211accce65728cec9eb847f3942602a`.
  [Independent result](identity/verification.json): CERTIFICATE_VALID,
  ACCEPTED, 218 integer operations.
- [False-control certificate](false-control/certificate.json), SHA-256
  `2bf4becf006b5a65be68816a1dfcc0ae32477ec4f607b1485991b693c419e602`.
  [Independent result](false-control/verification.json): CERTIFICATE_VALID,
  REJECTED, 362 integer operations.
- [Resource report](resource-nonproof/creation.json), SHA-256
  `987912cb8f1b9da0c3d4e3f23ff037b31348f77082e0b33eea320213e32c9aa5`.
  Explicit no certificate.

The certificate coefficient maps were also compared to the independently
hand-derived frozen maps in this Library example, with exact omitted
zero-power normalization, and the actual false-control witness evaluated
directly from the two explicit polynomials. There is no new empirical
verification, novel theorem, general proof assistant, independent provider
identity authentication, or canonical Library verification record.

## Reproduce

[Machine-readable demonstration](demonstration.json), exact SHA-256:
`f9f09ecec43634c6f03e0a7550100996e5f96837cf6ffcba6e5f25975260a5d7`.

```sh
python scripts/formal_sophie_germain.py export
git clone https://github.com/e-gnatakis/AXIOM.git /tmp/axiom-formal
git -C /tmp/axiom-formal checkout --detach 63375f704a2fd1aada98b216b22aa1dcd1fd1494
python scripts/formal_sophie_germain.py verify \
  --demonstration-sha256 f9f09ecec43634c6f03e0a7550100996e5f96837cf6ffcba6e5f25975260a5d7 \
  --axiom-source /tmp/axiom-formal
```

Export is archive inspection only. Verify checks an independently supplied
demonstration pin, the exact clean AXIOM revision/tree and assertion and
certificate schema pins, and actually reexecutes certificate production
and independent verification. Exact archived result bytes must match.
The expected resource case retains creation exit 1 and no certificate.
It does not interpret received paths or execute transmitted code.

```sh
python tests/test_formal_sophie_germain.py
python examples/integrated_demo/test_formal_sophie_germain_replay.py --axiom-source /tmp/axiom-formal
```

Actual integration exercises forged and independently repinned coefficient
and witness rejection, acceptance of a second valid refutation witness,
and rejection of an attempted resource-nonproof-as-certificate. The archive
pin remains a separate byte-identity boundary even when another genuine
certificate is possible. No scientific registry, graph edge, prior packet
or API version is changed.

## Separate portable formal records

The [portable formal CVR transfer](../formal-sophie-germain-cvr/README.md)
exports and independently rechecks the two accepted/rejected certificate
cases using exact AXIOM #45. The resource nonproof is not exportable as a
formal CVR. The original demonstration and certificates are unchanged.
These records remain AXIOM-local and noncanonical.
