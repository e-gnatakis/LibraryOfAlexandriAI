"""Review preflight never equates matching artifact bytes with authorization."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/audit_exp020_archive.py"
sys.path.insert(0, str(ROOT / "scripts"))


class OriginPreflightTests(unittest.TestCase):
    def test_cli_reports_missing_canonical_gates(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--review-preflight"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["format"], "LIBRARY-EXP020-REVIEW-PREFLIGHT/0.1")
        self.assertEqual(report["canonical_verification_records"], 0)
        self.assertEqual(report["origin_zips_checked"], 0)
        self.assertEqual(report["positive_candidates"], 4)
        self.assertEqual(report["negative_controls"], 1)
        self.assertFalse(report["canonical_promotion_authorized"])
        self.assertFalse(report["truth_established"])
        for c in report["candidates"]:
            self.assertFalse(c["canonical_promotion_authorized"])
            if c["review_state"] == "pending_review":
                self.assertIn("canonical_claim_missing", c["blocking_obligations"])
                self.assertIn("canonical_lean_binding_missing", c["blocking_obligations"])
                self.assertIn("independent_scientific_scope_review_pending", c["blocking_obligations"])
                self.assertIn("original_zip_not_checked", c["blocking_obligations"])

    @staticmethod
    def make_zip(path, members):
        with zipfile.ZipFile(path, "w") as archive:
            for name, value in members:
                archive.writestr(name, value)

    def test_origin_zip_verifies_preserved_subset_without_extraction(self):
        from audit_exp020_archive import check_origin_zip
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "artifact.zip"
            self.make_zip(path, [("record.json", b"proof"), ("other.json", b"extra")])
            manifest = {"original_zip_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                        "member_sha256": {"record.json": hashlib.sha256(b"proof").hexdigest()}}
            report = check_origin_zip(path, manifest)
            self.assertEqual(report["preserved_members_checked"], 1)
            self.assertEqual(report["total_zip_files"], 2)
            self.assertTrue(report["original_zip_sha256_matches"])
            self.assertEqual(list(Path(work).iterdir()), [path])

    def test_modified_zip_or_rehashed_wrong_preserved_member_fails(self):
        from audit_exp020_archive import check_origin_zip
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "artifact.zip"
            self.make_zip(path, [("record.json", b"proof")])
            manifest = {"original_zip_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                        "member_sha256": {"record.json": hashlib.sha256(b"proof").hexdigest()}}
            self.make_zip(path, [("record.json", b"altered")])
            with self.assertRaisesRegex(ValueError, "ZIP digest"):
                check_origin_zip(path, manifest)
            manifest["original_zip_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            with self.assertRaisesRegex(ValueError, "preserved member digest"):
                check_origin_zip(path, manifest)

    def test_origin_preflight_rejects_missing_original_zips(self):
        with tempfile.TemporaryDirectory() as work:
            result = subprocess.run([sys.executable, str(SCRIPT), "--review-preflight",
                                    "--origin-zip-dir", work], cwd=ROOT,
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("origin ZIP", result.stderr)
            self.assertEqual(result.stdout, "")

    def test_present_matching_binding_still_does_not_authorize_review(self):
        from audit_exp020_archive import review_preflight
        cid = "claim-exp020-c-a03-b30-c12"
        fixture = ROOT / "experiments/exp020-lean/registry/lean-bindings.json"
        binding = json.loads(fixture.read_text())
        with tempfile.TemporaryDirectory() as work:
            registry = Path(work)
            (registry / "entities.json").write_text(json.dumps({"entities": [
                {"id": cid, "type": "claim", "discovery_id": "scoped-c"}]}))
            (registry / "discoveries.json").write_text(json.dumps({"discoveries": [{"id": "scoped-c"}]}))
            (registry / "verification-records.json").write_text('{"verification_records":[]}')
            bindings = registry / "lean-bindings.json"
            bindings.write_text(json.dumps(binding))
            report = review_preflight(registry=registry)
            c = next(x for x in report["candidates"] if x["claim_id"] == cid and x["review_state"] == "pending_review")
            self.assertTrue(c["canonical_binding_exists"])
            self.assertNotIn("canonical_lean_binding_missing", c["blocking_obligations"])
            self.assertNotIn("canonical_lean_binding_mismatch", c["blocking_obligations"])
            self.assertIn("canonical_claim_binding_review_pending", c["blocking_obligations"])
            self.assertFalse(c["canonical_promotion_authorized"])
            binding[cid]["statement_digest"] = "0" * 64
            bindings.write_text(json.dumps(binding))
            report = review_preflight(registry=registry)
            c = next(x for x in report["candidates"] if x["claim_id"] == cid and x["review_state"] == "pending_review")
            self.assertIn("canonical_lean_binding_mismatch", c["blocking_obligations"])
