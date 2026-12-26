import base64
import json
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import mixed_workflow_catalog as m
import claim_research_packet as p

BASE=ROOT/"experiments/mixed-workflow"
PINS={"complete":"f0edf52f118487563d42cc7fbeacdbb1d0937a913870bd55b6baf9d463849d5b",
      "blocked":"b4d78f41a90eced673163d347b16e0026bbdd93e80f4ff5767f91b84259dd9f9"}
CLI=ROOT/"scripts/mixed_workflow_catalog.py"

class MixedWorkflowTest(unittest.TestCase):
    def test_exact_archives_and_independently_mapped_sources(self):
        for variant in PINS:
            raw=(BASE/variant/"packet.json").read_bytes()
            self.assertEqual(p.digest(raw),PINS[variant])
            self.assertEqual(raw,m.build(variant))
            doc=json.loads(raw)
            self.assertFalse(doc["actual_workflow_replayed_by_export"])
            self.assertTrue(doc["source_mapping_recomputed_locally"])
            self.assertEqual(len(doc["source_case_mapping"]),6)
            self.assertEqual(doc["archived_decisions"],{"ACCEPTED":4,"REJECTED":2} if variant=="complete"
                else {"ACCEPTED":3,"REJECTED":2,"NOT_RUN":1})
            for row in doc["artifacts"]:
                body=base64.b64decode(row["raw_base64"],validate=True)
                self.assertEqual(body,(ROOT/row["path"]).read_bytes())
                self.assertEqual(row["sha256"],p.digest(body))
                self.assertEqual(row["size_bytes"],len(body))
            for step in doc["source_case_mapping"]:
                self.assertTrue(step["canonical_admission_denied"])
                self.assertTrue(step["portable_schema_valid"])
                if step["synthetic_negative"]:
                    self.assertEqual(step["archived_decision_status"],"REJECTED")
                for role in ("artifact","record","report"):
                    ref=step[role]
                    self.assertEqual(p.digest((ROOT/ref["path"]).read_bytes()),ref["sha256"])
            if variant=="blocked":
                blocked=next(s for s in doc["source_case_mapping"] if s["archived_decision_status"]=="NOT_RUN")
                self.assertEqual(blocked["step_id"],m.BLOCK)
                self.assertEqual(blocked["blocked_by"][0]["observed_status"],"REJECTED")
            self.assertFalse(doc["canonical_promotion_authorized"])
            self.assertFalse(doc["scientific_truth_established"])

    def test_listing_export_do_not_require_backend(self):
        base=[sys.executable,"-B",str(CLI)]
        listing=json.loads(subprocess.check_output(base+["list"]))
        self.assertFalse(listing["actual_workflow_replayed_by_listing"])
        self.assertFalse(listing["independent_packet_pin_established"])
        for row in listing["variants"]:
            variant=row["variant"]
            self.assertEqual(row["local_generated_packet_sha256"],PINS[variant])
            self.assertEqual(subprocess.check_output(base+["export",variant]),(BASE/variant/"packet.json").read_bytes())

    def test_repinned_packet_modifications_never_reach_backend(self):
        source=BASE/"blocked/packet.json"
        def artifact(doc,name):
            row=next(x for x in doc["artifacts"] if x["path"].endswith(name))
            raw=b'{"forged":true}'
            row.update(raw_base64=base64.b64encode(raw).decode(),sha256=p.digest(raw),size_bytes=len(raw))
        mutations=[
            lambda d:d.update(archived_counts={"executed":6,"not_run":0}),
            lambda d:d.update(archived_decisions={"ACCEPTED":4,"REJECTED":2}),
            lambda d:next(s for s in d["source_case_mapping"] if s["step_id"]==m.BLOCK).update(archived_state="EXECUTED",archived_decision_status="ACCEPTED"),
            lambda d:d["artifacts"][0].update(path="../../untrusted"),
            lambda d:artifact(d,"report.json"),
            lambda d:artifact(d,"receipt.json"),
            lambda d:d.update(canonical_promotion_authorized=True)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"repinned.json"
            for change in mutations:
                doc=json.loads(source.read_bytes());change(doc)
                raw=p.encode(doc);target.write_bytes(raw)
                with patch.object(m,"replay") as replay:
                    with self.assertRaisesRegex(ValueError,"differs from reviewed local archive"):
                        m.verify("blocked",target,p.digest(raw),Path(tmp))
                    replay.assert_not_called()
            with patch.object(m,"replay") as replay:
                with self.assertRaisesRegex(ValueError,"differs from reviewed local archive"):
                    m.verify("complete",source,PINS["blocked"],Path(tmp))
                replay.assert_not_called()

    def test_missing_backend_wrong_pin_and_local_archive_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=[sys.executable,"-B",str(CLI),"verify","complete",str(BASE/"complete/packet.json"),
                  "--axiom-source",str(Path(tmp)/"missing"),"--packet-sha256"]
            result=subprocess.run(base+[PINS["complete"]],capture_output=True)
            self.assertEqual(result.returncode,2)
            self.assertEqual(result.stdout,b"")
            self.assertIn(b"expected clean exact AXIOM",result.stderr)
            result=subprocess.run(base+["0"*64],capture_output=True)
            self.assertEqual(result.returncode,2)
            self.assertIn(b"SHA-256 mismatch",result.stderr)
            # Actual changed local receipt/report cannot pass fixed source pins.
            fake_root=Path(tmp)/"altered"
            dest=fake_root/"experiments/mixed-workflow/complete"
            shutil.copytree(BASE/"complete",dest)
            for name in ("report.json","receipt.json"):
                file=dest/name
                original=file.read_bytes()
                file.write_bytes(original+b"\n")
                with patch.object(m,"ROOT",fake_root):
                    with self.assertRaisesRegex(ValueError,"evidence pin mismatch"):
                        m.build("complete")
                file.write_bytes(original)

if __name__=="__main__":unittest.main()
