import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_sophie_germain as f
import claim_research_packet as p
PIN="f9f09ecec43634c6f03e0a7550100996e5f96837cf6ffcba6e5f25975260a5d7"
class FormalDemoTest(unittest.TestCase):
    def test_exact_hand_derived_maps_witness_and_nonproof(self):
        raw=(ROOT/f.REPORT).read_bytes()
        self.assertEqual(p.digest(raw),PIN)
        self.assertEqual(raw,f.archive())
        doc=json.loads(raw);identity,negative,resource=doc["cases"]
        self.assertEqual(identity["left_terms"],identity["right_terms"])
        self.assertEqual(identity["difference_terms"],[])
        self.assertTrue(identity["identity_established"])
        self.assertFalse(negative["identity_established"])
        self.assertEqual(negative["counterexample"]["left"],{"num":4,"den":1})
        self.assertEqual(negative["counterexample"]["right"],{"num":6,"den":1})
        self.assertEqual(negative["counterexample"]["assignment"],{"x":{"num":0,"den":1},"y":{"num":1,"den":1}})
        self.assertFalse(resource["certificate_issued"])
        self.assertEqual(resource["resource_limit"],"degree_limit")
        self.assertFalse(doc["actual_axiom_replayed_by_export"])
        self.assertFalse(doc["canonical_promotion_authorized"])
        self.assertEqual(doc["canonical_records"],0)

    def test_repinned_modified_demonstration_and_wrong_backend(self):
        original=(ROOT/f.REPORT).read_bytes();checked=f.checked
        for change in (lambda d:d["cases"][1].update(identity_established=True),
                       lambda d:d["cases"][2].update(certificate_issued=True),
                       lambda d:d.update(canonical_promotion_authorized=True)):
            doc=json.loads(original);change(doc);raw=p.encode(doc)
            def altered(root,path,pin):
                if path==f.REPORT:return raw
                return checked(root,path,pin)
            with patch.object(f,"checked",side_effect=altered),patch.object(f,"replay") as replay:
                with self.assertRaisesRegex(ValueError,"differs from reviewed local archive"):
                    f.verify(p.digest(raw),Path("."))
                replay.assert_not_called()
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"expected clean exact AXIOM"):
                f.verify(PIN,Path(tmp)/"missing")
    def test_changed_local_certificate_pin_rejected(self):
        old=f.PINS["identity"]["certificate.json"]
        try:
            f.PINS["identity"]["certificate.json"]="0"*64
            with self.assertRaisesRegex(ValueError,"evidence pin mismatch"):f.archive()
        finally:f.PINS["identity"]["certificate.json"]=old

if __name__=="__main__":unittest.main()
