import json
from pathlib import Path
import tempfile,unittest,sys,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import source_impact as f
from hashlib import sha256
FIXTURE=ROOT/"examples/source-impact/frozen-targets.json"
PIN="e4898a1aae73d9f26a7296a1a376c9e8c53c38ba2268f4212f318cba0f27c6c2"
class SourceImpactTest(unittest.TestCase):
    def setUp(self):
        raw=FIXTURE.read_bytes();self.assertEqual(sha256(raw).hexdigest(),PIN);self.fixture=json.loads(raw)
        self.data=f.snapshot()
    def test_exact_frozen_expected_real_cases(self):
        for c in self.fixture["cases"]:
            with self.subTest(case=c["value"]):
                r=f.query(self.data,c["kind"],c["value"],c["hops"])
                self.assertEqual(r["source_sha256"],self.fixture["source_snapshot"])
                self.assertEqual(r["status"],"found")
                self.assertEqual([x["claim_entity_id"] for x in r["claims"]],c["claims"])
                self.assertEqual([e["id"] for e in r["relations"]],c["edges"])
                self.assertEqual(["|".join(e[k] for k in ("subject","predicate","object")) for e in r["relations"]],c["directions"])
                if "evidence" in c:self.assertEqual([x["evidence_id"] for x in r["direct_matches"]["evidence"]],c["evidence"])
                if "discovery_statuses" in c:self.assertEqual([x["discovery"]["assessment"]["details"]["comparison_status"] for x in r["claims"]],c["discovery_statuses"])
                self.assertFalse(r["relation_inference_performed"]);self.assertFalse(r["canonical_promotion_authorized"])
    def test_unknown_exact_match_and_bounds(self):
        for kind,value in self.fixture["unknown"]:
            r=f.query(self.data,kind,value)
            self.assertEqual(r["status"],"no_exact_match");self.assertEqual(r["nodes"],[]);self.assertEqual(r["claims"],[])
        r=f.query(self.data,"entity","artifact-exp019-replay",1,1)
        self.assertEqual(r["status"],"truncated");self.assertFalse(r["complete_within_bounds"]);self.assertEqual(len(r["relations"]),1)
        self.assertEqual(r["relations"][0]["id"],"rel-exp019-correlations-result")
        for args in (("bad","x",1,1),("url","javascript:alert(1)",1,1),("entity","x",5,1),("entity","x",1,501)):
            with self.assertRaises(ValueError):f.query(self.data,*args)
    def test_changed_registry_fails_closed_even_valid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            for name in f.PINS:shutil.copyfile(ROOT/"registry"/name,d/name)
            for name,change in (("relations.json",lambda doc:doc["relations"][0].update(notes="Altered valid JSON")),
                                ("discoveries.json",lambda doc:doc["discoveries"][0].update(claim="Altered claim")),
                                ("verification-records.json",lambda doc:doc["verification_records"].append({}))):
                raw=(d/name).read_bytes();doc=json.loads(raw);change(doc);(d/name).write_text(json.dumps(doc))
                with self.assertRaisesRegex(ValueError,"reviewed source snapshot mismatch"):f.snapshot(d)
                (d/name).write_bytes(raw)
            (d/"entities.json").unlink()
            with self.assertRaises((OSError,ValueError)):f.snapshot(d)
if __name__=="__main__":unittest.main()
