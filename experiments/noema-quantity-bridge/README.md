# Two literal NOEMA reported quantities checked by AXIOM

This is a fixed reviewed, noncanonical association between two existing
Library claim contexts and exact reported numerical quantities. NOEMA
transports the authored declaration; AXIOM checks the normalized reported
field and compiles the corresponding exact typed assertion using pinned
local source bytes. No graph relationship, generic claim translator,
producer authentication, scientific proof or canonical admission is
created by these checks.

| Context | Exact reported quantity | Actual AXIOM scoped decision |
|---|---|---|
| [Palmer Adelie](palmer/normalized.json) | 49250/73 g, observed complete-case male minus female mean | ACCEPTED |
| [NOAA published annual means](noaa/normalized.json) | 26939/500 ppm = 53.878 ppm = 53878 millippm | ACCEPTED |

These are literal source-derived arithmetic statements. NOAA uses published
processed annual means, not field measurements, and this check is not the
distinct monthly aggregation. Palmer concerns observed complete Adelie
sample means, not a population or statistical significance result.
Both declarations are **reported** and mark uncertainty **not-stated**;
this is not zero uncertainty, and certainty refers to the reported field,
not physical truth. The two exact results do not establish that NOEMA is
better than JSON, English or another protocol.

## Exact provenance

- Palmer [declaration.sx](palmer/declaration.sx) is the original publicly
  authored [NOEMA #60 Palmer example](https://github.com/e-gnatakis/Noema/blob/8aedb8acb75c5f14256f22d388f7bb84249efcfd/experiments/discourse-02/examples/palmer-reported-quantity.sx),
  SHA-256 `b0e0be2ea8cc8c61ed738ff1f62acc56160453b4fc7ac31dc28647fdbcc18aa0`.
  It identifies the original Library report pinned at Library revision
  `1efe8a604721ebebbf52550a5b05a233077bb992`.
- NOAA [declaration.sx](noaa/declaration.sx) is separately authored in
  the reviewed [AXIOM #42 documentation](https://github.com/e-gnatakis/AXIOM/blob/eef9f8d103ac648abe369f669e1c176fb8cb068f/docs/NOEMA_QUANTITY_BRIDGE_0.1.md),
  SHA-256 `e63c7a77f399e695cee3c20e40a16c21955d58b23983c987bf7d0bf0a3d74e22`.
  It identifies the original Library report pinned at Library revision
  `316dc369c02c07de4a0d498aca473c4f4c714724`. It is not the original
  public NOEMA demo, nor an independent second agent interpretation.

The exact clean NOEMA #60 checkout
`8aedb8acb75c5f14256f22d388f7bb84249efcfd` (tree
`72d9a643a1e8650b6f595f35c5af775438c03782`) actually decoded both wires
using the Python /0.2 decoder. Original Palmer demo decoder provenance
is `fd58ae299d4b4b6663f381c36595d98ae73b83f0`.
The actual clean AXIOM #42 adapter checkout is
`eef9f8d103ac648abe369f669e1c176fb8cb068f` (tree
`045a9665d539989f41fd04f80e7cc58057fdc2a6`).

Both freshly decoded normalized bodies match independently reviewed AXIOM
input bytes exactly. The adapter executed actual local raw-source mapping
and singleton finite integer/rational checking, and both actual result
bodies match independently recorded upstream pins.

| Archive | Normalized JSON SHA-256 | Actual AXIOM result SHA-256 |
|---|---|---|
| Palmer | `f8568e2a3b620794d97d3e25e103bfe908e1505061c5d33e882bdff57dd79e2b` | `52f2eddf62a7312fd81c192c98c424703748942e79080bebef98b9ccf7890459` |
| NOAA | `38d89146bca1fb199f212a16f92aa13426697b17bdfa8b0ccf76d8c65647ae4a` | `86a49b84202b5eaf8e53116c3c28781d5c17b60bc7969351cede6e87b4e0a8fe` |

The [machine-readable association report](association.json) records fixed
paths and exact digests for every declaration, normalized file, adapter
result, published source report, underlying data, typed claim and archived
assertion. It identifies the two Library claims as context only and the
AXIOM-local case IDs separately. The independently source-bound workflow
archive is [here](../source-bound-workflow/README.md); the new association
does not change any original graph, API or workflow packet.

## Discover or actually reproduce

Inspect or regenerate the archived association (no decoder or adapter
execution during export):

```sh
python scripts/noema_quantity_association.py export
```

Exact association SHA-256:
`ad906686c7ebe4eff680655fc0903ed8a4ee3f2de5c22eb7aca06e45ff1d972c`.

To actually reproduce, use the exact clean independent checkouts, normal
Library CI requirements, and this trusted local Library snapshot:

```sh
git clone https://github.com/e-gnatakis/Noema.git /tmp/noema-quantity
git -C /tmp/noema-quantity checkout --detach 8aedb8acb75c5f14256f22d388f7bb84249efcfd
git clone https://github.com/e-gnatakis/AXIOM.git /tmp/axiom-quantity
git -C /tmp/axiom-quantity checkout --detach eef9f8d103ac648abe369f669e1c176fb8cb068f
python scripts/noema_quantity_association.py verify \
  --association-sha256 ad906686c7ebe4eff680655fc0903ed8a4ee3f2de5c22eb7aca06e45ff1d972c \
  --noema-source /tmp/noema-quantity --axiom-source /tmp/axiom-quantity
```

The verifier takes an independently supplied association digest and exact
clean producer revisions/trees. It rechecks declaration origin, exact
normalized bytes and published source/claim/assertion local pins, actually
runs NOEMA decode and AXIOM mapping/finite backend for both cases and
requires actual result bytes equal the reviewed archive. It never follows
a reported source URL or accepts arbitrary received paths or code. A
correct association pin is not source or actor authentication.

Regression:

```sh
python tests/test_noema_quantity_association.py
python examples/integrated_demo/test_noema_quantity_association_replay.py \
  --noema-source /tmp/noema-quantity --axiom-source /tmp/axiom-quantity
```

The latter performs both actual integrations and six repinned negative
controls (altered uncertainty, numerical declaration, underlying source,
reported source result, claim ID, and wrong NOAA unit), which all must
exit 2 without a result. The static association verifier separately
rejects altered archived artifacts, repinned false association fields,
and missing/wrong producers. No canonical record is added.
