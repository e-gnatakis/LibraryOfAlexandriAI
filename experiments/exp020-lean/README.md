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
[fe1f106](https://github.com/e-gnatakis/AXIOM/commit/fe1f10670370b60e85228f2016f5785dc4894d33).
From the Library root, choose a new output directory.

```sh
python3 scripts/check_exp020_lean.py
python3 -m unittest discover -s tests -p test_exp020_lean.py -v
python3 scripts/run_exp020_lean.py ../exp020-evidence --axiom-commit fe1f10670370b60e85228f2016f5785dc4894d33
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
