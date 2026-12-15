#!/usr/bin/env python3
"""Independent F2 verifier using basis-input evaluation, not tensor coefficients.

For each pair of matrix-unit inputs (E_ik, E_k'j), evaluate the bilinear
algorithm's complete 4x4 output bit-vector and compare it with E_ij when
k == k', otherwise zero. This checks 256 input pairs and 16 output bits per
pair (4,096 output bits total), using a different contraction order from the
coefficient-by-coefficient tensor verifier.
"""


def verify_basis_products(data, expected_rank=None):
    if not isinstance(data, dict):
        raise ValueError("input must be a mapping with U, V, and W")
    matrices = [data.get(key) for key in ("U", "V", "W")]
    if any(not isinstance(m, list) or len(m) != 16 for m in matrices):
        raise ValueError("U, V, and W must each have 16 rows for 4x4 multiplication")
    U, V, W = matrices
    ranks = []
    for name, matrix in zip(("U", "V", "W"), matrices):
        if any(not isinstance(row, list) or len(row) == 0 for row in matrix):
            raise ValueError(f"{name} must be a non-empty rectangular matrix")
        width = len(matrix[0])
        if any(len(row) != width for row in matrix):
            raise ValueError(f"{name} must be rectangular")
        if any(type(x) is not int or x not in (0, 1) for row in matrix for x in row):
            raise ValueError(f"{name} coefficients must be integer bits")
        ranks.append(width)
    if len(set(ranks)) != 1:
        raise ValueError("U, V, and W must have the same rank")
    rank = ranks[0]
    if expected_rank is not None and rank != expected_rank:
        raise ValueError(f"expected rank {expected_rank}, received {rank}")

    # Pack each output column into one 16-bit integer.
    output_columns = []
    for term in range(rank):
        column = 0
        for output_index in range(16):
            column |= W[output_index][term] << output_index
        output_columns.append(column)

    basis_pairs = 0
    output_bits_compared = 0
    for i in range(4):
        for k in range(4):
            a_index = 4 * i + k
            for k_prime in range(4):
                for j in range(4):
                    b_index = 4 * k_prime + j
                    produced = 0
                    for term in range(rank):
                        if U[a_index][term] and V[b_index][term]:
                            produced ^= output_columns[term]
                    expected = (1 << (4 * i + j)) if k == k_prime else 0
                    if produced != expected:
                        difference = produced ^ expected
                        first_bad_output = (difference & -difference).bit_length() - 1
                        raise ValueError(
                            "basis-product mismatch for "
                            f"A=E[{i},{k}], B=E[{k_prime},{j}], "
                            f"output[{first_bad_output // 4},{first_bad_output % 4}]: "
                            f"got {(produced >> first_bad_output) & 1}, "
                            f"expected {(expected >> first_bad_output) & 1}"
                        )
                    basis_pairs += 1
                    output_bits_compared += 16

    return {
        "dimension": 4,
        "rank": rank,
        "basis_input_pairs_checked": basis_pairs,
        "output_bits_compared": output_bits_compared,
        "field": "F_2",
        "result": "exact_match",
        "method": "basis-product evaluation",
    }
