# Roadmap

The roadmap prioritizes trustworthy records over volume or interface development.

## Phase 1 — Reliable foundation

- [x] Establish an English-only, free-first project structure.
- [x] Separate repositories, entities, relations, and scientific claims.
- [x] Define independent evidence dimensions.
- [x] Define interoperable evidence locator selectors and a review gate for pinpoint evidence.
- [x] Add a standard-library registry validator and pull-request workflow.
- [ ] Audit every repository record against its canonical source; prioritize unknown and mixed license records.
- [x] Pin upstream evidence for each catalogued license component in the initial 38 repositories.
- [x] Build a [component-level license inventory](../examples/license-inventory/README.md) for all 59 recorded declarations and independently recheck eight prioritized raw source files; uninspected and unresolved terms explicit, no reuse approval.
- [ ] Resolve remaining third-party, dataset and file-specific terms before adopting individual resources.
- [ ] Select and publish the Library's own license and contribution reuse policy.
- [ ] Add source snapshots or immutable commit/release references where useful.

## Phase 2 — Evidence-led catalogue

- [x] Add an initial cross-disciplinary set of repository candidates, including formal mathematics, protein structure prediction, molecular simulation, scientific AI discovery indexes, and AlphaTensor.
- [ ] Add high-quality records across mathematics, physics, life sciences, chemistry, materials, Earth sciences, and AI for Science.
- [ ] Prefer primary sources, artifacts, and reproducible work over popular projects.
- [x] Add an AlphaTensor case study distinguishing its 4×4 F₂ result from AlphaEvolve's 4×4 complex result.
- [x] Add a small number of complete case studies rather than hundreds of shallow links (AlphaEvolve, AlphaFold 2, AlphaTensor, the rank-39 lower bound, rank-47 local optimality, and GW150914 open-strain timing).
- [ ] Record negative results, corrections, disputes, and failed replications.
- [x] Implement the bounded [owner-local bibliographic paper inbox](../examples/paper-inbox/README.md) with exact DOI/arXiv version identity, source-specific provenance and correction/access signals, offline frozen controls, and an archived actual blocked API pilot.
- [ ] Validate the corrected live discovery profile in a permitted network environment, expand domain and historical bands, and implement durable incremental pagination/revision watermarks without treating citations as scientific verification.
- [ ] Inspect primary sources and populate exact evidence locators before promoting claims to reviewed.

## Phase 3 — Library v0.1 discovery workflow

- [x] Define the first user journey and product boundary in [MVP specification](MVP.md).
- [ ] Stabilize the registry contract and search fields.
- [x] Enforce the machine-readable JSON Schema in CI; extend cross-collection ID/URL validation.
- [x] Add end-to-end Explorer tests for evidence navigation, keyboard selection, focus and narrow screens.
- [x] Show literal search matched-field reasons and improve targeted keyboard/mobile labels and measured text contrast ([search explainability](../examples/search-explainability/README.md)); full accessibility review remains open.
- [x] Add source provenance and a hash-checked scoped auxiliary evidence panel to the claim/discovery Explorer, distinguishing published data, derived arithmetic, archived controls and canonical count.
- [ ] Review screen-reader behaviour and complete an accessibility audit.
- [x] Build a lightweight static browser explorer; hosted deployment remains open.
- [x] Build local text and identifier search over the JSON registries.
- [x] Add CLI record inspection for full evidence and limitations.
- [x] Add CLI traversal of sourced relations.
- [x] Add integration tests for AlphaEvolve identifier/relation lookup and AlphaFold 2 evidence inspection.

## Phase 4 — Research knowledge graph

