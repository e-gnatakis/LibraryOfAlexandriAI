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
        self.arxiv_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
          <entry>
            <id>http://arxiv.org/abs/2506.13131v2</id>
            <updated>2025-06-18T10:00:00Z</updated>
            <published>2025-06-16T00:00:00Z</published>
            <title>AlphaEvolve: A coding agent for scientific and algorithmic discovery</title>
            <author><name>Researcher One</name></author>
            <author><name>Researcher Two</name></author>
            <arxiv:primary_category term="cs.LG"/>
            <category term="cs.LG"/>
            <category term="cs.AI"/>
            <arxiv:doi>10.1234/example-arxiv</arxiv:doi>
            <arxiv:journal_ref>Nature Example (2025)</arxiv:journal_ref>
          </entry>
        </feed>"""

    def test_builds_two_doi_source_suggestions_without_modifying_registry(self):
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

    def test_non_paper_and_paper_without_identifiers_are_skipped(self):
        no_id = {"id": "paper-no-id", "type": "paper", "title": "No identifier"}
        repo = {"id": "repo-x", "type": "repository", "title": "Repo", "external_ids": {"doi": "10.1/repo"}}
        result = enrichment.build_suggestions([no_id, repo], lambda _: self.fail("JSON network must not be called"))
        self.assertEqual(result["suggestions"], [])
        self.assertEqual(result["errors"], [])

    def test_source_failure_is_reported_and_does_not_abort_other_doi_source(self):
        def fetch(url):
            if "crossref" in url:
                raise OSError("offline")
            return self.openalex
        result = enrichment.build_suggestions([self.entity], fetch)
        self.assertEqual(len(result["suggestions"]), 1)
        self.assertEqual(len(result["errors"]), 1)
        self.assertEqual(result["errors"][0]["source"], "crossref")

    def test_parses_arxiv_atom_metadata_and_versions(self):
        record = enrichment.parse_arxiv_feed(self.arxiv_xml)[0]
        self.assertEqual(record["arxiv_id"], "2506.13131")
        self.assertEqual(record["publication_year"], 2025)
        self.assertEqual(record["authors"], ["Researcher One", "Researcher Two"])
        self.assertEqual(record["primary_category"], "cs.LG")
        self.assertEqual(record["doi"], "10.1234/example-arxiv")

    def test_arxiv_suggestions_are_read_only_and_keep_source_provenance(self):
        entity = {
            "id": "paper-alphaevolve",
            "type": "paper",
            "title": "AlphaEvolve: A coding agent for scientific and algorithmic discovery",
            "canonical_url": "https://arxiv.org/abs/2506.13131",
            "external_ids": {"arxiv": "2506.13131"},
            "first_public_date": "2025-06-16",
        }
        seen = []
        def no_json(url):
            self.fail("DOI sources must not be queried for arXiv-only records")
        def fetch_text(url):
            seen.append(url)
            return self.arxiv_xml
        result = enrichment.build_suggestions([entity], no_json, fetch_text)
        self.assertFalse(result["canonical_registry_modified"])
        self.assertEqual(len(result["suggestions"]), 1)
        item = result["suggestions"][0]
        self.assertEqual(item["source"], "arxiv")
        self.assertEqual(item["arxiv_id"], "2506.13131")
        self.assertEqual(
            set(item["suggested_fields"]),
            {"authors", "arxiv_primary_category", "arxiv_categories", "journal_reference", "external_ids.doi"},
        )
        self.assertEqual(item["suggested_fields"]["arxiv_primary_category"]["suggested"], "cs.LG")
        self.assertEqual(item["suggested_fields"]["external_ids.doi"]["suggested"], "10.1234/example-arxiv")
        self.assertEqual(item["review_status"], "unreviewed_suggestion")
        self.assertEqual(len(item["response_sha256"]), 64)
        self.assertEqual(len(seen), 1)
        self.assertIn("id_list=2506.13131", seen[0])

    def test_missing_arxiv_entry_is_reported(self):
        entity = {
            "id": "paper-missing-arxiv",
            "type": "paper",
            "title": "Missing paper",
            "external_ids": {"arxiv": "9999.99999"},
        }
        result = enrichment.build_suggestions([entity], lambda _: self.fail("No DOI expected"), lambda _: self.arxiv_xml)
        self.assertEqual(result["suggestions"], [])
        self.assertEqual(result["errors"][0]["source"], "arxiv")


if __name__ == "__main__":
    unittest.main()
