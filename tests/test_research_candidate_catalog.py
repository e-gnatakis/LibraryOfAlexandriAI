import copy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import research_candidate_catalog as catalog


class ResearchCandidateCatalogTests(unittest.TestCase):
    def test_real_archives_and_distinct_statuses(self):
        view = catalog.catalog()
        self.assertEqual(view["coverage"], {"bibliographic_identities": 6, "claim_candidates": 7})
        self.assertEqual(len([r for c in view["claims"] for r in c["reports"]]), 9)
        historic = {"examples/research-candidate-catalog-v07-historical.json": "ab7b205f03cd0a3450a9512e65407fc35707f5d21d88c82e5c7b1379910bbb55",
                    "examples/safe-launcher/asset-manifest-v07-historical.json": "6ba2a3289a4e68978c873cf9c11271df48e987122acacd9ac76274dded0a9144",
                    "examples/local-acceptance/frozen-targets-v07.json": "3582719c972ea342d191dee62468dd1ca70f88d86128ef06ca67efca388506e7",
                    "examples/local-acceptance/global-local-result-v07.json": "87ff74e2aabe2b57c54d098ab87b999eda380b6efab4cc38aabb3ba8845fc2b5"}
        for path, pin in historic.items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), pin)
        for paper in view["bibliography"]:
            self.assertEqual(paper["status"], "DISCOVERED")
            self.assertIsNone(paper["claim_status"])
            self.assertEqual(paper["calculation_status"], "NOT_PERFORMED")
        for claim in view["claims"]:
            self.assertEqual(claim["review_status"], "UNREVIEWED")
            self.assertEqual(claim["calculation_status"], "NOT_PERFORMED")
            for report in claim["reports"]:
                self.assertEqual(report["status"], "ARCHIVED_SCOPED_RESULT")
                self.assertFalse(report["replayed_by_view"])
        for flag in ("report_replay_performed", "network_used", "registry_mutated",
                     "scientific_truth_established", "canonical_promotion_authorized"):
            self.assertFalse(view[flag])

    def test_search_distinct_contexts_and_no_fabricated_date(self):
        dorsey = catalog.catalog(query="10.2307/1005532")
        self.assertEqual([p["identity"] for p in dorsey["bibliography"]], ["doi:10.2307/1005532"])
        self.assertEqual([c["candidate"]["id"] for c in dorsey["claims"]],
                         ["michelson-r-ordered-sample-statistics"])
        self.assertIn("distinct declared lineage", dorsey["claims"][0]["bibliographic_context"][0]["scope"])
        ramsey = catalog.catalog(query="2607.00815v2")
        self.assertEqual([p["identity"] for p in ramsey["bibliography"]], ["arxiv:2607.00815v2"])
        self.assertIsNone(ramsey["bibliography"][0]["observations"][0]["abstract_reported_ramsey_value"])
        stefan = catalog.catalog(query="10.1063/5.0279860")
        self.assertEqual([p["identity"] for p in stefan["bibliography"]], ["doi:10.1063/5.0279860"])
        self.assertEqual([c["candidate"]["id"] for c in stefan["claims"]], ["stefan-boltzmann-codata2022-prefix-01"])
        self.assertEqual(stefan["claims"][0]["reports"][0]["sha256"], "cd19771b0b80c5f31d3ae88a9b705839ad13053861094aedf36ea789631bf2cd")
        self.assertIn("coarse premise INCONCLUSIVE", stefan["claims"][0]["reports"][0]["recorded_scope"])
        atg = catalog.catalog(query="atg-unit-distance-bridge-01")
        self.assertEqual(atg["bibliography"], [])
        self.assertEqual([c["candidate"]["id"] for c in atg["claims"]], ["atg-unit-distance-bridge-01"])
        row = atg["claims"][0]
        self.assertEqual(row["bibliographic_context"], [])
        self.assertEqual((row["review_status"], row["calculation_status"]), ("UNREVIEWED", "NOT_PERFORMED"))
        self.assertEqual(row["reports"][0]["sha256"], "f9432aa3a2d6944cae597230361cff9b54748199fbf09d6be02df76ad7436f26")
        self.assertIs(row["reports"][0]["replayed_by_view"], False)
        for text in ("Native residual identity ACCEPTED", "finite 36-pair graph", "[1/2,5] INCONCLUSIVE"):
            self.assertIn(text, row["reports"][0]["recorded_scope"])
        for text in ("non-native arithmetic", "not counterexamples under r^2=2"):
            self.assertIn(text, row["candidate"]["scope"])
        primary = [e for e in row["candidate"]["evidence"] if e["type"]=="primary_manuscript"]
        self.assertEqual([e["id"] for e in primary], ["ev-atg-dec11-manuscript", "ev-atg-unit-distance-manuscript"])
        self.assertTrue(all(e["artifact_sha256"] is None and e["license_declared"] is None for e in primary))
        n0 = catalog.catalog(query="alpoge-n0-planar-obstruction-01")
        self.assertEqual(n0["bibliography"], [])
        self.assertEqual([x["candidate"]["id"] for x in n0["claims"]], ["alpoge-n0-planar-obstruction-01"])
        n = n0["claims"][0]
        self.assertEqual(n["bibliographic_context"], [])
        self.assertEqual((n["review_status"], n["calculation_status"]), ("UNREVIEWED", "NOT_PERFORMED"))
        self.assertFalse(n["canonical_promotion_authorized"])
        self.assertEqual(n["archive"]["sha256"], "d43cf5c79beb2059782c4d7365b6d8a73b84b87c2dba871ea69da634fb366534")
        self.assertEqual(len(n["reports"]), 1)
        self.assertEqual(n["reports"][0]["sha256"], "4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983")
        self.assertEqual(n["reports"][0]["status"], "ARCHIVED_SCOPED_RESULT")
        self.assertFalse(n["reports"][0]["replayed_by_view"])
        for phrase in ("rank4 ACCEPTED", "false rank2 REJECTED", "separate lattice arithmetic"):
            self.assertIn(phrase, n["reports"][0]["recorded_scope"])
        self.assertIn("only rank of four exact rational matrices", n["candidate"]["scope"])
        self.assertIn("split rank-two Hermitian lattice also has real rank 4", n["candidate"]["scope"])
        self.assertIn("not verification of the Alpöge RH/GRH proof", n["candidate"]["limitations"][0])
        src = n["candidate"]["evidence"]
        self.assertEqual([e["artifact_sha256"] for e in src], [None, None, "d4eba295237093cb6f0906f641e81fa35f29082a9529d2b15be447c56743f34c", "4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983"])
        self.assertTrue(all(e["license_declared"] is None and e["license_source_url"] is None for e in src))
        self.assertEqual(catalog.catalog(query="absent-unique-token")["claims"], [])
        longley = next(p for p in catalog.catalog()["bibliography"] if p["identity"].startswith("doi:10.1080"))
        self.assertEqual(longley["observations"][0]["observed_utc_date"], "2026-12-26")
        self.assertNotIn("observed_utc", longley["observations"][0])

    def test_changed_artifact_and_unlisted_traversal_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "examples/manual-bibliography", root / "examples/manual-bibliography")
            shutil.copytree(ROOT / "examples/manual-paper-candidates", root / "examples/manual-paper-candidates")
            manifest = root / catalog.MANIFEST
            shutil.copyfile(ROOT / catalog.MANIFEST, manifest)
            for name in ("count-catcher-nohint-report.json", "atg-unit-distance-bridge-report.json", "alpoge-n0-planar-obstruction-report.json", "alpoge-n0-planar-obstruction-claim.json"):
                with self.subTest(name=name):
                    target = root / "examples/manual-bibliography" / name
                    target.write_bytes(target.read_bytes() + b" ")
                    with self.assertRaisesRegex(ValueError, "pin mismatch"):
                        catalog.catalog(root)
                    shutil.copyfile(ROOT / target.relative_to(root), target)
            data = json.loads(manifest.read_bytes())
            for path in ("examples/manual-bibliography/../count-catcher-v1.json", "registry/entities.json"):
                with self.subTest(path=path):
                    changed = copy.deepcopy(data)
                    changed["bibliography"][0]["path"] = path
                    raw = json.dumps(changed).encode()
                    manifest.write_bytes(raw)
                    with self.assertRaisesRegex(ValueError, "pin mismatch"):
                        catalog.catalog(root)
                    with patch.object(catalog, "PIN", hashlib.sha256(raw).hexdigest()):
                        with self.assertRaisesRegex(ValueError, "unsafe catalog path"):
                            catalog.catalog(root)

    def test_duplicate_identity_and_report_binding_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "examples/manual-bibliography", root / "examples/manual-bibliography")
            shutil.copytree(ROOT / "examples/manual-paper-candidates", root / "examples/manual-paper-candidates")
            manifest = root / catalog.MANIFEST
            data = json.loads((ROOT / catalog.MANIFEST).read_bytes())
            duplicate = copy.deepcopy(data["bibliography"][0])
            dest = root / "examples/manual-paper-candidates/duplicate.json"
            shutil.copyfile(root / duplicate["path"], dest)
            duplicate["path"] = str(dest.relative_to(root))
            changed = copy.deepcopy(data)
            changed["bibliography"].append(duplicate)
            raw = json.dumps(changed).encode()
            manifest.write_bytes(raw)
            with patch.object(catalog, "PIN", hashlib.sha256(raw).hexdigest()):
                with self.assertRaisesRegex(ValueError, "duplicate bibliographic identity"):
                    catalog.catalog(root)
            changed = copy.deepcopy(data)
            changed["claims"][0]["reports"], changed["claims"][1]["reports"] = (
                changed["claims"][1]["reports"], changed["claims"][0]["reports"])
            raw = json.dumps(changed).encode()
            manifest.write_bytes(raw)
            with patch.object(catalog, "PIN", hashlib.sha256(raw).hexdigest()):
                with self.assertRaisesRegex(ValueError, "must bind one declared evidence item"):
                    catalog.catalog(root)
            changed = copy.deepcopy(data)
            changed["claims"][-1]["reports"], changed["claims"][-2]["reports"] = (
                changed["claims"][-2]["reports"], changed["claims"][-1]["reports"])
            raw = json.dumps(changed).encode()
            manifest.write_bytes(raw)
            with patch.object(catalog, "PIN", hashlib.sha256(raw).hexdigest()):
                with self.assertRaisesRegex(ValueError, "must bind one declared evidence item"):
                    catalog.catalog(root)
