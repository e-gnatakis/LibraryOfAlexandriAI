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

    def test_archived_record_pins_and_portable_schema_without_execution(self):
        from hashlib import sha256
        sys.path.insert(0,str(ROOT/"scripts"))
        from validate_registry import check_canonical_admission, verification_record_errors
        folder=ARCHIVE/"archive"
        raw=(folder/"manifest.json").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),"53b0a543c56719575a3f7ee018e7a7c11e52181da1c20db69ec83d83efab2033")
        manifest=json.loads(raw)
        for name,pin in manifest["files"].items():
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(),pin)
        entities=json.loads((ROOT/"registry/entities.json").read_bytes())["entities"]
        schema=json.loads((ROOT/"registry/verification-record.schema.json").read_bytes())
        for case in ("accepted","negative"):
            record=json.loads((folder/case/"record.json").read_bytes())
            doc={"schema_version":"0.1","last_updated":"2026-12-26","verification_records":[record]}
            self.assertEqual(verification_record_errors(doc,schema,entities),[])
            self.assertTrue(verification_record_errors(doc,schema,entities,require_library_claim=True))
            with self.assertRaises(ValueError):
                check_canonical_admission(record,{})
        self.assertEqual(json.loads((ROOT/"registry/verification-records.json").read_bytes())["verification_records"],[])

if __name__ == "__main__":
    unittest.main()
