# Local reviewer decision lifecycle

A reviewer can record a decision about a candidate from the
[local intake queue](../candidate-intake/README.md), without altering
the scientific graph or canonical registry. Every declaration explicitly
binds the independently reconstructed queue, candidate input digest,
declared reviewer, disposition, reason, and all exact open obligations
with notes and references to that candidate's own evidence IDs.
The reviewer identity is **unauthenticated**. A declaration is not
proof that a real reviewer acted, reviewed a source, or approved it.

Dispositions are CHANGES_REQUESTED, DEFERRED, or
READY_FOR_INDEPENDENT_REVIEW. The latter is a procedural handoff
only when the known fixed calculation matches and all source
declarations are present. It does not close any obligations: scientific,
provenance, license and duplicate review are still outstanding.
A generic candidate or arithmetic mismatch cannot be ready in this
bounded profile. No VERIFIED/APPROVED status or obligation closure
exists. Candidate review status remains UNREVIEWED throughout.

## Synthetic reviewed workflow example

The explicitly synthetic [NOAA handoff](noaa-handoff.json) and
[generic deferral](generic-defer.json) declarations test procedural
routing, not real reviewer approval. Their expected dispositions
and open obligations were frozen before implementation at
[409ec46](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/409ec4647e4e63e6363261e3e1ce9da1ef6a457a).

The [example history](example-history.json) contains two synthetic
decisions over the actual prior candidate queue, SHA-256
`4dda65db1a5344a33692b8ada97c11e816f8ea1ff9b0f94584e1d8d59bc30e0a`.
The NOAA calculation matches 53.87775 ppm, while no generic arithmetic
was performed. All four NOAA obligations and nine generic obligations
remain open. No real user or reviewer decision is implied.

## Operate locally

Supply the original candidate files, independently known queue digest,
and each explicit reviewer declaration. From repository root:

```sh
python scripts/candidate_review.py review \
  --candidate examples/candidate-intake/noaa-monthly.json \
  --candidate examples/candidate-intake/generic-pending.json \
  --queue examples/candidate-intake/example-review-queue.json \
  --queue-sha256 1e887ee8aa0107a92ed851ae76331cbec0c64914eb403c286560715cfe8bd72b \
  --declaration examples/candidate-review/noaa-handoff.json \
  --declaration examples/candidate-review/generic-defer.json
```

For machine-readable history use `inspect` with the same arguments.
Use `submit --output-dir /tmp/new-local-history` (new directory
outside repository) to save the digest-bound history. Existing outputs
are never overwritten. `verify --history FILE --history-sha256 PIN`
independently reconstructs the queue and history from the same raw
candidate and declaration files, not paths inside a received history.

To append a successor, use the same original declarations in order
followed by the newly supplied declaration, binding its
`previous_decision_sha256` to the latest decision for that candidate.
Submit to a **new** directory, adding `--prior-history OLD_FILE
--prior-sha256 INDEPENDENT_PIN`. The prior history must equal the
independently reconstructed prefix exactly. Cross-candidate predecessors,
cross-queue/candidate digests, unsupported references, omitted
obligations, unsafe text, altered or repinned history and overwrite
attempts fail closed.

A reviewer may provide notes with references only to exact evidence
IDs in that candidate, or `local-scoped-arithmetic` if that actual
calculation was performed. This literal is reserved and prohibited as
a candidate/evidence ID during intake; review also excludes it from the
ordinary evidence reference namespace. No links or commands from declarations are
executed, no external sources are fetched, and no scientific/identity
authentication, public publication, canonical admission or automatic
obligation closure occurs.
