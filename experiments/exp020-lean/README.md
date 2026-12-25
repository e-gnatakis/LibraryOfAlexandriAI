# EXP-020 · Lean checks through AXIOM

[EXP-020-G](source/README.md) connects the original DeepMind array to the archived EXP-020-F theorem. The source comparison runs separately from the proof.

## EXP-020-C · One coefficient

See the [original AnTT coefficient experiment](../../docs/experiments/EXP-020-C-alphatensor-coefficient.md).


The [Lean project](../../experiments/exp020-lean/project) encodes the entire
47-term sum for the same **one** coefficient. For binary inputs, the parity of
the sum of the integer products is the sum of those products over F₂. The
ordinary matrix product of basis matrices E₀₃ and E₃₀ is E₀₀, whose entry at
(1,2) is zero.

[The input audit](../../scripts/check_exp020_lean.py) reconstructs the challenge
from the pinned catalog JSON and the solution from the pinned text source.
These are two encodings of the same scheme. It checks all 141 selected bits,
their order, the six active indices, and the exact theorem and policy files.
Using column 6 directly in the catalog instead of 9 would still produce zero,
but from terms 14, 17, 18, 19, 30 and 31. The orientation regression test covers
that failure. The Lean kernel checks the resulting closed arithmetic, while
the file parsing, coordinates and correspondence to the scientific statement
remain subject to separate review.

The challenge uses `decide`, the solution uses `rfl`, and the workflow checks the solution
with `#print axioms` before comparison. The first [run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50598050789)
with an empty comparator allowlist failed in Nanoda while loading transitive
Lean declarations. The original adapter reported REJECTED. Treat that
execution as inconclusive. The comparator now permits Lean's standard
`propext`, `Quot.sound` and `Classical.choice` for the environment. The
solution itself must have no axiom dependencies. The negative control flips the W bit at term 21 and changes the
target to one. That proof should compile on its own and be rejected against
the original challenge. A timeout or inconclusive result fails the run.

### Reproduce

