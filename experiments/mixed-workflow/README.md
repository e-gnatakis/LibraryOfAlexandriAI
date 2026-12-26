# Mixed NOAA–Palmer workflow receipts

This archive connects the two reviewed Library arithmetic experiments to the
actual AXIOM 0.6 dependency-plan receipt workflow. It does **not** make a
scientific connection between the two independent datasets.

| Reviewed variant | Actual replay | Recorded decisions | Plan exit |
|---|---|---|---:|
| [Complete](complete/packet.json) | 6 executed, 0 NOT_RUN | 4 ACCEPTED, 2 synthetic REJECTED | 0 |
| [Deliberately blocked](blocked/packet.json) | 5 executed, 1 NOT_RUN | 3 ACCEPTED, 2 synthetic REJECTED, 1 NOT_RUN | 1 |

The blocked routing control requires the synthetic Gentoo negative case
to be ACCEPTED, but it is correctly REJECTED. The final Gentoo positive
assertion is therefore **NOT_RUN**, with the original prerequisite and
no envelope. This deliberately false verification-workflow prerequisite
is not a scientific dependency, a new rejected scientific claim or a
failure that should be hidden. A consistent receipt does not imply all
steps executed.

## Reviewed source mapping

The fixed six cases are mapped independently to the
[NOAA finite archive](../finite-noaa/README.md) (2 cases) and
[Palmer rational archive](../rational-palmer/README.md) (4 cases).
The local source mapping re-derives the exact frozen assertions from the
pinned annual NOAA source and the pinned Palmer raw complete-case sample
sums and counts. Each planned assertion, record and report digest must
match the previously reviewed archive. All portable CVRs validate under
the Library schema and fail canonical binding and backend admission.

The data contexts remain **separate**:
- NOAA checks exact annual mean arithmetic on published processed CO₂
  data; it does not rerun original measurements.
- Palmer checks exact observed sample body-mass mean arithmetic, not
  population, causal or field replication claims.
- AXIOM-local case IDs do not become canonical claim IDs. There are zero
  canonical records, no new graph edges and no inferred scientific proof.

## Producer and independent archive pins

Clean AXIOM revision
[25867260c04a4632bc97e950b706eb8e90d5b848](https://github.com/e-gnatakis/AXIOM/commit/25867260c04a4632bc97e950b706eb8e90d5b848),
tree `f05a262275127a904bd5b0fc701616c6d39bcae6`, with plan and receipt
schema SHA-256:

- Plan 0.6: `f41533e99180c7daf1cb203120e20329ccbc94b40eb74c9ea045a264f77a70f4`
- Receipt 0.1: `9cb4ef54a6d3d40a20d7ff48362db822ac1691dd7bd30a6e4f3c3d75bd08922b`

The upstream exact plans from its
[reviewed receipt documentation](https://github.com/e-gnatakis/AXIOM/blob/25867260c04a4632bc97e950b706eb8e90d5b848/docs/PLAN_RECEIPT_0.1.md)
were copied; the report and receipt bodies were actually generated from
the owned Library archive checkout and matched the separately recorded
upstream hashes:

| Variant | Plan SHA-256 | Report SHA-256 | Receipt SHA-256 |
|---|---|---|---|
| Complete | `8b77b870b8d68cf4036d0505c3e4d14cc5530100aa0385feaceecb982e1b5743` | `b78b524a788addc178189716d94202f0c0dc4ff4ad465d44ea423a845f820e90` | `a56dbc3a73da1e0ed73e07dc745a32fcb2c20c9a62eef1a2db7e5deba8e468c2` |
| Blocked | `ac71b5d30051add36e7fd33e6bd0b62f0d492c9357f89cccd086064594aaf599` | `15ba391e3b3513d88ade53ce84d691870370d10853804584ab6d97940a56901c` | `610f130fd7c88cd9e5b291a48ba7fa979341829b9e2f277ac78197dfef5eefbe` |

## Discover, export and actually verify

```sh
python scripts/mixed_workflow_catalog.py list
python scripts/mixed_workflow_catalog.py export complete > /tmp/complete.json
python scripts/mixed_workflow_catalog.py export blocked > /tmp/blocked.json
```

These commands check the fixed local source mapping and transport the
archived plan/report/receipt bodies, but **do not execute AXIOM**. The
catalog's locally generated hashes are not independent trust. The packet
format `LIBRARY-MIXED-WORKFLOW-PACKET/0.1` contains three transport
artifact bodies and six case mappings. It is not a copy of the complete
research datasets or an importable arbitrary archive. Use the existing
[research packets](../../examples/research_packets/README.md) for source
and individual CVR bodies.

Actual verification requires an independently trusted packet pin and clean
exact AXIOM checkout, normal validation dependencies, and matching local
Library archive files:

```sh
git clone https://github.com/e-gnatakis/AXIOM.git /tmp/axiom-workflow
git -C /tmp/axiom-workflow checkout --detach 25867260c04a4632bc97e950b706eb8e90d5b848
python scripts/mixed_workflow_catalog.py verify complete experiments/mixed-workflow/complete/packet.json \
  --packet-sha256 f0edf52f118487563d42cc7fbeacdbb1d0937a913870bd55b6baf9d463849d5b \
  --axiom-source /tmp/axiom-workflow
python scripts/mixed_workflow_catalog.py verify blocked experiments/mixed-workflow/blocked/packet.json \
  --packet-sha256 b4d78f41a90eced673163d347b16e0026bbdd93e80f4ff5767f91b84259dd9f9 \
  --axiom-source /tmp/axiom-workflow
```

Packet sizes: 50,631 bytes complete; 47,716 bytes blocked. The verifier
reads only the selected regular bounded packet (≤1 MiB), compares exact
bytes to the regenerated local archive packet, verifies the clean backend
revision/tree and pins, and invokes actual AXIOM receipt verification with
fixed local paths. It never parses or trusts received packet paths,
configurations, backend selections or self-described digests. Both positive
and expected negative outcomes are rerun; the blocked case is not. A
missing/wrong/dirty backend, incorrect pin or altered packet fails.
The verification result preserves the actual underlying plan exit code
and counts (the outer verification command exits 0 for both consistent
variants). It does not authenticate producer identity or authorize any
canonical promotion.

Tests:

```sh
python tests/test_mixed_workflow_catalog.py
python examples/integrated_demo/test_mixed_workflow_receipt.py --axiom-source /tmp/axiom-workflow
```

The first verifies exact archived transport/source bindings, repinned
status/count/path/report/receipt/canonical changes and missing backend.
The second performs actual AXIOM replay of both variants. Listing and
export alone cannot count as replay.
