import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/finite_noaa_transfer.py"
ARCHIVE = ROOT / "experiments/finite-noaa"

class FiniteNoaaTransferTest(unittest.TestCase):
    def test_exact_frozen_projection(self):
        raw = subprocess.check_output([sys.executable, "-B", str(SCRIPT), "design"])
        self.assertEqual(raw, (ARCHIVE/"design.json").read_bytes())
        d = json.loads(raw)
        self.assertEqual(d["annual_mean_millippm"], [345161, 399039])
        self.assertEqual(d["difference_millippm"], 53878)
        self.assertEqual([x["expected_status"] for x in d["cases"]], ["ACCEPTED", "REJECTED"])
        self.assertTrue(d["cases"][1]["synthetic_negative"])
        self.assertFalse(d["raw_measurement_replication"])

if __name__ == "__main__":
    unittest.main()
