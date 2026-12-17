import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import detect_duplicates as detector


class DuplicateDetectionTests(unittest.TestCase):
    def record(self, rid, rtype="paper", collection="entities", url=None, external=None, title="Example"):
        return {"id": rid, "type": rtype, "collection": collection, "title": title,
                "canonical_url": url, "external_ids": external or {}}

    def test_same_doi_same_type_is_duplicate(self):
        records = [
            self.record("paper-a", external={"doi": "10.1234/ABC"}),
            self.record("paper-b", external={"doi": "https://doi.org/10.1234/abc"}),
        ]
        report = detector.detect_duplicates(records)
        self.assertEqual(len(report["exact_duplicate_groups"]), 1)
        self.assertIn("doi", [x["namespace"] for x in report["exact_duplicate_groups"][0]["matched_keys"]])

    def test_github_url_normalization_detects_same_repository(self):
        records = [
            self.record("repo-a", "repository", url="https://GitHub.com/Org/Project.git/"),
            self.record("repo-b", "repository", url="https://github.com/org/project"),
        ]
        self.assertEqual(len(detector.detect_duplicates(records)["exact_duplicate_groups"]), 1)

    def test_same_source_url_different_types_is_not_duplicate(self):
        records = [
            self.record("paper-a", "paper", url="https://doi.org/10.1234/example"),
            self.record("claim-a", "claim", url="https://doi.org/10.1234/example"),
        ]
        self.assertEqual(detector.detect_duplicates(records)["exact_duplicate_groups"], [])

    def test_cross_collection_repository_representation_is_mirror(self):
        records = [
            self.record("repo-entity", "repository", "entities", "https://github.com/org/project"),
            self.record("repo-catalogue", "repository", "repositories", "https://github.com/org/project"),
        ]
        report = detector.detect_duplicates(records)
        self.assertEqual(report["exact_duplicate_groups"], [])
        self.assertEqual(len(report["cross_collection_mirrors"]), 1)

    def test_project_registry_has_no_exact_duplicate_collisions(self):
        report = detector.detect_duplicates(detector.load_records())
        self.assertEqual(report["exact_duplicate_groups"], [])
        self.assertGreater(len(report["cross_collection_mirrors"]), 0)

    def test_project_papers_carry_explicit_doi_or_arxiv_identity_when_available(self):
        registries = detector.load_records()
        papers = [r for r in registries if r["collection"] == "entities" and r["type"] == "paper"]
        identified = [r for r in papers if r.get("external_ids")]
        self.assertGreaterEqual(len(identified), 4)
        self.assertTrue(all(set(r["external_ids"]).issubset({"doi", "arxiv"}) for r in identified))

    def test_arxiv_version_suffix_is_ignored_for_identity(self):
        self.assertEqual(detector.normalize_arxiv("https://arxiv.org/abs/2506.13131v2"), "2506.13131")

    def test_doi_url_and_bare_identifier_normalize_equally(self):
        self.assertEqual(detector.normalize_url("https://doi.org/10.1234/ABC"), "doi:10.1234/abc")
        self.assertEqual(detector.normalize_doi("10.1234/ABC"), "10.1234/abc")


if __name__ == "__main__":
    unittest.main()
