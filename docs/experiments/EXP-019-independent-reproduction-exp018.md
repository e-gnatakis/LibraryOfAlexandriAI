# EXP-019 — Independent Reproduction of the EXP-018 O1 Calibration Pipeline

**Date opened:** 16 December 2026  
**Status:** WP-A and WP-B passed; WP-C full-sample Q-map digests match exactly (18,400/18,400), while scalar post-processing differs at floating-point scale and remains under investigation; WP-D sample-level mask audit remains open  
**Parent:** [EXP-018 record-level O1 calibration](EXP-018-gw150914-record-level-o1-calibration.md)  
**Primary question:** Can an independently implemented signal-processing path reproduce the fixed EXP-018 statistic from the same frozen O1 H1/L1 strain inputs, without relying on EXP-018's Q-map implementation?

## 1. Why this experiment exists

EXP-018's result artifact records the 9,200 paired-window correlations and 18,400 Q-map SHA-256 digests, but it does not retain the Q-map arrays. Its verifier establishes internal consistency of the result artifact, not independent regeneration of the Q maps from raw strain.

EXP-019 addresses that gap. It is a computational-method reproduction, not a new event search and not a new statistical test of GW150914.

The experiment must distinguish:
1. **Pipeline replay:** rerun the frozen EXP-018 implementation on the frozen inputs.
2. **Independent implementation:** implement the relevant PSD/whitening/Q-transform operations separately and compare numerical outputs.
3. **Scientific interpretation:** assess whether agreement supports the computational result; it does not establish astrophysical significance.

## 2. Frozen inputs and target

The target is the EXP-018 frozen sample of 100 non-overlapping 4096-second O1 H1/L1 record pairs, drawn from the 746-record finite frame. The 100 GPS starts, seed, source URLs, and selection metadata must be read from the committed selection manifest and lock; no replacement records are permitted.

The 200 HDF5 source files must match the SHA-256 digests in the outcome-blind eligibility preflight. The preflight JSON itself is pinned by SHA-256:

`c3a71772286d6548358e281a09215ba30f12711deb80c4c88afb2fb4fd17c68b`

The source archive is the official GWOSC O1 4 kHz HDF5 release. Preserve the GWOSC data-use acknowledgement and cite the O1 release documentation in all resulting reports.

## 3. Frozen analysis target

The primary EXP-018 endpoint is fixed and must not be tuned during EXP-019:

- Band: 20–300 Hz.
- Event-reference benchmark: 0.8607.
- Per-record statistic: maximum zero-lag H1/L1 band-trace correlation over exactly 92 paired control windows.
- Sampling unit: source-record pair, not individual window.
- Number of records: 100.
- Number of paired windows: 9,200.
- Number of detector Q maps: 18,400.
- No lag maximization, frequency-band search, record replacement, or threshold optimization.

The inherited geometry is also fixed: 4,096 Hz sample rate; 8-second context centred on each selected GPS centre; target Q-map interval of ±0.30 seconds; Q range 4–64; frequency range 20–300 Hz; GWpy reference call uses mismatch 0.2, time resolution 0.002 seconds, frequency resolution 1 Hz, `whiten=False`, and `norm=False` after the project's frozen whitening step. These settings are transcribed from the committed EXP-018 implementation and are not proposed as universally optimal settings.

## 4. Work packages and acceptance gates

### WP-A — Close the EXP-018 provenance chain

- Require the corrected EXP-018 verifier to compare the 200 analysis source hashes with the 200 hashes in the frozen preflight manifest.
- Require the verifier to check the preflight JSON's pinned SHA-256, sample seed, selected GPS starts, outcome-blind status, and zero PSD/Q-map/correlation computations.
- Preserve the exact preflight JSON in the result artifact.
- Require the full EXP-018 workflow to complete successfully after these changes.

**Acceptance:** a successful full workflow on the corrected verifier, with an artifact containing results, verification report, selection lock, full manifest, source checksums, and preflight JSON. This gate establishes provenance consistency, not independent signal-processing reproduction.

### WP-B — Exact pipeline replay

- Rerun the frozen EXP-018 analysis from the same 200 hash-verified source files and frozen sample.
- Independently recompute the 9,200 correlations, per-record maxima, exceedance count, and exact finite-population intervals.
- Preserve deterministic per-window outputs and the numerical environment (Python and package versions).
- Compare with the published EXP-018 artifact using predeclared tolerances. Exact equality is expected only for byte-identical operations in the same pinned environment; cross-platform floating-point differences must be reported, not silently rounded away.

