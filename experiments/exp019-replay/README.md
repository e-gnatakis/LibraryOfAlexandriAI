# EXP-019 WP-C · Replay of the O1 output comparison

Two equality tests use the same frozen sample of 100 O1 records with 92 paired control windows each. These are background controls for the GW150914 study. This replay does not recompute the detector strain or estimate event significance.

| Equality tested | Equal | Different | AXIOM result |
|---|---:|---:|---|
| Recorded SHA-256 values for H1 and L1 Q-map archives | 18,400 | 0 | ACCEPTED |
| Binary64 zero-lag correlations across three bands | 2,710 | 24,890 | REJECTED |

The first differing key in lexical order is `exp018-1126080512-001/178-180Hz`. The two JSON values are 0.05012398374022666 and 0.05012398374022671. The largest absolute difference across all bands is 1.4432899320127035 × 10⁻¹⁵. The numerical cause is unresolved. No tolerance was applied. All 100 primary exceedance flags and the reported finite-population interval agreed.

A successful replay means both results, including the rejection, were reproduced. No claim has been promoted. The independent implementation shares processing stages with the baseline and does not constitute external review.

## Reproduce

From the Library root, in a Python 3.11+ virtual environment with Git installed, run

```sh
python -m pip install -r requirements-ci.txt "git+https://github.com/e-gnatakis/AXIOM.git@c11d4050ad28351cc7414a2448c99f2cc124db17"
python scripts/replay_exp019.py
python scripts/search_registry.py --impact artifact-exp019-baseline --json
```

With only the Library CI dependencies, run `python -m unittest discover -s tests -p test_exp019_replay.py -v` for the offline comparison and archive checks. AXIOM is required for fresh verification records. The [workflow](../../.github/workflows/exp019-replay.yml) also checks schema agreement.

## Inputs and interpretation

| Preserved file | Original Library run | Artifact ID | ZIP member basename |
|---|---|---:|---|
| baseline.json.xz | [EXP-018 replay](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49936416732) | 17067707828 | exp018-results.json |
| independent.json.xz | [EXP-019 WP-C](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50106118469) | 17145327088 | exp019-independent-results.json |

The second job saved its output before failing the historical exact comparison. Both XZ files contain only the original result JSON bytes, compressed losslessly. They contain digest strings for the maps. The maps themselves were not retained. The [script](../../scripts/replay_exp019.py) checks compressed and decompressed hashes and also supports `--archives BASELINE.zip INDEPENDENT.zip` with the original ZIPs. The [historical summary](../../data/exp019-independent/full-sample-comparison.json) remains unchanged, including its legacy roundoff label.

The [audit](audit.json) holds two experimental Common Verification Records, their deterministic reports and the detailed comparison. Each key combines a window ID with a detector or band. Digests become 32 bytes. Correlations use big-endian IEEE 754 binary64, including the sign of zero. The design, source digests, counts, identities and endpoint checks must pass before projection. AXIOM compares the keyed outputs, with no automatic scientific verdict.

The archive binds the exact producer revision and local comparison code. A replay verifies both records before excluding fresh timestamps and derived run IDs from the comparison. Preserve the original and use `--save NEW.json` for a new run. Check out the historical revision to reproduce an earlier implementation.

## Bound-key replay using merged AXIOM

A second local replay adds an independently derived key manifest to each
comparison, using the frozen 100-record selection lock, the analyzed generator's
literal 92-control design and window-ID convention, and the two detector or
three band labels. It reuses the existing XZ inputs and exact-byte projection;
the [handoff index](bound-key-handoff.json) pins source files, generated
projections and both deterministic report digests from the earlier audit.
No duplicate numerical archives are required.

From this Library root with the documented CI Python dependencies and a clean
local AXIOM checkout at merge commit
`27ed47d1c1fd9e761eb13450ca117a4c4200961d`:

```sh
python scripts/replay_exp019_bound_keys.py \
  --axiom-source /path/to/clean/AXIOM \
  --output-dir /path/to/new/output-outside-both-repositories
```

The wrapper validates the pinned AXIOM commit and tree, regenerates the
manifest directly from the frozen design (not the result rows), matches both
input keysets, and executes AXIOM's `run` and `recheck` CLI through a
separate output directory. Both comparisons must also match the previously
pinned deterministic report. It produces new timestamped experimental CVRs
and their raw reports; fresh record IDs/digests are expected to differ from
the observed run recorded in the handoff index, while report and keyset
digests remain stable.

Observed result: all 18,400 **recorded digest strings** match; 2,710 of
27,600 **decoded binary64 scalar values** match and 24,890 differ, with the
same first differing key and max absolute discrepancy as the archived audit.
Both offline rechecks report consistency, expected-keyset check, report-pin
check and producer-revision-field check.

These are two preserved-output comparisons, not new independent raw-strain
or Q-map reconstruction. The original arrays are absent; no numerical cause
or physical conclusion is inferred and no canonical promotion is authorized.

## Link a local AXIOM replay to the Library evidence view

After producing the bound-key replay directory above with AXIOM `27ed47d…`,
use a separate clean checkout of merged AXIOM `ea9a58cff56d5130671f39d5b104ec7cc1a06cb8`
for the local router. With the Library CI dependencies installed, from Library root:

```sh
python scripts/check_exp019_router.py \
  --axiom-source /path/to/clean/AXIOM-ea9a58c \
  --replay-dir /path/to/previous/bound-key-replay-output
```

This read-only link executes the actual `axiom-check replay-exact` method and
`inspect_evidence.py` for both comparisons. It checks all four projected inputs
against the pinned handoff, the raw report against its independent historical
digest, and the router's closed envelope schema and all six input digests.
It checks claim ID, comparator status, counters, expected-key digest and sourced
Library graph relations. The observed historical CVR bytes may match exactly;
if you regenerated the replay, fresh timestamps change its CVR digest, and the
link explicitly records that distinction. No raw archives are duplicated by this
command. No claim is promoted or proven: the `CONSISTENT` router status reports
replay consistency, including an underlying `REJECTED` comparison. The report
is not an authentication signature or a substitute for scientific review.

## Separate follow-up archive audit (26 December)

[Follow-up archive audit](FOLLOWUP_ARCHIVE_AUDIT_2026-12-26.md) independently
rechecked three original Actions ZIPs, preserving the failed comparison above.
The subsequent historical result is byte-identical to the EXP-018 baseline;
the two distinct historical fixed-order `math.fsum` sidecars also match in all
27,600 recorded scalar values. This is not a new raw-strain run, a proven cause
of the older difference, or canonical scientific verification.

## Separate synthetic numerical-contract candidate

The [experimental exact binary64 Pearson kernel](../exp019-pearson-contract/README.md) corrects observed finite-input failures of the old fsum diagnostic on explicitly synthetic extreme vectors. The old diagnostic and all archived outputs remain unchanged. The new bounded kernel computes exact represented-input correlation with independent exact rounding interval checks; it has not been applied to the historical O1 traces (not retained in these result archives) and establishes no historical cause or physical inference.
