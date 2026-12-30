# Portable claim evidence dossier (0.1)

A claim exported from the Library should travel with its actual context: what
was claimed, which evidence supports it, which recorded graph edges touch it,
and what has not been established. A recipient can read the resulting JSON
without a running service. They can also compare it with a separately trusted
Library checkout. There is no network request, registry mutation, identity
claim, or canonical admission.

## Example: a disagreement is useful evidence

The EXP-019 scalar-correlation result is a good test of the boundary. The
archived 27,600 binary64 comparisons contain 2,710 equal values and 24,890
different values. A fresh comparison of those **preserved outputs** can recover
the rejected verdict; it cannot tell us why the numerical difference arose.

From the Library root, create a temporary folder outside Git:

```sh
dossier_dir=$(mktemp -d)
python scripts/export_claim_evidence.py export exp019-correlations > "$dossier_dir/claim.json"
python scripts/export_claim_evidence.py verify exp019-correlations "$dossier_dir/claim.json"
```

The ordinary export and verification use only Python's standard library.
The separate replay option needs the existing validation dependencies
(`python -m pip install -r requirements-ci.txt` in a virtual environment).
To regenerate the frozen design keyset and compare the preserved values again:

```sh
python scripts/export_claim_evidence.py export exp019-correlations --replay-preserved > "$dossier_dir/replayed.json"
python scripts/export_claim_evidence.py verify exp019-correlations "$dossier_dir/replayed.json" --replay-preserved
```

The `preserved_replay` object records the count and exact match/mismatch result
from the actual pinned projected data, including each projected file digest.
The expected result is 2,710 matched, 24,890 mismatched, `REJECTED`. For
`exp019-qmaps` the expected result is 18,400 matched digest strings, zero
mismatched, `ACCEPTED`. The two cases use the same frozen design. Neither reruns
raw strain, exhibits the underlying Q-map arrays, explains numerical cause, nor
establishes astrophysical significance. See [EXP-019](../experiments/exp019-replay/README.md)
for those boundaries and full replay instructions.

The [AlphaTensor F₂ rank-47 topic](../experiments/exp020-lean/README.md) is a
different case:

```sh
python scripts/export_claim_evidence.py export alphatensor-4x4-f2-rank47 > "$dossier_dir/alphatensor.json"
python scripts/export_claim_evidence.py verify alphatensor-4x4-f2-rank47 "$dossier_dir/alphatensor.json"
```

Here, four recorded scoped candidates and a deliberately rejected control are
listed under **topic_only**, never as proofs or canonical verification of the
broad scientific claim. The individual candidates need their own identities,
review and admission. No local experiment artifact or remote ZIP is redistributed
by this dossier; exact local hashes and source references are included instead.

## Versioned format: LIBRARY-CLAIM-EVIDENCE/0.1

| Field | Meaning |
|---|---|
| `format` | Exact format/version identifier. |
| `claim_entity`, `discovery` | Complete recorded claim entity and claim/discovery record, including its evidence and limitations. |
| `direct_relations`, `connected_entities` | The directly incident, explicitly registered edges and their other endpoints, ordered by ID. An absent edge is not a negative scientific fact. |
| `registry_sources` | Path, raw SHA-256, registry schema version and last-updated date for each source collection; supporting schema/binding files have null version/date fields. Paths are relative to the Library root. |
| `experimental_source_files` | SHA-256 and relative path of local evidence inputs selected by the existing pinned evidence inspector. A digest does not guarantee availability of remote originals. |
| `canonical_records_for_claim` | Existing canonical CVRs whose explicit `library_entity` reference is the exact claim ID. No new CVR is admitted. |
| `canonical_records_in_registry` | Count of all canonical CVRs in the source snapshot, not count of successful experimental checks. |
| `staged_evidence.exact_target` | Experimental records referring to this exact target, still separate from canonical CVRs. |
| `staged_evidence.topic_only` | Related experimental navigation; no exact-claim binding is inferred. |
| `preserved_replay` | Null by default; only the two EXP-019 targets support opt-in fresh recomparison of preserved projected bytes. |
| `canonical_promotion_authorized`, `limitations` | Explicit no-promotion boundary and limits. |

