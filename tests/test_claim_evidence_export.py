"""Contract tests for the portable, read-only claim export."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/export_claim_evidence.py"


def call(*args):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], cwd=ROOT,
                          capture_output=True, check=False)


class ClaimExportTest(unittest.TestCase):
    def export(self, claim, *flags):
        result = call("export", claim, *flags)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        return result.stdout, json.loads(result.stdout)

    def test_every_registered_discovery_exports_and_verifies(self):
        discoveries = json.loads((ROOT / "registry/discoveries.json").read_text())["discoveries"]
        self.assertGreaterEqual(len(discoveries), 7)
        with tempfile.TemporaryDirectory() as tmp:
            packet = Path(tmp) / "dossier.json"
            for discovery in discoveries:
                with self.subTest(claim=discovery["id"]):
                    raw, value = self.export(discovery["id"])
                    self.assertEqual(value["discovery"], discovery)
                    packet.write_bytes(raw)
                    verified = call("verify", discovery["id"], str(packet))
                    self.assertEqual(verified.returncode, 0, verified.stderr.decode())

    def test_exact_snapshot_and_alias(self):
        raw, value = self.export("exp019-correlations")
        self.assertEqual(raw, self.export("claim-exp019-correlations")[0])
        self.assertEqual(value["format"], "LIBRARY-CLAIM-EVIDENCE/0.1")
        self.assertEqual(value["claim_entity"]["id"], "claim-exp019-correlations")
        self.assertEqual(value["discovery"]["id"], "exp019-correlations")
        for entry in value["registry_sources"]:
            self.assertEqual(entry["sha256"], sha256((ROOT / entry["path"]).read_bytes()).hexdigest())
        edges = json.loads((ROOT / "registry/relations.json").read_text())["relations"]
        expected = [e for e in edges if "claim-exp019-correlations" in (e["subject"], e["object"])]
        self.assertEqual(value["direct_relations"], sorted(expected, key=lambda x: x["id"]))
        self.assertEqual(value["staged_evidence"]["exact_target"][0]["recorded_status"], "REJECTED")
        self.assertEqual(value["staged_evidence"]["topic_only"], [])
        self.assertEqual(value["canonical_records_for_claim"], [])
        self.assertFalse(value["canonical_promotion_authorized"])
        self.assertIsNone(value["preserved_replay"])

    def test_alphatensor_scope_boundaries(self):
        _, value = self.export("alphatensor-4x4-f2-rank47")
        self.assertEqual(value["staged_evidence"]["exact_target"], [])
        topic = value["staged_evidence"]["topic_only"]
        self.assertEqual(len(topic), 5)
        self.assertEqual(sum(row["recorded_status"] == "REJECTED" for row in topic), 1)
        self.assertTrue(all(not row["canonical_promotion_authorized"] for row in topic))
        paths = {p["path"]: p["sha256"] for p in value["experimental_source_files"]}
        for row in topic:
            files = row["evidence"]["local_files"]
            for path in files.values() if isinstance(files, dict) else files:
                self.assertEqual(paths[path], sha256((ROOT / path).read_bytes()).hexdigest())

    def test_unrelated_claim_does_not_inherit_candidates(self):
        _, value = self.export("alphaevolve-4x4-complex-matmul-48")
        self.assertEqual(value["staged_evidence"], {"exact_target": [], "topic_only": []})
        self.assertEqual(value["experimental_source_files"], [])

    def test_actual_preserved_replay(self):
        _, value = self.export("exp019-correlations", "--replay-preserved")
        report = value["preserved_replay"]
        self.assertEqual((report["expected"], report["matched"], report["mismatched"], report["status"]),
                         (27600, 2710, 24890, "REJECTED"))
        self.assertFalse(report["raw_strain_rerun"])
        self.assertFalse(report["truth_established"])
        _, other = self.export("exp019-qmaps", "--replay-preserved")
        self.assertEqual((other["preserved_replay"]["matched"], other["preserved_replay"]["mismatched"]),
                         (18400, 0))

    def test_verify_rejects_mutation_and_wrong_claim(self):
        raw, value = self.export("exp019-correlations")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bundle.json"
            path.write_bytes(raw)
            result = call("verify", "exp019-correlations", str(path))
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            self.assertEqual(json.loads(result.stdout)["status"], "MATCHES_LOCAL_SNAPSHOT")
            self.assertNotEqual(call("verify", "exp019-qmaps", str(path)).returncode, 0)
            value["staged_evidence"]["exact_target"][0]["recorded_status"] = "ACCEPTED"
            path.write_text(json.dumps(value))
            result = call("verify", "exp019-correlations", str(path))
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")

    def test_verify_replay_requires_explicit_same_mode(self):
        raw, value = self.export("exp019-qmaps", "--replay-preserved")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bundle.json"
            path.write_bytes(raw)
            result = call("verify", "exp019-qmaps", str(path), "--replay-preserved")
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            self.assertTrue(json.loads(result.stdout)["preserved_replay_performed"])
            self.assertNotEqual(call("verify", "exp019-qmaps", str(path)).returncode, 0)
            value["preserved_replay"]["matched"] -= 1
            path.write_text(json.dumps(value))
            self.assertNotEqual(call("verify", "exp019-qmaps", str(path), "--replay-preserved").returncode, 0)

    def test_received_symlink_and_fifo_rejected(self):
        import os
        raw, _ = self.export("exp019-qmaps")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bundle.json"
            path.write_bytes(raw)
            link = Path(tmp) / "link.json"
            try:
                link.symlink_to(path)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unsupported")
            self.assertNotEqual(call("verify", "exp019-qmaps", str(link)).returncode, 0)
            if hasattr(os, "mkfifo"):
                fifo = Path(tmp) / "fifo.json"
                os.mkfifo(fifo)
                result = subprocess.run([sys.executable, "-B", str(SCRIPT), "verify",
                                         "exp019-qmaps", str(fifo)], capture_output=True, timeout=5)
                self.assertNotEqual(result.returncode, 0)

    def test_verify_rejects_duplicate_members_and_extra_metadata(self):
        raw, value = self.export("exp019-qmaps")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bundle.json"
            path.write_bytes(b'{"format":"LIBRARY-CLAIM-EVIDENCE/0.1",' + raw[1:])
            self.assertNotEqual(call("verify", "exp019-qmaps", str(path)).returncode, 0)
            value["credit"] = "unreviewed"
            path.write_text(json.dumps(value))
            self.assertNotEqual(call("verify", "exp019-qmaps", str(path)).returncode, 0)

    def test_verify_rejects_source_drift_even_outside_selected_claim(self):
        import shutil
        raw, _ = self.export("exp019-qmaps")
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "checkout"
            copy.mkdir()
            for name in ("scripts", "registry", "experiments", "data"):
                shutil.copytree(ROOT / name, copy / name)
            dossier = Path(tmp) / "original.json"
            dossier.write_bytes(raw)
            registry = copy / "registry/repositories.json"
            registry.write_bytes(registry.read_bytes() + b"\n")  # same meaning, different source bytes
            result = subprocess.run([sys.executable, "-B", str(copy / SCRIPT.relative_to(ROOT)),
                                     "verify", "exp019-qmaps", str(dossier)],
                                    cwd=copy, capture_output=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")

    def test_unknown_claim_and_unsupported_replay_fail_closed(self):
        for args in (("export", "not-a-claim"), ("export", "claim-exp020-f-bilinear-f2"),
                     ("export", "alphaevolve-4x4-complex-matmul-48", "--replay-preserved")):
            result = call(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
