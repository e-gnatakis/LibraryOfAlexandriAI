# EXP-010 — Remaining full-O1 candidate batch

**Status:** protocol committed; execution pending  
**Date:** 2026-12-16  
**Primary data source:** GWOSC O1, 4 kHz, 4096-second H1/L1 strain files  
**Analysis:** existing GWpy 4.2.0 multi-Q pipeline with detector- and record-specific PSDs  
**Scope:** GW150914 event record plus the five EXP-006 high-duty-cycle candidates not yet analyzed in EXP-008/009

## Objective

Complete the first-pass strain analysis of the five remaining widely separated candidates selected by the EXP-006 full-O1 metadata survey. EXP-008/009 already analyzed the event record and five of the ten metadata-selected candidate intervals (four in EXP-009 and the late candidate in EXP-008). EXP-010 analyzes the other five without changing the existing Q-transform method.

This is an exploratory background diagnostic. It is not a matched-filter search, calibrated false-alarm calculation, p-value, detection significance, or independent gravitational-wave detection.

## Candidate selection and provenance

The candidates below are the five entries in the EXP-006 `selected_pairs` list that are not among the EXP-008/009 analyzed starts.

The EXP-006 workflow artifact is ID `16927220862`, ZIP SHA-256 `f3bed4e55dbb8bf7dfe5e3b3e10295f039ca71f5800e2338b18248e157f8c36d`. Its `exp006-fullrun-candidates.json` SHA-256 is `395c3dab4c6f7f1d6240a6b5f2a7d9d85ab3551eca449416303d6a1e183b19a0`. All five selected intervals have 100% metadata archive duty cycle in both detectors. This is a coarse archive-level screen, not proof of valid strain samples or clean injection conditions.

| Role | GPS start | H1 archive duty cycle | L1 archive duty cycle |
|---|---:|---:|---:|
| Remaining candidate A | 1129730048 | 100% | 100% |
| Remaining candidate B | 1130475520 | 100% | 100% |
| Remaining candidate C | 1131765760 | 100% | 100% |
| Remaining candidate D | 1134497792 | 100% | 100% |
| Remaining candidate E | 1135869952 | 100% | 100% |

The event interval at GPS 1126256640 remains the reference record. The previously analyzed EXP-008/009 candidate starts are 1127002112, 1127690240, 1129037824, 1133129728, and 1137242112; they are not duplicated in this batch.

## Analysis protocol

1. Download the official GWOSC H1 and L1 4096-second O1 HDF5 files for the event interval and all five candidate intervals.
2. Record SHA-256 hashes for every downloaded source file before analysis. Verify the pinned 32-second event reference files against their established SHA-256 values.
3. Validate detector identity, 4096 Hz sample rate, 4096-second duration, 1 Hz data-quality masks, and 1 Hz injection masks. Reject malformed files.
4. For every candidate and detector, inspect the sample-level DATA, CBC_CAT1, and CBC_CAT2 flags; report NaN fractions and the number of valid one-second PSD segments.
5. Retain only exact common H1/L1 GPS control centers whose full 8-second context is finite and passes all required data-quality flags. The event window is excluded from controls.
6. Estimate a separate detector-specific PSD for each 4096-second record using the median of valid one-second Hann periodograms from that record alone. Never pool raw Q-transform energies across records.
7. Reuse the existing Q-transform configuration unchanged: Q=4–64, 20–300 Hz, 0.002-second time resolution, 1 Hz frequency resolution, 0.6-second target window and 8-second context.
8. Preserve injection masks as explicit per-record strata. In particular, an unset `NO_CW_HW_INJ` flag means a continuous-wave hardware-injection condition is present. Do not silently label such records as injection-free or merge strata without analysis.
9. Construct the existing 16 nonzero time slides (−256 to −32 seconds and +32 to +256 seconds), requiring exact same-file GPS pairing. Do not include zero lag, cross-file pairing, or circular wrap.
10. Report pair counts, unique windows, maximum reuse, and per-record background distributions. Reused windows make time-slide pairs dependent; pair count is not an independent-trial count.

## Interpretation constraints

- The event's primary detector ranks remain within the event-containing source record.
- Each candidate interval supplies its own descriptive background distribution; no cross-record raw-energy pooling is allowed.
- Small per-record control samples produce coarse empirical ranks.
- Zero time-slide exceedances are not a p-value, false-alarm probability, false-alarm rate, or calibrated significance estimate.
- This experiment does not reproduce the LIGO/Virgo/KAGRA collaboration detection pipeline and cannot establish an independent detection.

## Execution

The dedicated workflow is `.github/workflows/reproduce-gw150914-exp010-remaining-o1-candidates.yml`. It runs the existing background and time-slide deterministic test suites, performs the six-record analysis, computes the time-slide summaries, and preserves machine-readable JSON plus source hashes.

The workflow uses the new `--no-plot` option so this experiment produces no plots or image artifacts. The scientific analysis and machine-readable outputs remain the deliverables.

**No EXP-010 numerical result is claimed until the workflow completes successfully and its artifact is inspected.**
