"""Offline checks for EXP-020-C. The separate workflow runs the Lean kernels."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_exp020_lean as exp


class LeanCoefficientTests(unittest.TestCase):
    def test_both_pinned_encodings_and_checked_in_modules(self):
        result = exp.audit()
        self.assertEqual(result["active_terms"], [21, 22, 26, 27, 29, 30])
        self.assertEqual(result["parity"], 0)
        self.assertEqual(result["triples_checked"], 47)

    def test_wrong_output_orientation_also_has_zero_parity(self):
        data = json.loads((exp.FIXTURES / "alphatensor-matmulcatalog-scheme.json").read_bytes())
        wrong = [(u[3], v[12], w[6]) for u, v, w in zip(data["u"], data["v"], data["w"])]
        self.assertEqual(sum(a*b*c for a, b, c in wrong) % 2, 0)
        with self.assertRaisesRegex(ValueError, "ordered triples"):
            exp.check_rows(wrong, exp.text_rows())
        with self.assertRaisesRegex(ValueError, "contributing terms"):
            exp.check_rows(wrong, wrong)

    def test_inactive_bit_change_is_detected_even_if_parity_survives(self):
        rows = exp.text_rows()
        self.assertEqual(rows[0], (0, 0, 0))
        rows[0] = (1, 0, 0)
        with self.assertRaisesRegex(ValueError, "ordered triples"):
            exp.check_rows(exp.catalog_rows(), rows)

    def test_change_to_statement_solution_or_policy_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("Challenge.lean", "Solution.lean", "comparator.json"):
                with self.subTest(file=name):
                    copy = shutil.copytree(exp.PROJECT, Path(tmp) / name,
                                           ignore=shutil.ignore_patterns(".lake"))
                    path = copy / name
                    path.write_bytes(path.read_bytes() + b" ")
                    with self.assertRaises(ValueError):
                        exp.audit(copy)
