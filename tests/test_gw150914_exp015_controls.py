import unittest

from scripts.prepare_gw150914_exp015_controls import (
    build_selection_manifest,
    classify_injection_flags,
    select_evenly_spaced_centres,
)


class Exp015ControlSelectionTests(unittest.TestCase):
    def test_selects_exactly_sixteen_evenly_spaced_sorted_centres(self):
        result = select_evenly_spaced_centres(list(range(128)), 16)
        self.assertEqual(len(result), 16)
        self.assertEqual(result[0], {"eligible_index": 0, "center_gps": 0.0})
        self.assertEqual(result[-1], {"eligible_index": 127, "center_gps": 127.0})
        self.assertEqual(len({item["eligible_index"] for item in result}), 16)

    def test_selection_is_independent_of_input_order(self):
        first = select_evenly_spaced_centres([10, 2, 8, 4], 3)
        second = select_evenly_spaced_centres([4, 8, 2, 10], 3)
        self.assertEqual(first, second)
        self.assertEqual([item["center_gps"] for item in first], [2.0, 8.0, 10.0])

    def test_rejects_too_few_duplicate_or_nonfinite_centres(self):
        with self.assertRaisesRegex(ValueError, "at least"):
            select_evenly_spaced_centres([1, 2], 3)
        with self.assertRaisesRegex(ValueError, "unique"):
            select_evenly_spaced_centres([1, 1, 2], 2)
        with self.assertRaisesRegex(ValueError, "finite"):
            select_evenly_spaced_centres([1, float("nan")], 2)

    def test_injection_absence_flag_set_means_condition_absent(self):
        record = {
            "gps_start": 1000,
            "inj_names": ["NO_CW_HW_INJ", "NO_BURST_HW_INJ"],
            "inj_mask": [3] * 64,
        }
        result = classify_injection_flags(record, 1032)
        self.assertEqual(result["status"], "absent")
        self.assertEqual(result["flags"]["NO_CW_HW_INJ"]["set_seconds"], 8)

    def test_unset_absence_flag_means_injection_condition_present(self):
        record = {
            "gps_start": 1000,
            "inj_names": ["NO_CW_HW_INJ"],
            "inj_mask": [0] * 64,
        }
        result = classify_injection_flags(record, 1032)
        self.assertEqual(result["status"], "present")

    def test_mixed_mask_is_not_forced_into_present_or_absent(self):
        masks = [1] * 64
        masks[28] = 0
        record = {
            "gps_start": 1000,
            "inj_names": ["NO_CW_HW_INJ"],
            "inj_mask": masks,
        }
        result = classify_injection_flags(record, 1032)
        self.assertEqual(result["status"], "mixed")

    def test_missing_or_unaligned_mask_is_unknown(self):
        missing = classify_injection_flags({"gps_start": 1000}, 1032)
        self.assertEqual(missing["status"], "unknown")
        outside = classify_injection_flags(
            {"gps_start": 1000, "inj_names": ["NO_CW_HW_INJ"], "inj_mask": [1] * 8},
            1032,
        )
        self.assertEqual(outside["status"], "unknown")

    def test_manifest_has_exact_total_and_preserves_record_order(self):
        records = []
        for start in (2000, 1000):
            records.append({
                "gps_start": start,
                "eligible_common_centres_gps": [start + x for x in range(32, 160, 1)],
                "detectors": {
                    "H1": {"gps_start": start, "inj_names": ["NO_CW_HW_INJ"], "inj_mask": [1] * 4096},
                    "L1": {"gps_start": start, "inj_names": ["NO_CW_HW_INJ"], "inj_mask": [0] * 4096},
                },
            })
        result = build_selection_manifest(records, 16)
        self.assertEqual(result["paired_control_window_count"], 32)
        self.assertEqual([item["record_gps_start"] for item in result["records"]], [1000.0, 2000.0])
        self.assertEqual(result["records"][0]["injection_by_detector"]["H1"][0]["status"], "absent")
        self.assertEqual(result["records"][0]["injection_by_detector"]["L1"][0]["status"], "present")

    def test_full_census_returns_every_eligible_centre_in_gps_order(self):
        result = select_evenly_spaced_centres([5, 1, 4, 2, 3], None)
        self.assertEqual(
            result,
            [
                {"eligible_index": 0, "center_gps": 1.0},
                {"eligible_index": 1, "center_gps": 2.0},
                {"eligible_index": 2, "center_gps": 3.0},
                {"eligible_index": 3, "center_gps": 4.0},
                {"eligible_index": 4, "center_gps": 5.0},
            ],
        )

    def test_full_census_manifest_count_equals_eligible_total(self):
        records = [{
            "gps_start": 1000,
            "eligible_common_centres_gps": [1032, 1033, 1034],
            "detectors": {
                "H1": {"gps_start": 1000, "inj_names": ["NO_CW_HW_INJ"], "inj_mask": [1] * 4096},
                "L1": {"gps_start": 1000, "inj_names": ["NO_CW_HW_INJ"], "inj_mask": [0] * 4096},
            },
        }]
        result = build_selection_manifest(records, None, experiment="EXP-016")
        self.assertEqual(result["experiment"], "EXP-016")
        self.assertEqual(result["paired_control_window_count"], 3)
        self.assertEqual(result["records"][0]["selected_center_count"], 3)

    def test_manifest_rejects_duplicate_source_records(self):
        record = {"gps_start": 1000, "eligible_common_centres_gps": list(range(32))}
        with self.assertRaisesRegex(ValueError, "unique"):
            build_selection_manifest([record, record], 16)


if __name__ == "__main__":
    unittest.main()
