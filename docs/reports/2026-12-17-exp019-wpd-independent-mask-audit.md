# EXP-019 WP-D — Independent DQ and Injection-Mask Audit

**Date:** 17 December 2026  
**Workflow:** [GitHub Actions run #50141584418](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50141584418)  
**Audited revision:** `a75ab729993e6b24b3b7ccb5c3ca7a8f6fc8008a)  
**Workflow conclusion:** success

## Scope

WP-D independently re-read the frozen 100-record EXP-018 O1 sample's H1/L1 HDF5 source files and recomputed data-quality (DQ) eligibility and hardware-injection classifications. The audit used Python 3.12, NumPy, SciPy, and h5py; GWpy was deliberately not installed as a runtime dependency.

The workflow retrieved three immutable inputs: the EXP-006 candidate frame, the outcome-blind EXP-018 eligibility preflight (run #49791093128), and the frozen EXP-018 baseline result. It rebuilt the selection manifest and checked the frozen seed and selected GPS starts before auditing the source masks.

## Results

All workflow assertions passed:

| Check | Result |
|---|---:|
| Frozen records independently matched to preflight | 100 / 100 |
| Selected control-centre sets matched to frozen baseline | 100 / 100 |
| H1/L1 source HDF5 checksums verified | 200 / 200 |
| DQ mask arrays read and hashed | 200 / 200 |
| Injection mask arrays read and hashed | 200 / 200 |
| Paired-window injection strata matched to frozen baseline | 9,200 / 9,200 |
| Selected 8-second contexts satisfying DQ validity | All |
| Independent mask-audit unit tests | 8 / 8 passed |

The audit independently evaluated the frozen 128-position candidate grid, required DATA, CBC_CAT1, and CBC_CAT2 quality flags throughout each 8-second context, and rejected contexts containing non-finite strain samples. It selected 92 common control centres per record and compared their exact GPS identities with the baseline.

### Injection-mask summary

Across the 9,200 paired windows per detector, the `NO_CW_HW_INJ` flag classified as follows:

| Detector | Flag set throughout (no CW injection) | Flag unset throughout (CW injection present) | Mixed | Unknown |
|---|---:|---:|---:|---:|
| H1 | 3,404 | 5,796 | 0 | 0 |
| L1 | 2,508 | 6,692 | 0 | 0 |

For each of `NO_CBC_HW_INJ`, `NO_BURST_HW_INJ`, `NO_DETCHAR_HW_INJ`, and `NO_STOCH_HW_INJ`, all 9,200 windows in each detector had the corresponding NO_* flag set throughout. These are operating-condition classifications, not causal explanations for any observed correlation.

## Important provenance limitation

The frozen outcome-blind preflight preserved source-file checksums and derived eligible-centre lists, but did **not** preserve raw DQ/injection mask vectors. Consequently, WP-D:
- independently read and hashed all 200 source files' DQ and injection mask arrays;
- independently recomputed eligibility and injection strata from those arrays;
- obtained exact agreement for every eligible-centre list and all 9,200 paired-window injection classifications.

It does **not** claim a direct byte-for-byte comparison between two independently archived raw mask vectors, because the preflight did not archive those vectors. Future preflights should preserve compact raw-mask snapshots or their canonical serialized representation if direct vector-level comparison is required.

## Interpretation and non-claims

WP-D is a successful independent audit of source-file identity, DQ eligibility, selected control-centre identity, and injection-mask classification for the frozen EXP-018 sample. It supports the integrity of those parts of the analysis pipeline.

It does **not** resolve the WP-C scalar-correlation discrepancy at approximately one ULP, certify the independent Q-transform/post-processing chain, establish astrophysical significance, produce a p-value or false-alarm rate, or constitute independent scientific peer review. EXP-018's primary result and its stated finite-frame interpretation remain as documented in the EXP-018 results report.

## Reproduction

The complete machine-readable result is preserved as artifact [`exp019-independent-mask-audit` (ID 17162970932)](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50141584418). The progress JSONL is preserved as artifact [`exp019-mask-audit-progress` (ID 17162581438)](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50141584418).

The workflow completed all 13 substantive steps successfully, including artifact preservation. The audit code and deterministic parity tests are in `scripts/exp019_mask_audit.py`, `scripts/run_exp019_mask_audit.py`, and `tests/test_exp019_mask_audit*.py`.

## Next gate

With WP-A, WP-B, and WP-D passed, the remaining EXP-019 gate is WP-C: diagnose the tiny scalar-correlation mismatch without retroactively relaxing comparison criteria. The next investigation should isolate numerical operation order, dtype promotion, reduction/accumulation order, and platform/library effects using frozen diagnostic inputs. Any comparison policy must be declared before rerunning the full sample.
