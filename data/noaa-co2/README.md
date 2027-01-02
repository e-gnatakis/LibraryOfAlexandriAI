# NOAA global marine-surface CO₂: a descriptive decade contrast

This example adds actual Earth science data to the Library, with an explicit
claim, source artifact, calculation result and sourced graph edges. It uses
**published global marine-surface mean CO₂ dry-air mole fractions**, not the
Mauna Loa single-station series. It does not estimate climate attribution.

## Source and reuse

Credit: Xin Lan, Pieter Tans and Kirk W. Thoning, *Trends in globally-averaged
CO2 determined from NOAA Global Monitoring Laboratory measurements*, version
2026-12. [DOI 10.15138/9N0H-ZH07](https://doi.org/10.15138/9N0H-ZH07).
Refer to the [NOAA official global data/citation page](https://gml.noaa.gov/ccgg/trends/gl_data.html)
and [global measurement method summary](https://gml.noaa.gov/ccgg/trends/global.html).
The NOAA source headers request proper publication citation.

Original CSV bytes downloaded on **26 December 2026 (UTC)** from official ERDDAP,
with file creation date 16 December 2026 in both headers.

| Local source | Official source / metadata | SHA-256 |
|---|---|---|
| [Annual CSV](co2_annmean_gl.csv) | [CSV](https://erddap.gml.noaa.gov/erddap/files/greenhouse_gases_co2_trends_annual_mean_global/co2_annmean_gl.csv), [metadata](https://erddap.gml.noaa.gov/erddap/info/greenhouse_gases_co2_trends_annual_mean_global/index.html) | `7b40c6d4f208baa44259e6baafaaa3f878c6e51db3dd77b08055379f35ad0d7c` |
| [Monthly CSV](co2_mm_gl.csv) | [CSV](https://erddap.gml.noaa.gov/erddap/files/greenhouse_gases_co2_trends_monthly_global/co2_mm_gl.csv), [metadata](https://erddap.gml.noaa.gov/erddap/info/greenhouse_gases_co2_trends_monthly_global/index.html) | `d6621deed45dd49827e479b3b243ec7f13fb3f8ae2caec8d428a65cb5fdf150b` |

Both official metadata pages identify the provider's dedication as **CC0 1.0**.
The snapshots preserve original headers, acknowledgment and data warnings.
NOAA may revise earlier observations on recalibration; the exact file pins
therefore matter. This does not claim that later online files have the same bytes.

## Question and method

Compare the arithmetic mean of the ten published annual means in 1980–1989
with the ten in 2010–2019. These two complete decades were selected before
the full values were retrieved. Parse decimal strings exactly, then use
rational arithmetic to avoid binary floating-point or recurring-decimal
rounding. Independently of the annual aggregation, calculate the equal-weight
average of published monthly means for the same two periods. Require exactly
ten annual and 120 monthly keys per selected period; reject missing, duplicate
or altered input. This monthly calculation is not the NOAA aggregation
algorithm and is not independent raw measurement reproduction.

| Statistic | 1980–1989 | 2010–2019 | Later − earlier |
|---|---:|---:|---:|
| Published annual means, equal year weights | 345.161 ppm | 399.039 ppm | 53.878 ppm |
| Published monthly means, equal month weights | 345.161166… ppm | 399.038916… ppm | 53.87775 ppm |

The monthly contrast differs from the annual contrast by 0.00025 ppm. The
largest absolute annual-vs-monthly mean discrepancy in the selected years is
7/1200 ppm (about 0.005833 ppm), consistent in magnitude with rounding of
published two-decimal values. This does not prove NOAA's exact aggregation
method or the cause of the residual. No independent confidence interval
is calculated; annual/monthly values share measurement sources.

## Reproduce

From the repository root, no dependencies or network required:

```sh
python scripts/analyze_noaa_co2_decades.py | cmp - data/noaa-co2/result.json
python -m unittest discover -s tests -p test_noaa_co2_decades.py -v
python scripts/search_registry.py --show noaa-marine-co2-decade-contrast
python scripts/export_claim_evidence.py export noaa-marine-co2-decade-contrast
```

The [result JSON](result.json) gives exact per-year differences and source
pins. A modified CSV is rejected. This is a local, transparent arithmetic
calculation on published processed values, not raw sampling, new climate
science, causal attribution, independent analyst review, or canonical CVR.


A separate [finite AXIOM evidence transfer](../../experiments/finite-noaa/README.md)
archives and replays the derived annual difference in exact millippm, with a
deliberate off-by-one control. It does not revalidate the original NOAA
measurements or bind a portable CVR to the canonical scientific claim.

## Reading a successful dossier check

Both export and verify check the two CSV files and result.json against the
linked registry artifacts. Verification also compares the supplied dossier
with the local snapshot. The registry snapshot still covers all registry files.
Unrelated EXP-019/020 archives are outside this NOAA check. Use the full
evidence inspector for that audit. The 0.1 dossier bytes are unchanged.

A successful verification reports `artifacts_verified=true`. No calculation
or independent replication runs in that command. Use the separate analysis
command above to reproduce the calculation.
