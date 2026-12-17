"""Deterministic scalar Pearson correlation for EXP-019 diagnostics.

This implementation deliberately avoids NumPy/BLAS reductions. Inputs are
converted to Python binary64 floats and accumulated in a fixed order with
math.fsum. It is a diagnostic/canonicalization candidate, not yet a replacement
for the historical EXP-018 statistic.
"""
from __future__ import annotations

from math import fsum, isfinite, sqrt
from typing import Iterable


def pearson_correlation_fsum(first: Iterable[float], second: Iterable[float]) -> float | None:
    """Return Pearson r using fixed-order compensated scalar summation.

    Returns None for a constant input, matching the caller's undefined-correlation
    convention. Raises ValueError for invalid dimensions, lengths, or non-finite
    values.
    """
    x = tuple(float(value) for value in first)
    y = tuple(float(value) for value in second)
    if len(x) != len(y) or len(x) < 3:
        raise ValueError("correlation inputs must have equal lengths of at least three")
    if not all(isfinite(value) for value in x + y):
        raise ValueError("correlation inputs must be finite")

    count = len(x)
    mean_x = fsum(x) / count
    mean_y = fsum(y) / count
    centered_x = tuple(value - mean_x for value in x)
    centered_y = tuple(value - mean_y for value in y)

    sum_x2 = fsum(value * value for value in centered_x)
    sum_y2 = fsum(value * value for value in centered_y)
    if sum_x2 == 0.0 or sum_y2 == 0.0:
        return None

    covariance = fsum(a * b for a, b in zip(centered_x, centered_y))
    return covariance / sqrt(sum_x2 * sum_y2)
