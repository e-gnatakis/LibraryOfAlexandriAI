# EXP-020 — AnTT formal-verification pilot

**Status:** proposed pilot; no AnTT build or proof has yet been executed by this Library.  
**Created:** 2026-12-18  
**External tool:** [Anthropic Rattle](https://github.com/anthropics/rattle), specifically its AnTT proof assistant.  
**Pinned source revision:** `3237c1496bb7566637d2bacf51c67d8c984d4e56` (Rattle repository `main` at the time of inspection).

## 1. Decision

Evaluate **AnTT as an optional, isolated formal-proof toolchain** for selected mathematical claims and computational certificates.

Do not integrate the Rattle compiler into the Library's normal runtime, Python tooling, or required CI at this stage. Rattle is a Rust-like verified-systems language; AnTT is the directly relevant component for writing and checking mathematical proofs.

This is an evaluation decision, not an endorsement of Rattle/AnTT as production-ready or as an independent authority on scientific truth.

## 2. Why it may fit

The Library already distinguishes:
- author-stated mathematical claims;
- exact computational checks;
- independently reproduced computations;
- formal proofs and their assumptions.

AnTT could add a further, inspectable proof artifact. Its dependent type theory and proof checker may be useful for formalizing small lemmas and, if the pilot succeeds, a bounded part of the AlphaTensor rank-47 certificate.

A successful proof would establish only the encoded proposition from its stated assumptions and trusted base. It would not by itself establish that the proposition is the right interpretation of a paper, that source data are authentic, or that a broader scientific conclusion follows.

## 3. Facts and constraints verified from the upstream repository

The upstream README and AnTT README state:

- Rattle and AnTT are research previews, not maintained, and not accepting contributions.
- The project is not security audited and explicitly says not to use it for production or verification of untrusted/malicious code.
- AnTT requires Rust via `rustup`, uses the toolchain pinned in upstream `rust-toolchain.toml`, and requires a C compiler for `mimalloc`.
- The documented AnTT build command is `cargo build --release -p antt -p antt-core`.
- Upstream reports an approximately 15-minute build and 9 GiB memory requirement.
- Extensive testing is stated to be on x86-64 Linux; other targets are not vouched for.
- AnTT's documented trusted base includes its fast kernel, serializer and code passing terms to it, prior caches, enabled native extensions, selected third-party crates, and the Rust toolchain. The elaborator and plugins are trusted to translate source into the intended statement.
- For an important theorem, upstream documents rechecking with a fresh cache using `antt-core` and the slow kernel.
- The top-level Rattle repository is Apache-2.0, with third-party notices and additional license files in parts of the tree. No upstream source will be copied or vendored in this pilot.

Primary upstream references:
- https://github.com/anthropics/rattle
- https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/README.md
- https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/docs/primer.md
- https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/AGENTS.md
- https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/LICENSE
- https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/NOTICE

## 4. Proposed experiment

### EXP-020-A — toolchain and checker smoke test

1. Check out the exact upstream revision above; do not track a floating `main`.
2. Build AnTT on a supported x86-64 Linux environment, recording OS, Rust toolchain, compiler versions, peak memory, duration, and all build commands.
3. Create a minimal standalone AnTT project following the upstream primer.
4. Prove a small arithmetic identity without holes or admitted axioms.
5. Run the ordinary checker.
6. Recheck the named theorem with a fresh cache using `antt-core` and the slow kernel, following upstream's documented procedure.
7. Preserve the source, complete logs, toolchain fingerprint, and proof output as an experiment artifact.

**Pass criteria:** a clean build from the pinned revision; the project check exits successfully with no holes or unapproved axioms; the fresh-cache slow-kernel recheck accepts the intended theorem; a second clean run reproduces the same verdict.

A build failure due to runner memory or platform limitations is an infrastructure limitation, not evidence that the proof assistant is unsound or unusable.

### EXP-020-B — finite-field lemma

If A passes, formalize a small, explicit lemma over the two-element field (or an equivalent bit-level representation), with all definitions and assumptions visible.

The purpose is to test whether AnTT's available libraries and proof workflow are suitable for the algebra used by the Library's existing AlphaTensor F₂ verification.

### EXP-020-C — AlphaTensor certificate slice

If B passes, select one bounded coefficient identity from the existing 4×4 F₂ rank-47 certificate:
- define the exact proposition from the frozen certificate data;
- prove it in AnTT;
- check it with the normal checker and, for the final result, the fresh-cache slow kernel;
- compare the proposition and inputs against the existing exact Python verifiers;
- record precisely which coefficient or identity was covered.

Only after a successful slice should we estimate the work required to formalize all 4,096 tensor coefficients. A partial proof must never be described as a formal verification of the full rank-47 certificate.

## 5. Integration boundary

For the pilot:
- keep AnTT outside required project CI;
- do not add a mandatory dependency to Python scripts or registry validation;
- do not vendor upstream code;
- pin the upstream commit and preserve upstream license/notice references;
- do not share AnTT or Bazel caches across trust boundaries;
- do not feed untrusted source/build files into the toolchain;
- do not change any existing scientific claim status or verification label.

If the experiment succeeds, the preferred integration is a separate, optional proof-artifact directory with a manifest recording source revision, toolchain, proposition, assumptions, checker mode, and hashes. The Library's existing exact Python verification remains independently useful and is not replaced.

## 6. Stop conditions

Stop or defer integration if:
- the pinned toolchain cannot be built in a reproducible free environment;
- the intended theorem cannot be stated without hidden assumptions or admitted axioms;
- the slow-kernel recheck cannot be reproduced;
- the trusted base or licensing scope cannot be documented clearly;
- the proof effort adds complexity without materially increasing confidence or inspectability.

## 7. Current outcome

**Decision:** retain AnTT as an optional, isolated formal-proof backend for selected mathematical claims and certificates. Do not integrate it into the Library runtime or required general-purpose CI. This is a bounded tooling decision, not a production endorsement.

### EXP-020-A — toolchain smoke test: PASS

- Pinned upstream revision `3237c1496bb7566637d2bacf51c67d8c984d4e56` built successfully on a free GitHub-hosted x86-64 Linux runner.
- Release build of `antt` and `antt-core` completed in 14m58s; peak resident memory was approximately 6.0 GiB.
- A polymorphic identity theorem was accepted with zero rejected declarations and zero holes.
- The ordinary checker and fresh-cache slow-kernel recheck both passed twice.
- Each slow-kernel report checked 155 items; no native extensions and no axioms were reported.
- Workflow: [#50360437980](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50360437980). General validation: [#50370003023](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50370003023).

### EXP-020-B — finite F₂ algebra: PASS, bounded scope

- Represented F₂ by Bool, with XOR addition and AND multiplication.
- AnTT accepted 12 declarations, zero rejected declarations, and zero holes.
- Three selected laws were slow-kernel rechecked twice with separate fresh caches: additive characteristic two, additive associativity, and left distributivity.
- This is a finite-carrier law suite, not a packaged `Field` or `CommRing` instance. Multiplicative associativity and zero absorption were not included.
- Workflow: [#50369910012](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50369910012).

### EXP-020-C — AlphaTensor coefficient slice: IN PROGRESS

- The selected coefficient is A[0,3] × B[3,0] → C[1,2], with source W coordinate 9 due to the catalog's output-coordinate transpose.
- The standard-library source audit expects six contributing rank terms: zero-based indices 21, 22, 26, 27, 29, and 30; their parity is zero in F₂.
- First workflow attempt [#50379281828](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50379281828) stopped before AnTT build/check. The expected digest was a 40-character Git blob SHA-1 mistakenly labelled as SHA-256. This was an audit metadata defect, not a failed mathematical check.
- The expected SHA-256 was corrected to `65724d9a6faa74454621c9cab76a8e34685e8ce29c7f0000250b93bb79b70acd`; the corrected workflow is [#50379899051](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50379899051).
- EXP-020-C must remain in progress until the fixture audit passes and the coefficient theorem is accepted by the ordinary checker and slow-kernel rechecked in two fresh caches.
- Even on success, this proves only the selected coefficient identity and source-to-expression bridge, not all 4,096 tensor coefficients, the complete rank-47 decomposition, rank optimality, or any result outside F₂.

### Integration boundary reaffirmed

AnTT remains an optional, pinned, isolated toolchain. Proof artifacts should record source revision, toolchain fingerprint, exact proposition, assumptions, checker mode, fresh-cache status, and hashes. The Library's existing exact Python verifiers remain separate and useful. No AnTT dependency is added to the Library runtime, registry validation, or mandatory general CI.

No scientific claim status has been upgraded by the AnTT pilot. A formal proof of a bounded proposition must not be presented as validation of a broader scientific interpretation.
