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


class BasisTableTests(unittest.TestCase):
    def test_exact_grid_and_semantics(self):
        import exp020_basis as basis
        from run_exp020_lean import prepare_project
        import re
        challenge, solution, config, report = basis.reconstruct()
        self.assertEqual(challenge, solution)
        self.assertEqual(json.loads(config)["theorem_names"], [basis.THEOREM])
        self.assertEqual((report["basis_pairs"], report["output_bits"]), (256, 4096))
        self.assertEqual((report["nonzero_outputs"], report["wrong_orientation_mismatches"]), (64, 48))
        source = challenge.decode("ascii")
        indices = list(range(16))
        self.assertEqual([int(x) for x in re.findall(r"f a (\d+)", source)], indices)
        self.assertEqual([int(x) for x in re.findall(r"row f (\d+)", source)], indices)
        self.assertEqual(source.count("(term 0x"), 47)
        self.assertIn("if a % 4 = b / 4 then (2 : Nat) ^ (4 * (b % 4) + a / 4) else 0", source)
        with tempfile.TemporaryDirectory() as work:
            project, audit = prepare_project(Path(work), "basis")
            self.assertEqual(audit, report)
            self.assertEqual((project / "Challenge.lean").read_bytes(), challenge)

    def test_output_convention_and_noncommuting_inputs(self):
        import exp020_basis as basis
        terms = basis.catalog_masks()
        self.assertEqual(basis.evaluate(terms, 0, 1), 16)  # E00 E01 = E01
        self.assertEqual(basis.evaluate(terms, 1, 0), 0)   # E01 E00 = 0
        self.assertEqual(basis.evaluate(terms, 4, 0), 2)   # E10 E00 = E10
        for a in range(16):
            for b in range(16):
                value = basis.evaluate(terms, a, b)
                for c in range(16):
                    q = 4*(c % 4) + c//4
                    bit = (packed.reference_word() >> (256*a+16*b+c)) & 1
                    self.assertEqual((value >> q) & 1, bit)

    def test_single_bit_damage_and_shared_extraction_error(self):
        import exp020_basis as basis
        terms = basis.catalog_masks()
        u, v, w = terms[0]
        terms[0] = (u, v, w ^ 1)
        with self.assertRaisesRegex(ValueError, "ordered"):
            basis.check_tables(terms, basis.text_masks())
        with self.assertRaisesRegex(ValueError, "basis mismatch"):
            basis.check_tables(terms, terms)
        for bits in ([0]*15, [0]*15 + [2], [True]*16):
            with self.assertRaises(ValueError):
                basis.mask(bits)


class BilinearTests(unittest.TestCase):
    def test_explicit_statement_and_fixed_masks(self):
        import exp020_bilinear as f
        from run_exp020_lean import prepare_project
        import re
        with tempfile.TemporaryDirectory() as work:
            project, audit = prepare_project(Path(work), "bilinear")
            source = (project / "Challenge.lean").read_text()
            self.assertEqual(source, (project / "Solution.lean").read_text())
            self.assertEqual(audit["basis_source_audit"]["binding"], f.basis.reconstruct()[-1]["binding"])
            self.assertIn("theorem all_products (xs ys : List (Fin 16))", source)
            self.assertNotIn("native_decide", source)
            self.assertNotIn("sorry", source)
            masks = re.findall(r"\((0x[\da-f]+), (0x[\da-f]+), (0x[\da-f]+)\)", source)
            self.assertEqual([tuple(int(x, 16) for x in t) for t in masks], f.basis.text_masks())
            self.assertEqual(json.loads((project / "comparator.json").read_bytes())["theorem_names"],
                             ["Exp020F.all_products"])

    def test_dense_sparse_and_cancelling_inputs(self):
        from itertools import product
        import random
        import exp020_basis as basis
        masks = basis.catalog_masks()
        rng = random.Random(20261220)
        examples = [[], [0], [1], [4], [0, 5, 10, 15], list(range(16)), [1, 1, 4], [9, 9]]
        pairs = list(product(examples, repeat=2))
        pairs += [(rng.choices(range(16), k=31), rng.choices(range(16), k=26)) for _ in range(64)]
        for xs, ys in pairs:
            def vector(indices):
                word = 0
                for index in indices:
                    word ^= 1 << index
                return word

            x, y = vector(xs), vector(ys)
            result = 0
            for u, v, w in masks:
                if (x & u).bit_count() % 2 and (y & v).bit_count() % 2:
                    result ^= w
            for i, j in product(range(4), repeat=2):
                ordinary = sum(xs.count(4*i+k) * ys.count(4*k+j) for k in range(4)) % 2
                self.assertEqual(result >> (4*j+i) & 1, ordinary)

    def test_exact_bilinear_dependency_profile_is_local_to_f(self):
        import exp020_bilinear as f
        from run_exp020_lean import check_dependencies
        operator = b"'Nat.xor' depends on axioms: [propext, Classical.choice]\n"
        theorem = b"'Exp020F.all_products' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
        check_dependencies(operator + theorem, f.THEOREM, True)
        for replacement in (b"sorryAx", b"Quot.sound, sorryAx"):
            with self.assertRaises(ValueError):
                check_dependencies(operator + theorem.replace(b"Quot.sound", replacement), f.THEOREM, True)
        with self.assertRaises(ValueError):
            check_dependencies(operator + theorem.replace(f.THEOREM.encode(), packed.THEOREM.encode()),
                               packed.THEOREM, True)
