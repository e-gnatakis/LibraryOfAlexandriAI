"""Portable consumers must retain registry-local evidence and edge consistency."""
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
CLAIM = "claim-exp019-correlations"
VERSIONS = (("0.1", ""), ("0.2", "_v02"), ("0.3", "_v03"))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class DossierConsistencyTest(unittest.TestCase):
    def test_public_dossier_local_consistency_all_versions(self):
        def missing_reference(value):
            value["discovery"]["assessment"]["reproduction_evidence_ids"] = ["missing-evidence-id"]

        def flipped_comparison(value):
            value["discovery"]["assessment"]["details"]["comparison_status"] = "ACCEPTED"

        def missing_endpoint(value):
            value["connected_entities"].pop()

        def unrelated_edge(value):
            # Two real endpoints, but their new edge is not incident to the selected claim.
            value["direct_relations"][0]["subject"] = value["connected_entities"][1]["id"]

        def duplicate_evidence(value):
            value["discovery"]["evidence"].append(value["discovery"]["evidence"][0])

        def incompatible_evidence(value):
            wanted = value["discovery"]["assessment"]["reproduction_evidence_ids"][0]
            evidence = next(e for e in value["discovery"]["evidence"] if e["id"] == wanted)
            evidence["type"] = "research_preprint"

        def inconsistent_history(value):
            value["discovery"]["record_status"] = "superseded"

        def duplicate_edge(value):
            value["direct_relations"].append(value["direct_relations"][0])

        def incompatible_edge(value):
            value["direct_relations"][0]["predicate"] = "reports"

        cases = {
            "missing_reproduction_evidence": missing_reference,
            "comparison_status_conflicts_with_edge": flipped_comparison,
            "missing_edge_endpoint": missing_endpoint,
            "nonincident_edge": unrelated_edge,
            "duplicate_evidence_id": duplicate_evidence,
            "incompatible_evidence_type": incompatible_evidence,
            "inconsistent_status_history": inconsistent_history,
            "duplicate_edge_id": duplicate_edge,
            "incompatible_endpoint_types": incompatible_edge,
        }
        for version, suffix in VERSIONS:
            with self.subTest(version=version), tempfile.TemporaryDirectory() as temp:
                root = Path(temp) / "export"
                subprocess.run([sys.executable, "-B", str(ROOT / f"scripts/build_claim_export{suffix}.py"),
                                str(root)], check=True, capture_output=True, timeout=30)
                folder = root / ("v" + version)
                index = folder / "index.json"
                index_raw = index.read_bytes()
                dossier = folder / "claims" / (CLAIM + ".json")
                body = dossier.read_bytes()

                server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(
                    Quiet, directory=str(root)))
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    url = f"http://127.0.0.1:{server.server_port}/v{version}/index.json"

                    def fetch(pin):
                        return subprocess.run([sys.executable, "-B",
                            str(ROOT / f"scripts/fetch_claim_export{suffix}.py"), url,
                            "--index-sha256", pin, "--claim", CLAIM],
                            capture_output=True, timeout=15)

                    real_pin = sha256(index_raw).hexdigest()
                    positive = fetch(real_pin)
                    self.assertEqual(positive.returncode, 0, positive.stderr.decode())
                    self.assertEqual(positive.stdout, body)
                    real = json.loads(body)
                    self.assertEqual(real["discovery"]["assessment"]["details"]["comparison_status"],
                                     "REJECTED")
                    for label, mutate in cases.items():
                        with self.subTest(case=label):
                            changed = json.loads(body)
                            mutate(changed)
                            bad = json.dumps(changed).encode()
                            dossier.write_bytes(bad)
                            modified = json.loads(index_raw)
                            row = next(r for r in modified["claims"] if r["claim_id"] == CLAIM)
                            row.update(sha256=sha256(bad).hexdigest(), size_bytes=len(bad))
                            raw = json.dumps(modified).encode()
                            index.write_bytes(raw)
                            # Match all pins: simulate a newly pinned *malformed* snapshot.
                            # No claim that this bypasses the original independent hash.
                            rejected = fetch(sha256(raw).hexdigest())
                            self.assertNotEqual(rejected.returncode, 0, label)
                            self.assertEqual(rejected.stdout, b"")
                    # An ordinary independently obtained pin still refuses changed bytes.
                    self.assertNotEqual(fetch(real_pin).returncode, 0)
                finally:
                    server.shutdown()
                    thread.join(timeout=5)
                    server.server_close()


if __name__ == "__main__":
    unittest.main()
