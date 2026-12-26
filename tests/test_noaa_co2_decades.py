import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/analyze_noaa_co2_decades.py"
DATA = ROOT / "data/noaa-co2"

class NOAAContrastTest(unittest.TestCase):
    def test_exact_published_mean_contrast_and_monthly_check(self):
        raw = subprocess.check_output([sys.executable, "-B", str(SCRIPT)])
        result = json.loads(raw)
        self.assertEqual(result["annual"]["difference_ppm"], "53.878")
        self.assertEqual(result["monthly"]["difference_ppm"], "53.87775")
        self.assertEqual(result["monthly"]["maximum_annual_disagreement_ppm_fraction"], "7/1200")
        self.assertEqual(result["annual"]["years_per_decade"], 10)
        self.assertEqual(result["monthly"]["months_per_decade"], 120)
        self.assertFalse(result["raw_measurement_replication"])
        self.assertEqual(raw, (DATA / "result.json").read_bytes())

    def test_independent_integer_projection_and_graph_binding(self):
        import csv
        from hashlib import sha256
        from fractions import Fraction
        def rows(path):
            return list(csv.DictReader(line for line in path.read_text().splitlines()
                                       if line and not line.startswith("#")))
        periods = (range(1980, 1990), range(2010, 2020))
        annual, monthly = rows(DATA / "co2_annmean_gl.csv"), rows(DATA / "co2_mm_gl.csv")
        sums_a, sums_m = [], []
        for period in periods:
            av = [r for r in annual if int(r["year"]) in period]
            mv = [r for r in monthly if int(r["year"]) in period]
            self.assertEqual({int(r["year"]) for r in av}, set(period))
            self.assertEqual(len(av), 10)
            self.assertEqual({(int(r["year"]), int(r["month"])) for r in mv},
                             {(y, m) for y in period for m in range(1, 13)})
            self.assertEqual(len(mv), 120)
            sums_a.append(sum(int(r["mean"].replace(".", "")) for r in av))
            sums_m.append(sum(int(r["average"].replace(".", "")) for r in mv))
        self.assertEqual(Fraction(sums_a[1] - sums_a[0], 1000), Fraction("53.878"))
        self.assertEqual(Fraction(sums_m[1] - sums_m[0], 12000), Fraction("53.87775"))
        export = ROOT / "scripts/export_claim_evidence.py"
        dossier = json.loads(subprocess.check_output([sys.executable, "-B", str(export),
                             "export", "noaa-marine-co2-decade-contrast"]))
        self.assertEqual(dossier["discovery"]["assessment"]["author_claim"], "library_derived")
        self.assertEqual(dossier["discovery"]["assessment"]["independent_reproduction"], "not_performed")
        report = next(e for e in dossier["connected_entities"] if e["id"] == "artifact-noaa-global-co2-report")
        self.assertEqual(report["sha256"], sha256((DATA / "result.json").read_bytes()).hexdigest())
        self.assertEqual(dossier["canonical_records_for_claim"], [])
        self.assertFalse(dossier["canonical_promotion_authorized"])

    def test_source_pin_rejects_modified_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            changed = Path(tmp) / "changed.csv"
            changed.write_bytes((DATA / "co2_annmean_gl.csv").read_bytes() + b"\n")
            p = subprocess.run([sys.executable, "-B", str(SCRIPT), "--annual", str(changed)], capture_output=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(p.stdout, b"")

if __name__ == "__main__":
    unittest.main()
