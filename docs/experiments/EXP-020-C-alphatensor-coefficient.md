# EXP-020-C — AlphaTensor F₂ coefficient slice

**Status:** implementation and CI verification pending.  
**Parent experiment:** EXP-020 AnTT formal-verification pilot.  
**Pinned AnTT revision:** `3237c1496bb7566637d2bacf51c67d8c984d4e56`.

## Target

The pilot isolates one coefficient in the 4×4 matrix-multiplication tensor decomposition catalogued as a rank-47 scheme over F₂:

- input basis element: A[0,3] (row-major coordinate 3);
- input basis element: B[3,0] (row-major coordinate 12);
- output coefficient: C[1,2] (row-major target coordinate 6).

The catalog stores the W output coordinate transposed, so the corresponding source W coordinate is 9. The pinned fixture SHA-256 is `857b61f1e0b0d18b4d2e3401e7f4aebc5be95b8f`.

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
