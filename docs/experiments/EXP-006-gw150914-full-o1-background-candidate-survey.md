# EXP-006 — GW150914 full-O1 background candidate survey

**Status:** metadata survey complete; no additional strain segments have yet been downloaded or analyzed  
**Type:** archive coverage and candidate-selection study  
**Domain:** gravitational-wave data infrastructure  
**Target:** O1 H1/L1 4 kHz, 4096-second strain

## Research question

Can the GW150914 event-centered O1 archive be extended beyond the three matched 4096-second H1/L1 intervals used in EXP-004, using well-separated matched intervals with sufficiently high archive-level data coverage?

This is a metadata-only survey. It does not claim that a candidate passes the detailed DATA, CBC_CAT1, or CBC_CAT2 checks, and it does not inspect hardware-injection masks.

## Selection protocol

- Query the official GWOSC O1 archive-link endpoint separately for H1 and L1.
- Keep only 4096-second, 4096 Hz HDF5 records.
- Pair only records with exactly matching GPS start times.
- Exclude any interval overlapping the three already analyzed EXP-004 starts: 1126256640, 1126260736, and 1126309888.
- Require the minimum of the two detector archive duty-cycle values to be at least 90%.
- Select a maximum of ten new pairs using a deterministic farthest-point heuristic seeded by the existing EXP-004 intervals, to spread candidates across the archive.
- Preserve both raw metadata responses, their SHA-256 values, the candidate JSON, and explicit exclusion reasons.

The 90% duty-cycle threshold is a coarse archive filter only. Final inclusion requires downloading each file, verifying its SHA-256, inspecting its per-sample data-quality and injection masks, and running the established analysis code.

## 24-hour event-centred survey

The first survey covered GPS interval [1126224017, 1126310417] using the official [H1 archive listing](https://gwosc.org/archive/links/O1/H1/1126224017/1126310417/json/) and [L1 archive listing](https://gwosc.org/archive/links/O1/L1/1126224017/1126310417/json/). It passed in [candidate-survey CI run #4](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49638556864).

- H1 eligible 4 kHz HDF5 files: 15.
- L1 eligible 4 kHz HDF5 files: 9.
- Exact matched H1/L1 intervals: 6.
- Three matched intervals were the existing EXP-004 intervals.
- The other three matched intervals failed the 90% minimum-detector duty-cycle threshold:

| GPS start | H1 duty cycle | L1 duty cycle | Pair minimum |
|---:|---:|---:|---:|
| 1126297600 | 90.2588% | 3.5400% | 3.5400% |
| 1126301696 | 71.7773% | 87.2070% | 71.7773% |
| 1126305792 | 29.7363% | 100.0000% | 29.7363% |

**Result:** no additional matched pair in this 24-hour window met the coarse 90% threshold. This is a documented coverage limitation, not a failed strain analysis.

The H1 and L1 metadata response SHA-256 values were:
- H1: `d6f818f5e545c3ba70960a98efece1b8a2b1b2427bcd44937c89824975f091e3`
- L1: `265b0aae395987a6a52bd08c421dbb9bf1e82cbc123c71b2d44b4bedd64e1414`

## Full O1 run survey

Because the event-centred day did not provide additional high-duty matched files, the survey was expanded to the full O1 run GPS interval [1126051217, 1137254417], as documented by the [GWOSC API](https://gwosc.org/api/v1/docs/). The full-run candidate workflow passed in [CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49638790746) and was repeated after correcting the source-endpoint metadata in [CI run #3](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49639189330). The repeated run confirms the same counts and selected intervals, and its output records the full-run H1/L1 endpoints rather than the event-centred 24-hour URLs.

| Metadata screen | Count |
|---|---:|
| H1 eligible 4 kHz HDF5 files | 1,847 |
| L1 eligible 4 kHz HDF5 files | 1,679 |
| Exact matched intervals | 1,330 |
| Matched intervals below the 90% minimum-detector duty-cycle threshold | 561 |
| Existing EXP-004 intervals excluded | 3 |
| New pairs meeting the metadata threshold | 766 |
| Selected, widely separated candidate pairs | 10 |

The ten selected GPS starts all have 100% archive duty cycle in both detectors:

| Candidate | GPS start | H1 duty cycle | L1 duty cycle |
|---:|---:|---:|---:|
| 1 | 1127002112 | 100% | 100% |
| 2 | 1127690240 | 100% | 100% |
| 3 | 1129037824 | 100% | 100% |
| 4 | 1129730048 | 100% | 100% |
| 5 | 1130475520 | 100% | 100% |
| 6 | 1131765760 | 100% | 100% |
| 7 | 1133129728 | 100% | 100% |
| 8 | 1134497792 | 100% | 100% |
| 9 | 1135869952 | 100% | 100% |
| 10 | 1137242112 | 100% | 100% |

Full-run metadata SHA-256 values:
- H1: `c747c0b79f34d8c88cab0522966298794f033ae5444c82b0d51d65374dafb914`
- L1: `e9c3a5c221210a791a36a7c859603ce486e210fbe76dbe7d2adfc127b10c7af3`

The final preserved candidate artifact is `exp006-o1-fullrun-background-candidates`, artifact ID `16927220862`, archive SHA-256 `f3bed4e55dbb8bf7dfe5e3b3e10295f039ca71f5800e2338b18248e157f8c36d`.

## Interpretation and limitations

- The full-run survey establishes that a larger pool of matched, high-duty O1 file pairs exists; it does not establish that every sample in those files passes the required data-quality flags.
- Archive duty cycle is not a substitute for checking DATA, CBC_CAT1, CBC_CAT2, finite strain samples, or injection masks.
- The selected intervals span months of O1 operation. A single PSD estimated across all those months would risk mixing substantially different detector-noise states.
- Before a full extended analysis, implement and validate a per-segment PSD strategy and report detector-local ranks rather than comparing raw Q energies across long periods as if the data were stationary.
- The ten candidates are selected by a deterministic coverage heuristic, not a random sample. Any later background interpretation must retain that selection limitation.
- No candidate strain file has yet been downloaded as part of EXP-006; no new Q-transform values, event ranks, p-values, false-alarm rates, or significance estimates are claimed.

## Next step

Implement and test a segment-local PSD mode, then run a small pilot on two of the selected high-duty pairs plus the existing event-containing interval. Verify the per-sample quality and injection masks before scaling to all ten candidates.

## Implementation

- Candidate selector: `scripts/select_gwosc_o1_background_segments.py`
- Tests: `tests/test_select_gwosc_o1_background_segments.py`
- Event-centred survey workflow: `.github/workflows/survey-gwosc-o1-background.yml`
- Full O1 survey workflow: `.github/workflows/survey-gwosc-o1-fullrun-background.yml`
