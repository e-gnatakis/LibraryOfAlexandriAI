import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import candidate_overlay as overlay
import candidate_intake as intake


class CandidateOverlayTest(unittest.TestCase):
    def test_prefrozen_actual_rows_and_query_paths(self):
        raw = (ROOT / "examples/candidate-overlay/frozen-expectations.json").read_bytes()
        self.assertEqual(intake.digest(raw), "160d834b6e3bf71bd203204a860864fd984e1a997c0f8c82eb9c062b178d7921")
        frozen = json.loads(raw)
        doc = overlay.query()
        actual = []
        for row in doc["rows"]:
            h = row["synthetic_review_history"]
            c = row["separate_scoped_calculation"]
            actual.append({"id": row["candidate"]["id"], "review": row["review_status"],
                           "intake": row["calculation"]["state"], "disposition": h["latest_decision"]["declaration"]["disposition"] if h else None,
                           "open_obligations": len(row["obligations"]), "separate_calculation": c["report"]["rounding_consistency"] if c else None})
            self.assertFalse(row["canonical_promotion_authorized"])
            self.assertFalse(row["license_independently_verified"])
        self.assertEqual(actual, frozen["cases"])
        for case in frozen["query_cases"]:
            with self.subTest(case=case):
                rows = overlay.query(literal=case["query"])["rows"]
                self.assertEqual({r["candidate"]["id"]: r["matched_fields"] for r in rows}, case["matches"])
        self.assertFalse(doc["scientific_review_performed"])
        self.assertFalse(doc["graph_relations_inferred"])
        self.assertFalse(doc["canonical_promotion_authorized"])
        self.assertFalse(doc["registry_mutated"])
        self.assertFalse(doc["network_used"])

    def test_cli_json_human_and_invalid_queries(self):
        def cli(*args):
            return subprocess.run([sys.executable, "-B", str(ROOT / "scripts/candidate_overlay.py"), *args], capture_output=True)
        proc = cli("--id", overlay.CODATA_ID, "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, intake.encode(overlay.query(candidate_id=overlay.CODATA_ID)))
        selected = json.loads(proc.stdout)["rows"][0]
        self.assertEqual(selected["calculation"]["state"], "NOT_PERFORMED")
        self.assertEqual(selected["separate_scoped_calculation"]["report"]["negative_control"], "DISJOINT")
        self.assertIsNone(selected["candidate"]["evidence"][0]["license_declared"])
        self.assertIsNone(selected["synthetic_review_history"])
        human = cli().stdout.decode()
        for phrase in ("UNREVIEWED", "Separate calculation: OVERLAP", "synthetic negative control: DISJOINT", "Synthetic example disposition (not actual review): READY_FOR_INDEPENDENT_REVIEW", "OPEN obligation:", "not independently verified", "53.87775 ppm (annual comparison: 53.878 ppm)"):
            self.assertIn(phrase, human)
        self.assertEqual(cli("--query", "NOT A LISTED CANDIDATE", "--json").returncode, 0)
        for args in (("--id", "unknown"), ("--query", ""), ("--query", "\x1b[31m"), ("--query", "\u202e"), ("--query", "x"*257), ("--id", overlay.CODATA_ID, "--query", "x")):
            with self.subTest(args=args):
                p = cli(*args)
                self.assertEqual(p.returncode, 2)
                self.assertFalse(p.stdout)

    def test_missing_and_repinned_changed_archives_rejected(self):
        actual = overlay.checked
        def fail(root, path, digest):
            if path == overlay.CODATA + "result.json":
                raise FileNotFoundError(path)
            return actual(root,path,digest)
        with patch.object(overlay, "checked", side_effect=fail), self.assertRaises(FileNotFoundError):
            overlay.query()
        mutations = (
            (overlay.CODATA + "result.json", lambda d: d.update(rounding_consistency="DISJOINT")),
            (overlay.CODATA + "candidate-queue.json", lambda d: d["rows"][0]["calculation"].update(state="SCOPED_ARITHMETIC_MATCH")),
            (overlay.REVIEW + "example-history.json", lambda d: d["decisions"][0]["declaration"].update(declaration_kind="local_declaration")),
            (overlay.INTAKE + "example-review-queue.json", lambda d: d["rows"][0].update(review_status="VERIFIED")),
        )
        for path, mutate in mutations:
            doc = json.loads((ROOT / path).read_bytes()); mutate(doc); replacement = intake.encode(doc)
            pins = {**overlay.PINS, path: intake.digest(replacement)}
            def fake(root, p, digest):
                if p == path:
                    self.assertEqual(intake.digest(replacement), digest)
                    return replacement
                return actual(root,p,digest)
            with self.subTest(path=path), patch.object(overlay, "PINS", pins), patch.object(overlay, "checked", side_effect=fake), self.assertRaises(ValueError):
                overlay.query()


if __name__ == "__main__":
    unittest.main()
