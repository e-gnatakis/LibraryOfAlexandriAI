"""Experimental, bounded exact Pearson kernel for represented binary64 traces.

No NumPy, BLAS, floating reductions or floating square roots. The original
EXP-019 fsum and historical correlation code are intentionally unchanged.
"""
from math import isfinite
from struct import pack, unpack

MAX_PAIRS = 1024
ONE_BITS = 0x3FF0000000000000
SIGN_BIT = 1 << 63


def binary64_from_bits(bits):
    return unpack(">d", bits.to_bytes(8, "big"))[0]


def binary64_bits(value):
    return int.from_bytes(pack(">d", value), "big")


def _scaled_integers(values):
    ratios = [v.as_integer_ratio() for v in values]
    common = max(d for _, d in ratios)
    # Binary64 exact denominators are powers of two. Multiplying each axis by
    # its own common denominator cancels from Pearson r, with a positive scale.
    return [n * (common // d) for n, d in ratios]


def _ratio_compare_square(c2, d, num, den):
    """Compare |C|/sqrt(D) with nonnegative exact num/den by squaring."""
    left, right = c2 * den * den, num * num * d
    return (left > right) - (left < right)


def _round_pearson(c, d):
    """Round C/sqrt(D), with positive D and C²<=D, nearest binary64 ties-even."""
    if d <= 0 or c*c > d:
        raise ValueError("invalid exact Pearson ratio")
    if c == 0:
        return 0.0
    c2 = c*c
    lo, hi = 0, ONE_BITS
    # Nonnegative finite bit patterns have strictly increasing numeric value
    # here, including all subnormals. Find greatest representable <= |r|.
    while lo < hi:
        mid = (lo + hi + 1) // 2
        n, q = binary64_from_bits(mid).as_integer_ratio()
        if _ratio_compare_square(c2, d, n, q) >= 0:
            lo = mid
        else:
            hi = mid - 1
    low = lo
    if low < ONE_BITS:
        a, b = binary64_from_bits(low).as_integer_ratio()
        e, f = binary64_from_bits(low+1).as_integer_ratio()
        # The exact midpoint is (a/b + e/f)/2. No float midpoint,
        # square root, or subtraction on extreme/subnormal inputs.
        cmp = _ratio_compare_square(c2, d, a*f+e*b, 2*b*f)
        if cmp > 0 or (cmp == 0 and low & 1):
            low += 1
    return binary64_from_bits(low | (SIGN_BIT if c < 0 else 0))


def exact_pearson_binary64(first, second):
    """Return rounded exact mathematical Pearson r of finite binary64 pairs.

    Accept exactly list/tuple objects with 3..1024 built-in float entries
    each. Reject unequal lengths/nonfinite/non-float rather than coercing.
    Return None for exact zero variance. Exact covariance zero is +0; a
    negative nonzero result rounded to zero retains the negative sign.
    """
    if type(first) not in (tuple,list) or type(second) not in (tuple,list):
        raise ValueError("correlation inputs must be list or tuple of binary64 floats")
    n = len(first)
    if n != len(second) or not 3 <= n <= MAX_PAIRS:
        raise ValueError("correlation inputs require 3..1024 equal-length pairs")
    if any(type(v) is not float or not isfinite(v) for seq in (first,second) for v in seq):
        raise ValueError("correlation inputs must be finite binary64 floats")
    x, y = _scaled_integers(first), _scaled_integers(second)
    sx, sy = sum(x), sum(y)
    vx = n*sum(a*a for a in x) - sx*sx
    vy = n*sum(b*b for b in y) - sy*sy
    if vx == 0 or vy == 0:
        return None
    c = n*sum(a*b for a,b in zip(x,y,strict=True)) - sx*sy
    return _round_pearson(c, vx*vy)