An exact registered claim ID or its unique discovery ID selects the same
snapshot. Unknown or experimental-only claim IDs are rejected. Export produces
one JSON object on stdout, deterministically ordered, with no timestamps of
execution. Verification accepts insignificant JSON whitespace and member order
but rejects duplicate members, extra or missing fields, wrong claim IDs,
changed verdicts, numeric changes, source drift, and mismatched replay mode.
It returns `MATCHES_LOCAL_SNAPSHOT` only if regeneration from the local source
produces the same canonical JSON value. An error exits nonzero and emits no
success report. The expected claim ID and whether to recompute the preserved
values must be supplied separately by the recipient.

This is a local export contract, not a hosted API, archival signature or
authentication mechanism. Verification requires a trusted, stable checkout;
source SHA-256 proves byte identity relative to that checkout, not truth,
scientific acceptance or a publisher identity. The export can be inspected
without a checkout, but independent verification needs the referenced source
version. To verify an older dossier, use the exact trusted Git revision from
which it was made. Never use a bundle received from an unverified source to
choose executable code, local paths or an admission policy.

## Acceptance and subsequent work

The bounded first version is useful when all seven registered discoveries or
comparison targets can be exported, and a recipient can fail closed on an
altered snapshot. Tests cover both recorded EXP-019 outcomes, actual pinned
recomparison, AlphaTensor scope separation, unrelated claims, exact local
provenance, invalid inputs and duplicate members. Future work: persistent
source-revision identifiers for remote primary artifacts, a stable public
version policy and schema migration, broader experimental replay coverage,
screen-reader review and independent scientific review. These are separate
from the local export and remain open.


## Versioned static read-only API (local preview)

Generate an index, schemas and all exact-claim dossiers into a **new folder
outside the repository**. This publishes nothing and copies no original raw
source data.

```sh
parent=$(mktemp -d)
python scripts/build_claim_export.py "$parent/library-api"
python -m http.server 8765 --bind 127.0.0.1 --directory "$parent/library-api"
```

