"""Cross-check the independent EXP-019 audit primitives against frozen production semantics.

These tests do not make the runtime audit depend on the production helpers. They
ensure that the independent implementation has not drifted from the protocol
being independently checked.
"""
import random
import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:
    raise unittest.SkipTest("NumPy-dependent parity suite runs in the dedicated WP-D workflow") from exc

from scripts.analyze_gw150914_background import window_is_valid
from scripts.exp019_mask_audit import (
    classify_injection_window,
    independent_dq_window_valid,
)
from scripts.prepare_gw150914_exp015_controls import classify_injection_flags


class Exp019MaskAuditParityTests(unittest.TestCase):
    def test_dq_and_finite_sample_logic_matches_production_on_deterministic_fixtures(self):
        rng = random.Random(19018)
        names = ["CBC_CAT2", "DATA", "CBC_CAT1", "OTHER"]
        gps_start = 1_000_000_000.0
        sample_rate = 4096
        centres = [gps_start + 16.0 + 32.0 * i for i in range(8)]

        for case in range(100):
            masks = np.full(4096, 0b111, dtype=np.uint32)
            if case % 3 == 0:
                masks[rng.randrange(4096)] &= np.uint32(~(1 << rng.randrange(3)) & 0xFFFFFFFF)
            values = np.zeros(4096 * sample_rate, dtype=np.float64)
            if case % 4 == 0:
                centre = centres[case % len(centres)]
                index = int(round((centre - gps_start) * sample_rate))
                values[index - 4 * sample_rate + (case % (8 * sample_rate))] = np.nan
            nonfinite_prefix = np.concatenate((
                np.zeros(1, dtype=np.int64),
                np.cumsum(~np.isfinite(values), dtype=np.int64),
            ))

            record = {
                "gps_start": gps_start,
                "sample_rate_hz": sample_rate,
                "values": values,
                "metadata": {
                    "quality": {
                        "dq_names": names,
                        "dq_mask": masks,
                    }
                },
            }

            for centre in centres:
                production = window_is_valid(record, centre)
                independent = independent_dq_window_valid(
                    gps_start=gps_start,
                    sample_rate=sample_rate,
                    center_gps=centre,
                    dq_names=names,
                    dq_masks=masks,
                    strain_values=values,
                    nonfinite_prefix=nonfinite_prefix,
                )
                self.assertEqual(independent, production, f"case={case}, centre={centre}")

    def test_all_injection_flags_match_production_classification(self):
        names = ["NO_CW_HW_INJ", "NO_CBC_HW_INJ", "NO_BURST_HW_INJ", "HAS_OTHER"]
        masks = [0b1111] * 8 + [0b1110] * 4 + [0b1101] * 4
        gps_start = 2000.0
        centre = 2008.0
        production_record = {
            "gps_start": gps_start,
            "inj_names": names,
            "inj_mask": masks,
        }
        production = classify_injection_flags(production_record, centre)
        independent = classify_injection_window(
            gps_start=gps_start,
            center_gps=centre,
            injection_names=names,
            injection_masks=masks,
        )
        self.assertEqual(independent["status"], production["status"])
        self.assertEqual(independent["flags"], production["flags"])

    def test_injection_classification_is_invariant_to_flag_name_order(self):
        names = ["NO_CW_HW_INJ", "NO_CBC_HW_INJ"]
        masks = [0b01] * 16
        baseline = classify_injection_window(
            gps_start=3000.0, center_gps=3008.0,
            injection_names=names, injection_masks=masks,
        )
        reordered = classify_injection_window(
            gps_start=3000.0, center_gps=3008.0,
            injection_names=list(reversed(names)),
            injection_masks=[0b10] * 16,
        )
        self.assertEqual(baseline["status"], reordered["status"])
        self.assertEqual(baseline["flags"], reordered["flags"])


if __name__ == "__main__":
    unittest.main()
