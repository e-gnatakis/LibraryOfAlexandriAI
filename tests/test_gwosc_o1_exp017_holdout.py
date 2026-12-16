import unittest

from scripts.select_gwosc_o1_exp017_holdout import (
    EXPECTED_STARTS,
    PREVIOUS_STARTS,
    RECORD_SECONDS,
    rank_hash,
)


class Exp017FrozenSelectionTests(unittest.TestCase):
    def test_frozen_selection_has_ten_unique_records(self):
        self.assertEqual(len(EXPECTED_STARTS), 10)
        self.assertEqual(len(set(EXPECTED_STARTS)), 10)

    def test_holdout_excludes_all_previously_analyzed_records(self):
        self.assertTrue(set(EXPECTED_STARTS).isdisjoint(PREVIOUS_STARTS))

    def test_all_selected_records_are_non_overlapping(self):
        starts = list(PREVIOUS_STARTS) + list(EXPECTED_STARTS)
        for index, start in enumerate(starts):
            for other in starts[index + 1:]:
                self.assertGreaterEqual(abs(start - other), RECORD_SECONDS)

    def test_selection_rank_is_deterministic(self):
        self.assertEqual(
            rank_hash(1126649856),
            "00fb17118843dbe1967e4372007f90c5081d9d583160791c69ce4337c43ad383",
        )
        self.assertEqual(
            rank_hash(1136275456),
            "0057b786a47cb80c8ee72b8771a878e983e34d07b811f0eb90c3cfa76e037c79",
        )


if __name__ == "__main__":
    unittest.main()
