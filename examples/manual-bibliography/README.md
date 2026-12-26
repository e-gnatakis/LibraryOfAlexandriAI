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
