import json
from pathlib import Path
import tempfile,unittest,sys
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_box_cover as f
import claim_research_packet as p
PIN="ed5ec09f04245f69e624757b291cdcaf77be9fc0fd8f711596f26c64a9a93e4f"
class FormalBoxTest(unittest.TestCase):
    def test_exact_frozen_design_and_scope(self):
        raw=(ROOT/f.REPORT).read_bytes();self.assertEqual(p.digest(raw),PIN);self.assertEqual(raw,f.archive())
        doc=json.loads(raw);a,b,c=doc["cases"]
        self.assertEqual([(r["status"],r["certified_leaves"],r["unresolved_leaves"]) for r in (a,b,c)],
                         [("ACCEPTED",11,0),("REJECTED",0,0),("INCONCLUSIVE",20,16)])
        self.assertEqual(b["counterexample"],{"assignment":{"x":{"num":1,"den":4},"y":{"num":0,"den":1}},"value":{"num":-1,"den":4}})
        self.assertTrue(c["coverage_complete"]);self.assertFalse(c["nonnegativity_established"])
        self.assertFalse(doc["independent_portable_certificate_issued"]);self.assertFalse(doc["canonical_promotion_authorized"])
    def test_repinned_modified_demonstration_and_wrong_backend(self):
        original=(ROOT/f.REPORT).read_bytes();checked=f.checked
        for change in (lambda d:d["cases"][0].update(certified_leaves=10),lambda d:d["cases"][2].update(nonnegativity_established=True),lambda d:d.update(canonical_promotion_authorized=True)):
            doc=json.loads(original);change(doc);raw=p.encode(doc)
            def altered(root,path,pin):
                if path==f.REPORT:return raw
                return checked(root,path,pin)
            with patch.object(f,"checked",side_effect=altered),patch.object(f,"replay") as replay:
                with self.assertRaisesRegex(ValueError,"differs from reviewed local archive"):f.verify(p.digest(raw),Path("."))
                replay.assert_not_called()
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"expected clean exact AXIOM"):f.verify(PIN,Path(tmp)/"missing")
    def test_changed_report_pin_rejected(self):
        with patch.dict(f.PINS,{"product-square":"0"*64}):
            with self.assertRaisesRegex(ValueError,"evidence pin mismatch"):f.archive()
if __name__=="__main__":unittest.main()
