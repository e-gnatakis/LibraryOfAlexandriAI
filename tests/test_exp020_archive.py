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

    def test_basis_archive_matches_regenerated_inputs_and_graph(self):
        self.check_archive("basis", "50606046735", "33ccc3fe3cb262cd699cdfd5493cedfc7639fda0")

    def test_bilinear_archive_matches_regenerated_inputs_and_graph(self):
        self.check_archive("bilinear", "50685170744", "4f8f56127916c3059dab718fd740966b71a6e047")

    def check_archive(self, mode, run, revision):
        from run_exp020_lean import GENERATORS
        generator = GENERATORS[mode]
        archive = EXPERIMENT / "evidence" / run
        manifest = decode((archive / "manifest.json").read_bytes())
        actual = {p.relative_to(archive).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in archive.rglob("*") if p.is_file() and p != archive / "manifest.json"}
        self.assertEqual(actual, manifest["member_sha256"])
        self.assertEqual((archive / "library-commit.txt").read_text().strip(),
                         revision)
        folder = archive / mode
        project = folder / "project"
        with tempfile.TemporaryDirectory() as work:
            fresh, report = prepare_project(Path(work), mode)
            self.assertEqual(report, decode((folder / "source-audit.json").read_bytes()))
            self.assertEqual({p.name: p.read_bytes() for p in fresh.iterdir()},
                             {p.name: p.read_bytes() for p in project.iterdir()})
        check_dependencies((folder / "proof-axioms.txt").read_bytes(), generator.THEOREM, True)
        record = decode((folder / "record.json").read_bytes())
        raw = (folder / "adapter.json").read_bytes()
        self.assertEqual(record["provenance"]["source_commit"],
                         (archive / "axiom-commit.txt").read_text().strip())
        self.assertEqual(record["verification"]["status"], "ACCEPTED")
        self.assertEqual(stage(record, raw, project, generator.REGISTRY)["verification_records"], [record])
        check = decode((folder / "recheck.json").read_bytes())
        self.assertEqual(check["record_id"], record["record_id"])
        self.assertEqual(check["claim_id"], generator.CLAIM)
        self.assertTrue(check["consistent"])
        self.assertEqual(check["recorded_status"], "ACCEPTED")
        self.assertFalse(check["proofs_executed"] or check["truth_established"])
        registry = EXPERIMENT.parents[1] / "registry"
        discoveries = decode((registry / "discoveries.json").read_bytes())["discoveries"]
        discovery = next(d for d in discoveries if d["id"] == "alphatensor-4x4-f2-rank47")
        item = next(ev for ev in discovery["evidence"] if ev["id"] == f"ev-alphatensor-exp020-{mode}")
        self.assertIn(item["id"], discovery["assessment"]["formal_evidence_ids"])
        self.assertEqual(item["url"], manifest["run"])
        edges = decode((registry / "relations.json").read_bytes())["relations"]
        self.assertTrue(any(r["subject"] == f"artifact-alphatensor-exp020-{mode}"
                            and r["predicate"] == "provides_verification_material_for"
                            and r["object"] == "claim-alphatensor-4x4-f2-rank47"
                            and item["url"] in r["source_urls"] and item["archive_url"] in r["source_urls"]
                            for r in edges))

