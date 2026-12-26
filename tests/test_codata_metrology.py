import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import codata_metrology as f
import candidate_intake as i
class MetrologyTest(unittest.TestCase):
    def test_exact_frozen_rounding_oracle(self):
        raw=(ROOT/f.BASE/"result.json").read_bytes()
        self.assertEqual(i.digest(raw),"20c6d27b1492a29ecb4944c04d0a733d192851b85548e597094874421ccfdfd8")
        self.assertEqual(raw,i.encode(f.calculate()));d=json.loads(raw);a=d["exact_arithmetic"]
        self.assertEqual(a["central_ratio"],"167262192595000/91093837139")
        self.assertTrue(a["expected_overlap"]);self.assertFalse(a["expected_negative_overlap"])
        self.assertFalse(d["measurement_uncertainty_propagated"]);self.assertFalse(d["correlation_used"]);self.assertFalse(d["canonical_promotion_authorized"])
        self.assertEqual([r["standard_uncertainty"] for r in d["published_rows"]],["2.8e-40","5.2e-37","0.000000032"])
    def test_candidate_remains_unreviewed(self):
        raw=(ROOT/f.BASE/"candidate-queue.json").read_bytes()
        self.assertEqual(i.digest(raw),"df86dd2f88659e7ec077e5f0bc789aa9cd350e9ac6f248a5a197c65d51b0c896")
        self.assertEqual(raw,i.encode(i.queue([(ROOT/f.BASE/"candidate.json").read_bytes()])))
        row=json.loads(raw)["rows"][0]
        self.assertEqual(row["review_status"],"UNREVIEWED");self.assertFalse(row["license_independently_verified"])
        self.assertEqual(row["calculation"]["state"],"NOT_PERFORMED")
    def test_units_value_or_source_drift_rejected(self):
        original=f.facts()
        for change in (lambda d:d["rows"][0].update(unit="g"),lambda d:d["rows"][2].update(value="1836.152674426")):
            d=json.loads(json.dumps(original));change(d)
            with patch.object(f,"facts",return_value=d):
                with self.assertRaises(ValueError):f.calculate()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"source.txt";p.write_text("2022 CODATA adjustment")
            with self.assertRaisesRegex(ValueError,"source bytes differ"):f.verify_source(p)
if __name__=="__main__":unittest.main()