Run the [isolated workflow](../../.github/workflows/exp020-lean.yml), or use
Linux as a non-root user with bubblewrap, Lean 4.37.0, the dependencies in
`requirements-ci.txt`, and AXIOM installed from an unmodified checkout of
[09aee57](https://github.com/e-gnatakis/AXIOM/commit/09aee57b35063f24cc9282076df51de8452b51bb).
From the Library root, choose a new output directory.

```sh
python3 scripts/check_exp020_lean.py
python3 -m unittest discover -s tests -p test_exp020_lean.py -v
python3 scripts/run_exp020_lean.py ../exp020-evidence --axiom-commit 09aee57b35063f24cc9282076df51de8452b51bb
```

The workflow retains the source audit, revisions, both project snapshots,
adapter bytes, verification records and candidate registries for 30 days.
Compare statement and input hashes and statuses across runs. Report hashes
vary with execution metadata. Only the [experiment registry](../../experiments/exp020-lean/registry)
knows this coefficient claim. Neither candidate is published to the main
registry, and neither changes the evidence level for the whole decomposition.

## EXP-020-D · All 4,096 coordinates as one packed identity

Use the same environment and add `--packed` to the runner command. To reproduce
the input checks without Lean, run `python3 scripts/exp020_packed.py`. The
[generator](../../scripts/exp020_packed.py) creates two Lean modules in a clean
project. Their statement is a closed equality of natural numbers. The left
side uses 47 multiplications of three factors, combined with bitwise XOR.
The right side comes directly from the usual matrix product rule.

For each term let a, b and c be row-major indices from 0 to 15. Pack the three
binary vectors as sums of powers of two with exponents 256a, 16b and c,
respectively. In the product the bit for (a,b,c) has index 256a + 16b + c.
These are the three digits of a base-16 integer. Every triple has a unique
index, so different triples in one product cannot cause a carry. Across
products XOR computes addition modulo two at each position. The reference
word has 64 set bits, one for each (i,k,j) with a = 4i+k, b = 4k+j, c = 4i+j.

The generator compares 192,512 term bits with the text encoding before XOR.
It checks both existing Python verifiers and the frozen statement and
configuration hashes. A regression test swaps two terms, preserving the
final XOR while breaking correspondence to the source. Another flips one bit.

The [initial run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50598610989)
stopped before the comparator because the packed theorem was not axiom-free.
For this experiment the runner checks the dependency lists of both
`Nat.xor` and the packed theorem. Each must report exactly `propext` and
`Classical.choice`. The axiom-free requirement remains in force for EXP-020-C
and its negative control. The comparator policy is unchanged.

Lean checks the **concrete packed equality**. The indexing argument above,
the Python extraction, and the connection to matrix multiplication remain
outside the Lean theorem. The experiment makes no claim of rank optimality.
The [packed claim](packed/entities.json) has a separate experimental registry.
The workflow saves generated sources and evidence under `packed/` in its
artifact. Recreate these sources from the pinned input files after expiry.

## Archived execution and offline checks

The [20 December run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50598855042) used Library `0fa0021` and AXIOM `fcb5261`. Its [manifest](evidence/50598855042/manifest.json) records the original ZIP digest from the job log and SHA-256 for each retained file. The archive keeps exact comparator and CVR bytes, dependency outputs, source audits and commit IDs. Generated project files can be reconstructed from the pinned fixtures. Staging wrappers are omitted.

Run `python -m unittest discover -s tests -p test_exp020_archive.py -v` after installing the CI requirements. The test regenerates the sources, checks their hashes and stages all three historical records in memory. It checks consistency without executing a proof kernel. The workflow above runs fresh Lean checks with the updated producer. Digests alone cannot authenticate a producer. The runner image, transitive actions and OS packages can still change.

[The Ubuntu 24.04 attempt](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50604373820) stopped during dependency resolution. Bubblewrap could not set up its UID map. AXIOM returned `INCONCLUSIVE` and every kernel was skipped. The workflow now selects Ubuntu 26.04, the OS used by the archived run, and retains the required sandbox.

## EXP-020-E · Direct basis products

The [generator](../../scripts/exp020_basis.py) builds a separate theorem
from 47 triples of 16-bit integers. Run `python3 scripts/exp020_basis.py` for
the input audit. Add `--basis` to the runner command for the kernel checks.
Inspect the generated `basis/project/Challenge.lean` and the [pinned hashes](basis/lean-bindings.json).
Each run also invokes AXIOM's offline recheck and independently stages each
record in memory. A successful recheck can preserve a rejected control.

For each pair of input basis matrices E(i,k) and E(l,j), let a = 4i+k and
b = 4l+j. The Lean expression selects bit a of u and bit b of v by integer
division and reduction modulo two. Their product either retains the output
mask w or makes it zero. Bitwise XOR adds the 47 contributions over F₂.

The reference expression inside Lean uses the usual basis multiplication
rule. It returns zero when k and l differ, otherwise a single bit at
4j+i, the catalog position for C(i,j). Two nested tuples enumerate a and b
from 0 to 15. The theorem compares the resulting tables by kernel reduction
without a precomputed target integer. There are 256 pairs and 16 output
bits per pair. The Python orientation control deliberately uses 4i+j
instead, which must disagree on 48 pairs. E(0,0) times E(0,1) distinguishes
the two layouts immediately.

The JSON and text sources represent the same scheme. Their ordered masks
must agree before either project is generated. The challenge and solution
share the same expression generator and proof by reduction. The theorem
concerns these fixed masks and this finite enumeration. Source parsing,
the interpretation of bit vectors and the extension from basis pairs to
arbitrary matrices by bilinearity remain outside this Lean statement.
This experiment does not decide optimal rank or promote a canonical claim.

### Recheck the archived EXP-020-E result

[Run 50606046735](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50606046735)
used [Library 33ccc3f](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/33ccc3fe3cb262cd699cdfd5493cedfc7639fda0)
and [AXIOM 86db0ef](https://github.com/e-gnatakis/AXIOM/commit/86db0ef009029729c1f26d3a644a207151c3ca40).
All six checkers accepted the [table equality](evidence/50606046735/basis/project/Challenge.lean).
The [dependency output](evidence/50606046735/basis/proof-axioms.txt) reports
`propext` and `Classical.choice` for both Nat.xor and the theorem.
The grid has 64 nonzero entries. The separate Python test found 48
disagreements when it reversed the output layout.

The [manifest](evidence/50606046735/manifest.json) lists the retained
basis files and the original workflow ZIP digest. The archive includes the
exact Lean project, report, CVR and recheck output. The original workflow
checked the record immediately after export. The following offline command
additionally pins the raw report hash from the run log.

With the linked AXIOM revision installed, run from the Library root

```sh
root=experiments/exp020-lean
sample=$root/evidence/50606046735/basis
axiom-lean-recheck "$sample/record.json" "$sample/adapter.json" "$sample/project" \
  --library-claim claim-exp020-e-basis-f2 --bindings "$root/basis/lean-bindings.json" \
  --source-commit 86db0ef009029729c1f26d3a644a207151c3ca40 \
  --report-sha256 61e43607457cd2eaca9d0620fa1b74db747b0837b006e94dc2dbb4c3b5ce380a
```

Expect `consistent: true`, `recorded_status: ACCEPTED` and
`proofs_executed: false`. Use the isolated workflow to execute the kernels.
The archive test also regenerates all project files from the pinned sources
and independently stages the record, without adding it to the canonical registry.

## EXP-020-F · Arbitrary sums of matrix units

The [proof template](bilinear/Proof.lean.in) represents an input by a list
of indices from 0 to 15. Index 4i+k denotes E(i,k). A repeated entry toggles
the corresponding bit again. Every binary matrix has a representation
obtained by listing its nonzero entries. The empty list gives zero.

Each of the 47 terms evaluates two parity functions against the respective
lists, then includes its W mask when both parities are true. XOR combines
the masks. The reference multiplies every pair of listed matrix units
directly and accumulates their output bits in the catalog order 4j+i.

The proof splits off one unit at a time in each input. A finite subgoal
checks the 256 singleton products inside Lean. The generic extension
argument then applies to lists of any length. This formulation compares
two explicit functions without enumerating all 2³² pairs of binary matrices.
The source audit reuses the two EXP-020-E encodings and checks the frozen
challenge and comparator configuration. The recorded result is specific
to those masks, the list representation and the transposed output convention.
File parsing, the relationship to the original DeepMind files, minimum rank
and runtime performance are outside the statement.

Run `python3 scripts/exp020_bilinear.py` for the input audit. Add
`--bilinear` to the Lean runner to check F. The CI workflow requests
`--packed --basis --bilinear` and verifies the expected recorded status
on all executions, including the rejected C control.

### Result and evidence for EXP-020-F

[Run 50685170744](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50685170744)
on [Library 4f8f561](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/4f8f56127916c3059dab718fd740966b71a6e047)
accepted the [exact statement and proof](evidence/50685170744/bilinear/project/Challenge.lean)
with all six checkers. The C negative control was rejected. The
[dependency report](evidence/50685170744/bilinear/proof-axioms.txt) records
`propext`, `Classical.choice` and `Quot.sound` for the general result.
The extra dependency compared with E is already present in the library
lemmas for associativity, commutativity and self-cancellation of XOR.
The C, D and E dependency checks remain unchanged.

The [first attempt](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50684868251)
failed before the comparator. Two induction base cases needed an explicit
application of `Nat.zero_xor`. The repaired proof rechecks each singleton
pair with `decide +kernel`. It does not import a verdict from the earlier
experiment. Both generated modules share one proof template. The six checkers
check the same proof, so agreement cannot establish that the scientific
interpretation or the extraction of the input data is correct.

The [archive manifest](evidence/50685170744/manifest.json) identifies the original
ZIP and each preserved file. The project includes both generated modules.
For an offline check of the record, run the following from the Library root
with AXIOM 09aee57 installed.

```sh
root=experiments/exp020-lean
sample=$root/evidence/50685170744/bilinear
axiom-lean-recheck "$sample/record.json" "$sample/adapter.json" "$sample/project" \
  --library-claim claim-exp020-f-bilinear-f2 --bindings "$root/bilinear/lean-bindings.json" \
  --source-commit 09aee57b35063f24cc9282076df51de8452b51bb --expect-status ACCEPTED \
  --report-sha256 17d7e4690eae5238d82486e80ba8f3d9f3511d1c19d09b4f42c26a7567be0b83
```

This checks the externally recorded digest and the expected outcome.
The separate Lean workflow performs the proof check. To regenerate and
compare archived sources locally, use the archive tests described above.

## Offline archive audit

From the repository root, with the pinned CI Python dependencies installed:

```sh
python scripts/audit_exp020_archive.py
```

The standard output is a machine-readable audit of the **fixed** three-run
archive, including the recorded comparator verdicts, claim IDs, adapter hashes,
artifact IDs and source revisions. It checks all 39 preserved members against
three manifest byte digests pinned in the independent audit index. It
rejects missing, extra or changed files, rewritten manifests, symlinks, source
reconstruction mismatches and invalid staged CVRs. Expected inventory: five
records, four recorded ACCEPTED and one REJECTED negative control. The latter
uses a deliberately altered statement, so it is not evidence against the
original mathematical claim.

The audit is offline and read-only with respect to the repository; regenerated
projects are temporary. It does not retrieve the original ZIPs, download
run logs, execute Lean or prove the underlying scientific interpretation.
It neither promotes the archive records to the canonical registry nor edits
its contents. The existing pinned Lean workflow remains the way to execute
the proof kernels. Any new archived run needs explicit review and a new pinned
manifest digest rather than silently updating the current snapshot.

### Candidate review intake

The same audit can prepare an immutable-by-comparison review docket:

```sh
python scripts/audit_exp020_archive.py --review-bundle > exp020-review-bundle.json
python scripts/audit_exp020_archive.py --check-review-bundle exp020-review-bundle.json
```

The docket wraps the exact five parsed CVR records with their source-byte SHA-256,
manifest and adapter digests, original run IDs and recorded source commits.
The four accepted experiments remain `pending_review`; the deliberately
rejected comparison remains `negative_control_only`. The external run
provenance, canonical claim binding and independent scientific-scope review gates
are all `not_reviewed`. No record has permission to promote. Treat this
as preparation for review, not evidence that these gates passed.

The bundle digest is the SHA-256 of compact, UTF-8, key-sorted JSON before
inserting the digest field. The recheck **regenerates** the complete expected
docket from the pinned archive and compares normalized JSON, including field
types, source records and the conservative review states. Duplicate JSON keys and
self-rehashed changes to gates, status, record contents or control disposition
are rejected. This is not a signature, adjudication, execution of proofs or
approval mechanism, and the canonical registry is never written.

Future AXIOM numerical replay intake should require a separately reviewed
expected-key manifest, bind its byte digest to the specific CVR, pin the input
artifacts and independently replay under the declared comparison policy. That
is a prospective interface requirement, not an integration with an unmerged
AXIOM command or a part of this EXP-020-only implementation.

### Scoped claim candidate review

The [decision ledger](review/scoped-claim-review.json) records an independent
declaration-content audit of the four positive archived CVRs. Direct parsing
of the original Lean declarations confirmed all 47 ordered triples across D/E/F
after accounting for the output transpose, all 47 C coefficient triples,
the 4096-bit packed word, and 256 basis pairs. The 69 deterministic F list
comparisons are sampled diagnostics, **not an independent proof of the
universally quantified statement**. The four precisely scoped proposals remain
pending independent human/external review; no canonical changes are authorized.

To independently regenerate and check the ledger, with the three original ZIPs
named by run ID as in the [origin review](../../docs/verification/EXP020_ORIGIN_REVIEW_2026-12-25.md):

```sh
python scripts/review_exp020_scoped_claims.py --origin-zip-dir /path/to/original-zips --check
```

The original ZIPs are not duplicated in the repository. Their full pinned
hashes, exact declaration/report digests, theorem names, recorded proof
dependencies and remaining review obligations are referenced by the ledger.
This check does not execute Lean or access the original external factor data.

### Offline scoped reviewer decision packet

The Evidence Review page now offers a downloadable JSON packet for each of the
four positive scoped candidates (not for the rejected control). It can also be
exported without the browser:

```sh
python scripts/exp020_review_packet.py export claim-exp020-f-bilinear-f2 > review-packet.json
python scripts/exp020_review_packet.py validate review-packet.json
```

The initial template contains **no reviewer and no decision**. A reviewer may
edit only `decision`: choose a self-reported `reviewer_designation` and
`reviewer_kind` (`human` or `external_reviewer`), choose `disposition`
(`supports_exact_scope`, `requests_changes`, `rejects_exact_scope`, or
`inconclusive`), provide rationale, list the cited keys from `packet.source_refs`,
and acknowledge the limitations (`true`). Do not change the pinned `packet` or
its digest. The [closed schema](../../registry/scoped-review-packet.schema.json)
and CLI check exact immutable content against the current pinned inspector,
including statement, configuration, archive/report hashes and review obligations;
a self-rehashed altered packet is rejected. Validation checks scope binding and
format, **not reviewer identity, independence, truth, or authorization**. It does
not save a decision, clear any review obligation, or write canonical records.
Reviewers must independently inspect underlying evidence; any later canonical
admission requires a separate explicitly reviewed process.

### Receive a completed decision locally

If an actual reviewer returns a completed packet, explicitly preserve it in a
private dedicated local directory **outside every Git worktree**, for example:

```sh
python scripts/stage_exp020_review.py status --staging-dir /path/to/private/staged-reviews
python scripts/stage_exp020_review.py stage /path/to/completed-review.json --staging-dir /path/to/private/staged-reviews
python scripts/stage_exp020_review.py status --staging-dir /path/to/private/staged-reviews
```

The parent directory must already exist. `status` never creates the store;
`stage` rejects pending blank templates and invalid packets before creating it.
Each completed packet is preserved as an unsigned staged record named by the
SHA-256 of its canonical JSON (formatting-only duplicates keep the first file).
Exclusive creation prevents replacement. Distinct responses remain separate;
different submitted dispositions for the same candidate are flagged as
`conflicting_unsigned_dispositions`, not resolved by the software. The receipt
summary deliberately does not disclose reviewer names or rationale; the private
record retains the self-reported designation and exact submitted decision.

Every status read revalidates the immutable candidate scope, packet binding,
staged filename and record content. Unknown, changed, or incomplete files fail
closed; preserve the original before investigating such an error. This is a
local receipt mechanism, not a signature, identity check, independence check,
security sandbox, scientific adjudication, canonical approval or verified
reviewer count. A self-consistent forged unsigned packet is not authenticated.
All original review obligations remain unresolved, and the public evidence
snapshot and canonical registry are never edited by receipt. Protect the local
folder yourself; no review is uploaded or shared by these commands.
