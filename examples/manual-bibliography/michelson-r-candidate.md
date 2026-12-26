# Historical Michelson measurements: separate bibliographic and dataset provenance

This example uses the new [generic manual bibliography](README.md) to record a historical reference, and the separate [candidate claim intake](../candidate-intake/README.md) to describe one verified numerical calculation. No canonical record is added.

## Bibliographic context, not source equivalence

The [Dorsey bibliographic note](dorsey-1944.json) records the publisher-provided [October 1944 issue table of contents](https://www.jstor.org/stable/i242032) of the Transactions of the American Philosophical Society 34(1), pp. 1–110: N. Ernest Dorsey, *The Velocity of Light*, DOI `10.2307/1005532`. This is a manually inspected official issue metadata record, not an API observation. No full text or redistribution rights were obtained. The [NIST Michelso dataset documentation](https://itl.nist.gov/div898/strd/univ/michelso.html) explicitly cites Dorsey 1944, Table 22, and describes 100 observations.

Separately, [R's morley dataset documentation](https://stat.ethz.ch/R-manual/R-patched/RHOME/library/datasets/html/morley.html) identifies five experiments of twenty consecutive runs in 1879, coded by subtracting 299000 km/s, and cites Michelson 1882, *Experimental Determination of the Velocity of Light: Made at the U.S. Naval Academy, Annapolis*, Astronomical Papers 1:109–145, Table 24, and Stephen M. Stigler 1977, DOI `10.1214/aos/1176343997`, Table 6. The referenced Michelson ADS identifier is `1882USNAO...1..109M`; its link currently redirects to the general SciX interface, and no DOI was independently established for this specific 1882 paper. We do not invent one, equate another publication with it, or add an unsupported identity type to the generic intake. This is not the later Michelson–Morley experiment.

These are separately documented attributions. The NIST raw ASCII request returned HTTP 403 in AXIOM's recorded environment, remains NOT_RUN and was not retried. The NIST and R raw source identity/order and historical table-lineage equivalence are **not established**. NIST's [certified values](https://itl.nist.gov/div898/strd/univ/certvalues/michelso.html) and [statistical definitions](https://itl.nist.gov/div898/strd/univ/certmethdef/michelso.html) are separately accessible metadata/method references.

The [R package license](https://www.r-project.org/Licenses/) is GPL-2 or GPL-3; the [NIST rights policy](https://www.nist.gov/open/license) separately distinguishes Standard Reference Data, employee works and third-party works. These declarations do not establish dataset-specific redistribution clearance. No data rows, papers or upstream code are copied here.

## Exact scoped candidate evidence

The [candidate](michelson-r-claim.json) concerns only the independently obtained official [R Project source revision 90766](https://svn.r-project.org/R/trunk/src/library/datasets/data/morley.tab?p=90766), 2,122 bytes SHA-256 `6247b3d5551d71e2fb882d36a8803c497397a3c0e2ca05448d2b667f537b80b2`, in exact listed row order. [AXIOM #86](https://github.com/e-gnatakis/AXIOM/pull/86), reviewed and merged at `e1a888ae2af082ae29163ebf8c600128800d34fa`, contains its actual scoped replay and independent exact internal review. The unchanged derived [report](michelson-r-report.json) SHA-256 `7daaea0daa21098b07cbd9933af62a8c4c0fd534c234fe5b3479ca79b81d9d7c` preserves actual mean `749631/2500`, sample variance `2341/375000`, lag-1 autocorrelation `2067289/3862650`; mean matches NIST metadata exactly and standard-deviation and lag-1 displays match strictly by exact rounding bounds. An adjacent false lag-1 display `0.535199668621284` is refused.

Five existing native rational checker cases test extracted singleton aggregates (four ACCEPTED and deliberate false adjacent REJECTED), not native raw-row reconstruction. The standard-deviation bound is a separate exact squared interval check. This does not estimate uncertainty, correct to vacuum speed, reproduce the physical experiment, establish NIST raw-source identity, verify a whole paper or authenticate a scientific result. The generic Library claim intake remains UNREVIEWED / NOT_PERFORMED.

Run the separate candidate and metadata intake from the Library root:

```sh
python -B scripts/manual_bibliography.py examples/manual-bibliography/dorsey-1944.json
python -B scripts/candidate_intake.py inspect examples/manual-bibliography/michelson-r-claim.json
python -B -m unittest discover -s tests -p test_michelson_manual_candidate.py -v
```

Offline tests check exact archive bytes, the embedded native assertion/report digests, the arithmetic consistency of preserved aggregates and midpoint bounds, candidate scope, provenance distinction and generic intake separation. These are not a new raw-source replay or native proof run by Library. To independently reproduce the prior native/standalone replay, independently obtain the exact R table using applicable source terms, choose the reviewed AXIOM checkout, and invoke its [pinned self-authored replay script](https://github.com/e-gnatakis/AXIOM/blob/e1a888ae2af082ae29163ebf8c600128800d34fa/research/michelson-r-replay/replay.py) following the [reviewed replay notes](https://github.com/e-gnatakis/AXIOM/blob/e1a888ae2af082ae29163ebf8c600128800d34fa/research/michelson-r-replay/README.md). No source data distributed by this intake.

Actual independent Library caller replay on 26 December 2026: one direct official R source request returned HTTP 200, exactly 2,122 bytes with the pinned SHA-256 above. The exact clean AXIOM merged checkout e1a888ae2af082ae29163ebf8c600128800d34fa ran the reviewed self-authored script locally; the resulting bytes matched both the merged AXIOM report and this archive exactly. Raw source remained local and was not committed. NIST raw source was not contacted. All three focused Library tests and independent manual/candidate CLI outputs passed. The Dorsey discovery queue SHA-256 is `92418dd7f2a0e465875cec8433f5510a238363b6f05ecabd4cc057a30eb87b59`; the separate candidate intake queue SHA-256 is `f9108061528cf3b3aa088088e6983e5a9db0193732c990fa2cb0f02ae96ec903`.
