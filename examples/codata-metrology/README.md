# CODATA 2022 numerical rounding consistency candidate

This is a bounded metrology case using three actual published numeric
values from the NIST/CODATA 2022 recommended physical constants. It is
not an independent measurement, a new scientific discovery or a
verification of the CODATA adjustment.

## Source and terms

Source: [NIST fundamental constants](https://physics.nist.gov/cuu/Constants/),
[official ASCII table](https://physics.nist.gov/cuu/Constants/Table/allascii.txt),
retrieved 26 December 2026 UTC, SHA-256
`77fb90e66c40db3e6eb16630bc9c88e4c7c8beddbe5e71be406f2f26e3f67e67`.
The actual table header identifies the **2022 CODATA adjustment**;
the [Data.gov SRD 121 catalog](https://catalog.data.gov/dataset/nist-codata-internationally-recommended-2022-values-of-the-fundamental-physical-consta-121)
still contains older 2014 resource labels, so the exact file bytes,
header and row locators determine the version, not its catalog label.

The catalog directs readers to [NIST's terms](https://www.nist.gov/open/license),
which distinguish SRD compilations from other government data. No
blanket public-domain or open-license assertion is made for this SRD
compilation. Only three factual numeric values, their stated
uncertainties, units and exact provenance are retained; the full
source table and publisher prose are **not** bundled. Credit NIST and
CODATA; source-specific reuse review remains open.

| Quantity | Displayed value | Stated standard uncertainty | Unit | Exact source line |
| --- | ---: | ---: | --- | --- |
| Electron mass | 9.1093837139 × 10⁻³¹ | 2.8 × 10⁻⁴⁰ | kg | 107 |
| Proton mass | 1.67262192595 × 10⁻²⁷ | 5.2 × 10⁻³⁷ | kg | 288 |
| Proton–electron mass ratio | 1836.152673426 | 0.000000032 | dimensionless | 280 |

Exact normalized values, row hashes and last printed unit are in
[source-values.json](source-values.json).

## Exact rational calculation

For displayed positive masses p and e with last printed units dp and de,
use conservative closed half-last-digit rounding intervals. The
quotient lies in `[(p−dp/2)/(e+de/2), (p+dp/2)/(e−de/2)]`.
Compare that interval with the displayed ratio's own rounding interval
`[r−dr/2,r+dr/2]`. This assumes rounding to nearest displayed unit
for the numerical consistency diagnostic; it is not NIST's measurement
uncertainty or a confidence interval.

The independent rational oracle was frozen before implementation at
[e51ea85](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/e51ea85d5c57a12e13e6bffc859a95a408481573).

| Quantity | Approximate displayed interpretation |
| --- | --- |
| Quotient of displayed masses | 1836.1526734215265 |
| Mass quotient rounding interval | [1836.1526734059594, 1836.1526734370939] |
| Published ratio rounding interval | [1836.1526734255, 1836.1526734265] |
| Synthetic altered ratio interval | [1836.1526744255, 1836.1526744265] |

**Actual result:** the published ratio interval overlaps the mass quotient
interval. The deliberately shifted ratio (by 0.000001) is disjoint.
Exact fractions, the central-value difference and both predicates are
preserved in [result.json](result.json). The central displayed quotient
need not equal all digits of the separate published ratio.

The standard uncertainties in the first table are **not** rounding
bounds. CODATA values result from a correlated least-squares adjustment;
no independence, covariance propagation, statistical significance or
new measurement is inferred.

## Reproduce

From the repository root:

```sh
python -B scripts/codata_metrology.py export
```

This independently recomputes exact rational bounds from pinned factual
numeric rows; it does not fetch or recheck the full source file.
For an actual source recheck, independently obtain the exact official
table at the URL above and save outside the repository:

```sh
python -B scripts/codata_metrology.py verify-source --source-file /path/to/allascii.txt
python -B examples/integrated_demo/test_codata_metrology_replay.py --source-file /path/to/allascii.txt
```

The actual file SHA-256, edition and row locators are validated,
then the parser independently extracts the numeric values and their
stated standard uncertainties and units. Altered version or source
value fails closed. Source table not fetched during normal CI.

The [local candidate](candidate.json) passes the generic intake contract,
and the [candidate queue](candidate-queue.json) is explicitly UNREVIEWED.
The generic intake calculation field is NOT_PERFORMED *by intake itself*;
the separate arithmetic artifact above is the actual scoped calculation.
No reviewer approval, source/license endorsement, claim registration or
canonical admission. Existing reviewed graph/API/Explorer snapshots
remain unchanged.
