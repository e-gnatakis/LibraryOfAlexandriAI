# NOAA derived arithmetic → AXIOM finite CVR → Library portable intake

The [NOAA case](../../data/noaa-co2/README.md) independently calculated a
difference of **53.878 ppm** from 20 published annual data values (1980–1989
and 2010–2019). This example preserves an actual narrow formal arithmetic
check of that derived result with a negative control and independently
replayed portable verification records. It is not a new climate result or
raw measurement validation.

## Frozen design

[design.json](design.json) (SHA-256
`f6ef3bd063666336c66dd1a24edc7096454617f69daad8adca9d2f9d5332b908`)
was locally committed before running the producer. It derives integer means
in millippm by independently summing the twenty two-decimal annual values
as integer hundredths; ten years in each decade makes that sum equal the
mean expressed in thousandths. Each selected key must be present and
unique, and the original source bytes are pinned.

| Case | Fixed finite domains | Conclusion | Actual outcome |
|---|---|---|---|
| Accepted | early = 345161, later = 399039 | later − early = 53878 | ACCEPTED, 1/1 applicable |
| Synthetic negative | same singleton inputs | later − early = 53879 | REJECTED, 0/1 satisfying; explicit witness equal to the fixed inputs |

One finite assignment is intentionally the entire scope. This checks only
the exact arithmetic translation given the published rounded inputs, not
general mathematics, missing uncertainties, original sampling, NOAA's
aggregation method, future revisions, or climate causality. The negative
control changes only the equality RHS and is not contradictory evidence
against the original NOAA claim.

## Actual archived evidence

The clean pinned AXIOM checkout was at
[776a94f6e119a48ecef44ca7b8fa853251359c0f](https://github.com/e-gnatakis/AXIOM/commit/776a94f6e119a48ecef44ca7b8fa853251359c0f),
tree `579296f07b03eed68a2ed078f92deef7e32d2b61`. Its finite producer and
rechecker actually ran locally using Python and the existing JSON Schema
validation dependency, no solver or external evaluator. The source pin,
three AXIOM schema pins, and distinct Library CVR schema pin are in the
[manifest](archive/manifest.json), raw SHA-256
`53b0a543c56719575a3f7ee018e7a7c11e52181da1c20db69ec83d83efab2033`.
The two CVR schemas are version 0.1 and differ only in title/description.
AXIOM producer schema validates its export; Library independently validates
both portable records against its trusted schema.

The [archive](archive/) preserves the actual assertion, report and CVR
bytes with exact pins. The [saved replay](replay.json) is byte-identical
to a fresh replay of those archived records (SHA-256
`0e7646bc6d5c6e8d34ae8ffab25cd4865c5f5863f2a4bf2afbbdc599f6c64cbe`).
Both records use AXIOM-local formal claim IDs, **not** registered Library
scientific claim IDs. Both fail the separate canonical reference and
backend/method gates; canonical count remains zero.

## Reproduce the actual transfer

From the Library root, install the pinned Library validation requirements
in a virtual environment. Prepare a clean, exact checkout of the linked
AXIOM commit. This script checks the exact tree and schema pins before
executing the producer via Python. It does not execute content selected by
the record or follow URLs in the archive.

```sh
python scripts/finite_noaa_transfer.py design | cmp - experiments/finite-noaa/design.json
python scripts/finite_noaa_transfer.py verify \
  --axiom-source /path/to/clean/AXIOM-776a94f6 \
  --archive experiments/finite-noaa/archive \
  --manifest-sha256 53b0a543c56719575a3f7ee018e7a7c11e52181da1c20db69ec83d83efab2033 \
  | cmp - experiments/finite-noaa/replay.json
python examples/integrated_demo/test_finite_noaa_transfer.py \
  --axiom-source /path/to/clean/AXIOM-776a94f6
```

The acceptance script also alters a report field and a record field in two
separate temporary copies, then recomputes the containing report, record
identity and manifest digests. Both are rejected by actual AXIOM replay
with nonzero exit and no success output, despite the replacement pins.

To run a new producer execution, choose a new directory outside both
repositories and use `generate` rather than `verify`. Actual record timestamps
and record IDs vary. Do not equate digests calculated from received files with
independent trust; the archive's published manifest pin is the separately
reviewed input for replay. No source or producer identity authentication,
scientific proof, independent analyst approval or canonical admission is
claimed.
