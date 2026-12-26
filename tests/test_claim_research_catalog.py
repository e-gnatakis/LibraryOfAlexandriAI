import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import claim_research_catalog as c
import claim_research_packet as p

CLI=ROOT/"scripts/claim_research_catalog.py"
NOAA=ROOT/"examples/research_packets/noaa.json"
PALMER=ROOT/"examples/research_packets/palmer.json"
N_PIN="fd8198abd5eae1aba2f824f146602b156eacf566c990c838fb7aafb29230e2a6"
P_PIN="3c69208b6bccae510ce8b732b79f50104259196b9c156a8156db28b5455dfeaa"

class ResearchCatalogTest(unittest.TestCase):
    def test_exact_noaa_packet_all_original_bytes_and_graph_edges(self):
        raw=NOAA.read_bytes()
        self.assertEqual(p.digest(raw),N_PIN)
        self.assertEqual(len(raw),85249)
        self.assertEqual(raw,c.build_noaa(c.NOAA))
        self.assertEqual(raw,c.build_noaa(c.NOAA))
        doc=json.loads(raw)
        self.assertEqual(doc["profile"],c.PROFILE)
        self.assertEqual(len(doc["artifacts"]),13)
        self.assertEqual(len({row["path"] for row in doc["artifacts"]}),13)
        for row in doc["artifacts"]:
            body=base64.b64decode(row["raw_base64"],validate=True)
            self.assertEqual(body,(ROOT/row["path"]).read_bytes())
            self.assertEqual(p.digest(body),row["sha256"])
            self.assertEqual(len(body),row["size_bytes"])
        self.assertEqual(tuple(e["id"] for e in doc["graph_query"]["paths"][0]["relations"]),c.EDGES)
        r=doc["local_descriptive_calculation"]
        self.assertEqual(r["annual_difference_ppm"],"53.878")
        self.assertEqual(r["monthly_equal_weight_difference_ppm"],"53.87775")
        self.assertEqual((r["published_annual_values"],r["published_monthly_values"]),(20,240))
        self.assertEqual(doc["claim_dossier"]["discovery"]["record_status"],"candidate")
        self.assertEqual(doc["canonical_records"],0)
        self.assertFalse(doc["axiom_replay_performed"])
        self.assertFalse(doc["scientific_truth_established"])

    def test_list_and_actual_both_profile_export_verify(self):
        base=[sys.executable,"-B",str(CLI)]
        listed=json.loads(subprocess.check_output(base+["list"]))
        self.assertFalse(listed["independent_packet_pin_established"])
        self.assertEqual(len(listed["profiles"]),2)
        for claim,path,pin,count in [(c.NOAA,NOAA,N_PIN,13),(p.PALMER,PALMER,P_PIN,18)]:
            row=next(x for x in listed["profiles"] if x["claim_id"]==claim)
            self.assertEqual(row["local_generated_packet_sha256"],pin)
            self.assertTrue(row["example_matches_current_snapshot"])
            self.assertEqual(subprocess.check_output(base+["export",claim]),path.read_bytes())
            receipt=json.loads(subprocess.check_output(base+["verify",claim,str(path),"--packet-sha256",pin]))
            self.assertEqual(receipt["checked_artifacts"],count)
            self.assertTrue(receipt["local_descriptive_calculation_recomputed"])
            self.assertFalse(receipt["received_paths_accessed"])
            self.assertFalse(receipt["axiom_replay_performed"])
        # Exact pre-existing #61 interface remains byte-identical.
        previous=subprocess.check_output([sys.executable,"-B",str(ROOT/"scripts/claim_research_packet.py"),"export",p.PALMER])
        self.assertEqual(p.digest(previous),P_PIN)
        self.assertEqual(previous,PALMER.read_bytes())
        unknown=subprocess.run(base+["export","claim-exp019-qmaps"],capture_output=True)
        self.assertEqual(unknown.returncode,2)
        self.assertEqual(unknown.stdout,b"")

    def test_wrong_profile_and_repinned_modifications_fail(self):
        with self.assertRaisesRegex(ValueError,"differs from trusted"):
            c.verify_noaa(c.NOAA,PALMER,P_PIN)
        with self.assertRaisesRegex(ValueError,"differs from trusted"):
            p.verify(p.PALMER,NOAA,N_PIN)
        def change_artifact(doc,suffix):
            row=next(x for x in doc["artifacts"] if x["path"].endswith(suffix))
            raw=b"forged bytes"
            row.update(raw_base64=base64.b64encode(raw).decode(),sha256=p.digest(raw),size_bytes=len(raw))
        mutations=[
            lambda d:d.update(profile="LIBRARY-PALMER-RESEARCH/0.1"),
            lambda d:d["graph_query"]["paths"][0]["relations"][0].update(predicate="contradicts"),
            lambda d:d["local_descriptive_calculation"].update(monthly_equal_weight_difference_ppm="53.878"),
            lambda d:change_artifact(d,"co2_mm_gl.csv"),
            lambda d:change_artifact(d,"negative/record.json"),
            lambda d:d["artifacts"][0].update(path="../../untrusted-external"),
            lambda d:d.update(canonical_promotion_authorized=True)
        ]
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"repinned.json"
            for change in mutations:
                doc=json.loads(NOAA.read_bytes());change(doc)
                raw=p.encode(doc);target.write_bytes(raw)
                with self.assertRaisesRegex(ValueError,"differs from trusted"):
                    c.verify_noaa(c.NOAA,target,p.digest(raw))
            with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"):
                c.verify_noaa(c.NOAA,NOAA,P_PIN)

    def test_later_local_snapshot_rejects_old_pin_but_accepts_later_packet(self):
        with tempfile.TemporaryDirectory() as tmp:
            new=Path(tmp)/"checkout"
            shutil.copytree(ROOT,new,ignore=shutil.ignore_patterns(".git","__pycache__"))
            relation=new/"registry/relations.json"
            doc=json.loads(relation.read_bytes())
            edge=next(e for e in doc["relations"] if e["id"]==c.EDGES[0])
            edge["notes"]+=" Clarified in a later local snapshot."
            relation.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n")
            base=[sys.executable,"-B",str(new/"scripts/claim_research_catalog.py")]
            revised=subprocess.check_output(base+["export",c.NOAA])
            self.assertNotEqual(p.digest(revised),N_PIN)
            old=subprocess.run(base+["verify",c.NOAA,str(NOAA),"--packet-sha256",N_PIN],capture_output=True)
            self.assertEqual(old.returncode,2)
            self.assertEqual(old.stdout,b"")
            self.assertIn(b"differs from trusted local research snapshot",old.stderr)
            target=Path(tmp)/"new.json";target.write_bytes(revised)
            receipt=json.loads(subprocess.check_output(base+["verify",c.NOAA,str(target),"--packet-sha256",p.digest(revised)]))
            self.assertEqual(receipt["status"],"MATCHES_LOCAL_RESEARCH_SNAPSHOT")

if __name__=="__main__":unittest.main()
