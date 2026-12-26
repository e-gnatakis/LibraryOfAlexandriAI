import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import noema_quantity_association as q
import claim_research_packet as p
PIN="ad906686c7ebe4eff680655fc0903ed8a4ee3f2de5c22eb7aca06e45ff1d972c"
class AssociationTest(unittest.TestCase):
    def test_exact_association_context_and_original_artifact_bytes(self):
        raw=(ROOT/q.REPORT).read_bytes()
        self.assertEqual(p.digest(raw),PIN)
        self.assertEqual(raw,q.association())
        doc=json.loads(raw)
        self.assertEqual(doc["noema_decoder_revision"],q.NOEMA_COMMIT)
        self.assertEqual(doc["axiom_adapter_revision"],q.AXIOM_COMMIT)
        self.assertTrue(doc["rows"][0]["declaration_origin"].startswith("public_authored_NOEMA"))
        self.assertTrue(doc["rows"][1]["declaration_origin"].startswith("separately_authored_AXIOM"))
        self.assertEqual([r["reported_quantity"]["value"] for r in doc["rows"]],
                         [{"numerator":"49250","denominator":"73"},{"numerator":"26939","denominator":"500"}])
        for row in doc["rows"]:
            self.assertEqual(row["reported_quantity"]["uncertainty"],{"kind":"not-stated"})
            self.assertEqual(row["archived_adapter_status"],"ACCEPTED")
            for ref in row["artifacts"]+[row["source"],row["typed_claim"],row["assertion"],row["source_report"]]:
                self.assertEqual(p.digest((ROOT/ref["path"]).read_bytes()),ref["sha256"])
        self.assertEqual(doc["canonical_records"],0)
        self.assertFalse(doc["actual_replay_performed_by_export"])
        self.assertFalse(doc["scientific_truth_established"])
    def test_repinned_altered_association_rejected_before_backend(self):
        original=(ROOT/q.REPORT).read_bytes();checked=q.checked
        for change in (lambda d:d["rows"][0].update(archived_adapter_status="REJECTED"),
                       lambda d:d["rows"][1]["source"].update(path="../../untrusted"),
                       lambda d:d.update(canonical_promotion_authorized=True)):
            doc=json.loads(original);change(doc);raw=p.encode(doc)
            def altered(root,path,pin):
                if path==q.REPORT:return raw
                return checked(root,path,pin)
            with patch.object(q,"checked",side_effect=altered),patch.object(q,"replay") as replay:
                with self.assertRaisesRegex(ValueError,"differs from reviewed local evidence"):
                    q.verify(p.digest(raw),Path("."),Path("."))
                replay.assert_not_called()
    def test_actual_changed_local_artifacts_and_missing_backend(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            dest=root/q.BASE/"palmer";dest.mkdir(parents=True)
            for name in q.PINS["palmer"]:shutil.copy(ROOT/q.BASE/"palmer"/name,dest/name)
            for name in q.PINS["palmer"]:
                path=dest/name;raw=path.read_bytes();path.write_bytes(raw+b"\n")
                with patch.object(q,"ROOT",root):
                    with self.assertRaisesRegex(ValueError,"evidence pin mismatch"):q.association()
                path.write_bytes(raw)
            with self.assertRaisesRegex(ValueError,"expected clean exact NOEMA"):
                q.verify(PIN,root/"missing",root/"missing")
if __name__=="__main__":unittest.main()
