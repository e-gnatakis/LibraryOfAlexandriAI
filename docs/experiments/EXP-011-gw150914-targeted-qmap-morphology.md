# EXP-011 — Targeted Injection-Aware Q-Map Morphology

**Status:** executed successfully; Q-map artifact inspected  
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

## Execution results — 16 December 2026

The corrected [EXP-011 workflow run #3](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49720758850) completed successfully. It passed all four deterministic tests, downloaded all six H1/L1 source records, computed and preserved **30 full Q maps** (15 paired H1/L1 windows), and reported **zero excluded local controls**. The [machine-readable results and Q-map artifact #16963606637](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49720758850/artifacts/16963606637) were downloaded and inspected.

### Target A — 54–55 Hz L1 feature at GPS 1129732720

- L1 target maximum: **4.3991e-6 at 54 Hz**, approximately **+0.014 ms** from the window centre.
- All four local L1 controls also peak in the 54–55 Hz band. Their band maxima are 9.9980e-8, 2.4193e-7, 4.9031e-7, and 1.4226e-7. The target is **8.97×** the largest of these four local-control band maxima.
- Thus the frequency band is present in the surrounding L1 windows, but the target window contains a pronounced local amplification. The summaries do not identify whether it is a hardware-injection feature, an instrumental transient, or another cause.
- At the same target centre, H1's strongest Q-map peak is **235 Hz**, 3.2512e-8, approximately **+162 ms** from centre. H1's 54–55 Hz band maximum is 2.6371e-8. The strongest H1 and L1 peaks differ by 181 Hz and about 162 ms.

### Target B — 178 Hz L1 feature at GPS 1135873488

- L1 target maximum: **5.3913e-6 at 178 Hz**, approximately **−234 ms** from the window centre.
- The four local L1 controls have 178–180 Hz band maxima of 5.8196e-8, 3.5474e-8, 5.5564e-8, and 7.2916e-8. The target is approximately **73.9×** the largest local-control band maximum.
- The −32-second local control has a 176 Hz global peak, but its energy is only 3.5514e-8 and it occurs approximately +40 ms from that control's centre. It does not reproduce the target's large, early 178 Hz peak.
- At the target centre, H1's strongest peak is **52 Hz**, 1.1919e-7, at approximately the centre. Its 178–180 Hz band maximum is 2.0853e-8. The strongest H1 and L1 peaks differ by 126 Hz and about 234 ms.

### Event reference and injection flags

The event reference reproduces the EXP-010 peaks: H1 at 73 Hz and −15.987 ms; L1 at 179 Hz and −3.986 ms. Their strongest-peak times differ by approximately 12 ms, but their peak frequencies differ by 106 Hz. The Q-map peak summary is not a matched-filter or coherent multi-detector analysis.

The eight-second context injection flags confirm the key limitation:
- Event H1: `NO_CW_HW_INJ` set in 9/9 seconds.
- Event L1: `NO_CW_HW_INJ` set in 0/9 seconds.
- Both candidate H1 and L1 target contexts: `NO_CW_HW_INJ` set in 0/8 seconds.

Thus the two candidate target contexts and event L1 context all retain the continuous-wave hardware-injection condition. EXP-011 did not remove or model it.

### Independent O1 line-catalog cross-check

A source-level cross-check materially sharpens the interpretation. The official GWOSC **L1 O1 instrumental-line cleaning catalog** lists **54.1 Hz**, **178.7 Hz**, and **179.2 Hz** as entries marked “Line in the weird comb”. These entries sit under the catalog section headed as a set of lines formed from admixtures of 22.7 Hz and 25.6 Hz lines, attributed there to OMC length dither. See the [L1 catalog entries around 54.1 Hz](https://gwosc.org/static/speclines/o1/O1LinesToBeCleaned_L1_v3.txt) and the [entries around 178.7/179.2 Hz](https://gwosc.org/static/speclines/o1/O1LinesToBeCleaned_L1_v3.txt), plus the [GWOSC O1 instrumental-lines overview](https://gwosc.org/o1speclines/).

This is a strong frequency-level match:
- The EXP-011 L1 maximum at 54 Hz is within 0.1 Hz of the catalogued 54.1 Hz line.
- The EXP-011 candidate maximum at 178 Hz is within 0.7 Hz of the catalogued 178.7 Hz line; the event L1 maximum at 179 Hz is within 0.2 Hz of the catalogued 179.2 Hz line.
- The Q-transform uses 1 Hz frequency resolution, so it cannot resolve the 178.7 and 179.2 Hz catalogued entries separately.

The catalog's section heading attributes the listed “weird comb” to OMC length dither. This makes an instrumental-comb interpretation substantially more plausible than an astrophysical interpretation for these narrow L1 peaks. It does **not** prove that the unusually large, time-local Q energy at these GPS centres was caused by the comb or by a particular mechanism; the catalog is a frequency inventory, not a time-resolved diagnosis of these exact windows.

The O1 CW injection table separately lists a pulsar injection at approximately 52.8083 Hz, which is not the same frequency as the catalogued 54.1 Hz line. The `NO_CW_HW_INJ` flag still records that the CW injection condition is present in the relevant candidate contexts; that flag alone does not identify the source of either observed peak. See the [O1 CW injection parameters](https://gwosc.org/static/injections/o1/cw_injections.html) and the [GWOSC O1 injection documentation](https://gwosc.org/o1_inj/).

### Interpretation

EXP-011 resolves the morphology question descriptively: the 54–55 Hz feature is present in nearby L1 controls but is much stronger in the selected target window; the 178 Hz feature is a much more isolated, high-amplitude L1 peak, displaced in time from its window centre. Neither target has a corresponding same-frequency, same-time maximum in H1. These observations prioritize injection-aware instrumental investigation; they do not establish the physical origin of either feature, do not show that the two peaks share an origin, and do not support an astrophysical or significance claim.

All 30 full Q maps, source hashes, local-control summaries, and injection-context summaries are preserved in artifact #16963606637. EXP-010 remains unchanged.

## Reproducibility

- Workflow: [EXP-011 targeted Q-map workflow](../../.github/workflows/reproduce-gw150914-exp011-targeted-qmaps.yml)
- Analysis: `scripts/analyze_gw150914_exp011.py`
- Tests: `tests/test_gw150914_exp011.py`
- Workflow artifact #16963606637 contains the JSON summary, 30 full compressed Q maps, and source SHA-256 manifest.
- Data source: GWOSC, CC BY 4.0; retain GWOSC attribution and acknowledgement.
