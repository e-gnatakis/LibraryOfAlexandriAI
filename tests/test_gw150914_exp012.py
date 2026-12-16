import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError as exc:
    raise unittest.SkipTest(
        "EXP-012 numerical tests require NumPy; installed by the dedicated workflow"
    ) from exc

from scripts.analyze_gw150914_exp012_line_catalog import (
    parse_weird_comb_lines,
    sliding_band_envelopes,
    spectrum_at_references,
    validate_reference_catalog,
)


class Exp012LineCatalogTests(unittest.TestCase):
    def test_parser_extracts_only_weird_comb_entries(self):
        sample = (
            "% catalog header\n"
            "54.1000 0 0.0 1 1 0.0003 0.0003 % Line in the weird comb\n"
            "60.0000 2 0.0 1 10 0.06 0.06 % Power mains\n"
            "178.7000 0 0.0 1 1 0.0003 0.0003 % Line in the weird comb\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.txt"
            path.write_text(sample, encoding="utf-8")
            self.assertEqual(parse_weird_comb_lines(path), [54.1, 178.7])

    def test_required_catalog_entries_are_verified_exactly(self):
        result = validate_reference_catalog([54.1, 178.7, 179.2])
        self.assertEqual(result, {"54.1": 54.1, "178.7": 178.7, "179.2": 179.2})
        with self.assertRaisesRegex(ValueError, "expected exactly one"):
            validate_reference_catalog([54.1, 178.7])

    def test_eight_second_periodogram_has_point_one_two_five_hz_resolution(self):
        fs = 256
        times = np.arange(8 * fs) / fs
        values = np.sin(2 * np.pi * 54.125 * times)
        result = spectrum_at_references(values, fs, {"line": 54.1})
        self.assertAlmostEqual(result["line"]["frequency_resolution_hz"], 0.125)
        self.assertAlmostEqual(result["line"]["local_peak_frequency_hz"], 54.125)
        self.assertAlmostEqual(result["line"]["local_peak_offset_hz"], 0.025)

    def test_sliding_envelope_tracks_localized_amplitude_change(self):
        fs = 256
        times = np.arange(8 * fs) / fs
        values = np.sin(2 * np.pi * 54 * times)
        values[:2 * fs] *= 5.0
        result = sliding_band_envelopes(values, fs, 1000.0)
        envelope = result["L1_comb_54Hz"]
        self.assertEqual(len(envelope["band_power"]), 29)
        self.assertGreater(envelope["maximum_to_median_ratio"], 1.0)
        self.assertEqual(envelope["band_hz"], [53.1, 55.1])


if __name__ == "__main__":
    unittest.main()
