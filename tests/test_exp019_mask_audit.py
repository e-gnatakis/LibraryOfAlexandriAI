"""Unit tests for the independent EXP-019 mask-audit primitives."""
import unittest

from scripts.exp019_mask_audit import (
    candidate_grid,
    classify_injection_window,
    independent_dq_window_valid,
    select_evenly_spaced_92,
)


class Exp019MaskAuditTests(unittest.TestCase):
    def test_candidate_grid_is_frozen_128_by_32_seconds(self):
        rows = candidate_grid(1126080512)
        self.assertEqual(len(rows), 128)
        self.assertEqual(rows[0], (0, 1126080528.0, False))
        self.assertEqual(rows[-1], (127, 1126084592.0, False))

    def test_dq_validity_requires_all_three_flags_for_entire_context(self):
        names = ["DATA", "CBC_CAT1", "CBC_CAT2"]
        masks = [0b111] * 16
        strain = [0.0] * (16 * 4096)
        kwargs = dict(
            gps_start=1000.0, sample_rate=4096, center_gps=1008.0,
            dq_names=names, dq_masks=masks, strain_values=strain,
        )
        self.assertTrue(independent_dq_window_valid(**kwargs))
        masks[7] = 0b011
        self.assertFalse(independent_dq_window_valid(**kwargs))

    def test_nonfinite_strain_invalidates_window(self):
        names = ["DATA", "CBC_CAT1", "CBC_CAT2"]
        masks = [0b111] * 16
        strain = [0.0] * (16 * 4096)
        strain[8 * 4096] = float("nan")
        self.assertFalse(independent_dq_window_valid(
            gps_start=1000.0, sample_rate=4096, center_gps=1008.0,
            dq_names=names, dq_masks=masks, strain_values=strain,
        ))

    def test_quantile_selection_returns_exactly_92_ordered_centres(self):
        centres = [1000.0 + 32.0 * i for i in range(128)]
        selected = select_evenly_spaced_92(centres)
        self.assertEqual(len(selected), 92)
        self.assertEqual(selected[0], centres[0])
        self.assertEqual(selected[-1], centres[-1])
        self.assertEqual(selected, sorted(selected))

    def test_injection_states_are_absent_present_and_mixed(self):
        names = ["NO_CW_HW_INJ", "NO_CBC_HW_INJ"]
        masks = [0b01] * 8 + [0b00] * 8
        result = classify_injection_window(
            gps_start=1000.0, center_gps=1008.0,
            injection_names=names, injection_masks=masks,
        )
        self.assertEqual(result["status"], "mixed")
        self.assertEqual(result["flags"]["NO_CW_HW_INJ"]["state"], "mixed")
        self.assertEqual(result["flags"]["NO_CBC_HW_INJ"]["state"], "present")


if __name__ == "__main__":
    unittest.main()
