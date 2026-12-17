import math
import unittest

from scripts.exp019_deterministic_correlation import pearson_correlation_fsum


class DeterministicPearsonTests(unittest.TestCase):
    def test_identical_vectors_return_one(self):
        values = [1.0, 4.0, -2.0, 8.0, 3.0]
        self.assertEqual(pearson_correlation_fsum(values, values), 1.0)

    def test_reversed_linear_vector_returns_minus_one(self):
        first = [1.0, 2.0, 3.0, 4.0, 5.0]
        second = [10.0, 8.0, 6.0, 4.0, 2.0]
        self.assertEqual(pearson_correlation_fsum(first, second), -1.0)

    def test_offset_and_positive_scale_do_not_change_correlation(self):
        first = [0.2, 1.1, -3.4, 5.2, 2.7, 9.0]
        second = [4.1, -0.5, 2.2, 3.7, -1.8, 0.9]
        shifted_scaled = [17.0 + 8.0 * value for value in first]
        actual = pearson_correlation_fsum(first, second)
        transformed = pearson_correlation_fsum(shifted_scaled, second)
        self.assertTrue(math.isclose(actual, transformed, rel_tol=0.0, abs_tol=2e-15))

    def test_constant_vector_returns_none(self):
        self.assertIsNone(pearson_correlation_fsum([2.0] * 5, [1, 2, 3, 4, 5]))

    def test_nonfinite_values_are_rejected(self):
        with self.assertRaises(ValueError):
            pearson_correlation_fsum([1.0, 2.0, float("nan")], [3.0, 2.0, 1.0])

    def test_length_and_minimum_size_are_validated(self):
        with self.assertRaises(ValueError):
            pearson_correlation_fsum([1.0, 2.0], [1.0, 2.0, 3.0])
        with self.assertRaises(ValueError):
            pearson_correlation_fsum([1.0, 2.0], [2.0, 1.0])

    def test_repeated_calls_are_bitwise_identical(self):
        first = [math.sin(index * 0.13) + index * 0.001 for index in range(300)]
        second = [math.cos(index * 0.07) - index * 0.002 for index in range(300)]
        values = [pearson_correlation_fsum(first, second) for _ in range(20)]
        self.assertTrue(all(value == values[0] for value in values))


if __name__ == "__main__":
    unittest.main()
