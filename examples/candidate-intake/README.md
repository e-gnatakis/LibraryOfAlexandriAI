# Local scientific candidate intake and review queue

This workflow lets a researcher or agent prepare a candidate without
publishing or changing the scientific registry. The exact
[candidate schema](../../registry/candidate-intake.schema.json) requires
a distinct ID, statement, scope, limitations, origin, typed evidence,
source URLs, evidence IDs, license and provenance declarations.
Unknown fields must be explicit null where permitted; missing required
fields, unknown keys, invented verification/canonical flags, duplicate
exact IDs/statement, dangling evidence IDs, non-HTTP source URLs and
artifact path/command fields are rejected. No incoming paths, commands or
remote URLs are followed.

## Actual example

The [NOAA monthly candidate](noaa-monthly.json) is a proposed record for
an already documented equal-weight monthly contrast, distinct from the
existing registered annual contrast. A [frozen arithmetic oracle](frozen-expectations.json)
was committed before intake implementation at
[9bc341b](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/9bc341b28305871e772fa713635a0380a19e7f0e).
The fixed known-source profile reads only the existing exact pinned
NOAA CSV. Integer cents-ppm sums are 4,141,934 and 4,788,467 across
120 monthly means each, giving **53.87775 ppm**, not annual 53.878.
It does not rerun raw measurements or determine NOAA's annual aggregation
algorithm. A proposed 53.87776 yields an explicit scoped mismatch.

The [generic pending candidate](generic-pending.json) has no numerical
result; missing source license, locator, digest and provenance declarations
are represented as null and become explicit human review obligations.
No generic source is fetched or calculated. Both candidates remain
**UNREVIEWED** regardless of arithmetic agreement.
The [example queue](example-review-queue.json) is deterministic and
has SHA-256 `1e887ee8aa0107a92ed851ae76331cbec0c64914eb403c286560715cfe8bd72b`.

The existing pinned NOAA source documentation records CC0-1.0 terms and
the provider citation request. Intake does not perform new legal/source
review, authenticate a publisher, assign any project license or approve
reuse. A declarant's license statement alone is not independent
verification. The generic profile remains unreviewed without exception.

## Human review and agent workflow

From repository root after installing the existing CI dependencies:

```sh
python scripts/candidate_intake.py review examples/candidate-intake/noaa-monthly.json examples/candidate-intake/generic-pending.json
python scripts/candidate_intake.py inspect examples/candidate-intake/noaa-monthly.json
python scripts/candidate_intake.py submit examples/candidate-intake/noaa-monthly.json --output-dir /tmp/new-local-review-queue
```

The submit action requires a new caller-chosen directory outside the
repository, with an existing parent. It writes one deterministic queue
only after validating the whole submission; existing output is never
overwritten. The printed SHA-256 can be recorded independently. Recheck
with the same original candidate input bytes, queue path and an
independently obtained queue digest:

```sh
python scripts/candidate_intake.py verify examples/candidate-intake/noaa-monthly.json --queue /tmp/new-local-review-queue/queue.json --queue-sha256 YOUR_INDEPENDENT_SHA256
```

This independently recomputes the whole queue, so repinning an altered
review status alone is not accepted. The fixed profile checks exact local
registry bytes and source pins. Exact normalized claim-text duplicates and global candidate/evidence ID
collisions with registered entities, discoveries, evidence or earlier
queue entries are rejected. IDs must match their exact safe syntax in full,
including no trailing newline. The literal `local-scoped-arithmetic` is
reserved for the review workflow policy reference, never a candidate or
evidence ID. Candidate text is single-line: Unicode
control, formatting (including bidi), surrogate and line/paragraph
separator characters are rejected before display. Submitted title and
actual review status are displayed separately. Semantic duplicate assessment
requires human review. Reviewers must check scope, source, citation,
license/access rights, reproducibility, and related claims separately;
no automatic admission, publication, canonical record or scientific
truth verdict exists in this workflow.
