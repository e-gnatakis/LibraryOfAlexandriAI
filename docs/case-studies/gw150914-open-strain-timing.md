# GW150914: independent timing check from public strain data

**Status:** bounded reproduction completed in Library CI  
**Experiment:** [EXP-003](../experiments/EXP-003-gw150914-open-strain.md)  
**Domain:** gravitational-wave astrophysics  
**Target:** relative H1/L1 arrival time for GW150914

## Result

Using the official GWOSC v3 4 kHz H1 and L1 strain files, the Library's whitened, band-passed cross-correlation estimated:

- **H1 minus L1: +7.32421875 ms** (30 samples at 4096 Hz).
- Positive sign means H1 is later and L1 arrived first.
- The same integer-sample lag appeared in all **9/9** combinations of three nearby event windows and three passbands.
- Absolute peak correlation coefficients ranged from **0.7168 to 0.7405**.
- The four off-source control windows produced lower absolute peak correlations, from **0.1223 to 0.2085**, with inconsistent lag signs.

This is consistent with the approximately 7 ms alignment described in the GWOSC GW150914 tutorial, which shifts and inverts L1 to align the two detector signals. The result is a reproducible timing diagnostic, not a reanalysis of the LIGO detection significance.

## Pinned source data

Official GWOSC event version: `GW150914-v3`, catalog `GWTC-1-confident`.

| Detector | File size | SHA-256 |
|---|---:|---|
| H1 | 1,040,781 bytes | `c5ea87beced5094b56b4d694f3a36e6d59f74d3a46e546b980a6a199d1f252a9` |
| L1 | 1,007,262 bytes | `9d65bde82f7ec035bea4c02228bce4acb3dcaae774c047edce71ef2ad64f1cc4` |

Both files contain 131,072 samples, GPS start 1126259447, and 4096 Hz sample rate. The analysis enforces the pinned H1/L1 SHA-256 values, detector/GPS metadata, and official 1 Hz DQ masks. The HDF5 injection masks are H1=31 and L1=23 throughout the excerpt. Because the bit `NO_CW_HW_INJ` is unset for L1, the file is not injection-free: the official GWOSC tutorial identifies a continuous-wave hardware injection in L1. The current timing pipeline decodes and reports this metadata explicitly in its result JSON, but does not isolate or remove the CW contribution. This is not evidence of a transient compact-binary hardware injection: the LIGO GW150914 detection-case report says there were no transient hardware injections at the event time, apart from the ongoing L1 CW injections, and no CW injection started, stopped, or glitched near the event. The possible effect of the persistent narrowband component on this particular cross-correlation still needs a direct sensitivity test. DATA, CBC_CAT1, and CBC_CAT2 passed in all event and control windows for both detectors. The executable result gate requires all nine event configurations to return the same 30-sample lag, inverted relative polarity, and event correlations above all four off-source controls.

Data source: https://gwosc.org/events/GW150914/  
Strain-file API: https://gwosc.org/api/v2/event-versions/GW150914-v3/strain-files  
Data license: CC BY 4.0; retain the GWOSC attribution and acknowledgement requirements.

## Method

1. Download the two official v3 32-second HDF5 files.
2. Verify detector, GPS start, sample rate, sample count, finite values, and data-quality flags.
3. Estimate a detector-specific power spectral density using Welch's method (1-second segments, 50% overlap).
4. Whiten each 32-second series in the frequency domain.
5. Apply a fourth-order zero-phase Butterworth band-pass.
6. Cross-correlate a 200 ms interval around the event, searching ±10 ms and allowing either correlation polarity.
7. Repeat across three windows and three passbands; compare with four equal-duration off-source windows.

The executable implementation is [`scripts/analyze_gw150914.py`](../../scripts/analyze_gw150914.py). The eighteen synthetic unit tests cover lag sign, inverted polarity, whitening output, DQ-mask acceptance/rejection, invalid inputs, and CW notch behavior.

## Reproduction record

