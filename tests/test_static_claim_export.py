import functools
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/build_claim_export.py"

def run(path):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)],
                          capture_output=True, timeout=30)

class StaticClaimExportTest(unittest.TestCase):
    def test_deterministic_export_and_http_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            for target in (a, b):
                result = run(target)
                self.assertEqual(result.returncode, 0, result.stderr.decode())
            files = sorted(p.relative_to(a) for p in a.rglob("*") if p.is_file())
            self.assertEqual(files, sorted(p.relative_to(b) for p in b.rglob("*") if p.is_file()))
            for path in files:
                self.assertEqual((a/path).read_bytes(), (b/path).read_bytes())
            index = json.loads((a/"v0.1/index.json").read_bytes())
            discoveries = json.loads((ROOT/"registry/discoveries.json").read_bytes())["discoveries"]
            self.assertEqual(index["format"], "LIBRARY-READONLY-INDEX/0.1")
            self.assertEqual({row["discovery_id"] for row in index["claims"]}, {d["id"] for d in discoveries})
            self.assertEqual(index["canonical_records_in_registry"], 0)
            self.assertFalse(index["canonical_promotion_authorized"])
            schemas = {}
            for name in ("index", "dossier"):
                schema = json.loads((a/f"v0.1/{name}.schema.json").read_bytes())
                Draft202012Validator.check_schema(schema)
                schemas[name] = Draft202012Validator(schema)
            schemas["index"].validate(index)
            registry_defs = json.loads((ROOT/"registry/schema.json").read_bytes())["$defs"]
            dossier_defs = schemas["dossier"].schema["$defs"]
            self.assertTrue(all(registry_defs[key] == value for key, value in dossier_defs.items()))
            self.assertFalse(schemas["index"].is_valid({**index, "canonical_promotion_authorized": True}))
            for row in index["schema_files"]:
                raw = (a/"v0.1"/row["path"]).read_bytes()
                self.assertEqual((len(raw), sha256(raw).hexdigest()), (row["size_bytes"], row["sha256"]))
            for row in index["registry_sources"] + index["generator_sources"]:
                self.assertEqual(sha256((ROOT/row["path"]).read_bytes()).hexdigest(),row["sha256"])
            handler = functools.partial(SimpleHTTPRequestHandler, directory=str(a))
            with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
                base = f"http://127.0.0.1:{server.server_port}/v0.1/"
                try:
                    with urlopen(base+"index.json", timeout=5) as response:
                        self.assertEqual(response.headers.get_content_type(), "application/json")
                        self.assertEqual(json.load(response), index)
                    for row in index["claims"]:
                        with urlopen(base+row["path"], timeout=5) as response:
                            raw = response.read()
                        self.assertEqual(sha256(raw).hexdigest(), row["sha256"])
                        self.assertEqual(len(raw), row["size_bytes"])
                        dossier = json.loads(raw)
                        schemas["dossier"].validate(dossier)
                        self.assertEqual(dossier["claim_entity"]["id"], row["claim_id"])
                        direct = subprocess.check_output([sys.executable, "-B",
                            str(ROOT/"scripts/export_claim_evidence.py"), "export", row["discovery_id"]])
                        self.assertEqual(raw, direct)
                        self.assertFalse(schemas["dossier"].is_valid({**dossier, "canonical_promotion_authorized": True}))
                        self.assertFalse(dossier["canonical_promotion_authorized"])
                    with self.assertRaises(HTTPError) as e:
                        urlopen(base+"claims/unknown.json", timeout=5)
                    self.assertEqual(e.exception.code, 404)
                    with self.assertRaises(HTTPError) as e:
                        urlopen(Request(base+"index.json", data=b"{}", method="POST"), timeout=5)
                    self.assertEqual(e.exception.code, 501)
                finally:
                    server.shutdown(); thread.join(timeout=5)
            before = (a/"v0.1/index.json").read_bytes()
            self.assertNotEqual(run(a).returncode, 0)
            self.assertEqual((a/"v0.1/index.json").read_bytes(), before)

    def test_reject_in_repository_destination(self):
        path = ROOT/"static-export-must-not-be-created"
        self.assertFalse(path.exists())
        self.assertNotEqual(run(path).returncode, 0)
        self.assertFalse(path.exists())

if __name__ == "__main__":
    unittest.main()
