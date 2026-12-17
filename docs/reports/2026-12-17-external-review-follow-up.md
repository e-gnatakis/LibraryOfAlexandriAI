# External Review Follow-up — 17 December 2026

**Purpose:** map the consolidated technical/scientific review to repository changes, verified evidence, and remaining gates.  
**Status:** implementation follow-up; this document is not a journal peer review or independent scientific endorsement.

## Executive response

The review's overall judgement is consistent with the repository's own maturity statement: the Library is a serious, evidence-first early prototype, not an established reference service. Its strongest current property is transparent separation of claims, source publications, artifacts, formal checks, reproductions, and limitations. Its weakest points are the still-small catalogue, incomplete source-by-source review, unresolved governance/licensing, and the lack of independent external scientific review.

The review also identified actionable engineering gaps. The relation-contract gap has since been addressed in code. Pinpoint evidence locators are now part of the schema, but existing source records have not been populated with invented page or quotation references. The GW150914 EXP-018 audit is being advanced separately from the broader product work.

## Review findings and response

| Review finding | Repository response | Current status |
|---|---|---|
| The project is methodologically serious but early-stage | Project status and README explicitly describe a local prototype and avoid claiming a hosted service or universal truth certification | Acknowledged |
| Small catalogue: 27 repository records and five initial scientific claims | Counts are surfaced in the project dashboard; catalogue breadth remains a deliberate future task after provenance quality | Open |
| Heterogeneous knowledge-graph relations need strict endpoint semantics | JSON Schema now constrains the predicate vocabulary; semantic validation enforces allowed subject/object entity-type pairs; repository/entity mirrors and claim/discovery foreign keys are checked | Implemented; general CI passed |
| Claims need exact source passages, not only source URLs | Added W3C-compatible quote, text-position, fragment, and XPath selectors; reviewed discoveries require at least one locator | Contract implemented; source-by-source population open |
| EXP-018 sampling and preflight need independent scrutiny | The selection script freezes a 100-record SRSWOR from a 746-record frame using a SHA-256 rank and a fixed seed. The preflight source code performs only source validation and eligibility counting; it does not calculate PSDs, Q maps, or correlations. The seed's entropy origin is not cryptographically attested | Static code review completed; entropy provenance remains a limitation |
| EXP-018 DQ masks and injections need independent re-checking | Added a separate WP-D implementation that reads the checksum-pinned HDF5 DQ and injection masks, recomputes all 128 candidate positions, and checks all 92 selected windows per record against the frozen results | Unit tests passed; full 100-record workflow pending |
| L1 hardware-injection condition must not be hidden | Existing reports disclose the L1 CW injection condition. WP-D independently classifies every NO_* injection flag across each selected 8-second context | Causal attribution is not claimed; WP-D pending |
| EXP-019 WP-C has tiny scalar discrepancies despite exact Q-map digests | The full-sample comparison reports exact Q-map archive digests and source checksums, while scalar correlation differences remain around 10^-15. Baseline and independent runs used the same NumPy 2.5.5, SciPy 1.18.1, and h5py 3.16.0 versions; simple package-version drift is therefore not the explanation | Unresolved; do not silently add a tolerance |
| README foregrounds too many audit links | Top navigation was reduced to core user journeys and the local claim-inspection workflow was made the main practical entry point | Updated |
| No project-wide license | No license was selected. This is a governance decision requiring the maintainer's explicit choice; external resource licenses remain separate | Open; intentionally not guessed |
| GitHub sidebar metadata and community adoption are absent | Current GitHub API snapshot reports no repository description, homepage, or topics, and zero stars, forks, and watchers | Presentation/adoption gap; not a scientific-quality metric |

## EXP-018 / EXP-019 code-level audit notes

### Frozen sample and outcome-blind preflight

The reviewed preflight implementation:
- checks the frozen 100 GPS starts against the expected sample;
- downloads and validates the H1/L1 HDF5 source pair;
- verifies detector/GPS metadata and source SHA-256;
- recomputes the inherited common-centre eligibility list;
- records the eligible-centre census and source hashes;
- computes zero PSDs, zero Q maps, and zero correlations.

The preflight artifact is pinned by digest in the independent WP-D driver. This supports the claim that the *implemented preflight code path* is eligibility-only. It does not cryptographically prove the historical entropy source for the fixed selection seed; that limitation remains disclosed.

### Independent DQ and injection logic

The WP-D implementation was compared at code level with the frozen production rules:
- candidate centres use file start + 16 seconds + 32 seconds × index;
- event-proximate centres are excluded using the 16-second rule;
- DATA, CBC_CAT1, and CBC_CAT2 bits must be active over the complete 8-second context;
- all strain samples in that context must be finite;
- injection absence flags are classified as absent, present, or mixed over the same 1-Hz context.

A deterministic parity suite was added to compare the independent DQ and injection primitives with the production helpers. The dedicated workflow's unit-test step passed all eight tests after a test-fixture boundary error was corrected. This is a software-level result, not yet the 100-record scientific audit.

### WP-C scalar comparison

The full-sample WP-C report remains a partial pass:
- Q-map archive digests: 18,400/18,400 exact;
- source-file hashes: 200/200 exact;
- record/window identities and primary exceedance flags: exact;
- scalar correlations: non-bitwise-identical at approximately 10^-15.

Both workflow logs show NumPy 2.5.5, SciPy 1.18.1, and h5py 3.16.0. The cause of the last-bit scalar differences has not been isolated. The correct response is to specify and test a deterministic correlation implementation, then re-run; not to round or relax the comparator after observing the mismatch.

## Remaining priority gates

1. **Finish WP-D:** require all 100 records, 12,800 candidate positions, 9,200 selected paired windows, 200 DQ-mask hashes, 200 injection-mask hashes, exact preflight eligibility, and exact frozen 92-centre identity. Report any unknown or mixed injection flags explicitly.
2. **Close WP-C scalar reproducibility:** establish a deterministic float64 Pearson-correlation contract using synthetic tests before re-evaluating the preserved Q-map outputs. Preserve the current discrepancy report.
3. **Populate evidence locators:** inspect primary sources and add verified selectors to each claim; do not promote claims to reviewed before this is done.
4. **Complete governance:** audit each candidate's license at the correct scope, then ask the maintainer to choose the Library's own license and contribution policy.
5. **Improve public discoverability:** add a concise GitHub description and appropriate topics; do not treat stars or forks as scientific validation.
6. **Obtain independent external review:** prioritize a gravitational-wave data analyst for the GW150914 protocols and a separate reviewer for the mathematical reproduction records.

## Non-claims

- This follow-up does not establish an astrophysical p-value, false-alarm rate, or detection significance for GW150914.
- Exact Q-map reproduction is not the same as independent scientific replication or peer review.
- DQ/injection flags describe data-quality and operating conditions; they do not prove causal origin.
- Metadata agreement and source locators do not, by themselves, prove that a scientific claim is true.
- No project-wide license has been chosen by this report.