- [ ] Expand typed entities and sourced relations.
- [x] Trace affected claims through explicit dependencies and distinguish evidence that supports or contradicts a comparison target.
- [x] Add conservative, type-aware exact duplicate detection for DOI, arXiv, and canonical URLs; classify intentional cross-collection repository mirrors separately.
- [x] Define typed external-identifier fields for DOI, arXiv, ORCID, and ROR; populate directly verified DOI/arXiv identifiers on the current paper records where available.
- [ ] Expand identifier coverage across the catalogue, including ORCID, ROR, accession IDs, and authoritative source checks.
- [x] Build lightweight local graph exploration using free tools ([local Knowledge Graph explorer](../web/graph.html)); nodes and edges are read directly from the canonical JSON registries.
- [x] Add shortest directed evidence-path discovery between registered entities, exposing the basis, notes, and source URLs for every traversed relation; never infer missing edges.
- [x] Add [bounded directed multi-path and predicate-filtered CLI queries](GRAPH_QUERY.md) with exact source digests, optional trusted pin checks, provenance and explicit truncation/no-path semantics.
- [x] Add [source-centric discovery](../examples/source-impact/README.md) with exact source/evidence lookup and retained original edge direction.
- [x] Add [exact claim comparison workspace](../examples/claim-comparison/README.md) with separate scopes, archive evidence roles, original directed paths and no scientific comparability judgment.
- [ ] Track provenance and source versions.

## Phase 5 — Reproducibility and analysis

