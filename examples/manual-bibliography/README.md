# Generic owner-local manual bibliography 0.2

The existing paper inbox ingests four bounded provider response contracts with raw response digests and query provenance. This separate tool accepts **manual official-web metadata observations only** when provider APIs are unavailable or a human/agent has manually inspected a publisher, institution or versioned preprint metadata page. It does not access the provider APIs, reset provider holds, fetch source URLs, retain raw response bodies, or imply any API coverage. The earlier case-specific Longley and LRAT notes remain unchanged.

Use one independently curated metadata note per observation. The [closed note schema](../../registry/manual-bibliographic-note-0.2.schema.json) and existing paper-inbox normalizers reject unsupported keys, invalid identifiers, URLs, dates and authority fields. Source role and retrieval timestamp are caller declarations, not authenticated provider data. DOI identity is case-insensitively normalized; arXiv must specify an exact version (an arXiv metadata page must use the exact version URL). A source-declared arXiv DOI is a link, never inferred equivalence or a reason to merge identities. Original issue, online publication and version-submission dates are distinguished, with explicit UTC observation timestamp. Unknown dates may be omitted, unknown citation count, peer-review and retraction status remain null. Source rights declarations and their URLs are paired, not validated legal clearance. The schema contains no abstract, full text or scientific claim field.

The queue groups exact identifiers, deduplicates identical normalized observation records, preserves changed source or timestamp observations, and reports conflicts in title, authors, kind, DOI, rights or the same date event rather than overwriting them. Same-title papers and different arXiv versions remain separate. Different date events do not constitute a conflict. It bounds a batch to 20 local notes at 32 KiB each and output to 1 MiB. Retain the source notes separately and run the tool over the bounded set to group repeat observations. This is not a scheduler, persistent database, global dedup, coverage watermark, or permission to resume guarded network requests.

## Actual official-web metadata example

