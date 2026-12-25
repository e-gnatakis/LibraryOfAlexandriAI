"""Historical scope ledger references exact archived records, not canonical admission."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_exp020_archive import audit_all, review_bundle


class ScopedLedgerTests(unittest.TestCase):
    def test_scoped_ledger_matches_pinned_archive_without_promoting(self):
        ledger = json.loads((ROOT / "experiments/exp020-lean/review/scoped-claim-review.json").read_bytes())
        archive = audit_all()
        candidates = {c["record_id"]: c for c in review_bundle()["candidates"]
                      if c["review_state"] == "pending_review"}
        records = {r["record_id"]: r for r in ledger["candidates"]}
        self.assertEqual(len(records), 4)
        self.assertEqual(records.keys(), candidates.keys())
        for record_id, scoped in records.items():
            source = candidates[record_id]["source"]
            record = candidates[record_id]["record"]
            self.assertEqual(scoped["record_sha256"], source["record_sha256"])
            self.assertEqual(scoped["adapter_sha256"], source["adapter_sha256"])
            self.assertEqual(scoped["statement_sha256"], record["claim"]["statement_digest"])
            self.assertEqual(scoped["review_disposition"], "pending_human_or_external_independent_scoped_claim_review")
            self.assertFalse(scoped["canonical_promotion_authorized"])
        self.assertEqual(archive["records_checked"], 5)
        self.assertEqual(ledger["checks"]["F_sampled_list_pairs_direct_schoolbook"], 69)
        self.assertFalse(ledger["checks"]["F_sampled_list_pairs_proof"])
        self.assertFalse(ledger["proofs_executed"])
        self.assertFalse(ledger["canonical_registry_modified"])
        self.assertFalse(ledger["canonical_promotion_authorized"])
        self.assertFalse(ledger["scientific_truth_established"])
