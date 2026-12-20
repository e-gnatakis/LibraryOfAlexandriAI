"""Cross-registry identity and relation type invariants."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import search_registry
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

    def test_assessment_scope_and_evidence_cannot_drift(self):
        items = self.documents()["discoveries"]["discoveries"]
        item = next(d for d in items if d["id"] == "alphatensor-f2-rank-lower-bound-39")
        for value in ([], ["missing"], [item["evidence"][0]["id"]],
                      ["ev-alphatensor-library-verification"]):
            item["assessment"]["reproduction_evidence_ids"] = value
            with self.subTest(value=value):
                self.assertTrue(validate_registry.assessment_errors(item))

    def test_missing_or_unrecognized_assessment_is_invalid(self):
        doc = self.documents()["discoveries"]
        for value in ({}, dict(doc["discoveries"][0]["assessment"], formal_verification="verified")):
            doc["discoveries"][0]["assessment"] = value
            self.assertTrue(validate_registry.schema_errors(doc))

    def test_history_must_match_current_status_and_date_order(self):
        item = self.documents()["discoveries"]["discoveries"][0]
        item["status_history"].append(dict(date="2026-01-01", record_status="candidate"))
        self.assertTrue(validate_registry.assessment_errors(item))
        item["status_history"][-1].update(date="2026-12-20", record_status="reviewed")
        self.assertTrue(validate_registry.assessment_errors(item))

    def test_reviewed_snapshot_scopes_and_version_corrections(self):
        rows = self.documents()["repositories"]["repositories"]
        by_id = {r["id"]: r["license"] for r in rows}
        for item in rows:
            if item["license"]["status"] != "unknown":
                self.assertIn("source_commit", item["license"], item["id"])
        def labels(rid):
            return {part["spdx"] for part in by_id[rid]["components"]}
        self.assertIn("BSD-2-Clause OR Apache-2.0 OR MIT", labels("google-anneal"))
        self.assertEqual(labels("somd2"), {"GPL-3.0-or-later"})
        self.assertIn("LGPL-3.0-or-later", labels("openmm"))
        self.assertEqual(labels("ro-crate"), {"Apache-2.0", "CC0-1.0"})

    def test_license_evidence_must_resolve_to_the_declared_snapshot(self):
        for mutation in ("main", "foreign", "unlisted"):
            docs = self.documents()
            item = next(r for r in docs["repositories"]["repositories"] if r["id"] == "materials-discovery")
            lic = item["license"]
            self.assertEqual({c["spdx"] for c in lic["components"]}, {"Apache-2.0", "CC-BY-NC-4.0"})
            component = lic["components"][0]
            url = component["source_url"]
            if mutation == "main":
                component["source_url"] = url.replace(lic["source_commit"], "main")
            elif mutation == "foreign":
                component["source_url"] = url.replace(item["canonical_url"], "https://example.org")
            else:
                item["source_urls"].remove(url.split("#")[0])
            with self.subTest(mutation=mutation):
                self.assertTrue(any("pinned revision" in e for e in self.errors(docs)))

    def test_mirror_metadata_matches_the_source(self):
        docs = self.documents()
        mirror = next(m for m in docs["entities"]["entities"] if m["type"] == "repository")
        mirror["license_status"] = "changed"
        self.assertTrue(any("license_status" in e for e in self.errors(docs)))

    def test_cli_links_discoveries_and_repositories_by_explicit_keys(self):
        data = search_registry.load_registries()
        urls = {r["canonical_url"]: r["id"] for r in data["repositories"]}
        for entity in data["entities"]:
            if entity["type"] not in ("repository", "claim"):
                continue
            alias = entity.get("discovery_id") or urls[entity["canonical_url"]]
            with self.subTest(alias=alias):
                self.assertEqual(search_registry.related_records(data, entity["id"]),
                                 search_registry.related_records(data, alias))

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
