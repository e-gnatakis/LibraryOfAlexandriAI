import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from jsonschema import ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import exp020_review_packet as packet
from inspect_evidence import inspect


class ReviewPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, _, _ = inspect()
        cls.ids = [r['id'] for r in cls.rows if r['review_status'] == packet.PENDING]
        cls.original = packet.candidate(cls.ids[-1])

    def test_exact_four_templates_without_invented_review(self):
        self.assertEqual(len(self.ids), 4)
        snapshot = json.loads((ROOT / 'web/evidence-review.json').read_bytes())
        expected = {id: packet.candidate(id) for id in self.ids}
        self.assertEqual({r['id']: r['review_packet'] for r in snapshot['records'] if 'review_packet' in r}, expected)
        for doc in expected.values():
            result = packet.validate(doc)
            self.assertEqual(result['submission_state'], 'pending_template')
            self.assertIsNone(doc['decision']['reviewer_designation'])
            self.assertFalse(result['reviewer_authenticated'])
        with self.assertRaisesRegex(ValueError, 'unknown pending'):
            packet.candidate('exp020-negative-control')

    def test_unsigned_self_report_does_not_clear_obligations(self):
        item = copy.deepcopy(self.original)
        # Synthetic test-only decision; never saved or attributed to a real reviewer.
        item['decision'] = {'reviewer_designation': 'synthetic-test-reviewer', 'reviewer_kind': 'human',
                            'disposition': 'supports_exact_scope', 'rationale': 'Synthetic regression only.',
                            'cited_source_refs': ['scoped_ledger', 'adapter.json'], 'limitations_acknowledged': True}
        report = packet.validate(item)
        self.assertEqual(report['submission_state'], 'unsigned_self_reported_decision')
        self.assertEqual(report['submitted_disposition'], 'supports_exact_scope')
        for field in ('reviewer_authenticated', 'independent_review_established', 'scientific_truth_established', 'canonical_promotion_authorized'):
            self.assertFalse(report[field])
        self.assertEqual(report['remaining_obligations'], item['packet']['remaining_obligations'])
        for field, value in [('reviewer_designation', '  '), ('rationale', ' '), ('cited_source_refs', ['made-up']), ('limitations_acknowledged', False)]:
            bad = copy.deepcopy(item); bad['decision'][field] = value
            with self.assertRaises((ValueError, ValidationError)):
                packet.validate(bad)

    def test_rehashed_scope_statement_report_and_obligation_tamper(self):
        for field, value in [('proposed_exact_scope', 'fabricated'), ('statement_sha256','0'*64),
                             ('adapter_sha256','0'*64), ('configuration_sha256','0'*64),
                             ('remaining_obligations',['none']), ('candidate_claim_id', self.ids[0])]:
            bad = copy.deepcopy(self.original); bad['packet'][field] = value
            bad['packet_sha256'] = packet.hashlib.sha256(packet.canonical(bad['packet'])).hexdigest()
            with self.assertRaisesRegex(ValueError, 'differs from pinned candidate scope'):
                packet.validate(bad)

    def test_promotion_and_forged_review_metadata_rejected(self):
        for field in ('reviewer_authenticated', 'canonical_promotion_authorized', 'scientific_truth_established'):
            bad = copy.deepcopy(self.original); bad[field] = True
            with self.assertRaises(ValidationError):
                packet.validate(bad)
        bad = copy.deepcopy(self.original); bad['decision']['approved'] = True
        with self.assertRaises(ValidationError):
            packet.validate(bad)
        bad = copy.deepcopy(self.original); bad['decision']['reviewer_designation'] = 'fake-reviewer'
        with self.assertRaises(ValidationError):
            packet.validate(bad)

    def test_actual_cli_and_strict_duplicate_keys(self):
        before = (ROOT / 'registry/verification-records.json').read_bytes()
        script = ROOT / 'scripts/exp020_review_packet.py'
        data = subprocess.check_output([sys.executable, str(script), 'export', self.ids[-1]], cwd=ROOT)
        with tempfile.TemporaryDirectory() as work:
            file = Path(work) / 'packet.json'; file.write_bytes(data)
            report = json.loads(subprocess.check_output([sys.executable, str(script), 'validate', str(file)], cwd=ROOT))
            self.assertEqual(report['submission_state'], 'pending_template')
            file.write_bytes(data.replace(b'"format":', b'"format": "fake", "format":', 1))
            bad = subprocess.run([sys.executable, str(script), 'validate', str(file)], capture_output=True, cwd=ROOT)
            self.assertEqual(bad.returncode, 1)
            self.assertEqual(bad.stdout, b'')
        self.assertEqual(before, (ROOT / 'registry/verification-records.json').read_bytes())


if __name__ == '__main__':
    unittest.main()
