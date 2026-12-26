# Research Explorer

A lightweight, read-only browser interface for the Library registries.

## Run locally

From the repository root with the existing requirements installed, run the [safe local Explorer launcher](../examples/safe-launcher/README.md):

```bash
python -B scripts/safe_explorer.py --port 8767
```

Open http://127.0.0.1:8767/web/. The launcher serves only exact allowlisted assets and the local query API; repository root, untracked data and directory listing are unavailable. No build step, API key, database or external JavaScript.

## Interfaces

- **Research Explorer** — search and inspect claims, papers, repositories, artifacts, evidence, limitations, and record metadata.
- **Knowledge Graph** — open http://127.0.0.1:8767/web/graph.html to explore registered entities and sourced relationships. Filter by text or entity type; use the labelled **Matching graph entity** picker and **Open selected entity** if a dense diagram is hard to navigate. Select nodes to focus their one-hop neighbourhood, inspect directed predicate labels, source URLs and relation bases, navigate to connected entities, and discover shortest recorded directed evidence paths between any two entities.

- **Evidence Review** — open http://127.0.0.1:8767/web/evidence-review.html to search experimental records by claim, source or theorem and filter by recorded verdict. Inspect exact scope, hashes, review obligations and limitations; the canonical count is separate. The static view is derived from the pinned inspector with `python scripts/sync_evidence_review.py` (use `--check` to verify freshness). Pending EXP020 candidates offer a downloadable unsigned review decision template; see the [offline scope validation instructions](../experiments/exp020-lean/README.md#offline-scoped-reviewer-decision-packet). It performs no browser proof/replay or scientific approval. The browser checks the exact archived snapshot SHA-256 before displaying verdicts, counts, obligations or permitting packet/snapshot download; an unavailable or altered snapshot disables the review controls and shows no inferred status. Skip directly to evidence search, open a result with Enter, and use **Back to selected review result** after the detail. Pending review wording stays fully visible in the list. The exact snapshot download is from the verified bytes, not a second unverified fetch.

## Current capabilities

- Search record titles, IDs, source URLs, claim text, descriptions, and other registered fields.
- Filter by record type.
- Inspect scientific claims, evidence descriptions, assessment dimensions, limitations, and status history.
- Inspect repository descriptions and scoped license information.
- Explore directed, explicitly sourced relationships without inferring similarity or endorsement.
- Inspect relation predicates, bases, notes, and source URLs from the graph.
- Find a shortest directed path between two registered entities using only explicit subject → object relationships; inspect the basis, notes, and source URLs for every step.
- Distinguish a missing recorded path from proof that no scientific relationship exists.
- Open primary and supporting sources in a new tab; non-HTTP(S) URLs are not treated as links.

This is an early prototype. It is not a hosted service, does not crawl external sources, and does not infer or verify scientific claims. Search and path discovery run in the browser over the checked-in JSON files. Path discovery returns one shortest path according to registry order; it is not an exhaustive enumeration of all paths. Full screen-reader and accessibility review remains open.

## Navigation checks

Each repository occupies one row. Both stable IDs resolve to that row. Discovery records link to claims by `discovery_id`. Open a claim in the graph and use **Inspect evidence and limitations** to return. Pinpoint text, positions, fragments or XPath appear when available. Missing selectors are explicitly labelled.

Run `node --test tests/*.test.cjs` from the repository root. The optional browser test needs Playwright Core and a Chrome or Chromium executable. Serve the root with `python3 -B scripts/safe_explorer.py --port 8039` and run `CHROMIUM=/path/to/chrome node tests/explorer-browser.cjs` in a second terminal. The test visits only the local server.

With the same local server, run `CHROMIUM=/path/to/chrome node tests/evidence-review-browser.cjs` for desktop/mobile Evidence Review navigation. For the graph, run `CHROMIUM=/path/to/chrome node tests/graph-accessibility-browser.cjs` for explicit skip/picker/diagram/relationship/path focus, contrast and reflow at 1280, 640, 390 and 320 CSS px. The 640px viewport is a reflow proxy for 1280px at 200% zoom, not an actual browser zoom or complete screen-reader audit.

## NOAA evidence and provenance in the Explorer

Open `/web/index.html?record=noaa-marine-co2-decade-contrast`. The discovery
and linked claim entity show the actual **pinned empty canonical registry**
count (zero is not a failed scientific claim), published NOAA source citation and hashes,
separate derived arithmetic, and separately labelled archived finite ACCEPTED
and synthetic REJECTED control. The graph's NOAA claim detail links to that
record. Other claim records do not inherit the NOAA auxiliary evidence.

The view is generated from the reviewed local archive/result pins. The browser
checks the snapshot byte hash via Web Crypto and shows an explicit unavailable
message if the hash check, source or canonical registry load fails. The
current zero-only UI rejects nonempty or changed canonical bytes, including
partial fabricated records, rather than displaying a count. This
local preview is not an authenticated publisher, a scientific evaluation or
a new AXIOM replay. Links point to the source files and independent replay
workflow. Dataset and artifact records show available DOI, licenses and SHA
source pins. No new graph edges or canonical records are created.

To regenerate and test from the repository root:

```sh
python scripts/sync_auxiliary_explorer.py --check
node --test tests/*.test.cjs
python -B scripts/safe_explorer.py --port 8039
# In a separate shell with playwright-core and installed Chromium:
CHROMIUM=/path/to/chromium node tests/explorer-browser.cjs
```

