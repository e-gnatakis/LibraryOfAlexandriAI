#!/usr/bin/env python3
"""Verify a bilinear matrix-multiplication tensor decomposition over F_2.

Input is JSON with three row-major matrices U, V, W. Each matrix has n*n
rows and R columns. Column r describes one rank-one term:
  (sum_a U[a,r] A[a]) * (sum_b V[b,r] B[b])
  contributes W[c,r] times that product to output entry C[c].

Only Python's standard library is used. No pickle or NumPy loading is performed.
"""
import argparse
import json
import sys
from pathlib import Path


def validate_factorization(data):
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object with U, V, and W")
    matrices = []
    for name in ("U", "V", "W"):
        matrix = data.get(name)
        if not isinstance(matrix, list) or not matrix:
            raise ValueError(f"{name} must be a non-empty matrix")
        if any(not isinstance(row, list) for row in matrix):
            raise ValueError(f"{name} must be a list of rows")
        matrices.append(matrix)

    U, V, W = matrices
    row_counts = [len(matrix) for matrix in matrices]
    n_squared = row_counts[0]
    if n_squared not in (1, 4, 9, 16, 25, 36, 49, 64, 81, 100):
        raise ValueError("each factor must have n*n rows for a supported positive n")
    n = int(n_squared ** 0.5)
    if n * n != n_squared:
        raise ValueError("factor row count must be a perfect square")
    if row_counts != [n_squared] * 3:
        raise ValueError("U, V, and W must have the same number of rows")

    ranks = []
    for name, matrix in zip(("U", "V", "W"), matrices):
        width = len(matrix[0])
        if width == 0 or any(len(row) != width for row in matrix):
            raise ValueError(f"{name} must be rectangular with at least one column")
        for row_index, row in enumerate(matrix):
            for column_index, value in enumerate(row):
                if type(value) is not int or value not in (0, 1):
                    raise ValueError(
                        f"{name}[{row_index}][{column_index}] must be integer 0 or 1"
                    )
        ranks.append(width)
    if len(set(ranks)) != 1:
        raise ValueError("U, V, and W must have the same number of columns")
    return n, ranks[0], U, V, W


def verify_factorization(data, expected_rank=None):
    n, rank, U, V, W = validate_factorization(data)
    if expected_rank is not None and rank != expected_rank:
        raise ValueError(f"expected rank {expected_rank}, received {rank}")

    checked = 0
    for i in range(n):
        for k in range(n):
            a_index = i * n + k
            for k2 in range(n):
                for j in range(n):
                    b_index = k2 * n + j
                    for i2 in range(n):
                        for j2 in range(n):
                            c_index = i2 * n + j2
                            coefficient = 0
                            for term in range(rank):
                                coefficient ^= (
                                    U[a_index][term]
                                    & V[b_index][term]
                                    & W[c_index][term]
                                )
                            expected = int(k == k2 and i == i2 and j == j2)
                            if coefficient != expected:
                                raise ValueError(
                                    "tensor mismatch at "
                                    f"A[{i},{k}], B[{k2},{j}], C[{i2},{j2}]: "
                                    f"got {coefficient}, expected {expected}"
                                )
                            checked += 1

    return {"dimension": n, "rank": rank, "coefficients_checked": checked,
            "field": "F_2", "result": "exact_match"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json_file", type=Path, help="JSON file containing U, V, W")
    parser.add_argument("--expected-rank", type=int, default=None)
    args = parser.parse_args()
    try:
        data = json.loads(args.json_file.read_text(encoding="utf-8"))
        result = verify_factorization(data, expected_rank=args.expected_rank)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Verification failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
