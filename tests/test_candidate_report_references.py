import copy
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import candidate_report_references as refs
import research_candidate_catalog as catalog
import candidate_intake as intake

DIST = "alpoge-n0-planar-distortion-01"
OBSTRUCTION = "alpoge-n0-planar-obstruction-01"
DIGEST = "4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983"


class CandidateReportReferenceTests(unittest.TestCase):
    def test_exact_public_reference_and_reverse(self):
        result = refs.references(DIST)
        self.assertEqual(result["manifest_sha256"], catalog.PIN)
        self.assertEqual(result["status"], "MATCHES_PRESENT")
        self.assertEqual(result["incoming_report_references"], [])
        matches = [r for r in result["outgoing_declared_evidence"] if r["archived_reports"]]
        self.assertEqual(len(matches), 1)
        match = matches[0]; consumer = match["declared_reference"]; report = match["archived_reports"][0]
        self.assertEqual((match["artifact_sha256"], match["match_status"]), (DIGEST, "EXACT_REFERENCE_MATCH"))
        self.assertEqual(match["source_url"], "https://github.com/e-gnatakis/AXIOM/blob/96af1ba9774158ae03ee2ee2cfad27008aa82675/research/atg-alpoge-n0-bridge/report.json")
        self.assertEqual((consumer["candidate_id"], consumer["evidence_id"], consumer["role"]),
                         (DIST, "ev-alpoge-n0-distortion-predecessor-report", "declared_evidence"))
        self.assertEqual((report["candidate_id"], report["evidence_id"], report["role"]),
                         (OBSTRUCTION, "ev-alpoge-n0-axiom-report", "archived_report"))
        self.assertEqual(consumer["candidate_sha256"], "8fd5d38ed7894509909be9835173592917d5a802f040fa2c07167a7e5a0b43df")
        self.assertEqual(report["candidate_sha256"], "d43cf5c79beb2059782c4d7365b6d8a73b84b87c2dba871ea69da634fb366534")
        self.assertIn("prior rank obstruction only", consumer["recorded_scope"])
        self.assertIn("Native exact rational rank only", report["recorded_scope"])
        for role in (consumer, report):
            self.assertEqual((role["review_status"], role["calculation_status"]), ("UNREVIEWED", "NOT_PERFORMED"))
        self.assertEqual(report["status"], "ARCHIVED_SCOPED_RESULT")
        self.assertIs(report["replayed_by_view"], False)
        reverse = refs.references(OBSTRUCTION)
        self.assertEqual(reverse["incoming_report_references"], [match])
        self.assertFalse(any(r["archived_reports"] for r in reverse["outgoing_declared_evidence"]))
        for flag in ("report_replay_performed", "network_used", "registry_mutated", "scientific_dependency_inferred",
                     "scientific_truth_established", "canonical_promotion_authorized", "source_identity_authenticated"):
            self.assertIs(result[flag], False)

    def test_no_match_no_digest_self_archive_and_unknown(self):
        result = refs.references("stefan-boltzmann-codata2022-prefix-01")
        self.assertEqual(result["status"], "NO_CROSS_CANDIDATE_MATCH")
        self.assertEqual(result["incoming_report_references"], [])
        self.assertEqual({r["match_status"] for r in result["outgoing_declared_evidence"]},
                         {"NO_DIGEST", "NO_CROSS_CANDIDATE_MATCH"})
        self.assertFalse(any(r["archived_reports"] for r in result["outgoing_declared_evidence"]))
        with self.assertRaisesRegex(ValueError, "unknown exact"):
            refs.references("alpoge-n0")

    def test_both_exact_fields_required_and_ambiguity_retained(self):
        base = catalog.catalog()
        for field in ("artifact_sha256", "url"):
            view = copy.deepcopy(base)
            consumer = next(c for c in view["claims"] if c["candidate"]["id"] == DIST)
            consumer["candidate"]["evidence"][0][field] = "0" * 64 if field == "artifact_sha256" else "https://example.invalid/other"
            self.assertEqual(refs.resolve(view, DIST)["status"], "NO_CROSS_CANDIDATE_MATCH")
        view = copy.deepcopy(base)
        provider = copy.deepcopy(next(c for c in view["claims"] if c["candidate"]["id"] == OBSTRUCTION))
        provider["candidate"]["id"] = "synthetic-second-provider"
        view["claims"].append(provider)
        match = next(r for r in refs.resolve(view, DIST)["outgoing_declared_evidence"] if r["archived_reports"])
        self.assertEqual(match["match_status"], "AMBIGUOUS_REFERENCE_MATCH")
        self.assertEqual([r["candidate_id"] for r in match["archived_reports"]], [OBSTRUCTION, "synthetic-second-provider"])
        self.assertIn(match, refs.resolve(view, OBSTRUCTION)["incoming_report_references"])

    def test_tampered_manifest_and_report_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("manual-bibliography", "manual-paper-candidates"):
                shutil.copytree(ROOT / "examples" / folder, root / "examples" / folder)
            manifest = root / catalog.MANIFEST
            shutil.copyfile(ROOT / catalog.MANIFEST, manifest)
            self.assertEqual(refs.references(DIST, root), refs.references(DIST))
            paths = [manifest, root / "examples/manual-bibliography/alpoge-n0-planar-obstruction-report.json"]
            for path in paths:
                raw = path.read_bytes(); path.write_bytes(raw + b" ")
                with self.assertRaisesRegex(ValueError, "pin mismatch"):
                    refs.references(DIST, root)
                path.write_bytes(raw)

    def test_cli_and_catalog_backwards_compatible(self):
        def cli(script, *args):
            return subprocess.run([sys.executable, "-B", str(ROOT / "scripts" / script), *args],
                                  capture_output=True, check=False)
        valid = cli("candidate_report_references.py", DIST)
        self.assertEqual(valid.returncode, 0)
        self.assertEqual(valid.stdout, intake.encode(refs.references(DIST)))
        invalid = cli("candidate_report_references.py", "alpoge-n0")
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, b"")
        prior = cli("research_candidate_catalog.py")
        self.assertEqual(prior.returncode, 0)
        self.assertEqual(prior.stdout, (ROOT / "web/research-candidates.json").read_bytes())
        self.assertEqual(hashlib.sha256(prior.stdout).hexdigest(), "b93647c267ee3daee0cfc5649a0a7607e3d11e7886d8fd1f308d24b42f3f2168")


if __name__ == "__main__":
    unittest.main()
