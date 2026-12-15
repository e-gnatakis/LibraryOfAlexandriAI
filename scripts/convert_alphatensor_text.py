#!/usr/bin/env python3
"""Convert the plain-text AlphaTensor 4x4 F2 rank-47 source into verifier JSON.

The source stores each term as 16 consecutive coefficients. Its W/output
factor uses the transposed C-coordinate convention documented by the source
paper; transpose W's 4x4 coordinate when mapping into this Library's
row-major output-index convention.
"""
import argparse
import json
from pathlib import Path


def parse_source(text):
    lines = [line.split() for line in text.splitlines() if line.strip()]
    if len(lines) != 4 or [int(x) for x in lines[0]] != [4, 4, 4, 47]:
        raise ValueError("expected header '4 4 4 47' and exactly three factor lines")

    rank = 47
    factors = []
    for name, tokens in zip(("U", "V", "W"), lines[1:]):
        if len(tokens) != 16 * rank:
            raise ValueError(f"{name}: expected {16 * rank} coefficients, got {len(tokens)}")
        try:
            values = [int(token) for token in tokens]
        except ValueError as exc:
            raise ValueError(f"{name}: coefficients must be integers") from exc
        if any(value not in (0, 1) for value in values):
            raise ValueError(f"{name}: coefficients must be 0 or 1")

        matrix = [[0] * rank for _ in range(16)]
        for term in range(rank):
            for source_index in range(16):
                target_index = source_index
                if name == "W":
                    # Convert source's transposed-C convention to C[i,j].
                    target_index = (source_index % 4) * 4 + source_index // 4
                matrix[target_index][term] = values[term * 16 + source_index]
        factors.append(matrix)

    return {"U": factors[0], "V": factors[1], "W": factors[2]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = parse_source(args.source.read_text(encoding="utf-8"))
    args.output.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}: dimension=4 rank=47; W transposed into Library convention")


if __name__ == "__main__":
    main()
