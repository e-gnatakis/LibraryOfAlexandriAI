# EXP-014 — Q-Map Morphology and Cross-Detector Coincidence Audit

**Status:** executed successfully; immutable Q-map artifact inspected  
**Date:** 2026-12-16  
**Parent:** [EXP-011](EXP-011-gw150914-targeted-qmap-morphology.md), [EXP-013](EXP-013-gw150914-fixed-frequency-projection.md)

## Objective

EXP-013 showed that fixed-frequency sinusoid projections do not generally reproduce the largest Q-map maxima. EXP-014 audits the full EXP-011 Q maps directly: how concentrated are the maxima in time and frequency, and does the paired detector show a corresponding feature in the same frequency-time neighbourhood?

## Input

Use the complete 30-map artifact from EXP-011 workflow run #3 (run ID 49720758850; artifact name exp011-gw150914-targeted-qmap-morphology). The original JSON summaries and NPZ maps are treated as immutable inputs; their source and map hashes are rechecked.

## Fixed analysis

1. For each map, extract the maximum-power time trace in the 54–55 Hz and 178–180 Hz bands and across the full 20–300 Hz range.
2. Report each trace's maximum, median, maximum/median ratio, time of maximum, total duration above 50% of its own maximum, and longest contiguous duration above that threshold.
3. For each paired H1/L1 map, evaluate the other detector's maximum within ±1 Hz and ±10 ms of the first detector's global maximum. Report that local counterpart maximum as a fraction of the counterpart detector's own global maximum.
4. Calculate descriptive cross-correlations of the H1/L1 band-power time traces over lags from −10 to +10 ms for the 54–55 Hz and 178–180 Hz bands.
5. Verify identical time/frequency grids for paired maps. Do not resample silently; fail if grids differ.

## Interpretation limits

- The target windows were selected after EXP-010/011/012/013; this is not a blind test.
- The maps use detector-specific PSD whitening and are not calibrated for direct cross-detector amplitude comparison.
- A low coincidence score does not rule out an astrophysical signal; a high score does not establish one.
- Correlations across only 0.6 seconds are descriptive and not significance estimates.
- No p-value, false-alarm probability, false-alarm rate, or detection claim is calculated.
- EXP-010 through EXP-013 remain unchanged.

## Execution results — 16 December 2026

The dedicated [EXP-014 workflow run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49722228794) passed all four deterministic tests, downloaded the immutable EXP-011 artifact from run #3, verified all 30 Q-map SHA-256 hashes, processed **15 paired H1/L1 windows**, and preserved the result. The [machine-readable artifact #16964516371](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49722228794/artifacts/16964516371) was downloaded and inspected.

### Event reference — distinct cross-detector morphology

The event reference has global Q-map maxima at H1 **73 Hz, −16 ms** and L1 **179 Hz, −4 ms**. Although the global maxima differ, the two full maps show strong descriptive alignment:
- 178–180 Hz band-trace correlation: **0.938** at a best lag of **−6 ms**.
- 20–300 Hz full-band trace correlation: **0.878** at **−4 ms**.
- 54–55 Hz band-trace correlation: **0.824** at **−8 ms**.
- The H1 map contains **76.5%** of its own global maximum within ±1 Hz/±10 ms of the L1 global peak; the L1 map contains **71.9%** of its own global maximum within the same neighbourhood of the H1 global peak.

All three event-reference band correlations exceed the corresponding maximum among the four nearby event-record controls (0.296 in 178–180 Hz, 0.504 full-band, and 0.551 in 54–55 Hz). This is a distinctive event-window morphology in these selected maps, not a calibrated statistic.

### Candidate anomalies — weak paired-detector correspondence

| Target | H1 global peak | L1 global peak | 178–180 Hz correlation | 54–55 Hz correlation | L1 peak in H1 neighbourhood | H1 peak in L1 neighbourhood |
|---|---|---|---:|---:|---:|---:|
| GPS 1129732720 | 235 Hz, +162 ms | 54 Hz, +0 ms | −0.046 | 0.267 | 9.5% | 1.2% |
| GPS 1135873488 | 52 Hz, +0 ms | 178 Hz, −234 ms | 0.106 | 0.149 | 8.6% | 1.3% |

The full-band correlations are 0.302 and 0.088 respectively. In both candidate target windows, the global maxima are strongly detector-local: the counterpart detector has little power in the same ±1 Hz/±10 ms neighbourhood. The 178–180 Hz candidate peak at GPS 1135873488 is also temporally compact: its L1 band trace remains above half of its own maximum for a longest contiguous duration of approximately **6 ms**. The event reference's global-peak band traces remain above half-maximum for approximately 56 ms in H1 and 50 ms in L1 (full 20–300 Hz traces).

### Interpretation

EXP-014 adds a useful distinction: the two candidate anomalies do **not** show the paired H1/L1 time-frequency correspondence seen in the event reference. The event maps have strong band-trace alignment at a small lag, while both candidate maxima are detector-local and occur at different frequencies/times in H1 and L1.

This is not proof that the event-reference alignment is astrophysical, nor does low candidate correspondence alone rule out an astrophysical signal. The maps are PSD-whitened separately by detector, the controls are only four nearby windows per target, the correlations are selected over a ±10 ms lag range, and the 0.6-second maps are not calibrated for significance. No p-value, FAR, or detection claim is made. EXP-010 through EXP-013 remain unchanged.

## Reproducibility

- Analysis: `scripts/analyze_gw150914_exp014_qmap_coincidence.py`
- Tests: `tests/test_gw150914_exp014.py`
- Workflow: `.github/workflows/reproduce-gw150914-exp014-qmap-coincidence.yml`
- Input: immutable EXP-011 artifact #16963606637 from run #3.
