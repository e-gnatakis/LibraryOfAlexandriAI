# USGS ComCat: reported earthquake depths in a fixed historical snapshot

This bounded seismology example describes the official returned catalog records, not all earthquakes in the world or a prediction of seismic hazard.

## Source and provenance

Credit: **U.S. Geological Survey, ANSS Comprehensive Earthquake Catalog (ComCat), US contributor**. The official [FDSN event query](https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2024-01-01T00:00:00Z&endtime=2024-03-31T23:59:59.999Z&minmagnitude=6&eventtype=earthquake&reviewstatus=reviewed&contributor=us&orderby=time-asc) fixes the UTC interval inclusive from January 1 through March 31, 2024 (millisecond precision), reported magnitude at least 6, earthquake event type, source review status `reviewed`, contributor `us`, ascending event time. The actual HTTP CSV response was dated 2026-12-26 05:06:12 UTC; retrieval and separate API version check completed at 05:06:14 UTC. [API documentation](https://earthquake.usgs.gov/fdsnws/event/1/) and [ComCat event terms](https://earthquake.usgs.gov/data/comcat/data-eventterms.php) establish query and field meanings. The official [version endpoint](https://earthquake.usgs.gov/fdsnws/event/1/version) returned `2.9.0`, not a permanent catalog data edition. Re-queries can differ when historical entries are revised; this study is of the archived bytes only.

| Artifact | Exact SHA-256 |
|---|---|
| [Original returned CSV](source.csv), 4,693 bytes | `de8aefd0428ccfecf67fae5dd2a5ce835651406197c515d5be7f59a0bfe3b99e` |
| [Original API version bytes](api-version.txt) | `6184643630b8a8075b0c62de6daf273239a389336ecdd5b7e41070668f0c81e0` |
| Original CSV header | `d0011b19654d4069505c5263bdbd23d0992301571b783f489577472ebd3a7f17` |
| [Frozen independent count/depth expectations](frozen-expectations.json) | `90521e41895515362f44f57ef5eeedbd19dad2820f7fbd6d6080c4add7ffb75c` |

The raw CSV is the USGS-produced factual tabular response, restricted to `contributor=us`; all rows were checked for `net`, `locationSource` and `magSource` exactly `us`, avoiding general claims about third-party contributions to ComCat. [USGS Copyrights and Credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits) describes U.S. public-domain treatment for agency-authored or produced information and credits, with exceptions for third-party content. This archive contains only the factual CSV and API version, not external media or third-party products. We provide attribution and record the source policy, not a dataset-specific SPDX license or independent legal reuse clearance. The candidate's dataset-specific license declaration stays null.

## Actual descriptive result

All 24 returned observations have unique event IDs, recorded type `earthquake`, status `reviewed`, and depths present. Three records have reported magnitude exactly 6. The catalog magnitude type is retained, not converted or pooled across different measurement methods. The algorithm computes median, minimum and maximum of the printed depth values using exact decimal arithmetic in km, without rounding or imputation.

| Reported magnitude type | Events | Depth present / missing | Depth min (km) | Depth median (km) | Depth max (km) | Reported magnitude range |
|---|---:|---:|---:|---:|---:|---|
| mb | 1 | 1 / 0 | 10 | 10 | 10 | 6.2–6.2 |
| mww | 23 | 23 / 0 | 9.471 | 31 | 621.081 | 6–7.5 |

`mb` is a singleton, not a distribution estimate. These are **reported hypocenter depths**, whose reference surface, uncertainty and possible fixed estimated depths vary with source method. The median can reflect model constraints rather than measured physical differences. No uncertainty propagation, independent field determination, completeness assessment, causal inference, population inference or earthquake risk forecast is performed. USGS source `reviewed` metadata does not mean Library has independently scientifically reviewed these events.

[The result](result.json) SHA-256 `aa0d794501d292fdc4976ec5615f43bf197ff6c0b9faed163c910665845172ac` retains each event's exact CSV line number and SHA-256, with complete source and version pins. The preimplementation oracle was computed separately using Python's standard-library median over exact Decimal values. Regression independently compares with that method and verifies each line hash; modified units/values, below-threshold magnitude, other source/status/type, duplicate ID, malformed row and altered raw pins reject. Even a repinned same-length ID/place change that leaves aggregate statistics unchanged fails against frozen provenance; source/version/query scope must match the independent frozen source manifest. In synthetic missing-depth parsing tests only, empty depth values are disclosed and excluded from depth statistics (including an empty stratum with null median). Actual archived source has no missing depths.

## Separate local candidate workflow

The new [candidate](candidate.json), [queue](candidate-queue.json) SHA-256 `c9fbdfe4ce8a9cb33b47883f77020a735bf4412d54c51297a28a092d9081ee79`, and [owner discovery](owner-discovery.json) SHA-256 `136d8e8d7ce187fc0363ecc8c070ee52df90349157e38863ca6ff0135d5ede74` were generated with the existing actual local intake/discovery workflow. Candidate remains UNREVIEWED, generic intake displays NOT_PERFORMED, separate arithmetic report is not an intake calculation or independent review, five obligations open (including unspecified dataset-specific license). No actual review declaration, graph mutation, canonical admission or existing fixed public artifact changes.

```sh
python -B scripts/analyze_usgs_comcat_q1.py | cmp - examples/usgs-comcat-q1/result.json
python -B scripts/owner_candidate_discovery.py --root examples/usgs-comcat-q1 \
  --candidate candidate.json --queue candidate-queue.json \
  --queue-sha256 c9fbdfe4ce8a9cb33b47883f77020a735bf4412d54c51297a28a092d9081ee79 \
  --id usgs-comcat-2024-q1-us-reviewed-depth-summary --json \
  | cmp - examples/usgs-comcat-q1/owner-discovery.json
python -B -m unittest discover -s tests -p test_usgs_comcat_q1.py -v
```
