# EXP-003 — Independent timing and polarity check from GW150914 open strain

**Status:** completed bounded reproduction; see [GW150914 case study](../case-studies/gw150914-open-strain-timing.md)  
**Type:** observational-data reproduction / signal-processing study  
**Domain:** gravitational-wave astrophysics  
**Target event:** GW150914, using the public H1 and L1 calibrated strain series

## 1. Research question

Can a small, transparent analysis using only the public 4 kHz H1 and L1 strain files independently recover the inter-detector arrival-time difference and relative detector polarity reported for GW150914?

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

## 3. Method executed

1. Download both official HDF5 files and record byte size, SHA-256, HDF5 metadata, GPS epoch, sample rate, channel names, and data-quality/injection masks.
2. Confirm that H1 and L1 series cover the same GPS interval and have the expected 4096 Hz sampling. Decode the 1 Hz GWOSC DQ bitmasks and require DATA, CBC_CAT1, and CBC_CAT2 to pass in every event and off-source window.
3. Inspect both data-quality and hardware-injection masks. The decoded injection masks show H1 `NO_*` flags all set (31), but L1 `NO_CW_HW_INJ` is unset throughout the 32-second file (L1 mask 23); GWOSC identifies this as a continuous-wave hardware injection. This is a known condition, not a clean no-injection dataset. Estimate each detector's noise PSD with Welch's method (1-second segments, 50% overlap), whiten the full 32-second strain series in the frequency domain, then apply a fourth-order, zero-phase Butterworth band-pass.
4. Estimate relative delay with normalized absolute cross-correlation in three equal-duration windows around the event GPS 1126259462.422 (15.422 seconds after this file's GPS start): [−0.18,+0.02], [−0.15,+0.05], and [−0.12,+0.08] seconds relative to the event. Search lags from −10 to +10 ms and evaluate both correlation polarities.
5. Repeat across 20–300 Hz, 30–300 Hz, and 40–300 Hz, reporting all nine combinations rather than selecting the most favorable one.
6. Run four equal-duration off-source control windows (starting at 3, 7, 20, and 25 seconds after file start) with the same 20–300 Hz filter and lag range.
7. Compare the measured lag with the paper's reported value and uncertainty, while keeping the independent measurement and published reference clearly separate.

## 4. Acceptance criteria

- The raw files and metadata are pinned by SHA-256 and source URLs.
- The analysis script runs from a clean environment using documented, freely available Python packages.
- The relative detector polarity is consistent across the nine event-window/filter configurations.
- The estimated delay has the correct sign (Livingston first) and is close to the published approximately 6.9–7 ms description. The 7.324 ms estimate is sample-grid quantized; this analysis does not provide a calibrated uncertainty interval.
- A corrupted input, mismatched sample rate, or invalid data-quality interval causes an explicit failure rather than a silent result.
- Results include parameter sensitivity and off-source controls.

## 5. Known hardware-injection condition

The archived HDF5 metadata records `Injmask=31` for H1 and `Injmask=23` for L1 across the 32-second excerpt. Under the GWOSC bit definitions, a set bit means the corresponding `NO_*_HW_INJ` condition passes; L1 therefore has `NO_CW_HW_INJ=0`, while the other four injection-absence flags pass. The official GWOSC tutorial explicitly notes that the released L1 data contain continuous-wave hardware injections. The current pipeline records these masks but does not remove or separately model the CW injection. This does not mean a transient compact-binary hardware injection was present: the LIGO GW150914 detection-case report states that no transient hardware injections were present at the event time, apart from the ongoing L1 CW injections, and that no CW injection started, stopped, or glitched near the event. Nevertheless, the contribution of the persistent L1 CW component to this simple cross-correlation has not yet been quantified. A follow-up must test narrowband-line mitigation and compare timing estimates before and after it; it must not silently relabel the input as injection-free.

## 6. Scope and limitations

This experiment does **not** attempt to reproduce the published matched-filter network SNR of 24, the false-alarm rate, Bayesian source parameters, sky localization, or the full general-relativistic parameter-estimation analysis. A cross-correlation of two filtered detector time series is a deliberately narrower check. Agreement in arrival time alone is not an independent proof of astrophysical origin.

Implementation is in [scripts/analyze_gw150914.py](../../scripts/analyze_gw150914.py), with synthetic lag-sign, polarity, and input-validation tests in [tests/test_gw150914.py](../../tests/test_gw150914.py). The whitening and band-pass sequence follows the data-processing approach described in the [GWOSC GW150914 open-data tutorial](https://gwosc.org/s/events/GW150914/GW150914_tutorial.html), while using the later v3 data release. The script pins both source SHA-256 values and the detector/GPS metadata, decodes both official HDF5 DQ and hardware-injection bit names, reports each injection flag as no-injection/injection-present/mixed in the result JSON, and fails closed if DATA, CBC_CAT1, or CBC_CAT2 do not pass over any analysis or control window. It also enforces the observed 30-sample lag in all nine event configurations, inverted relative polarity, and separation of the minimum event correlation from the maximum off-source control correlation. The dedicated [GitHub Actions workflow](../../.github/workflows/reproduce-gw150914.yml) downloads the official files, records SHA-256 values, runs the tests and analysis, and preserves the machine-readable output as an artifact. An initial band-pass-only run showed filter-sensitive, inconsistent lag estimates and is not accepted as a result; the pipeline was upgraded to PSD whitening. The accepted analysis protocol also tests three nearby event-window boundaries across three filter bands. The completed whitened run returned +7.32421875 ms (H1 minus L1) in all nine combinations of three event windows and three passbands; these conditions are now executable acceptance gates. Peak absolute correlations ranged from 0.7168 to 0.7405; off-source controls ranged from 0.1223 to 0.2085 and had inconsistent lag signs. The DQ flags DATA, CBC_CAT1, and CBC_CAT2 passed in every event and control window for both detectors. See the [case study](../case-studies/gw150914-open-strain-timing.md) for hashes, exact output, and limitations.

## 7. Preserved reproducibility artifacts

- Official H1/L1 data are retrieved by the workflow and pinned by SHA-256; raw files are not committed to the repository.
- The successful full-data workflow [run #26](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49510092126) downloaded both official GWOSC v3 files, ran all 19 GW150914 tests, completed metadata/timing analysis, and preserved the JSON result, PNG time-frequency plot, and SHA-256 manifest in artifact `exp003-gw150914-results`.
- The analysis script and eighteen synthetic tests cover lag sign, polarity, whitening, DQ-mask acceptance/rejection, invalid inputs, CW-notch behavior, time-frequency output, and synthetic chirp-ridge behavior.
- The [case study](../case-studies/gw150914-open-strain-timing.md) records the exact result, hashes, CI run, plot interpretation, and limitations.

## 8. Time-frequency diagnostic and remaining strengthening work

The full-data workflow now writes a whitened H1/L1 spectrogram over 20–300 Hz, centered on the event, and overlays the maximum-power frequency bin in each frame. The PNG and ridge arrays are preserved in the successful [full-data CI run #26](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49510092126). The plot shows a localized broadband power increase near the event epoch in both detectors. However, the maximum-power-bin overlay jumps among unrelated frequency bins across the window; it is dominated by whichever bin is strongest in each frame and is **not** a coherent chirp estimator. The synthetic-chirp test verifies that the helper can follow a rising tone in a controlled fixture, but does not validate it on astrophysical data. Therefore the plot is a diagnostic visualization only, not evidence that the Library has independently traced the GW150914 chirp.

Remaining strengthening work:

- The first continuity-constrained ridge candidate was tested on synthetic chirps and full GW150914 data, but its event trace was rejected as non-diagnostic (see Section 12). Do not promote its output to a recovered chirp track.
- Investigate a Q-transform or another time-frequency method with better time-frequency tiling, and compare event and off-source behavior before claiming chirp recovery.
- Estimate sub-sample timing and a defensible uncertainty interval; the current 7.324 ms estimate is quantized to the 4096 Hz sample grid.
- Expand the off-source controls into a larger, pre-specified background study; the current four windows are sanity checks only.
- Consider an independently implemented cross-check or comparison with a documented matched-filter result.

## 9. CW-line notch sensitivity result

The pre-registered sensitivity run completed successfully in [EXP-003 CI run #17](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087245), on commit `75b8e2c6035a40650b0fc39dc3ca0e5a0df60dfc`. All 14 GW150914 unit tests passed, including the three new notch-filter tests. The repository-wide validation also passed in [CI run #231](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087222).

The same eight O1-start reference frequencies were notched in L1 only, using second-order IIR notches, forward-backward zero-phase filtering, and Q=1000. Across all nine combinations of three event windows and three passbands, the estimated lag remained **+7.32421875 ms (30 samples)**. The absolute event-window correlations changed as follows:

| Event window (s from file start) | Passband (Hz) | Baseline | L1 notched | Lag unchanged |
|---|---:|---:|---:|---|
| 15.242–15.442 | 20–300 | 0.7251 | 0.6353 | yes |
| 15.242–15.442 | 30–300 | 0.7380 | 0.7188 | yes |
| 15.242–15.442 | 40–300 | 0.7405 | 0.7360 | yes |
| 15.272–15.472 | 20–300 | 0.7334 | 0.6698 | yes |
| 15.272–15.472 | 30–300 | 0.7398 | 0.7284 | yes |
| 15.272–15.472 | 40–300 | 0.7394 | 0.7334 | yes |
| 15.302–15.502 | 20–300 | 0.7168 | 0.6511 | yes |
| 15.302–15.502 | 30–300 | 0.7258 | 0.7141 | yes |
| 15.302–15.502 | 40–300 | 0.7247 | 0.7205 | yes |

Across the four off-source controls, absolute correlations changed from 0.1790, 0.2085, 0.1223, and 0.1895 to 0.2439, 0.1650, 0.1240, and 0.2094 respectively. These controls are too few to form a calibrated background distribution; their mixed response is not evidence that the notch operation improves or worsens detection significance.

**Interpretation:** the sample-grid timing estimate is robust to this particular L1-only notch intervention, while correlation amplitude is sensitive to it. This does not identify which individual CW tracks were active at the event epoch, prove that the injection caused the correlation change, or establish that the notch frequencies contain no astrophysical signal. Q=1000 is a declared sensitivity setting, not a physical estimate of the injected line widths. The test is a bounded robustness check, not a correction to the official data.

The workflow artifact `exp003-gw150914-results` preserves the machine-readable baseline and notched estimates plus the SHA-256 manifest.

## 10. References

- Abbott et al. (2016), https://doi.org/10.1103/PhysRevLett.116.061102
- GWOSC event data release, https://gwosc.org/events/GW150914/
- GWOSC technical details and injection-mask definitions, https://gwosc.org/techdetails/
- GWOSC O1 continuous-wave injection information and pulsar parameters, https://gwosc.org/o1_inj/
- LIGO/Virgo O1 all-sky periodic-wave search, Table IV (O1 CW injection frequencies), https://doi.org/10.1103/PhysRevD.96.062002
- GWOSC O1 instrumental spectral lines, https://gwosc.org/o1speclines/
- GWOSC tutorials, https://gwosc.org/tutorials/
- GWOSC v3 strain-file API, https://gwosc.org/api/v2/event-versions/GW150914-v3/strain-files


## 11. Full-data workflow and time-frequency output

The hardened download workflow completed successfully in [EXP-003 CI run #26](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49510092126) on commit `2a48c601ff61257186e892805edc5b14169fcfd8`. All eight workflow steps succeeded, including official H1/L1 data download, all 16 GW150914 tests, metadata inspection, timing estimation, and artifact preservation. The `exp003-gw150914-results` artifact contains `exp003-results.json`, `gw150914-time-frequency.png`, and `data/exp003/SHA256SUMS`.

The full-data result reproduced +7.32421875 ms in all nine baseline event configurations and preserved the earlier notch-sensitivity results. The spectrogram shows a localized broadband power increase near the event epoch in both detectors. Its unconstrained maximum-power-bin ridge is visibly discontinuous and must not be interpreted as the gravitational-wave frequency evolution. A continuity-constrained ridge/background estimator and sub-sample timing uncertainty remain open research tasks.


## 12. Continuity-constrained ridge attempt — tested and not accepted

A dynamic-programming ridge candidate was added in commit `6c19d7eae926fb99752c8cdca0844e1a049bb2b4`. It uses a 256-sample Hann window, 224-sample overlap, per-frequency robust standardization of log power against the full 32-second input, a 2500 Hz/s maximum step rate, and a smoothness penalty. The implementation first ran in [EXP-003 CI run #27](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49511003358), which passed the then-current 16 tests and completed the full-data analysis. A subsequent 18-test run exposed an overly strict synthetic-test assertion: counting positive steps penalized frequency-bin plateaus even though the recovered synthetic path had a strong positive time-frequency correlation. The test was corrected to check that correlation, and the complete 18-test full-data run passed in [EXP-003 CI run #30](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49511381912); official GWOSC files downloaded and the analysis artifact was preserved. Repository validation passed in [CI run #250](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49511003410); subsequent source validation is tracked in the current repository CI.

The synthetic test follows a rising chirp in noise with a persistent 80 Hz line. However, the full-data diagnostic did **not** recover a convincing astrophysical chirp track:

| Diagnostic | H1 | L1 |
|---|---:|---:|
| Frequency span over 1.6 s plot window | 256 Hz | 208 Hz |
| Mean standardized excess along selected path | 0.994 | 1.010 |
| Frequency/time Pearson correlation | −0.654 | −0.224 |
| Fraction of positive frequency steps | 0.157 | 0.152 |
| Fraction of negative frequency steps | 0.211 | 0.176 |
| Median tracked frequency in event-centered 15.35–15.50 s interval | 64 Hz | 96 Hz |

The paths wander across broad frequency ranges, are not predominantly rising, and do not provide a coherent, detector-consistent frequency evolution. A successful synthetic test is not evidence that the estimator is valid on astrophysical data. The ridge output is therefore retained only as a documented failed diagnostic, not as a scientific result. The original timing reproduction remains intact.

**Decision:** do not tune the ridge parameters until the desired-looking track appears. This candidate was superseded by the GWpy multi-Q transform in Section 13, which produced a clear qualitative event feature in both detectors. Statistical significance remains unestablished. Any claimed chirp track must be supported by detector consistency and background controls, not visual preference.


## 13. GWpy multi-Q transform — full-data reproduction

The rejected dynamic-programming ridge was followed by a multi-Q time-frequency analysis using **GWpy 4.2.0**. The official GWpy documentation describes the Q-transform as a standard transient time-frequency diagnostic and includes a GW150914 example ([GWpy Q-transform example](https://gwpy.readthedocs.io/en/stable/examples/timeseries/qscan/); [TimeSeries API](https://gwpy.readthedocs.io/en/stable/reference/gwpy.timeseries.TimeSeries/)).

### Fixed analysis configuration

- Input: the same SHA-256-pinned official GWOSC v3 H1/L1 4 kHz, 32-second files.
- Each detector was whitened with the Library's existing Welch PSD procedure; GWpy's internal whitening was disabled to avoid applying a second whitening stage.
- Q range: 4–64.
- Frequency range: 20–300 Hz.
- Maximum fractional mismatch: 0.2.
- Output time resolution: 2 ms; frequency resolution: 1 Hz.
- Event output interval: GPS 1126259462.122–1126259462.722 (±0.300 s around the event epoch).
- Four predeclared off-source windows per detector: file-relative seconds 3.0–3.6, 7.0–7.6, 20.0–20.6, and 25.0–25.6.
- The same full 32-second whitened series and Q-transform normalization convention were used for event and control windows.

### Full-data results

| Diagnostic | H1 | L1 |
|---|---:|---:|
| Event-window maximum normalized Q energy | 114.75 | 63.76 |
| Peak frequency | 130 Hz | 177 Hz |
| Peak GPS offset from event epoch | −1.99 ms | −3.99 ms |
| Largest off-source-window peak | 14.70 | 12.79 |
| Event peak / largest control peak | 7.81× | 4.98× |
| Event peak exceeds all four controls | Yes | Yes |

The event Q maps show a clear, compact upward-curving time-frequency feature in both detectors, qualitatively consistent with the expected inspiral-merger morphology. This is substantially more informative than the rejected maximum-bin and dynamic-programming ridge overlays. The H1 and L1 peak frequencies differ, and their individual maximum-energy timestamps are not a valid inter-detector arrival-time estimator; the existing cross-correlation result remains the separate timing diagnostic.

**Interpretation limits:** the ratios above compare maxima in one event window against maxima in only four selected off-source windows. They are descriptive controls, not a false-alarm probability, p-value, detection significance, or a population model for the detector noise. The plot is a time-frequency visualization, not a matched-filter analysis, parameter estimation, or independent detection. The known L1 continuous-wave hardware-injection condition remains relevant; the current Q-transform has not isolated or removed that contribution.

### Reproducibility

- [Full-data Q-transform workflow run #37](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49512605582) — all workflow steps succeeded, including official data download, 19 GW tests, Q-transform analysis, and artifact preservation.
- [Repository validation run #266](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49512605664) — passed.
- The `exp003-gw150914-results` artifact (ID `16865541100`) contains the machine-readable JSON, the original spectrogram, the new `gw150914-q-transform.png`, and source SHA-256 manifest.

**Decision:** accept the Q-transform as a reproducible qualitative time-frequency visualization for this event and preserve its fixed off-source comparisons. Do not promote the descriptive peak ratios to statistical significance. The next rigorous step is a calibrated background study (many valid off-source trials or time slides, with careful treatment of nonstationarity and the L1 CW injection), followed separately by sub-sample timing uncertainty.


## 14. Long-baseline background follow-up

The initial four-control Q-transform comparison is superseded for background interpretation by [EXP-004](EXP-004-gw150914-long-baseline-background.md), which uses two contiguous 4096-second O1 H1/L1 file pairs and 244 common valid controls. H1's event peak ranked first but was only 1.066× the largest sampled control; L1 ranked second, with one control exceeding the event. These are descriptive ranks, not calibrated significance. The event-time 32-second v3 data agree with the overlapping O1 archive segment to relative RMS differences of approximately 2.8e-12 in both detectors. See the [EXP-004 extended workflow run #13](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49515492387).
