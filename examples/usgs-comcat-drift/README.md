# Compare evolving USGS ComCat source snapshots

The [historical Q1 2024 USGS source CSV](../usgs-comcat-q1/source.csv) is immutable. A second retrieval of the same official query was actually performed on 2026-12-26; its response was dated 05:16:09 UTC and retrieval/version check completed at 05:16:15 UTC. The [exact source query](https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2024-01-01T00:00:00Z&endtime=2024-03-31T23:59:59.999Z&minmagnitude=6&eventtype=earthquake&reviewstatus=reviewed&contributor=us&orderby=time-asc) and API version endpoint returned the same CSV bytes (4,693 bytes, SHA-256 `de8aefd0428ccfecf67fae5dd2a5ce835651406197c515d5be7f59a0bfe3b99e`) and the same version `2.9.0` bytes (SHA-256 `6184643630b8a8075b0c62de6daf273239a389336ecdd5b7e41070668f0c81e0`). Actual byte comparison was equal. The historical and repeat content are identical, so the repository stores the original bytes once; the second retrieval's timestamp and observed digest are recorded in the [frozen manifest](frozen-expectations.json). This record is a retrieval observation, not cryptographic source authentication. A later retrieval may differ.

| Archived comparison | Classification | Meaning |
|---|---|---|
| [Actual repeat result](actual-repeat-result.json) | SAME_BYTES | 24 original / 24 repeated; zero added, removed or changed IDs |
| [Synthetic reordered result](synthetic-reordered-result.json) | REORDERED_IDENTICAL_ROWS | Same exact CSV header/row bytes with rows reversed; no record data change |
| [Synthetic drift result](synthetic-drift-result.json) | RECORDS_CHANGED | Artificially changed one existing record's depth and updated fields, removed one ID and inserted a fictional `ussynthetic1` ID |

**The latter two are test controls, never real revisions or earthquake events.** `synthetic-drift.csv` and `synthetic-reordered.csv` are explicitly fictional altered artifacts. The frozen manifest SHA-256 `7e385a0e909a390e1303be24841288be8012fea77863a85ed0769b6cbe91069b` was committed before implementation. The actual repeat report SHA-256 is `58e4370029f42cad438d6b12814ec5332b9d8a9de3c9858e8fed292f38073d49`; synthetic drift report `eb50db3689cf0830b6218ba280b642728ff5416033624dd7f7c2529ae037bc63`; synthetic reordered report `fd9ba73b3a3547caa223f8d3169b20ac50e23f3162a82e8b64832452a32901c0`.

## Offline compare

```sh
python -B scripts/compare_usgs_snapshot.py archived --case actual-repeat
python -B scripts/compare_usgs_snapshot.py archived --case synthetic-reordered
python -B scripts/compare_usgs_snapshot.py archived --case synthetic-drift
```

These commands replay stored comparison artifacts, not new HTTP requests. To compare an explicitly supplied local CSV with a separately retained digest, use `compare --alternate FILE --alternate-sha256 SHA256 --query-url EXACT_ORIGINAL_QUERY_URL --api-version 2.9.0`, providing the literal URL linked above. The tool checks the original immutable #87 source against its independent provenance; checks the alternate input digest, exact declared query and version profile; parses the exact header/selected fields; validates unique event IDs, contributor/source/type/review status, UTC interval, magnitude threshold/type, and numeric depth values. Bounds: at most 2 MiB / 20,000 single-line data rows. Empty header-only CSV is an allowed diagnostic (reports all historical record IDs as removed in the supplied snapshot, not inferred physical disappearance). Arbitrary multiline or malformed rows, mixed scope or Unicode control/format text fail closed. No URL is fetched, no data is overwritten, and caller-supplied query/version declarations are not authenticated.

Compared fields are exact parsed CSV strings, not numerical tolerances or inferred unit conversions. `SAME_BYTES` is exact equality; `REORDERED_IDENTICAL_ROWS` requires exact header and identical per-ID row bytes with changed order; `SERIALIZATION_ONLY` means no parsed field or ID changes but other byte representation changes (possibly along with reorder). `RECORDS_CHANGED` retains exact changed field names and values, and added/removed IDs, regardless of record ordering. The original source query specifies ascending time: an alternate out-of-order representation is flagged explicitly rather than assumed to be a genuine official reply. Report format `LIBRARY-USGS-COMCAT-SNAPSHOT-DIFF/0.1` is deterministic and includes both digests, row counts, order status and classification.

IDs refer to catalog records, not assured event identity across catalog changes; no inferred merges, physical appearance/disappearance, completeness, hazard assessment, causal inference or independent scientific review. See [the original case](../usgs-comcat-q1/README.md) for source rights, USGS attribution and depth/magnitude limitations. No registry/canonical changes.

```sh
python -B -m unittest discover -s tests -p test_usgs_snapshot_drift.py -v
```
