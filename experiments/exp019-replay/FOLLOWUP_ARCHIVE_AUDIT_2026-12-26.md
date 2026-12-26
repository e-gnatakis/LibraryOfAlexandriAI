# EXP-019 follow-up archive audit (26 December 2026)

The historical replay compares the frozen EXP-018 baseline against an earlier
EXP-019 run that disagreed on 24,890 of 27,600 binary64 correlations. That
record remains unchanged. This audit examines **different, already completed
historical runs**, including a subsequent exact match that was recorded in
[open draft PR #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/2).

A fresh download of each original Actions ZIP was checked against its
GitHub-reported SHA-256. We independently compared the actual result JSON and
the two separate fixed-order Python `math.fsum` diagnostic sidecars, rather
than relying on the draft PR's conclusion or the comparator's status.

| Archive | Workflow run | Artifact ID |
|---|---|---|
| EXP-018 baseline | [49936416732](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49936416732) | 17067707828 |
| Earlier fsum diagnostic | [50177150003](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50177150003) | 17178064671 |
| Follow-up | [50261894476](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50261894476) | 17218191111 |

The follow-up run succeeded at commit
`811ae6523fc6cf64fadcbe59ec1a6f0002909fc4`. Its complete result JSON is
**byte-for-byte identical** to the baseline: 5,375,885 bytes, SHA-256
`7cf6f76a1ccb30286cfd3b68b837ee36ebae9593f0a33d71dcc49ca5134ac5c7`.

| Comparison | Identical values | Different values | Max absolute discrepancy |
|---|---:|---:|---:|
| Baseline vs earlier legacy correlation | 2,710 | 24,890 | 1.4432899320127035e-15 |
| Baseline vs follow-up legacy correlation | 27,600 | 0 | 0 |
| Earlier vs follow-up **fsum sidecar** | 27,600 | 0 | 0 |

All 9,200 window IDs and metadata, 100 record identities, the source
provenance and recorded 18,400 Q-map hash strings match across the three
archives. Recorded primary exceedance flags match. The earlier and follow-up
sidecars agree bit-for-bit despite their recorded different OpenBLAS
architecture dispatch (SkylakeX and Haswell, respectively); the two
historical runners report the same Python and NumPy versions. This is new
direct evidence for the diagnostic's repeatability on these particular
preserved outputs.

The earlier comparison JSON has a trailing serialization error and cannot
be parsed strictly. The original result JSON and fsum sidecar are valid,
and the audit computes its counts from those bytes rather than repairing the
historical artifact.

## Reproduce the archive inspection

Download the original ZIPs above from the respective Actions runs (the
archive pages require GitHub access; artifact IDs and SHA-256 pins are also
listed in [the deterministic report](followup-archive-audit.json)).
Keep the three ZIPs outside the repository. No need to rerun raw strain.

```sh
python scripts/audit_exp019_followup.py baseline.zip earlier.zip followup.zip > audit-new.json
cmp audit-new.json experiments/exp019-replay/followup-archive-audit.json
```

This standard-library script checks original ZIP hashes, exact ZIP member
names, JSON validity, window identity and source provenance, and compares
binary64 values via big-endian byte serialization. It fails on altered
archive bytes. It does not write to the registry.

## What this does not establish

- Raw strain, Q-map arrays and band traces were not recalculated during this
  audit and are not present in the three result archives.
- The specific cause of the earlier NumPy discrepancy is not demonstrated:
  differing runtime dispatch is a candidate explanation, not a causal test.
- Fsum remains a parallel diagnostic; it does not change the primary
  statistic, prove bitwise stability across all environments, or constitute
  an astrophysical significance result.
- The scientific endpoint is unchanged; no independent external analyst
  review or canonical admission is claimed.
