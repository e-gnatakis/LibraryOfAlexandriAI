# EXP-013 — Same-Window Fixed-Frequency Projection Cross-Check

**Status:** protocol committed; dedicated workflow pending execution  
**Date:** 2026-12-16  
**Parent:** [EXP-012](EXP-012-gw150914-time-resolved-line-catalog-crosscheck.md)

## Objective

EXP-012 confirmed that the selected L1 records contain spectral power near official O1 line-catalog frequencies, but its one-second envelopes do not consistently reproduce the 0.6-second Q-map maxima at the same centre. EXP-013 compares the exact 0.6-second strain windows used by EXP-011 against fixed-frequency sinusoidal projections at the catalogued frequencies.

This is a method cross-check of the same selected windows, not an independent or blind test.

## Fixed targets and controls

Use the EXP-011 event and two candidate centres, plus paired H1/L1 local controls at offsets −64, −32, +32, and +64 seconds. Use the exact **0.6-second target interval** centred on each time, identical to the EXP-011 Q-transform target window. Require the same paired eight-second-context validity checks; record injection flags.

## Fixed frequencies

- L1 O1 comb entries: 54.1, 178.7, and 179.2 Hz.
- O1 CW injection comparison: 52.8083243585 Hz.

The two 178.7/179.2 Hz templates are separated by only 0.5 Hz. Over a 0.6-second Hann window their normalized template overlap is high, so their projections must not be interpreted as independently resolved components.

## Method

1. Download the same event and two candidate H1/L1 4096-second O1 records used by EXP-011/012 and the official L1 line catalog.
2. Record SHA-256 hashes and verify the three required catalog entries.
3. For each target/control centre and detector, extract the exact 0.6-second target window and compute a Hann-weighted complex sinusoid projection at each fixed frequency. Report the coherent amplitude estimate and squared amplitude.
4. Compute adjacent sideband projections at ±2 Hz as descriptive local references; do not treat them as independent noise estimates.
5. Compare each target with the four same-record local controls for each detector and frequency. Do not pool across records or detectors.
6. Report the normalized overlap between the 178.7 and 179.2 Hz templates.
7. Do not notch, subtract, or remove any line or injection.

## Interpretation limits

- The target windows were selected after EXP-010/011; this is not a blind test.
- A fixed-frequency projection is not a matched-filter detection statistic or significance estimate.
- The 178.7/179.2 Hz templates are highly correlated over 0.6 seconds and cannot be treated as independently resolved.
- Sideband projections are descriptive only.
- Hardware-injection conditions remain present where flags indicate them.
- No p-value, false-alarm probability, false-alarm rate, or calibrated significance is calculated.
- EXP-010 through EXP-012 remain unchanged.

## Reproducibility

- Analysis: `scripts/analyze_gw150914_exp013_fixed_frequency_projection.py`
- Tests: `tests/test_gw150914_exp013.py`
- Workflow: `.github/workflows/reproduce-gw150914-exp013-fixed-frequency.yml`
- Artifact: JSON results, source hashes, and the official L1 line catalog.
