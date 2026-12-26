# Palmer claim research packet

[Download the actual packet](palmer.json) (128,318 bytes).

- Format: `LIBRARY-CLAIM-RESEARCH-PACKET/0.1`
- Profile: `LIBRARY-PALMER-RESEARCH/0.1`
- Claim ID: `claim-palmer-penguin-sample-body-mass`
- Packet SHA-256: `3c69208b6bccae510ce8b732b79f50104259196b9c156a8156db28b5455dfeaa`

This is one portable research packet for an existing candidate claim, not a
general research intake service. It combines the current direct claim
dossier, actual three-edge report-to-dataset graph path (with original
provenance), and **18 separately pinned artifact bodies**: four raw/data
files (CC0 raw CSV and original upstream metadata, frozen data-analysis
design and exact calculation result) and 14 files from the reviewed
Palmer rational AXIOM archive (four assertion/report/CVR triplets, manifest
and replay result). Base64 is transport encoding, not encryption.

The three observed sample mean differences and synthetic negative control
remain explicitly bounded arithmetic. The packet recomputes only the known
local sample calculation (333/344 observations, 11 excluded), not the
original field measurements or AXIOM. Archived AXIOM outcomes are retained
without turning them into scientific or population-level proof. Canonical
verification remains zero. The 18 artifacts are **not 18 scientific
discoveries or independently verified findings**.

## Generate and verify

From the exact matching trusted Library checkout with normal CI requirements:

```sh
python scripts/claim_research_packet.py export claim-palmer-penguin-sample-body-mass > /tmp/palmer.json
python scripts/claim_research_packet.py verify claim-palmer-penguin-sample-body-mass /tmp/palmer.json \
  --packet-sha256 3c69208b6bccae510ce8b732b79f50104259196b9c156a8156db28b5455dfeaa
```

The digest is independently supplied. Preserve the exact Library revision
that supplies the packet; later legitimate changes to registry or generator
source bytes produce a different packet and require a new independently
reviewed pin. The verifier rejects historical packets when the local trusted
snapshot no longer matches even if the historical digest is correct.

The reference verifier reads only the caller-selected regular packet file
(maximum 1 MiB) and fixed local allowlisted sources (each artifact ≤128 KiB).
It never parses received JSON or follows received paths: after checking the
raw packet digest, it regenerates the canonical sorted compact JSON UTF-8
bytes (single trailing newline) from the matching local checkout and
requires exact byte equality. Thus renamed paths, altered content or flags,
duplicate JSON keys, malformed or pretty-printed JSON and repinned
fabrications are rejected. This is snapshot comparison, not independent
publisher authentication or hostile-code sandboxing. It does not import files
into the graph or execute received code.

Successful verification returns a machine-readable receipt binding exact
claim ID, packet SHA-256, packet byte size, 18 checked artifacts and
`local_descriptive_calculation_recomputed: true`, with explicit false
AXIOM replay, scientific truth and canonical authority flags. An agent may
transport the claim reference and exact packet digest in a protocol such as
NOEMA; no NOEMA dependency or implicit status inference is required here.

For actual AXIOM reexecution, follow the separate
[Palmer rational transfer replay](../../experiments/rational-palmer/README.md).
For the primary data attribution and analysis design, see
[Palmer source analysis](../../data/palmer-penguins/README.md). For explicit
graph path querying, see the [graph query CLI](../../docs/GRAPH_QUERY.md).

Regression: `python tests/test_claim_research_packet.py` reproduces the
exact packet, independently rechecks every contained artifact body, rejects
repinned graph/claim/source/record/path/authority changes, malformed and
oversized packets and a real changed local registry snapshot. It also
demonstrates acceptance with the valid later snapshot's own newly generated
digest, not reinterpretation of the earlier archived bytes.

## Two-profile research catalog and NOAA packet

The new catalog exposes two exact claim profiles without changing the prior
Palmer packet or CLI. `list` publishes local deterministic digest/size/profile
metadata and whether each checked-in example matches the current local
snapshot. **These generated digests are discovery metadata, not
independent trust or publisher authentication.**

```sh
python scripts/claim_research_catalog.py list
```

[Download the actual NOAA packet](noaa.json) (85,249 bytes).

- Format: `LIBRARY-CLAIM-RESEARCH-PACKET/0.1`
- Profile: `LIBRARY-NOAA-RESEARCH/0.1`
- Claim ID: `claim-noaa-marine-co2-decade-contrast`
- Packet SHA-256: `fd8198abd5eae1aba2f824f146602b156eacf566c990c838fb7aafb29230e2a6`

Its exact three-hop trail connects the derived report to the existing
candidate claim, pinned input artifact and published NOAA dataset.
The 13 original artifact bodies consist of the two published CSVs,
source attribution/CC0 documentation, exact descriptive result and frozen
finite assertion design (five), plus the eight reviewed finite integer
archive bodies. The official ERDDAP metadata links in the included source
attribution document identify CC0 1.0; the actual published CSV headers are
preserved. These are processed global marine-surface annual/monthly means,
not original field measurements.

The trusted local calculation is actually rerun: 20 annual published values
produce a 53.878 ppm contrast; 240 published monthly values independently
aggregated with equal monthly weights produce 53.87775 ppm. They are distinct
descriptive aggregations; the latter does not validate NOAA's aggregation
algorithm. The archived AXIOM accepted integer difference and synthetic
off-by-one rejected case are not executed or promoted by this packet. No new
causal, population or scientific proof claim is made.

```sh
python scripts/claim_research_catalog.py export claim-noaa-marine-co2-decade-contrast > /tmp/noaa.json
python scripts/claim_research_catalog.py verify claim-noaa-marine-co2-decade-contrast /tmp/noaa.json \
  --packet-sha256 fd8198abd5eae1aba2f824f146602b156eacf566c990c838fb7aafb29230e2a6
```

The same catalog commands also accept the exact Palmer ID and original
3c69208b… packet digest above, delegating to the unchanged prior verifier.
All other IDs are rejected; one profile cannot verify a packet of the other
profile even when its digest is supplied correctly. Both profile verifiers
require exact trusted matching local checkout and independently supplied
digest, 1 MiB packet cap, 128 KiB per artifact, and never follow a received
path or execute a received program. The existing historic snapshot
boundary remains: a valid previous digest does not bypass changes to local
registry/generator bytes.

For actual AXIOM execution see [NOAA finite transfer](../../experiments/finite-noaa/README.md).
Regression: `python tests/test_claim_research_catalog.py` reproduces both
exact examples, verifies all 13 NOAA artifact bytes and graph trail, rejects
wrong-profile and repinned altered source/graph/record/scope/path claims,
and checks real changed local registry snapshot mismatch.
