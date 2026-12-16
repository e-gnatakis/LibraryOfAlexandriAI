import unittest
from pathlib import Path
from unittest.mock import patch

try:
    import numpy as np
except ImportError as exc:
    raise unittest.SkipTest("EXP-004 numerical tests require NumPy; installed by the dedicated workflow") from exc

from scripts.analyze_gw150914_background import (
    CONTEXT_HALF_WIDTH,
    EVENT_GPS,
    compare_segments,
    estimate_per_record_psds,
    analyze,
    FS,
    GPS_START,
    dq_passes,
    select_common_controls,
    summarize_detector,
    whiten_window,
    resolve_experiment_identity,
)


class BackgroundStudyTests(unittest.TestCase):
    def make_record(self, detector, *, nan_second=None, bad_dq_second=None, gps_start=GPS_START):
        values = np.ones(int(64 * FS), dtype=np.float64)
        if nan_second is not None:
            values[nan_second * int(FS):(nan_second + 1) * int(FS)] = np.nan
        names = ["DATA", "CBC_CAT1", "CBC_CAT2"]
        masks = np.full(64, 0b111, dtype=np.uint32)
        if bad_dq_second is not None:
            masks[bad_dq_second] = 0b011
        quality = {
            "dq_names": names,
            "dq_mask": masks,
            "inj_names": ["NO_CW_HW_INJ"],
            "inj_mask": np.ones(64, dtype=np.uint32),
        }
        return {
            "values": values,
            "gps_start": gps_start,
            "sample_rate_hz": FS,
            "metadata": {"Detector": detector, "quality": quality},
        }

    def test_dq_passes_rejects_bad_required_flag(self):
        record = self.make_record("H1", bad_dq_second=12)
        self.assertTrue(dq_passes(record["metadata"], GPS_START + 10, GPS_START + 12))
        self.assertFalse(dq_passes(record["metadata"], GPS_START + 10, GPS_START + 12.5))

    def test_common_control_selection_excludes_nan_context(self):
        h1 = self.make_record("H1")
        l1 = self.make_record("L1", nan_second=16)
        with patch("scripts.analyze_gw150914_background.CONTROL_CANDIDATES", 2), \
             patch("scripts.analyze_gw150914_background.CONTROL_FIRST_CENTER", 16.0), \
             patch("scripts.analyze_gw150914_background.CONTROL_SPACING", 16.0), \
             patch("scripts.analyze_gw150914_background.EVENT_GPS", GPS_START + 1000.0), \
             patch("scripts.analyze_gw150914_background.EVENT_EXCLUSION", 1.0):
            selected = select_common_controls(h1, l1, max_controls_per_record=1)
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0][2], GPS_START + 32.0)

    def test_common_control_selection_spans_multiple_matched_records(self):
        h1_first = self.make_record("H1")
        l1_first = self.make_record("L1")
        h1_second = self.make_record("H1", gps_start=GPS_START + 64.0)
        l1_second = self.make_record("L1", gps_start=GPS_START + 64.0)
        with patch("scripts.analyze_gw150914_background.CONTROL_CANDIDATES", 1), \
             patch("scripts.analyze_gw150914_background.CONTROL_FIRST_CENTER", 8.0), \
             patch("scripts.analyze_gw150914_background.CONTROL_SPACING", 16.0), \
             patch("scripts.analyze_gw150914_background.EVENT_GPS", GPS_START + 1000.0), \
             patch("scripts.analyze_gw150914_background.EVENT_EXCLUSION", 1.0):
            selected = select_common_controls(
                [h1_first, h1_second], [l1_first, l1_second],
                max_controls_per_record=1
            )
        self.assertEqual([item[2] for item in selected], [GPS_START + 8.0, GPS_START + 72.0])

    def test_whitening_uses_fixed_psd_and_returns_finite_values(self):
        rng = np.random.default_rng(42)
        values = rng.normal(size=8 * int(FS))
        frequencies = np.fft.rfftfreq(int(FS), d=1.0 / FS)
        psd = {"frequencies_hz": frequencies, "power": np.ones_like(frequencies)}
        whitened = whiten_window(values, FS, psd)
        self.assertEqual(whitened.shape, values.shape)
        self.assertTrue(np.isfinite(whitened).all())

    def test_per_record_psds_are_estimated_once_per_unique_source_record(self):
        first = self.make_record("H1", gps_start=GPS_START)
        second = self.make_record("H1", gps_start=GPS_START + 64.0)
        fake_psd = {"valid_seconds": 500}
        with patch(
            "scripts.analyze_gw150914_background.estimate_global_psd",
            side_effect=[fake_psd, fake_psd],
        ) as estimator:
            result = estimate_per_record_psds([first, second])
        self.assertEqual(set(result), {round(GPS_START, 6), round(GPS_START + 64.0, 6)})
        self.assertEqual(estimator.call_count, 2)
        self.assertEqual(estimator.call_args_list[0].args[0], [first])
        self.assertEqual(estimator.call_args_list[1].args[0], [second])

    def test_per_record_psd_rejects_duplicate_gps_starts(self):
        first = self.make_record("H1", gps_start=GPS_START)
        duplicate = self.make_record("H1", gps_start=GPS_START)
        with self.assertRaisesRegex(ValueError, "duplicate GPS"):
            estimate_per_record_psds([first, duplicate])

    def test_analyze_rejects_unknown_psd_mode_before_reading_files(self):
        with self.assertRaisesRegex(ValueError, "psd_mode"):
            analyze(Path("missing-h1.hdf5"), Path("missing-l1.hdf5"), Path("out.png"),
                    psd_mode="pooled-ish")

    def test_experiment_identity_can_be_overridden_for_reuse(self):
        self.assertEqual(
            resolve_experiment_identity("per-record", "EXP-010"),
            ("EXP-010", "GW150914 segment-local PSD background characterization (EXP-010)"),
        )
        self.assertEqual(resolve_experiment_identity("per-record")[0], "EXP-007")
        with self.assertRaisesRegex(ValueError, "non-empty"):
            resolve_experiment_identity("per-record", " ")

    def test_context_and_event_constants(self):
        self.assertEqual(CONTEXT_HALF_WIDTH, 4.0)
        self.assertGreater(EVENT_GPS, GPS_START)

    def test_overlapping_release_comparison_detects_exact_and_changed_samples(self):
        reference = np.array([1.0, -2.0, 3.0, -4.0])
        exact = compare_segments(reference, reference.copy())
        self.assertTrue(exact["exact_match"])
        self.assertAlmostEqual(exact["correlation"], 1.0)
        changed = reference.copy()
        changed[2] += 0.01
        result = compare_segments(changed, reference)
        self.assertFalse(result["exact_match"])
        self.assertGreater(result["relative_rms_difference"], 0.0)

    def test_segment_local_rank_uses_only_event_record_controls(self):
        event = {"peak_energy_raw": 10.0, "record_gps_start": GPS_START}
        controls = [
            {"peak_energy_raw": 9.0, "record_gps_start": GPS_START},
            {"peak_energy_raw": 11.0, "record_gps_start": GPS_START},
            {"peak_energy_raw": 100.0, "record_gps_start": GPS_START + 64.0},
        ]
        summary = summarize_detector(event, controls, ranking_scope="event-record")
        self.assertEqual(summary["control_count"], 3)
        self.assertEqual(summary["rank_reference_control_count"], 2)
        self.assertEqual(summary["rank_reference_record_gps_start"], str(int(GPS_START)))
        self.assertEqual(summary["controls_at_or_above_event"], 1)
        self.assertEqual(summary["event_rank_1_is_loudest"], 2)
        self.assertAlmostEqual(summary["event_to_max_control_ratio"], 10.0 / 11.0)

    def test_segment_local_rank_requires_event_record_controls(self):
        event = {"peak_energy_raw": 10.0, "record_gps_start": GPS_START}
        controls = [{"peak_energy_raw": 9.0, "record_gps_start": GPS_START + 64.0}]
        with self.assertRaisesRegex(ValueError, "event's source record"):
            summarize_detector(event, controls, ranking_scope="event-record")

    def test_summary_reports_sample_rank_without_claiming_significance(self):
        event = {"peak_energy_raw": 10.0}
        controls = [
            {"peak_energy_raw": 3.0, "record_gps_start": GPS_START},
            {"peak_energy_raw": 8.0, "record_gps_start": GPS_START + 64.0},
            {"peak_energy_raw": 10.0, "record_gps_start": GPS_START + 64.0},
        ]
        summary = summarize_detector(event, controls)
        self.assertEqual(summary["control_count"], 3)
        self.assertEqual(summary["controls_at_or_above_event"], 1)
        self.assertAlmostEqual(summary["empirical_exceedance_fraction"], 1 / 3)
        self.assertEqual(summary["event_rank_1_is_loudest"], 2)
        self.assertEqual(summary["control_segment_summary"][str(int(GPS_START))]["control_count"], 1)
        self.assertEqual(summary["control_segment_summary"][str(int(GPS_START + 64.0))]["control_count"], 2)
        self.assertIn("not a p-value", summary["interpretation_warning"])


if __name__ == "__main__":
    unittest.main()
