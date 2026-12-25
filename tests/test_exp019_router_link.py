"""Independent Library adapter binding tests; real AXIOM execution is documented separately."""
import copy
from pathlib import Path
import sys
import unittest
from jsonschema import ValidationError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import check_exp019_router as link
from inspect_evidence import inspect, checked, read_json, HANDOFF, PINS


class RouterLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows, canonical, _ = inspect()
        index = read_json(checked(ROOT, HANDOFF, PINS[HANDOFF]))
        cls.target = index['comparisons']['correlations']
        cls.inspected = {'matching_records': 1, 'records': [r for r in rows if r['id'] == 'claim-exp019-correlations'],
                         'canonical_promotion_authorized': False, 'canonical_verification_records': canonical}
        cls.pins = {k: (cls.target['observed_record_sha256'] if k == 'record' else cls.target['report_sha256'] if k == 'report'
                        else index['projected_artifact_sha256']['correlations/' + path]) for k, path in link.FILES.items()}
        cls.record = {'record_id': cls.target['observed_record_id']}
        cls.report = {k: cls.target['expected' if k == 'expected_count' else k] for k in
                      ('expected_count', 'matched', 'mismatched', 'first_difference', 'status')}
        cls.envelope = {'format': 'AXIOM-LOCAL-CHECK/0.1', 'method': 'replay-exact', 'status': 'CONSISTENT', 'claim_outcome': None,
                        'proofs_executed': False, 'truth_established': False, 'producer_authenticated': False,
                        'canonical_promotion_authorized': False,
                        'provenance': {'inputs': [{'role': k, 'sha256': v} for k, v in cls.pins.items()]},
                        'result': {'record_id': cls.record['record_id'], 'claim_id': 'claim-exp019-correlations',
                                   'recorded_status': 'REJECTED', 'expected_keys_sha256': cls.target['expected_keys_sha256'],
                                   'consistent': True, 'comparison_recomputed': True, 'expected_keyset_checked': True,
                                   'external_report_digest_checked': True, 'source_commit_field_checked': True,
                                   'proofs_executed': False, 'truth_established': False, 'producer_authenticated': False}}

    def check(self, **changes):
        # A permissive schema deliberately isolates independent cross-field checks.
        values = dict(envelope=copy.deepcopy(self.envelope), schema={}, pins=self.pins, target=self.target,
                      report=self.report, record=self.record, inspected=self.inspected, mode='correlations')
        values.update(changes)
        return link.validate_link(**values)

    def test_true_link_retains_negative_result(self):
        result = self.check()
        self.assertEqual((result['router_status'], result['recorded_status']), ('CONSISTENT', 'REJECTED'))
        self.assertEqual(result['mismatched'], 24890)
        self.assertFalse(result['canonical_promotion_authorized'])
        self.assertTrue(result['historical_observed_record_bytes_match'])
        self.assertEqual(result['canonical_verification_records'], 0)

    def test_wrong_digest_claim_or_record_fails(self):
        for field in ('claim_id', 'record_id', 'expected_keys_sha256', 'recorded_status'):
            bad = copy.deepcopy(self.envelope)
            bad['result'][field] = 'forged'
            with self.assertRaisesRegex(ValueError, 'binding mismatch'):
                self.check(envelope=bad)
        bad = copy.deepcopy(self.envelope)
        bad['provenance']['inputs'][0]['sha256'] = '0'*64
        with self.assertRaisesRegex(ValueError, 'provenance mismatch'):
            self.check(envelope=bad)

    def test_proof_promotion_or_unchecked_report_rejected(self):
        for field in ('proofs_executed', 'canonical_promotion_authorized', 'truth_established', 'producer_authenticated'):
            bad = copy.deepcopy(self.envelope)
            bad[field] = True
            with self.assertRaisesRegex(ValueError, 'unsafe router claim flags'):
                self.check(envelope=bad)
        bad = copy.deepcopy(self.envelope)
        bad['result']['external_report_digest_checked'] = False
        with self.assertRaisesRegex(ValueError, 'binding mismatch'):
            self.check(envelope=bad)

    def test_report_and_library_disagreement(self):
        with self.assertRaisesRegex(ValueError, 'report counters'):
            self.check(report={**self.report, 'matched': 27600})
        bad = copy.deepcopy(self.inspected)
        bad['records'][0]['recorded_status'] = 'ACCEPTED'
        with self.assertRaisesRegex(ValueError, 'Library inspection differs'):
            self.check(inspected=bad)
        bad = copy.deepcopy(self.inspected)
        bad['records'][0]['recorded_relations'] = []
        with self.assertRaisesRegex(ValueError, 'missing or unrelated'):
            self.check(inspected=bad)

    def test_schema_applied(self):
        with self.assertRaises(ValidationError):
            self.check(schema={'required': ['nonexistent']})


if __name__ == '__main__':
    unittest.main()
