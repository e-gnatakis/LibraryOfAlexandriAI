"""Tests for the post-run EXP-019 artifact comparator."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from compare_exp019_results import compare_results  # noqa: E402

BANDS = ("20-300Hz", "178-180Hz", "54-55Hz")


def fixture(correlation_offset=0.0):
    windows = []
    for index in range(2):
        row = {
            "window_id": f"w-{index}",
            "record_gps_start": 1000,
            "center_gps": 1000.5 + index,
            "CW_injection_stratum": "clear",
            "lag_search_performed": False,
            "H1_qmap_sha256": f"{index:064x}",
            "L1_qmap_sha256": f"{index+2:064x}",
            "zero_lag_correlations": {band: 0.5 + correlation_offset for band in BANDS},
        }
        windows.append(row)
    record = {
        "record_gps_start": 1000,
        "primary_record_maximum": 0.5 + correlation_offset,
        "primary_exceedance": False,
        "band_record_maxima": {
            band: {"maximum": 0.5 + correlation_offset} for band in BANDS
        },
    }
    return {
        "window_results": windows,
        "record_results": [record],
        "source_provenance": {
            "1000": {
                "H1": {"sha256": "a" * 64},
                "L1": {"sha256": "b" * 64},
            }
        },
        "sampling_design": {"selection_seed_hex": "seed"},
        "primary_endpoint": {
            "sample_record_exceedances": 0,
            "exact_finite_population_interval_95": {"population_successes_interval": [0, 1]},
        },
    }


class Exp019ArtifactComparatorTests(unittest.TestCase):
    def test_exact_artifacts_are_classified_as_exact_match(self):
        baseline = fixture()
        independent = fixture()
        report = compare_results(baseline, independent)
        self.assertEqual("exact_full_sample_match", report["status"])
        self.assertTrue(report["invariants"]["all_qmaps_exact"])

    def test_exact_qmaps_with_scalar_difference_are_not_called_exact(self):
        baseline = fixture()
        independent = fixture(correlation_offset=1e-15)
        report = compare_results(baseline, independent)
        self.assertEqual("exact_qmaps_scalar_difference", report["status"])
        self.assertTrue(report["invariants"]["all_qmaps_exact"])
        self.assertGreater(report["band_correlations"]["20-300Hz"]["maximum_absolute_difference"], 0)

    def test_signed_zero_and_large_differences_are_never_called_roundoff(self):
        for left, right in ((-0.0, 0.0), (-1.0, 1.0)):
            a, b = fixture(), fixture()
            for data, x in ((a, left), (b, right)):
                data["window_results"][0]["zero_lag_correlations"][BANDS[0]] = x
            report = compare_results(a, b)
            self.assertEqual(report["status"], "exact_qmaps_scalar_difference")
            self.assertEqual(report["band_correlations"][BANDS[0]]["non_equal"], 1)

    def test_incomplete_or_ambiguous_samples_fail_closed(self):
        for bad in (None, float("nan"), float("inf"), True, 2):
            a = fixture()
            a["window_results"][0]["zero_lag_correlations"][BANDS[0]] = bad
            with self.assertRaises(ValueError):
                compare_results(a, a)
        for key in ("window_results", "record_results"):
            a = fixture()
            a[key].append(a[key][0])
            with self.assertRaises(ValueError):
                compare_results(a, a)
            a[key] = []
            with self.assertRaises(ValueError):
                compare_results(a, a)
        a = fixture()
        del a["window_results"][0]["center_gps"]
        with self.assertRaises(ValueError):
            compare_results(a, a)

    def test_qmap_hash_mismatch_is_a_full_sample_mismatch(self):
        baseline = fixture()
        independent = fixture()
        independent["window_results"][0]["H1_qmap_sha256"] = "f" * 64
        report = compare_results(baseline, independent)
        self.assertEqual("full_sample_mismatch", report["status"])

    def test_source_hash_mismatch_is_a_full_sample_mismatch(self):
        baseline = fixture()
        independent = fixture()
        independent["source_provenance"]["1000"]["L1"]["sha256"] = "c" * 64
        report = compare_results(baseline, independent)
        self.assertEqual("full_sample_mismatch", report["status"])


if __name__ == "__main__":
    unittest.main()
