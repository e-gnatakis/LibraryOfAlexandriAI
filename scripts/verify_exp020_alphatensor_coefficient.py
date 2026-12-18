#!/usr/bin/env python3
"""Audit one AlphaTensor rank-47 tensor coefficient using only the stdlib."""
import hashlib
import json
from pathlib import Path

FIXTURE = Path("experiments/fixtures/alphatensor-matmulcatalog-scheme.json")
EXPECTED_SHA256 = "65724d9a6faa74454621c9cab76a8e34685e8ce29c7f0000250b93bb79b70acd"
EXPECTED_ACTIVE_TERMS = [21, 22, 26, 27, 29, 30]


def main():
    raw = FIXTURE.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"fixture SHA-256 mismatch: {digest}")

    data = json.loads(raw)
    if data.get("m") != 47 or data.get("n") != [4, 4, 4] or data.get("fields") != ["F2"]:
        raise SystemExit("unexpected fixture metadata")

    u, v, w = (data.get(key) for key in ("u", "v", "w"))
    if any(len(matrix) != 47 or any(len(row) != 16 for row in matrix)
           for matrix in (u, v, w)):
        raise SystemExit("expected term-major U/V/W arrays with shape 47x16")
    if any(bit not in (0, 1) for matrix in (u, v, w) for row in matrix for bit in row):
        raise SystemExit("non-binary factor entry")

    # Row-major input coordinates: A[0,3] -> 3; B[3,0] -> 12.
    # The catalog stores W output coordinates transposed: C[1,2] -> source W[2,1] -> 9.
    a_index, b_index, target_c_index, source_w_index = 3, 12, 6, 9
    contributions = [
        u[term][a_index] & v[term][b_index] & w[term][source_w_index]
        for term in range(47)
    ]
    active = [term for term, value in enumerate(contributions) if value == 1]
    parity = 0
    for value in contributions:
        parity ^= value

    if active != EXPECTED_ACTIVE_TERMS:
        raise SystemExit(f"active terms mismatch: {active}")
    if parity != 0:
        raise SystemExit(f"expected zero coefficient, received {parity}")

    result = {
        "status": "PASS",
        "fixture_sha256": digest,
        "scheme_rank": 47,
        "field": "F2",
        "input_coordinates": {"A": [0, 3], "B": [3, 0]},
        "output_coordinate": [1, 2],
        "flattened_coordinates": {
            "A": a_index, "B": b_index, "target_C": target_c_index,
            "source_W_transposed": source_w_index
        },
        "active_zero_based_terms": active,
        "contribution_count": len(active),
        "xor_parity": parity,
        "scope": "source-fixture coefficient extraction only; not a full tensor verification"
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