- [x] Add reproducibility protocols and environment descriptions.
- [x] Run the first exact reproduction and cross-check it with an independently maintained verifier.
- [x] Integrate scoped formal proof artifacts with replayable checks in [EXP-020](../experiments/exp020-lean/README.md). Canonical promotion remains separate.
- [x] Add a reproducibility record from a second scientific domain (GW150914 H1/L1 timing); independent external review remains open.
- [x] Add a quality-screened long-baseline Q-transform background comparison for GW150914 using two contiguous 4096-second H1/L1 file pairs, with a direct overlap check against the pinned 32-second v3 event files; this is descriptive, not calibrated significance.
- [ ] Explore cross-disciplinary candidate connections with explicit uncertainty and source trails.
- [x] Implement and execute the EXP-005 GW150914 detector-coincidence time-slide diagnostic; report dependence and injection limitations ([dedicated CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49636845431)).
- [x] Add per-record PSD estimation and within-source-record event/time-slide ranking for the three-segment GW150914 pilot; preserve global-PSD compatibility and explicitly report injection/dependence limitations ([EXP-007 full-data run #23](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49647596159), [time-slide run #49703353301](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703353301)).
- [x] Validate the segment-local PSD and per-record time-slide pipeline on two additional, widely separated full-O1 candidate intervals; retain injection-mask strata and separate per-record background summaries ([EXP-008 full-data run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703781533), [time-slide run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704412587)).
- [x] Extend the segment-local PSD and within-record time-slide pilot to four additional EXP-006 candidates (five matched O1 records total); verify pinned source hashes, per-sample quality, injection strata, 9,310 same-file pairs, and per-record summaries ([EXP-009 full-data run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49704787520), [time-slide run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49707768193)).
- [x] Complete a pre-registered 100-record finite-frame O1 calibration with an outcome-blind eligibility preflight, 92 fixed controls per record, 9,200 paired windows, 18,400 hashed Q maps, and exact hypergeometric prevalence bounds; report 0/100 record-level exceedances without interpreting the interval as an event p-value or false-alarm rate ([EXP-018 run #49794487848](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49794487848), [results](experiments/EXP-018-results-2026-12-16.md)).
- [x] Apply the AXIOM record protocol to [two O1 comparison targets](../experiments/exp019-replay/README.md) and preserve both outcomes.
- [x] Archive and independently replay real portable finite CVRs for the pinned NOAA descriptive arithmetic contrast and an explicitly synthetic negative control; canonical admission denied ([finite evidence transfer](../experiments/finite-noaa/README.md)).
- [ ] Resolve the EXP-019 WP-C scalar-correlation discrepancy with a pre-specified deterministic float64 correlation contract; preserve the exact Q-map match and all failed comparisons. The [26 December archive audit](../experiments/exp019-replay/FOLLOWUP_ARCHIVE_AUDIT_2026-12-26.md) confirms the follow-up result is byte-identical to the baseline and all 27,600 archived fixed-order `math.fsum` diagnostic scalars agree across two recorded runtimes. The cause of the earlier NumPy discrepancy and broader deterministic-contract validation remain open. The [separate bounded exact Pearson kernel candidate](../experiments/exp019-pearson-contract/README.md) addresses actual synthetic underflow/overflow failures with exact represented-input rounding and independent midpoint checks; it does not resolve historical scalar causality or the end-to-end trace pipeline. The work package remains open.
- [x] Complete the independent 100-record EXP-019 WP-D DQ/injection-mask audit and preserve its machine-readable result artifact ([run 50141584418](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50141584418)).
- [ ] Obtain independent external gravitational-wave analyst review of the EXP-018/019 sampling frame, DQ masks, injection treatment, and interpretation.

## Phase 6 — Open research infrastructure

- [x] Add a local versioned claim-evidence export and trusted-checkout verification, including direct graph provenance and opt-in preserved EXP-019 comparison replay ([0.1 dossier format](CLAIM_EVIDENCE_EXPORT.md)).
- [x] Generate a deterministic versioned local static index, JSON schemas and content-pinned claim dossiers; exercise them via actual HTTP GET and failure controls.
- [x] Add an actual pin-verifying read-only client with locally trusted schema validation, explicit URL/path and response bounds, and real HTTP tampering/redirect/unknown-claim controls.
- [x] Add an [explicit two-profile portable research packet catalog](../examples/research_packets/README.md) with Palmer and NOAA graph paths, CC0 source data, descriptive calculation and archived CVR bytes, independently pinned local-snapshot verifiers and explicit noncanonical receipts.
- [x] Preserve and actually reverify [mixed AXIOM dependency-workflow receipts](../experiments/mixed-workflow/README.md) for both complete and deliberately NOT_RUN variants, with independently derived source-case mapping and no canonical promotion.
- [x] Make both reviewed workflow variants accessible through a [separate static archive API](WORKFLOW_ARCHIVE_API.md) and [browser archive view](../web/workflows.html), with exact byte checks and explicit no execution/canonical authority.
- [x] Preserve and actually replay a separate [source-bound workflow](../experiments/source-bound-workflow/README.md) with all six typed mappings validated even where the backend is NOT_RUN, unchanged original workflow report pins and separate archive-only browser view.
- [x] Preserve and actually verify two [literal NOEMA reported quantity associations](../experiments/noema-quantity-bridge/README.md) through exact AXIOM adapter/source mapping, distinct authored provenance and no new canonical/graph authority.
- [x] Preserve an [established formal algebra identity demonstration](../experiments/formal-sophie-germain/README.md) with actual independent polynomial certificate verification, negative witness and explicit resource nonproof; separate from scientific/canonical registry.
- [x] Export and independently recheck its two [portable formal CVRs](../experiments/formal-sophie-germain-cvr/README.md) under AXIOM common schema, with exact original certificate/report bytes, explicit canonical denial and no resource-nonproof CVR.
- [x] Add an [established formal whole-interval inequality demonstration](../experiments/formal-interval-cover/README.md) with exact independent Bernstein-cover certificate, rational negative witness and known-true depth-limit nonproof; separate noncanonical formal evidence.
- [x] Add an opt-in v0.2 auxiliary evidence profile and pin-verifying local client for the exact archived NOAA finite transfer; retain v0.1 and deny canonical promotion.
- [x] Add [loopback-only read-only query HTTP API](../examples/local-query-api/README.md) with existing exact CLI function parity and actual local socket failure tests; no public hosting.
- [ ] Stabilize the public data format/version policy and publish a hardened read-only API; local HTTP and static exports are not hosted services.
- [x] Add [local candidate intake and deterministic review queue](../examples/candidate-intake/README.md), with strict schema and scoped pinned arithmetic; no automatic registry admission.
- [x] Add [digest-bound local reviewer decision history](../examples/candidate-review/README.md) with explicit dispositions and open obligations, no authenticated reviewer or canonical approval.
- [ ] Support independent contributors and research groups, including independent human review and approved contribution policy.
- [ ] Add optional AI-assisted discovery and triage only with human-inspectable evidence trails.
- [ ] Keep the core catalogue independent of paid providers and hosted services.

## Non-goals

- No pay-to-rank or sponsored scientific status.
- No automatic declaration that AI-generated work is correct.
- No single opaque verification score.
- No expensive infrastructure before a demonstrated need.
- No large web application before the underlying records are reliable.


## Cross-disciplinary reproduction — GW150914 open strain

[EXP-003](experiments/EXP-003-gw150914-open-strain.md) is complete as a bounded physics replication using official GWOSC v3 H1/L1 4 kHz strain. The nine whitened cross-correlation estimates (three nearby event windows × three passbands) all recover a +7.32421875 ms H1-minus-L1 lag. DQ flags passed in event and control windows. See the [case study](case-studies/gw150914-open-strain-timing.md) and [CI run #9](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49503632620). This is not a matched-filter detection-significance reproduction. The follow-up [EXP-004 long-baseline comparison](experiments/EXP-004-gw150914-long-baseline-background.md) now uses three matched 4096-second O1 file pairs and 372 common valid controls. In [run #14](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49516122979), H1's event peak ranked first but was only 1.037× its largest sampled control; L1 ranked second, with one control exceeding the event (event/max-control ratio 0.806). The distant third segment had lower control maxima in both detectors, reinforcing temporal background variability. The complete three-segment EXP-004 workflow was independently repeated in [run #20](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637225669), reproducing the exact result JSON and all eight source-file hashes from run #14. All three L1 files retain the CW hardware-injection condition. The sampled exceedance counts are descriptive, not a p-value or false-alarm rate. [EXP-005](experiments/EXP-005-gw150914-time-slide-background.md) now computes 5,720 exact-GPS, same-file nonzero-lag H1/L1 pairs from the preserved EXP-004 Q-transform records. The event's minimum detector percentile is 0.99731, above the maximum slide statistic of 0.98253, with zero slide pairs at or above the event. The 372 unique windows per detector are reused up to 16 times; this is exploratory and not a calibrated significance estimate. A dedicated workflow verifies the source artifact and reproduces the JSON result twice ([run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49636845431), [run #2](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637025646)); the second CI artifact preserves the result JSON, source hash, EXP-004 plot, and SHA-256 manifest. A segment-conditioned sensitivity analysis also ranks each detector against its own source-interval controls; the event remains above all 5,720 slide pairs (maximum joint rank 0.98047 versus event rank 1.00000) and passed in [CI run #4](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637488463)  and [CI run #5](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49637873340), with the latter pinned to the fresh EXP-004 run #20 artifact. EXP-006 then surveyed the full O1 archive: 1,330 matched H1/L1 4 kHz intervals, 766 meeting a 90% minimum detector duty-cycle metadata screen, and ten widely separated candidates with 100% duty in both detectors. This is metadata-only; per-sample quality/injection checks and segment-local PSD are still required. See [EXP-006](experiments/EXP-006-gw150914-full-o1-background-candidate-survey.md) and [full-run survey CI run #3](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49639189330). The overlapping event excerpts from the 4096-second O1 and 32-second v3 releases agree to relative RMS differences of approximately 2.8e-12 in both detectors, without being bitwise identical ([EXP-004 run #8](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49514646710)). [EXP-008](experiments/EXP-008-gw150914-o1-candidate-pilot.md) extends the segment-local PSD method to two additional O1 candidates. The early candidate has all five inspected injection flags clear of injections in both detectors; the late candidate has the CW hardware-injection condition present in both. The three intervals yield 5,800 exact-GPS, same-file time-slide pairs; per-record maximum joint rank statistics are 0.96281, 0.98047, and 0.98047. The event remains at joint rank 1.00000, but this is descriptive only because windows are reused up to 16 times and the background is not calibrated. [EXP-007](experiments/EXP-007-gw150914-segment-local-psd.md) adds a separate detector PSD per 4096-second source record and ranks the event against the 121 controls in its own record. The event/control maximum ratios are 1.0253× (H1) and 1.9398× (L1). The corresponding within-record time-slide analysis uses 5,720 same-file pairs; the event statistic is 1.00000, the maximum slide statistic 0.98047, and zero pairs reach the event. This is a robustness diagnostic only: windows are reused up to 16 times, the per-record empirical samples are small, and L1 CW injection persists. Both [EXP-007 run #23](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49647596159) and [time-slide run #49703353301](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49703353301) passed.


[EXP-009](experiments/EXP-009-gw150914-o1-expanded-candidate-pilot.md) extends the per-record PSD analysis to five matched O1 intervals and 618 common valid controls. The within-event-record H1/L1 ranks remain first, but H1's peak is only 1.0253× its strongest same-record control. The time-slide workflow produced 9,310 exact-GPS same-file pairs; the event joint rank is 1.00000 and the maximum constructed pair is 0.98047. The 13-test suite passed. These pairs reuse windows up to 16 times and are not independent; zero exceedances are not calibrated significance. CW injection remains present in the event L1 record and in selected candidate strata.
## GW150914 independent record holdout — EXP-017

- [x] Freeze a metadata-only holdout selection from the 756 eligible matched O1 intervals not used in the eleven earlier records.
- [x] Select ten non-overlapping records across ten equal-width GPS-time strata using the fixed `EXP-017-v1` SHA-256 ranking seed.
- [x] Freeze the primary 20–300 Hz zero-lag comparison and the EXP-016 event benchmark before inspecting new strain data.
- [x] Download and checksum all twenty official H1/L1 HDF5 source files; all source hashes match the result provenance.
- [x] Validate sample-level DATA/CBC_CAT1/CBC_CAT2 masks and preserve injection-status strata.
- [x] Process all 1,248 eligible common centres on the inherited 128-position grid using record-local PSDs and the pinned Q-transform; preserve 2,496 unique map digests.
- [x] Report pooled and per-record holdout distributions, benchmark exceedance counts, hashes, and limitations without converting them into inferential probabilities ([EXP-017 results report](experiments/EXP-017-results-2026-12-16.md); [successful workflow run #49763882712](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49763882712)).

See the [EXP-017 pre-registered protocol](experiments/EXP-017-gw150914-independent-o1-holdout.md), [frozen selection manifest](../data/exp017/selection-manifest.json), and [completed results report](experiments/EXP-017-results-2026-12-16.md). The primary event-reference benchmark is 0.8607; none of 1,248 eligible holdout controls reached it. This is descriptive only, not a calibrated significance or detection result.

## GW150914 record-level background calibration — EXP-018

- [x] Define the finite candidate frame from the immutable EXP-006 metadata artifact: 746 non-overlapping 4096-second records after excluding the 21 previously analyzed records.
- [x] Freeze a 100-record simple random sample without replacement using a 256-bit CSPRNG seed and SHA-256 ranking; preserve the seed and selected GPS starts.
- [x] Freeze the zero-lag 20–300 Hz record maximum and fixed 0.8607 event-reference benchmark; an outcome-blind preflight amended the initial 96-control design to a common fixed K=92 before numerical analysis.
- [x] Implement exact finite-population hypergeometric confidence intervals for the record-level exceedance proportion; do not treat windows as independent trials.
- [x] Download and checksum all 200 official GWOSC H1/L1 source files; all 100 records supplied exactly 92 valid paired controls (9,200 paired windows).
- [x] Compute and hash all 18,400 finite detector Q maps; preserve per-window correlations, injection-condition strata, and per-record maxima.
- [x] Publish the calibration report, exact hypergeometric confidence interval, source provenance, and interpretation limits after the full workflow passed ([results](experiments/EXP-018-results-2026-12-16.md); [run #49794487848](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49794487848)).

The result was 0/100 sampled record-level maxima at or above 0.8607. The exact equal-tail 95% interval for the finite 746-record frame is 0–25 records (0–3.351%); the one-sided exact 95% upper bound is 2.681%. This is a finite-frame prevalence estimate, not an astrophysical FAR or detection-significance estimate. See the [EXP-018 results report](experiments/EXP-018-results-2026-12-16.md), [protocol](experiments/EXP-018-gw150914-record-level-o1-calibration.md), and [frozen sample lock](../data/exp018/selection-manifest-lock.json).

## First reproducibility pilot — AlphaTensor F₂⟨4,4,4⟩ rank 47

The first end-to-end pilot is an exact, finite mathematical reproduction rather than a broad scientific claim. It is selected because the target object is explicit, the coefficient field is finite, and correctness can be checked exhaustively.

- [x] Retrieve and preserve the exact plain-text factorization from a traceable ProofXiv artifact; its published content-address hash is checked in CI.
- [ ] Record source repository, commit, file path, license/provenance metadata, and SHA-256.
- [x] Independently inspect and document the factor-matrix orientation and flattening conventions, including the transposed-C/W mapping.
- [x] Convert the source representation into the Library verifier input without changing the mathematical data.
- [x] Run the Library verifier over all 4,096 tensor coefficients in F₂ and require rank 47 (GitHub Actions run #89 passed).
- [x] Add the source artifact, conversion code, and regression fixture; license/provenance review remains open.
- [x] Add a deliberate corruption test proving that a changed coefficient is rejected.
- [x] Cross-check the source U/V/W arrays element-by-element against the independent Matrix Multiplication Catalog export.
- [x] Add and execute a second exact verification implementation using basis-input products; check all 4,096 output bits and reject a corrupted factorization.
- [x] Check all 256 basis products with the reference rule inside Lean. Archive the [statement and evidence](../experiments/exp020-lean/evidence/50606046735/manifest.json) and recheck the record offline.
- [x] Prove the extension from singleton pairs to arbitrary sums of 4×4 matrix units over F₂ for the 47 fixed mask triples in [EXP-020-F](../experiments/exp020-lean/evidence/50685170744/bilinear/project/Challenge.lean).
- [x] Compare the extracted scheme against the original published factorization data and document the [axis and output conventions in EXP-020-G](../experiments/exp020-lean/source/README.md).
- [x] Execute the Matrix Multiplication Catalog's Java `SymbolicVerifier` against the pinned scheme; it returns `OK F2 : exact in F2` and rejects a one-bit-corrupted copy (Library CI run #1).
- [x] Execute the companion exact Python/C++ scripts for the new lower bound R_F₂(⟨4,4,4⟩) ≥ 39 using pinned code and hash-checked inputs (CI run #2 passed).
- [x] Retrieve, hash-check, and inspect the v2.0 source archive for the rank-47 local-optimality proof without executing its research code.
- [x] Audit the archived C++ certificate checker implementation and its independent specification; no network, shell execution, or file mutation found in the checker.
- [x] Reproduce the AlphaTensor depth-18 `set2_at47` certificate for the AlphaTensor scheme (one valid block, zero invalid blocks; [CI run #1](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49498795483)).
- [ ] Evaluate whether a depth-19 local-optimality search can find a rank-46 witness or produce a tractable certified search; a single 19-term subset with rank at most 18 would suffice for a rank-46 upper bound.
- [x] Publish a reproducibility report stating exactly what was and was not established.

**Pilot boundary:** the Library has verified that the supplied factor matrices implement 4×4 matrix multiplication over F₂ using two in-house exact methods and the external Matrix Multiplication Catalog Java SymbolicVerifier. The extracted source and catalog JSON factors agree element-by-element. The lower-bound paper's companion scripts have passed in CI; a separate local-optimality preprint is now recorded as a search constraint, not as a global rank lower bound. The current rank interval is [39,47]; this does not prove rank optimality, hardware speed, or transfer to ℝ/ℂ.


## EXP-019 — independent reproduction of EXP-018 (17 December 2026)

- [x] WP-A: close the provenance chain with the pinned outcome-blind preflight, 200/200 source hashes, frozen sample identity, and corrected verifier (742/742 checks passed).
- [x] WP-B: exact replay of the same frozen pipeline; all 9,200 window values in each of three bands, 100 record maxima, 18,400 Q-map digests, 200 source checksums, and sample seed match the original EXP-018 artifact exactly ([run #49936416732](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/49936416732); [results](experiments/EXP-019-results-2026-12-17.md)).
- [ ] WP-C: implement an independent mathematically equivalent Q-transform, validate it on frozen synthetic fixtures, then compare the predeclared raw-data subset.
- [x] WP-D: perform independent sample-level DATA/CBC_CAT1/CBC_CAT2 mask checks and injection-flag accounting.
- [ ] Obtain external gravitational-wave methodological review before making stronger scientific claims.

The exact replay confirms computational repeatability of the existing code path; it is not an independent signal-processing implementation or astrophysical significance test.
