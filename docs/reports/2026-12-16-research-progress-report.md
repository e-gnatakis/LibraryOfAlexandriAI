# Research Progress Report — 16 December 2026

**Project:** Library of AlexandriAI  
**Reporting scope:** current repository state, AlphaTensor F₂ reproducibility, and GW150914 open-strain timing, long-baseline background, time-slide, O1 archive-coverage, and segment-local PSD experiments  
**Repository:** https://github.com/e-gnatakis/LibraryOfAlexandriAI

## Executive summary

The Library has moved beyond a catalogue-only prototype. Its mathematical pilot contains a verified rank-47 construction for 4×4 matrix multiplication over F₂, two exact in-house verification implementations, a third-party Java symbolic verifier, and reproduced finite computational checks supporting a separate lower-bound argument. A second pilot now reproduces a stable H1/L1 arrival-time lag from pinned public GW150914 strain data. Follow-up experiments compare long-baseline backgrounds, detector time slides, and per-record PSD normalization with explicit injection and dependence caveats.

The current mathematical interval recorded by the project is:

**39 ≤ R_F₂(⟨4,4,4⟩) ≤ 47.**

The lower endpoint comes from the Wu–Peng preprint; the upper endpoint comes from the AlphaTensor rank-47 factorization. The interval is not closed. In particular, rank 47 has not been proved optimal.

A further preprint by Tomar proves local optimality to depth 18 for five known rank-47 schemes, including AlphaTensor. The Library reproduced one concrete AlphaTensor depth-18 certificate from its v2.0 archive: 175,777,921 nodes, 175,252,609 rank computations, 288,336 terms peeled, one valid block, and zero invalid blocks. This is one certificate reproduction, not the full theorem or all five schemes.

## 1. Repository inventory

| Item | Current count | Interpretation |
|---|---:|---|
| Repository candidates | 27 | Identified resources; not all fully audited |
| Scientific discovery records | 5 | Specific claims with evidence and limitations |
| Typed entities | 43 | Papers, claims, repositories, artifacts, etc. |
| Sourced relations | 21 | Explicitly recorded relationships |
| Automated unit tests | 90 | Test methods across six suites; the two NumPy-dependent numerical suites are run by dedicated scientific workflows |

