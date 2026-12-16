# Project Status

**Last updated:** 2026-12-16  
**Source of truth:** checked items in [Roadmap](ROADMAP.md), plus the checked-in registries and CI runs.

This dashboard reports progress by phase. It does not combine phases into one overall percentage.

## Roadmap progress

| Phase | Completed | Progress | Current state |
|---|---:|---|---|
| 1. Reliable foundation | 4 / 7 | `██████░░░░` 57% | Core structure, evidence model, validator, and CI exist; source-by-source and license audits remain. |
| 2. Evidence-led catalogue | 3 / 6 | `█████░░░░░` 50% | Initial interdisciplinary repository set and six evidence-led case studies exist; broader scientific coverage remains. |
| 3. Library v0.1 discovery workflow | 6 / 7 | `█████████░` 86% | CLI search/inspection, relation traversal, browser prototype, and tests exist; registry contract stabilization remains. |
| 4. Research knowledge graph | 0 / 4 | `░░░░░░░░░░` 0% | Dedicated graph exploration, duplicate detection, external identifiers, and provenance versioning remain open. |
| 5. Reproducibility and analysis | 6 / 7 | `████████░░` 86% | Exact factorization and certificate reproductions are recorded; GW150914 now has six-interval segment-local PSD and time-slide pilots through EXP-010. Calibrated background modelling, formal proof integration, and independent external review remain open. |
| 6. Open research infrastructure | 0 / 4 | `░░░░░░░░░░` 0% | Stable public data/API and contributor infrastructure are future work. |

Percentages count completed checklist items within each phase; they are planning indicators, not measures of scientific quality.

## Current inventory

| Resource | Count |
|---|---:|
| Repository records | 27 |
| Scientific discovery records | 5 |
| Typed entities | 43 |
| Sourced relations | 21 |
| Automated test methods | 90 |

Counts describe checked-in records, not the number of fully audited or independently verified resources. The 90 test methods are split across the lightweight registry-validation job and specialized numerical workflows; the general job currently executes 41 tests and skips the six NumPy-dependent numerical modules.

## Repository audit — 16 December 2026

A source-level repository audit is recorded in [the 16 December project audit](reports/2026-12-16-project-audit.md). The audit snapshot recorded 74 test methods across six suites and 13 workflows; subsequent EXP-011 through EXP-014 work has increased the current total to 90 across ten suites. It also records the remaining governance and maturity gaps: no project-wide license, no direct JSON Schema enforcement in CI, incomplete source-by-source/license review, no browser end-to-end/accessibility suite, and all repository source checks dated 2026-12-15. The general CI run executes 41 tests and skips the six numerical modules that require NumPy; dedicated scientific workflows exercise those numerical suites.

The audit repaired a browser explorer defect where repository-type graph entities were rendered as full repository records. The interface now distinguishes record origin from entity type, includes six scientific-domain illustrations, a compact brand mark and favicon, and adds keyboard focus and reduced-motion styling. The README now links to the current 16 December progress report and the audit.

## Active scientific pilot

[EXP-001: AlphaTensor F₂ rank-47 reproduction](experiments/EXP-001-alphatensor-rank47-reproduction.md)

- The ProofXiv text factorization is preserved with its published content-address hash checked by CI.
- Its U/V/W arrays agree element-by-element with the separately maintained Matrix Multiplication Catalog JSON export.
- The Library's coefficient-expansion verifier checks all 4,096 tensor coefficients over F₂.
- A second in-house verifier checks all 256 matrix-unit input pairs and all 4,096 output bits.
- Both in-house methods reject deliberately corrupted factors.
- The independent Matrix Multiplication Catalog Java SymbolicVerifier returned `OK F2 : exact in F2` on the pinned catalog scheme and rejected a one-bit-corrupted copy. See [external verification CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495323892).
- A separate December 2026 preprint proves a lower bound of 39. Together with the rank-47 construction, the recorded interval is **39 ≤ R_F₂(⟨4,4,4⟩) ≤ 47**. See the [rank-39 case study](case-studies/binary-matrix-multiplication-lower-bound-39.md).
- A separate preprint proves local optimality to depth 18 for five rank-47 schemes and bounds the overlap of any rank-46 scheme with each at 28 terms. This constrains local search but is not a global lower bound. See [local-optimality case study](case-studies/alphatensor-rank47-local-optimality.md). Its v2.0 archive has been downloaded, hash-checked, ZIP-tested, and inspected; the Library reproduced one AlphaTensor depth-18 certificate in [EXP-002 CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498795483): 175,777,921 nodes, 175,252,609 rank computations, 288,336 terms peeled, one valid block, zero invalid blocks. This is not a reproduction of the full theorem or all five schemes.
- The authors' companion exact Python/C++ checks for the lower-bound proof passed in [external verification CI run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495663689), using pinned code and hash-checked inputs. The C++ finite check rejected all 80,096,448 candidate unions across its three cases.

