import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import enrich_metadata as enrichment


class MetadataEnrichmentTests(unittest.TestCase):
    def setUp(self):
        self.entity = {
            "id": "paper-example",
            "type": "paper",
            "title": "A verified paper title",
            "canonical_url": "https://doi.org/10.1234/example",
            "external_ids": {"doi": "10.1234/example"},
            "first_public_date": "2024-02-01",
        }
        self.crossref = {
            "message": {
                "title": ["A verified paper title"],
                "published": {"date-parts": [[2024, 2, 1]]},
                "container-title": ["Journal of Examples"],
                "author": [{"given": "Ada", "family": "Lovelace"}],
                "type": "journal-article",
                "publisher": "Example Press",
                "URL": "https://doi.org/10.1234/example",
            }
        }
        self.openalex = {
            "id": "https://openalex.org/W123",
            "title": "A verified paper title",
            "publication_year": 2024,
            "type": "article",
            "doi": "https://doi.org/10.1234/example",
            "authorships": [{"author": {"display_name": "Ada Lovelace"}}],
            "primary_location": {"source": {"display_name": "Journal of Examples"}},
        }

    def test_builds_two_source_suggestions_without_modifying_registry(self):
        responses = {
            "https://api.crossref.org/works/10.1234/example": self.crossref,
            "https://api.openalex.org/works/https://doi.org/10.1234/example": self.openalex,
        }
        result = enrichment.build_suggestions([self.entity], lambda url: responses[url])
        self.assertFalse(result["canonical_registry_modified"])
        self.assertEqual(len(result["suggestions"]), 2)
        self.assertEqual(result["errors"], [])
        self.assertTrue(all(x["review_status"] == "unreviewed_suggestion" for x in result["suggestions"]))
        self.assertTrue(all(len(x["response_sha256"]) == 64 for x in result["suggestions"]))

    def test_matching_metadata_does_not_suggest_title_or_year_change(self):
        result = enrichment.build_suggestions([self.entity], lambda url: (
            self.crossref if "crossref" in url else self.openalex
        ))
        for item in result["suggestions"]:
            self.assertNotIn("title", item["suggested_fields"])
            self.assertNotIn("publication_year", item["suggested_fields"])

    def test_non_paper_and_paper_without_doi_are_skipped(self):
        no_doi = {"id": "paper-no-doi", "type": "paper", "title": "No DOI"}
        repo = {"id": "repo-x", "type": "repository", "title": "Repo", "external_ids": {"doi": "10.1/repo"}}
        result = enrichment.build_suggestions([no_doi, repo], lambda _: self.fail("network must not be called"))
        self.assertEqual(result["suggestions"], [])
        self.assertEqual(result["errors"], [])

    def test_source_failure_is_reported_and_does_not_abort_other_source(self):
        def fetch(url):
            if "crossref" in url:
                raise OSError("offline")
            return self.openalex
        result = enrichment.build_suggestions([self.entity], fetch)
        self.assertEqual(len(result["suggestions"]), 1)
        self.assertEqual(len(result["errors"]), 1)
        self.assertEqual(result["errors"][0]["source"], "crossref")


if __name__ == "__main__":
    unittest.main()
