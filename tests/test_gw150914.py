import unittest

try:
    import numpy as np
except ImportError as exc:
    raise unittest.SkipTest("EXP-003 numerical tests require NumPy; installed by the dedicated workflow") from exc

from scripts.analyze_gw150914 import lag_estimate, require_quality, whiten


class LagEstimateTests(unittest.TestCase):
    def test_positive_lag_means_h1_later(self):
        rng = np.random.default_rng(42)
        l1 = rng.normal(size=4096)
        delay = 28
        h1 = np.concatenate([np.zeros(delay), l1[:-delay]])
        result = lag_estimate(h1, l1, 4096)
        self.assertEqual(result["lag_samples"], delay)
        self.assertAlmostEqual(result["lag_ms_h1_minus_l1"], delay * 1000 / 4096)

    def test_inverted_response_is_detected(self):
        rng = np.random.default_rng(7)
        l1 = rng.normal(size=4096)
        delay = 12
        h1 = -np.concatenate([np.zeros(delay), l1[:-delay]])
        result = lag_estimate(h1, l1, 4096)
        self.assertEqual(result["lag_samples"], delay)
        self.assertEqual(result["polarity"], "inverted")

    def test_whitening_preserves_length_and_finite_values(self):
        rng = np.random.default_rng(99)
        values = rng.normal(size=4096 * 4)
        result = whiten(values, 4096)
        self.assertEqual(result.shape, values.shape)
        self.assertTrue(np.isfinite(result).all())

    def test_quality_mask_requires_all_core_flags(self):
        meta = {"quality": {"dq_names": ["DATA", "CBC_CAT1", "CBC_CAT2"], "dq_mask": [7, 7, 7]}}
        result = require_quality(meta, [(1.2, 1.8)], "H1")
        self.assertTrue(all(result["checked_windows"][0]["passed"].values()))

    def test_quality_mask_rejects_failed_flag(self):
        meta = {"quality": {"dq_names": ["DATA", "CBC_CAT1", "CBC_CAT2"], "dq_mask": [3, 7, 7]}}
        with self.assertRaises(ValueError):
            require_quality(meta, [(0.2, 0.8)], "H1")

    def test_mismatched_lengths_fail(self):
        with self.assertRaises(ValueError):
            lag_estimate(np.ones(100), np.ones(99), 4096)

    def test_zero_energy_fails(self):
        with self.assertRaises(ValueError):
            lag_estimate(np.zeros(100), np.zeros(100), 4096)


if __name__ == "__main__":
    unittest.main()
