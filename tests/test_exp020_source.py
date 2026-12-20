"""Offline regression checks. CI separately retrieves the real upstream archive."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import exp020_source as source


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.data = source.fixture_members()["text"]

    def test_reconstruct_pinned_member_and_archived_challenge(self):
        self.assertEqual(self.data, source.fixture_members()["catalog"])
        self.assertEqual(sha256(self.data).hexdigest(), source.NPY_SHA)
        result, challenge = source.audit(self.data)
        self.assertEqual(result, json.loads(source.RESULT.read_bytes()))
        self.assertEqual(result["ones"], 450)
        self.assertEqual(challenge, source.bilinear.reconstruct()[0])

    def test_unpinned_input_never_reaches_zip_decoder(self):
        with patch.object(source.zipfile, "ZipFile", side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, "NPZ digest"):
                source.extract(b"PK")

    def test_reject_layout_type_and_changed_bit(self):
        i = len(source.HEADER)
        for data, reason in ((self.data[:-1], "layout"),
                             (self.data.replace(b"<i8", b"|O8"), "layout"),
                             (self.data[:i] + b"\x02" + self.data[i+1:], "nonbinary"),
                             (self.data[:i] + bytes([self.data[i] ^ 1]) + self.data[i+1:],
                              "ordered NPY")):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                source.audit(data)

    def test_term_permutation_preserves_products_but_breaks_source_identity(self):
        values = list(source.PAYLOAD.unpack_from(self.data, len(source.HEADER)))
        for i in range(0, len(values), 47):
            values[i], values[i+1] = values[i+1], values[i]
        altered = source.HEADER + source.PAYLOAD.pack(*values)
        factors = source.decode(altered)
        factors["W"] = [factors["W"][4*j+i] for i in range(4) for j in range(4)]
        self.assertEqual(source.verify_factorization(factors)["result"], "exact_match")
        with self.assertRaisesRegex(ValueError, "ordered NPY"):
            source.audit(altered)

    def test_transposed_output_requires_conversion_for_row_major_verifier(self):
        with self.assertRaisesRegex(ValueError, "tensor mismatch"):
            source.verify_factorization(source.decode(self.data))

    def test_graph_links_original_input_execution_and_reproduction(self):
        registry = source.EXPERIMENT.parents[1] / "registry"
        discoveries = json.loads((registry / "discoveries.json").read_bytes())["discoveries"]
        claim = next(d for d in discoveries if d["id"] == "alphatensor-4x4-f2-rank47")
        item = next(e for e in claim["evidence"] if e["id"] == "ev-alphatensor-exp020-source")
        self.assertIn(item["id"], claim["assessment"]["reproduction_evidence_ids"])
        self.assertNotIn(item["id"], claim["assessment"]["formal_evidence_ids"])
        report = json.loads(source.RESULT.read_bytes())
        links = json.loads((registry / "relations.json").read_bytes())["relations"]
        edge = next(r for r in links if r["id"] == "rel-alphatensor-artifact-provides-material")
        self.assertEqual(edge["object"], "claim-" + claim["id"])
        self.assertTrue({report["source"], item["url"], item["archive_url"]} <= set(edge["source_urls"]))
        self.assertRegex(item["archive_url"], r"/blob/[a-f0-9]{40}/experiments/exp020-lean/source/result\.json$")
