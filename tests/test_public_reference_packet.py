import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import public_reference_packet as packet
import candidate_intake as intake
import candidate_report_references as refs


class PublicReferencePacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = intake.encode(refs.references(packet.CANDIDATE))
        cls.report = (ROOT / packet.REPORT_PATH).read_bytes()

    def test_exact_frozen_public_manifest_and_payloads(self):
        raw = packet.produce()
        self.assertEqual(len(raw), 14896)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), packet.ENVELOPE_SHA)
        env = json.loads(raw)
        manifest = base64.b64decode(env["manifest_base64"], validate=True)
        self.assertEqual(len(manifest), 473)
        self.assertEqual(hashlib.sha256(manifest).hexdigest(), packet.MANIFEST_SHA)
        descriptors = json.loads(manifest)["artifacts"]
        self.assertEqual([x["role"] for x in descriptors], ["library-reference", "archived-report"])
        for item, descriptor, original in zip(env["supplied"], descriptors, (self.reference, self.report), strict=True):
            self.assertEqual(item["role"], descriptor["role"])
            self.assertEqual(item["content_id"], descriptor["content_id"])
            self.assertEqual(base64.b64decode(item["raw_base64"], validate=True), original)
        view = json.loads(self.reference)
        match = next(r for r in view["outgoing_declared_evidence"] if r["archived_reports"])
        self.assertEqual(match["artifact_sha256"], packet.REPORT_SHA)
        self.assertEqual(match["match_status"], "EXACT_REFERENCE_MATCH")
        self.assertEqual(match["archived_reports"][0]["status"], "ARCHIVED_SCOPED_RESULT")
        self.assertIs(match["archived_reports"][0]["replayed_by_view"], False)
        for row in (match["declared_reference"], match["archived_reports"][0]):
            self.assertEqual((row["review_status"], row["calculation_status"]), ("UNREVIEWED", "NOT_PERFORMED"))
        for key in ("report_replay_performed", "scientific_dependency_inferred", "source_identity_authenticated", "scientific_truth_established", "canonical_promotion_authorized"):
            self.assertIs(view[key], False)

    def test_tamper_and_role_swap_refused(self):
        changed_ref = bytes([self.reference[0] ^ 1]) + self.reference[1:]
        changed_report = bytes([self.report[0] ^ 1]) + self.report[1:]
        view = json.loads(self.reference)
        view["source_identity_authenticated"] = True
        for a, b in ((changed_ref, self.report), (self.reference, changed_report),
                     (self.report, self.reference), (intake.encode(view), self.report)):
            with self.subTest(a=len(a), b=len(b)):
                with self.assertRaisesRegex(ValueError, "fixed public payload"):
                    packet.packet(a, b)

    def test_manifest_and_envelope_pin_refusal(self):
        for name in ("MANIFEST_SHA", "ENVELOPE_SHA"):
            with self.subTest(name=name), patch.object(packet, name, "0" * 64):
                with self.assertRaisesRegex(ValueError, "fixed (manifest|envelope) differs"):
                    packet.produce()

    def test_cli_no_paths_and_existing_resolver_unchanged(self):
        cli = [sys.executable, "-B", str(ROOT / "scripts/public_reference_packet.py")]
        actual = subprocess.run(cli, capture_output=True, check=True)
        self.assertEqual(actual.stdout, packet.produce())
        refused = subprocess.run(cli + ["/arbitrary/path"], capture_output=True)
        self.assertNotEqual(refused.returncode, 0)
        self.assertEqual(refused.stdout, b"")
        self.assertEqual(hashlib.sha256(self.reference).hexdigest(), packet.REFERENCE_SHA)


if __name__ == "__main__":
    unittest.main()
