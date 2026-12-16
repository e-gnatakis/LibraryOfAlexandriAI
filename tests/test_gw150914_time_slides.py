import unittest

from scripts.analyze_gw150914_time_slides import (
    build_time_slides,
    empirical_midrank,
)


def make_summary():
    centers = [100.0, 132.0, 164.0, 196.0]
    h1 = []
    l1 = []
    for index, center in enumerate(centers):
        h1.append({
            "center_gps": center,
            "record_gps_start": 1000.0,
            "peak_energy_raw": float(index + 1),
        })
        l1.append({
            "center_gps": center,
            "record_gps_start": 1000.0,
            "peak_energy_raw": float((index + 1) * 10),
        })
    return {
        "event_gps": 1050.0,
        "results": {
            "H1": {
                "event": {"peak_energy_raw": 4.0},
                "control_windows": h1,
            },
            "L1": {
                "event": {"peak_energy_raw": 40.0},
                "control_windows": l1,
            },
        },
    }


class TimeSlideTests(unittest.TestCase):
    def test_midrank_handles_ties_with_half_weight(self):
        self.assertAlmostEqual(empirical_midrank(2.0, [1.0, 2.0, 2.0, 3.0]), 0.5)
        self.assertAlmostEqual(empirical_midrank(4.0, [1.0, 2.0, 3.0]), 1.0)
        self.assertAlmostEqual(empirical_midrank(0.0, [1.0, 2.0, 3.0]), 0.0)

    def test_positive_and_negative_shifts_pair_exact_gps_centres(self):
        result = build_time_slides(make_summary(), shifts=(-32, 32))
        pairs = result["background"]["pairs"]
        self.assertEqual(len(pairs), 6)
        self.assertTrue(all(
            pair["L1_center_gps"] - pair["H1_center_gps"] == pair["shift_seconds"]
            for pair in pairs
        ))
        self.assertEqual(
            {pair["shift_seconds"] for pair in pairs},
            {-32, 32},
        )
        self.assertFalse(result["method"]["zero_lag_included"])

    def test_pairs_never_cross_file_intervals(self):
        summary = make_summary()
        summary["results"]["H1"]["control_windows"][0]["record_gps_start"] = 900.0
        result = build_time_slides(summary, shifts=(32,))
        self.assertTrue(all(pair["file_gps_start"] == 1000 for pair in result["background"]["pairs"]))
        self.assertEqual(result["background"]["pair_count"], 2)

    def test_no_circular_wrap_at_interval_edges(self):
        result = build_time_slides(make_summary(), shifts=(32,))
        pairs = result["background"]["pairs"]
        self.assertEqual(
            [(pair["H1_center_gps"], pair["L1_center_gps"]) for pair in pairs],
            [(100.0, 132.0), (132.0, 164.0), (164.0, 196.0)],
        )

    def test_zero_shift_is_rejected(self):
        with self.assertRaises(ValueError):
            build_time_slides(make_summary(), shifts=(0,))

    def test_empty_pair_set_is_rejected(self):
        with self.assertRaises(ValueError):
            build_time_slides(make_summary(), shifts=(1000,))

    def test_event_statistic_uses_the_weaker_detector_percentile(self):
        result = build_time_slides(make_summary(), shifts=(32,))
        event = result["event"]
        self.assertEqual(event["H1_midrank_percentile"], 0.875)
        self.assertEqual(event["L1_midrank_percentile"], 0.875)
        self.assertEqual(event["coincidence_statistic_min_detector_percentile"], 0.875)


    def test_duplicate_window_keys_are_rejected(self):
        summary = make_summary()
        summary["results"]["H1"]["control_windows"].append(
            dict(summary["results"]["H1"]["control_windows"][0])
        )
        with self.assertRaises(ValueError):
            build_time_slides(summary, shifts=(32,))

    def test_segment_conditioned_sensitivity_uses_event_file_only(self):
        result = build_time_slides(make_summary(), shifts=(32,))
        sensitivity = result["segment_conditioned_sensitivity"]
        self.assertEqual(sensitivity["event_source_file_gps_start"], 1000)
        self.assertEqual(sensitivity["event"]["H1_midrank_percentile"], 0.875)
        self.assertEqual(sensitivity["event"]["L1_midrank_percentile"], 0.875)
        self.assertEqual(
            sensitivity["event"]["coincidence_statistic_min_detector_percentile"],
            0.875,
        )
        self.assertEqual(sensitivity["background"]["pair_count"], 3)

    def test_segment_conditioned_sensitivity_rejects_event_outside_sources(self):
        summary = make_summary()
        summary["event_gps"] = 9000.0
        with self.assertRaises(ValueError):
            build_time_slides(summary, shifts=(32,))

    def test_per_record_psd_uses_within_record_ranks_as_primary(self):
        summary = make_summary()
        summary["method"] = {"psd_mode": "per-record"}
        summary["results"]["H1"]["event"]["peak_energy_raw"] = 5.0
        summary["results"]["L1"]["event"]["peak_energy_raw"] = 50.0
        for index, center in enumerate([5100.0, 5132.0, 5164.0, 5196.0]):
            summary["results"]["H1"]["control_windows"].append({
                "center_gps": center,
                "record_gps_start": 5000.0,
                "peak_energy_raw": float(100 + index),
            })
            summary["results"]["L1"]["control_windows"].append({
                "center_gps": center,
                "record_gps_start": 5000.0,
                "peak_energy_raw": float(1000 + index * 10),
            })

        result = build_time_slides(summary, shifts=(32,))
        self.assertEqual(result["method"]["ranking_scope"], "within-source-record")
        self.assertEqual(result["event"]["ranking_scope"], "within-source-record")
        self.assertEqual(result["event"]["H1_midrank_percentile"], 1.0)
        self.assertEqual(result["event"]["L1_midrank_percentile"], 1.0)
        self.assertEqual(result["event"]["coincidence_statistic_min_detector_percentile"], 1.0)
        self.assertEqual(result["background"]["ranking_scope"], "within-source-record")
        self.assertTrue(result["segment_conditioned_sensitivity"]["is_primary_ranking_for_input"])
        self.assertEqual(
            result["background"]["slide_coincidence_statistics"],
            [pair["coincidence_statistic"] for pair in result["background"]["pairs"]],
        )

    def test_per_record_background_summaries_are_separate_and_report_reuse(self):
        summary = make_summary()
        summary["method"] = {"psd_mode": "per-record"}
        for index, center in enumerate([5100.0, 5132.0, 5164.0, 5196.0]):
            summary["results"]["H1"]["control_windows"].append({
                "center_gps": center,
                "record_gps_start": 5000.0,
                "peak_energy_raw": float(100 + index),
            })
            summary["results"]["L1"]["control_windows"].append({
                "center_gps": center,
                "record_gps_start": 5000.0,
                "peak_energy_raw": float(1000 + index * 10),
            })

        result = build_time_slides(summary, shifts=(-32, 32))
        records = result["per_record_background_summaries"]["records"]
        self.assertEqual(set(records), {"1000", "5000"})
        self.assertTrue(records["1000"]["event_interval"])
        self.assertFalse(records["5000"]["event_interval"])
        self.assertEqual(records["1000"]["control_count_per_detector"], {"H1": 4, "L1": 4})
        self.assertEqual(records["5000"]["time_slide"]["pair_count"], 6)
        self.assertGreater(records["5000"]["time_slide"]["maximum_H1_window_reuse"], 1)
        self.assertIn("p95", records["5000"]["time_slide"]["joint_rank_distribution"])
        segment_pair_stats = [
            pair["coincidence_statistic"]
            for pair in result["background"]["pairs"]
            if pair["file_gps_start"] == 5000
        ]
        self.assertEqual(
            records["5000"]["time_slide"]["joint_rank_distribution"]["maximum"],
            max(segment_pair_stats),
        )
        self.assertEqual(
            records["5000"]["time_slide"]["joint_rank_distribution"]["count"],
            len(segment_pair_stats),
        )

    def test_output_provenance_is_input_agnostic(self):
        result = build_time_slides(make_summary(), shifts=(32,), experiment_label="EXP-010")
        self.assertEqual(result["experiment"], "EXP-010")
        self.assertEqual(result["status"], "computed_from_input_control_peak_records")
        self.assertIn("EXP-010", result["title"])

    def test_window_reuse_is_reported(self):
        result = build_time_slides(make_summary(), shifts=(-32, 32))
        background = result["background"]
        self.assertGreater(background["maximum_H1_window_reuse"], 1)
        self.assertGreater(background["maximum_L1_window_reuse"], 1)
        self.assertLess(background["unique_H1_windows_used"], background["pair_count"])


if __name__ == "__main__":
    unittest.main()
