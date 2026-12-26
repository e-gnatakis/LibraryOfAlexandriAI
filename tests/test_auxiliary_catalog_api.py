import functools
from hashlib import sha256
import base64
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT/"scripts/build_claim_export_v03.py"
FETCH = ROOT/"scripts/fetch_claim_export_v03.py"
CLAIM = "claim-palmer-penguin-sample-body-mass"
NOAA = "claim-noaa-marine-co2-decade-contrast"

def digest(data):
    return sha256(data).hexdigest()

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*_):
        pass

class CatalogApiTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/"api"
        subprocess.run([sys.executable,"-B",str(BUILD),str(self.root)],check=True,capture_output=True)
        self.folder=self.root/"v0.3"
        self.index=self.folder/"index.json"
        self.raw=self.index.read_bytes()
        self.pin=digest(self.raw)
        self.server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(self.root)))
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.addCleanup(self.stop)
        self.url=f"http://127.0.0.1:{self.server.server_port}/v0.3/index.json"

    def stop(self):
        self.server.shutdown();self.thread.join(timeout=5);self.server.server_close()

    def fetch(self, claim=CLAIM, pin=None, extra=()):
        args=[sys.executable,"-B",str(FETCH),self.url,"--index-sha256",pin or self.pin]
        if claim is not None:args+=["--claim",claim]
        return subprocess.run(args+list(extra),capture_output=True,timeout=15)

    def rejected(self,result):
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(result.stdout,b"")

    def mutate_dossier(self,mutator):
        index=json.loads(self.raw)
        row=next(x for x in index["claims"] if x["claim_id"]==CLAIM)
        path=self.folder/row["path"]
        dossier=json.loads(path.read_bytes());mutator(dossier)
        raw=json.dumps(dossier).encode();path.write_bytes(raw)
        row.update(sha256=digest(raw),size_bytes=len(raw))
        raw=json.dumps(index).encode();self.index.write_bytes(raw)
        return digest(raw)

    def test_retrieve_all_dossiers_and_actual_auxiliary_files(self):
        result=self.fetch(None);self.assertEqual(result.returncode,0,result.stderr.decode())
        self.assertEqual(result.stdout,self.raw)
        for row in json.loads(self.raw)["claims"]:
            result=self.fetch(row["claim_id"])
            self.assertEqual(result.returncode,0,result.stderr.decode())
            dossier=json.loads(result.stdout)
            self.assertEqual(dossier["format"],"LIBRARY-CLAIM-EVIDENCE/0.3")
            self.assertEqual(dossier["canonical_records_for_claim"],[])
            self.assertEqual(len(dossier["auxiliary_evidence"]),int(row["claim_id"] in (CLAIM,NOAA)))
        result=self.fetch(extra=("--include-auxiliary",))
        self.assertEqual(result.returncode,0,result.stderr.decode())
        packet=json.loads(result.stdout)
        self.assertEqual(packet["format"],"LIBRARY-AUXILIARY-RETRIEVAL/0.2")
        self.assertEqual(len(packet["artifacts"]),14)
        self.assertFalse(packet["replay_performed_by_api"])
        self.assertFalse(packet["canonical_promotion_authorized"])
        for artifact in packet["artifacts"]:
            raw=(self.folder/artifact["path"]).read_bytes()
            self.assertEqual(digest(raw),artifact["sha256"])
            self.assertEqual(json.loads(raw),artifact["document"])
            self.assertEqual(raw,base64.b64decode(artifact["raw_base64"],validate=True))

    def test_deterministic_v03_and_unchanged_v01_contract(self):
        from jsonschema import Draft202012Validator
        second=Path(self.temp.name)/"second"
        subprocess.run([sys.executable,"-B",str(BUILD),str(second)],check=True,capture_output=True)
        for file in self.root.rglob("*"):
            if file.is_file():
                self.assertEqual(file.read_bytes(),(second/file.relative_to(self.root)).read_bytes())
        for name in ("index.schema.json","dossier.schema.json"):
            Draft202012Validator.check_schema(json.loads((self.folder/name).read_bytes()))
        old=Path(self.temp.name)/"old"
        subprocess.run([sys.executable,"-B",str(ROOT/"scripts/build_claim_export.py"),str(old)],
                       check=True,capture_output=True)
        old_claim=json.loads((old/"v0.1/claims"/(CLAIM+".json")).read_bytes())
        new_claim=json.loads((self.folder/"claims"/(CLAIM+".json")).read_bytes())
        self.assertNotIn("auxiliary_evidence",old_claim)
        self.assertEqual(old_claim["format"],"LIBRARY-CLAIM-EVIDENCE/0.1")
        self.assertEqual({k:v for k,v in old_claim.items() if k!="format"},
                         {k:v for k,v in new_claim.items() if k not in ("format","auxiliary_evidence")})

    def test_noaa_and_palmer_archives_and_wrong_profile_rejected(self):
        noaa=self.fetch(NOAA,extra=("--include-auxiliary",))
        self.assertEqual(noaa.returncode,0,noaa.stderr.decode())
        packet=json.loads(noaa.stdout)
        self.assertEqual(len(packet["artifacts"]),8)
        for artifact in packet["artifacts"]:
            raw=(self.folder/artifact["path"]).read_bytes()
            self.assertEqual(digest(raw),artifact["sha256"])
            self.assertEqual(raw,base64.b64decode(artifact["raw_base64"],validate=True))
        noaa_descriptor=packet["dossier"]["auxiliary_evidence"]
        pin=self.mutate_dossier(lambda d:d.update(auxiliary_evidence=noaa_descriptor))
        self.rejected(self.fetch(pin=pin))

    def test_repinned_descriptor_scope_and_authority_rejected(self):
        pin=self.mutate_dossier(lambda d:d["auxiliary_evidence"][0].update(relation="proves_scientific_claim"))
        self.rejected(self.fetch(pin=pin))

    def test_repinned_broad_claim_change_rejected(self):
        pin=self.mutate_dossier(lambda d:d["discovery"].update(claim="Palmer population effect independently validated"))
        self.rejected(self.fetch(pin=pin))

    def test_modified_manifest_and_rewritten_outer_pins_rejected(self):
        path=self.folder/"auxiliary/palmer-rational/manifest.json"
        raw=path.read_bytes()+b"\n";path.write_bytes(raw)
        self.rejected(self.fetch())
        def mutate(d):
            entry=d["auxiliary_evidence"][0]
            entry["manifest_sha256"]=digest(raw)
            row=next(x for x in entry["files"] if x["path"].endswith("manifest.json"))
            row.update(sha256=digest(raw),size_bytes=len(raw))
        self.rejected(self.fetch(pin=self.mutate_dossier(mutate)))

    def test_edited_artifact_and_canonical_records_rejected(self):
        path=self.folder/"auxiliary/palmer-rational/gentoo-synthetic-negative/record.json"
        original=path.read_bytes()
        path.write_bytes(original+b"\n")
        self.rejected(self.fetch())
        path.write_bytes(original)
        pin=self.mutate_dossier(lambda d:d.update(canonical_records_for_claim=[{"record_id":"fabricated"}]))
        self.rejected(self.fetch(pin=pin))

if __name__=="__main__":
    unittest.main()
