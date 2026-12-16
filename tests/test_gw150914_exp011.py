import unittest

try:
    import numpy as np
except ImportError as exc:
    raise unittest.SkipTest(
        "EXP-011 numerical tests require NumPy; installed by the dedicated workflow"
    ) from exc

from scripts.analyze_gw150914_exp011 import (
    select_local_centres,
    summarize_qmap,
    top_local_peaks,
)


class Exp011QMapTests(unittest.TestCase):
    def test_local_centres_are_fixed_and_exclude_target(self):
        self.assertEqual(
            select_local_centres(1000.0),
            [936.0, 968.0, 1032.0, 1064.0],
        )
        self.assertNotIn(1000.0, select_local_centres(1000.0))

    def test_top_local_peaks_are_ordered_and_separated(self):
        power = np.zeros((80, 100), dtype=float)
        power[20, 40] = 10.0
        power[21, 41] = 9.0
        power[60, 70] = 8.0
        peaks = top_local_peaks(
            power, np.arange(100, dtype=float), np.arange(80, dtype=float), limit=5
        )
        self.assertEqual(len(peaks), 2)
        self.assertEqual(peaks[0]["energy"], 10.0)
        self.assertEqual(peaks[1]["energy"], 8.0)

    def test_summary_reports_band_maxima_and_coordinates(self):
        power = np.ones((281, 300), dtype=float)
        frequencies = np.arange(20.0, 301.0)
        times = np.linspace(10.0, 10.598, 300)
        power[34, 120] = 20.0  # 54 Hz
        power[158, 200] = 30.0  # 178 Hz
        result = summarize_qmap(power, times, frequencies, 10.3)
        self.assertEqual(result["band_maxima"]["narrowband-54-55Hz"]["frequency_hz"], 54.0)
        self.assertEqual(result["band_maxima"]["event-neighbourhood-178-180Hz"]["frequency_hz"], 178.0)
        self.assertAlmostEqual(
            result["band_maxima"]["event-neighbourhood-178-180Hz"]["offset_from_center_ms"],
            (times[200] - 10.3) * 1000.0,
        )

    def test_nonfinite_qmap_is_rejected(self):
        power = np.ones((3, 3), dtype=float)
        power[0, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "finite"):
            top_local_peaks(power, np.arange(3.0), np.arange(3.0))


if __name__ == "__main__":
    unittest.main()
