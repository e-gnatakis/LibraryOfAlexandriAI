# Actual flipper-specific source mapping and rational checks

The Library's [#86 recorded flipper-length candidate](../../examples/palmer-flipper/README.md), exact source revision `cd5826cd5300a35d1cd1bbfc930949bb877ef6b3`, tree `08d17a87521b761e23b52c10096b00138ff4e371`, preserves species sample means and exact contrasts. This separate, noncanonical association uses the actual [stable AXIOM #74 flipper-specific verifier](https://github.com/e-gnatakis/AXIOM/blob/84558e13e955c5fe3a8736502d36ba76563db21d/docs/PALMER_FLIPPER_SAMPLE_0.1.md) `84558e13e955c5fe3a8736502d36ba76563db21d`, tree `4344dd016854bce1dda17dd2da52d4516f167f3d`, to independently map the exact same raw rows into finite singleton rational assertions and check them. **This is not the earlier body-mass-by-sex method.**

Original [author-distributed raw CSV](../../data/palmer-penguins/penguins_raw.csv) SHA-256 `144f623143c9360fd77322a4f86acb06dc198814dbd2669724c63e6457b907bd`, package [commit 8957207b78d6ccd1b4654a9dd9c9041b657478ab](https://github.com/allisonhorst/palmerpenguins/blob/8957207b78d6ccd1b4654a9dd9c9041b657478ab/inst/extdata/penguins_raw.csv), author package version 0.1.1. Source package declares CC0; no independent legal reuse clearance. Prior [result](../../examples/palmer-flipper/result.json) SHA `1be17f8307e75dcdc31b737c250d0a7bc0ebd0264c9e6ba4f978af5bda87629e` is unchanged. Earlier field-study citation and exact source terms remain in the original case.

## Independent exact sample and mapped results

Select all positive integer `Flipper Length (mm)` values, excluding only literal NA flipper length: 344 observations, 342 included, missing Adélie PAL0708 sample4/N2A2 and Gentoo PAL0910 sample120/N38A2. Nine missing-sex rows are included (five Adélie, four Gentoo); no sex complete-case exclusion or adjustment. Exact observed sums 28,683/13,316/26,714 mm for 151/68/123 included Adélie/Chinstrap/Gentoo samples. The checker compiles each independently reduced mean or contrast using fixed singleton integer sums and coefficients 1/n, −1/m. The finite rational checker examines one exact assignment, not a population or general empirical theorem.

| Exact claim | Expected (mm) | Actual native result |
|---|---:|---|
| Adélie sample mean | 28683/151 | ACCEPTED |
| Chinstrap sample mean | 3329/17 | ACCEPTED |
| Gentoo sample mean | 26714/123 | ACCEPTED |
| Chinstrap − Adélie mean | 15068/2567 | ACCEPTED |
| Gentoo − Adélie mean | 505805/18573 | ACCEPTED |
| Gentoo − Chinstrap mean | 44671/2091 | ACCEPTED |
| Deliberately false Gentoo − Chinstrap + 1/1000 mm | 44673091/2091000 | REJECTED, counterexample actual 44671/2091 |

The seventh case deliberately asserts a different value from the calculated source contrast. It does not refute the actual correctly stated contrast and is not a recorded source value. These are sample means only; no causal, population, statistical significance, uncertainty or field replication claim. The original candidate remains **UNREVIEWED**, intake **NOT_PERFORMED**, four open obligations. AXIOM's scoped status does not establish scientific review or canonical admission.

## Inspect and actual native replay

The [independent frozen association](frozen-association.json) SHA-256 `f8df969f6470ed170f03e11a57c4eb86c20672821c0823bff017ce4925a47967` preserves seven exact original AXIOM claim, canonical singleton rational assertion and report files, existing Library source/original report/candidate/queue pins, existing rational assertion schema SHA `7af8427855059ffa150dd057cf32e2198d0b5e9b6d8dcd29dccee7504c756e73`, and independent raw CSV means/contrasts before implementation. No duplicate raw CSV or new source retrieval.

```sh
python -B scripts/palmer_flipper_axiom.py export
python -B scripts/palmer_flipper_axiom.py verify --axiom-source /path/to/clean-axiom-84558e13
```

[Export](association.json) SHA-256 `eddebcb9ea46d8a1ea0c7f3163098ac0914163caaa531bdc79cac6c2217d7376` recomputes the original Library result, reconstructs the original generic queue, independently derives group counts and rational means from CSV DictReader and exact rational assertion structure, and checks frozen native source/claim/assertion/schema/report pins and bounded outcomes. Export does not execute AXIOM. [Actual recheck](actual-recheck.json) SHA-256 `c70bbee1c7fc65147cf00faa5d97ef574c3053d5b5cdc8c329d4d94c53ebc4db` uses the clean exact AXIOM revision and actual pure `palmer_flipper.verify_bytes` method on all seven caller-pinned source/claim/assertion/schema inputs; output bytes match all seven existing native reports. Five actual invalid controls fail closed: repinned incompatible flipper units, unrelated species assertion, changed original raw source with updated digest, changed rational schema with updated digest and unreduced rational claim. Offline tests reject repinned source/assertion/native outcome/false witness/population-scope mismatches. No source identity or producer authentication, arbitrary backend/report, canonical or scientific review, graph relation or original public dossier mutation.