The repository-wide validation most recently passed in [GitHub Actions run #359](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49639189246). The current 90 test methods span ten suites; the lightweight registry workflow skips the six NumPy-dependent numerical modules, which are executed in dedicated scientific workflows. The latest post-documentation registry validation passed in [run #49703575000](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703575000).

## 2. AlphaTensor rank-47 reproduction — EXP-001

**Target:** exact bilinear tensor rank of 4×4 matrix multiplication over F₂.

Completed checks:

1. Preserved the ProofXiv plain-text factorization with its content-address hash checked in CI.
2. Compared the U/V/W factor arrays element-by-element with a separately maintained Matrix Multiplication Catalog JSON export.
3. Verified all 4,096 tensor coefficients over F₂ using the Library's coefficient-expansion implementation.
4. Independently checked all 256 pairs of matrix-unit inputs and all 4,096 output bits using a second implementation.
5. Deliberately corrupted factors and confirmed both in-house verifiers reject them.
6. Ran the Matrix Multiplication Catalog Java `SymbolicVerifier` on the pinned catalog representation: it accepted the valid scheme and rejected a one-bit-corrupted copy.

Relevant runs:
- [Exact factorization and basis checks — run #103](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49494985316)
- [External Java verifier — run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495323892)

**Established:** the supplied rank-47 factors implement the 4×4 matrix multiplication tensor exactly over F₂.

**Not established:** global rank optimality, lower XOR circuit complexity, hardware speedup, or a result over the real or complex fields.

**Open provenance item:** the Library has not independently byte-compared the extracted text factorization with the original DeepMind NPZ. The NPZ contains Python object data; the project has deliberately avoided unsafe pickle loading. Redistribution rights for the extracted artifact still require a source-specific determination.

## 3. Lower bound 39 — Wu and Peng

The preprint *Lower bounds of 32 and 39 for binary matrix multiplication* states:

- R_F₂(⟨3,4,4⟩) ≥ 32
- R_F₂(⟨4,4,4⟩) ≥ 39

The Library pinned the companion repository and inputs, then executed the authors' Python and C++ finite-check programs in CI. The C++ check examined 80,096,448 candidate unions across three cases, with zero survivors. [External verification run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49495663689) passed.

This is a reproduction of the authors' finite computational checks from pinned code and inputs. It is not an independent derivation of the paper's theorem, and the paper remains a preprint record.

## 4. Local optimality to depth 18 — Tomar

Tomar's preprint states that five pairwise inequivalent rank-47 decompositions over F₂, including AlphaTensor, are locally optimal to depth 18. It further derives that any rank-46 decomposition can share at most 28 terms with each of those five classes.

This constrains local search. It does **not** prove rank 47 is globally optimal and does not exclude a rank-46 decomposition substantially different from the five known classes.

### Archive audit completed

The Library's non-executing archive inspection workflow:

- verified the published MD5 of the v2.0 source ZIP;
- tested ZIP integrity;
- checked the internal SHA-256 manifest;
- inspected the README, license files, build instructions, checker specification, and Python/C++ checker sources;
- recorded Apache-2.0 scope for programs/scripts and CC-BY-4.0 scope for schemes, certificates, result tables, specifications, and documentation.

[Archive inspection CI run #4](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498589353) passed.

### EXP-002 certificate reproduction completed

The project selected the archived AlphaTensor `set2_at47.cert.zst` certificate for one 18-term subset.

- Compressed certificate MD5 and uncompressed SHA-256 verified.
- C++17 checker built successfully.
- The checker processed 175,777,921 nodes and 175,252,609 rank computations, peeled 288,336 terms, and returned `blocks 1 valid 1 invalid 0` in 508.91 seconds.
- [EXP-002 CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498795483) passed.

**Established:** one archived AlphaTensor depth-18 certificate is valid under the archived checker. This is not a reproduction of the full depth-18 theorem, all five schemes, or the Lean formalization.

## 5. Cross-disciplinary physics reproduction — EXP-003

The Library implemented and ran a separate open-data analysis using official GWOSC v3 H1/L1 4 kHz strain files for GW150914.

- H1 file: 1,040,781 bytes; SHA-256 `c5ea87beced5094b56b4d694f3a36e6d59f74d3a46e546b980a6a199d1f252a9`.
- L1 file: 1,007,262 bytes; SHA-256 `9d65bde82f7ec035bea4c02228bce4acb3dcaae774c047edce71ef2ad64f1cc4`.
- Both files contain 131,072 samples at 4096 Hz and share GPS start 1126259447.
- DATA, CBC_CAT1, and CBC_CAT2 quality flags passed in every event and off-source window for both detectors. **Injection caveat:** the recorded injection masks are H1=31 and L1=23 throughout the excerpt; the unset L1 `NO_CW_HW_INJ` bit means a continuous-wave hardware injection is present, as also documented by the official GWOSC tutorial. The current cross-correlation analysis does not isolate or remove that component. The pipeline now decodes and reports the injection flags explicitly in its machine-readable result artifact; see [injection-aware EXP-003 run #11](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49504886380).
- Welch-PSD whitening followed by three passbands (20–300, 30–300, 40–300 Hz) and three nearby 200 ms event windows produced the same H1-minus-L1 lag in all 9 combinations: **+7.32421875 ms (30 samples)**.
- Absolute event-window correlation ranged 0.7168–0.7405; four off-source controls ranged 0.1223–0.2085 and had inconsistent lag signs.
- The pipeline now pins the source SHA-256 values and enforces the nine-case lag, polarity, and event-vs-control checks.
- [EXP-003 CI run #11](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49504886380) passed; result JSON and SHA256 manifest were preserved as a workflow artifact.

This is a bounded cross-correlation timing and polarity reproduction, not a matched-filter significance calculation, calibrated timing posterior, or independent proof of astrophysical origin. See the [EXP-003 case study](../case-studies/gw150914-open-strain-timing.md).

## 5.2 Long-baseline Q-transform and time-slide experiments — EXP-004/005

EXP-004 extended the GW150914 Q-transform comparison to three matched 4096-second O1 H1/L1 file pairs and 372 common valid off-source windows. H1's event peak was only 3.7% above the largest sampled control; L1's event ranked second, with one control exceeding it. All three L1 files retained the continuous-wave hardware-injection condition. These remain descriptive ranks, not calibrated significance.

The full three-segment EXP-004 workflow was independently rerun in [run #20](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637225669). All eight source-file hashes matched run #14, and the result JSON and SHA-256 manifest were byte-for-byte identical; result JSON SHA-256: `1eae3a0f037e2fd45e908c612c9df3cac82651bf7f9509a35ec258ff2caac29d`.

EXP-005 constructed 5,720 exact-GPS, same-file, nonzero-lag H1/L1 pairs across 16 shifts from −256 to +256 seconds. The pooled detector-specific event coincidence statistic was 0.99731, above the maximum slide statistic of 0.98253; zero of 5,720 pairs reached the event statistic. Each of the 372 unique windows per detector was reused up to 16 times, so pairs are dependent and the zero-exceedance result is not a p-value or false-alarm estimate. A segment-conditioned rank sensitivity also placed the event at 1.000 in both detector-specific ranks, above a maximum slide statistic of 0.98047. The eleven-test implementation passed in [EXP-005 CI run #5](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637873340), pinned to the fresh EXP-004 run #20 artifact.

## 5.3 Full O1 archive candidate survey — EXP-006

The event-centred 24-hour O1 archive contained six matched H1/L1 4 kHz intervals, three of which were already used in EXP-004; the other three failed the 90% minimum-detector duty-cycle screen. The full O1 run survey found 1,330 matched intervals, 766 meeting the metadata-only 90% screen, and ten widely separated candidates with 100% archive duty cycle in both detectors. This is only an archive metadata result: no candidate strain files have yet been downloaded or analyzed. Per-sample DQ/injection checks and segment-local PSD estimation are prerequisites because the selected files span months of detector operation. See [EXP-006 candidate survey](../experiments/EXP-006-gw150914-full-o1-background-candidate-survey.md) and [full-run survey CI run #3](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49639189330).

## 5.4 Segment-local PSD and time-slide sensitivity — EXP-007

EXP-007 replaces the single PSD pooled across three O1 records with a detector-specific PSD estimated independently inside each 4096-second source record. Each PSD is the median of valid one-second Hann periodograms. Event and control windows use the PSD belonging to their own source record; the primary event comparison is restricted to the 121 common valid controls in the event-containing interval.

- H1 event peak: 73 Hz; event/largest same-record control ratio 1.0253.
- L1 event peak: 179 Hz; event/largest same-record control ratio 1.9398.
- No same-record control reached either detector's event peak.
- PSD-valid one-second counts: H1 4095/4095/4094; L1 3907/3955/4096 across the three records.
- L1 `NO_CW_HW_INJ` remains unset throughout all three records; the continuous-wave hardware-injection condition is not removed.

The time-slide postprocessor was updated to make within-source-record percentiles primary whenever the input declares `psd_mode=per-record`. This avoids pooling raw Q energies from records whose PSD normalizations differ. The successful [EXP-007 time-slide workflow run #49703353301](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703353301) consumed the pinned EXP-007 artifact, passed 12 deterministic tests, and preserved both the prior EXP-005 global-PSD output and the new EXP-007 result.

- Valid exact-GPS, same-file time-slide pairs: 5,720 across 16 shifts.
- Unique windows: 372 per detector; maximum reuse: 16.
- Event H1/L1 within-record percentiles: 1.0000 / 1.0000.
- Event joint statistic: 1.0000; maximum slide statistic: 0.98047.
- Pairs at or above the event statistic: 0 / 5,720.

The zero-exceedance observation is not a p-value, false-alarm probability, false-alarm rate, or calibrated significance estimate. The pairs are dependent because windows are reused; the per-record control samples are small and temporally non-stationary. The persistent L1 CW hardware injection remains an unresolved confounder. See the [EXP-007 protocol and results](../experiments/EXP-007-gw150914-segment-local-psd.md), [full-data run #23](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49647596159), and [time-slide run #49703353301](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703353301).

## 5.5 Full-O1 segment-local PSD candidate pilot — EXP-008

EXP-008 applies the validated per-record PSD and sample-quality workflow to the GW150914 event-containing interval and two widely separated O1 candidates selected by EXP-006: GPS 1127002112 and 1137242112. The [full-data workflow](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703781533) completed successfully.

- Common valid H1/L1 control windows: 121 in the event interval and 128 in each candidate interval.
- Candidate-file NaN fractions: 0% in both detectors. The event L1 record retains 4.614% NaNs; invalid contexts are excluded.
- PSD-valid one-second counts across event / early / late records: H1 4095 / 4094 / 4096; L1 3907 / 4096 / 4092.
- Early candidate: all five inspected NO_*_HW_INJ flags are set throughout both detectors.
- Late candidate: NO_CW_HW_INJ is unset throughout both detectors. The event interval also retains the known L1 CW injection condition.

The early and late intervals are not interchangeable. The late interval is retained as a separate injection-present stratum. The L1 control-energy distribution is also substantially different between the three records, supporting the use of per-record normalization and per-record reporting rather than raw-energy pooling.

The downstream [per-record time-slide workflow](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704412587) passed 13 deterministic tests. Across the three records it produced 5,800 exact-GPS, same-file pairs: 1,848 in the event interval and 1,976 in each candidate interval. Per-record joint-statistic maxima are 0.96281, 0.98047, and 0.98047; corresponding medians are 0.29339, 0.29297, and 0.30859. The event's H1 and L1 within-record percentiles are both 1.0000, and no constructed pair reaches its joint statistic. Each window is reused up to 16 times, so the pairs are dependent; zero exceedances are not a p-value, false-alarm probability, or calibrated significance estimate. The final [repository validation](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704412272) passed. See the [EXP-008 protocol and results](../experiments/EXP-008-gw150914-o1-candidate-pilot.md).

## 5.6 Expanded full-O1 segment-local PSD and time-slide pilot — EXP-009

EXP-009 extends the validated EXP-007/008 pipeline to five matched 4096-second, 4 kHz O1 H1/L1 intervals: the event record and four candidates at GPS 1127002112, 1127690240, 1129037824, and 1133129728. The [full-data workflow](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704787520) completed successfully and preserved a pinned result artifact (ID 16956103573; ZIP SHA-256 `6763e801d2555455296a42bd08638c8f16cfcb1365f1de41681954b30a158bc0`; result JSON SHA-256 `ee2b4db0e7b372795ef89a86b4a9eb13d689347c2deadbf7fad1b7112e05038e`).

- The five intervals yielded **618 common valid control windows**: 121 / 128 / 126 / 116 / 127.
- All H1 files and all candidate L1 files had zero NaN fractions; the event L1 file retained 4.614% NaNs, and invalid contexts were excluded.
- Per-record PSD-valid seconds were H1 4095 / 4094 / 4095 / 3736 / 4094 and L1 3907 / 4096 / 4095 / 4096 / 4096.
- Each detector/record PSD was estimated separately from valid one-second Hann periodograms. Raw Q energies were not pooled across source records.
- The event is ranked against the 121 controls in its own source record. H1 event/max-control ratio is **1.0253×** (only a 2.5% margin); L1 is **1.9398×**. Both event peaks rank first among those 121 controls.
- Injection masks remain explicit: L1 CW injection is present in the event record and GPS 1129037824; both detectors have CW injection present at GPS 1133129728. The early two candidates are clear of all five inspected injection classes.

The dedicated [EXP-009 time-slide workflow](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49707768193) passed **13 deterministic tests**, verified the pinned source artifact ZIP and result JSON hashes, and generated 9,310 exact-GPS, same-file pairs over 16 nonzero shifts. The event's within-record H1 and L1 percentiles are both 1.0000; the maximum constructed joint time-slide statistic is 0.98047, and 0/9,310 pairs reach the event statistic. Per-record pair counts are 1,848 / 1,976 / 1,912 / 1,630 / 1,944. Each window is reused up to 16 times, and each record supplies only 116–128 controls per detector; the pairs are therefore dependent and ranks are coarse. Zero exceedances are **not** a p-value, false-alarm probability, false-alarm rate, or calibrated significance estimate. The time-slide artifact ID is 16958422476 (ZIP SHA-256 `61a9b3448734a5acb782f9bd84e525f4f73b5d44da85093f25f447a52d49dfd3`; result JSON SHA-256 `2af5b9c8b5c48ebd6ec855a80500463c4fed3f9a2235250fd33a85a2582cc9b3`). [Repository validation](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49707768163) passed.

Per-record time-slide joint-statistic maxima are 0.96281 / 0.98047 / 0.97222 / 0.96983 / 0.98031 across the five source intervals. This supports retaining separate per-record distributions rather than pooling raw Q-energy values. It does not resolve temporal dependence, nonstationarity, or the effect of persistent CW injections. See the [EXP-009 protocol and results](../experiments/EXP-009-gw150914-o1-expanded-candidate-pilot.md).

## 5.7 Remaining full-O1 candidate batch — EXP-010 (completed exploratory run)

EXP-010 processed the event interval plus the five remaining EXP-006 high-duty-cycle candidates: GPS 1129730048, 1130475520, 1131765760, 1134497792, and 1135869952. The [full-data workflow run #49714410375](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49714410375) completed successfully, and its [machine-readable artifact](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49714410375/artifacts/16961278045) was downloaded and inspected.

The six matched 4096-second H1/L1 intervals yielded **733 exact common control centres** (121 in the event interval and 128/128/101/128/127 in the five candidates). Per-record PSD-valid seconds totalled **24,481 H1** and **24,387 L1**. The event H1/L1 Q-transform maxima occurred at 73 Hz and 179 Hz. Against the 121 controls in the event record, both detector-specific empirical midrank percentiles were **1.0000**; event-to-maximum-control ratios were 1.0253 (H1) and 1.9398 (L1).

The time-slide result contains **10,940 same-file nonzero-shift pairs** across 16 offsets. The event joint statistic is 1.0000; the maximum constructed slide statistic is 0.99609375, with zero observed pairs at or above the event. Windows are reused up to 16 times. The pair count is therefore not an independent-trial count, and the zero-exceedance fraction is not a p-value, false-alarm probability, false-alarm rate, or calibrated significance estimate.

**Injection-condition caveat:** the event H1 record has `NO_CW_HW_INJ` set throughout. The event L1 record and all five new candidate records in both detectors have that flag unset throughout, indicating a continuous-wave hardware-injection condition. Thus all L1 records and all five candidate H1 records retain that condition; they are not clean injection-free background. The largest within-record L1 control peaks occur at GPS 1129730048 (4.3991e-6 at 54 Hz) and GPS 1135869952 (5.3913e-6 at 178 Hz); the latter is near the 179 Hz event L1 peak in frequency. The largest H1 candidate-record control is at GPS 1131765760 (7.3071e-7 at 52 Hz). These maxima are not cross-record comparable because each record has its own PSD. The top ten L1 maxima in the 1129730048 record cluster at 54–55 Hz, consistent with a record-local narrowband contaminant but not sufficient to identify its source. In the 1135869952 record, the 178 Hz maximum is isolated (5.3913e-6 versus 4.8870e-7 for the next control) and occurs 234 ms before its window centre; the event's 179 Hz peak is about 4 ms from the event centre. At both L1 extreme-window centres, the paired H1 maxima occur at different frequencies (235 Hz and 52 Hz). These observations motivate a targeted time-frequency review, but do not establish a physical cause or common origin.

EXP-010 completes the planned first-pass analysis of the five remaining candidates, but it does not establish an astrophysical origin for the event peak, remove or model the injection, or produce a calibrated noise-background distribution. The next step is injection-conditioned investigation and extreme-window review. See the [EXP-010 protocol and results](../experiments/EXP-010-gw150914-o1-remaining-candidates.md).

The initial artifact exposed stale experiment labels inherited from EXP-004/007 code. The correction makes the time-slide status input-agnostic and lets the segment-local analysis carry the enclosing experiment identifier `EXP-010`. The corrected [EXP-010 workflow run #11](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49717690650) passed the deterministic tests, six-record analysis, time-slide calculation, and artifact upload. Its [artifact #16962343172](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49717690650/artifacts/16962343172) was inspected: both outputs identify EXP-010, and the time-slide status is `computed_from_input_control_peak_records`; the key numerical results were reproduced unchanged. A final compatibility refinement preserves the prior default titles when the optional experiment label is omitted and is being checked in a subsequent run.

## 5.8 Targeted injection-aware Q-map morphology — EXP-011 (completed)

EXP-011 inspected the event reference and the two largest L1 control-window peaks identified by EXP-010. The corrected [EXP-011 workflow run #3](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49720758850) passed all four deterministic tests, downloaded the six required H1/L1 source files, generated **30 full Q maps** across 15 paired H1/L1 windows, and excluded zero local controls. The [machine-readable results and full-Q-map artifact #16963606637](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49720758850/artifacts/16963606637) were downloaded and inspected.

At GPS 1129732720, the L1 target maximum is **4.3991e-6 at 54 Hz**, near the window centre. All four nearby L1 controls also have maxima in the 54–55 Hz band, but their largest band maximum is 4.9031e-7; the target is **8.97×** higher. This indicates a persistent local frequency feature with pronounced amplification in the selected window, without identifying its cause. The paired H1 target maximum is at 235 Hz, approximately 162 ms after centre; the strongest H1/L1 peaks differ by 181 Hz and about 162 ms.

At GPS 1135873488, the L1 target maximum is **5.3913e-6 at 178 Hz**, approximately **234 ms before** the window centre. The largest 178–180 Hz band maximum among the four nearby L1 controls is 7.2916e-8; the target is approximately **73.9×** higher. At the same centre, H1's strongest peak is 52 Hz, while its 178–180 Hz band maximum is 2.0853e-8. The strongest H1/L1 peaks differ by 126 Hz and approximately 234 ms.

The event reference reproduces the EXP-010 peaks: H1 at 73 Hz and −15.987 ms; L1 at 179 Hz and −3.986 ms. Their strongest-peak times differ by about 12 ms, but their peak frequencies differ by 106 Hz. This Q-map summary is not a coherent multi-detector or matched-filter analysis.

**Injection limitation:** the `NO_CW_HW_INJ` flag is set in 9/9 event H1 context seconds, 0/9 event L1 seconds, and 0/8 seconds in both candidate detector contexts. Therefore the candidate target windows and event L1 retain the continuous-wave hardware-injection condition. EXP-011 performs no injection removal, notching, or line subtraction.

EXP-011 therefore distinguishes two descriptive morphologies: a 54–55 Hz feature present in nearby controls but strongly amplified in one selected L1 window, and a much more isolated 178 Hz L1 peak displaced in time from its target-window centre. Neither has a corresponding same-frequency, same-time maximum in H1. An independent source check materially sharpens the interpretation: the official GWOSC O1 L1 line catalog lists 54.1, 178.7, and 179.2 Hz entries in its “weird comb” section, whose heading attributes the set to an admixture of 22.7/25.6 Hz lines associated with OMC length dither. These frequencies are close to the 1-Hz-resolution Q-map peaks. This is a strong catalog-frequency match, not proof that the time-local amplitude excess at these GPS centres was caused by that comb. The separate O1 CW injection table lists a pulsar at about 52.8083 Hz; the NO_CW_HW_INJ flag records the injection condition but does not identify the source of the 54/178 Hz features. The next step is a higher-resolution, time-local spectral comparison against the catalog frequencies. These observations are not evidence of an astrophysical signal or calibrated significance. The full protocol and results are documented in [EXP-011](../experiments/EXP-011-gw150914-targeted-qmap-morphology.md). EXP-010 remains unchanged.


## 5.9 Time-resolved spectral comparison with the O1 L1 line catalog — EXP-012 (completed)

The [EXP-012 workflow run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721369358) passed all four deterministic tests, downloaded the six strain records and both official line catalogs, verified the three required L1 “weird comb” entries (54.1, 178.7, 179.2 Hz), processed **30 contexts** (15 paired H1/L1 windows), and excluded zero controls. The [machine-readable artifact #16963976769](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721369358/artifacts/16963976769) was downloaded and inspected.

Eight-second L1 Hann periodograms (0.125 Hz bin spacing) show peaks near the catalogued frequencies in both candidate records and the event reference. This independently confirms that the relevant frequency neighbourhoods are present in the records.

However, the time-local raw-PSD summaries do not consistently reproduce the same-centre Q-map excess. At the 1129732720 target, the 54.1 Hz eight-second integrated-band power is 0.58× the largest local-control value and the one-second centre band power is 0.45×; the one-second envelope maximum occurs 3.5 seconds before the target centre. At the 1135873488 target, the 178.7/179.2 Hz eight-second band ratios are 1.90×/3.26×, but the one-second centre band power is only 0.44× the largest local-control value; the one-second envelope maximum occurs 2.25 seconds after the centre. The event L1 178–179 Hz band is 1.73×/1.66× in the eight-second comparisons but approximately equal to the largest local-control centre value in the one-second comparison.

At the second candidate centre, the 54 Hz one-second band power is 5.62× the largest local-control centre value, while the 178–179 Hz band is 0.44×. At the event centre, the 54 Hz one-second band is 1.97× the largest local-control centre value while the 178–179 Hz band is approximately equal to the largest local control. These are descriptive band-power ratios; the 52.8 Hz CW comparison band overlaps the broader 54 Hz band.

The conclusion is therefore two-part: the L1 frequencies match official O1 instrumental-comb entries, but the simple eight-second and one-second spectral measures do not independently reproduce the extreme Q-map peak at the same time and frequency. The 0.6-second Q-transform maxima may be more time-local than the one-second summary or reflect differences between Q-transform energy and simple periodogram band power. The time-local physical cause remains unresolved. The CW injection flag remains present in all candidate target contexts and event L1. No injection or line is removed, and no significance is calculated. EXP-010 and EXP-011 remain unchanged. See [EXP-012 protocol and results](../experiments/EXP-012-gw150914-time-resolved-line-catalog-crosscheck.md).


## 5.10 Same-window fixed-frequency projection cross-check — EXP-013 (completed)

The [EXP-013 workflow run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721816211) passed all four deterministic tests, processed 30 paired H1/L1 contexts, and excluded zero controls. The [machine-readable artifact #16963843685](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49721816211/artifacts/16963843685) was downloaded and inspected. The normalized Hann-weighted overlap between the 178.7 and 179.2 Hz templates over 0.6 seconds is **0.9433**, so these two fixed-frequency projections are strongly correlated and cannot be treated as independent measurements.

L1 target-to-largest-local-control coherent-power ratios were:
- GPS 1129732720: 0.20× at 54.1 Hz, 0.46× at 178.7 Hz, 0.47× at 179.2 Hz, and 1.01× at 52.8083 Hz.
- GPS 1135873488: 4.26× at 54.1 Hz, 0.52× at 178.7 Hz, 0.47× at 179.2 Hz, and 5.83× at 52.8083 Hz.
- Event reference: 4.51× at 54.1 Hz, 1.26× at 178.7 Hz, 1.10× at 179.2 Hz, and 2.17× at 52.8083 Hz.

Thus the 54 Hz Q-map maximum in the first candidate is not reproduced as a coherent 54.1 Hz sinusoid in the exact same 0.6-second L1 window. Likewise, the 178 Hz Q-map maximum in the second candidate is not reproduced as an unusually strong 178.7/179.2 Hz L1 projection. Instead, that same L1 window has elevated projections at 54.1 and 52.8083 Hz. H1 shows higher 178.7/179.2 Hz projection powers than its local controls in the second candidate (2.43× and 1.90×), while L1 does not. These amplitude-only projections do not test inter-detector phase coherence or establish a common signal.

The strongest current interpretation is that the selected windows contain catalogued narrowband structure plus additional time-local or broadband features whose origin remains unresolved. The line-catalog frequency match is real, but it does not explain the Q-map peak amplitudes by itself. The 178.7/179.2 Hz templates cannot be separated over 0.6 seconds. No astrophysical interpretation, matched-filter significance, p-value, FAR, or detection claim is supported. EXP-010 through EXP-012 remain unchanged. See [EXP-013 protocol and results](../experiments/EXP-013-gw150914-fixed-frequency-projection.md).


## 5.11 Q-map morphology and paired-detector coincidence audit — EXP-014 (completed)

The [EXP-014 workflow run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49722228794) passed all four deterministic tests, downloaded the immutable EXP-011 artifact from run #3, verified all 30 Q-map SHA-256 hashes, processed **15 paired H1/L1 windows**, and preserved the result. The [machine-readable artifact #16964516371](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49722228794/artifacts/16964516371) was downloaded and inspected.

The event reference has global Q-map maxima at H1 73 Hz/−16 ms and L1 179 Hz/−4 ms. Despite the different global maxima, the event's paired maps have strong descriptive trace correlations: **0.938** in 178–180 Hz at −6 ms, **0.878** over 20–300 Hz at −4 ms, and **0.824** in 54–55 Hz at −8 ms. The counterpart detector contains 76.5% and 71.9% of its own global maximum within ±1 Hz/±10 ms of the other detector's peak, respectively. All three event-reference correlations exceed the corresponding maximum among four nearby event-record controls (0.296, 0.504, and 0.551).

The two candidate anomalies are markedly different. At GPS 1129732720, H1 peaks at 235 Hz/+162 ms while L1 peaks at 54 Hz/0 ms; 178–180 Hz correlation is −0.046, 54–55 Hz correlation 0.267, and counterpart-neighbourhood fractions are 9.5%/1.2%. At GPS 1135873488, H1 peaks at 52 Hz/0 ms while L1 peaks at 178 Hz/−234 ms; the corresponding correlations are 0.106 and 0.149, with counterpart fractions 8.6%/1.3%. The 178–180 Hz L1 trace in the second candidate remains above half of its own maximum for only about 6 ms.

EXP-014 therefore finds that the two candidate anomalies are detector-local in these Q maps, whereas the event reference shows substantially stronger paired H1/L1 time-frequency alignment at a small lag. This is a useful morphological distinction, not proof that the event-reference alignment is astrophysical and not proof that low candidate correspondence rules out an astrophysical signal. The maps use detector-specific PSD whitening; only four nearby controls were used; lag correlations are selected over ±10 ms; and no calibrated significance is estimated. No p-value, FAR, or detection claim is made. EXP-010 through EXP-013 remain unchanged. See [EXP-014 protocol and results](../experiments/EXP-014-gw150914-qmap-coincidence-audit.md).


## 6. Project maturity and progress

The repository includes:

- versioned JSON registries and a JSON Schema;
- a standard-library Python validator and CI;
- a read-only CLI for registry search, record inspection, and relation traversal;
- a lightweight browser research explorer prototype;
- methodology, roadmap, status dashboard, verification documentation, and evidence-led case studies.

The core remains free-first and does not depend on a paid database, hosted search service, or commercial API. The browser explorer is a local prototype, not a deployed public search service. The project-wide license has not yet been selected; external records retain their own license and access terms.

### Phase progress

Progress is measured by checked roadmap deliverables, not by a single overall score:

| Phase | Completed | Progress |
|---|---:|---:|
| Reliable foundation | 4 / 7 | 57% |
| Evidence-led catalogue | 3 / 6 | 50% |
| Library v0.1 discovery workflow | 6 / 7 | 86% |
| Research knowledge graph | 0 / 4 | 0% |
| Reproducibility and analysis | 6 / 7 | 86% |
| Open research infrastructure | 0 / 4 | 0% |

These are planning indicators, not scientific-quality scores.

## 7. Risks and limitations

1. **Scientific scope:** all rank statements in this pilot concern exact bilinear tensor rank over F₂ unless a source explicitly states a valid extension.
2. **Preprint status:** the rank-39 and local-optimality papers are recorded as preprints, not peer-reviewed results.
3. **Reproduction boundary:** rerunning author-provided finite scripts or one certificate is not equivalent to independently proving the associated theorem.
4. **Artifact provenance:** the AlphaTensor source-factorization license and byte-level NPZ comparison remain open.
5. **Coverage:** 27 repository candidates are not 27 fully audited resources.
6. **Product maturity:** the CLI and local browser explorer are prototypes; there is no hosted public API or deployed discovery service.
7. **Formalization:** the full Lean development and all of the local-optimality certificates have not yet been rebuilt and checked by the Library.
8. **GW150914 timing scope:** the cross-correlation lag is stable across the selected filters and windows, but is sample-grid quantized. Four off-source windows are sanity checks, not a calibrated noise-background distribution. The L1 excerpt contains a documented continuous-wave hardware injection that has not yet been isolated; its effect on the measured lag must be quantified. Sub-sample timing and matched-filter analysis remain open.

## 8. Next actions

1. Extend the event-versus-candidate morphology comparison with a larger, pre-specified set of independent O1 control windows and calibrated detector-coincidence methodology; keep all current short-window findings exploratory.
2. Consider an independently implemented cross-check or comparison with a documented matched-filter result.
3. Complete AlphaTensor factorization provenance and license review without unsafe NPZ deserialization.
4. Design rank-46 searches that respect the depth-18 local-optimality result rather than repeatedly testing local replacements already ruled out.
5. Integrate formal proof artifacts where useful and pursue independent external review.
6. Expand the catalogue only when records have traceable sources, scoped licenses, and explicit evidence boundaries.

## 9. Primary references

- Fawzi et al., *Discovering faster matrix multiplication algorithms with reinforcement learning*, Nature (2022), https://doi.org/10.1038/s41586-022-05172-4
- Wu and Peng, *Lower bounds of 32 and 39 for binary matrix multiplication*, https://hexagonmath.org/pdf/2612.00461v1
- Tomar, *Local optimality of rank-47 schemes for 4×4 matrix multiplication over F₂*, https://hexagonmath.org/2611.00375v2
- Tomar reproducibility archive, Zenodo v2.0, https://zenodo.org/records/23652770
- Abbott et al. (2016), *Observation of Gravitational Waves from a Binary Black Hole Merger*, https://doi.org/10.1103/PhysRevLett.116.061102
- GWOSC GW150914 event data and tutorial, https://gwosc.org/events/GW150914/ and https://gwosc.org/s/events/GW150914/GW150914_tutorial.html
- GWOSC, O1 Instrumental Lines and O1 L1 line catalog v3, https://gwosc.org/o1speclines/ and https://gwosc.org/static/speclines/o1/O1LinesToBeCleaned_L1_v3.txt
- GWOSC, O1 continuous-wave hardware-injection parameters, https://gwosc.org/static/injections/o1/cw_injections.html and https://gwosc.org/o1_inj/

---

**Bottom line:** Library of AlexandriAI now has reproducible mathematical and gravitational-wave pilots, including an independently repeated three-segment Q-transform analysis, a detector-coincidence time-slide diagnostic, and a six-interval EXP-010 segment-local PSD/time-slide pilot. The GW150914 event ranks above the constructed time-slide pairs under both pooled and within-record ranking, but the pairs are dependent and the result is not calibrated significance. The ten metadata-selected high-duty O1 candidate intervals have now been examined across EXP-008/009/010 exploratory batches, but no calibrated background estimate has been established. EXP-011/012/013/014 then showed that the strongest candidate Q-map anomalies are detector-local and do not reproduce the event reference's paired time-frequency morphology in the selected windows; the next step is a pre-specified larger O1 control-window study of paired H1/L1 time-frequency morphology, without modifying EXP-010 through EXP-014. Important boundaries remain: the rank interval [39,47] is open; the full local-optimality theorem is not reproduced; and no independent gravitational-wave detection or matched-filter significance claim is made.
