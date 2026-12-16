# EXP-007 — GW150914 segment-local PSD and time-slide sensitivity

**Status:** reproduced in full-data GitHub Actions run #23 and downstream time-slide run #49703353301  
**Domain:** gravitational-wave data analysis  
**Target:** GW150914, H1 and L1  
**Input data:** three matched 4096-second, 4096 Hz GWOSC O1 H1/L1 records previously screened in EXP-004

## Research question

Does the descriptive event-window Q-transform contrast survive when each 4096-second source record receives its own detector-specific power spectral density (PSD), rather than using one PSD pooled across all three records? Does the H1/L1 time-slide comparison remain unusual when each window is ranked only against controls from its own source record?

This is a methodological sensitivity study. It is not a matched-filter search, calibrated false-alarm calculation, or independent detection.

## Method

- Estimate a separate PSD for H1 and L1 within each 4096-second source record.
- Each PSD is the median of valid one-second Hann periodograms from that same record.
- Apply the record-specific PSD to event and control windows belonging to that record.
- Preserve EXP-004's 0.6-second target window, eight-second quality context, common GPS control centres, and Q-transform settings (GWpy multi-Q, Q=4–64, 20–300 Hz, 0.002 s time resolution, 1 Hz frequency resolution).
- Continue to require finite samples and DATA, CBC_CAT1, and CBC_CAT2 quality flags throughout the full context.
- Rank event and control Q-energy peaks only against controls from the same source-file interval. Do not pool raw Q-energy values across records with separately estimated PSDs.

The original global-PSD analysis remains available as a compatibility baseline. The per-record analysis is a separate sensitivity result.

## Data and PSD coverage

Three matched records were analyzed, each 4096 seconds at 4096 Hz. Source SHA-256 values:

| Detector | GPS start | SHA-256 |
|---|---:|---|
| H1 | 1126256640 | `30ad150a40c911e24652f2ffc8e7a92bb60d579531dde3160f475bb306c41a` |
| L1 | 1126256640 | `b6896cb749931cfc0c35fb01e750f1c4e6847830122f9afa5640ebc78e97f384` |
| H1 | 1126260736 | `dbe78f86a93f8a6791deb531c1365b9ce134a752e56971204640c04260502177` |
| L1 | 1126260736 | `56b209815a4019ea09e6a5259897bc131087477fa59a041c5bdd49f8432093c6` |
| H1 | 1126309888 | `e010d118c00b2b9438003f44b044f31236563d8417b05a672662302eef6d0e73` |
| L1 | 1126309888 | `7f5317a3645e891e021db458dee67d121a1f1c3cbd0fe2004bc7287de8db8892` |

Valid one-second PSD segments by source record:

| Detector | GPS 1126256640 | GPS 1126260736 | GPS 1126309888 | Total |
|---|---:|---:|---:|---:|
| H1 | 4095 | 4095 | 4094 | 12284 |
| L1 | 3907 | 3955 | 4096 | 11958 |

The first two L1 records contain NaN fractions of 4.614% and 3.442%; the distant L1 record contains no NaNs. Invalid contexts are excluded from the control set.

The overlap comparison against the pinned 32-second v3 event excerpts has correlation 1.0 in both detectors, but the samples are not bitwise identical (relative RMS difference approximately 2.8×10⁻¹²).

## Segment-local event comparison

There are 372 common valid controls overall (121, 123, and 128 by source record). The event belongs to the first record, so the primary event comparison uses its 121 same-record controls:

| Measure | H1 | L1 |
|---|---:|---:|
| Event Q-energy peak frequency | 73 Hz | 179 Hz |
| Event peak raw Q energy | 4.38117×10⁻⁷ | 1.85355×10⁻⁷ |
| Largest same-record control | 4.27322×10⁻⁷ | 9.55556×10⁻⁸ |
| Event / largest same-record control | 1.0253× | 1.9398× |
| Same-record controls at or above event | 0 / 121 | 0 / 121 |

