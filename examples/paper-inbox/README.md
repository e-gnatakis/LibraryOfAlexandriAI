# Paper inbox 0.1: discovery before verification

This is an owner-local, bounded **bibliographic discovery queue**, not the Library's canonical registry or an AXIOM proof. It can record a new preprint, a historical publication, or an exact DOI metadata observation without inventing a scientific claim.

## Try it offline

From the repository root, no network or new dependencies:

```sh
python -B scripts/paper_inbox.py fixture --file examples/paper-inbox/frozen-design-list-contract.json
python -B -m unittest discover -s tests -p test_paper_inbox.py -v
```

The final frozen synthetic fixture is not research data. The expected five identities include two versions of one arXiv preprint, a different preprint with the same title, one DOI with three separate provider observations, and one OpenAlex-only identity. Two source-declared arXiv-to-DOI links are preserved; they are not inferred publication equivalence. Missing citation counts remain unknown; zero is retained as zero. Conflicting metadata is visible instead of overwritten. The deterministic [synthetic output](synthetic-result.json) SHA-256 is `79e1fb2b68ca96f8baee90e06ec8cb6fe2fbbb715854d34b6a29574afa8ca7e3`.

The original [frozen design](frozen-design.json) was committed before implementation (SHA-256 `333aee5d1cf3b9229056048478971294cd0fb338009b899e415c8bb53bda4fb0`). The separate [field-corrected design](frozen-design-corrected-field.json) SHA-256 `af5692501d322ce6406b487fc04836e15725cd00a75c608ebf95fe016359ff2d` corrects OpenAlex's two-digit field ID and adds returned field binding. The independent review subsequently identified Crossref's work-list total and OpenAlex retraction type. The separate [final list-contract design](frozen-design-list-contract.json) SHA-256 `eacca2b38110badd3c9c3738bae589fcd505b0c270a1490039fe78b9fbd8df71` freezes those controls before the fixes: a reported Crossref total of two with one returned item remains partial; omitted, inconsistent or noninteger totals are rejected; OpenAlex's retraction indicator accepts only bool/null. Prior designs and the actual network failure are retained, not silently rewritten.

## Actual first pilot — unavailable, not a successful ingestion

On 26 December 2026 at 07:52:56 UTC, one direct arXiv math.LO request for the frozen UTC window 24–26 December and one anonymous, keyless OpenAlex request were attempted. Both returned `NETWORK_UNAVAILABLE` without any HTTP response or source bytes. No papers were received, no watermark advanced, no Crossref or OpenCitations requests were made (no discovered DOI), and no retry, proxy fallback or credentials were used.