Open [the local JSON index](http://127.0.0.1:8765/v0.1/index.json). Every
`claims[]` entry contains a stable claim ID, discovery ID, title, relative path,
byte length and SHA-256. Agents should read the index rather than guess paths,
resolve paths relative to the version directory and check each response hash
before processing. Both `index.schema.json` and `dossier.schema.json` are
available under the same prefix; they are standalone structural schemas, not
scientific validation.
The index also pins registry source bytes, generator code and schema files.
It does not sign the publisher or authenticate the source revision; use a
separately trusted checkout and index digest for that.

Each dossier is byte-identical to the ordinary CLI export at the same source
snapshot, with preserved replay disabled. Duplicate builds give identical
files. The builder refuses an existing destination or a destination within
Git; retain old versioned outputs separately rather than overwrite them.

The HTTP server exposes only the newly generated directory, not the live
repository. It serves JSON with appropriate content type, returns 404 for
unknown IDs and does not implement POST. Stop it with Ctrl+C. This is a local
preview, not a hardened public service, stable production SLA or scientific
certification. Public version migration, durable hosting, accessibility and
external authentication remain open.


## Consume and verify an exact claim

The reference client accepts an independently obtained **raw index SHA-256**
and an explicit versioned endpoint. From another terminal, with the local
preview running and CI requirements installed:

```sh
# Use the index_sha256 printed by your trusted build, NOT a hash supplied
# by the same untrusted server whose contents you are checking.
PIN="<trusted index SHA-256 from the build>"
python scripts/fetch_claim_export.py http://127.0.0.1:8765/v0.1/index.json --index-sha256 "$PIN"
python scripts/fetch_claim_export.py http://127.0.0.1:8765/v0.1/index.json --index-sha256 "$PIN" --claim claim-noaa-marine-co2-decade-contrast
```

Omit `--claim` to obtain the verified index, which lists all stable claim IDs.
The client validates the index against its locally trusted structural schema,
requires the advertised schema hashes to match its bundled schemas, and only
requests the exact expected relative claim path. It checks JSON media type,
byte length, SHA-256, structural schema, exact claim/discovery identity, source
registry snapshot and staged evidence binding. It rejects duplicate or
unexpected IDs/paths, authority promotion, altered data, redirects, oversized
responses (2 MiB index, 16 MiB dossier) and non-HTTPS endpoints except explicit
loopback HTTP. No response directs the consumer to another host or executes
received data. On error it exits nonzero and emits no dossier bytes.

All three reference consumer versions also check the dossier's internal
referential consistency after validating its independently pinned bytes and
structural schema. Discovery assessments must refer to unique compatible
evidence and end at their recorded status history; directly incident graph
edges must have unique IDs and matching, correctly typed endpoints. A
comparison-target status must have the corresponding supporting or
contradicting relation tied to the referenced reproduction evidence URL.
The experimental source pin list must also contain one entry per path in
the recorded staged evidence source references, including exact and topic-only
ledger, handoff, manifest and member references. Any nested explicit digest
must match that path's top-level digest. No declared path is opened by this
check and the underlying file or manifest content is not verified.
For comparison targets, a present exact-target staged row must also agree
with the recorded assessment: the repeated comparison and historical record
verdicts, nonnegative integer counts and count-derived verdict, historical
claim reference, and repeated report digest must be consistent. This checks
only these repeated fields in the dossier, not the underlying report bytes
or the completeness of the staged evidence list.
The current comparison-target profile also repeats the direct graph as
nested staged edge and endpoint objects. Present copies must match the
direct graph exactly by relation ID, once each, irrespective of relation
list order. Topic-only rows must retain their intentionally empty
relation mirror; a related candidate or rejected control does not
supply an exact evidence edge. This checks internal copies only, not
external graph completeness or source content.
These checks refuse internally inconsistent producer snapshots even when
the index and dossier have matching new hashes. They do not establish that
a different otherwise-consistent snapshot is authoritative or that all
graph edges are present in an external registry; the independent index
pin remains required, and full local comparison is a separate operation.

This reference consumer deliberately supports **only the current empty
canonical verification registry**: it rejects a nonzero index count and any
nonempty canonical record array, even if a fixture's index/body digests have
been recomputed. A future consumer for nonzero canonical registries needs
reviewed full CVR schema validation, exact claim binding, unique record IDs
and count consistency; no such support is claimed here.

Successful output is the exact verified original JSON, suitable for a local
agent or further inspection. The trust anchor is the independently obtained
index digest and the locally trusted consumer/schema version; the client
does not authenticate a publisher, verify the scientific content or authorize
canonical promotion. It is an experimental read-only reference, not a public
network security gateway or production availability guarantee.


## Version 0.2: explicitly auxiliary finite evidence

The original v0.1 builder, index, dossier and consumer are unchanged.
Opt in to a separate version directory to discover the reviewed
[NOAA-derived AXIOM finite transfer](../experiments/finite-noaa/README.md).

```sh
parent=$(mktemp -d)
python scripts/build_claim_export_v02.py "$parent/library-api"
python -m http.server 8766 --bind 127.0.0.1 --directory "$parent/library-api"
```

With the consumer requirements installed and an independently trusted raw
index digest from the builder (the printed `index_sha256`):

```sh
PIN="<trusted v0.2 index SHA-256>"
python scripts/fetch_claim_export_v02.py http://127.0.0.1:8766/v0.2/index.json   --index-sha256 "$PIN" --claim claim-noaa-marine-co2-decade-contrast
python scripts/fetch_claim_export_v02.py http://127.0.0.1:8766/v0.2/index.json   --index-sha256 "$PIN" --claim claim-noaa-marine-co2-decade-contrast --include-auxiliary
```

The v0.2 dossier adds exactly one separate field, `auxiliary_evidence`.
It is empty for other claims; the NOAA profile lists one typed,
`derived_arithmetic_only` entry. The accepted case and explicitly synthetic
negative control retain their own AXIOM-local claim IDs, statuses, immutable
manifest/source/replay pins and eight relative auxiliary file paths.
They are **not** canonical verification records or broad scientific claim
bindings. The index and dossier have separate v0.2 structural schemas.

Even the ordinary NOAA fetch retrieves and verifies the eight artifact
bodies against the fixed reviewed archive and exact trusted local NOAA
dossier snapshot. The optional retrieval packet includes parsed documents
and exact `raw_base64` bytes for transfer to a separate replay process.
It is intentionally a fixed profile, not a generic intake path for arbitrary
remote CVRs. A changed or repinned descriptor, broad claim, manifest or
record is rejected. The consumer requires a trusted checkout including the
reviewed archived inputs; later registry versions need their matching trusted
consumer snapshot. It still rejects any nonzero canonical count or nonempty
canonical record array.

Fetching/validating existing bytes is **not** actual AXIOM replay or evidence
of truth. To replay use the separately documented [finite transfer
workflow](../experiments/finite-noaa/README.md) with the separately trusted
manifest digest and pinned AXIOM checkout. Public hosting and generalized
auxiliary profile/schema evolution remain open.

### Historical NOAA snapshots

The v0.2 interface version does not identify a registry revision. Its NOAA
claim retrieval compares the entire received dossier (including registry
source hashes) to the trusted local dossier. Adding an unrelated claim such
as the Palmer penguin sample changes these hashes. Thus a genuine historic
NOAA index can still be fetched, but fetching its NOAA dossier on a newer
checkout fails closed with `NOAA dossier differs from trusted local evidence
snapshot`. This is intentional; a valid old index pin alone does not grant
cross-snapshot compatibility. The v0.1 reference consumer can still retrieve
the old pinned v0.1 NOAA dossier, without the v0.2 auxiliary check.

For the original reviewed PR #55 snapshot, use the exact checkout below
for the exporter and consumer (and install the documented requirements there):

```sh
git worktree add --detach /path/to/pr55-snapshot a572a85abd5240b5c0f6c986f0a6ed1cf3acbe51
cd /path/to/pr55-snapshot
# Follow the v0.2 build, local server and fetch instructions above.
```

The original independently recorded index SHA-256 values are:

- v0.1: `a33a39b9824b6118626252c46229b66b5277b36d0a2a9afe813cd8e4cd0ee29a`
- v0.2: `449d1dc5027cfd2534be386b51f97459239e495a78835f849f0ad2af16f29149`

For newer releases, preserve and trust their own checkout and index pin.
The regression fixture stores the four original index/NOAA-dossier bodies
generated by the exact PR #55 checkout, not a complete historical API
export. It demonstrates historic v0.1 retrieval, historic v0.2 index
retrieval, intentional historic v0.2 NOAA dossier rejection, and current
v0.2 NOAA retrieval. It does not change archive bytes or loosen validation.

## Version 0.3: two reviewed auxiliary profiles

The separate v0.3 exporter and reference consumer keep v0.1/v0.2 unchanged.
The trusted local catalog is an explicit allowlist, not generic remote
bundle validation. It supports the existing NOAA finite integer profile
(8 files; one accepted and one synthetic rejected case) and the Palmer
finite rational profile (14 files; three accepted and one synthetic rejected).
Each descriptor is bound to the exact claim ID, profile/type, source
digest, producer revision, reviewed manifest/replay and fixed artifact
paths. There are no auxiliary entries for other claims.

```sh
parent=$(mktemp -d)
python scripts/build_claim_export_v03.py "$parent/library-api"
python -m http.server 8766 --bind 127.0.0.1 --directory "$parent/library-api"
```

With a separately trusted index SHA-256 from the exact selected checkout:

```sh
PIN="<trusted v0.3 index SHA-256>"
python scripts/fetch_claim_export_v03.py http://127.0.0.1:8766/v0.3/index.json --index-sha256 "$PIN" --claim claim-palmer-penguin-sample-body-mass --include-auxiliary
```

The optional response `LIBRARY-AUXILIARY-RETRIEVAL/0.2` contains the exact
base64 archived artifact bytes, parsed documents and scope flags. Both
ordinary claim fetch and optional packet require every reviewed artifact
and the exact local registry dossier snapshot to match. For ordinary claims
without an auxiliary profile, no received auxiliary entry is accepted.
An old registry snapshot remains usable with its original independently
trusted checkout; the current consumer rejects a historical auxiliary
dossier whose registry source hashes differ, even with a valid old index pin.
This is the same explicit snapshot boundary described above for v0.2.

The Palmer cases check only observed sample mean arithmetic, not original
measurements, a population comparison, median contrasts, causal effects or
scientific truth. Replay separately using the [Palmer transfer workflow](../experiments/rational-palmer/README.md)
and [NOAA transfer workflow](../experiments/finite-noaa/README.md).
The API does not execute AXIOM, admit canonical records, or authenticate
producer identity. Both the index and dossiers require zero canonical records.
