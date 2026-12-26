import json
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from sync_evidence_review import OUTPUT, rendered
from inspect_evidence import inspect


class EvidenceReviewSnapshotTests(unittest.TestCase):
    def test_exact_snapshot_freshness(self):
        self.assertEqual(OUTPUT.read_bytes(), rendered())
        self.assertEqual(sha256(OUTPUT.read_bytes()).hexdigest(),'713b0cc588b8d52406a6d16009ef782ae9b27307c93a3e4cfab80c6bb5e3fd05')
        self.assertIn('713b0cc588b8d52406a6d16009ef782ae9b27307c93a3e4cfab80c6bb5e3fd05',(ROOT/'web/evidence-review.js').read_text())

    def test_projection_preserves_status_scope_and_obligations(self):
        snapshot = json.loads(OUTPUT.read_bytes())
        rows, canonical, _ = inspect()
        by_id = {r['id']: r for r in rows}
        self.assertEqual(snapshot['canonical_verification_records'], canonical)
        self.assertEqual(canonical, 0)
        self.assertFalse(snapshot['canonical_promotion_authorized'])
        self.assertEqual(len(snapshot['records']), 7)
        for display in snapshot['records']:
            source = by_id[display['id']]
            for k in ('recorded_status', 'scope', 'review_status', 'claim_relation', 'obligations', 'limitations', 'canonical_promotion_authorized'):
                self.assertEqual(display[k], source[k], k)
            self.assertFalse(display['canonical_promotion_authorized'])
            self.assertTrue(display['sources'])
            for link in display['sources']:
                parts = urlsplit(link['href'])
                if parts.scheme:
                    self.assertEqual(parts.scheme, 'https')
                else:
                    self.assertTrue((OUTPUT.parent / parts.path).is_file(), link['href'])
        comparison = next(r for r in snapshot['records'] if r['id'] == 'claim-exp019-correlations')
        self.assertEqual(comparison['counts'], {'expected': 27600, 'matched': 2710, 'mismatched': 24890})
        self.assertEqual(len(comparison['graph_links']), 3)
        self.assertEqual(sum(r['review_status'].startswith('pending_human') for r in snapshot['records']), 4)
        self.assertEqual(sum(r['review_status'] == 'negative_control_only' for r in snapshot['records']), 1)


if __name__ == '__main__':
    unittest.main()
