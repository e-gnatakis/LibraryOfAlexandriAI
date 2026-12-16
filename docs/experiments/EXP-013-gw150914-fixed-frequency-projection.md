# EXP-013 — Same-Window Fixed-Frequency Projection Cross-Check

**Status:** executed successfully; machine-readable projections inspected  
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

## Execution results — 16 December 2026

The dedicated [EXP-013 workflow run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721816211) passed all four deterministic tests, downloaded the six H1/L1 source records and the official L1 line catalog, processed **30 contexts** (15 paired H1/L1 windows), and excluded zero controls. The [machine-readable artifact #16963843685](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721816211/artifacts/16963843685) was downloaded and inspected.

The normalized Hann-weighted template overlap between 178.7 and 179.2 Hz over 0.6 seconds is **0.9433**. The two projections are therefore strongly correlated and cannot be treated as independent frequency measurements in this window.

### L1 target-to-largest-local-control coherent-power ratios

| Target window | 54.1 Hz | 178.7 Hz | 179.2 Hz | 52.8083 Hz CW comparison |
|---|---:|---:|---:|---:|
| GPS 1129732720 | 0.20× | 0.46× | 0.47× | 1.01× |
| GPS 1135873488 | 4.26× | 0.52× | 0.47× | 5.83× |
| Event reference | 4.51× | 1.26× | 1.10× | 2.17× |

The first candidate's 54 Hz Q-map maximum is **not** reproduced as a coherent 54.1 Hz sinusoid in the exact same 0.6-second L1 window: its fixed-frequency projection is only 0.20× the largest local-control coherent power and its amplitude is 0.49× the mean ±2 Hz sideband amplitude.

The second candidate's 178 Hz Q-map maximum is likewise **not** reproduced as an unusually strong 178.7/179.2 Hz L1 projection: those target/local-control ratios are 0.52× and 0.47×. Instead, that same L1 window has elevated projections at 54.1 Hz (4.26×) and the 52.8083 Hz CW comparison frequency (5.83×). This is consistent with a separate low-frequency component in the window, but does not identify its source.

For the second candidate, H1 has higher 178.7/179.2 Hz projection powers than its local controls (2.43× and 1.90×), while L1 does not. The event reference has more modest H1/L1 target-to-control ratios at these frequencies (H1 1.58×/1.50×; L1 1.26×/1.10×). These amplitude-only projections do not test inter-detector phase coherence or establish a common signal.

### Interpretation

EXP-013 shows that the largest Q-map maxima are not generally explained by a simple coherent sinusoid exactly at the nearest L1 catalog frequency over the same 0.6-second interval. The frequency-level line-catalog match remains real, but it does not explain the Q-map peak amplitudes by itself. The 178.7/179.2 Hz pair is too correlated over 0.6 seconds to distinguish. The 54.1/52.8083 Hz projections are elevated in some windows, but the injection condition and overlapping frequency bands prevent source attribution.

The most defensible current interpretation is that the selected windows contain a mixture of catalogued narrowband structure and additional time-local or broadband features whose origin is unresolved. No astrophysical interpretation, matched-filter significance, p-value, FAR, or detection claim is supported. EXP-010 through EXP-012 remain unchanged.

## Reproducibility

- Analysis: `scripts/analyze_gw150914_exp013_fixed_frequency_projection.py`
- Tests: `tests/test_gw150914_exp013.py`
- Workflow: `.github/workflows/reproduce-gw150914-exp013-fixed-frequency.yml`
- Artifact: JSON results, source hashes, and the official L1 line catalog.
