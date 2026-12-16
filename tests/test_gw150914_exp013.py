import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError as exc:
    raise unittest.SkipTest(
        "EXP-013 numerical tests require NumPy; installed by the dedicated workflow"
    ) from exc

from scripts.analyze_gw150914_exp013_fixed_frequency_projection import (
    coherent_amplitude,
    projection_metrics,
    template_overlap,
)


class Exp013ProjectionTests(unittest.TestCase):
    def test_fixed_frequency_projection_recovers_sinusoid_amplitude(self):
        fs = 4096
        count = round(0.6 * fs)
        times = np.arange(count) / fs
        values = 1.7 * np.sin(2 * np.pi * 54.1 * times + 0.3)
        estimate = coherent_amplitude(values, fs, 54.1)
        self.assertAlmostEqual(estimate, 1.7, delta=0.03)

    def test_1787_and_1792_templates_are_highly_correlated_in_06_seconds(self):
        overlap = template_overlap(4096, 0.6, 178.7, 179.2)
        self.assertGreater(overlap, 0.9)
        self.assertLessEqual(overlap, 1.0)

    def test_projection_reports_sidebands_and_power(self):
        fs = 4096
        count = round(0.6 * fs)
        times = np.arange(count) / fs
        values = np.sin(2 * np.pi * 178.7 * times)
        result = projection_metrics(values, fs, 178.7)
        self.assertGreater(result["coherent_amplitude"], 0.8)
        self.assertAlmostEqual(
            result["coherent_power"], result["coherent_amplitude"] ** 2
        )
        self.assertIn("sideband_minus_2hz_amplitude", result)

    def test_projection_rejects_nonfinite_input(self):
        values = np.ones(100)
        values[10] = np.nan
        with self.assertRaisesRegex(ValueError, "finite"):
            coherent_amplitude(values, 4096, 54.1)


if __name__ == "__main__":
    unittest.main()
