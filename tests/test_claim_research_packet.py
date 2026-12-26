import base64
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import claim_research_packet as p

PACKET=ROOT/"examples/research_packets/palmer.json"
PIN="3c69208b6bccae510ce8b732b79f50104259196b9c156a8156db28b5455dfeaa"
CLI=ROOT/"scripts/claim_research_packet.py"

class ResearchPacketTest(unittest.TestCase):
    def test_exact_frozen_packet_and_actual_artifact_bytes(self):
        raw=PACKET.read_bytes()
        self.assertEqual(p.digest(raw),PIN)
        self.assertEqual(len(raw),128318)
        self.assertEqual(raw,p.build(p.PALMER))
        self.assertEqual(raw,p.build(p.PALMER))
        packet=json.loads(raw)
        self.assertEqual(packet["format"],p.FORMAT)
        self.assertEqual(len(packet["artifacts"]),18)
        self.assertEqual(len({row["path"] for row in packet["artifacts"]}),18)
        for row in packet["artifacts"]:
            body=base64.b64decode(row["raw_base64"],validate=True)
            self.assertEqual(body,(ROOT/row["path"]).read_bytes())
            self.assertEqual(len(body),row["size_bytes"])
            self.assertEqual(sha256(body).hexdigest(),row["sha256"])
        path=packet["graph_query"]["paths"][0]
        self.assertEqual(tuple(edge["id"] for edge in path["relations"]),p.EXPECTED_EDGES)
        dossier=packet["claim_dossier"]
        self.assertEqual(dossier["discovery"]["record_status"],"candidate")
        self.assertEqual(dossier["canonical_records_for_claim"],[])
        self.assertEqual(packet["local_descriptive_calculation"]["complete_rows"],333)
        self.assertEqual(packet["local_descriptive_calculation"]["excluded_rows"],11)
        self.assertEqual(len(packet["auxiliary_descriptor"]["outcomes"]),4)
        self.assertFalse(packet["axiom_replay_performed"])
        self.assertFalse(packet["canonical_promotion_authorized"])
        self.assertFalse(packet["scientific_truth_established"])

    def test_actual_cli_roundtrip_and_external_pin_failure(self):
        raw=subprocess.check_output([sys.executable,"-B",str(CLI),"export",p.PALMER])
        self.assertEqual(raw,PACKET.read_bytes())
        base=[sys.executable,"-B",str(CLI),"verify",p.PALMER,str(PACKET),"--packet-sha256"]
        result=subprocess.run(base+[PIN],capture_output=True,check=True)
        receipt=json.loads(result.stdout)
        self.assertEqual(receipt["status"],"MATCHES_LOCAL_RESEARCH_SNAPSHOT")
        self.assertEqual(receipt["packet_sha256"],PIN)
        self.assertEqual(receipt["checked_artifacts"],18)
        self.assertTrue(receipt["local_descriptive_calculation_recomputed"])
        self.assertFalse(receipt["received_paths_accessed"])
        self.assertFalse(receipt["axiom_replay_performed"])
        bad=subprocess.run(base+["0"*64],capture_output=True)
        self.assertEqual(bad.returncode,2)
        self.assertEqual(bad.stdout,b"")
        self.assertIn(b"packet SHA-256 mismatch",bad.stderr)
        with self.assertRaisesRegex(ValueError,"unsupported exact claim"):
            p.build("claim-noaa-marine-co2-decade-contrast")

    def test_repinned_graph_claim_raw_record_path_and_authority_tamper(self):
        def replace_artifact(packet,suffix,raw):
            row=next(x for x in packet["artifacts"] if x["path"].endswith(suffix))
            row.update(raw_base64=base64.b64encode(raw).decode(),sha256=p.digest(raw),size_bytes=len(raw))
        mutations=[
            lambda d:d["graph_query"]["paths"][0]["relations"][0].update(predicate="contradicts"),
            lambda d:d["claim_dossier"]["discovery"].update(claim="population effect proved"),
            lambda d:replace_artifact(d,"penguins_raw.csv",b"forged raw source"),
            lambda d:replace_artifact(d,"gentoo-accepted/record.json",b'{"record_id":"fabricated"}'),
            lambda d:d["artifacts"][0].update(path="../../untrusted-external-record"),
            lambda d:d.update(canonical_promotion_authorized=True),
            lambda d:d["auxiliary_descriptor"]["outcomes"][0].update(status="REJECTED")
        ]
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"packet.json"
            for change in mutations:
                doc=json.loads(PACKET.read_bytes());change(doc)
                raw=p.encode(doc);target.write_bytes(raw)
                with patch.object(p,"read_local",wraps=p.read_local) as reader:
                    with self.assertRaisesRegex(ValueError,"differs from trusted local research snapshot"):
                        p.verify(p.PALMER,target,p.digest(raw))
                    self.assertFalse(any("untrusted-external-record" in str(c.args) for c in reader.call_args_list))

    def test_oversized_nonregular_malformed_and_reformatted_packet(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);target=d/"packet.json"
            target.write_bytes(b"x"*(p.MAX_PACKET+1))
            with self.assertRaisesRegex(ValueError,"byte bound"):
                p.verify(p.PALMER,target,p.digest(target.read_bytes()))
            target.unlink()
            target.symlink_to(PACKET)
            with self.assertRaisesRegex(ValueError,"not regular"):
                p.verify(p.PALMER,target,PIN)
            target.unlink()
            for raw in (b'{"format":"malformed","format":"duplicate"}',PACKET.read_bytes()+b"\n"):
                target.write_bytes(raw)
                with self.assertRaisesRegex(ValueError,"differs from trusted"):
                    p.verify(p.PALMER,target,p.digest(raw))

    def test_previous_packet_rejects_later_valid_registry_snapshot(self):
        # Actual clean copied local checkout with a legitimate revised relation
        # note; no old released research-packet format exists before this profile.
        with tempfile.TemporaryDirectory() as tmp:
            new=Path(tmp)/"checkout"
            shutil.copytree(ROOT,new,ignore=shutil.ignore_patterns(".git","__pycache__"))
            relation=new/"registry/relations.json"
            data=json.loads(relation.read_bytes())
            edge=next(e for e in data["relations"] if e["id"]==p.EXPECTED_EDGES[0])
            edge["notes"]+=" Source note clarified in a later local snapshot."
            relation.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
            base=[sys.executable,"-B",str(new/"scripts/claim_research_packet.py")]
            revised=subprocess.check_output(base+["export",p.PALMER])
            self.assertNotEqual(p.digest(revised),PIN)
            old=subprocess.run(base+["verify",p.PALMER,str(PACKET),"--packet-sha256",PIN],capture_output=True)
            self.assertEqual(old.returncode,2)
            self.assertEqual(old.stdout,b"")
            self.assertIn(b"differs from trusted local research snapshot",old.stderr)
            # Its own exact new output/pin is accepted in the later checkout.
            new_packet=Path(tmp)/"new.json";new_packet.write_bytes(revised)
            receipt=json.loads(subprocess.check_output(base+["verify",p.PALMER,str(new_packet),
                                                             "--packet-sha256",p.digest(revised)]))
            self.assertEqual(receipt["status"],"MATCHES_LOCAL_RESEARCH_SNAPSHOT")

if __name__=="__main__":unittest.main()
