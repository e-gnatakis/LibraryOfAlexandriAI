"""Review intake is deterministic, fail-closed and never canonical promotion."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/audit_exp020_archive.py"
EVIDENCE = ROOT / "experiments/exp020-lean/evidence"


def invoke(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          cwd=ROOT, capture_output=True, text=True)


class ReviewBundleTests(unittest.TestCase):
    def generate(self):
        result = invoke("--review-bundle")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout, json.loads(result.stdout)

    def test_exact_candidates_and_control_preserve_source_bytes(self):
        canonical = ROOT / "registry/verification-records.json"
        before = canonical.read_bytes()
        raw, bundle = self.generate()
        self.assertEqual(raw, self.generate()[0])
        self.assertEqual(bundle["format"], "LIBRARY-EXP020-REVIEW-BUNDLE/0.1")
        self.assertEqual(bundle["candidate_counts"], {"negative_control_only": 1, "pending_review": 4})
        self.assertFalse(bundle["canonical_registry_modified"])
        self.assertFalse(bundle["truth_established"])
        self.assertFalse(bundle["proofs_executed"])
        for candidate in bundle["candidates"]:
            source = candidate["source"]
            record_bytes = (EVIDENCE / source["record_path"]).read_bytes()
            self.assertEqual(candidate["record"], json.loads(record_bytes))
            self.assertEqual(source["record_sha256"], hashlib.sha256(record_bytes).hexdigest())
            self.assertFalse(candidate["canonical_promotion_authorized"])
            self.assertTrue(candidate["review_gates"])
            self.assertTrue(all(gate["status"] == "not_reviewed" for gate in candidate["review_gates"]))
            expected = ("negative_control_only" if candidate["record"]["verification"]["status"] == "REJECTED"
                        else "pending_review")
            self.assertEqual(candidate["review_state"], expected)
        self.assertEqual(canonical.read_bytes(), before)

    def test_recheck_reconstructs_exact_review_bundle(self):
        raw, bundle = self.generate()
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "bundle.json"
            path.write_text(raw)
            result = invoke("--check-review-bundle", path)
            self.assertEqual(result.returncode, 0, result.stderr)
            check = json.loads(result.stdout)
            self.assertTrue(check["consistent"])
            self.assertEqual(check["candidates_checked"], 5)
            self.assertEqual(check["bundle_sha256"], bundle["bundle_sha256"])
            self.assertFalse(check["proofs_executed"])
            self.assertFalse(check["truth_established"])

    def test_self_rehashed_promotion_or_modified_record_cannot_pass(self):
        for mutation in ("promotion", "record", "control"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as work:
                _, bundle = self.generate()
                if mutation == "promotion":
                    bundle["candidates"][0]["canonical_promotion_authorized"] = True
                    bundle["candidates"][0]["review_gates"][0]["status"] = "passed"
                elif mutation == "record":
                    bundle["candidates"][0]["record"]["limitations"] = ["forged"]
                else:
                    control = next(x for x in bundle["candidates"] if x["review_state"] == "negative_control_only")
                    control["review_state"] = "pending_review"
                bundle.pop("bundle_sha256")
                bundle["bundle_sha256"] = hashlib.sha256(json.dumps(
                    bundle, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                    allow_nan=False).encode()).hexdigest()
                path = Path(work) / "bundle.json"
                path.write_text(json.dumps(bundle))
                result = invoke("--check-review-bundle", path)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("review bundle differs", result.stderr.lower())
                self.assertEqual(result.stdout, "")

    def test_duplicate_json_key_is_rejected(self):
        raw, _ = self.generate()
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "bundle.json"
            path.write_text(raw.replace('"format":', '"format":"forged", "format":', 1))
            result = invoke("--check-review-bundle", path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("duplicate JSON key", result.stderr)
            self.assertEqual(result.stdout, "")
