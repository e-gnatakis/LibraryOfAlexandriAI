import tempfile
import unittest
from pathlib import Path

from scripts.audit_exp019_followup import BANDS, load_archive, measure, strict_json


class FollowupAuditTest(unittest.TestCase):
    def test_exact_bytes_distinguish_signed_zero_and_one_ulp(self):
        one_ulp = float.fromhex("0x1.0000000000001p+0")
        a = {"r1": {"correlation": {band: 0.0 for band in BANDS}},
             "r2": {"correlation": {band: 1.0 for band in BANDS}}}
        b = {"r1": {"diagnostic": {band: -0.0 for band in BANDS}},
             "r2": {"diagnostic": {band: one_ulp for band in BANDS}}}
        result = measure(a, b, "correlation", "diagnostic")
        for value in result.values():
            self.assertEqual(value["exact"], 0)
            self.assertEqual(value["different"], 2)
            self.assertEqual(value["max_abs_difference"], 2 ** -52)

    def test_reject_different_keys(self):
        with self.assertRaisesRegex(ValueError, "keysets"):
            measure({"r1": {}}, {"r2": {}}, "x", "y")

    def test_reject_duplicate_and_nonfinite_json(self):
        for data in (b'{"x":1,"x":2}', b'{"x":NaN}'):
            with self.subTest(data=data), self.assertRaises(ValueError):
                strict_json(data)

    def test_archive_pin_rejects_modified_file_before_zip_parsing(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "not-the-pinned.zip"
            p.write_bytes(b"not original ZIP")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                load_archive("baseline", p)
