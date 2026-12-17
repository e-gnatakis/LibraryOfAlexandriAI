"""Tests for source-specific evidence locator selectors."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_registry  # noqa: E402


class EvidenceLocatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = validate_registry.load_schema()

    def load_discoveries(self):
        return validate_registry.load("discoveries.json")

    def test_existing_candidate_claims_may_remain_unlocated(self):
        document = self.load_discoveries()
        self.assertTrue(all(item["record_status"] == "candidate" for item in document["discoveries"]))
        for item in document["discoveries"]:
            self.assertEqual([], validate_registry.discovery_evidence_errors(item))

    def test_text_quote_selector_requires_exact_text(self):
        document = self.load_discoveries()
        broken = copy.deepcopy(document)
        broken["discoveries"][0]["evidence"][0]["locator"] = {
            "type": "TextQuoteSelector",
            "prefix": "preceding words",
        }
        errors = validate_registry.schema_errors(broken, self.schema, "discoveries.json")
        self.assertTrue(any("exact" in error for error in errors), errors)

    def test_text_position_selector_requires_nonempty_range(self):
        evidence = {
            "id": "ev-test",
            "locator": {"type": "TextPositionSelector", "start": 10, "end": 10},
        }
        errors = validate_registry.evidence_locator_errors(evidence)
        self.assertTrue(errors)
        self.assertIn("end must be greater than start", errors[0])

    def test_text_position_selector_accepts_valid_range(self):
        evidence = {
            "id": "ev-test",
            "locator": {"type": "TextPositionSelector", "start": 10, "end": 20},
        }
        self.assertEqual([], validate_registry.evidence_locator_errors(evidence))

    def test_reviewed_discovery_requires_at_least_one_locator(self):
        discovery = {
            "id": "claim-example",
            "record_status": "reviewed",
            "evidence": [{"id": "ev-example"}],
        }
        errors = validate_registry.discovery_evidence_errors(discovery)
        self.assertTrue(any("require at least one exact evidence locator" in error for error in errors))

    def test_reviewed_discovery_accepts_locator(self):
        discovery = {
            "id": "claim-example",
            "record_status": "reviewed",
            "evidence": [{
                "id": "ev-example",
                "locator": {"type": "FragmentSelector", "value": "page=4"},
            }],
        }
        self.assertEqual([], validate_registry.discovery_evidence_errors(discovery))


if __name__ == "__main__":
    unittest.main()
