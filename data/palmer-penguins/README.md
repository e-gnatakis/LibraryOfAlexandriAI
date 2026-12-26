# Palmer penguins: observed body-mass sample contrasts

A bounded descriptive ecology example using published individual field
observations, not a new experiment or a replication of the original study.
The original study is Gorman, Williams and Fraser (2014), *Ecological Sexual
Dimorphism and Environmental Variability within a Community of Antarctic
Penguins (Genus Pygoscelis)*, PLOS ONE,
[DOI 10.1371/journal.pone.0090081](https://doi.org/10.1371/journal.pone.0090081).

## Source and reuse

Raw field observations (2007–2009; adult nesting penguins from the Palmer
Archipelago) were distributed by the co-authored [palmerpenguins package](https://github.com/allisonhorst/palmerpenguins)
(Horst, Hill and Gorman). We downloaded the package's original
`inst/extdata/penguins_raw.csv`, not the simplified teaching table, at exact
[commit 8957207b78d6ccd1b4654a9dd9c9041b657478ab](https://github.com/allisonhorst/palmerpenguins/tree/8957207b78d6ccd1b4654a9dd9c9041b657478ab),
version 0.1.1. Its [pinned DESCRIPTION](UPSTREAM_DESCRIPTION) declares
`License: CC0` and credits Dr. Kristen Gorman and Palmer Station LTER.
The [package paper](https://allisonhorst.github.io/penguins_paper_distill/rjarticle/penguins.html)
explains the distribution of 344 raw observation records and primary EDI
sources.

Primary EDI packages: [Adélie 219.5](https://portal.edirepository.org/nis/mapbrowse?packageid=knb-lter-pal.219.5),
[Gentoo 220.5](https://portal.edirepository.org/nis/mapbrowse?packageid=knb-lter-pal.220.5),
[Chinstrap 221.6](https://portal.edirepository.org/nis/mapbrowse?packageid=knb-lter-pal.221.6).
The EDI PASTA data listing endpoints returned HTTP 403 during this session.
The exact author-distributed package is therefore the source of the analysis;
we do not claim independent EDI file correspondence or re-extraction.

| Local source | Upstream path | SHA-256 |
|---|---|---|
| [penguins_raw.csv](penguins_raw.csv) | [Original package CSV](https://github.com/allisonhorst/palmerpenguins/blob/8957207b78d6ccd1b4654a9dd9c9041b657478ab/inst/extdata/penguins_raw.csv) | `144f623143c9360fd77322a4f86acb06dc198814dbd2669724c63e6457b907bd` |
| [UPSTREAM_DESCRIPTION](UPSTREAM_DESCRIPTION) | [Version and license metadata](https://github.com/allisonhorst/palmerpenguins/blob/8957207b78d6ccd1b4654a9dd9c9041b657478ab/DESCRIPTION) | `71ffb68cb47285e2ea534da56b2e9af4532148542a063868c38646bd8c990a31` |

Both bytes retrieved 26 December 2026 UTC. [The frozen design](design.json),
SHA-256 `98792b04f13d406aeaeb56a0c8fab232b43f03965c6bd1430736326b87aea923`,
and both source files were checkpointed before calculation.

## Bounded analysis and actual result

Use all observations with recorded sex MALE or FEMALE and positive integer
Body Mass (g); NA in either excludes the row. No imputation or exclusion
based on unrelated columns. Contrast the exact male minus female sample mean
within each species; also calculate the difference of sample medians. These
are equally weighted within each species/sex; not estimates adjusted for age,
year, location or sampling design.

| Species | Complete female / male | Missing sex / mass / both | Excluded union | Mean difference male−female (g) | Median difference (g) |
|---|---:|---:|---:|---:|---:|
| Adélie | 73 / 73 | 6 / 1 / 1 | 6 | 49,250/73 ≈ 674.7 | 600 |
| Chinstrap | 34 / 34 | 0 / 0 / 0 | 0 | 7,000/17 ≈ 411.8 | 400 |
| Gentoo | 58 / 61 | 5 / 1 / 1 | 5 | 2,848,425/3,538 ≈ 805.1 | 800 |

Total **344 source rows, 333 complete, 11 excluded**. Exact values are
rational numbers; decimal approximations above are rounded to one decimal
only for reading. The 11 missing-sex and 2 missing-mass records overlap in
2 rows. Missingness may affect results; this is not a population or causal
inference, significance test, biological generalization or independent
reproduction of the original study's statistical methods.

## Reproduce

From the repository root, no dependencies or network:

```sh
python scripts/analyze_palmer_penguin_mass.py | cmp - data/palmer-penguins/result.json
python -m unittest discover -s tests -p test_palmer_penguin_mass.py -v
python scripts/search_registry.py --show palmer-penguin-sample-body-mass
python scripts/export_claim_evidence.py export palmer-penguin-sample-body-mass
```

The [result JSON](result.json) retains exact sample counts, sums, means,
median and exclusions for independent inspection. An independent test computes
mean differences by integer cross-products rather than the implementation's
individual mean subtraction, and checks median differences and missingness.
Duplicate identity, malformed selected values and modified source bytes
are rejected. An NA test verifies exclusion without imputation. This result
remains a Library-derived candidate; no canonical verification record or
independent scientific review is created.

## Separate arithmetic replay

[The AXIOM rational transfer](../../experiments/rational-palmer/README.md)
re-derives the complete-case group counts and integer sums from the pinned
raw CSV, then checks the exact mean contrasts using finite rational CVRs.
These are noncanonical arithmetic checks, not independent field replication
or evidence of a population-level difference.
