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
