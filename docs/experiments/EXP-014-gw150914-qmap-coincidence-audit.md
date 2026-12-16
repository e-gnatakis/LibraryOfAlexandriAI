# EXP-014 — Q-Map Morphology and Cross-Detector Coincidence Audit

**Status:** protocol committed; dedicated workflow pending execution  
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

## Reproducibility

- Analysis: `scripts/analyze_gw150914_exp014_qmap_coincidence.py`
- Tests: `tests/test_gw150914_exp014.py`
- Workflow: `.github/workflows/reproduce-gw150914-exp014-qmap-coincidence.yml`
- Input: immutable EXP-011 artifact #16963606637 from run #3.