These are descriptive within-record contrasts. The raw Q-energy magnitudes should not be compared directly between detectors or across records.

## Segment-conditioned time-slide sensitivity

The existing EXP-005 time-slide method was extended to accept EXP-007 per-record PSD output. For per-record PSD inputs, within-source-record ranks are now the **primary** ranks; pooled raw-energy ranks are not used as the primary statistic.

- Shifts: −256 to −32 seconds and +32 to +256 seconds in 32-second increments.
- Pairing: H1 at GPS centre (t) with L1 at (t+\Delta t), exact GPS centres and same source-file interval only.
- Zero lag, circular wrap, and cross-file pairing are excluded.
- Detector-specific midrank percentiles are calculated from each detector's controls in the same source record; ties receive half weight.
- Joint coincidence statistic: the minimum of the two detector percentiles.

Results:

| Measure | Result |
|---|---:|
| Valid time-slide pairs | 5,720 |
| Unique H1 windows | 372 |
| Unique L1 windows | 372 |
| Maximum reuse per detector window | 16 |
| Event H1 within-record percentile | 1.0000 |
| Event L1 within-record percentile | 1.0000 |
| Event joint statistic | **1.0000** |
| Maximum time-slide joint statistic | **0.98047** |
| Pairs at or above event statistic | **0 / 5,720** |

Pair counts by source interval: 1,848, 1,896, and 1,976. The time-slide statistic distribution has median 0.28862, 90th percentile 0.67886, 95th percentile 0.77273, 99th percentile 0.90234, and maximum 0.98047.

## Hardware-injection and quality caveats

- The L1 `NO_CW_HW_INJ` flag is unset throughout all three 4096-second records: the continuous-wave hardware-injection condition remains present.
- H1's distant record has a mixed `NO_BURST_HW_INJ` flag (set for 4094 of 4096 seconds); the other reported H1 injection flags are set throughout.
- The time-slide windows reuse the same finite set of controls up to 16 times. Therefore, 5,720 pairs are not 5,720 independent trials.
- Each source interval has only 121–128 controls per detector, giving coarse empirical ranks.
- The analysis does not isolate or remove the L1 CW injection and does not model all temporal non-stationarity or residual correlations.

## Reproduction and artifacts

- Segment-local PSD implementation and full-data reproduction: [EXP-007 workflow run #23](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49647596159), successful.
- Segment-local time-slide sensitivity, pinned to the EXP-007 artifact: [workflow run #49703353301](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703353301), successful.
- Repository validation after the implementation and test updates: [run #372](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703353333), successful.
- The time-slide workflow ran 12 deterministic tests and preserved both EXP-005 global-PSD and EXP-007 within-record outputs.
- EXP-007 result artifact ZIP SHA-256: `4e70eadd73a54baf8a33da177b4ba785fea9b2dc30659b7cea81cca295d6d950`.
- EXP-007 result JSON SHA-256: `27f25ac14a96eb6229877ba2b3ad42aa6b3c642dec615ef5b069e3d065b0ca9c`.
- EXP-007 time-slide artifact ZIP SHA-256: `68efb675a1af50946c6db9d36635cf9b93c4772fcafcfa90479ad3fdbebe8fba`.
- EXP-007 time-slide result JSON SHA-256: `883ec035df807187f22f7d97ba07977b29090a74c1092a790bc1afde3f909372`.

## Interpretation boundary

The event is the highest-ranked window in both detectors within its source record and exceeds all constructed time-slide pairs under the selected within-record rank mapping. This does **not** establish a p-value, false-alarm probability, false-alarm rate, calibrated detection significance, or independent detection. Dependence from window reuse, coarse control sampling, temporal non-stationarity, and the persistent L1 CW injection remain unresolved.

## Next experiment

Use the validated per-record PSD and per-sample quality/injection checks on a small pilot of two widely separated, high-duty-cycle O1 candidate intervals from EXP-006, alongside the event-containing interval. Do not scale to all ten candidates until the pilot confirms stable quality screening, PSD coverage, and reproducible within-record ranking.
