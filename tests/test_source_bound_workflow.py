import base64
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import source_bound_workflow as s
import claim_research_packet as p

BASE=ROOT/s.BASE
PINS={"complete":"72a8e571740d9d78619d5d0986dfcbae62162fadadd1f6deaa74fe361be1adb6",
      "blocked":"5bf5104a92f7f36643aef3daa0855750e4ead612de493026a7f5856deb7b47c1"}
CLI=ROOT/"scripts/source_bound_workflow.py"

class SourceBoundTest(unittest.TestCase):
    def test_exact_archive_source_mapping_and_legacy_report(self):
        for variant in PINS:
            raw=(BASE/variant/"packet.json").read_bytes()
            self.assertEqual(p.digest(raw),PINS[variant])
            self.assertEqual(raw,s.build(variant))
            doc=json.loads(raw)
            self.assertEqual(len(doc["artifacts"]),9)
            for artifact in doc["artifacts"]:
                body=base64.b64decode(artifact["raw_base64"],validate=True)
                self.assertEqual(body,(ROOT/artifact["path"]).read_bytes())
                self.assertEqual(p.digest(body),artifact["sha256"])
            self.assertEqual(doc["archived_counts"],{"mapped":6,"executed":6 if variant=="complete" else 5,
                                                            "not_run":0 if variant=="complete" else 1})
            self.assertEqual(doc["legacy_plan_report_sha256"],s.mixed.PINS[variant]["report.json"])
            self.assertEqual([x["mapping_status"] for x in doc["mappings"]],["MATCHES_PINNED_ASSERTION"]*6)
            self.assertEqual(doc["mappings"][-1]["backend_state"],"EXECUTED" if variant=="complete" else "NOT_RUN")
            for row in doc["mappings"]:
                self.assertEqual(p.digest((ROOT/row["source"]["path"]).read_bytes()),row["source"]["sha256"])
                self.assertEqual(p.digest((ROOT/(s.BASE+"claims/"+row["claim"]["path"])).read_bytes()),row["claim"]["sha256"])
                self.assertEqual(p.digest((ROOT/row["assertion"]["path"]).read_bytes()),row["assertion"]["sha256"])
            self.assertFalse(doc["actual_axiom_replayed_by_export"])
            self.assertFalse(doc["canonical_promotion_authorized"])

    def test_list_export_and_repinned_changes_fail_before_replay(self):
        listing=json.loads(subprocess.check_output([sys.executable,"-B",str(CLI),"list"]))
        self.assertFalse(listing["actual_axiom_replayed_by_listing"])
        for row in listing["variants"]:
            self.assertEqual(row["packet_sha256"],PINS[row["variant"]])
        mutations=[
            lambda d:d["archived_counts"].update(mapped=5),
            lambda d:d["mappings"][-1].update(mapping_status="DIFFERS"),
            lambda d:d["mappings"][-1].update(backend_state="EXECUTED"),
            lambda d:d["mappings"][0]["source"].update(path="../../untrusted"),
            lambda d:d["mappings"][0]["claim"].update(sha256="0"*64),
            lambda d:d.update(legacy_plan_report_sha256="0"*64),
            lambda d:d.update(canonical_promotion_authorized=True)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"repinned.json"
            for change in mutations:
                doc=json.loads((BASE/"blocked/packet.json").read_bytes());change(doc)
                raw=p.encode(doc);target.write_bytes(raw)
                with patch.object(s,"replay") as replay:
                    with self.assertRaisesRegex(ValueError,"differs from reviewed local archive"):
                        s.verify("blocked",target,p.digest(raw),Path(tmp))
                    replay.assert_not_called()
            with patch.object(s,"replay") as replay:
                with self.assertRaisesRegex(ValueError,"differs from reviewed local archive"):
                    s.verify("complete",BASE/"blocked/packet.json",PINS["blocked"],Path(tmp))
                replay.assert_not_called()

    def test_missing_backend_bad_pin_and_altered_archived_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=BASE/"complete/packet.json"
            with self.assertRaisesRegex(ValueError,"expected clean exact AXIOM"):
                s.verify("complete",path,PINS["complete"],Path(tmp)/"missing")
            with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"):
                s.verify("complete",path,"0"*64,Path(tmp))
            import shutil
            new=Path(tmp)/"root";dest=new/s.BASE/"complete"
            shutil.copytree(BASE/"complete",dest)
            for name in ("bindings.json","source-report.json"):
                file=dest/name;raw=file.read_bytes();file.write_bytes(raw+b"\n")
                with patch.object(s,"ROOT",new):
                    with self.assertRaisesRegex(ValueError,"evidence pin mismatch"):s.build("complete")
                file.write_bytes(raw)

if __name__=="__main__":unittest.main()
