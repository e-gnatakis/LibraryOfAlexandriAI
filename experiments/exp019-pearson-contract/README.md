# Experimental exact Pearson contract for represented binary64 traces

**Scope:** finite synthetic numerical kernel only, not a raw GW150914/EXP-019 rerun, not a historical scalar replacement, not a causal explanation, not a new verification record. Existing EXP-019 baseline and failed/follow-up comparisons and original fsum code are unchanged.

The prior fixed-order fsum diagnostic improved repeatability in two recorded historical environments, but its intermediate squares and product can underflow or overflow even when all input values are finite and nonconstant. These concrete synthetic examples were executed before the new implementation was written (each vector compared with itself):

| Represented input vector | Original fsum diagnostic | Exact candidate |
|---|---|---|
| `[0.0, 5e-101, 1e-100]` | `ZeroDivisionError` | `1.0` |
| `[0.0, 5e79, 1e80]` | `0.0` | `1.0` |
| `[0.0, 5e307, 1e308]` | `NaN` | `1.0` |

The literal strings are readability aids; [frozen exact inputs](frozen-cases.json) preserve the actual represented binary64 bits, with the old observations and expected candidate outputs. The preimplementation checkpoint was commit `1b9dadbab0a1919e1344cadec7331b9b97542323`; freeze SHA-256 `840fffbef10f02a60a661eacdf92609c6f0dbbc4a95bb64b236ce44e77ff4697`. These extreme inputs are synthetic, **not observed values from O1**, and these failures do not explain the earlier historical NumPy correlation discrepancy.

## Contract and method

`exact_pearson_binary64(first, second)` accepts exact Python list or tuple of 3–1024 built-in finite binary64 floats per axis. No coercion of arbitrary numbers. Signed zero input is numerically zero; exact zero variance returns `None`. Compute the exact mathematical Pearson correlation of the represented inputs and round to binary64 nearest, ties-even. Exact zero covariance returns positive zero; a nonzero negative value rounded to zero retains the negative sign.

For each axis independently, convert the represented binary64 values into exact integer ratios. Their denominators are powers of two, so the largest denominator is an exact common positive scale. The positive scales cancel in correlation. On the scaled integer axes define

```
C  = n sum(x_i y_i) - sum(x_i) sum(y_i)
Vx = n sum(x_i²) - sum(x_i)²
Vy = n sum(y_i²) - sum(y_i)²
r  = C / sqrt(Vx Vy)
```

All intermediate sums/products are exact integers. For nonconstant axes, Cauchy–Schwarz bounds the exact magnitude by one. To round without computing a floating square root, compare its square to the square of a nonnegative representable binary64 ratio by integer cross-multiplication. Positive binary64 bit patterns from zero through one are monotonically increasing, including subnormals. Binary search finds the greatest representable value no larger than the magnitude. Compare against the exact midpoint of that value and its successor by the same integer square relation; at equality choose the even low-bit representation. Apply the exact covariance sign at the end. This describes the kernel's rounding construction; it does not assert anything about a preceding Q-map or band-trace implementation.

The independent oracle instead centers exact Python Fractions about exact rational means, computes exact squared correlation and covariance sign, and directly certifies the returned value against its adjacent binary64 rounding midpoints using `nextafter`. It never uses the candidate's integer raw sums or binary search. The 15 frozen vectors, six frozen adjacent midpoint boundaries (below/tie/above, both signs = 36 comparisons), eight invalid input controls, and observed legacy failures are preserved in [actual result](result.json), SHA-256 `18da0e2108130fa453b2ecbd98ce7d30f762cffcba5fd44ce0b860581acd018c`. Tests also evaluate all ordered pairs of 27 three-value vectors (729 pairs), a mixed-scale 1,024-pair case, ordering invariance for reversed input, midpoint/sign forgery and a repinned false frozen result. They are bounded exact checks, not all possible input enumeration or independent external certification.

## Replay

From repository root, no dependencies beyond Python standard library:

```sh
python -B scripts/audit_exp019_exact_pearson.py | cmp - experiments/exp019-pearson-contract/result.json
python -B -m unittest discover -s tests -p test_exp019_exact_pearson.py -v
python -B -m unittest discover -s tests -p test_exp019_deterministic_correlation.py -v
```

The previous fsum source and follow-up archive report are independently pinned and must remain unchanged for this audit.

## What remains open

The retained [historical EXP-019 replay](../exp019-replay/README.md) contains recorded scalar values and map digests, **not the original arrays or band traces**. This implementation cannot adjudicate the exact historical CPU/BLAS discrepancy or reproduce those input traces. It is not wired into the old physical statistic. The separate Q-map/trace extraction/identity and whole-pipeline contract would require pinned actual raw or band-trace arrays and a predeclared comparison/reproduction plan. External scientific review and canonical admission remain open. No tolerances have been retroactively applied and no original result was replaced.

## Existing-profile formal evidence for two normal cases

The [normal Pearson AXIOM association](../exp019-pearson-axiom/README.md) independently decodes the two observed signed normal synthetic results, checks the exact squared correlation and strict midpoint inequalities via existing native finite-rational/interval proofs, and explicitly refutes one deliberately wrong adjacent bit. This is separate selected-case evidence only, not a proof of the complete rounding kernel or historical EXP019 cause.
