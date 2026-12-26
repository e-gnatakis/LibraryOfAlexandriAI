# Portable formal CVRs for the classical Sophie Germain demonstration

This archive adds actual portable AXIOM common verification records (CVRs)
to the separately established [formal algebra demonstration](../formal-sophie-germain/README.md).
It does not add a scientific discovery or canonical verification record.

The identity is an established formal polynomial equality over Q[x,y]:
x⁴ + 4y⁴ = (x² − 2xy + 2y²)(x² + 2xy + 2y²).
A deliberate change of one y² coefficient from 2 to 3 is false; the exact
counterexample x=0, y=1 gives 4 versus 6. The third, true x⁹=x⁹ example
exceeds the bounded checker and issues no certificate **and no CVR**.

| Case | AXIOM-local claim ID | Portable actual recorded status |
|---|---|---|
| Identity | library-sophie-germain-identity | ACCEPTED |
| Deliberately false | library-sophie-germain-false-control | REJECTED |

Each four-file portable archive preserves the exact original pre-frozen
assertion and #44 certificate and the exact #44 independent verifier report,
plus a newly exported timestamped CVR. The formal_proof method concerns
the precise submitted polynomial statement; REJECTED records a refutation,
not a successfully established identity. Both archives validate against
the AXIOM common CVR schema and the Library portable schema.
Both explicitly fail Library canonical claim binding and the current
canonical backend-admission policy. Claim IDs are AXIOM-local, not existing
Library canonical claim identities. Canonical verification count remains zero.

## Exact provenance and records

Pinned [AXIOM #45 merged revision](https://github.com/e-gnatakis/AXIOM/commit/c4c32a6b171cc405500964e53735e5f5953860ba)
`c4c32a6b171cc405500964e53735e5f5953860ba`, tree
`bd537e40fdc0610a38a68e2da23711246058ca2e`.
Its [portable formal record contract](https://github.com/e-gnatakis/AXIOM/blob/c4c32a6b171cc405500964e53735e5f5953860ba/docs/POLYNOMIAL_IDENTITY_RECORD_0.1.md)
uses the unchanged common CVR schema. Exact SHA-256 pins:

- Assertion schema: `90570c13b8f23206efb35671e95f3d021575b8513a6598793356777fa5a3beb2`
- Certificate schema: `a32cf479c230963f7e0ec8d3c9d5f280ba2aebe33538b7cbf49e4699bdffa4cb`
- AXIOM CVR schema: `a7460f4a781caa37b77a34f0395c0dc0be32fb5b198b7e60ac272d163f352e4b`
- Library CVR schema: `2f85bb8e9fa5c19d5e32d321fdbfcf9490c0d943179a864d7da857a5d0dba705`

Actual exported record and independent recheck bytes:

| Case | CVR record SHA-256 | Recheck SHA-256 |
|---|---|---|
| [Identity](identity/record.json) | `214894523d7caef474b659417c56ef6c0e09f245620a46c137120859f314204d` | `ce2f1d3555755172a7c13da8f90cf986c5555c24d55fa9d8bcf0e5f693769c8a` |
| [False control](false-control/record.json) | `80a4493e83602c90081f3525255bd69e7ba9ad2fdedfca8d2f8ca08f7de6e99f` | `c584c113423338991786c03a1f5d8c9bff0cd64b910e241f9dee974c5220679e` |

The actual independent report bytes match the original #44 report pins:
identity `9ad7f706a6a1dee51e7d9156fb5d687bfee49dd494c1656de10244637e8a749e`,
false control `cbff872b3e3e197e4bb3b0a177c3e77364ccb0b8f8ffab22fc954ba9e8d71032`.
Declared record time and producer revision are preserved but not authenticated.
A newly valid export could carry distinct timestamps and record ID; it is
not the same preserved archive. The current record pin is independently
reviewed, not learned from incoming record contents.

## Inspect or actually recheck

[Machine-readable association](association.json), exact SHA-256
`031bbcb5d06a87bc5351073331c99b97a939fb961dc7758f2c29a210105ed882`.

```sh
python scripts/formal_sophie_germain_cvr.py export
git clone https://github.com/e-gnatakis/AXIOM.git /tmp/axiom-formal-cvr
git -C /tmp/axiom-formal-cvr checkout --detach c4c32a6b171cc405500964e53735e5f5953860ba
python scripts/formal_sophie_germain_cvr.py verify \
  --association-sha256 031bbcb5d06a87bc5351073331c99b97a939fb961dc7758f2c29a210105ed882 \
  --axiom-source /tmp/axiom-formal-cvr
```

Export checks fixed archive bytes and the original formal demonstration,
but does not run AXIOM. Verify uses an independently trusted association
pin and exact clean #45 local backend, validates the portable schema and
canonical denial, and then actually reexecutes independent certificate
verification and CVR reconstruction. The exact archived recheck result
must match. The source revision and timestamps are declared metadata, not
identity authentication or proof of historical execution. No arbitrary
received path, backend or code is used.

```sh
python tests/test_formal_sophie_germain_cvr.py
python examples/integrated_demo/test_formal_sophie_germain_cvr_replay.py --axiom-source /tmp/axiom-formal-cvr
```

The latter checks actual recheck of both original formal records, repinned
coordinated forged certificate/report/CVR, altered report/CVR, fabricated
record trust metadata, mismatched declared source revision, impossible
timestamp order, and attempted export of the true resource nonproof as
an accepted CVR. All attacks fail without output/archive. The existing
scientific graph, prior research and workflow packets and claim API versions
are unchanged. No general theorem, empirical measurement, scientific
truth, canonical authority or provider authentication is claimed.
