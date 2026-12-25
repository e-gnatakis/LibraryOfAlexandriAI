# AXIOM verification records

This registry stores portable `AXIOM-VERIFICATION-RECORD/0.1` documents produced by AXIOM or compatible verifiers.

- Contract schema: [verification-record.schema.json](../../registry/verification-record.schema.json)
- Canonical producer contract: [AXIOM Common Verification Record 0.1](https://github.com/e-gnatakis/AXIOM/blob/main/docs/COMMON_VERIFICATION_RECORD_0.1.md)

The registry is deliberately empty until a complete record is produced and reviewed. Do not create placeholder outcomes or infer verification from a repository's existence.

Library ingestion preserves backend statuses exactly. `ACCEPTED` is not automatically a claim-level proof or scientific truth. Claim references must use `library_entity` and resolve to an existing Library claim entity before a record is accepted into this registry. The portable schema still accepts AXIOM-local and URI references for noncanonical interchange; the canonical validator rejects them.

Canonical admission is stricter than portable record validation. The only
implemented method-specific admission path is the reviewed **Lean Lake
comparator / formal proof** binding check, including the Lean report-digest
record identity. The canonical validator denies exact-pairs and every other
backend/method without a reviewed admission policy. Renaming a backend or
record identifier cannot create a reviewed binding. A future numerical
admission policy must independently bind the exact claim statement, comparison
design/expected keys, raw input and report digests, and explicit reviewer
evidence. Even the current Lean binding check is not independent proof
execution or authentication of a reviewer; provenance and scientific-scope
review remain separate.


## Stage a Lean comparator record

From the repository root, use a trusted registry and an immutable local copy
of the project as it was verified. Keep the report, record and output outside
the project. The command prints a candidate registry to stdout and never
updates the catalogue. Choose a new output file.

```sh
python scripts/import_lean_record.py record.json adapter-result.json path/to/project > candidate.json
```

Before import, reviewers must add a binding in [lean-bindings.json](../../registry/lean-bindings.json)
keyed by an existing claim ID. Record the SHA-256 of the entire reviewed UTF-8
challenge module as `statement_digest` and an array of allowed comparator
configuration SHA-256 values as `config_sha256`. Review the selected theorem
names, axiom policy, transitive imports and their correspondence to the claim.
Derive these hashes independently of the submission. No production claim
has been bound yet. The [test registry](../../tests/fixtures/lean) is only for
AXIOM's toy theorem and can be selected with `--registry tests/fixtures/lean`.

Staging checks the full adapter JSON bytes, local source and configuration
manifest, active comparator settings, execution metadata, status and claim
binding. It preserves the CVR fields, including negative results. Keep the
original bytes with the review evidence. The registry validator alone cannot
recheck local evidence files. Digests do not authenticate the producer or
prove the execution happened. Review the origin and reproduce the run before
considering any change to scientific evidence.

## EXP-020 original artifact and candidate preflight

The [25 December origin review](EXP020_ORIGIN_REVIEW_2026-12-25.md) corroborates
the three archived runs with the GitHub artifact metadata, workflow job logs,
original ZIP bytes and the 39 preserved members. Before considering a canonical
change, run the preflight documented there. A matching archived origin is not
a substitute for independent scientific-scope review or a canonical claim
binding; each obligation is tracked separately. The negative control is not
positive evidence for the original claim.

## Synthetic exact-pairs interoperability

The [independent synthetic negative replay](AXIOM_EXACT_SYNTHETIC_REPLAY_2026-12-25.md)
preserves an AXIOM-local comparison control as a test-only fixture. The
portable schema accepts it, whereas the canonical validator correctly rejects
its unbound reference. This path does not provide canonical intake approval
for numerical or scientific CVRs.
