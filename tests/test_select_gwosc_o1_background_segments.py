import unittest

from scripts.select_gwosc_o1_background_segments import select_candidates


def record(detector, start, duty=100.0, *, duration=4096, rate=4096, fmt="hdf5"):
    return {
        "detector": detector,
        "GPSstart": start,
        "duration": duration,
        "sampling_rate": rate,
        "format": fmt,
        "duty_cycle": duty,
        "url": f"https://example.invalid/{detector}-{start}.hdf5",
    }


def payload(records):
    return {"dataset": "O1", "strain": records}


class CandidateSelectionTests(unittest.TestCase):
    def test_only_exact_matched_h1_l1_intervals_are_selected(self):
        starts = [1126220000, 1126230000, 1126240000]
        h1 = [record("H1", start) for start in starts]
        l1 = [record("L1", start) for start in starts[:2]]
        result = select_candidates(
            payload(h1), payload(l1), existing_starts=(), max_selected=6
        )
        self.assertEqual(result["counts"]["matched_intervals"], 2)
        self.assertEqual(
            {item["gps_start"] for item in result["selected_pairs"]},
            set(starts[:2]),
        )

    def test_existing_interval_overlap_is_excluded(self):
        h1 = [record("H1", 2000), record("H1", 6000)]
        l1 = [record("L1", 2000), record("L1", 6000)]
        result = select_candidates(
            payload(h1), payload(l1), existing_starts=(1000,), max_selected=6
        )
        self.assertEqual(
            [item["gps_start"] for item in result["selected_pairs"]],
            [6000],
        )

    def test_minimum_detector_duty_cycle_threshold_is_applied(self):
        h1 = [record("H1", 1126220000, 99), record("H1", 1126230000, 100)]
        l1 = [record("L1", 1126220000, 89), record("L1", 1126230000, 95)]
        result = select_candidates(
            payload(h1), payload(l1), existing_starts=(), min_duty_cycle=90
        )
        self.assertEqual(
            [item["gps_start"] for item in result["selected_pairs"]],
            [1126230000],
        )
        self.assertEqual(
            result["selected_pairs"][0]["minimum_detector_duty_cycle_percent"],
            95,
        )
        screened = {
            item["gps_start"]: item
            for item in result["matched_interval_screen"]
        }
        self.assertIn(
            "minimum_detector_duty_cycle_below_threshold",
            screened[1126220000]["exclusion_reasons"],
        )

    def test_wrong_duration_rate_and_format_are_rejected(self):
        h1 = [
            record("H1", 1126220000, duration=32),
            record("H1", 1126230000, rate=16384),
            record("H1", 1126240000, fmt="gwf"),
        ]
        l1 = [
            record("L1", 1126220000, duration=32),
            record("L1", 1126230000, rate=16384),
            record("L1", 1126240000, fmt="gwf"),
        ]
        result = select_candidates(
            payload(h1), payload(l1), existing_starts=()
        )
        self.assertEqual(result["counts"]["H1_eligible_files"], 0)
        self.assertEqual(result["counts"]["L1_eligible_files"], 0)
        self.assertEqual(result["selected_pairs"], [])

    def test_duplicate_detector_file_start_is_rejected(self):
        h1 = [record("H1", 1126220000), record("H1", 1126220000)]
        l1 = [record("L1", 1126220000)]
        with self.assertRaises(ValueError):
            select_candidates(payload(h1), payload(l1), existing_starts=())

    def test_farthest_point_selection_is_deterministic(self):
        starts = [1126220000, 1126230000, 1126240000, 1126270000, 1126290000]
        h1 = [record("H1", start) for start in starts]
        l1 = [record("L1", start) for start in starts]
        first = select_candidates(
            payload(h1), payload(l1), existing_starts=(), max_selected=3
        )
        second = select_candidates(
            payload(h1), payload(l1), existing_starts=(), max_selected=3
        )
        self.assertEqual(first["selected_pairs"], second["selected_pairs"])
        self.assertEqual(len(first["selected_pairs"]), 3)

    def test_archive_endpoints_match_requested_interval(self):
        h1 = payload([record("H1", 1126220000)])
        l1 = payload([record("L1", 1126220000)])
        result = select_candidates(
            h1,
            l1,
            existing_starts=(),
            archive_interval_gps=(1126051217, 1137254417),
        )
        self.assertEqual(
            result["source"]["archive_endpoints"][0],
            "https://gwosc.org/archive/links/O1/H1/1126051217/1137254417/json/",
        )
        self.assertEqual(
            result["source"]["archive_endpoints"][1],
            "https://gwosc.org/archive/links/O1/L1/1126051217/1137254417/json/",
        )

    def test_invalid_selection_parameters_are_rejected(self):
        h1 = payload([record("H1", 1126220000)])
        l1 = payload([record("L1", 1126220000)])
        with self.assertRaises(ValueError):
            select_candidates(h1, l1, max_selected=0)
        with self.assertRaises(ValueError):
            select_candidates(h1, l1, min_duty_cycle=101)
        with self.assertRaises(ValueError):
            select_candidates(h1, l1, archive_interval_gps=(200, 100))


if __name__ == "__main__":
    unittest.main()
