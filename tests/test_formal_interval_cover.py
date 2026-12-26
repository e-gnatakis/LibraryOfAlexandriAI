import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_interval_cover as f
import claim_research_packet as p
PIN="2bfc24414eeb930ba67a30a0354058ab86adb86a4e5fc5a196e557e5ecfbb4ea"

class FormalIntervalTest(unittest.TestCase):
    def test_exact_frozen_cover_false_and_nonproof(self):
        raw=(ROOT/f.REPORT).read_bytes()
        self.assertEqual(p.digest(raw),PIN)
        self.assertEqual(raw,f.archive())
        doc=json.loads(raw);accepted,negative,resource=doc["cases"]
        self.assertTrue(accepted["nonnegativity_established"])
        self.assertEqual(len(accepted["leaves"]),3)
        self.assertEqual([x["coefficients"] for x in accepted["leaves"]],
                         [[{"num":1,"den":1},{"num":0,"den":1},{"num":0,"den":1}],
                          [{"num":0,"den":1},{"num":0,"den":1},{"num":1,"den":1}],
                          [{"num":1,"den":1},{"num":3,"den":1},{"num":9,"den":1}]])
        self.assertEqual(negative["counterexample"],{"assignment":{"x":{"num":1,"den":4}},"value":{"num":-1,"den":4}})
        self.assertTrue(resource["coverage_complete"])
        self.assertFalse(resource["nonnegativity_established"])
        self.assertFalse(resource["certificate_issued"])
        self.assertEqual(resource["unresolved_region"]["lower"],{"num":21,"den":64})
        self.assertEqual(resource["unresolved_region"]["upper"],{"num":11,"den":32})
        self.assertFalse(doc["actual_backend_replayed_by_export"])
        self.assertFalse(doc["canonical_promotion_authorized"])
    def test_repinned_modified_demonstration_and_wrong_backend(self):
        original=(ROOT/f.REPORT).read_bytes();checked=f.checked
        for change in (lambda d:d["cases"][0]["leaves"].pop(0),
                       lambda d:d["cases"][2].update(nonnegativity_established=True),
                       lambda d:d.update(canonical_promotion_authorized=True)):
            doc=json.loads(original);change(doc);raw=p.encode(doc)
            def altered(root,path,pin):
                if path==f.REPORT:return raw
                return checked(root,path,pin)
            with patch.object(f,"checked",side_effect=altered),patch.object(f,"replay") as replay:
                with self.assertRaisesRegex(ValueError,"differs from reviewed local archive"):
                    f.verify(p.digest(raw),Path("."),Path("."))
                replay.assert_not_called()
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"expected clean exact AXIOM"):
                f.verify(PIN,Path(tmp)/"missing",Path(tmp)/"missing")
    def test_changed_certificate_pin_rejected(self):
        old=f.PINS["quarter-root-square"]["certificate.json"]
        try:
            f.PINS["quarter-root-square"]["certificate.json"]="0"*64
            with self.assertRaisesRegex(ValueError,"evidence pin mismatch"):f.archive()
        finally:f.PINS["quarter-root-square"]["certificate.json"]=old

if __name__=="__main__":unittest.main()
