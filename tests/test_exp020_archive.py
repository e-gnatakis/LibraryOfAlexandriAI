"""Rebuild inputs and check archived reports without executing Lean or fetching data."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from run_exp020_lean import EXPERIMENT, audit, check_dependencies, packed, prepare_project
from import_lean_record import decode, stage


ARCHIVE = EXPERIMENT / "evidence" / "50598855042"


class ArchivedEvidenceTests(unittest.TestCase):
    def test_exact_members_and_source_hashes(self):
        manifest = decode((ARCHIVE / "manifest.json").read_bytes())
        actual = {p.relative_to(ARCHIVE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in ARCHIVE.rglob("*") if p.is_file() and p.name != "manifest.json"}
        self.assertEqual(actual, manifest["member_sha256"])
        self.assertEqual((ARCHIVE / "library-commit.txt").read_text().strip(),
                         "0fa0021b66748a01ba1ccc6907b9cc31fdd845e1")
        self.assertEqual(audit(), decode((ARCHIVE / "source-audit.json").read_bytes()))

    def test_restage_actual_reports_against_reconstructed_sources(self):
        for mode in ("coefficient", "control", "packed"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as work:
                project, report = prepare_project(Path(work), mode)
                folder = ARCHIVE / mode
                if mode == "packed":
                    self.assertEqual(report, json.loads((folder / "source-audit.json").read_bytes()))
                registry = packed.REGISTRY if mode == "packed" else EXPERIMENT / "registry"
                theorem = packed.THEOREM if mode == "packed" else "Exp020.coefficient_A03_B30_C12"
                check_dependencies((folder / "proof-axioms.txt").read_bytes(), theorem, mode == "packed")
                record = decode((folder / "record.json").read_bytes())
                raw = (folder / "adapter.json").read_bytes()
                self.assertEqual(record["provenance"]["source_commit"],
                                 (ARCHIVE / "axiom-commit.txt").read_text().strip())
                self.assertEqual(record["verification"]["status"],
                                 "REJECTED" if mode == "control" else "ACCEPTED")
                self.assertEqual(stage(record, raw, project, registry)["verification_records"], [record])
