import json
from pathlib import Path
import tempfile,unittest,sys,shutil
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import claim_comparison as f
FIXTURE=ROOT/"examples/claim-comparison/frozen-targets.json"
PIN="685199fd1b4f87f2c0a119aed2528d27b1182fd4b67e22599c3117a092ed73ed"
class ClaimComparisonTest(unittest.TestCase):
    def setUp(self):
        raw=FIXTURE.read_bytes();self.assertEqual(sha256(raw).hexdigest(),PIN);self.fixture=json.loads(raw);self.data=f.snapshot()
    def test_exact_frozen_comparisons(self):
        for c in self.fixture["cases"]:
            with self.subTest(select=c["select"]):
                r=f.compare(self.data,c["select"]);self.assertEqual(r["archive_summary_sha256"],self.fixture["archive_pins"])
                self.assertEqual(r["query"]["claim_ids"],c["claim_ids"])
                self.assertEqual([x["discovery"]["assessment"]["formal_verification"] for x in r["claims"]],c["formal"])
                self.assertEqual([x["discovery"]["assessment"]["independent_reproduction"] for x in r["claims"]],c["reproduction"])
                for key,expected,status in (("staged_exact_target","staged_exact_statuses","recorded_status"),("staged_topic_only","staged_topic_statuses","recorded_status"),("auxiliary_archived_cases","auxiliary_statuses","status")):
                    self.assertEqual([[x[status] for x in row[key]] for row in r["claims"]],c[expected])
                actual=[{"shared_urls":[x["url"] for x in pair["shared_exact_evidence_urls"]],
                      **{d:[[e["id"] for e in p["relations"]] for p in pair[d]["paths"]] for d in ("forward","reverse")}} for pair in r["pairs"]]
                self.assertEqual(actual,c["pairs"]);self.assertFalse(r["scientific_comparability_assessed"]);self.assertFalse(r["archive_replayed"])
                self.assertFalse(r["canonical_promotion_authorized"])
    def test_invalid_claims_and_bounded_path_expansion(self):
        for c in self.fixture["unknown_or_duplicate"]:
            with self.assertRaises(ValueError):f.compare(self.data,c)
        ids=["claim-exp019-qmaps","claim-exp019-correlations"]
        r=f.compare(self.data,ids,max_expansions=1)
        self.assertEqual(r["pairs"][0]["forward"]["status"],"truncated")
        self.assertEqual(r["pairs"][0]["reverse"]["status"],"truncated")
        with self.assertRaises(ValueError):f.compare(self.data,ids,hops=5)
        with self.assertRaises(ValueError):f.compare(self.data,ids,max_paths=11)
    def test_tampered_archived_summary_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);(d/"registry").mkdir();(d/"web").mkdir()
            for name in f.source_impact.PINS:shutil.copyfile(ROOT/"registry"/name,d/"registry"/name)
            for name in f.ARCHIVES:shutil.copyfile(ROOT/name,d/name)
            for name in f.ARCHIVES:
                raw=(d/name).read_bytes();doc=json.loads(raw);doc["canonical_promotion_authorized"]=True;(d/name).write_text(json.dumps(doc))
                with self.assertRaisesRegex(ValueError,"evidence pin mismatch"):f.snapshot(d)
                (d/name).write_bytes(raw)
            (d/"web/evidence-review.json").unlink()
            with self.assertRaises((ValueError,OSError)):f.snapshot(d)
if __name__=="__main__":unittest.main()
