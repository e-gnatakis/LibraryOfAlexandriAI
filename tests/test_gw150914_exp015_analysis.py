import unittest

try:
    import numpy as np
except ImportError as exc:
    raise unittest.SkipTest("EXP-015 numerical tests require NumPy; installed by the dedicated workflow") from exc

from scripts.analyze_gw150914_exp015 import (
    detector_map_summary,
    paired_morphology_summary,
    paired_morphology_from_maps,
)


class Exp015QMapAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.times = np.linspace(10.0, 10.598, 300)
        self.frequencies = np.arange(20.0, 301.0)
        self.power = np.ones((len(self.frequencies), len(self.times)), dtype=float)
        self.power[34, 120:150] = np.linspace(2.0, 10.0, 30)
        self.power[158, 130:160] = np.linspace(3.0, 12.0, 30)

    def test_detector_summary_reports_global_peak_and_predeclared_bands(self):
        result = detector_map_summary(self.power, self.times, self.frequencies, 10.3)
        self.assertEqual(result["global_peak"]["frequency_hz"], 178.0)
        self.assertEqual(result["bands"]["54-55Hz"]["maximum_frequency_hz"], 54.0)
        self.assertEqual(result["bands"]["178-180Hz"]["maximum_frequency_hz"], 178.0)
        self.assertIn("longest_contiguous_duration_above_threshold_ms",
                      result["bands"]["20-300Hz"]["trace"])

    def test_paired_map_adapter_preserves_detector_tuple_order(self):
        maps = {
            "H1": (self.power, self.times, self.frequencies),
            "L1": (self.power.copy(), self.times.copy(), self.frequencies.copy()),
        }
        result = paired_morphology_from_maps(maps, 10.3)
        self.assertTrue(result["zero_lag_is_primary"])
        self.assertEqual(result["grid_comparison"]["matched_time_bins"], len(self.times))
        self.assertEqual(result["grid_comparison"]["matched_frequency_bins"], len(self.frequencies))

    def test_paired_summary_reports_zero_lag_and_secondary_lag_scan(self):
        result = paired_morphology_summary(
            self.power, self.power.copy(),
            self.times, self.times.copy(),
            self.frequencies, self.frequencies.copy(),
            10.3,
        )
        self.assertTrue(result["zero_lag_is_primary"])
        for band in ("54-55Hz", "178-180Hz", "20-300Hz"):
            self.assertAlmostEqual(
                result["band_trace_correlations"][band]["zero_lag"]["correlation"],
                1.0,
            )
            self.assertIsNotNone(
                result["band_trace_correlations"][band]["max_over_plus_minus_10ms"]
            )
        self.assertEqual(result["absolute_global_peak_frequency_difference_hz"], 0.0)

    def test_paired_summary_accepts_only_sub_microsecond_gps_roundoff_without_resampling(self):
        gps_times = 1126259462.0 + np.linspace(-0.3, 0.298, 300)
        rounded_l1_times = gps_times + 2.384185791015625e-7
        result = paired_morphology_summary(
            self.power, self.power.copy(),
            gps_times, rounded_l1_times,
            self.frequencies, self.frequencies.copy(),
            gps_times[150],
        )
        self.assertLessEqual(
            result["grid_comparison"]["time_max_abs_difference_seconds"],
            1e-6,
        )
        self.assertFalse(result["grid_comparison"]["resampling_performed"])

    def test_paired_summary_rejects_mismatched_time_grid(self):
        changed_times = self.times.copy()
        changed_times += 1e-4
        with self.assertRaisesRegex(ValueError, "no common"):
            paired_morphology_summary(
                self.power, self.power,
                self.times, changed_times,
                self.frequencies, self.frequencies,
                10.3,
            )

    def test_paired_summary_rejects_mismatched_frequency_grid(self):
        changed_frequencies = self.frequencies.copy()
        changed_frequencies += 0.1
        with self.assertRaisesRegex(ValueError, "no common"):
            paired_morphology_summary(
                self.power, self.power,
                self.times, self.times,
                self.frequencies, changed_frequencies,
                10.3,
            )

    def test_paired_summary_matches_common_coordinates_without_interpolation(self):
        l1_times = self.times[1:]
        l1_power = self.power[:, 1:]
        result = paired_morphology_summary(
            self.power, l1_power,
            self.times, l1_times,
            self.frequencies, self.frequencies,
            10.3,
        )
        self.assertEqual(result["grid_comparison"]["matched_time_bins"], 299)
        self.assertEqual(result["grid_comparison"]["time_bins_discarded_h1"], 1)
        self.assertEqual(result["grid_comparison"]["time_bins_discarded_l1"], 0)
        self.assertFalse(result["grid_comparison"]["resampling_performed"])

    def test_detector_summary_rejects_nonfinite_power(self):
        broken = self.power.copy()
        broken[0, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "finite"):
            detector_map_summary(broken, self.times, self.frequencies, 10.3)


if __name__ == "__main__":
    unittest.main()
