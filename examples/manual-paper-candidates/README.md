# Historical paper intake — Longley (1967)

This is the first **manual** historical bibliographic candidate paired with a separate reproducible numerical claim. It is not a response from the four paper-inbox API adapters. No live API coverage or paper-wide scientific verdict is implied.

## Bibliography and two dates

The [bibliographic note](longley-1967-bibliography.json) records [publisher metadata](https://www.tandfonline.com/doi/abs/10.1080/01621459.1967.10500896) for DOI `10.1080/01621459.1967.10500896`: James W. Longley, JASA 62(319), 819–841, original issue **1967**, later online publication **10 April 2012**. These are different events, not a conflict or replacement of the original date. NIST's [dataset attribution](https://itl.nist.gov/div898/strd/lls/data/Longley.shtml) independently ties this paper to the reference benchmark; its cited title uses “Viewpoint” instead of the publisher's “Point of View.” The exact DOI is the bibliographic identity, not title similarity. The [historical context](https://www.itl.nist.gov/div898/strd/lls/data/LINKS/i-Longley.shtml) describes early use of this dataset for assessing least-squares computation.

The original paper's full text, reuse rights, peer-review and current retraction status have not been independently established. The citation count is left unknown rather than inventing a ranking. Source metadata was inspected manually on 26 December 2026; no provider response bytes or API observations were captured. The note is DISCOVERED only. It has not been ingested through the synthetic/actual-mode paper inbox, and is outside that adapter's currently fixed 2010–2015 historical OpenAlex search window (original issue 1967).

## Separate claim and bounded evidence

The [candidate claim](longley-r2-claim.json), in the existing generic intake schema, concerns **only** the exact NIST benchmark with 16 observations, six predictors and intercept. It is not a statement attributed to the paper's main conclusions. NIST [certified results](https://itl.nist.gov/div898/strd/lls/data/LINKS/v-Longley.shtml) display R-squared = 0.995479004577296. The [certification methodology](https://www.itl.nist.gov/div898/strd/lls/data/LINKS/c-Longley.shtml) identifies the intercept model's R-squared definition.

[AXIOM #80](https://github.com/e-gnatakis/AXIOM/pull/80), merged at `6bab8a86209f77a65c2bfa5748bfdebdbeb9f878`, includes a standalone two-algorithm exact replay with independent internal arithmetic review, accepting the displayed decimal and rejecting the adjacent higher rounding. This is **not a native AXIOM backend**. The unchanged [archived report](longley-report.json) is exactly the merged report, SHA-256 `cf8f06e852e0f934b9901b65b0c6fc4315edeb0e483a932906e15de383b2320a`. The source was 2,987 actual bytes, SHA-256 `fc4b0c824f8f0b834eb8e7d1c4c7e0b3cebdd7987bcb085e8f5e1007582480ea`. The source dataset and paper are not redistributed here; the [NIST data-use policy](https://www.nist.gov/open/license) requires a separate rights/lineage determination before redistribution. The archived report contains only derived results.

From this Library repository:

```sh
python -B scripts/candidate_intake.py inspect examples/manual-paper-candidates/longley-r2-claim.json | cmp - examples/manual-paper-candidates/longley-intake-result.json
python -B -m unittest discover -s tests -p test_longley_manual_candidate.py -v
```

The generic intake returns UNREVIEWED and NOT_PERFORMED (it performs no calculation itself), independently of the linked prior actual standalone arithmetic report. Offline tests cross-check the exact report pin, source/dataset/claim bindings, rounding margins and negative control, original/online date distinctions, actual candidate schema/queue and non-promotion. These tests recheck recorded exact arithmetic consistency, not a raw-source replay or a native AXIOM result. The main registry and scientific canonical records are unchanged. The two records are intentionally not silently promoted into an API observation or the canonical graph.

For a new standalone arithmetic replay, use the [pinned self-authored script](https://github.com/e-gnatakis/AXIOM/blob/6bab8a86209f77a65c2bfa5748bfdebdbeb9f878/research/longley-replay/replay.py) in a checkout of the exact reviewed AXIOM commit. It has SHA-256 `f667738e107c5317a80ddbc31573577982c657a8a7dc86be75919f075e64bd94`. Obtain the [exact official source file](https://itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Longley.dat) under applicable terms, separately and locally, then:

```sh
python research/longley-replay/replay.py /path/to/Longley.dat > local-longley-report.json
cmp local-longley-report.json research/longley-replay/report.json
sha256sum local-longley-report.json
```

The Library caller actually reran the identical pinned script with the previously downloaded source on 26 December 2026: output was byte-identical to the merged report. A one-byte-mutated input exited 2 with no stdout. The offline Library CI does not contain or reacquire the dataset or perform that raw-source replay. The missing-file and one-byte-changed source controls must exit nonzero without a result. Independent scientific review, source authentication and canonical admission remain open.
