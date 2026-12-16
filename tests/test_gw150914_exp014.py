import unittest

try:
    import numpy as np
except ImportError as exc:
    raise unittest.SkipTest(
        "EXP-014 numerical tests require NumPy; installed by the dedicated workflow"
    ) from exc

from scripts.analyze_gw150914_exp014_qmap_coincidence import (
    band_trace,
    best_lag_correlation,
    counterpart_peak_neighbourhood,
    longest_true_run,
    trace_summary,
)


class Exp014QMapAuditTests(unittest.TestCase):
    def test_band_trace_extracts_frequency_maximum_per_time(self):
        power = np.zeros((5, 6), dtype=float)
        power[1, :] = [1, 2, 3, 4, 5, 6]
        power[3, :] = [6, 5, 4, 3, 2, 1]
        trace = band_trace(power, np.arange(5.0), 1.0, 3.0)
        np.testing.assert_array_equal(trace, [6, 5, 4, 4, 5, 6])

    def test_longest_true_run(self):
        self.assertEqual(longest_true_run(np.array([False, True, True, False, True, True, True])), 3)

    def test_trace_summary_reports_duration_and_offset(self):
        times = np.arange(6, dtype=float) * 0.002 + 100.0
        trace = np.array([1, 2, 10, 9, 1, 0], dtype=float)
        result = trace_summary(trace, times, 100.004)
        self.assertAlmostEqual(result["longest_contiguous_duration_above_threshold_ms"], 4.0, places=6)
        self.assertAlmostEqual(result["total_duration_above_threshold_ms"], 4.0, places=6)
        self.assertAlmostEqual(result["time_of_maximum_offset_ms"], 0.0)

    def test_counterpart_neighbourhood_ratio_and_lag_correlation(self):
        times = np.arange(11, dtype=float) * 0.002
        freqs = np.arange(50.0, 56.0)
        power = np.ones((len(freqs), len(times)))
        power[3, 5] = 10.0
        result = counterpart_peak_neighbourhood(
            power, times, freqs,
            {"frequency_hz": 53.0, "gps": 0.010},
        )
        self.assertEqual(result["fraction_of_counterpart_global_maximum"], 1.0)
        first = np.array([0, 1, 2, 3, 4, 5], dtype=float)
        second = np.array([0, 0, 1, 2, 3, 4], dtype=float)
        corr = best_lag_correlation(first, second, 0.002, max_lag_ms=4)
        self.assertIsNotNone(corr["best"])
        self.assertAlmostEqual(corr["best"]["correlation"], 1.0)


if __name__ == "__main__":
    unittest.main()
