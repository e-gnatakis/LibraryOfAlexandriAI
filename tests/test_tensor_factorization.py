import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import verify_tensor_factorization as verifier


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