- Initial dedicated workflow: [EXP-003 CI run #9](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49503632620)
- Injection-mask decoder and expanded tests: [EXP-003 CI run #11](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49504886380)
- Result artifact: `exp003-gw150914-results` (includes JSON results and SHA256 manifest)
- Injection-mask decoder and expanded tests: [EXP-003 CI run #11](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49504886380).
- Full-data workflow: [EXP-003 CI run #26](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49510092126) completed successfully. It downloaded both official GWOSC v3 files, passed all 16 GW150914 tests, ran the full analysis, and preserved JSON, PNG, and SHA-256 manifest in artifact `exp003-gw150914-results`.
- Repository-wide validation for the latest source change: [CI run #246](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49510092021) (success).

## Known injection condition

The L1 continuous-wave hardware injection is a confounder that must be quantified before treating the measured lag as robust to all instrumental contributions. The nine-window/filter stability and off-source comparisons remain valid descriptions of this particular processing run, but they do not prove that the CW injection has negligible influence. The next validation step now has an executable pre-registered test: eight O1 CW pulsar-injection reference frequencies inside 20–300 Hz are notched in L1 only (Q=1000, zero-phase), and the identical nine event configurations and four off-source controls are rerun. The frequencies are O1-start reference values, not confirmation that each individual track was active at the event epoch. The result artifact reports both baseline and notched estimates. Since notching may also remove astrophysical signal power at those frequencies, the comparison is diagnostic rather than an assumed correction.

## CW-line notch sensitivity result

The pre-registered L1-only sensitivity run passed in [EXP-003 CI run #17](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087245); the repository-wide validation passed in [run #231](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087222). The workflow applied second-order IIR notches with Q=1000 and forward-backward zero-phase filtering at eight O1-start CW injection reference frequencies between 20 and 300 Hz. This does not establish that every listed track was active at the event epoch.

| Event window (s from file start) | Passband (Hz) | Baseline \\(|r|\\) | L1 notched \\(|r|\\) | Lag |
|---|---:|---:|---:|---:|
| 15.242–15.442 | 20–300 | 0.7251 | 0.6353 | +7.3242 ms |
| 15.242–15.442 | 30–300 | 0.7380 | 0.7188 | +7.3242 ms |
| 15.242–15.442 | 40–300 | 0.7405 | 0.7360 | +7.3242 ms |
| 15.272–15.472 | 20–300 | 0.7334 | 0.6698 | +7.3242 ms |
| 15.272–15.472 | 30–300 | 0.7398 | 0.7284 | +7.3242 ms |
| 15.272–15.472 | 40–300 | 0.7394 | 0.7334 | +7.3242 ms |
| 15.302–15.502 | 20–300 | 0.7168 | 0.6511 | +7.3242 ms |
| 15.302–15.502 | 30–300 | 0.7258 | 0.7141 | +7.3242 ms |
| 15.302–15.502 | 40–300 | 0.7247 | 0.7205 | +7.3242 ms |

The lag remained exactly 30 samples in all nine configurations. Correlation amplitudes decreased in all nine event windows, by different amounts. Off-source absolute correlations changed from [0.1790, 0.2085, 0.1223, 0.1895] to [0.2439, 0.1650, 0.1240, 0.2094]. Four controls are sanity checks, not a calibrated background. The notch frequencies are reference values; Q=1000 is a sensitivity setting, not a measured physical line width. Because notching can also remove astrophysical power, this result supports only the narrow statement that the sample-grid lag is stable under this particular intervention. It does not show that the CW injection caused the original correlation or that the intervention improves detection significance.

The result artifact `exp003-gw150914-results` contains the JSON output and SHA-256 manifest.

## Interpretation and limitations

The result establishes that this particular, documented processing pipeline recovers a stable inter-detector lag of 30 samples from the pinned public data. It also recovers the expected inverted relative polarity.

It does **not** establish:
- a false-alarm probability or detection significance;
- a matched-filter likelihood or optimal arrival-time posterior;
- a new astrophysical parameter estimate;
- an independent proof of the event's astrophysical origin.

The off-source controls are sanity checks only. Four short control windows are not a calibrated noise-background distribution. The L1 CW hardware injection has not yet been isolated or ruled out as a contributor. The lag is quantized to the 4096 Hz sample grid; sub-sample timing and a fuller noise model are future work.

## References

- Abbott et al. (2016), *Observation of Gravitational Waves from a Binary Black Hole Merger*, Physical Review Letters 116, 061102. https://doi.org/10.1103/PhysRevLett.116.061102
- GWOSC, *Signal Processing with GW150914 Open Data*. https://gwosc.org/s/events/GW150914/GW150914_tutorial.html
- GWOSC event data portal. https://gwosc.org/events/GW150914/
- LIGO GW150914 detection-case report. https://dcc.ligo.org/public/0121/T1500506/010/GW150914caseS1.pdf
- GWOSC O1 hardware injections and pulsar parameters. https://gwosc.org/o1_inj/
- LIGO/Virgo O1 all-sky periodic-wave search, Table IV. https://doi.org/10.1103/PhysRevD.96.062002
- GWOSC O1 instrumental spectral lines. https://gwosc.org/o1speclines/


## Time-frequency diagnostic

The full-data artifact includes a whitened H1/L1 spectrogram over 20–300 Hz around the event epoch. Both detectors show a localized broadband power increase near the event. The overlaid maximum-power bin is discontinuous and jumps among unrelated frequency bins; it is an exploratory display of per-frame maxima, **not** a recovered chirp track. A synthetic chirp unit test confirms only that the helper follows a rising synthetic tone under controlled conditions. It does not validate the estimator on GW150914. The first continuity-constrained ridge was tested and rejected on the real data; a subsequent GWpy multi-Q transform now provides a reproducible qualitative time-frequency visualization. See the section below for its fixed event/off-source comparison and limitations. The current result remains a bounded timing reproduction, not matched-filter significance or independent astrophysical detection.


## Exploratory ridge-tracking attempt (not accepted as a chirp result)

A continuity-constrained dynamic-programming ridge was tested on both synthetic and official GWOSC full-data inputs in [EXP-003 run #27](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49511003358). The final 18-test full-data run passed in [EXP-003 CI run #30](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49511381912), including a noisy synthetic chirp with a persistent narrowband line. An earlier test assertion based on the fraction of positive steps was too strict for quantized frequency-bin plateaus; it was replaced with a frequency/time correlation criterion. On the real data, the full-window paths were not predominantly rising and did not show convincing detector-to-detector frequency agreement: the frequency/time correlations were −0.654 (H1) and −0.224 (L1), while the selected paths spanned 256 Hz and 208 Hz respectively over the 1.6-second plot interval. Positive-step fractions were only 0.157 (H1) and 0.152 (L1). Event-centered median frequencies were 64 Hz (H1) and 96 Hz (L1). These results are not a recovered astrophysical chirp track.

The candidate is retained as a tested but rejected diagnostic. We will not tune it to produce a visually appealing result. The next attempt will investigate a Q-transform or multi-resolution time-frequency representation, with pre-specified off-source controls and explicit detector-consistency checks. The bounded 30-sample timing reproduction remains the accepted EXP-003 result.


## GWpy multi-Q time-frequency reproduction

The full-data pipeline now computes a GWpy 4.2.0 multi-Q transform for H1 and L1 using Q=4–64 and 20–300 Hz, with 2 ms time and 1 Hz frequency output resolution. The input is whitened once using the Library's Welch procedure; GWpy's internal whitening is disabled. The event window is ±0.300 s around GPS 1126259462.422. Four fixed 0.600-second off-source windows (file-relative starts 3, 7, 20, and 25 seconds) are evaluated with the same full-series normalization.

| Diagnostic | H1 | L1 |
|---|---:|---:|
| Event maximum normalized Q energy | 114.75 | 63.76 |
| Peak frequency | 130 Hz | 177 Hz |
| Peak offset from event epoch | −1.99 ms | −3.99 ms |
| Maximum of four control peaks | 14.70 | 12.79 |
| Event/control maximum ratio | 7.81× | 4.98× |

The event maps show a compact upward-curving time-frequency feature in both detectors. The maximum-energy peak frequencies and timestamps differ between detectors; these peaks must not be used as an inter-detector arrival-time estimate. The established 30-sample cross-correlation remains a separate timing result.

These event/control ratios are descriptive only. Four controls do not establish a calibrated noise distribution, false-alarm probability, p-value, or detection significance. The result is not matched filtering or parameter estimation, and the known L1 continuous-wave hardware-injection condition has not been isolated in this Q-transform. The Q-transform is accepted as a reproducible qualitative visualization, not as a new independent detection claim.

The full-data analysis passed in [EXP-003 run #37](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49512605582); repository validation passed in [run #266](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49512605664). The workflow artifact ID is `16865541100`, containing JSON results and `gw150914-q-transform.png`.

GWpy references: [Q-transform example](https://gwpy.readthedocs.io/en/stable/examples/timeseries/qscan/) and [TimeSeries API](https://gwpy.readthedocs.io/en/stable/reference/gwpy.timeseries.TimeSeries/).


## Long-baseline Q-transform background check (EXP-004)

The follow-up [EXP-004](../experiments/EXP-004-gw150914-long-baseline-background.md) now uses three matched 4096-second O1 H1/L1 file pairs, a detector-specific fixed PSD estimated across all three records, and 372 common valid 0.6-second control windows (121, 123, and 128 by segment).

- H1's event maximum raw Q energy (73 Hz) ranks first, but exceeds the largest sampled control by only **3.7%** (ratio 1.037), down from 6.6% in the two-segment sample.
- L1's event maximum (180 Hz) ranks second: one sampled control exceeds the event (event/max-control ratio 0.806).
- The distant third segment has lower maximum control peaks in both detectors than the first two segments, indicating that the sampled upper-tail background varies over time.
- The L1 continuous-wave hardware-injection condition remains present in all three files. The third H1 file has a mixed NO_BURST_HW_INJ flag.

This is a descriptive time-frequency comparison, not a false-alarm probability, p-value, matched-filter significance, or independent detection. The three-segment full-data workflow passed in [EXP-004 run #14](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49516122979).
