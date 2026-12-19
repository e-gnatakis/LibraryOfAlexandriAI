"""Tests for canonical JSON Schema enforcement in registry validation."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_registry  # noqa: E402


class RegistrySchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = validate_registry.load_schema()

    def load_registry(self, name):
        return validate_registry.load(name)

    def test_all_canonical_registries_validate(self):
        for name in validate_registry.REGISTRY_FILES:
            with self.subTest(registry=name):
                document = self.load_registry(name)
                self.assertEqual(
                    [],
                    validate_registry.schema_errors(document, self.schema, name),
                )

    def test_schema_itself_is_valid_draft_2020_12(self):
        from jsonschema import Draft202012Validator

        Draft202012Validator.check_schema(self.schema)

    def test_rejects_missing_required_repository_field(self):
        document = self.load_registry("repositories.json")
        broken = copy.deepcopy(document)
        del broken["repositories"][0]["title"]
        errors = validate_registry.schema_errors(broken, self.schema, "repositories.json")
        self.assertTrue(any("title" in error for error in errors), errors)

    def test_rejects_invalid_repository_type(self):
        document = self.load_registry("repositories.json")
        broken = copy.deepcopy(document)
        broken["repositories"][0]["type"] = "paper"
        errors = validate_registry.schema_errors(broken, self.schema, "repositories.json")
        self.assertTrue(errors)

    def test_rejects_malformed_date(self):
        document = self.load_registry("repositories.json")
        broken = copy.deepcopy(document)
        broken["repositories"][0]["last_checked"] = "not-a-date"
        errors = validate_registry.schema_errors(broken, self.schema, "repositories.json")
        self.assertTrue(any("last_checked" in error for error in errors), errors)

    def test_rejects_unexpected_relation_field(self):
        document = self.load_registry("relations.json")
        broken = copy.deepcopy(document)
        broken["relations"][0]["unreviewed_extra"] = True
        errors = validate_registry.schema_errors(broken, self.schema, "relations.json")
        self.assertTrue(any("unreviewed_extra" in error for error in errors), errors)

    def discovery_with_locator(self, locator):
        document = self.load_registry("discoveries.json")
        document["discoveries"][0]["evidence"][0]["locator"] = locator
        return document

    def test_accepts_each_supported_evidence_selector(self):
        selectors = [
            {"type": "TextQuoteSelector", "exact": "Theorem 1.1"},
            {"type": "TextPositionSelector", "start": 10, "end": 20},
            {"type": "FragmentSelector", "value": "theorem-1-1"},
            {"type": "XPathSelector", "value": "/html/body/main/p[2]"},
        ]
        for locator in selectors:
            with self.subTest(selector=locator["type"]):
                document = self.discovery_with_locator(locator)
                errors = validate_registry.schema_errors(
                    document, self.schema, "discoveries.json"
                )
                self.assertEqual([], errors, errors)

    def test_rejects_selector_missing_its_required_value(self):
        selectors = [
            {"type": "TextQuoteSelector"},
            {"type": "TextPositionSelector", "start": 10},
            {"type": "FragmentSelector"},
            {"type": "XPathSelector"},
        ]
        for locator in selectors:
            with self.subTest(selector=locator["type"]):
                document = self.discovery_with_locator(locator)
                errors = validate_registry.schema_errors(
                    document, self.schema, "discoveries.json"
                )
                self.assertTrue(errors)

    def test_rejects_unknown_selector_type(self):
        document = self.discovery_with_locator(
            {"type": "PageNumberSelector", "value": "12"}
        )
        errors = validate_registry.schema_errors(
            document, self.schema, "discoveries.json"
        )
        self.assertTrue(errors)

    def test_text_position_selector_requires_increasing_range(self):
        evidence = {
            "id": "ev-test",
            "locator": {"type": "TextPositionSelector", "start": 20, "end": 20},
        }
        errors = validate_registry.evidence_locator_errors(evidence)
        self.assertTrue(errors)
        self.assertIn("end must be greater than start", errors[0])

    def test_text_position_selector_accepts_increasing_range(self):
        evidence = {
            "id": "ev-test",
            "locator": {"type": "TextPositionSelector", "start": 20, "end": 21},
        }
        self.assertEqual([], validate_registry.evidence_locator_errors(evidence))

    def test_reviewed_discovery_requires_at_least_one_locator(self):
        document = self.load_registry("discoveries.json")
        discovery = copy.deepcopy(document["discoveries"][0])
        discovery["record_status"] = "reviewed"
        for evidence in discovery["evidence"]:
            evidence.pop("locator", None)
        self.assertTrue(validate_registry.discovery_evidence_errors(discovery))

        discovery["evidence"][0]["locator"] = {
            "type": "TextQuoteSelector",
            "exact": "A verified passage",
        }
        self.assertEqual([], validate_registry.discovery_evidence_errors(discovery))


if __name__ == "__main__":
    unittest.main()
