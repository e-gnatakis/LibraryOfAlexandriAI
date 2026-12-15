# EXP-003 — Independent timing and chirp reconstruction from GW150914 open strain

**Status:** analysis implementation and CI workflow added; first end-to-end data run pending  
**Type:** observational-data reproduction / signal-processing study  
**Domain:** gravitational-wave astrophysics  
**Target event:** GW150914, using the public H1 and L1 calibrated strain series

## 1. Research question

Can a small, transparent analysis using only the public 4 kHz H1 and L1 strain files independently recover (a) the rising-frequency transient morphology and (b) the inter-detector arrival-time difference reported for GW150914?

The primary quantitative target is the relative arrival time. The discovery paper reports that the event reached Livingston before Hanford, with a delay of approximately 6.9 ms. This study will estimate the delay from the released strain data rather than copy it from the paper.

## 2. Primary sources and pinned data selection

- Discovery paper: Abbott et al. (LIGO Scientific Collaboration and Virgo Collaboration), *Observation of Gravitational Waves from a Binary Black Hole Merger*, Physical Review Letters 116, 061102 (2016), https://doi.org/10.1103/PhysRevLett.116.061102
- Official event data page: https://gwosc.org/events/GW150914/
- Official event-version API: https://gwosc.org/api/v2/event-versions/GW150914-v3/strain-files
- Event version: `GW150914-v3`, catalog `GWTC-1-confident`
- Detector files: 32-second, 4 kHz HDF5 strain for H1 and L1, GPS start 1126259447.
- H1: https://gwosc.org/eventapi/json/GWTC-1-confident/GW150914/v3/H-H1_GWOSC_4KHZ_R1-1126259447-32.hdf5
- L1: https://gwosc.org/eventapi/json/GWTC-1-confident/GW150914/v3/L-L1_GWOSC_4KHZ_R1-1126259447-32.hdf5

The v3 release is selected deliberately: GWOSC documents that an earlier v1 4 kHz release contained a downsampling phase error, corrected in v2 and later. The source strain data are released under CC BY 4.0; the Library must preserve attribution and the data-use acknowledgement.

## 3. Planned method

1. Download both official HDF5 files and record byte size, SHA-256, HDF5 metadata, GPS epoch, sample rate, channel names, and data-quality/injection masks.
2. Confirm that H1 and L1 series cover the same GPS interval and have the expected 4096 Hz sampling.
3. Apply a fourth-order, zero-phase Butterworth band-pass. The initial reproducible filter set is 35–350 Hz, 40–300 Hz, and 50–250 Hz.
4. Estimate relative delay with normalized absolute cross-correlation in the fixed interval 14.9–15.7 seconds after the file GPS start (the event GPS time is 15.4 seconds after the file start). Search lags from −10 to +10 ms and evaluate both correlation polarities.
5. Repeat across all three filter bands; report every estimate rather than selecting the most favorable one.
6. Run four off-source control windows (3–5, 7–9, 20–22, and 25–27 seconds after file start) with the same 35–350 Hz filter and lag range.
7. Compare the measured lag with the paper's reported value and uncertainty, while keeping the independent measurement and published reference clearly separate.

## 4. Acceptance criteria

- The raw files and metadata are pinned by SHA-256 and source URLs.
- The analysis script runs from a clean environment using documented, freely available Python packages.
- The chirp's increasing-frequency morphology is visible in both detectors after the stated processing.
- The estimated delay has the correct sign (Livingston first) and is consistent with the published approximately 6.9 ms result within the uncertainty justified by this analysis.
- A corrupted input, mismatched sample rate, or invalid data-quality interval causes an explicit failure rather than a silent result.
- Results include parameter sensitivity and off-source controls.

## 5. Scope and limitations

This experiment does **not** attempt to reproduce the published matched-filter network SNR of 24, the false-alarm rate, Bayesian source parameters, sky localization, or the full general-relativistic parameter-estimation analysis. A cross-correlation of two filtered detector time series is a deliberately narrower check. Agreement in arrival time alone is not an independent proof of astrophysical origin.

Implementation is in [scripts/analyze_gw150914.py](../../scripts/analyze_gw150914.py), with synthetic lag-sign, polarity, and input-validation tests in [tests/test_gw150914.py](../../tests/test_gw150914.py). The dedicated [GitHub Actions workflow](../../.github/workflows/reproduce-gw150914.yml) downloads the official files, records SHA-256 values, runs the tests and analysis, and preserves the machine-readable output as an artifact. No numerical result is claimed until that end-to-end workflow completes successfully and its output is inspected.

## 6. Reproducibility artifacts to add after execution

- Original H1/L1 data files or a documented retrieval-and-hash workflow, subject to repository size and licensing constraints.
- Machine-readable source manifest with exact SHA-256 values.
- Analysis script and tests for metadata, filtering, lag sign, and corrupted inputs.
- Figures: raw/filtered time series, time-frequency representation, cross-correlation around zero lag, and off-source null distribution.
- A case study distinguishing the Library's measured quantities from values quoted from the discovery paper.

## 7. References

- Abbott et al. (2016), https://doi.org/10.1103/PhysRevLett.116.061102
- GWOSC event data release, https://gwosc.org/events/GW150914/
- GWOSC technical details, https://gwosc.org/techdetails/
- GWOSC tutorials, https://gwosc.org/tutorials/
- GWOSC v3 strain-file API, https://gwosc.org/api/v2/event-versions/GW150914-v3/strain-files
