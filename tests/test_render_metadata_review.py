import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import render_metadata_review as renderer


class MetadataReviewRendererTests(unittest.TestCase):
    def test_renders_read_only_review_and_source_disagreement(self):
        report = {
            "profile": "LIBRARY-METADATA-SUGGESTIONS/0.2",
            "generated_at": "2026-12-17T00:00:00+00:00",
            "canonical_registry_modified": False,
            "suggestions": [
                {
                    "entity_id": "paper-x",
                    "source": "crossref",
                    "doi": "10.1/x",
                    "suggested_fields": {
                        "venue": {"current": None, "suggested": "Nature"},
                        "publication_year": {"current": 2021, "suggested": 2021},
                    },
                    "response_sha256": "a" * 64,
                },
                {
                    "entity_id": "paper-x",
                    "source": "openalex",
                    "doi": "10.1/x",
                    "suggested_fields": {
                        "venue": {"current": None, "suggested": "Nature Communications"},
                    },
                    "response_sha256": "b" * 64,
                },
            ],
            "errors": [],
        }
        rendered = renderer.render_report(report)
        self.assertIn("Canonical registry modified: **false**", rendered)
        self.assertIn("SOURCE DISAGREEMENT", rendered)
        self.assertIn("Nature Communications", rendered)
        self.assertIn("Preserve the raw JSON report", rendered)

    def test_renders_retrieval_errors_without_hiding_partial_suggestions(self):
        report = {
            "canonical_registry_modified": False,
            "suggestions": [{"entity_id": "paper-y", "source": "crossref", "suggested_fields": {}}],
            "errors": [{"entity_id": "paper-y", "source": "openalex", "doi": "10.1/y", "error": "timeout"}],
        }
        rendered = renderer.render_report(report)
        self.assertIn("No field differences detected", rendered)
        self.assertIn("Retrieval errors", rendered)
        self.assertIn("timeout", rendered)

    def test_escapes_markdown_table_delimiters(self):
        self.assertEqual(renderer.display("A | B\nC"), "A \\| B C")


if __name__ == "__main__":
    unittest.main()
