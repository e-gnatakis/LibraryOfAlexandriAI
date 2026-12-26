# Recorded flipper-length sample means by species

The existing [uncalculated Palmer flipper-length proposal](../candidate-intake/generic-pending.json) motivated a new, distinct bounded arithmetic result. This does not change that archived proposal, its synthetic review history, or the earlier [sex-specific body-mass sample comparison](../../data/palmer-penguins/README.md).

We reuse the original author-distributed [Palmer Penguins package CSV](https://github.com/allisonhorst/palmerpenguins/blob/8957207b78d6ccd1b4654a9dd9c9041b657478ab/inst/extdata/penguins_raw.csv) from Horst, Hill and Gorman, version 0.1.1 at exact commit `8957207b78d6ccd1b4654a9dd9c9041b657478ab`. The pinned [raw CSV](../../data/palmer-penguins/penguins_raw.csv) SHA-256 is `144f623143c9360fd77322a4f86acb06dc198814dbd2669724c63e6457b907bd`; the pinned [DESCRIPTION](../../data/palmer-penguins/UPSTREAM_DESCRIPTION) SHA-256 is `71ffb68cb47285e2ea534da56b2e9af4532148542a063868c38646bd8c990a31` and declares `License: CC0`. The upstream file is the author package, not independently matched EDI files (earlier EDI file listing returned 403). The original study is Gorman, Williams and Fraser (2014), [DOI 10.1371/journal.pone.0090081](https://doi.org/10.1371/journal.pone.0090081). Recorded 2007–2009 observations, not new measurements or independent field replication. Source license declaration is recorded, not independent legal clearance.

## Exact bounded result

Include all observations with positive integer `Flipper Length (mm)`; exclude literal `NA` in that column only. Missing sex and unrelated measurements do not exclude an observation. Equal weights within recorded species; no adjustment for age, sex, island, year or sampling design.

| Recorded species | Source rows | Included | Missing flipper | Sum (mm) | Exact sample mean (mm) |
|---|---:|---:|---:|---:|---:|
| Adélie | 152 | 151 | 1 | 28,683 | 28683/151 ≈ 189.95 |
| Chinstrap | 68 | 68 | 0 | 13,316 | 3329/17 ≈ 195.82 |
| Gentoo | 124 | 123 | 1 | 26,714 | 26714/123 ≈ 217.19 |

**344 original rows, 342 included, two missing flipper lengths.** Specifically Adélie PAL0708 sample 4 (N2A2) and Gentoo PAL0910 sample 120 (N38A2). The retained sample includes nine observations with missing sex (five Adélie, four Gentoo); this is not the earlier body-mass complete-case selection of 333 rows. Recorded lengths range 172–210 mm Adélie, 178–212 mm Chinstrap, 203–231 mm Gentoo.

Pairwise unadjusted sample mean contrasts (minuend minus subtrahend): Chinstrap−Adélie `15068/2567` mm ≈ 5.87; Gentoo−Adélie `505805/18573` mm ≈ 27.23; Gentoo−Chinstrap `44671/2091` mm ≈ 21.36. Exact reduced rational values are authoritative; approximations are rounded for readability. Missing data, sample structure and confounding may affect interpretation. No population inference, significance test, causal conclusion, biological generalization or canonical verification.

The [independent frozen arithmetic oracle](frozen-expectations.json), SHA-256 `ff88f141663947a8bb549a801f6a2ae9a99668eece5d3f5368c3595665e88010`, was checkpointed before implementation. The actual [result](result.json) SHA-256 `1be17f8307e75dcdc31b737c250d0a7bc0ebd0264c9e6ba4f978af5bda87629e` recomputes exact integer cross-products for contrasts and full sample count/missingness. Independent regression derives means separately via `csv.DictReader` and subtracts exact Fractions. Malformed unit/values, missing/truncated rows, duplicate sample/individual IDs and modified source pins are rejected, or literal NA is excluded without imputation in unpinned test-only intermediate parsing.

## Candidate workflow

The separate [candidate](candidate.json) SHA-256 `1d47de47e9036d5f6d8de3685021f231a194968ad579c68b70664c5bb99483f8` states the exact observed means. Actual intake submission and owner-local discovery produced a [queue](candidate-queue.json) SHA-256 `0d386d59242dec866a7bfea94c99218145b706a2344e4cd6686322b177d13c79` and [owner discovery output](owner-discovery.json) SHA-256 `9e7c40e67ba2b91efd0bff1b5955bf7bb079856c1ae5d9135ec6a3641ad337da`. **Candidate status UNREVIEWED, intake calculation NOT_PERFORMED by the generic intake, four open obligations, no review-history declarations.** The actual arithmetic report is separate; it neither changes generic intake status nor provides independent scientific review. No registry, fixed overlay, graph, API or canonical mutation.

```sh
python -B scripts/analyze_palmer_flipper.py | cmp - examples/palmer-flipper/result.json
python -B scripts/owner_candidate_discovery.py --root examples/palmer-flipper \
  --candidate candidate.json --queue candidate-queue.json \
  --queue-sha256 0d386d59242dec866a7bfea94c99218145b706a2344e4cd6686322b177d13c79 \
  --id palmer-penguins-flipper-length-observed-species-means --json \
  | cmp - examples/palmer-flipper/owner-discovery.json
python -B -m unittest discover -s tests -p test_palmer_flipper.py -v
```
