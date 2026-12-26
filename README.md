# Library of AlexandriAI

![Library of AlexandriAI — open scientific knowledge infrastructure](assets/brand/library-banner.svg)

**Follow a scientific claim back to its evidence.**

Finding a paper is easy. Finding out what it actually establishes, which data and code support it, what has been reproduced, and where the evidence stops is much harder. Those answers are scattered across publications, repositories and experimental archives.

Library of AlexandriAI brings these pieces together in an evidence-first knowledge graph for researchers, students and AI agents. It records exact claims, their sources, the relationships between them, and the limitations of each check. The goal is to make scientific knowledge easier to inspect, challenge and reproduce across disciplines — not to rank papers or certify truth.

[Quickstart](#quickstart) · [Knowledge model](#knowledge-model) · [Evidence & research](#evidence--research) · [Project status](docs/PROJECT_STATUS.md) · [Contributing](CONTRIBUTING.md)

[Local acceptance journey and remaining gates](examples/local-acceptance/README.md).

## What you can do

- **Explore** claims, papers, datasets, repositories and artifacts in one local interface.
- **Trace** a claim through explicitly sourced, directed relationships; inspect the evidence and its limits at each step.
- **Reproduce** particular computational checks using pinned artifacts and documented scripts.
- **Build on the records** with machine-readable JSON, stable identifiers and documented validation rules.

A missing edge means the Library has not recorded a connection, not that science has ruled one out. Publication, formal proof, independent review, reproducibility and artifact availability are different dimensions of evidence, never one "verified" badge.

## Quickstart

Clone the repository with Git; use Python 3.11+ for the commands below.

```bash
git clone https://github.com/e-gnatakis/LibraryOfAlexandriAI.git
cd LibraryOfAlexandriAI
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-ci.txt
python -B scripts/safe_explorer.py --check
python -B scripts/local_acceptance.py  # optional integrated local acceptance report
python -B scripts/safe_explorer.py --port 8767
```

Open [Research Explorer](http://127.0.0.1:8767/web/), the [Knowledge Graph](http://127.0.0.1:8767/web/graph.html), or [Evidence Review](http://127.0.0.1:8767/web/evidence-review.html). These local, read-only views display the registries and reviewed evidence using a fixed byte-pinned asset allowlist. No database, API key or external JavaScript is needed. The existing jsonschema dependency must be installed for the launcher and query functions. Stop with Ctrl+C. See the [safe local launcher](examples/safe-launcher/README.md) and [browser documentation](web/README.md).

### Inspect a claim locally

From the repository root, search and inspect records with the standard-library CLI:

```bash
python scripts/search_registry.py "AlphaEvolve"
python scripts/search_registry.py --show alphafold2-casp14-structure-accuracy
python scripts/search_registry.py --related claim-alphaevolve-4x4-48
python scripts/search_registry.py --impact artifact-exp019-baseline --json
```

### Inspect experimental evidence

The read-only evidence inspector brings the two EXP-019 comparisons, four scoped EXP-020 candidates and their deliberate negative control into one searchable view. It checks the source bytes it displays, retains exact verdicts and proof scopes, and lists missing review obligations. No experimental record is promoted.

```bash
python scripts/inspect_evidence.py --claim exp019-correlations
python scripts/inspect_evidence.py --claim alphatensor-4x4-f2-rank47 --experiment EXP-020
python scripts/inspect_evidence.py --status REJECTED --json
```

The broad AlphaTensor claim acts only as a topic-navigation shortcut, not a binding for the candidate CVRs. JSON output contains exact source/report digests, local paths and recorded graph relations where available. Inspection does not execute Lean, rerun AXIOM, retrieve original ZIPs, or adjudicate scientific truth; use the experiment-specific workflows below for replay and review.

### Share a claim with its evidence and provenance

Export a portable, versioned JSON dossier and verify it against a trusted
local checkout. It preserves the exact claim, its direct graph relations,
source file hashes, limitations and separately scoped experimental evidence.

```bash
dossier_dir=$(mktemp -d)
python scripts/export_claim_evidence.py export exp019-correlations > "$dossier_dir/claim.json"
python scripts/export_claim_evidence.py verify exp019-correlations "$dossier_dir/claim.json"
```

The [claim export guide](docs/CLAIM_EVIDENCE_EXPORT.md) also demonstrates
recomputing the two real EXP-019 preserved-file comparisons, including the
rejected scalar equality test. No claim is promoted or authenticated by an
export; the verification result means the dossier matches the trusted local
snapshot.

### Follow evidence through the knowledge graph

The [bounded directed path query](docs/GRAPH_QUERY.md) traces actual recorded
edges between exact entity IDs, with optional predicate filters, original
source URLs, basis and notes for every hop. It returns human-readable
trails or machine-readable JSON, with explicit snapshot hashes and
truncation/no-path distinctions. It never asserts an inferred relationship.

```sh
python scripts/query_graph.py artifact-palmer-penguins-report dataset-palmer-penguins-raw \
  --predicate supports --predicate depends_on --predicate contains
```

### Carry a complete bounded research packet

The [reviewed research packet catalog](examples/research_packets/README.md)
contains two portable examples: Palmer (18 pinned artifacts) and NOAA
(13 pinned artifacts). Each combines actual graph provenance, claim dossier,
source bytes, local descriptive calculation and archived CVRs. A receiver
verifies an independently supplied packet digest against the exact trusted
local checkout, receiving a machine-readable receipt. This is not new
AXIOM replay, scientific proof or canonical admission.

```sh
python scripts/claim_research_catalog.py list
```

### Replay a mixed verification workflow

The [NOAA–Palmer mixed workflow receipt catalog](experiments/mixed-workflow/README.md)
preserves an actual six-check AXIOM dependency plan and its separate
five-executed/one-NOT_RUN routing control. Discovery/export is archive transport;
verification actually reexecutes the fixed reviewed plan with the exact
AXIOM backend. Expected synthetic rejections and a deliberately blocked
step retain their distinct meanings. No scientific dependency or canonical
verification is inferred between these datasets. Use the local [Workflow Archive](http://127.0.0.1:8767/web/workflows.html) from either source claim, or the [separate versioned archive API](docs/WORKFLOW_ARCHIVE_API.md) for machine-readable access. Neither display nor HTTP retrieval executes AXIOM. The separate [source-bound workflow archive](experiments/source-bound-workflow/README.md) additionally checks all six typed source-to-assertion mappings, while preserving the deliberately unexecuted backend state.

### Trace a reported quantity across NOEMA and AXIOM

The [reviewed two-quantity association](experiments/noema-quantity-bridge/README.md)
preserves an original NOEMA public Palmer declaration and a separately
authored NOAA declaration. Both were actually decoded and checked through
the pinned AXIOM literal adapter. Its machine-readable association retains
all source and result pins and distinct origin provenance, with no graph
inference or canonical promotion. These are exact scoped arithmetic checks,
not a protocol superiority claim.

### Replay a three-project example

Use the Library and its pinned NOEMA and AXIOM backends to see the distinction
between communicating a report and independently checking its evidence. From
an authorized Library checkout, with the Quickstart dependencies installed
and Git access to both backend repositories, run these POSIX shell commands.
For the exact reviewed Library snapshot, start from a clean checkout of
`93b362ab99b4d2619794ce8ecc06543c3e244a55`; the source clones below
are in a fresh temporary directory, outside the Library:

```sh
backend_dir=$(mktemp -d)
git clone --no-checkout https://github.com/e-gnatakis/Noema.git "$backend_dir/noema"
git -C "$backend_dir/noema" checkout --detach 413270487310634c2c24d9b63a0551e69674e589
git clone --no-checkout https://github.com/e-gnatakis/AXIOM.git "$backend_dir/axiom"
git -C "$backend_dir/axiom" checkout --detach fcf13f69b413bb4c86bcdd75d8444732afc055a0
python -B scripts/noema_cnf_association.py verify \
  --noema-source "$backend_dir/noema" --axiom-source "$backend_dir/axiom"
```

The verifier requires exact, clean backend checkouts and executes both the
native NOEMA decoder and its bound JSON counterpart. AXIOM independently
replays three propositional examples: `ACCEPTED` (proof), `REJECTED`
(refutation) and `INCONCLUSIVE` (the submitted proof fails). Five designed
negative controls are refused. The communication reports match, but this
does not establish general language superiority, scientific truth, source
identity or canonical admission. See the [exact replay and evidence pins](experiments/noema-cnf-bridge/README.md).

To inspect the archived association without rerunning the backends, launch
the [safe local Explorer](examples/safe-launcher/README.md) using the
Quickstart and open [Cross-project Verification](http://127.0.0.1:8767/web/cross-project-evidence.html).

### Inspect an established formal algebra identity

The [Sophie Germain identity demonstration](experiments/formal-sophie-germain/README.md)
shows exact symbolic polynomial coefficient equality and an independently
verified certificate, a deliberate false coefficient control with an
exact witness, and a known-true identity that exceeds the checker limit
and produces no certificate. This is separate elementary algebra evidence,
not a new scientific discovery or canonical verification. The separate [portable formal CVR transfer](experiments/formal-sophie-germain-cvr/README.md) preserves and rechecks the exact accepted identity and rejected altered coefficient records without admitting either to the canonical registry.

### Discover which claims a source connects to

The [source-impact explorer](examples/source-impact/README.md) starts from an exact artifact, source URL, evidence ID or claim, with bounded context traversal and original directed relationships. The EXP-019 source supports one exact comparison but contradicts a different scalar target; the interface exposes scopes and evidence without inferring new facts. Python CLI and browser JSON results agree on the reviewed snapshot.

The [claim comparison workspace](examples/claim-comparison/README.md) displays two or three exact claim scopes, assessment dimensions, distinct exact versus topic-only archived evidence, and recorded directed paths. Shared URLs do not imply comparable scientific claims. See the [local acceptance crosswalk and remaining product gates](docs/MVP.md#current-implementation-status-and-acceptance-crosswalk).

### Query the Library locally over HTTP

The [loopback-only read-only query API](examples/local-query-api/README.md) calls the existing validated claim, directed graph, source-impact, claim-comparison and license-inventory functions, with exact CLI response parity. It does not replace historical static APIs or expose public hosting, writes, credentials or backend replay.

### Inspect resource licensing and provenance

The [component license inventory](examples/license-inventory/README.md) exposes the 59 recorded component declarations for all 38 repositories, including eight actual pinned source files inspected across five priority resources; remaining terms and metadata-only components are explicit. It is not legal reuse approval or a Library project license.

### Inspect published metrology consistency

The [USGS ComCat historical depth snapshot](examples/usgs-comcat-q1/README.md) records 24 exact returned US-contributor catalog events and descriptive reported depth summaries by magnitude type, with original query/version/row pins and a separate unreviewed local candidate. It is not a completeness or seismic hazard assessment. The [source snapshot comparison](examples/usgs-comcat-drift/README.md) recorded an actual identical repeat and enables local exact field/ID drift inspection without replacing historical evidence.

The [Palmer Penguins observed flipper-length sample means](examples/palmer-flipper/README.md) use the previously pinned author-distributed source to compute exact sample means and pairwise contrasts from 342 of 344 observations, with two missing values explicitly named. A new unreviewed candidate is discoverable via the owner-local CLI; the older uncalculated proposal and body-mass evidence are unchanged. No population or causal conclusion.

The [separate AXIOM flipper-specific mapping](experiments/palmer-flipper-axiom/README.md) independently maps the same raw observations to six exact mean/contrast assertions and a deliberately false shifted contrast, distinct from body-mass-by-sex and without altering candidate review status.

The [NIST/CODATA 2022 rounding consistency candidate](examples/codata-metrology/README.md) independently compares exact conservative rounding bounds for three published numeric values. The reported mass-ratio interval overlaps the quotient interval, while a deliberately shifted control is disjoint. Stated measurement uncertainties and correlation are separate, and the candidate remains unreviewed without canonical registration.

The [separate AXIOM displayed-rounding association](experiments/codata-rounding-axiom/README.md) independently rechecks the exact published overlap and two deliberately shifted disjoint control claims, using the same normalized source rows, without rechecking the full table or changing candidate review status.

### Prepare a scientific candidate for review

The [local contribution intake](examples/candidate-intake/README.md) creates digest-bound unreviewed queues outside the repository. It independently recomputes the pinned NOAA monthly aggregation while keeping it distinct from the annual claim; generic sources remain unreviewed with explicit missing-data and license obligations. No automatic registration or canonical admission.

The [local review-decision history](examples/candidate-review/README.md) binds declared, unauthenticated reviewer dispositions to exact candidate and queue digests, with append-only predecessor checks and open obligations. The examples are synthetic; no actual approval or canonical admission is claimed.

The [owner-local paper inbox 0.1](examples/paper-inbox/README.md) keeps bibliographic discovery separate from scientific claim intake and verification. It provides bounded public metadata adapters, exact source/version/DOI observations, distinct citation and access declarations, and explicit open obligations. The first direct API pilot encountered unavailable network access; the corrected profile has passed offline fixture tests, not live ingestion. No canonical records or existing graph data change.

The [generic manual bibliography 0.2](examples/manual-bibliography/README.md) separately supports bounded official-web metadata observations, exact DOI/version identities and date-event conflicts when direct provider access is unavailable. It never fabricates API observations or promotes scientific claims; provider holds remain unchanged.

Explore the [manual research candidate catalog](web/README.md#manual-research-candidates-read-only)
or open [Research Candidates](http://127.0.0.1:8767/web/research-candidates.html)
while the safe local Explorer is running. It separates bibliographic
identities, scoped claims and recorded replay reports, retaining provenance
and explicit review limits. Agents can inspect the same pinned snapshot:

```sh
python -B scripts/research_candidate_catalog.py
```

Inspection is read-only: it does not fetch papers, execute backends or admit
canonical scientific claims.

The [ATG unit-distance candidate](examples/manual-bibliography/atg-unit-distance-bridge-candidate.md) is searchable with `python -B scripts/research_candidate_catalog.py --query atg-unit-distance-bridge-01`. It links primary manuscripts without inventing a DOI or arXiv identity. The archived actual source-direct replay and independent finite arithmetic are distinct from the read-only catalog presentation; no canonical admission.

The [finite Alpöge N0 candidate](examples/manual-bibliography/alpoge-n0-planar-obstruction-candidate.md) is searchable with `python -B scripts/research_candidate_catalog.py --query alpoge-n0-planar-obstruction-01`. It preserves exact matrix-rank evidence and separate finite lattice arithmetic, not verification of the full RH/GRH proof or the ATG theorem. No canonical admission.

The [separate finite N0 distortion candidate](examples/manual-bibliography/alpoge-n0-planar-distortion-candidate.md) is searchable with `python -B scripts/research_candidate_catalog.py --query alpoge-n0-planar-distortion-01`. It bounds the minimum additive squared-distance error strictly above 1/6 and at most 791/2500; its explicit witness is not optimality-certified and the prior N0 report remains a linked dependency. No canonical admission.

The [Count-catcher regression candidate](examples/manual-bibliography/count-catcher-nohint-candidate.md) links the existing versioned preprint note to one exact independently replayed author-repository CNF fixture, with no CPOG/Lean or whole-paper verification claim.

The [historical Michelson R-source candidate](examples/manual-bibliography/michelson-r-candidate.md) keeps Dorsey’s 1944 bibliographic reference separate from R’s Michelson 1882/Stigler lineage and links the exact scoped AXIOM aggregate replay. NIST raw source remains NOT_RUN; no lineage equivalence or scientific admission.

The [manual Longley historical candidate](examples/manual-paper-candidates/README.md) links 1967 bibliographic metadata (separate 2012 online date), the scoped NIST benchmark claim, and the pinned actual standalone AXIOM repository replay. It is not a live API observation or a whole-paper verification; generic intake remains UNREVIEWED / NOT_PERFORMED.

The [formal plan 0.7 / receipt 0.2 consumer](examples/formal-receipt-consumer/README.md) reuses the reviewed AXIOM backend across explicitly pinned artifacts, with actual Longley and blocked formal receipt replays. The older 0.6/0.1 consumer remains separate; no scientific or canonical admission is inferred.

The [manual recent LRAT-Catcher preprint candidate](examples/manual-paper-candidates/ramsey-lrat.md) preserves the July and September 2026 versions separately and links a finite Ramsey lower-bound witness to exact standalone and scoped native AXIOM evidence without treating the whole reported equality or the proof tool as independently verified.

The [local candidate discovery overlay](examples/candidate-overlay/README.md) lists and searches the three existing NOAA, Palmer and CODATA submissions, with exact matched fields, declared source information, open obligations, synthetic history and separate scoped arithmetic. All remain unreviewed; the scientific graph and canonical APIs are unchanged. Run `python -B scripts/candidate_overlay.py` for human-readable output or add `--json` for agents. The same exact pinned export is discoverable in the local Explorer via **Candidate Discovery**, with open obligations, recorded source links and original JSON download. To discover new private local submissions instead, use the [owner-local candidate discovery CLI](examples/owner-candidate-discovery/README.md), which reconstructs caller-pinned queue/history records without publishing or importing them. The [scoped candidate evidence dossiers](examples/candidate-evidence-dossiers/README.md) link the three fixed CODATA, Palmer flipper and USGS candidates to independently replayable local arithmetic reports, while keeping intake, scientific review, source-version history and canonical status separate. The safe local Explorer links directly to **Reproducible Candidate Evidence** for the same pinned dossier export.

**Cross-project Verification** is a single [archive catalog](examples/cross-project-evidence/README.md) for the actual affine, NOEMA/CNF, CODATA and Palmer flipper checks. It shows literal assertions, scoped outcomes, source/report pins, synthetic controls and candidate review obligations without a shared score or canonical authority. Use the Explorer link or run `python -B scripts/cross_project_evidence.py` for exactly the same JSON. Archived replay is not a new verification run.

### Demonstrate exact proof over a whole interval

The [shifted-square interval demonstration](experiments/formal-interval-cover/README.md)
uses an exact gap-free Bernstein cover to prove nonnegativity on every
point of [0,1], separate from a genuine negative witness and a known-true
but depth-limited nonproof. Independently verified certificates establish
only the submitted formal interval statement, not empirical or novel
scientific results.

The [portable interval CVR transfer](experiments/formal-interval-cover-cvr/README.md) independently rechecks the complete cover and exact refutation, preserving the original evidence bytes. The known-true inconclusive case has no certificate or CVR.

The [bivariate product-square demonstration](experiments/formal-box-cover/README.md) extends the exact cover to a closed rational rectangle, checking all 11 certified tensor leaves, a false rational witness and a bounded unresolved case against a frozen direct endpoint oracle. No portable certificate is claimed.
The [separate independent box certificates](experiments/formal-box-cover-certificates/README.md) now verify the exact original 11-leaf proof and rational refutation through a distinct integer method; the unresolved case has no certificate. No portable CVR or canonical admission is claimed.
The [portable bivariate CVR transfer](experiments/formal-box-cover-cvr/README.md) independently rechecks both original proof/refutation records with exact unchanged certificate and report bytes. The unresolved case has no CVR; canonical admission remains denied.

The [source-bound affine-family association](experiments/formal-affine-bundle/README.md) independently rechecks four exact AXIOM bundles, separating a false literal UNIQUE claim from a complete two-parameter solution family, a distinct valid alternate basis for the separate CONSISTENT claim, and a verified inconsistency dual. No general solver or canonical claim.

The [typed NOEMA CNF report association](experiments/noema-cnf-bridge/README.md) preserves three actual public native and bound JSON report carriers, independently replays the original AXIOM CNF evidence (proof, refutation and nonproof), and retains the distinct declared communication/source metadata without authenticating it or promoting canonical claims.



### Machine-consumable local API

Generate the versioned static claim index, schemas and dossiers with
`python scripts/build_claim_export.py /path/to/new/output`. See the
[local API instructions](docs/CLAIM_EVIDENCE_EXPORT.md#versioned-static-read-only-api-local-preview)
for serving the generated directory and verifying each response digest. The
[reference consumer](docs/CLAIM_EVIDENCE_EXPORT.md#consume-and-verify-an-exact-claim)
fetches a claim with an independently supplied trusted index digest; this
consumer supports the current empty canonical verification registry only. The
[v0.2 auxiliary evidence preview](docs/CLAIM_EVIDENCE_EXPORT.md#version-02-explicitly-auxiliary-finite-evidence)
also retrieves the reviewed NOAA finite CVR archive separately from canonical records.
Its NOAA dossier check requires a matching trusted registry checkout: old
v0.2 NOAA snapshots are intentionally rejected by a later registry checkout
even with a valid historical index digest. See the [historical snapshot instructions](docs/CLAIM_EVIDENCE_EXPORT.md#historical-noaa-snapshots).
The [v0.3 reviewed auxiliary catalog](docs/CLAIM_EVIDENCE_EXPORT.md#version-03-two-reviewed-auxiliary-profiles)
adds Palmer exact rational evidence beside the original NOAA integer case,
while preserving the unchanged v0.1 and v0.2 contracts. Both are explicitly
noncanonical and accessible from the [local Explorer](web/README.md).
No public service or mutation endpoint is enabled.

### Validate the evidence catalogue

Validate the registry and audit the archived EXP-020 records in a Python virtual environment (recommended). Use the activation command for your shell:

```bash
python -m venv .venv
source .venv/bin/activate  # macOS / Linux
# On Windows PowerShell, use .venv\Scripts\Activate.ps1 instead.
python -m pip install -r requirements-ci.txt
python scripts/validate_registry.py
python scripts/audit_exp020_archive.py --review-preflight
```

The archive audit checks local pinned manifests, rebuilt inputs and archived verdicts; it does not rerun Lean or change the canonical registry. See the [experiment-specific review and reproduction instructions](experiments/exp020-lean/README.md) for original ZIP checks and scoped-candidate replay.

### Try the three-project local demo

The [integrated AXIOM → Library → NOEMA demo](examples/integrated_demo/README.md)
walks through regenerating the preserved EXP-019 comparisons, linking them to
Library evidence, and encoding a correlated NOEMA reply. The guide includes
exact Git revisions, a fresh local-worktree setup and explicit record pinning.
It is a deterministic scripted replay, not an independent-agent exchange,
scientific proof or model-efficiency benchmark. No paid service is required.

### Prepare or receive a scoped review

Evidence Review offers a downloadable unsigned JSON template for each of the
four pending EXP-020 candidates. From the repository root, you can also export
and validate a template locally in a fresh temporary directory outside Git:

```bash
review_dir=$(mktemp -d /tmp/library-review-XXXXXX) && \
python scripts/exp020_review_packet.py export claim-exp020-f-bilinear-f2 > "$review_dir/review-packet.json" && \
python scripts/exp020_review_packet.py validate "$review_dir/review-packet.json"
```

After an actual reviewer returns a completed packet, the local receipt tool can
preserve it without replacing previous submissions. Use a private, dedicated
folder outside every Git worktree (its parent must exist):

```bash
python scripts/stage_exp020_review.py status --staging-dir /path/to/private/staged-reviews
python scripts/stage_exp020_review.py stage /path/to/completed-review.json --staging-dir /path/to/private/staged-reviews
```

The [EXP-020 review guide](experiments/exp020-lean/README.md#offline-scoped-reviewer-decision-packet)
explains the editable fields and [local receipt](experiments/exp020-lean/README.md#receive-a-completed-decision-locally).
Neither receipt nor validation authenticates the reviewer or clears a review
obligation. The canonical registry remains unchanged. Do not stage a blank
template or invent a reviewer response.

### Optional scientific dependencies

`requirements-ci.txt` provides JSON Schema validation only; its transitive
dependencies are sufficient for the preserved-data demo and catalogue checks.
Numerical reprocessing workflows are separate. For workflows that explicitly
require these packages, the documented installation pattern is:

```bash
python -m pip install numpy scipy h5py matplotlib gwpy==4.2.0
```

See the [workflow definitions](.github/workflows/) for the appropriate
Python environment, package versions, verified source-data prerequisites and
Lean/AXIOM revisions. Installing these packages alone does not reproduce a
scientific result. The preserved-data demo does not rerun raw strain or Lean.

## Knowledge model

```text
versioned JSON registries
        │
        ├── documented claims, repositories, entities and sourced relations
        ├── schemas + cross-record validation
        └── evidence locators + experimental verification archives
                    │
             CLI / Explorer / Knowledge Graph
```

For example, the registry records that the AlphaEvolve manuscript `paper-alphaevolve-2025` **reports** `claim-alphaevolve-4x4-48`. The relation cites the [primary manuscript](https://arxiv.org/abs/2506.13131). A report is not a reproduction or endorsement.

| Machine-readable entry point | Purpose |
|---|---|
| [`registry/discoveries.json`](registry/discoveries.json) | Precise claims, evidence and limitations |
| [`registry/entities.json`](registry/entities.json) | Typed entities and stable IDs |
| [`registry/relations.json`](registry/relations.json) | Directed, sourced relations with basis and notes |
| [`registry/repositories.json`](registry/repositories.json) | Research software catalogue and scoped license information |
| [`registry/schema.json`](registry/schema.json) · [schema guide](registry/schema.md) | Data contracts |
| [`registry/verification-records.json`](registry/verification-records.json) · [CVR schema](registry/verification-record.schema.json) · [Lean bindings](registry/lean-bindings.json) | Canonical verification records and supported binding infrastructure |
| [Evidence locators](docs/EVIDENCE_LOCATORS.md) · [Verification model](docs/verification/AXIOM_VERIFICATION_RECORDS.md) | Traceability, pinpoint selectors and verification boundaries |

Agents should use these versioned records and explicit IDs, preserve provenance and uncertainty, and treat candidate records separately from canonical verification. There is no hosted search service or public API yet.

### Human-readable evidence trail

The [Explorer](web/README.md#noaa-evidence-and-provenance-in-the-explorer)
shows published NOAA data and citation, derived arithmetic and separate
archived auxiliary checks on the linked claim, with the pinned empty local canonical
registry count (changed/nonempty snapshots shown as unavailable) and source hashes. The UI never promotes a claim or reruns
AXIOM by displaying archived evidence.

## Evidence & research

Current documented inventory (26 December 2026): **38 repository records · 69 typed entities · 35 sourced relations · 7 scientific claim records · 0 canonical verification records.** See the [generated status dashboard](docs/PROJECT_STATUS.md) and [roadmap](docs/ROADMAP.md) for the latest counts and completion criteria.

| Research milestone | What the evidence supports — and where it stops |
|---|---|
| [EXP-019: GW150914 output replay](experiments/exp019-replay/README.md) | All 18,400 recorded Q-map digests agree; 24,890 of 27,600 binary64 correlation values differ, while 100 primary exceedance flags agree. Bound-key replay preserves both exact-comparison outcomes. The numerical cause and external review remain open; this is not event-detection significance. |
| [EXP-020: AlphaTensor formal checks](experiments/exp020-lean/README.md) | Five archived verification records: four recorded acceptances and one deliberately rejected control. [Origin review](docs/verification/EXP020_ORIGIN_REVIEW_2026-12-25.md) corroborated three historical original ZIPs, 39 preserved members and recorded verdicts. The [four scoped claim candidates](experiments/exp020-lean/review/scoped-claim-review.json) await independent human/external review, distinct canonical claim identities and binding approval. Sampled finite diagnostics are not universal proof; the theorem does not establish global rank optimality. |
| [NOAA global marine-surface CO₂ decade contrast](data/noaa-co2/README.md) | Exact arithmetic on pinned CC0 published means: 345.161 ppm (1980–1989) and 399.039 ppm (2010–2019), +53.878 ppm. Separate monthly check +53.87775 ppm; [finite CVR replay](experiments/finite-noaa/README.md) checks only the derived integer arithmetic and an off-by-one control, no raw measurement replication or causal attribution. |
| [Palmer penguin observed body-mass contrast](data/palmer-penguins/README.md) | Pinned CC0 author-distributed raw field observations; 333/344 complete cases, exact within-species mean and median contrasts, explicit missing-sex/mass accounting. [Four exact AXIOM rational CVRs](experiments/rational-palmer/README.md) check the three mean contrasts and a synthetic off-by-fraction control. No population inference or independent field replication. |
| [AXIOM interoperability](docs/verification/AXIOM_EXACT_SYNTHETIC_REPLAY_2026-12-25.md) | An independently replayed synthetic fixture reproduced a rejected exact comparison; canonical intake remains fail-closed for unreviewed methods. This test is not a scientific claim. |

**Working today:** local Explorer, graph and CLI; registry/schema checks; pinned experiment archives and scoped review tools. **Still pending:** canonical admission of any experimental CVR, scientific scope review, unresolved numerical causes, full accessibility review, and project-wide licensing. Tests and archived comparator verdicts are not independent scientific ratification.

The scope is interdisciplinary: mathematics and logic; physics and astronomy; chemistry and materials; life sciences; earth and climate science; AI for science. We welcome replications, negative results, corrections and disputes as well as positive findings.

<details>
<summary>Explore additional documented scientific cases</summary>

| Case | What the Library can currently support |
|---|---|
| [AlphaEvolve](docs/case-studies/alphaevolve-4x4-complex-matrix-multiplication.md) | The authors report 48 multiplications for complex 4×4 matrices. The notebook has not been rerun here. |
| [AlphaFold 2](docs/case-studies/alphafold2-casp14-structure-prediction.md) | Primary and independent assessments concern CASP14. The Library has not reproduced the benchmark. |
| [AlphaTensor](docs/case-studies/alphatensor-4x4-f2-matrix-multiplication.md) | Two Python checks and a Java verifier agree on the supplied 47-term factorization over F₂. [EXP-020](experiments/exp020-lean/README.md) covers one coefficient, a packed identity and [all 256 basis pairs](experiments/exp020-lean/evidence/50606046735/basis/project/Challenge.lean). [The bilinear proof](experiments/exp020-lean/evidence/50685170744/bilinear/project/Challenge.lean) extends the equality to arbitrary sums of matrix units. [EXP-020-G](experiments/exp020-lean/source/README.md) reconstructed the Lean input from the original DeepMind data. Optimality remains open. |
| [Reported lower bound of 39](docs/case-studies/binary-matrix-multiplication-lower-bound-39.md) | [Run 49495663689](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495663689) reproduced the authors’ pinned Python and C++ computations. An independent proof remains outside that scope. |
| [Local optimality](docs/case-studies/alphatensor-rank47-local-optimality.md) | [EXP-002](docs/experiments/EXP-002-alphatensor-local-optimality-certificate.md) replayed one certificate. The depth-18 result across all five schemes remains an author claim here. |
| [GW150914](docs/case-studies/gw150914-open-strain-timing.md) | Nine cross-correlation configurations gave a +7.324 ms lag on pinned H1/L1 excerpts. The continuous-wave hardware injection in L1 has an unquantified contribution. This is a timing study only. |

### EXP-017 GW150914 holdout study

[EXP-017](docs/experiments/EXP-017-gw150914-independent-o1-holdout.md) completed a preselected ten-record O1 H1/L1 source holdout. Across 1,248 eligible paired controls, none reached the frozen EXP-016 primary 20–300 Hz zero-lag event-reference benchmark (0.8607); the maximum control was 0.8038. This is a descriptive source-record holdout within O1, not a fully blind discovery or calibrated significance test. See the [full results and limitations](docs/experiments/EXP-017-results-2026-12-16.md).

### EXP-018 O1 calibration — completed

The full numerical workflow completed successfully in [run #49794487848](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49794487848). Across 100 frozen O1 H1/L1 source-record pairs, all 9,200 paired controls and 18,400 finite detector Q maps were processed; all 200 source files passed SHA-256 checks. **Zero of 100 record-level maxima** in the fixed 20–300 Hz band reached the event-reference benchmark 0.8607. For the defined finite frame of 746 metadata-qualified records, the exact equal-tail 95% hypergeometric interval is 0–25 records (0–3.351%); the one-sided exact 95% upper bound is 2.681%. This is a finite-frame prevalence calibration, not a p-value, false-alarm rate, or detection significance. See the [EXP-018 results](docs/experiments/EXP-018-results-2026-12-16.md), [protocol](docs/experiments/EXP-018-gw150914-record-level-o1-calibration.md), and [outcome-blind preflight run #49791093128](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49791093128).

</details>

<details>
<summary>Earlier reviews and gravitational-wave experiments</summary>

- [Project progress & technical/scientific audit — 17 Dec 2026](docs/reports/2026-12-17-project-progress-and-audit.md)
- [EXP-016 full O1 census — protocol](docs/experiments/EXP-016-gw150914-full-o1-control-census.md)
- [EXP-016 results — 16 Dec 2026](docs/experiments/EXP-016-results-2026-12-16.md)
- [EXP-017 O1 holdout results — 16 Dec 2026](docs/experiments/EXP-017-results-2026-12-16.md)
- [EXP-018 record-level calibration results](docs/experiments/EXP-018-results-2026-12-16.md)
- [EXP-018 protocol](docs/experiments/EXP-018-gw150914-record-level-o1-calibration.md)
- [EXP-019 full-sample WP-C comparison](docs/experiments/EXP-019-WP-C-full-sample-comparison-2026-12-17.md)
- [EXP-015 O1 cross-detector results — 16 Dec 2026](docs/experiments/EXP-015-results-2026-12-16.md)
- [Research progress report — 16 Dec 2026](docs/reports/2026-12-16-research-progress-report.md)
- [Project audit — 16 Dec 2026](docs/reports/2026-12-16-project-audit.md)
- [Research Explorer](web/README.md)
- [Product specification](docs/MVP.md)
- [First reproducibility pilot](docs/experiments/EXP-001-alphatensor-rank47-reproduction.md)
- [Rank-47 local optimality](docs/case-studies/alphatensor-rank47-local-optimality.md)
- [EXP-002 certificate reproduction](docs/experiments/EXP-002-alphatensor-local-optimality-certificate.md)
- [GW150914 timing reproduction](docs/experiments/EXP-003-gw150914-open-strain.md)
- [GW150914 case study](docs/case-studies/gw150914-open-strain-timing.md)
- [Methodology](docs/METHODOLOGY.md)
- [Metadata enrichment](docs/METADATA_ENRICHMENT.md)
- [Open-source ecosystem scan](docs/reports/2026-12-17-open-source-ecosystem-scan.md)
- [Registry schema](registry/schema.md)
- [Evidence locators](docs/EVIDENCE_LOCATORS.md)
- [Contributing](CONTRIBUTING.md)
- [Roadmap](docs/ROADMAP.md)

</details>

## Develop and contribute

- [Contributing](CONTRIBUTING.md), [methodology](docs/METHODOLOGY.md) and [product specification](docs/MVP.md)
- [Research tools adoption review](docs/reports/2026-12-19-open-source-adoption-review.md), [project-state sync](docs/reports/2026-12-18-project-state-sync.md) and [external review response](docs/reports/2026-12-17-external-review-follow-up.md)
- [Exact-arithmetic F₂ verifier](docs/verification/EXACT_TENSOR_VERIFIER.md) and [verification/reproduction documentation](docs/verification/)

The core runs locally using free tools, without a paid AI provider or hosted database. Keep credentials, private data and restricted research material out of the repository. Optional integrations must not become core dependencies.

## Principles

1. Provenance first: every important claim and relationship points to a source.
2. Granular evidence: publication, formal proof, independent review, and reproduction remain separate.
3. Preserve uncertainty, disagreement, corrections, negative results, and failures.
4. Interdisciplinary by design, without promoting suggested connections to discoveries.
5. Equal standards for established institutions, independent researchers, and AI-assisted work.
6. No pay-to-rank, sponsored placement, or popularity-based scientific status.
7. Unknown means unknown; never fabricate certainty.
8. Keep the core usable with free tools and without paid infrastructure.

## Project license

There is no repository-wide license. The [limited phase-1 scope](LICENSE-SCOPE.md) applies on merge only to the 12 exact listed files' original material: Apache-2.0 for original software/schema material and CC BY 4.0 for original prose, with original executable snippets under Apache-2.0. All unlisted material remains outside the grant, including third-party content, data, evidence, registry records, AlphaTensor fixtures and brand assets. External records retain their own licenses and access terms. Cataloguing a resource does not grant permission to copy or redistribute it.
