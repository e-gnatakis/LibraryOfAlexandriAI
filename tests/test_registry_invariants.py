"""Cross-registry identity and relation type invariants."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_registry  # noqa: E402


class CrossRegistryInvariantTests(unittest.TestCase):
    def load(self, name):
        return validate_registry.load(name)

    def documents(self):
        return {
            "repositories": self.load("repositories.json"),
            "entities": self.load("entities.json"),
            "relations": self.load("relations.json"),
            "discoveries": self.load("discoveries.json"),
        }

    def errors(self, docs):
        return validate_registry.cross_collection_errors(
            docs["repositories"], docs["entities"], docs["relations"], docs["discoveries"]
        )

    def test_current_cross_registry_contract_is_consistent(self):
        self.assertEqual([], self.errors(self.documents()))

    def test_rejects_missing_repository_entity_mirror(self):
        docs = self.documents()
        docs["entities"] = copy.deepcopy(docs["entities"])
        removed = False
        retained = []
        for item in docs["entities"]["entities"]:
            if item["type"] == "repository" and not removed:
                removed = True
                continue
            retained.append(item)
        docs["entities"]["entities"] = retained
        self.assertTrue(any("repository/entity mirrors differ" in e for e in self.errors(docs)))

    def test_rejects_missing_claim_entity(self):
        docs = self.documents()
        docs["entities"] = copy.deepcopy(docs["entities"])
        docs["entities"]["entities"] = [
            item for item in docs["entities"]["entities"] if item["type"] != "claim"
        ]
        self.assertTrue(any("claim entity discovery_id foreign keys and discovery records differ" in e for e in self.errors(docs)))


    def test_rejects_claim_entity_without_discovery_foreign_key(self):
        docs = self.documents()
        docs["entities"] = copy.deepcopy(docs["entities"])
        claim = next(item for item in docs["entities"]["entities"] if item["type"] == "claim")
        del claim["discovery_id"]
        self.assertTrue(any("must declare its discovery_id" in e for e in self.errors(docs)))

    def test_rejects_relation_with_wrong_endpoint_types(self):
        docs = self.documents()
        docs["relations"] = copy.deepcopy(docs["relations"])
        relation = next(item for item in docs["relations"]["relations"] if item["predicate"] == "reports")
        relation["object"] = "paper-alphafold-2021"
        self.assertTrue(any(f"{relation['id']}: predicate" in e for e in self.errors(docs)))

    def test_rejects_unknown_relation_predicate(self):
        docs = self.documents()
        docs["relations"] = copy.deepcopy(docs["relations"])
        docs["relations"]["relations"][0]["predicate"] = "automatically_proves"
        self.assertTrue(any("unknown relation predicate" in e for e in self.errors(docs)))


if __name__ == "__main__":
    unittest.main()