The browser test exercises keyboard focus, graph/claim/discovery navigation,
source links, text and scope boundaries at 1280, 390 and 320 px, and rejects an
invalid auxiliary snapshot / unavailable canonical registry. It checks
viewport overflow; screenshots can be saved by setting `SCREENSHOT_DIR` to an
existing local directory. These automated checks are not a complete screen
reader audit.

## Palmer observed sample arithmetic and auxiliary rational records

Open `/web/index.html?record=palmer-penguin-sample-body-mass`. The discovery
and linked claim entity distinguish author-distributed CC0 raw field
observations (333 complete of 344), exact group counts/sums and mean
contrasts, and three archived ACCEPTED arithmetic checks plus one
deliberately false Gentoo REJECTED control. The control is not evidence
against the actual sample contrast. Canonical verification remains a separate
count. The archived replay is linked rather than executed by the browser.

The independently pinned Palmer view fails unavailable if its bytes are
changed or missing, without affecting the NOAA snapshot. Run
`python scripts/sync_palmer_explorer.py --check` and the browser command above.
The browser regression checks both claim and discovery navigation, exact
rational values, source and manifest links, keyboard focus, 1280/390/320 px
overflow and an altered snapshot. This is not a full accessibility audit.

For machine-readable bounded paths, alternative paths and explicit
predicate filters, use the separate [directed path query CLI](../docs/GRAPH_QUERY.md).
It does not change the existing browser shortest-path behavior.

## Workflow Archive: complete and deliberately blocked

Open `/web/workflows.html` from the Explorer nav or either NOAA/Palmer
claim/discovery detail. The reviewed summary is pinned. The browser checks
all eight exact local plan/report/receipt/packet bodies and 18 distinct
underlying assertion/CVR/report bodies before showing archived statuses;
if any bytes are missing, malformed or changed it displays explicit
unavailable without inferring an outcome. These are byte checks, not
calculation, source measurement replication, producer authentication,
canonical truth or live AXIOM execution.

The ordered view distinguishes expected synthetic rejection from a deliberate
NOT_RUN prerequisite failure. Complete and blocked variants show archive
paths, source/design/manifest pins and explicit actual replay instructions.
The separate [workflow archive API](../docs/WORKFLOW_ARCHIVE_API.md) is also
transport-only. Actual workflow replay is the independently pinned CLI in
[the mixed workflow instructions](../experiments/mixed-workflow/README.md).

```sh
python scripts/sync_workflow_explorer.py --check
# With the local server and Chromium as above:
CHROMIUM=/path/to/chromium node tests/workflows-browser.cjs
```

The browser regression checks navigation from the actual source claim,
keyboard selection/focus, ordered statuses, exact receipt links and widths
1280/390/320 px, plus unavailable on altered/missing summary or archive
files. This is not a full screen-reader/accessibility audit.

## Separate source mapping archive

Open `/web/source-bound.html` from Workflow Archive. Its independent pinned
summary verifies 24 fixed source/spec/assertion/plan/report/packet file
bodies before display. The source mapping state and backend state/decision
are separate columns in each ordered case card: both archived variants map
all six assertions, but the deliberately blocked Gentoo backend is NOT_RUN.
No source derivation or backend execution is performed by this browser;
missing/altered bytes give explicit unavailable without inferred status.
See [source-bound workflow instructions](../experiments/source-bound-workflow/README.md)
for actual pinned local #41 replay and transport packet pins.

```sh
python scripts/sync_source_bound_explorer.py --check
CHROMIUM=/path/to/chromium node tests/source-bound-browser.cjs
```

Actual CI browser checks navigation, 1280/390/320 px, keyboard focus,
separate mapping/backend statuses and missing/tampered archive cases. This
is not a full accessibility audit.

### Manual research candidates (read-only)

Open `/web/research-candidates.html` via the safe local Explorer. It uses
the same full JSON output as the CLI:
`python -B scripts/research_candidate_catalog.py | cmp - web/research-candidates.json`.
The safe server checks the allowlist, actual CLI-equivalent snapshot and source
pins before serving; the browser independently hashes the snapshot before
rendering. Bibliographic discovery, generic candidate intake and archived
scoped reports remain visibly separate; the view performs no scientific
replay or canonical promotion. Source links require a user click; no external
requests are made by the view itself. The raw notes and report source files
are not added to the server's allowed paths.

The current snapshot covers six bibliographic identities, eight claim candidates and ten archived scoped reports. Search DOI 10.1063/5.0279860 for the conditional Stefan–Boltzmann case, or the exact case ID atg-unit-distance-bridge-01 for the bounded ATG candidate (no confirmed exact DOI or arXiv identity). Native residual evidence and non-native finite arithmetic remain separate; the view replays neither. Raw report files are not served by the safe Explorer.

Search `alpoge-n0-planar-obstruction-01` to inspect the five-point finite planar obstruction, separately scoped native rank evidence and finite non-native arithmetic. This row has no confirmed DOI/arXiv bibliographic identity, remains UNREVIEWED / NOT_PERFORMED, and has one archived report that the view does not replay. The catalog checks the pinned claim and report bytes; source-metadata evidence is a declared link/digest from the independently replayed archive, not a separately fetched or replayed source here. Raw N0 candidate, note, metadata and report routes remain denied by the safe Explorer.

Search `alpoge-n0-planar-distortion-01` for the separate bounded error on original squared distances: strict lower 1/6 and explicit upper 791/2500, not an optimality certificate. The prior N0 report is a declared evidence reference rather than a duplicated report entry; the new report is the only archived report of this row. It remains UNREVIEWED / NOT_PERFORMED. Native rank/minor checks and separate mathematical arguments are displayed as distinct scoped evidence; no report is replayed by the view, no new raw paths are served.
