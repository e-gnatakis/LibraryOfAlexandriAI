# EXP-020-C Lean replication through AXIOM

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
[fcb5261](https://github.com/e-gnatakis/AXIOM/commit/fcb526116e8b376802c730f908d3af543b228772).
From the Library root, choose a new output directory.

```sh
python3 scripts/check_exp020_lean.py
python3 -m unittest discover -s tests -p test_exp020_lean.py -v
python3 scripts/run_exp020_lean.py ../exp020-evidence --axiom-commit fcb526116e8b376802c730f908d3af543b228772
```

The workflow retains the source audit, revisions, both project snapshots,
adapter bytes, verification records and candidate registries for 30 days.
Compare statement and input hashes and statuses across runs. Report hashes
vary with execution metadata. Only the [experiment registry](../../experiments/exp020-lean/registry)
knows this coefficient claim. Neither candidate is published to the main
registry, and neither changes the evidence level for the whole decomposition.
