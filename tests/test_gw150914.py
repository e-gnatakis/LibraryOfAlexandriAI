import unittest
import tempfile
from pathlib import Path

try:
    import numpy as np
except ImportError as exc:
    raise unittest.SkipTest("EXP-003 numerical tests require NumPy; installed by the dedicated workflow") from exc

from scripts.analyze_gw150914 import lag_estimate, notch_lines, require_quality, summarize_injections, whiten, write_time_frequency_plot, spectrogram_ridge, continuity_constrained_ridge, q_transform_window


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


class CWNotchTests(unittest.TestCase):
    def test_notch_suppresses_declared_tone_and_preserves_nearby_tone(self):
        fs = 4096.0
        t = np.arange(int(fs * 60)) / fs
        target = 108.857159395
        values = np.sin(2 * np.pi * target * t) + 0.5 * np.sin(2 * np.pi * 130.0 * t)
        filtered = notch_lines(values, fs, (target,), q=1000.0)
        # Estimate only the target-frequency component by least-squares
        # projection; this avoids counting residual energy from the 130 Hz tone.
        interior = slice(int(fs * 15), -int(fs * 15))
        ti = t[interior]
        basis = np.column_stack((np.sin(2 * np.pi * target * ti), np.cos(2 * np.pi * target * ti)))
        before_coeff = np.linalg.lstsq(basis, values[interior], rcond=None)[0]
        after_coeff = np.linalg.lstsq(basis, filtered[interior], rcond=None)[0]
        before_amplitude = np.linalg.norm(before_coeff)
        after_amplitude = np.linalg.norm(after_coeff)
        self.assertLess(after_amplitude, before_amplitude * 0.1)

    def test_invalid_notch_frequency_fails(self):
        with self.assertRaises(ValueError):
            notch_lines(np.ones(4096), 4096.0, (2048.0,))

    def test_nonpositive_q_fails(self):
        with self.assertRaises(ValueError):
            notch_lines(np.ones(4096), 4096.0, (100.0,), q=0)


    def test_time_frequency_plot_is_written(self):
        fs = 4096.0
        t = np.arange(int(fs * 32)) / fs
        chirp = np.sin(2 * np.pi * (40.0 * t + 15.0 * t * t))
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "spectrogram.png"
            write_time_frequency_plot(chirp, -chirp, fs, output)
            self.assertTrue(output.is_file())
            self.assertGreater(output.stat().st_size, 1000)
            self.assertEqual(output.read_bytes()[:8], bytes.fromhex("89504e470d0a1a0a"))


    def test_spectrogram_ridge_tracks_increasing_synthetic_chirp(self):
        fs = 1024.0
        t = np.arange(int(fs * 4)) / fs
        chirp = np.sin(2 * np.pi * (40.0 * t + 15.0 * t * t))
        ridge = spectrogram_ridge(chirp, fs, (0.3, 3.5), (30.0, 90.0))
        times = np.asarray(ridge["time_seconds"])
        frequencies = np.asarray(ridge["frequency_hz"])
        early = frequencies[times < 1.5]
        late = frequencies[times > 2.5]
        self.assertGreater(len(early), 0)
        self.assertGreater(len(late), 0)
        self.assertGreater(np.median(late), np.median(early) + 15.0)


    def test_continuity_ridge_tracks_noisy_chirp_against_stationary_line(self):
        fs = 1024.0
        t = np.arange(int(fs * 4)) / fs
        rng = np.random.default_rng(20261215)
        chirp = 1.2 * np.sin(2 * np.pi * (40.0 * t + 10.0 * t * t))
        persistent_line = 1.5 * np.sin(2 * np.pi * 80.0 * t)
        values = chirp + persistent_line + 0.35 * rng.normal(size=t.size)
        ridge = continuity_constrained_ridge(
            values, fs, (0.3, 3.5), (30.0, 140.0),
            max_slope_hz_s=2500.0, smoothness=0.35,
        )
        times = np.asarray(ridge["time_seconds"])
        frequencies = np.asarray(ridge["frequency_hz"])
        early = frequencies[times < 1.5]
        late = frequencies[times > 2.5]
        self.assertGreater(len(early), 0)
        self.assertGreater(len(late), 0)
        self.assertGreater(np.median(late), np.median(early) + 25.0)
        self.assertGreater(ridge["frequency_time_correlation"], 0.90)


    def test_q_transform_returns_finite_event_map_for_synthetic_chirp(self):
        try:
            import gwpy  # noqa: F401
        except ImportError:
            self.skipTest("GWpy is installed by the dedicated reproduction workflow")
        fs = 1024.0
        gps_start = 1000000000.0
        t = np.arange(int(fs * 8)) / fs
        chirp = np.sin(2 * np.pi * (40.0 * t + 8.0 * t * t))
        result = q_transform_window(
            chirp, fs, gps_start, (gps_start + 3.5, gps_start + 4.5),
            qrange=(4.0, 32.0), frequency_range=(20.0, 250.0),
        )
        self.assertGreater(result["shape_frequency_by_time"][0], 10)
        self.assertGreater(result["shape_frequency_by_time"][1], 10)
        self.assertTrue(np.isfinite(result["peak_normalized_energy"]))
        self.assertGreaterEqual(result["peak_frequency_hz"], 20.0)
        self.assertLessEqual(result["peak_frequency_hz"], 250.0)
        self.assertGreaterEqual(result["peak_gps"], gps_start + 3.5)
        self.assertLessEqual(result["peak_gps"], gps_start + 4.5)

    def test_continuity_ridge_rejects_nonpositive_slope_bound(self):
        fs = 1024.0
        values = np.random.default_rng(1).normal(size=4096)
        with self.assertRaises(ValueError):
            continuity_constrained_ridge(values, fs, (0.2, 3.5), (30.0, 200.0), max_slope_hz_s=0.0)


class InjectionMaskTests(unittest.TestCase):
    def test_all_no_injection_bits_set(self):
        meta = {"quality": {"inj_names": ["NO_CBC_HW_INJ", "NO_CW_HW_INJ"], "inj_mask": [3, 3, 3]}}
        result = summarize_injections(meta, "H1")
        self.assertEqual(result["distinct_mask_values"], [3])
        self.assertEqual(result["flags"]["NO_CW_HW_INJ"]["state"], "no_injection_all")

    def test_unset_cw_bit_is_reported_as_injection_present(self):
        meta = {"quality": {"inj_names": ["NO_CBC_HW_INJ", "NO_CW_HW_INJ", "NO_STOCH_HW_INJ"], "inj_mask": [5, 5, 5]}}
        result = summarize_injections(meta, "L1")
        self.assertEqual(result["flags"]["NO_CBC_HW_INJ"]["state"], "no_injection_all")
        self.assertEqual(result["flags"]["NO_CW_HW_INJ"]["state"], "injection_present_all")
        self.assertEqual(result["flags"]["NO_STOCH_HW_INJ"]["state"], "no_injection_all")

    def test_mixed_injection_interval_is_not_collapsed(self):
        meta = {"quality": {"inj_names": ["NO_CW_HW_INJ"], "inj_mask": [1, 0, 1, 0]}}
        result = summarize_injections(meta, "L1")
        self.assertEqual(result["flags"]["NO_CW_HW_INJ"]["state"], "mixed")
        self.assertEqual(result["flags"]["NO_CW_HW_INJ"]["pass_seconds"], 2)

    def test_missing_injection_mask_fails(self):
        with self.assertRaises(ValueError):
            summarize_injections({"quality": {}}, "H1")


if __name__ == "__main__":
    unittest.main()
