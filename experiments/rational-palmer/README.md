# Palmer sample mean contrasts: exact rational AXIOM transfer

The original [Palmer Penguins sample analysis](../../data/palmer-penguins/README.md)
uses author-distributed CC0 raw observations, pinned at the exact source
revision and SHA-256 there. This experiment takes the next separate step:
verify the exact arithmetic of the observed complete-case male-minus-female
mean contrasts using the actual AXIOM rational checker, not rounded decimals.

The transfer re-reads the raw dataset (344 rows; 333 complete, 11 excluded),
checks unique sample identities and valid mass/sex values, accumulates
integer group sums and counts independently of the saved analysis result,
and encodes the difference as male_sum / male_n − female_sum / female_n.
Each assertion has exactly one applicable finite assignment with the two
observed integer sums, and uses exact rational coefficients.

| Observed sample | Male sum g / n | Female sum g / n | Exact difference g | AXIOM status |
|---|---:|---:|---:|---|
| Adelie | 295175 / 73 | 245925 / 73 | 49250/73 | ACCEPTED |
| Chinstrap | 133925 / 34 | 119925 / 34 | 7000/17 | ACCEPTED |
| Gentoo | 334575 / 61 | 271425 / 58 | 2848425/3538 | ACCEPTED |
| Synthetic Gentoo negative | same | same | falsely asserted 2848426/3538 | REJECTED |

The synthetic control changes only the proposed RHS by 1/3538 g; it is not
a scientific claim. Its actual exact counterexample has the same observed
group sums and conclusion LHS 2848425/3538. All three accepted cases have
one satisfying assignment out of one; the control has zero satisfying and
one violating. This is a finite arithmetic check, not a significance test,
general theorem, verification of original field measurements, population
inference, causal inference or canonical scientific verification. Median
contrasts are not included in this AXIOM experiment.

## Pinned design and actual archive

- Raw CSV SHA-256: `144f623143c9360fd77322a4f86acb06dc198814dbd2669724c63e6457b907bd`.
- Pre-execution [design.json](design.json) SHA-256: `3c1af881eb45574f35cd7f1bd1d6cc3d65a249631989660b73e87cafd979ef8d`, durably committed before executing AXIOM.
- Actual producer: clean [AXIOM #31 merge](https://github.com/e-gnatakis/AXIOM/commit/3c27b6540ccd9dc2669369e99b1dd53ff4d78f56), Git tree `be4080507c511dc98237217667a0194743282c26`. Schema digests are recorded in the manifest and checked against this checkout.
- [Archive manifest](archive/manifest.json) SHA-256: `39068b7c1102c417e7974b079d4a0eea615d7ed3b923f53cdb9e447ff4fb2f9e`.
- [Replay result](replay.json) SHA-256: `57c6596fbf57cade5e4473a8fd5018862286966479d28f202b406f9ea8bac99c`.

The archive contains four actual AXIOM assertion/report/CVR triplets, not
fabricated samples. All records validated against both AXIOM's producer
schema (during actual replay) and the portable Library CVR schema.
The claim IDs are AXIOM-local; each fails the canonical Library claim
binding and backend-admission checks. The canonical registry remains empty.
A digest or a recorded source commit is not producer identity authentication.

## Reproduce locally

With the Library CI requirements installed and an exact clean AXIOM checkout:

```sh
git clone https://github.com/e-gnatakis/AXIOM.git /tmp/axiom-palmer
git -C /tmp/axiom-palmer checkout --detach 3c27b6540ccd9dc2669369e99b1dd53ff4d78f56
python scripts/rational_palmer_transfer.py verify \
  --axiom-source /tmp/axiom-palmer \
  --archive experiments/rational-palmer/archive \
  --manifest-sha256 39068b7c1102c417e7974b079d4a0eea615d7ed3b923f53cdb9e447ff4fb2f9e
python examples/integrated_demo/test_rational_palmer_transfer.py --axiom-source /tmp/axiom-palmer
```

The test compares actual replay bytes to the preserved result and rejects
repinned report, record and assertion changes. The producer's `generate`
subcommand accepts a new output directory outside both repositories;
its newly created historical timestamped CVRs need independent new review
and are not replacements for the pinned archive.

No public API or graph schema changes are made here. The existing NOAA
auxiliary API profile stays unchanged; these Palmer records are not yet
exposed by that fixed transport profile.
