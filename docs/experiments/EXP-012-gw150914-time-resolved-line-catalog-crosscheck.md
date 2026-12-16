# EXP-012 — Time-Resolved Spectral Cross-Check of L1 O1 Comb Lines

**Status:** protocol committed; dedicated workflow pending execution  
**Date:** 2026-12-16  
**Parent:** [EXP-011](EXP-011-gw150914-targeted-qmap-morphology.md)

## Motivation

EXP-011's L1 Q-map maxima occur at 54 Hz and 178 Hz. The official GWOSC O1 L1 instrumental-line catalog lists 54.1, 178.7, and 179.2 Hz entries in its “weird comb” section, whose heading attributes that family to an admixture of 22.7 Hz and 25.6 Hz lines associated with OMC length dither. The O1 instrumental-lines overview also documents extensive narrow comb contamination in the low-frequency band.

This is a strong frequency-level match, but the catalog does not establish that the time-local Q-energy excesses at the selected GPS centres were caused by those lines. EXP-012 tests the frequency match and the local amplitude envelope at higher frequency resolution, without removing or notching anything.

## Fixed targets and controls

Use the same three target centres as EXP-011:
- Event reference: GPS 1126259462.422.
- L1 54 Hz target: GPS 1129732720.
- L1 178 Hz target: GPS 1135873488.

For each target, attempt paired H1/L1 contexts at the target and offsets −64, −32, +32, +64 seconds. Use the same eight-second context and paired finite-sample / DATA / CBC_CAT1 / CBC_CAT2 validity requirements as EXP-011. Invalid local controls are recorded; a target failing validity aborts the run.

## Fixed frequency references

- L1 O1 instrumental-comb entries: **54.1, 178.7, 179.2 Hz**.
- O1 CW injection comparison frequency: **52.8083243585 Hz** (published O1 pulsar parameter; a comparison frequency, not an attribution).

The L1 line-catalog entries must be parsed from the downloaded official catalog and verified exactly before the analysis proceeds. The H1 catalog is retained as a detector comparison source.

## Analysis

1. Download the same event and two candidate 4096-second H1/L1 O1 records used by EXP-011, plus the official O1 H1 and L1 line-catalog text files.
2. Record SHA-256 hashes for all six strain files and both line catalogs.
3. For each eight-second target/control context, calculate an unwhitened Hann periodogram. Its 0.125 Hz bin spacing is sufficient to distinguish the 178.7 and 179.2 Hz reference entries.
4. Report nearest-bin PSD, local peak frequency/power within ±0.25 Hz, and band-integrated power around each fixed reference frequency.
5. Calculate a sliding one-second Hann-periodogram envelope at 0.25-second hops for three fixed bands: 53.1–55.1 Hz, 177.7–180.2 Hz, and 51.8–53.8 Hz. Preserve the time series of band power and report maximum, median, max/median ratio, and time of maximum.
6. Compare each target with the four local controls from the same source record and detector. Report target/local-control ratios without pooling across source records or detectors.
7. Report the per-context hardware-injection flags. Do not remove injections, notch catalog frequencies, subtract lines, or apply retrospective masks.

## Interpretation limits

- EXP-012 is a targeted follow-up selected after EXP-010/011, not a blind test.
- The official line catalog is a frequency inventory; a frequency match does not prove that a particular time-local amplitude excess was caused by the catalogued mechanism.
- The O1 CW injection flag indicates the injection condition, not the identity of a particular spectral feature.
- Eight-second PSDs and sliding one-second band powers are descriptive; nearby contexts may be correlated.
- No p-value, false-alarm probability, false-alarm rate, or calibrated detection significance is calculated.
- EXP-010 and EXP-011 remain unchanged.

## Reproducibility

- Analysis: `scripts/analyze_gw150914_exp012_line_catalog.py`
- Tests: `tests/test_gw150914_exp012.py`
- Workflow: `.github/workflows/reproduce-gw150914-exp012-line-catalog.yml`
- Artifact: JSON results, source and catalog hashes, and the per-context time-envelope arrays.
- GWOSC O1 data and line catalogs are provided under CC BY 4.0; retain the required attribution.
