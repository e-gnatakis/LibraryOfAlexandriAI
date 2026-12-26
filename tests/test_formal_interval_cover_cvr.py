import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_interval_cover_cvr as f
import claim_research_packet as p
PIN="ac6a8695934c0ebb619bf7f27293138fb61f419a643798729789cdb4b27d1ab0"
class FormalCVRTest(unittest.TestCase):
    def test_exact_portable_records_and_original_artifact_bytes(self):
        raw=(ROOT/f.REPORT).read_bytes()
        self.assertEqual(p.digest(raw),PIN)
        self.assertEqual(raw,f.association())
        doc=json.loads(raw)
        self.assertEqual([r["recorded_status"] for r in doc["rows"]],["ACCEPTED","REJECTED"])
        self.assertEqual([r["nonnegativity_established"] for r in doc["rows"]],[True,False])
        for row in doc["rows"]:
            self.assertTrue(row["portable_library_schema_valid"])
            self.assertTrue(row["canonical_binding_denied"])
            self.assertTrue(row["canonical_backend_admission_denied"])
            for ref in row["artifacts"]:
                self.assertEqual(p.digest((ROOT/ref["path"]).read_bytes()),ref["sha256"])
        self.assertFalse(doc["resource_nonproof"]["cvr_issued"])
        self.assertFalse(doc["actual_cvr_recomputed_by_export"])
        self.assertEqual(doc["canonical_records"],0)
    def test_repinned_association_cannot_reach_backend(self):
        original=(ROOT/f.REPORT).read_bytes();checked=f.checked
        for change in (lambda d:d["rows"][1].update(nonnegativity_established=True),
                       lambda d:d["resource_nonproof"].update(cvr_issued=True),
                       lambda d:d.update(canonical_promotion_authorized=True)):
            doc=json.loads(original);change(doc);raw=p.encode(doc)
            def altered(root,path,pin):
                if path==f.REPORT:return raw
                return checked(root,path,pin)
            with patch.object(f,"checked",side_effect=altered),patch.object(f,"replay") as replay:
                with self.assertRaisesRegex(ValueError,"differs from reviewed local archive"):
                    f.verify(p.digest(raw),Path("."))
                replay.assert_not_called()
    def test_missing_backend_or_changed_archive_pin(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"expected clean exact AXIOM"):
                f.verify(PIN,Path(tmp)/"missing")
        old=f.PINS["quarter-root-square"]["record.json"]
        try:
            f.PINS["quarter-root-square"]["record.json"]="0"*64
            with self.assertRaisesRegex(ValueError,"evidence pin mismatch"):f.association()
        finally:f.PINS["quarter-root-square"]["record.json"]=old
if __name__=="__main__":unittest.main()