## Cross-disciplinary reproduction — GW150914

[EXP-003](experiments/EXP-003-gw150914-open-strain.md) is complete as a bounded timing reproduction. The official GWOSC v3 H1/L1 4 kHz files were downloaded and SHA-256 pinned in successful [full-data workflow run #26](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49510092126). All 19 GW150914 tests passed, metadata inspection and timing analysis completed, and JSON/PNG/SHA-256 artifacts were preserved. DATA, CBC_CAT1, and CBC_CAT2 passed in all analysis and control windows. Nine combinations of three event windows and three whitened passbands all returned **+7.32421875 ms** (H1 minus L1), with baseline absolute correlation 0.7168–0.7405. Four off-source controls had lower baseline peak absolute correlations (0.1223–0.2085). **Injection caveat:** the recorded injection masks are H1=31 and L1=23; the unset L1 `NO_CW_HW_INJ` bit means a continuous-wave hardware injection is present, as documented by GWOSC. A pre-registered L1-only notch sensitivity test at eight O1 CW reference frequencies (Q=1000) preserved the same 30-sample lag in all nine event configurations, while reducing event correlation amplitudes. Off-source controls changed in mixed directions. This quantifies sensitivity to one declared filtering intervention, but does not identify the active tracks at event time or prove the CW injection caused the correlation change. See the [GW150914 case study](case-studies/gw150914-open-strain-timing.md), [notch sensitivity CI run #17](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087245), and [successful repository validation #231](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087222). The accompanying spectrogram shows a localized broadband increase near the event in both detectors. A first continuity-constrained dynamic-programming ridge candidate passed synthetic tests but failed to recover a predominantly rising, detector-consistent event track on the full GWOSC data; it is recorded as a rejected diagnostic, not a chirp detection. A GWpy 4.2.0 multi-Q transform (Q=4–64, 20–300 Hz) now shows a compact upward-curving time-frequency feature in both detectors. Event maximum normalized Q energy was 114.75 (H1) and 63.76 (L1), versus maximum values of 14.70 and 12.79 across four fixed off-source controls (descriptive ratios 7.81× and 4.98×). These are not false-alarm probabilities or detection significance; the L1 CW injection remains unresolved. Full-data Q-transform run #37 and artifact preservation passed. EXP-004 now uses three matched 4096-second O1 H1/L1 file pairs and 372 common valid control windows (121, 123, and 128 by segment), with a fixed PSD estimated across all three records. The successful [three-segment workflow run #14](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49516122979) preserved machine-readable results and a plot. H1's event peak ranks first but is only 1.037× the largest sampled control (3.7% margin); L1 ranks second, with one control exceeding the event (event/max-control ratio 0.806). The distant third segment has lower control maxima in both detectors, demonstrating that pooled background tails vary by segment. The complete three-segment workflow was independently repeated from a fresh runner in [EXP-004 run #20](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637225669): all official downloads and analysis steps passed, all eight source-file hashes matched run #14, and the result JSON and SHA-256 manifest were byte-for-byte identical. All three L1 files retain the continuous-wave hardware-injection condition; the third H1 file has a mixed NO_BURST_HW_INJ flag. These 372-window ranks remain descriptive, not calibrated significance. See the [EXP-004 protocol and three-segment results](experiments/EXP-004-gw150914-long-baseline-background.md). The overlapping 32-second event excerpts in the O1 archive and pinned v3 files agree to relative RMS differences of 2.84e-12 (H1) and 2.85e-12 (L1), though they are not bitwise identical; see [release-comparison workflow run #8](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514646710). These are descriptive ranks, not calibrated significance. EXP-005 now has a dedicated reproducibility workflow and a reproduced result from the independently reproduced EXP-004 run #20 artifact (byte-identical to run #14): 5,720 exact-GPS, same-file nonzero-shift pairs from 372 valid windows per detector; the event's minimum detector percentile is 0.99731, above the maximum slide statistic of 0.98253, with zero slide pairs at or above the event. Each detector window is reused up to 16 times, so these pairs are dependent and the zero-exceedance observation is not a p-value or calibrated significance. The dedicated [EXP-005 CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49636845431) verified the pinned EXP-004 artifact archive SHA-256, extracted source JSON SHA-256, passed all eleven deterministic tests, regenerated the output JSON byte-for-byte, and preserved the result artifact. A second [EXP-005 CI run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637025646) passed again and preserved the complete result JSON, source-result hash, EXP-004 plot, and source SHA-256 manifest; the regenerated JSON was byte-for-byte identical. A segment-conditioned rank sensitivity was then added: the event reaches 1.000 in both detector-specific ranks, and no time-slide pair reaches it (maximum 0.98047), using each source interval's own control distribution. The expanded eleven-test suite and sensitivity output passed in [EXP-005 CI run #4](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637488463). The final [EXP-005 CI run #5](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637873340) then consumed the fresh, independently reproduced EXP-004 run #20 artifact (rather than the older run #14 artifact) and reproduced the same final result JSON hash. Registry validation passed in [run #333](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637488382). The upstream combined EXP-004 workflow's later retry [run #17](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49631394635) still failed because the GWOSC endpoint timed out before transferring data; this does not invalidate the already preserved successful EXP-004 run #14 or the standalone EXP-005 reproduction.  See [EXP-005 protocol and reproduced result](experiments/EXP-005-gw150914-time-slide-background.md). EXP-006 has completed a metadata-only survey of the full O1 run: 1,330 matched H1/L1 4 kHz intervals, 766 meeting the 90% minimum detector duty-cycle screen, and ten widely spaced candidates at 100% duty in both detectors. The event-centred 24-hour subwindow contained no additional qualifying pairs. No new strain analysis is claimed; segment-local PSD and per-sample DQ/injection checks are prerequisites. See [EXP-006 candidate survey](experiments/EXP-006-gw150914-full-o1-background-candidate-survey.md). Sub-sample timing uncertainty, broader background sampling, and a suitable calibrated noise-background model remain open. This is a timing and time-frequency diagnostic, not a matched-filter significance reproduction.

### EXP-007 — Segment-local PSD and time-slide sensitivity

EXP-007 adds detector- and record-specific PSD estimation to the three 4096-second H1/L1 records. The successful [full-data run #23](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49647596159) passed the background tests, downloaded the official GWOSC data, completed both global-PSD and per-record-PSD analyses, and preserved the machine-readable results and plots. The per-record PSD uses the median of valid one-second Hann periodograms from each source record. The event is compared only with 121 controls from its own source interval: H1 is 1.0253× and L1 1.9398× their respective largest same-record control peaks; zero controls reached either event peak. These are descriptive ranks, not calibrated significance.

The time-slide postprocessor was corrected so per-record PSD inputs use within-source-record ranks as the primary statistic rather than pooling raw Q energies across differently normalized records. The successful [time-slide reproduction run #49703353301](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703353301) produced 5,720 exact-GPS, same-file pairs across 16 shifts. The event's within-record H1 and L1 percentiles are both 1.0000; the maximum slide statistic is 0.98047, with 0/5,720 pairs at or above the event. Windows are reused up to 16 times, so the pairs are dependent and the zero-exceedance result is not a p-value or false-alarm estimate. The L1 CW hardware-injection condition remains present. See [EXP-007 protocol and results](experiments/EXP-007-gw150914-segment-local-psd.md).

### EXP-008 — Full-O1 segment-local PSD candidate pilot

The [EXP-008 full-data run #49703781533](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703781533) successfully processed the event-containing interval and two widely separated EXP-006 candidates (GPS 1127002112 and 1137242112). The three intervals yielded 121, 128, and 128 common valid H1/L1 control windows. Candidate-file NaN fractions were zero; the event L1 file retained 4.614% NaNs, with invalid contexts excluded. Per-record PSD-valid seconds were H1 4095/4094/4096 and L1 3907/4096/4092.

Injection masks distinguish the candidates: all five inspected NO_* flags were set throughout both detectors in the early candidate; the late candidate has NO_CW_HW_INJ unset throughout in both detectors. The event interval retains the known L1 CW injection condition. The late candidate is therefore kept separately labelled rather than treated as interchangeable with the early candidate.

The downstream [per-record time-slide run #49704412587](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704412587) passed 13 deterministic tests and produced 5,800 exact-GPS, same-file pairs across the three intervals. Its per-record pair counts are 1,848 / 1,976 / 1,976; the maximum joint rank statistic is 0.96281 / 0.98047 / 0.98047. The event's within-record joint statistic is 1.0000 and no constructed pair reaches it. Each window is reused up to 16 times, so the pairs are dependent and the zero-exceedance observation is not calibrated significance. The latest repository validation passed in [run #49704412272](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704412272). See [EXP-008 protocol and results](experiments/EXP-008-gw150914-o1-candidate-pilot.md).

### EXP-009 — Expanded full-O1 segment-local PSD and time-slide pilot

The [full-data workflow](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704787520) extended the event-containing interval plus four EXP-006 candidate intervals (GPS 1127002112, 1127690240, 1129037824, and 1133129728). Five matched 4096-second H1/L1 records yielded 618 common valid control windows (121, 128, 126, 116, 127 by interval). H1 candidate files and all four candidate L1 files have zero NaN fractions; the event L1 file retains 4.614% NaNs, with invalid contexts excluded. Per-record PSD-valid seconds were H1 4095/4094/4095/3736/4094 and L1 3907/4096/4095/4096/4096.

The event is ranked only against the 121 controls in its own record. H1's event peak is 1.0253× its largest same-record control; L1's is 1.9398×. Both rank first among those controls, but the H1 margin is only 2.5%. Injection masks remain stratified: L1 CW injection is present in the event and GPS 1129037824 records; CW injection is present in both detectors at GPS 1133129728; the early two candidates are clear of the five inspected injection classes.

The dedicated [EXP-009 time-slide run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49707768193) passed all 13 deterministic tests, verified the pinned source artifact and JSON hashes, and produced 9,310 exact-GPS, same-file pairs across five records and 16 nonzero shifts. The event's within-record H1/L1 percentiles are both 1.0000; the maximum slide joint statistic is 0.98047, with zero pairs at or above the event. Per-record pair counts are 1,848 / 1,976 / 1,912 / 1,630 / 1,944. Windows are reused up to 16 times; empirical ranks are based on only 116–128 controls per detector per record. These are exploratory dependent-pair diagnostics, not calibrated significance. The workflow preserves the [EXP-009 result artifacts](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49707768193/artifacts/16958422476). See [EXP-009 protocol and results](experiments/EXP-009-gw150914-o1-expanded-candidate-pilot.md).

### EXP-014 — Q-map morphology and cross-detector coincidence audit

[EXP-014 protocol and results](experiments/EXP-014-gw150914-qmap-coincidence-audit.md) and its dedicated [workflow](../.github/workflows/reproduce-gw150914-exp014-qmap-coincidence.yml) are complete. [Workflow run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49722228794) passed all four deterministic tests, downloaded the immutable EXP-011 artifact from run #3, verified all 30 Q-map hashes, and processed 15 paired H1/L1 windows. The [machine-readable artifact #16964516371](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49722228794/artifacts/16964516371) was downloaded and inspected.

- Event reference: paired H1/L1 trace correlations 0.938 (178–180 Hz, −6 ms), 0.878 (full 20–300 Hz, −4 ms), and 0.824 (54–55 Hz, −8 ms), all above four nearby event-record controls.
- Candidate GPS 1129732720: global peaks H1 235 Hz/+162 ms and L1 54 Hz/0 ms; low paired correspondence (9.5% and 1.2% counterpart fractions).
- Candidate GPS 1135873488: global peaks H1 52 Hz/0 ms and L1 178 Hz/−234 ms; low paired correspondence (8.6% and 1.3% counterpart fractions).
- These are descriptive Q-map correlations over a short selected window, not calibrated detection statistics. Detector-specific PSD whitening and only four local controls limit interpretation.

The two candidate anomalies are detector-local in these Q maps, unlike the stronger event-reference paired morphology. This does not prove astrophysical origin or rule it out. The next step is a pre-specified larger O1 control-window study of paired H1/L1 time-frequency morphology. EXP-010 through EXP-013 remain unchanged.


### EXP-013 — Same-window fixed-frequency projection cross-check

[EXP-013 protocol and results](experiments/EXP-013-gw150914-fixed-frequency-projection.md) and its dedicated [workflow](../.github/workflows/reproduce-gw150914-exp013-fixed-frequency.yml) are complete. [Workflow run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721816211) passed all four deterministic tests, processed 30 paired H1/L1 contexts, and excluded zero controls. The [machine-readable artifact #16963843685](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721816211/artifacts/16963843685) was downloaded and inspected.

- The 178.7/179.2 Hz templates have normalized Hann overlap **0.9433** over 0.6 seconds and cannot be treated as independently resolved.
- The L1 54.1 Hz projection at GPS 1129732720 is 0.20× the largest local-control coherent power; the 178.7/179.2 Hz projections at GPS 1135873488 are 0.52×/0.47×.
- The latter candidate instead has elevated 54.1 Hz and 52.8083 Hz projections (4.26× and 5.83×), while H1 shows higher 178.7/179.2 Hz projection powers than its local controls (2.43×/1.90×).
- These amplitude-only projections do not test inter-detector phase coherence. No astrophysical or significance claim is supported.

The line-catalog frequency match does not explain the Q-map peak amplitudes by itself. The current question is the mismatch between Q-transform maxima and same-window fixed-frequency projections; EXP-010 through EXP-012 remain unchanged.


### EXP-012 — Time-resolved O1 line-catalog cross-check

[EXP-012 protocol and results](experiments/EXP-012-gw150914-time-resolved-line-catalog-crosscheck.md) and its dedicated [workflow](../.github/workflows/reproduce-gw150914-exp012-line-catalog.yml) are complete. [Workflow run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721369358) passed all four deterministic tests, verified the official L1 line-catalog entries at 54.1, 178.7, and 179.2 Hz, processed 30 paired H1/L1 contexts, and excluded zero controls. The [machine-readable artifact #16963976769](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721369358/artifacts/16963976769) was downloaded and inspected.

- Eight-second L1 periodograms confirm peaks close to the official catalog frequencies.
- The eight-second and one-second raw-PSD comparisons do not consistently reproduce the same-centre Q-map excess: e.g. the 54.1 Hz one-second centre band at GPS 1129732720 is 0.45× the largest local-control value; the 178–179 Hz centre band at GPS 1135873488 is 0.44×.
- The second candidate does show a 5.62× local-control 54 Hz one-second band at its centre, while its 178–179 Hz band is not elevated in the same one-second comparison.
- CW injection conditions remain present in both candidate detector contexts and event L1.

The frequency-level instrumental-comb match is credible, but the time-local Q-map amplitude remains unexplained by the simpler spectral envelopes. No causal attribution or significance claim is made. The next step is a same-window, short-duration spectral cross-check of the 0.6-second Q-transform target intervals. EXP-010 and EXP-011 remain unchanged.


### EXP-011 — Targeted injection-aware Q-map morphology

[EXP-011 protocol and results](experiments/EXP-011-gw150914-targeted-qmap-morphology.md) and its dedicated [workflow](../.github/workflows/reproduce-gw150914-exp011-targeted-qmaps.yml) are complete. [Workflow run #3](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49720758850) passed all four deterministic tests, processed the event reference and two EXP-010 extreme-window records, generated 30 full Q maps across 15 paired H1/L1 windows, and excluded zero local controls. The [machine-readable results and Q-map artifact #16963606637](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49720758850/artifacts/16963606637) were downloaded and inspected.

- At GPS 1129732720, the L1 54 Hz target peak is 4.3991e-6, 8.97× the largest 54–55 Hz band maximum in four nearby L1 controls. The band itself is present in all four controls.
- At GPS 1135873488, the L1 178 Hz peak is 5.3913e-6, approximately 73.9× the largest 178–180 Hz band maximum in four nearby L1 controls; it occurs about 234 ms before the window centre.
- Neither candidate target has a corresponding same-frequency, same-time maximum in H1.
- `NO_CW_HW_INJ` is set in 0/8 seconds in both candidate detector contexts and 0/9 seconds in event L1; event H1 has it set in 9/9 seconds.

The official GWOSC O1 L1 line catalog independently lists 54.1, 178.7, and 179.2 Hz in its “weird comb” section, whose heading associates the comb with OMC length dither. These frequencies are close to the EXP-011 1-Hz-resolution Q-map peaks. This is a strong frequency-level catalog match, not proof of the time-local amplitude excess's cause. The O1 CW injection table separately lists a pulsar at approximately 52.8083 Hz; the CW injection flag does not identify the source of the 54/178 Hz peaks. See the [GWOSC O1 L1 line catalog](https://gwosc.org/static/speclines/o1/O1LinesToBeCleaned_L1_v3.txt), [O1 line overview](https://gwosc.org/o1speclines/), and [O1 CW injection parameters](https://gwosc.org/static/injections/o1/cw_injections.html). These remain descriptive results, not calibrated significance or astrophysical evidence. The next step is a higher-resolution time-local comparison with the catalog frequencies. EXP-010 remains unchanged.


### EXP-010 — Remaining full-O1 candidate batch

The [EXP-010 workflow run #49714410375](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49714410375) completed the event interval plus the five remaining EXP-006 candidates; the [result artifact](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49714410375/artifacts/16961278045) was downloaded and inspected.

- Six matched 4096-second H1/L1 intervals; 733 exact common control centres (121 event, then 128/128/101/128/127 candidates).
- Per-record PSD-valid seconds: H1 24,481; L1 24,387.
- Event H1/L1 within-record empirical midrank percentiles: 1.0000 / 1.0000 among 121 event-record controls; event-to-maximum-control ratios 1.0253 / 1.9398.
- 10,940 same-file nonzero time-slide pairs across 16 shifts; maximum joint slide statistic 0.99609375; zero observed pairs at or above the event. Windows are reused up to 16 times, so pairs are dependent and this is not calibrated significance.
- Injection caveat: event H1 has `NO_CW_HW_INJ` set throughout; event L1 and all five candidate intervals in both detectors have it unset throughout. Those L1 and candidate H1 records retain a continuous-wave hardware-injection condition.

The largest within-record L1 control peaks are at GPS 1129730048 (4.3991e-6 at 54 Hz) and 1135869952 (5.3913e-6 at 178 Hz); the latter is near the event L1 peak at 179 Hz. The largest H1 candidate-record control is at GPS 1131765760 (7.3071e-7 at 52 Hz). These raw energies are not comparable across records because each uses its own PSD. Frequency proximity alone does not establish a shared physical origin. EXP-010 is a completed exploratory candidate analysis, not a clean-background or independent-detection result. The next step is injection-conditioned investigation of these windows. See the [EXP-010 protocol and results](experiments/EXP-010-gw150914-o1-remaining-candidates.md).

## Remaining work

1. Complete provenance and licensing review for the extracted AlphaTensor factorization; the original DeepMind NPZ has not been byte-compared by this Library.
2. Investigate the remaining rank interval [39,47] without claiming that the 47 upper bound is optimal.
3. Continue auditing repository licenses and primary-source coverage.
4. Stabilize the registry contract and browser inspection experience.
5. Extend the time-slide analysis with shift-grid sensitivity and a defensible treatment of temporal dependence and the persistent L1 continuous-wave injection before considering any calibrated significance estimate.
6. Continue the GW150914 background extension using [EXP-006](experiments/EXP-006-gw150914-full-o1-background-candidate-survey.md) candidates: EXP-009 has now extended the segment-local PSD, sample-level quality, injection-mask, and within-record time-slide workflow to four additional candidate intervals (five records total). Extend in controlled batches while preserving injection-condition strata and temporal-dependence caveats.

Registry validation and the full automated test suite passed in [GitHub Actions run #250](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49511003410). The updated EXP-003 full-data workflow, including 19 GW tests, the rejected ridge diagnostic, and the GWpy multi-Q transform, passed in [run #27](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49511003358). EXP-004's long-baseline analysis and repeat run passed in [run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49513970630) and [run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514058481); repository validation after the numerical-test skip fix passed in [run #274](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514058529), [run #283](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514646582), and [run #292](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49515492778). The extended two-segment EXP-004 run #13 also passed its six dedicated numerical tests and full-data workflow; the subsequent provenance metadata update passed [run #293](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49515869526). The dedicated GW150914 notch-sensitivity reproduction passed in [EXP-003 CI run #17](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49506087245), and the complete full-data timing workflow passed in [EXP-003 run #26](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49510092126). See the [16 December 2026 research progress report](reports/2026-12-16-research-progress-report.md) for a consolidated audit of current evidence, experiments, limitations, and next actions.

## Definition of done

A roadmap item is complete only when its deliverable exists and its relevant checks pass. An external paper's reported computation is not a Library reproduction until the Library runs the pinned code and inputs itself.
