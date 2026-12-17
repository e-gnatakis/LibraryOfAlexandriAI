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
