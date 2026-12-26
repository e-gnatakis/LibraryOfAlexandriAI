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

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "scripts/build_claim_export.py"
FETCH = ROOT / "scripts/fetch_claim_export.py"
CLAIM = "claim-noaa-marine-co2-decade-contrast"


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/redirect/v0.1/index.json":
            self.send_response(302)
            self.send_header("Location", "/v0.1/index.json")
            self.end_headers()
        elif self.path == "/oversize/v0.1/index.json":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            try:
                self.wfile.write(b"x" * (2 * 1024 * 1024 + 1))
            except (BrokenPipeError, ConnectionResetError):
                pass
        else:
            try:
                super().do_GET()
            except (BrokenPipeError, ConnectionResetError):
                pass

    def log_message(self, *_):
        pass


class ClaimConsumerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name) / "export"
        subprocess.run([sys.executable, "-B", str(BUILD), str(self.directory)],
                       check=True, capture_output=True)
        self.index = self.directory / "v0.1/index.json"
        self.original = self.index.read_bytes()
        self.pin = sha256(self.original).hexdigest()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(
            Handler, directory=str(self.directory)))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)
        self.base = f"http://127.0.0.1:{self.server.server_port}"
        self.url = self.base + "/v0.1/index.json"

    def stop_server(self):
        self.server.shutdown()
        self.thread.join(timeout=5)
        self.server.server_close()

    def fetch(self, claim=None, pin=None, url=None):
        args = [sys.executable, "-B", str(FETCH), url or self.url,
                "--index-sha256", pin or self.pin]
        if claim is not None:
            args += ["--claim", claim]
        return subprocess.run(args, capture_output=True, timeout=10)

    def rejected(self, result):
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")

    def reindex(self, transform):
        value = json.loads(self.original)
        transform(value)
        raw = json.dumps(value).encode()
        self.index.write_bytes(raw)
        return sha256(raw).hexdigest()

    def test_fetch_index_and_exact_dossier(self):
        result = self.fetch()
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(result.stdout, self.original)
        result = self.fetch(CLAIM)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(result.stdout, (self.index.parent / f"claims/{CLAIM}.json").read_bytes())
        self.assertEqual(json.loads(result.stdout)["discovery"]["assessment"]["author_claim"], "library_derived")

    def test_fetch_all_registered_claims_and_scope_boundaries(self):
        for row in json.loads(self.original)["claims"]:
            with self.subTest(claim=row["claim_id"]):
                result = self.fetch(row["claim_id"])
                self.assertEqual(result.returncode, 0, result.stderr.decode())
                self.assertEqual(result.stdout, (self.index.parent / row["path"]).read_bytes())
                value = json.loads(result.stdout)
                self.assertFalse(value["canonical_promotion_authorized"])
                self.assertIsNone(value["preserved_replay"])

    def test_wrong_index_pin_and_modified_body_rejected(self):
        self.rejected(self.fetch(CLAIM, pin="0"*64))
        path = self.index.parent / f"claims/{CLAIM}.json"
        path.write_bytes(path.read_bytes() + b"\n")
        self.rejected(self.fetch(CLAIM))

    def test_unknown_claim_and_redirect_rejected(self):
        self.rejected(self.fetch("unknown"))
        self.rejected(self.fetch(url=self.base+"/redirect/v0.1/index.json"))

    def test_reject_unsafe_path_even_with_matching_index_pin(self):
        pin = self.reindex(lambda x: x["claims"][0].update(path="../outside.json"))
        self.rejected(self.fetch(CLAIM, pin=pin))

    def test_reject_schema_pin_and_authority_flag_even_with_matching_index_pin(self):
        pin = self.reindex(lambda x: x["schema_files"][0].update(sha256="0"*64))
        self.rejected(self.fetch(CLAIM, pin=pin))
        pin = self.reindex(lambda x: x.update(canonical_promotion_authorized=True))
        self.rejected(self.fetch(CLAIM, pin=pin))

    def test_reject_dossier_even_if_claim_pin_rewritten(self):
        path = self.index.parent / f"claims/{CLAIM}.json"
        value = json.loads(path.read_bytes())
        value["canonical_promotion_authorized"] = True
        raw = json.dumps(value).encode()
        path.write_bytes(raw)
        def change(index):
            row = next(r for r in index["claims"] if r["claim_id"] == CLAIM)
            row.update(sha256=sha256(raw).hexdigest(), size_bytes=len(raw))
        self.rejected(self.fetch(CLAIM, pin=self.reindex(change)))

    def test_reject_fabricated_canonical_records_in_zero_registry_even_with_new_pins(self):
        path = self.index.parent / f"claims/{CLAIM}.json"
        value = json.loads(path.read_bytes())
        self.assertEqual(value["canonical_records_in_registry"], 0)
        value["canonical_records_for_claim"] = [{"record_id": "fabricated",
            "claim": {"reference": {"kind": "library_entity", "value": "different-claim"}}}]
        raw = json.dumps(value).encode()
        path.write_bytes(raw)
        def change(index):
            row = next(r for r in index["claims"] if r["claim_id"] == CLAIM)
            row.update(sha256=sha256(raw).hexdigest(), size_bytes=len(raw))
        self.rejected(self.fetch(CLAIM, pin=self.reindex(change)))

    def test_reject_nonzero_canonical_registry_even_on_index_only_fetch(self):
        pin = self.reindex(lambda x: x.update(canonical_records_in_registry=1))
        self.rejected(self.fetch(pin=pin))
        self.rejected(self.fetch(CLAIM, pin=pin))

    def test_reject_oversized_declared_and_actual(self):
        oversized = b"x" * (2 * 1024 * 1024 + 1)
        self.index.write_bytes(oversized)
        self.rejected(self.fetch(pin=sha256(oversized).hexdigest()))
        self.rejected(self.fetch(pin=sha256(oversized).hexdigest(),
                                 url=self.base+"/oversize/v0.1/index.json"))

if __name__ == "__main__":
    unittest.main()