**Acceptance:** all 100 record identities and 9,200 window identities match; all 18,400 maps are finite; every record maximum is recomputed from its 92 windows; the primary exceedance count and exact interval endpoints match. Any numerical discrepancy is investigated before proceeding.

### WP-C — Independent Q-transform implementation

An independent NumPy/SciPy implementation has now been added at `scripts/independent_qtransform.py`. It contains no GWpy imports or runtime dependency. A five-fixture synthetic oracle suite is in `tests/test_exp019_independent_qtransform.py`, and workflow `exp019-independent-qtransform-synthetic.yml` is queued as run [#50102899334](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50102899334). **The implementation is provisional until that oracle suite passes; no real-data subset has been inspected with it.**

The mathematical implementation specification and licensing boundary are documented in [EXP-019 WP-C design review](../reports/2026-12-17-exp019-qtransform-implementation-design.md). The target is the tiled Q-plane algorithm, including global 8-second plane selection before the 0.6-second output interpolation; this ordering must not be changed.

Implement a separate reference path that does not call the EXP-018 `q_transform_map` function or GWpy's `TimeSeries.q_transform` at runtime. The implementation must document the mathematics and numerical conventions for:
- PSD estimation and interpolation;
- whitening and edge treatment;
- Q-plane tiling and tile normalization;
- time/frequency coordinate generation;
- interpolation or resampling onto the fixed comparison grid;
- band-trace extraction and zero-lag correlation.

Before looking at the EXP-018 sample results, validate the independent implementation on synthetic fixtures with known sinusoidal components, chirps, impulses, and stationary coloured noise. Freeze those tests and tolerances first. Compare maps on a predeclared, deterministic subset of records and windows; only expand to all 18,400 maps after the subset passes.

If a second implementation cannot reproduce the same Q-transform definition (rather than merely produce a visually similar spectrogram), label it an independent diagnostic, not an independent reproduction. A different transform is not an interchangeable Q-transform.

**Acceptance:** documented mathematical equivalence of the transform definition, passing synthetic fixtures, and agreement on the predeclared raw-data subset within tolerances justified by the implementation. Otherwise report the precise source of disagreement and do not claim independent reproduction.

### WP-D — Mask and data-quality audit

- Recompute the inherited 128-position candidate grid and exact eligible-centre list from each source pair.
- Independently read and hash the full DATA, CBC_CAT1, and CBC_CAT2 1-Hz mask arrays from the checksum-pinned HDF5 sources; independently recompute validity for all 128 candidate contexts per record and require exact eligible-centre equality with the preflight.
- Separately report CW, CBC, BURST, and detector-characterization injection flags; never infer causation from a flag.
- Confirm that no invalid or masked samples enter the 8-second Q-transform context or the 0.6-second target window contrary to the frozen validity rules.
- Preserve per-record eligible counts and per-window mask summaries.

**Acceptance:** exact eligible-centre identity with the preflight for all 100 records; exact 92-control identity with the frozen result for all records; every selected 8-second context passes the independent DQ and finite-sample checks; 200 DQ and 200 injection mask arrays are hashed; independently classified CW injection strata match all 9,200 frozen windows. The preflight does not preserve raw mask vectors, so direct mask-vector equality to preflight is not claimed.

## 5. Numerical comparison policy

The primary comparison is the full Q-map array after aligning the documented time and frequency axes. Report, per detector and map:
- shape and coordinate agreement;
- maximum absolute and relative error;
- normalized root-mean-square error;
- Pearson correlation of flattened map values (diagnostic only);
- agreement of the final band-trace correlations and record maxima.

Do not use a high map correlation alone as proof of equivalence. The final scalar endpoint must be independently recomputed from the maps. Tolerances must be established on synthetic fixtures before evaluating the real-data subset, and all failed comparisons must be retained in the report.

## 6. Required artifacts

- Frozen environment and dependency/version manifest.
- Independent implementation source and unit tests.
- Synthetic fixture definitions and expected outputs.
- Per-map comparison table for the predeclared subset, then full sample if accepted.
- Per-record mask/eligibility audit.
- Machine-readable reproduction summary.
- Human-readable report stating whether each work package passed, failed, or remains unresolved.

## 7. Explicit non-claims

Even a complete EXP-019 pass would establish computational reproducibility of the EXP-018 descriptive statistic on the specified O1 records. It would not:
- establish an astrophysical false-alarm rate or p-value;
- establish detection significance;
- prove or disprove the astrophysical origin of GW150914;
- provide an independent event, detector, or observing-run replication;
- remove the fact that the frequency band and benchmark were informed by earlier exploratory work.

## 8. Official references

- [GWOSC O1 Data Release](https://gwosc.org/O1/) — source data, 4 kHz release, checksums, data-quality and injection resources.
- [GWOSC O1 technical details](https://gwosc.org/o1_details/) — HDF5 packaging, 4096 Hz resampling, DQ and injection-mask conventions.
- [GWpy Q-transform example](https://gwpy.readthedocs.io/en/stable/examples/timeseries/qscan/) — reference Q-transform workflow.
- [GWpy whitening example](https://gwpy.readthedocs.io/en/stable/examples/timeseries/whiten/) — reference whitening workflow.

## 9. Execution discipline

No WP-C result may be described as independent until the implementation has passed synthetic tests frozen before real-data comparison. Do not change the benchmark, frequency band, sample, masks, or 92-control rule in response to observed results. If a flaw requires a change, version the protocol, document the reason, and treat the changed analysis as a new exploratory branch rather than silently overwriting this one.


## 10. Execution results — 17 December 2026

### WP-A — provenance closure: passed

Corrected full workflow [run #49936416732](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49936416732) completed all eleven substantive steps, including the strengthened artifact verifier. The preserved result artifact is [artifact 17067707828](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49936416732/artifacts/17067707828), archive SHA-256 `98a16ac90c97c91f67fb27123dc2a2d67b5168ad3c7b88bddd2bf121c033c157`.

The artifact includes the exact eligibility-preflight JSON, sample lock, full sample manifest, 200-entry source checksum manifest, results, and verifier report. The verifier passed **742/742 checks**. A separate post-download inspection confirmed that all 200 analysis source hashes exactly match the 200 preflight hashes, the preflight JSON SHA-256 matches the pinned value, the 100 selected GPS starts match the frozen manifest, and the sample seed is unchanged.

### WP-B — exact pipeline replay: passed

The full numerical pipeline was rerun on the same frozen sample and source files. Comparison against the original EXP-018 artifact (ID 17001686936; archive SHA-256 `67c014bb04b974dbbae7bcf457166da785bf8dd62839cb9b657523a71d3138f2`) found:

- identical 100 record identities and all 9,200 window identities;
- **9,200/9,200 exact floating-point matches** for each of the three recorded bands (20–300 Hz, 178–180 Hz, and 54–55 Hz);
- identical 100/100 primary record maxima;
- identical H1/L1 Q-map digests for all 9,200 paired windows (18,400 detector maps);
- byte-identical 200-entry source checksum manifests and identical sample seed;
- identical primary exceedance count and exact finite-population interval.

The replay again produced 0/100 record-level exceedances of 0.8607. The record-maximum range was 0.2938919428–0.8164745311, with median 0.6598947366. The equal-tail exact 95% finite-frame interval remains 0–25 of 746 records (0–3.351%); the one-sided exact 95% upper bound remains 20/746 (2.681%). These are prevalence bounds for the defined finite frame and fixed record statistic, not event p-values, FARs, or astrophysical significance.

### What this does and does not establish

WP-A and WP-B close the corrected provenance chain and demonstrate an exact replay of the existing implementation on the frozen inputs. They do **not** constitute an independent Q-transform implementation: the replay uses the same analysis code path. WP-C must still implement and validate a separate mathematically equivalent Q-transform before inspecting the real-data comparison subset. WP-D must still perform the planned sample-level DATA/CBC_CAT1/CBC_CAT2 mask audit and injection-flag accounting. No external gravitational-wave analyst review has yet been obtained.


### WP-C execution update — 17 December 2026

The five synthetic fixtures passed against GWpy 4.2.0. The installed reference source digest was recorded as `21bf412ad6750a97f83ba3ae05af3ca722ef14f43a7391264c38b20d2715def4`; the frozen limits were maximum relative-to-reference-scale error below `2e-5` and normalized RMS error below `2e-6`. See [the synthetic validation report](EXP-019-WP-C-synthetic-results-2026-12-17.md).

A raw-data comparison has been added as a separate workflow. It fixes the first selected sample record (GPS start 1126080512) and the first, middle, and last entries of its deterministic 92-control list before inspecting Q-map outcomes. It requires both H1/L1 source hashes to match the pinned outcome-blind preflight. The workflow is [#50104319902](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50104319902) and is in progress at the time of this update. No real-data result is claimed until its artifact and numerical comparisons are inspected.

WP-C remains open pending review of that subset. Even a passing subset is only a gate to consider expansion; it is not yet a full-sample independent reproduction.


### WP-C predeclared raw-data subset — passed

[Workflow #50105099527](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50105099527) completed successfully and preserved artifact [17139213092](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50105099527/artifacts/17139213092). The first frozen sample record (GPS 1126080512) and control positions 0, 45, and 91 were fixed before map inspection. Both H1/L1 source files matched the pinned preflight checksums.

All six detector maps had exact axes and were bit-for-bit identical to the GWpy reference (maximum absolute, relative, and normalized RMS errors all zero). The three paired windows also reproduced all three zero-lag band-trace correlations exactly. Full numerical details and artifact digests are recorded in [WP-C results](EXP-019-WP-C-synthetic-results-2026-12-17.md).

### WP-C full-sample expansion — completed diagnostic

[Full-sample workflow #50106118469](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50106118469) completed all 100 records, 9,200 paired windows, and 18,400 detector Q maps. The independent result and progress artifacts were preserved.

A post-run comparison of the baseline and independent result JSONs found:
- 9,200/9,200 exact window identities and metadata;
- 9,200/9,200 exact H1 Q-map archive digests and 9,200/9,200 exact L1 Q-map archive digests;
- 200/200 exact source SHA-256 checksums and identical frozen sample seed;
- 100/100 identical primary exceedance flags (0/100 exceedances in both);
- identical exact finite-frame interval;
- non-bitwise-identical scalar band correlations, with maximum absolute differences between 5.55e-16 and 1.44e-15.

The independent Q-transform output therefore matches the baseline bit-for-bit across the full sample. The strict workflow comparator stopped at the first scalar difference. The remaining discrepancy is isolated to scalar correlation/post-processing; the exact numerical cause is not yet established. No post-hoc tolerance has been applied.

See [the full-sample comparison report](EXP-019-WP-C-full-sample-comparison-2026-12-17.md) and its [machine-readable comparison](../../data/exp019-independent/full-sample-comparison.json).

**WP-C status:** full-sample Q-map reproduction passed; final scalar post-processing equivalence remains unresolved. WP-D remains open.


### WP-D implementation note — 17 December 2026

Inspection of the frozen outcome-blind preflight JSON established that it preserves the 200 source-file hashes and each record's eligible-centre list, but **does not preserve the raw DATA/CBC_CAT1/CBC_CAT2 or injection-mask vectors**. The WP-D method is therefore explicitly scoped to checksum-pinned source HDF5 files: independently hash the raw mask arrays, independently evaluate all 128 candidate positions, and compare the resulting common eligible-centre lists exactly with preflight. It also independently reconstructs all 92 selected centres per record and classifies every `NO_*` injection flag over each selected 8-second context, comparing the primary CW stratum with the frozen EXP-018 window results.

Implementation:
- `scripts/exp019_mask_audit.py` — independent standard-library mask and injection classification primitives.
- `scripts/run_exp019_mask_audit.py` — streaming 100-record HDF5 audit driver.
- `tests/test_exp019_mask_audit.py` — five deterministic unit tests; registry CI passed.

Workflow `exp019-independent-mask-audit.yml` has been added in manual-dispatch mode and will be run after the full-sample Q-transform workflow to avoid competing GWOSC downloads.

### WP-D implementation hardening — 17 December 2026

The independent mask-audit driver now writes each GWOSC source-download attempt/retry and each checksum-verified H1/L1 file to the durable progress JSONL artifact. This makes network failures diagnosable without relying only on the final workflow log. The WP-D workflow also runs the dedicated primitive unit-test suite before downloading the 200 source files. Commits: `76b0ab956e41892e954539341fa45fcfcc3cf867` and `b1c32211042e8d90c9e4b69a4ccc563998c6d8b0`.

WP-D has **not** yet been executed. It remains intentionally queued until the full-sample WP-C run completes, avoiding concurrent load on the public GWOSC source. These code and workflow changes do not alter the frozen EXP-018 sample, statistic, or WP-C run.
