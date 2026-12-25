"""Public archive-audit entry point and fail-closed provenance checks."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "experiments/exp020-lean/evidence"
SCRIPT = ROOT / "scripts/audit_exp020_archive.py"


class ArchiveAuditTests(unittest.TestCase):
    def run_audit(self, evidence=EVIDENCE):
        return subprocess.run([sys.executable, str(SCRIPT), "--evidence", str(evidence)],
                              cwd=ROOT, capture_output=True, text=True)

    def test_cli_audits_five_records_and_keeps_scope_explicit(self):
        canonical = ROOT / "registry/verification-records.json"
        before = canonical.read_bytes()
        result = self.run_audit()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["archive_runs"], 3)
        self.assertEqual(report["records_checked"], 5)
        self.assertEqual(report["recorded_status_counts"], {"ACCEPTED": 4, "REJECTED": 1})
        self.assertEqual(report["archive_members_checked"], 39)
        self.assertFalse(report["proofs_executed"])
        self.assertFalse(report["truth_established"])
        self.assertFalse(report["canonical_registry_modified"])
        self.assertEqual(canonical.read_bytes(), before)
        control = next(x for x in report["records"] if x["mode"] == "control")
        self.assertEqual(control["recorded_status"], "REJECTED")
        self.assertTrue(control["negative_control"])
        self.assertTrue(all(x["offline_consistency"] for x in report["records"]))
        self.assertEqual(len({x["record_id"] for x in report["records"]}), 5)

    def test_modified_archived_report_fails_without_success_output(self):
        with tempfile.TemporaryDirectory() as work:
            folder = shutil.copytree(EVIDENCE, Path(work) / "evidence")
            adapter = folder / "50598855042/coefficient/adapter.json"
            adapter.write_bytes(adapter.read_bytes() + b"\n")
            result = self.run_audit(folder)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("member", result.stderr.lower())
            self.assertEqual(result.stdout, "")

    def test_rewritten_manifest_cannot_rebless_modified_member(self):
        with tempfile.TemporaryDirectory() as work:
            folder = shutil.copytree(EVIDENCE, Path(work) / "evidence")
            run = folder / "50598855042"
            adapter = run / "coefficient/adapter.json"
            adapter.write_bytes(adapter.read_bytes() + b"\n")
            manifest = run / "manifest.json"
            document = json.loads(manifest.read_text())
            document["member_sha256"]["coefficient/adapter.json"] = hashlib.sha256(adapter.read_bytes()).hexdigest()
            manifest.write_text(json.dumps(document))
            result = self.run_audit(folder)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("manifest digest", result.stderr.lower())
            self.assertEqual(result.stdout, "")

    def test_extra_or_missing_archive_members_fail_closed(self):
        for change in ("extra", "removed"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as work:
                folder = shutil.copytree(EVIDENCE, Path(work) / "evidence")
                run = folder / "50598855042"
                if change == "extra":
                    (run / "unexpected.json").write_text("{}")
                else:
                    (run / "coefficient/proof-axioms.txt").unlink()
                result = self.run_audit(folder)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("member", result.stderr.lower())
                self.assertEqual(result.stdout, "")

    def test_symlink_member_is_rejected(self):
        with tempfile.TemporaryDirectory() as work:
            folder = shutil.copytree(EVIDENCE, Path(work) / "evidence")
            run = folder / "50598855042"
            target = run / "coefficient/adapter.json"
            original = EVIDENCE / "50598855042/coefficient/adapter.json"
            target.unlink()
            target.symlink_to(original)
            result = self.run_audit(folder)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("symlink", result.stderr.lower())
            self.assertEqual(result.stdout, "")

    def test_missing_expected_archive_run_fails_closed(self):
        with tempfile.TemporaryDirectory() as work:
            folder = shutil.copytree(EVIDENCE, Path(work) / "evidence")
            shutil.rmtree(folder / "50598855042")
            result = self.run_audit(folder)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("archive run", result.stderr.lower())
            self.assertEqual(result.stdout, "")
