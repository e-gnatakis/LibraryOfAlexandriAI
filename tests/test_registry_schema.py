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


if __name__ == "__main__":
    unittest.main()
