"""Offline checks for EXP-020-C. The separate workflow runs the Lean kernels."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_exp020_lean as exp
import exp020_packed as packed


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


class PackedTensorTests(unittest.TestCase):
    def test_packed_sources_and_scope(self):
        challenge, solution, config, report = packed.reconstruct()
        self.assertEqual(challenge.replace(b"  decide\n", b"  rfl\n"), solution)
        self.assertEqual(challenge.count(b"Nat.xor"), 46)
        self.assertEqual(report["term_bits"], 192512)
        self.assertEqual(report["nonzero_bits"], 64)
        self.assertEqual(report["coefficient_check"]["coefficients_checked"], 4096)
        self.assertEqual(report["basis_check"]["output_bits_compared"], 4096)
        self.assertEqual(json.loads(config)["theorem_names"], [packed.THEOREM])

    def test_reference_word_has_exactly_the_schoolbook_bits(self):
        target = packed.reference_word()
        self.assertEqual(target.bit_length(), 4096)
        for word_index in range(4096):
            a, rest = divmod(word_index, 256)
            b, c = divmod(rest, 16)
            i, k = divmod(a, 4)
            l, j = divmod(b, 4)
            self.assertEqual((target >> word_index) & 1, k == l and c == 4*i+j)

    def test_swapped_terms_preserve_sum_but_fail_source_audit(self):
        terms = packed.catalog_terms()
        terms[0], terms[1] = terms[1], terms[0]
        source = exp.pinned("alphatensor-4x4-f2-rank47.txt", exp.TEXT_SHA)
        with self.assertRaisesRegex(ValueError, "term 0"):
            packed.validate_words(terms, exp.parse_source(source.decode("ascii")))

    def test_single_flipped_bit_fails_before_aggregation(self):
        terms = packed.catalog_terms()
        u, v, w = terms[21]
        terms[21] = (u, v, w ^ (1 << 6))
        source = exp.pinned("alphatensor-4x4-f2-rank47.txt", exp.TEXT_SHA)
        with self.assertRaisesRegex(ValueError, "term 21"):
            packed.validate_words(terms, exp.parse_source(source.decode("ascii")))

    def test_packed_theorem_cannot_add_axioms_to_xor(self):
        from run_exp020_lean import check_dependencies
        operator = b"'Nat.xor' depends on axioms: [propext, Classical.choice]\n"
        theorem = b"'Exp020.packed_tensor' depends on axioms: [Classical.choice, propext]\n"
        check_dependencies(operator + theorem, packed.THEOREM, True)
        for bad in (theorem, operator, operator + theorem.replace(b"propext", b"propext, sorryAx")):
            with self.assertRaises(ValueError):
                check_dependencies(bad, packed.THEOREM, True)
        with self.assertRaises(ValueError):
            check_dependencies(operator + theorem, packed.THEOREM, False)
