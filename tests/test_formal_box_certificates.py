import json
from pathlib import Path
import tempfile,unittest,sys
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_box_certificates as f
import claim_research_packet as p
PIN="aa3fc62b3e6a0fc07b0d191c99ae807d89ef243a82aeeb4c0c51b4eb9445aa8a"
class FormalCertificateTest(unittest.TestCase):
    def test_exact_original_evidence_and_certificate_scope(self):
        raw=(ROOT/f.REPORT).read_bytes();self.assertEqual(p.digest(raw),PIN);self.assertEqual(raw,f.archive())
        doc=json.loads(raw);a,b,c=doc["cases"]
        self.assertEqual([(r["status"],r["certificate_issued"]) for r in (a,b,c)],[("ACCEPTED",True),("REJECTED",True),("INCONCLUSIVE",False)])
        self.assertEqual((a["independent_integer_operations"],b["independent_integer_operations"]),(18136,1702))
        self.assertTrue(a["nonnegativity_established"]);self.assertFalse(b["nonnegativity_established"])
        self.assertIsNone(c["independent_verification"]);self.assertFalse(doc["portable_cvr_issued"]);self.assertFalse(doc["canonical_promotion_authorized"])
    def test_repinned_modified_association_and_missing_backend(self):
        original=(ROOT/f.REPORT).read_bytes();checked=f.checked
        for change in (lambda d:d["cases"][1].update(nonnegativity_established=True),lambda d:d["cases"][2].update(certificate_issued=True),lambda d:d.update(canonical_promotion_authorized=True)):
            doc=json.loads(original);change(doc);raw=p.encode(doc)
            def altered(root,path,pin):
                if path==f.REPORT:return raw
                return checked(root,path,pin)
            with patch.object(f,"checked",side_effect=altered),patch.object(f,"replay") as replay:
                with self.assertRaisesRegex(ValueError,"differs from reviewed local archive"):f.verify(p.digest(raw),Path("."))
                replay.assert_not_called()
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"expected clean exact AXIOM"):f.verify(PIN,Path(tmp)/"missing")
    def test_changed_certificate_pin_rejected(self):
        with patch.dict(f.PINS["product-square"],{"certificate.json":"0"*64}):
            with self.assertRaisesRegex(ValueError,"evidence pin mismatch"):f.archive()
if __name__=="__main__":unittest.main()
