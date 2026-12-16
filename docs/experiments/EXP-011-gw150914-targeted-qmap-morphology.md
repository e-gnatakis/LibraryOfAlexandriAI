# EXP-011 — Targeted Injection-Aware Q-Map Morphology

**Status:** protocol committed; dedicated workflow pending execution  
**Date:** 2026-12-16  
**Parent experiment:** [EXP-010](EXP-010-gw150914-o1-remaining-candidates.md)

## Objective

Inspect the time-frequency morphology of the two largest L1 control-window peaks identified after EXP-010, with paired H1 data and nearby same-record controls. The purpose is to determine whether the peaks are narrowband and persistent, isolated transients, or otherwise morphologically distinct in the sampled Q maps. This is a targeted descriptive follow-up, not a blind or independent test.

## Fixed targets

| Target group | Source record GPS start | Centre GPS | EXP-010 observation |
|---|---:|---:|---|
| Event reference | 1126256640 | 1126259462.422 | Event L1 peak near 179 Hz |
| L1 narrowband candidate | 1129730048 | 1129732720 | Largest L1 control peak, 54 Hz |
| L1 isolated candidate | 1135869952 | 1135873488 | Largest L1 control peak, 178 Hz |

The event is retained as a reference morphology. Candidate targets are fixed to the exact control-window centres reported by EXP-010.

## Local controls

For each target centre, attempt paired H1/L1 windows at offsets **−64, −32, +32, and +64 seconds**. The target plus four local controls are evaluated using the same paired validity rules as EXP-010: finite eight-second context and DATA, CBC_CAT1, and CBC_CAT2 passing throughout. Invalid controls are excluded and recorded with a reason; a target failing validity aborts the run.

Nearby controls are intentionally local and may be temporally correlated. They are descriptive comparisons, not independent trials or a calibrated background population.

## Method

1. Download the same official GWOSC O1 4 kHz, 4096-second H1/L1 source records used by EXP-010 for the event and the two candidate intervals.
2. Record SHA-256 hashes for every downloaded source file.
3. Estimate a separate detector- and source-record-specific PSD as the median of finite, DATA/CBC_CAT1/CBC_CAT2-passing one-second Hann periodograms.
4. For every target and valid local control, use the same whitening and GWpy 4.2.0 Q-transform settings as EXP-010: Q=4–64, 20–300 Hz, 0.002-second time resolution, 1-Hz frequency resolution, eight-second context, and a 0.6-second target interval.
5. Preserve every complete, unmodified frequency-by-time Q map in a compressed NPZ file, with a SHA-256 digest. The JSON summary records the strongest spatially separated local maxima, the maximum energy and coordinates in fixed 54–55 Hz, 178–180 Hz, and 72–74 Hz bands, and paired H1/L1 peak-frequency and peak-time differences.
6. Report injection flags over each eight-second context. Do not remove injections, notch frequencies, subtract lines, or mask frequency bins.

## Predeclared interpretation limits

- EXP-011 targets were selected after observing EXP-010; this is not a blind confirmation.
- The local controls may be correlated with each other and with the target.
- Each record has its own PSD. Raw Q energy must not be compared across source records as if identically normalized.
- Frequency proximity or paired detector peak similarity alone does not establish a common physical origin.
- Hardware-injection conditions remain part of the observed data wherever the flags indicate them.
- No p-value, false-alarm probability, false-alarm rate, or calibrated detection significance is calculated.
- The primary EXP-010 results remain unchanged regardless of what EXP-011 reveals.

## Reproducibility

- Workflow: [EXP-011 targeted Q-map workflow](../../.github/workflows/reproduce-gw150914-exp011-targeted-qmaps.yml)
- Analysis: `scripts/analyze_gw150914_exp011.py`
- Tests: `tests/test_gw150914_exp011.py`
- Workflow artifacts will contain the JSON summary, full compressed Q maps, and source SHA-256 manifest.
- Data source: GWOSC, CC BY 4.0; retain GWOSC attribution and acknowledgement.
