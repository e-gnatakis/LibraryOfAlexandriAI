# A lower bound of 39 for 4×4 matrix multiplication over F₂

**Record:** `alphatensor-f2-rank-lower-bound-39`  
**Status:** candidate — preprint and reproducibility code identified; Library execution pending  
**Authors:** Peiwei Wu and Qian Peng  
**Version:** 1.1.0, 2026-12-05  
**Primary manuscript:** https://hexagonmath.org/pdf/2612.00461v1  
**Reproducibility repository:** https://github.com/zxcipo753/binary-matmul-lower-bounds  
**Zenodo version archive:** https://doi.org/10.5281/zenodo.24836644

## Main result

Theorem 1.1 states that over the two-element field F₂,

- R_F₂(⟨3,4,4⟩) ≥ 32;
- R_F₂(⟨4,4,4⟩) ≥ 39.

The authors also state that these lower bounds apply to exact bilinear algorithms with integer coefficients and rational coefficients whose denominators are odd, by reduction modulo 2.

Combined with the AlphaTensor rank-47 construction, the currently recorded interval for 4×4 matrix multiplication over F₂ is:

**39 ≤ R_F₂(⟨4,4,4⟩) ≤ 47.**

This does not prove that rank 47 is optimal. The authors explicitly state that deciding whether a 39-term binary decomposition exists remains open.

## Proof strategy at a high level

The paper combines information that a scalar substitution bound alone discards:

1. Double-counting pairs of input matrices in different tensor slots whose active supports are disjoint.
2. Lower counts derived from rank-three tests and Sylvester's rank inequality.
3. Upper counts derived from rank-one tests, substitution pivots, and quotient-rank bounds.
4. A table of 710 subspace orbits in M₃,₃(F₂), with provenance tied to earlier quotient-bound work.
5. For the square 4×4×4 case, a further restriction over the 15 nonzero lines of F₂⁴.
6. Label-sensitive graph and character-polynomial obstructions to rule out candidate length-39 counting witnesses.

The paper reports the contradictions 1136 > 900 for the rectangular case and 33696 > 6750 for the square case. It also explains why simpler unlabelled rank-and-weight relaxations alone do not reach the claimed bounds.

## Computational reproducibility

The authors identify the companion repository as containing exact finite verifiers and hash-pinned inputs:

- `verify_rectangular_bootstrap.py` checks the 710 quotient classes, pinned input-table hashes, the main counting inequalities, and length-39 witness obstructions.
- `verify_capped_333.cpp` checks an exhaustive meet-in-the-middle computation for a separate 3×3×3 lower-bound benchmark.
- `verify_rank36.py` and `verify_rank37.py` check intermediate lower bounds.

The paper says the calculations use exact integer or rational arithmetic. It also reports an independent second derivation/check of several finite calculations. The Library has identified the scripts and documented commands but has **not yet executed them**.

## AI contribution disclosure

The authors disclose that OpenAI Codex assisted with linear-programming exploration, proof derivation, implementation of Python/C++ verifiers, and a second derivation; Google Gemini assisted with provenance checks, rerunning finite verifiers, and manuscript preparation. This is the authors' attribution and has not been independently audited by the Library.

## Limitations and interpretation

- This is a preprint record; peer-reviewed publication status is not established.
- The result is a lower bound, not an exact rank determination.
- The interval [39,47] leaves eight possible values.
- The companion scripts' results are reported by the authors; this Library has not reproduced them yet.
- The new lower bound is over F₂. It must not be transferred to real or complex matrix multiplication without a separate argument.
- The AlphaTensor rank-47 factorization is an upper bound; the 39 lower bound does not imply a rank-39 algorithm exists.

## Next Library action

Pin the companion repository revision and run its exact Python and C++ verification scripts in a reproducible CI job. Preserve logs, hashes, environment versions, and any discrepancies. Only then update the Library's reproduction status.
