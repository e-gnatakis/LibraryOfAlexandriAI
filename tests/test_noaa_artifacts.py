"""Small checkout with no unrelated experimental archives."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLAIM = "noaa-marine-co2-decade-contrast"


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        for folder in ("registry", "data/noaa-co2"):
            shutil.copytree(ROOT / folder, self.root / folder)
        (self.root / "scripts").mkdir()
        for name in ("noaa_evidence", "export_claim_evidence", "inspect_evidence", "search_registry"):
            shutil.copyfile(ROOT / f"scripts/{name}.py", self.root / f"scripts/{name}.py")
        self.packet = self.root / "packet.json"
        initial = self.call("export", CLAIM)
        self.assertEqual(initial.returncode, 0, initial.stderr)
        self.packet.write_bytes(initial.stdout)

    def call(self, *args):
        return subprocess.run([sys.executable, "-B", "scripts/noaa_evidence.py", *args],
                              cwd=self.root, capture_output=True, timeout=15)

    def test_scoped_success_with_no_exp019(self):
        result = self.call("verify", "claim-" + CLAIM, self.packet)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["artifacts_verified"])
        for key in ("calculation_reproduced", "independent_replication_performed",
                    "canonical_promotion_authorized", "truth_established"):
            self.assertIs(report[key], False)

    def test_missing_and_modified_files_fail_both_operations(self):
        for name in ("co2_annmean_gl.csv", "co2_mm_gl.csv", "result.json"):
            path = self.root / "data/noaa-co2" / name
            original = path.read_bytes()
            path.unlink()
            for state in ("absent", "changed"):
                if state == "changed":
                    path.write_bytes(original + b" ")
                for cmd in (("export", CLAIM), ("verify", CLAIM, self.packet)):
                    with self.subTest(name=name, state=state, operation=cmd[0]):
                        failure = self.call(*cmd)
                        self.assertEqual(failure.returncode, 2, failure.stderr)
                        self.assertIn(name.encode(), failure.stderr)
                        self.assertFalse(failure.stdout)
            path.write_bytes(original)
