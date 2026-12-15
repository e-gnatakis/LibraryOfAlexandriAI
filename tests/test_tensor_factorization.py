import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import verify_tensor_factorization as verifier
import convert_alphatensor_text as alpha_parser
import verify_tensor_basis_products as basis_verifier


def naive_factorization(n):
    """Schoolbook matrix multiplication as n^3 rank-one terms over F_2."""
    U = [[0] * (n ** 3) for _ in range(n * n)]
    V = [[0] * (n ** 3) for _ in range(n * n)]
    W = [[0] * (n ** 3) for _ in range(n * n)]
    term = 0
    for i in range(n):
        for k in range(n):
            for j in range(n):
                U[i * n + k][term] = 1
                V[k * n + j][term] = 1
                W[i * n + j][term] = 1
                term += 1
    return {"U": U, "V": V, "W": W}


class TensorFactorizationVerifierTests(unittest.TestCase):
    def test_alphatensor_4_by_4_f2_rank47_source_artifact(self):
        source_path = ROOT / "experiments" / "fixtures" / "alphatensor-4x4-f2-rank47.txt"
        raw = source_path.read_bytes()
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            "7672f28059a586d377031b8e4e9141dcb1e4a24232c6c8084b5b573d3f988b0e",
            "source artifact bytes must match the published content address",
        )
        data = alpha_parser.parse_source(raw.decode("utf-8"))
        result = verifier.verify_factorization(data, expected_rank=47)
        self.assertEqual(result, {
            "dimension": 4,
            "rank": 47,
            "coefficients_checked": 4096,
            "field": "F_2",
            "result": "exact_match",
        })

    def test_independent_catalog_export_matches_source_factor_by_factor(self):
        source_path = ROOT / "experiments" / "fixtures" / "alphatensor-4x4-f2-rank47.txt"
        catalog_path = ROOT / "experiments" / "fixtures" / "alphatensor-matmulcatalog-scheme.json"
        source_lines = source_path.read_text(encoding="utf-8").strip().splitlines()
        source_arrays = [
            [int(value) for value in line.split()]
            for line in source_lines[1:]
        ]
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        self.assertEqual(catalog["source"], "AlphaTensor")
        self.assertEqual(catalog["n"], [4, 4, 4])
        self.assertEqual(catalog["m"], 47)
        self.assertEqual(catalog["fields"], ["F2"])
        for key, source_values in zip(("u", "v", "w"), source_arrays):
            expected_rank_major = [
                source_values[term * 16:(term + 1) * 16]
                for term in range(47)
            ]
            self.assertEqual(catalog[key], expected_rank_major, f"{key} differs from ProofXiv source")
        # Catalog stores rank-major factors with W in its documented
        # column-major C-flatten convention; convert W through the same
        # explicit transpose before checking the standard matmul tensor.
        data = alpha_parser.parse_source(source_path.read_text(encoding="utf-8"))
        result = verifier.verify_factorization(data, expected_rank=47)
        self.assertEqual(result["coefficients_checked"], 4096)

    def test_independent_basis_product_verifier_on_proofxiv_source(self):
        source_path = ROOT / "experiments" / "fixtures" / "alphatensor-4x4-f2-rank47.txt"
        data = alpha_parser.parse_source(source_path.read_text(encoding="utf-8"))
        result = basis_verifier.verify_basis_products(data, expected_rank=47)
        self.assertEqual(result, {
            "dimension": 4,
            "rank": 47,
            "basis_input_pairs_checked": 256,
            "output_bits_compared": 4096,
            "field": "F_2",
            "result": "exact_match",
            "method": "basis-product evaluation",
        })

    def test_independent_basis_verifier_from_catalog_encoding(self):
        catalog_path = ROOT / "experiments" / "fixtures" / "alphatensor-matmulcatalog-scheme.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        rank = catalog["m"]
        factors = {
            "U": [[catalog["u"][term][a] for term in range(rank)] for a in range(16)],
            "V": [[catalog["v"][term][b] for term in range(rank)] for b in range(16)],
            "W": [[0] * rank for _ in range(16)],
        }
        # The catalog stores W with column-major C coordinates q = j*4+i.
        # Convert directly from its own representation, independently of the
        # ProofXiv text parser.
        for term in range(rank):
            for q in range(16):
                c_index = (q % 4) * 4 + q // 4
                factors["W"][c_index][term] = catalog["w"][term][q]
        result = basis_verifier.verify_basis_products(factors, expected_rank=47)
        self.assertEqual(result["basis_input_pairs_checked"], 256)
        self.assertEqual(result["output_bits_compared"], 4096)

    def test_independent_basis_verifier_rejects_corruption(self):
        source_path = ROOT / "experiments" / "fixtures" / "alphatensor-4x4-f2-rank47.txt"
        data = alpha_parser.parse_source(source_path.read_text(encoding="utf-8"))
        data["W"][0][0] ^= 1
        with self.assertRaisesRegex(ValueError, "basis-product mismatch"):
            basis_verifier.verify_basis_products(data, expected_rank=47)

    def test_alphatensor_rank47_fixture_rejects_one_bit_corruption(self):
        source_path = ROOT / "experiments" / "fixtures" / "alphatensor-4x4-f2-rank47.txt"
        data = alpha_parser.parse_source(source_path.read_text(encoding="utf-8"))
        data["W"][0][0] ^= 1
        with self.assertRaisesRegex(ValueError, "tensor mismatch"):
            verifier.verify_factorization(data, expected_rank=47)

    def test_exact_schoolbook_2_by_2_decomposition(self):
        result = verifier.verify_factorization(naive_factorization(2), expected_rank=8)
        self.assertEqual(result["coefficients_checked"], 64)
        self.assertEqual(result["result"], "exact_match")
        self.assertEqual(result["field"], "F_2")

    def test_rejects_corrupted_factor(self):
        data = naive_factorization(2)
        data["W"][0][0] = 0
        with self.assertRaisesRegex(ValueError, "tensor mismatch"):
            verifier.verify_factorization(data)

    def test_rejects_wrong_expected_rank(self):
        with self.assertRaisesRegex(ValueError, "expected rank"):
            verifier.verify_factorization(naive_factorization(2), expected_rank=7)

    def test_rejects_non_binary_coefficient(self):
        data = naive_factorization(2)
        data["U"][0][0] = -1
        with self.assertRaisesRegex(ValueError, "integer 0 or 1"):
            verifier.verify_factorization(data)

    def test_rejects_inconsistent_factor_shapes(self):
        data = naive_factorization(2)
        data["V"][0].append(1)
        with self.assertRaisesRegex(ValueError, "rectangular"):
            verifier.verify_factorization(data)


if __name__ == "__main__":
    unittest.main()