[Count-catcher, arXiv:2610.36196v1](https://arxiv.org/abs/2610.36196v1), Johannes K. Fichte and Stefan Szeider, submitted 26 October 2026 at 19:34:36 UTC. On 26 December 2026, the versioned official metadata page and its declared [nonexclusive distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/) were inspected. The latter grants distribution rights to arXiv; no general manuscript redistribution or code reuse rights were inferred. The `10.48550/arXiv.2610.36196` DataCite DOI is a record-level source declaration. No full text, code, claim, model-counted result or certificate was copied or executed. The research is relevant to AXIOM because of its model-counting proof-certification approach, but no scientific result has been checked.

From the Library root, without a network or additional dependency:

```sh
python -B scripts/manual_bibliography.py examples/manual-bibliography/count-catcher-v1.json
python -B -m unittest discover -s tests -p test_manual_bibliography.py -v
```

All rows are DISCOVERED, claim status null, calculation NOT_PERFORMED and no source authentication, scientific review, canonical promotion, or registry mutation. A separate [candidate claim intake](../candidate-intake/README.md) is required for a scoped proposition with exact evidence. Existing provider guards and API observations are unchanged.

## Find recorded research candidates

`python scripts/research_candidate_catalog.py` emits JSON for the pinned manual
research candidate catalog, with six exact bibliographic identities and six
distinct generic claim candidates. For example:

```sh
python scripts/research_candidate_catalog.py --query count-catcher
python scripts/research_candidate_catalog.py --query 10.2307/1005532
python scripts/research_candidate_catalog.py --query 2607.00815v2
python scripts/research_candidate_catalog.py --query longley
python scripts/research_candidate_catalog.py --query 10.1063/5.0279860
python scripts/research_candidate_catalog.py --query atg-unit-distance-bridge-01
python scripts/research_candidate_catalog.py --query alpoge-n0-planar-obstruction-01
python scripts/research_candidate_catalog.py --query alpoge-n0-planar-distortion-01
```

Search is case-insensitive substring matching on recorded fields, including
explicit bibliographic context links; these are navigation annotations, not
inferred scientific graph relations. The manifest is explicit, byte pinned
and version controlled. It lists six bibliographic identities, eight claims and ten
archived reports; it is not a filesystem scan or a complete publication
catalog. New entries require a reviewed manifest/pin change. Older v0.1
notes retain their original date precision and the Ramsey versions remain
distinct; v0.2 notes use the generic manual bibliography validator.

Bibliographic discovery remains DISCOVERED with no calculated claim.
Generic claim intake remains UNREVIEWED / NOT_PERFORMED. Reports are shown as
ARCHIVED_SCOPED_RESULT with explicit scope, source URL and SHA, not replayed
by this view. Report bytes must bind one declared evidence item. No canonical
registry mutation, source authentication, scientific truth, publication
equivalence, or whole-paper verification is implied. Dorsey is NIST
attribution context, not an assertion that the separately retrieved R source
has the same lineage. Count-catcher's repository regression is not its paper
theorem; Paley17 is a lower bound only; Longley is the standalone benchmark
report. Stefan–Boltzmann is a conditional exact prefix check; its coarse physical premise is INCONCLUSIVE even though separate native universal assertions are rejected. The catalog view is read-only and canonical records are unchanged.

ATG is a separate generic candidate with two primary manuscript source links and exact archived AXIOM metadata and report. No confirmed DOI or exact arXiv identity is recorded; no bibliographic identity is invented. Native residual checks, finite non-native arithmetic and coarse INCONCLUSIVE classification remain distinct.

The N0 comparison is a separate generic candidate, not a proof of RH/GRH or the complete ATG framework. Its exact source-grounded finite claims and native matrix-rank-only report are distinct from the read-only catalog. No confirmed DOI or exact arXiv identity is recorded, no source text copied, and no new canonical record or licensing grant made.

The N0 distortion comparison is a distinct follow-up, not a revision of the prior exact-planar impossibility. Its error measure is absolute additive squared-distance error; the attained minimum lies strictly above 1/6 and at most 791/2500 by a non-optimality-certified witness. The earlier N0 report is linked as predecessor evidence and not duplicated as a new archived report. Native signed rank/minor checks do not verify the entire analytic argument. No confirmed DOI or arXiv identity, canonical admission or licensing grant is added.

### Resolve exact archived-report references

Use the separate read-only CLI with an **exact** public catalog candidate ID:

```sh
python -B scripts/candidate_report_references.py alpoge-n0-planar-distortion-01
python -B scripts/candidate_report_references.py alpoge-n0-planar-obstruction-01
```

The first resolves a declared predecessor report reference to the other
candidate's existing archived report. The second returns the same reference
in its incoming list. Both candidate artifact hashes, evidence IDs, recorded
scopes and review/calculation statuses remain separate. The entire catalog is
validated using its existing pin and archived artifact checks before resolving.

A cross-candidate match requires equality of both the non-null recorded
SHA-256 and exact source URL. Same-candidate archives are excluded.
`EXACT_REFERENCE_MATCH` means exactly one match,
`AMBIGUOUS_REFERENCE_MATCH` retains all matches without choosing one,
`NO_CROSS_CANDIDATE_MATCH` means none in this catalog, and `NO_DIGEST`
means no hash was declared. Unknown IDs and invalid catalog pins exit 2.
Missing matches do not establish absence of evidence elsewhere. No raw report
is returned; no report is replayed, source identity authenticated, scientific
dependency or truth inferred, or canonical record admitted. Existing catalog
CLI output, browser snapshot, safe paths and graph registries are unchanged.

### Fixed public interoperability reference (017/018)

The Library resolver is a source-bound reference view, not a proof executor.
For the existing Alpöge N0 predecessor report only, the following separate
fixture emits an exact opaque byte envelope on stdout. It accepts no data,
path, URL, pin, or backend argument and never fetches or executes a report:

```sh
python -B scripts/public_reference_packet.py > packet.json
```

This produces the exact previously checked public reference packet using
Library [#122 (8c8acb5)](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/8c8acb570310a9d86fb3813ef269057c6243e9b7).
The independently fixed pins are in the producer and verified by its tests:

| Role | Bytes | SHA-256 |
| --- | ---: | --- |
| Library reference | 3832 | `80c6c43d19e32520c9af82c727d4ee181f325883e072d6d5504b8ea18a85adfd` |
| Archived report | 6575 | `4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983` |
| Manifest | 473 | `5f113e057a12fa700b38ed4f350703c8e95f03f9b30fe908b031a4a082b672cf` |
| Envelope | 14896 | `24912446852484b1a34c81ffbbc986d5288d29ed0460659eeb0f946a0950b49c` |

Use a separately trusted local NOEMA checkout at [#105 (53e89e0)](https://github.com/e-gnatakis/Noema/commit/53e89e029a1f7adc386d9f1c78e26d5d59a6b694).
Set `NOEMA` to that local checkout directory. Verify its exact revision/tree (`c1f5d0447b9e1ba91dd0b819b98a156a91e63dc3`) and clean state independently; run its unchanged receiver:

```sh
python -B "$NOEMA/experiments/local-artifact-sidecar-01/sidecar_stdin.py" \
  --expected-manifest-sha256 5f113e057a12fa700b38ed4f350703c8e95f03f9b30fe908b031a4a082b672cf < packet.json
```

The actual local public-data demo 017 checked both byte objects against
pre-transport originals, with 2/2 matched roles and all authority flags
false. Receiver receipt `MATCH` is byte preservation only, not a scientific
claim, a public visibility grant, or authentication; the envelope is larger
than its source bytes and is not evidence of compression superiority.

For a **separate native replay**, use a trusted clean AXIOM checkout
at [b0cb3ba](https://github.com/e-gnatakis/AXIOM/commit/b0cb3ba999374df543868e87cad49f4fbf9003a3).
The report source reference is the exact older immutable
[96af1ba report](https://github.com/e-gnatakis/AXIOM/blob/96af1ba9774158ae03ee2ee2cfad27008aa82675/research/atg-alpoge-n0-bridge/report.json),
not an arbitrary current-version URL. Before execution, verify the reference
SHA **and** URL, and both local archived/source report hashes against the
fixed report pin above, compare bytes, verify `replay.py` SHA-256
`c5677d29baba57738dfacf429348e5e62dbd036bc406ea17b51bbaab3ff0dcb9` and
`source-metadata.json` SHA-256
`d4eba295237093cb6f0906f641e81fa35f29082a9529d2b15be447c56743f34c`.
Only after those checks, from the exact AXIOM checkout:

```sh
PYTHONPATH=src python -B research/atg-alpoge-n0-bridge/replay.py \
  --source-metadata research/atg-alpoge-n0-bridge/source-metadata.json > replay.json
cmp replay.json research/atg-alpoge-n0-bridge/report.json
sha256sum replay.json
```

The actual separate local demo 018 matched the native rank-only report:
rank 4 accepted, false rank 2 rejected with actual rank 4, planar rank 2
accepted, split rank 4 accepted. Five controls (changed declared SHA, URL,
immutable version with same bytes, source report bytes, archive report bytes)
were refused before replay; one positive replay was launched. No Lean
comparator, full source proof, RH/GRH or physical theory was checked.
Both Library candidates remain UNREVIEWED/NOT_PERFORMED; the archived result
remains ARCHIVED_SCOPED_RESULT, not replayed by the view. Local fixture tests
check the exact packet and refuse altered inputs; they do not run the external
NOEMA or AXIOM checkouts in Library CI. No scientific dependency,
source authentication, canonical promotion or new license is inferred.

### One-command fixed claim → check → evidence (020)

From a trusted checkout containing `scripts/public_claim_check_evidence.py`,
provide four independently obtained, clean, authorized local checkouts. The
script does not clone, install dependencies, access a network, or choose paths
from received data. Use the existing Library dependency in the active Python
environment. Exact public merge revisions required:

- Library #123 `c0b65e22f72f959687f38e7d6313181f594ca498`
- NOEMA #106 `032d695c7294114602e23fe3c5685d3602769fa5`
- AXIOM #109 `f52d1adeafdaa5966ca62b3c2e88f99470ffb224`
- Native baseline AXIOM #108 `b0cb3ba999374df543868e87cad49f4fbf9003a3`

```sh
python -B scripts/public_claim_check_evidence.py \
  --library /path/to/clean-library-123 --noema /path/to/clean-noema-106 \
  --axiom /path/to/clean-axiom-109 --baseline /path/to/clean-axiom-108
```

Keep the pinned Library checkout separate from the checkout containing this
new runner. The runner checks all four commits/trees/clean states and exact
producer/receiver/verifier Git blob pins before project code execution. It
composes the fixed packet, real receiver and native rank-only preflight/replay
on the received bytes using temporary storage. The stdout result contains
only scoped metadata; no report, packet or result archive is bundled. Actual
local run: 2 matched artifact roles, 1 native replay, 6 refused controls
(tampered envelope, changed received report, forged scope, same-length
authority-only flip, wrong immutable source version and changed archive).
None of the negatives launched replay. The actual deterministic output hash
was `404c979b10e37667df168722dcabdb36f8c83494578a7a6bf7d6b6479cac310f`.
Unit tests use local temporary Git fixtures and ensure preflight failures
cannot reach project code; the actual multi-checkout execution is separate.
No generalized verification, identity authentication, scientific dependency,
canonical admission, licensing grant or truth conclusion follows.

## Historical literature intake: Apéry and Schneider

The standalone [Schneider bibliographic observation](schneider-2007-apery-bibliography.json)
records the exact publisher DOI [10.37236/1006](https://doi.org/10.37236/1006),
Electronic Journal of Combinatorics 14(1), N5 (2007). The separate
[historical recurrence candidate](historical-apery-recurrence-claim.json)
links the original [Apéry, Astérisque 61 (1979), pp. 11–13](https://www.numdam.org/item/AST_1979__61__11_0/)
with the [final Schneider article](https://www3.risc.jku.at/publications/download/risc_3027/Apery.pdf),
only for the classical cubic recurrence and initial values of the two sequences.
The original Apéry archival identifier is recorded as source provenance only;
no DOI or arXiv version is confirmed, so it is not forced into the current
bibliographic identity schema. No paper bytes or report are bundled.

```sh
python -B scripts/manual_bibliography.py examples/manual-bibliography/schneider-2007-apery-bibliography.json
python -B scripts/candidate_intake.py review examples/manual-bibliography/historical-apery-recurrence-claim.json
```

The metadata observation remains DISCOVERED; the separate author-reported
claim remains UNREVIEWED / NOT_PERFORMED. These standalone inputs intentionally
leave the pinned v09 research catalog and existing public interoperability
fixtures unchanged. No independently checked proof, scientific truth, source
authentication, canonical admission or licensing grant is implied.

## Frontier de Sitter model: source-reported candidate

The [exact version metadata](de-sitter-frontier-v1-bibliography.json) and
[generic static-well candidate](de-sitter-frontier-static-candidate.json)
record the authors' conditional theoretical result and pinned companion
repository. The preprint's pending DOI is not treated as registered. The
preprint distribution license and the repository software license are separate.
No article, source code, numerical table, or proof bytes are archived here.
The generic intake is nonexecuting and remains UNREVIEWED / NOT_PERFORMED;
it does not validate the physics, establish observational evidence or admit
a canonical claim. The existing pinned catalog and public reference packet
are unchanged.

## Lean proof trust audit: reported coverage is not proof trust

The [versioned bibliographic note](lean-hw-trust-v1-bibliography.json) and
[separate generic candidate](lean-hw-trust-replay-classification-claim.json)
record Yasir Mahmud's [arXiv:2612.19369v1](https://arxiv.org/abs/2612.19369v1),
and the author-linked companion at [5adc657a75985fa64abf5205edad5132fd88b116](https://github.com/yasirmahmud/lean-hw-trust/tree/5adc657a75985fa64abf5205edad5132fd88b116).
The manuscript and covered audit dataset declare CC BY 4.0; covered code
declares Apache-2.0. Repository third-party attribution exclusions remain
applicable, and no article, table, or source code bytes are bundled.

The author reports a final kernel replay aggregate of 1,158 passing
module/toolchain pairs and 14,294 covered theorem records (zero failed
modules in this aggregate). The separate trust classification includes
12,376 kernel-only and 174 sorry-class records. The author's coverage report
explains the Sparkle scope aggregation and earlier infrastructure failures.
This is important to AXIOM: a replayed theorem and a proof that depends
only on the intended axioms are different propositions, and neither by
itself identifies a physical artifact.

The linked source tables and coverage report have independently measured
SHA-256 digests matching the repository manifest. No individual Lean proof
or hardware verification was rerun by this intake. Bibliographic state is
DISCOVERED; the generic candidate stays UNREVIEWED / NOT_PERFORMED.
The existing pinned research catalog and interoperability fixture are unchanged.

### Carcara 1.2.0 certificate checking candidate

`carcara-tacas2023-bibliography.json` records the [TACAS 2023 paper](https://doi.org/10.1007/978-3-031-30823-9_19) and its publisher-declared CC BY 4.0 rights. The [17 December 2026 release](https://github.com/ufmg-smite/carcara/releases/tag/carcara-1.2.0) is separately pinned to commit `5cf6733639f1e80d5192d574da5b259548a01544`. `carcara-v120-regression-candidate.json` records four exact file links and locally measured SHA-256 values for two upstream Boolean regression pairs. The repository declares Apache-2.0 for code and documentation; no fixture-specific redistribution claim is made. Neither intake nor citation asserts an independent checker build, generalized rule soundness or proof validation. The generic candidate remains author-reported, unreviewed and nonexecuting. No source bytes or upstream proof text are included.

### Pineda Montoya v1: Apéry boundary response

`pineda-montoya-v1-bibliography.json` records [arXiv:2612.16252v1](https://arxiv.org/abs/2612.16252v1), submitted 10 December 2026, manuscript CC BY 4.0; the arXiv DOI was listed as pending registration. `pineda-montoya-v1-apery-boundary-candidate.json` records the classical gamma specialization of Theorem 17.1 (constant Taylor coefficient). The source's principal sequence is the integer Apéry sequence, its normalized homogeneous boundary response is W, and the logarithmic coefficient D is a distinct first jet. The digit reduction concerns a leading digit below p, and the stated denominator bounds for W and D use different powers. The source-advertised Zenodo record could not be accessed; no artifact content or license is claimed. This generic intake is nonexecuting and author-reported, not a proof of the gcd conjecture, and does not change canonical data or the reference packet.

### Carcara 1.2.0 bounded execution candidate

Separate from the upstream-reported regression classification, `carcara-v120-bounded-execution-candidate.json` and `carcara-v120-bounded-execution-report.json` record an actual local observation and repetition on pinned inputs. The official released executable SHA-256 matched the independently fetched GitHub release digest. In the 15 specified cases, 3 returned `valid`/0, 10 returned `invalid`/1, and 2 returned `holey`/0; the latter were refused. One accepted control retained an earlier contradiction. The harness accepted exit 0 only when UTF-8-decoded stdout (errors replaced), stripped of surrounding whitespace, equaled `valid`; an exit-code-only gate is insufficient for these observed cases. The report's local SHA-256 is linked in candidate provenance; upstream URLs identify input artifacts, not the local report. This is a separate, unreviewed generic intake, not a source rebuild or proof of checker soundness. No third-party executable or source fixtures are redistributed.

### Opt-in external AXIOM Carcara report inspection

`scripts/external_carcara_report.py` is a separate byte-input consistency reader for the exact public [AXIOM local Carcara plan profile](https://github.com/e-gnatakis/AXIOM/blob/d9c1da67ac8dfeb297701cf6efe073621ea1486b/docs/CARCARA_LOCAL_PLAN_0.1.md). Supply `inspect(plan_raw, independently_retained_plan_sha256, report_raw, independently_retained_report_sha256)` with exact raw bytes and separately retained pins; neither the plan nor report is trusted merely because it supplies a digest. The reader checks profile, plan binding, artifact digests, reported verdict, process code, known stdout digest, expectation and authority flags. It doesn't load files from the plan or check the executable/problem/proof bytes, rerun the checker, or establish that a reported result really occurred. The reader uses a deliberately conservative path spelling subset, including refusal of DEL and surrogate characters; it is not a full compatibility parser. For historical report 0.1, stderr is absent and the complete classifier cannot be reconstructed. Optional report 0.2 includes the stderr digest, empty indicator and an explicit inconclusive reason. The reader reconstructs the reported classifier from the completed capture metadata or checks the reason and absent capture fields; the inspection view is versioned 0.2 for this profile. Linux x86_64 process codes are limited to 0–255 or negative signal values −64 to −1. Raw stderr and stdout remain unavailable, so their digests, the reported classification, and reasons are not independent proof results or evidence that the process ran. No generic candidate or canonical data is modified. Use the opt-in result only as a metadata consistency check; scientific truth, provenance authentication and canonical promotion stay false.
