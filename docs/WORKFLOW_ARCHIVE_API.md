# Separate read-only workflow archive API 0.1

This optional local static interface exposes the two exact reviewed
[mixed workflow archive packets](../experiments/mixed-workflow/README.md).
It does not replace or change the v0.1–v0.3 claim-dossier APIs, the individual
research packets, or the actual AXIOM verification CLI.

## Build and serve

```sh
parent=$(mktemp -d)
python scripts/build_workflow_export.py "$parent/workflow-api"
python -m http.server 8766 --bind 127.0.0.1 --directory "$parent/workflow-api"
```

The exact output comprises three JSON bodies:

| Path under workflow/v0.1 | SHA-256 |
|---|---|
| index.json | `a2eb18a9315fda90209c45d4436a3630599545d33ef8ff4f6c388f04daae13f4` |
| packets/complete.json | `f0edf52f118487563d42cc7fbeacdbb1d0937a913870bd55b6baf9d463849d5b` |
| packets/blocked.json | `b4d78f41a90eced673163d347b16e0026bbdd93e80f4ff5767f91b84259dd9f9` |

The index format is `LIBRARY-WORKFLOW-ARCHIVE-INDEX/0.1`, with exactly two
variant rows: fixed variant, relative path, byte size and SHA-256; archived
plan status, counts and per-decision counts; and Library claim context IDs.
The index and its variant packets explicitly declare no canonical promotion
or scientific truth. Complete is six executed (four ACCEPTED, two expected
synthetic REJECTED); blocked is five executed (three ACCEPTED, two expected
synthetic REJECTED) and a deliberate NOT_RUN with no envelope. The separate
packet format remains `LIBRARY-MIXED-WORKFLOW-PACKET/0.1`.

## Verify exact archive bytes without replay

With a separately trusted matching Library checkout and an independently
reviewed index pin:

```sh
PIN=a2eb18a9315fda90209c45d4436a3630599545d33ef8ff4f6c388f04daae13f4
python scripts/fetch_workflow_export.py http://127.0.0.1:8766/workflow/v0.1/index.json --index-sha256 "$PIN"
python scripts/fetch_workflow_export.py http://127.0.0.1:8766/workflow/v0.1/index.json --index-sha256 "$PIN" --variant complete
python scripts/fetch_workflow_export.py http://127.0.0.1:8766/workflow/v0.1/index.json --index-sha256 "$PIN" --variant blocked
```

The client permits the explicit version/URL and exact variants only. HTTPS
or explicit loopback HTTP, no redirects, response media type JSON, bounded
index (64 KiB) and packet (1 MiB) reads. It compares exact canonical index
bytes to the matching trusted local catalog and exact packet bytes to the
trusted local archive, not solely a server-selected digest. Received JSON
is not parsed; no paths or backends are selected from it. A modified,
repinned, missing/oversized/malformed body, inconsistent status/size/path or
wrong local archive fails closed. Historical index pins do not authorize a
changed local checkout.

Fetching is not AXIOM execution, source measurement replication,
scientific proof, a scientific dependency between datasets, or canonical
admission. To actually reexecute the reviewed workflow, use the separate
[local replay and independent packet pin instructions](../experiments/mixed-workflow/README.md).
No public hosting or mutation endpoint is enabled.

## Human inspection

Open `/web/workflows.html` on the normal local Explorer server. It validates
the exact generated summary, all eight outer archived bodies and 18
underlying case artifact bodies via Web Crypto before showing statuses.
This checks file bytes only, not a workflow run. If anything is unavailable
or changed the view displays no inferred status. It preserves exact
source/design/manifest digests and the deliberate NOT_RUN blocker.

Regression: `python tests/test_workflow_export_api.py` performs actual
loopback HTTP retrieval of both packets and repinned path/status/count,
malformed/oversized/missing body and redirect negatives. The CI browser
test checks exact decisions, source navigation, keyboard focus, mobile
width and unavailable archive behavior.
