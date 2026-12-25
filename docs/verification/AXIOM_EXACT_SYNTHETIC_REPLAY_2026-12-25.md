# Portable AXIOM synthetic negative replay — 2026-12-25

A separate synthetic control was supplied from the merged AXIOM source revision
[`27ed47d1c1fd9e761eb13450ca117a4c4200961d`](https://github.com/e-gnatakis/AXIOM/tree/27ed47d1c1fd9e761eb13450ca117a4c4200961d/examples/exact-pairs).
This control is not one of the EXP-020 Lean experiments. Its claim reference is
`axiom_claim:exact-fixture`, and the declared statement is deliberately false:
only one of two keyed observations agrees. The negative record is expected.

Independent Library-side replay, without importing the AXIOM implementation:

- The independently communicated fixture index SHA-256
  `4571f054ca35da3c484553bd28aedf66592cde59457f295c7f10bf7208116597`
  and all eight archived file digests matched.
- All four original files (reference, candidate, expected-key manifest and statement) matched
  the corresponding example files read from the exact AXIOM Git revision.
- Strict JSON decoding and independent keyset comparison found two expected
  observations, one match and one mismatch at `sample:b`. Raw deterministic
  report bytes agreed exactly; report SHA-256
  `bf2e314cc517bf3dd3a4ce92b8bd3538d79bd646c55a1a20e49634bbf620936c`.
- CVR raw SHA-256
  `46ca9bc8554c0b678846e121b050f32b65cc6b3a4b151aab9d77c4ba1fbb4329`,
  statement/subject and expected-key manifest digests, recorded status
  `REJECTED`, and self-derived CVR identity all agreed. The portable Library
  schema accepted the record.

The fixture is preserved only under
[tests/fixtures/axiom-exact-synthetic](../../tests/fixtures/axiom-exact-synthetic).
The regression can be run with:

```sh
python -m unittest discover -s tests -p test_axiom_exact_intake.py -v
```

The exercise exposed a canonical-intake defect: the old canonical validator
accepted a portable `axiom_claim` or `uri` reference even if no corresponding
Library claim existed. The regression inserts neither into disk; it checks
that the standard validator now rejects these reference kinds when validating
the canonical registry. Generic portable schema validation still accepts them.
A real canonical record must use a resolved `library_entity` claim, plus
the applicable method-specific review. Reference validation alone is not
meaningful scientific adjudication.

No proof execution, upstream-data independence, historical producer
authentication or scientific truth was established. No verification record
was inserted into the canonical registry.
