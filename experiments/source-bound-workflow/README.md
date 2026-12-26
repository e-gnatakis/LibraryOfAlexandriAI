# Source-bound workflow evidence: mapping versus backend execution

This is a **separate** extension of the existing
[reviewed mixed workflow archive](../mixed-workflow/README.md), using actual
AXIOM #41 typed source-to-assertion mapping. The old #38 plan, receipt,
report and packet bytes remain unchanged.

| Archived variant | Source mappings matched | Backends executed | Backend NOT_RUN | Actual plan exit |
|---|---:|---:|---:|---:|
| [Complete](complete/packet.json) | 6 | 6 | 0 | 0 |
| [Deliberately blocked](blocked/packet.json) | 6 | 5 | 1 | 1 |

A mapping match means a reviewed typed claim specification and pinned source
compile exactly to its archived numerical assertion. A backend executed
decision means the numerical assertion was actually checked by its eligible
backend. The deliberately blocked Gentoo positive assertion maps correctly,
but its backend is **NOT_RUN** because the workflow gate requires ACCEPTED
from the synthetic negative control that correctly yielded REJECTED.

The two NOAA cases use published annual marine-surface aggregate values
(ten per decade), not raw field measurements; the four Palmer cases use
complete-case observed sample mean arithmetic, not population or causal
inference. The original source SHA-256, exact typed claim specifications
and compiled assertion hashes are preserved in both mapping reports.
Source mapping and backend status are not scientific proof, producer
identity authentication, canonical admission or a scientific dependency
between datasets. Both synthetic negative controls remain REJECTED.

## Exact archived producer and reports

AXIOM [#41 merged revision](https://github.com/e-gnatakis/AXIOM/commit/edf373eb7f90a143047f655361436a37d5c6374d)
`edf373eb7f90a143047f655361436a37d5c6374d`, tree
`a7718219132ea89243a5be16f1e672f768c226b1`. Its exact plan and
[typed mapping fixture contract](https://github.com/e-gnatakis/AXIOM/blob/edf373eb7f90a143047f655361436a37d5c6374d/docs/SOURCE_BOUND_PLAN_0.1.md)
were independently pinned. Six original claim specs are retained under
`claims/examples/library-plans/`, bound to the exact source SHA-256 and
assertion bytes. Both actual local reports matched the independently
recorded AXIOM hashes:

| Variant | Binding SHA-256 | Source report SHA-256 | Original #38 plan report SHA-256 |
|---|---|---|---|
| Complete | `5a9797d81f184d3478b41132e26e4f7305a6ccb0d34f788f27047db95243deef` | `1554c9243416ddc23f9421e5ce3aced7e6994579e080ed9e77696eed556867c5` | `b78b524a788addc178189716d94202f0c0dc4ff4ad465d44ea423a845f820e90` |
| Blocked | `5369016d5774c2a457b4454e99dba15e3cd0124911a886d54068939aa540abd4` | `216734f2295d94e287e11731a9701f43f0a93e44b1cffc4b41047a13cf13e141` | `15ba391e3b3513d88ade53ce84d691870370d10853804584ab6d97940a56901c` |

The verifier checks binding schema 0.1, plan schema 0.6 and both exact
mapping schemas against the pinned backend checkout. Independently
rederived Library designs validate each source mapping's exact assertion,
means/sums/counts, portable CVR identities and canonical denial. The
original plan report is compared as both exact pinned digest and parsed
content, retaining the old archived decision distribution.

## Archive discovery and actual replay

```sh
python scripts/source_bound_workflow.py list
python scripts/source_bound_workflow.py export complete > /tmp/complete-source.json
python scripts/source_bound_workflow.py export blocked > /tmp/blocked-source.json
```

The catalog and export check local pinned archive and source design bytes,
but do **not** run AXIOM. The separate packet format
`LIBRARY-SOURCE-BOUND-WORKFLOW/0.1` transports 9 exact artifact bodies:
the original plan, binding manifest, source report, and six typed claim
specs. Underlying datasets and case CVRs remain in the owned Library
checkout. This is not arbitrary bundle intake.

```sh
git clone https://github.com/e-gnatakis/AXIOM.git /tmp/axiom-source-workflow
git -C /tmp/axiom-source-workflow checkout --detach edf373eb7f90a143047f655361436a37d5c6374d
python scripts/source_bound_workflow.py verify complete experiments/source-bound-workflow/complete/packet.json \
  --packet-sha256 72a8e571740d9d78619d5d0986dfcbae62162fadadd1f6deaa74fe361be1adb6 \
  --axiom-source /tmp/axiom-source-workflow
python scripts/source_bound_workflow.py verify blocked experiments/source-bound-workflow/blocked/packet.json \
  --packet-sha256 5bf5104a92f7f36643aef3daa0855750e4ead612de493026a7f5856deb7b47c1 \
  --axiom-source /tmp/axiom-source-workflow
```

Packet sizes: 55,901 bytes complete, 53,673 blocked. The verifier takes an
independently trusted packet digest and the exact clean #41 local backend.
It compares the bounded incoming regular packet (≤1 MiB) to locally
regenerated reviewed bytes before execution; it does not parse or follow
any received paths, claims or backend configuration. AXIOM actual
`--compare-report` runs all source mappings and eligible backends, and its
exact output bytes must match the pinned archived report, with original
exit 0/1 preserved in the outer verification result. A consistent blocked
report is not a successful execution of the blocked backend.

For human inspection, open the independent local
[Source mapping archive](../../web/source-bound.html) from Workflow
Archive. This pinned view verifies fixed source/claim/assertion/report
bytes but does not execute source mapping or backends. Missing or altered
bytes yield unavailable, not inferred mapping/backend status.

Regression commands:

```sh
python tests/test_source_bound_workflow.py
python examples/integrated_demo/test_source_bound_workflow_replay.py --axiom-source /tmp/axiom-source-workflow
```

The first covers exact archived body and source bindings, repinned false
mapping/backend/claim/path/count/authority, missing backend and local
binding/report changes. The second executes actual #41 complete and blocked
variants with all six mappings, six/five executed backends and exit 0/1.
