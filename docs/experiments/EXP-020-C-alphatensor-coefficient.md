# EXP-020-C — AlphaTensor F₂ coefficient slice

**Status:** PASS — fixture audit and one-coefficient AnTT proof completed; ordinary checker and slow-kernel rechecks passed in two fresh caches.  
**Parent experiment:** EXP-020 AnTT formal-verification pilot.  
**Pinned AnTT revision:** `3237c1496bb7566637d2bacf51c67d8c984d4e56`.

## Target

The pilot isolates one coefficient in the 4×4 matrix-multiplication tensor decomposition catalogued as a rank-47 scheme over F₂:

- input basis element: A[0,3] (row-major coordinate 3);
- input basis element: B[3,0] (row-major coordinate 12);
- output coefficient: C[1,2] (row-major target coordinate 6).

The catalog stores the W output coordinate transposed, so the corresponding source W coordinate is 9. The pinned fixture SHA-256 is `65724d9a6faa74454621c9cab76a8e34685e8ce29c7f0000250b93bb79b70acd`.

The independent standard-library audit is expected to find exactly six contributing rank terms (zero-based indices 21, 22, 26, 27, 29, 30). Their six unit contributions sum to zero in F₂.

## Two deliberately separate checks

1. **Source-to-coefficient extraction:** `scripts/verify_exp020_alphatensor_coefficient.py` checks the fixture digest, dimensions, binary entries, coordinate mapping, exact active-term set, and XOR parity.
2. **Formal arithmetic:** AnTT checks the six-unit F₂ expression and its equality to zero. The ordinary checker and slow kernel use fresh, separate caches.

The first check is a deterministic data/mapping audit. The second proves the finite algebraic expression presented to AnTT. The proof does not itself establish that the source fixture was transcribed correctly; that bridge is covered by the separate audit.

## Explicit non-claims

A successful pilot will establish only this one coefficient identity for the pinned fixture and the encoded expression. It will not constitute a formal proof of all 4,096 tensor coefficients, the complete rank-47 decomposition, rank optimality, or any result over fields other than F₂. It also does not formalize the source paper's broader scientific interpretation.

## Acceptance criteria

- fixture audit passes with the exact six expected contributing terms;
- AnTT source is accepted with no rejected declarations or holes;
- the coefficient-zero theorem passes the ordinary checker;
- the slow kernel independently rechecks it in two newly created caches;
- logs and toolchain details are retained as a workflow artifact.


## Execution record

- Workflow run [#50379281828](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50379281828) stopped at the independent fixture audit, before cloning/building AnTT or checking the theorem.
- Cause: the expected 40-character value was the Git blob SHA-1, but the script computes SHA-256. The workflow reported the actual file SHA-256 as `65724d9a6faa74454621c9cab76a8e34685e8ce29c7f0000250b93bb79b70acd`.
- This is a fixture-pinning metadata bug, not a failed coefficient calculation or failed AnTT proof. No mathematical conclusion was drawn from this run.
- The corrected run [#50431085632](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50431085632) passed: the fixture audit found exactly six active terms with XOR parity 0; AnTT accepted 14 declarations with zero rejected declarations and zero holes; the coefficient-zero theorem passed and the slow kernel rechecked it twice using two fresh caches.
- General registry validation [#50431090153](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50431090153) also passed.
- The result remains strictly one coefficient for the pinned fixture over F₂; it is not a full 4,096-coefficient or rank-47 decomposition proof.

## Lean replication through AXIOM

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

The challenge uses `decide`, the solution uses `rfl`, and the comparator allows
no axioms. The negative control flips the W bit at term 21 and changes the
target to one. That proof should compile on its own and be rejected against
the original challenge. A timeout or inconclusive result fails the run.

### Reproduce

Run the [isolated workflow](../../.github/workflows/exp020-lean.yml), or use
Linux as a non-root user with bubblewrap, Lean 4.37.0, the dependencies in
`requirements-ci.txt`, and AXIOM installed from an unmodified checkout of
[67cfa3a](https://github.com/e-gnatakis/AXIOM/commit/67cfa3a8c354d108fd4f68262aef9aa52f6ebc6c).
From the Library root, choose a new output directory.

```sh
python3 scripts/check_exp020_lean.py
python3 -m unittest discover -s tests -p test_exp020_lean.py -v
python3 scripts/run_exp020_lean.py ../exp020-evidence --axiom-commit 67cfa3a8c354d108fd4f68262aef9aa52f6ebc6c
```

The workflow retains the source audit, revisions, both project snapshots,
adapter bytes, verification records and candidate registries for 30 days.
Compare statement and input hashes and statuses across runs. Report hashes
vary with execution metadata. Only the [experiment registry](../../experiments/exp020-lean/registry)
knows this coefficient claim. Neither candidate is published to the main
registry, and neither changes the evidence level for the whole decomposition.
