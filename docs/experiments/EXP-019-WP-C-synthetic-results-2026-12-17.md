# EXP-019 WP-C Synthetic Validation Results

**Date:** 17 December 2026  
**Status:** Five deterministic synthetic fixtures passed against the pinned GWpy 4.2.0 oracle.  
**Workflow:** [GitHub Actions run #50102899334](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50102899334)  
**Implementation:** `scripts/independent_qtransform.py`  
**Tests:** `tests/test_exp019_independent_qtransform.py`

## Environment and reference identity

The successful workflow recorded:

- Python 3.12.16
- NumPy 2.5.5
- SciPy 1.18.1
- GWpy 4.2.0 (test oracle only)
- Installed GWpy Q-transform module SHA-256: `21bf412ad6750a97f83ba3ae05af3ca722ef14f43a7391264c38b20d2715def4`

The independent implementation imports NumPy and SciPy only; it does not import GWpy. The test module invokes GWpy as a reference oracle.

## Frozen fixtures and acceptance

One deterministic test method evaluated five seeded 8-second, 4096-Hz fixtures:

1. 54-Hz sinusoid;
2. chirp sweeping from 35 Hz toward 220 Hz;
3. impulse displaced from the context centre;
4. stationary coloured noise;
5. mixed coloured noise, sinusoid, and chirp.

For each fixture the test required exact equality of the time and frequency coordinate arrays, identical map shape, finite values, and selected Q within [4,64]. The frozen error limits were:

- maximum absolute map difference divided by the maximum absolute reference value: less than (2\times10^{-5});
- normalized RMS map error: less than (2\times10^{-6}).

All five fixture subtests passed. The GitHub Actions job completed successfully; its test log reports one test method run and `OK`.

## Interpretation

This validates the independent implementation against the pinned reference on the five specified synthetic inputs and under the tested numerical environment. It does not by itself establish equivalence for real O1 strain, the EXP-018 whitening/data path, or the final H1/L1 statistic.

The next gate is a predeclared raw-data subset comparison. The first frozen sample record (GPS start 1126080512) and three fixed positions (first, middle, last) in its deterministic 92-control list were selected before inspecting any Q-map outcomes. The source files must match the pinned outcome-blind preflight checksums. No sample expansion is allowed until that subset is reviewed.

No p-value, false-alarm rate, detection significance, or astrophysical conclusion is claimed.


## Predeclared raw-data subset — passed

**Workflow:** [GitHub Actions run #50105099527](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50105099527)  
**Artifact:** [17139213092](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50105099527/artifacts/17139213092)  
**Artifact ZIP digest:** `sha256:41c32db533f2b758c52dcb9e6673754cfbc904e9360aac3b21b08e3298a4e9b0`  
**Extracted JSON SHA-256:** `51df61fd5abf6f9f095ed80f13292588f5f9054cf3f0e40ff3b81a1e112be572`

The subset was fixed before Q-map inspection: the first record in the frozen 100-record sample (GPS start 1126080512), with control positions 0, 45, and 91 in the deterministic 92-control GPS-order quantile list. Both source files matched the pinned outcome-blind preflight hashes:

- H1: `62bf2bdf771381d692f67a69cf2466d8689551527a78678bc82555436b4d2a16`
- L1: `d24d29b16e364c97eb5d1f1a4de8605f3945aaf4400de8fc86a40c62ea1241bb`

Results across the three centres (1126080528, 1126082544, 1126084592):

- **6/6 detector Q maps** had exact time and frequency axes and shape `280 × 300`.
- **6/6 maps were bit-for-bit equal** to the GWpy reference: maximum absolute error 0, normalized RMS error 0, and maximum relative error 0.
- The independent transform selected Q = 5.65685424949238 for all six maps.
- **9/9 final zero-lag band-trace correlations** (three bands × three paired windows) were exactly equal between independent and reference maps. The primary 20–300 Hz values were −0.26319527114821467, −0.29858876612999374, and 0.10162858866058147.

The same frozen EXP-018 per-record PSD/whitening path was intentionally held fixed so this gate isolates the Q-transform implementation. The result establishes exact agreement on this predeclared one-record/three-window subset; it does not yet establish full-sample reproduction.

## Next gate

Expand the independent transform across the full frozen 100-record sample: 9,200 paired windows and 18,400 detector Q maps. Compare every window-level band statistic, record maximum, and Q-map digest with the frozen EXP-018 baseline. Keep the same source checksums, sample lock, 92-control rule, and no-search primary endpoint.
