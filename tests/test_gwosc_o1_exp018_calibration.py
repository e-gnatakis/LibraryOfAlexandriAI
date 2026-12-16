from __future__ import annotations
import json,unittest
from pathlib import Path
from scripts.select_gwosc_o1_exp018_calibration import EXPECTED_STARTS,PREVIOUS_STARTS,SAMPLE_SIZE,SEED,select_records
from scripts.prepare_gw150914_exp018_calibration import exact_hypergeometric_interval,hypergeometric_cdf,hypergeometric_sf_ge
ROOT=Path(__file__).resolve().parents[1]
class Exp018SelectionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  candidate_path=ROOT/"data/exp018/exp006-fullrun-candidates.json"
  if not candidate_path.exists(): raise unittest.SkipTest("EXP-006 candidate artifact is retrieved only by the dedicated EXP-018 workflow")
  cls.candidate=json.loads(candidate_path.read_text())
  cls.lock=json.loads((ROOT/"data/exp018/selection-manifest-lock.json").read_text())
  cls.generated=select_records(cls.candidate)
 def test_selection_reproduces_frozen_lock(self):
  g=self.generated;m=self.lock
  self.assertEqual(g["selection_seed_hex"],m["selection_seed_hex"])
  self.assertEqual(g["candidate_source_json_sha256"],m["candidate_source_json_sha256"])
  self.assertEqual(g["candidate_frame"]["eligible_non_overlapping_records"],m["candidate_frame_size"])
  self.assertEqual([r["gps_start"] for r in g["selected_records"]],m["selected_gps_starts"])
  self.assertEqual(g["candidate_frame"]["population_records_per_gps_stratum"],m["population_records_per_gps_stratum"])
  self.assertEqual(g["candidate_frame"]["sample_records_per_gps_stratum"],m["sample_records_per_gps_stratum"])
 def test_sample_is_unique_and_excludes_prior_records(self):
  starts=self.lock["selected_gps_starts"]
  self.assertEqual(len(starts),SAMPLE_SIZE);self.assertEqual(len(set(starts)),SAMPLE_SIZE)
  self.assertFalse(set(starts)&set(PREVIOUS_STARTS));self.assertEqual(tuple(starts),EXPECTED_STARTS)
 def test_selected_records_do_not_overlap(self):
  starts=sorted(self.lock["selected_gps_starts"])
  self.assertTrue(all(b-a>=4096 for a,b in zip(starts,starts[1:])))
 def test_frame_and_time_coverage(self):
  m=self.lock
  self.assertEqual(m["candidate_frame_size"],746)
  self.assertEqual(sum(m["population_records_per_gps_stratum"]),746)
  self.assertEqual(sum(m["sample_records_per_gps_stratum"]),100)
  self.assertTrue(all(v>0 for v in m["sample_records_per_gps_stratum"]))
  self.assertEqual(self.generated["candidate_frame"]["minimum_adjacent_frame_start_gap_seconds"],4096)
 def test_selection_manifest_matches_final_preflight_control_count(self):
  contract=self.generated["analysis_contract"]
  self.assertEqual(contract["requested_max_controls_per_record"],96)
  self.assertEqual(contract["fixed_controls_per_record"],92)
  self.assertIn("outcome-blind eligibility preflight",contract["control_count_rule"])
  self.assertIn("92 controls per record",contract["primary_statistic"])
 def test_seed_is_frozen_256_bit_hex(self):
  self.assertEqual(self.lock["selection_seed_hex"],SEED);self.assertEqual(len(SEED),64);int(SEED,16)
class ExactHypergeometricTests(unittest.TestCase):
 def test_zero_exceedance_interval(self):
  r=exact_hypergeometric_interval(746,100,0,.95)
  self.assertEqual(r["population_successes_interval"],[0,25])
  self.assertAlmostEqual(r["population_proportion_interval"][1],25/746)
 def test_distribution_endpoints(self):
  self.assertAlmostEqual(hypergeometric_cdf(0,10,0,4),1)
  self.assertAlmostEqual(hypergeometric_sf_ge(1,10,0,4),0)
  self.assertAlmostEqual(hypergeometric_cdf(4,10,10,4),1)
  self.assertAlmostEqual(hypergeometric_sf_ge(4,10,10,4),1)
 def test_interval_contains_compatible_count(self):
  lo,hi=exact_hypergeometric_interval(100,20,4)["population_successes_interval"]
  self.assertLessEqual(lo,20);self.assertGreaterEqual(hi,20);self.assertLessEqual(lo,hi)
 def test_invalid_counts_rejected(self):
  with self.assertRaises(ValueError):exact_hypergeometric_interval(10,11,0)
  with self.assertRaises(ValueError):exact_hypergeometric_interval(10,5,6)
if __name__=="__main__":unittest.main()