The exact [attempted run report](actual-pilot-network-unavailable.json) SHA-256 is `54731a57655cf6bab35444c2c31905dde9caf66bbd9abe1f448302e6f4f4e9af`. Its OpenAlex query used field 3100 in the initial adapter; the official [field contract](https://help.openalex.org/data/fields/) and [Physics and Astronomy field example](https://help.openalex.org/tutorials/funder-portfolios/) establish field **31**, so the current adapter corrects this and checks each returned work's primary field. The archived failed query is not evidence of valid live access, and does not satisfy the corrected live-profile importer. The corrected live query has **not** been run. The report distinguishes connection failure from a successfully received empty list.

## Run only in an authorized network environment

Use a private caller-owned folder outside the repository. No sign-up, API key, contact email, payment, document/full-text retrieval or third-party code execution is needed by this profile. The arXiv Atom protocol returns summaries in its feed; the adapter does not extract or retain them and never retrieves paper PDFs/full text. Crossref calls select non-abstract bibliographic fields.

```sh
mkdir -p "$HOME/library-paper-inbox"
python -B scripts/paper_inbox.py live --category math.LO \
  --from 2026-12-24T00:00:00Z --until 2026-12-26T00:00:00Z \
  --rate-state-dir "$HOME/library-paper-inbox" \
  --output "$HOME/library-paper-inbox/papers-20261226.json"
```

Use a new output file on each invocation. The printed SHA-256 is required to inspect or append a prior snapshot:

```sh
python -B scripts/paper_inbox.py inspect --file "$HOME/library-paper-inbox/papers-20261226.json" --sha256 <independently-recorded-SHA256>
# For a later run add --prior <original-snapshot> --prior-sha256 <pin>
```

Inspection recomputes the identity grouping and declared links from the projected batches and rejects wrong pins or contradictory derived state. It does **not** authenticate the provider or verify raw source bytes because the response payloads are not retained; raw response digest, size, query, UTC timestamp and normalized source-projected fields are retained. The caller must independently retain the snapshot pin. A self-supplied digest is not trusted external attestation.

The script only constructs fixed HTTPS API endpoints; it does not follow redirects, inherit proxy configuration, fetch stored links, parse user-supplied network URLs, or execute paper code. The run is serial and does not retry. All runs must use the same local rate-state directory; the shared run lock rejects simultaneous executions, and the per-provider persistent state enforces conservative cooldowns and holds. The caller must coordinate **one** arXiv connection across all their machines and no more than one request every three seconds, including activity outside this script. A stale lock after a crashed process requires checking that no invocation is active before removing it. Do not start parallel runs or evade any source limits. No network request is performed by CI.

| Source | Bounded v0.1 request | What the response means |
|---|---|---|
| [arXiv API manual](https://info.arxiv.org/help/api/user-manual.html), [terms](https://info.arxiv.org/help/api/tou.html) | One allowlisted category, closed submitted-date interval (up to three days), first page up to 20 results. | Source-declared preprint versions; metadata CC0, not eprint rights or peer review. Older revisions outside the submission window may be missed. |
| [OpenAlex authentication](https://help.openalex.org/api/authentication/), [fields](https://help.openalex.org/data/fields/) | One anonymous first-page list, Physics/Astronomy field 31, 2010–2015, up to 10 by reported citation count. | Source-classified historical shortlist only; keyless allowance is shared across IP/network and may already be exhausted. No paid calls, key signup or cursor paging. |
| [Crossref REST access](https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/), [metadata terms](https://www.crossref.org/documentation/retrieve-metadata/rest-api/rest-api-metadata-license-information/) | Exact DOI enrichment, maximum five distinct discovered DOIs (lexical order for deterministic bounded processing), anonymous filter limit one per second. | Member-deposited metadata and declared license/update signals, not authorization to retrieve or redistribute content. |
| [OpenCitations Index v2](https://api.opencitations.net/index/v2/), [terms/data](https://opencitations.net/) | At most five exact DOI citation-count queries, serial, within 180/min/IP. | One source's count of citation links, not a measure of truth, endorsement or complete coverage. |

The owner-local provider gate persists all four provider states in `.paper-inbox-provider-state.json` under the same run lock, writes an interrupted hold before the request, and atomically records the outcome after it. Valid Retry-After seconds or HTTP dates are not capped to 24 hours; elapsed time is measured conservatively from completion, with no sleep-until-retry loop. A denied or disconnected provider, unparseable/unknown applicable Retry-After, interrupted request or uncertain state is held until legitimate operator resolution, not automatically retried. Other providers may still proceed. A timed hold returns a `PROVIDER_DEFERRED` batch without contacting the source, without response bytes or watermark progress. Missing state after a prior invocation, malformed state, symlinks, and clock rollback fail closed. Preserve the state and prior outcomes; do not delete, edit, or switch directories to reset holds. This version has no automatic manual-hold reset or migration from older rate-state directories: recover those only after legitimate access/connectivity and independent inspection of prior responses in a separately reviewed recovery procedure. No live run or unattended scheduling has been enabled; unattended use remains pending actual validated live profile and operator recovery policy. Historical search is deliberately scoped, not a representative sample of all knowledge. Raw citation counts favor old and large disciplines, and databases have different coverage and may revise counts. OpenAlex open access, license and version are source declarations, not rights decisions; absence of corrections/retractions or of OA details is not evidence of their absence. Library should retain the source-specific count with query date and exact source, never sum the counts.

## Status and next action

Every bibliographic row is `DISCOVERED`, with no claim status, `NOT_PERFORMED` calculation and explicit open obligations. Missing title/identifier/access/license information may require inspection, and the conservative supported DOI subset can reject legitimate unusual identifiers instead of conflating them. The case-insensitive DOI is used for exact DOI deduplication; exact arXiv versions remain separate even when an author declares the same DOI. Source data is not automatically promoted into discovery/claim/entity/evidence registries.

To progress to a claim, use the [existing owner-local candidate intake](../candidate-intake/README.md) with a literal scoped proposition and pinpoint source/evidence references. Only applicable pinned calculations/proofs may later be independently replayed using AXIOM. Scientific review and canonical admission are separate gates; bibliographic importance, a successful metadata HTTP response, or author prestige does not close them. Direct code/data/proof links and reuse rights must be inspected separately rather than inferred from a title or a citation.

All successful pages are explicitly compared with the source-reported total; truncation/failure preserves the unfinished query and advances no watermark. v0.1 does not implement automatic pagination, complete update/revision sync, scheduled execution, discovery beyond the fixed historical field, or complete global paper coverage. It bounds a run to at most 12 requests and 30 discovery rows before DOI enrichment; a snapshot can hold at most 256 source batches / 8 MiB. Retain the prior archive and start a new bounded snapshot when capped. A later scheduler can run one owner-local invocation per rolling date window, retain the result digest and backlog, and handle actual source availability before expanding domains or advancing a durable watermark. The user's separate daily research monitor is not a network job started by this code. A possible future authorized project-controlled live pilot would use reviewed main only, a separate manual GitHub workflow, read-only permissions and no secrets, one global concurrency group, fixed source queries and a finite time budget. Ordinary validation remains offline. Such a workflow has not been added or run.
