# Scoped evidence dossiers for submitted candidates

New candidate submissions via the owner-local discovery workflow are deliberately generic: their intake calculation is `NOT_PERFORMED`. This does not mean there is no separate scoped research artifact. These dossiers explicitly associate three existing **unreviewed** candidate submissions with their existing separately executed arithmetic reports. No arbitrary report upload, scientific reviewer authentication, claimed proof beyond the method scope, or automatic graph/canonical admission occurs.

Each fixed case checks exact candidate-original, queue and separate report bytes, rebuilds both each queue and the combined cross-candidate namespace from the original declarations, checks the exact candidate ID, submitted claim wording and scope, and binds the exact evidence ID, source URL, locator and source digest to the report's source digest and known format. It then **runs the existing analysis code locally** and requires exact report byte equality and independent pre-frozen scoped outcome agreement. This is a fixed authored association, not generic semantic entailment or a claim that external source measurements are valid.

| Fixed case | Separate scoped local result | Important distinction |
|---|---|---|
| [CODATA 2022](../codata-metrology/README.md) | Exact rational rounding intervals overlap; synthetic shifted control disjoint | Full official raw table not bundled or freshly rechecked; three retained numeric rows, not propagated uncertainty or independent measurement |
| [Palmer flipper-length sample](../palmer-flipper/README.md) | 342/344 included; exact sample means 28683/151, 3329/17, 26714/123 mm | Separate from sex-specific body mass and the historical proposal without numerical result; no population/causal inference |
| [USGS ComCat snapshot](../usgs-comcat-q1/README.md) | 24 exact returned IDs: mb singleton 10 km; mww reported-depth median 31 km | Historical source review metadata distinct from Library status; depths may be fixed/uncertain, no hazard or completeness assessment |

All three `UNREVIEWED`; generic intake `NOT_PERFORMED`; open obligations 5, 4 and 5 respectively. They do not become independently verified merely because the archived scoped arithmetic is reproducible. Source authentication and legal reuse verification are not asserted. For USGS the original [actual repeat](../usgs-comcat-drift/README.md) is additionally reconstructed as byte-identical (recorded retrieval, not a new fetch), while order-only and added/removed/changed examples are explicitly synthetic controls, not catalog revisions. Original source and candidate snapshots and the existing graph/claim API/browser data remain unchanged.

```sh
python -B scripts/candidate_evidence_dossiers.py
python -B scripts/candidate_evidence_dossiers.py --profile codata-metrology
python -B scripts/candidate_evidence_dossiers.py --json
```

The full deterministic machine export `LIBRARY-CANDIDATE-EVIDENCE-DOSSIERS/0.1` SHA-256 is `910e8a8d96cd6340d0c255dafe3d1c74963b161d8a9b75a9dfca86075702423c`. It contains exact source evidence and candidate original/queue pins, report paths/hashes/method and full report data/outcome, all declared obligations and separate typed USGS source-history reports. Profile selection is exact and only filters the output **after** the fixed catalog is reconstructed. No user file, URL, backend or external report accepted; no network used. A changed artifact fails closed rather than changing the candidate's scientific status.

The [independent frozen associations](frozen-associations.json) SHA-256 `e902225d26d329ecc821575177e1675ab7193b1e7a402521d40c320a1c362889` were committed before implementation and include the exact original wording/scope and expected quantitative results. Tests check actual all-record and selected CLI output, local recomputation, coordinated changed candidate/queue with repinned bytes, wrong source, false scoped report, false intake calculation, and an attempt to relabel synthetic history as real. The trusted local manifest and fixed backend code are part of the trust boundary; an attacker who can rewrite and approve the trusted manifest and implementation is outside this profile.

```sh
python -B -m unittest discover -s tests -p test_candidate_evidence_dossiers.py -v
```

## Human browser view

Start the safe local Explorer with `python -B scripts/safe_explorer.py --port 8767`, open `http://127.0.0.1:8767/web/`, and follow **Reproducible Candidate Evidence**. The historical Candidate Discovery page also links to this separate view. All original historical submissions are untouched; this page shows the newer linked scoped results without adding graph claims or canonical admissions.

The browser verifies the exact 36,755-byte CLI dossier export before showing results, with the same SHA-256 as above. It presents separate intake and arithmetic status, exact values, source locator/terms/digest, report and candidate/queue pins, all open obligations and explicit USGS recorded-repeat versus synthetic-control distinctions. Use the exact candidate selector to narrow the view, or download the **complete original** JSON bytes. The browser does not execute calculations, fetch external sources or use a backend; recorded HTTPS source links require a user click. Missing/tampered archive bytes hide all dossier results and download controls. The local safe server separately validates exact allowlisted assets; it does not expose arbitrary research-file paths.

The [browser target fixture](../candidate-evidence-browser/frozen-targets.json) was frozen before UI implementation. `python -B -m unittest discover -s tests -p test_candidate_evidence_browser_data.py -v` independently rebuilds the exact browser data via the local dossier CLI implementation. CI exercises actual Chrome at desktop and mobile widths 1280/390/320: linked navigation, fixed candidate selection, source links, exact scoped outcomes, 14 open obligations, keyboard focus, exact download bytes, missing/tampered archive, no automatic external requests and no horizontal overflow. This is a local read-only UI, not an external source authorization, public service, comprehensive accessibility audit or independent scientific review.
