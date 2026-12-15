import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import search_registry

class SearchRegistryTests(unittest.TestCase):
    def setUp(self):
        self.registries = {
            'repositories': [{'id': 'alphaevolve', 'title': 'AlphaEvolve', 'canonical_url': 'https://github.com/google-deepmind/alphaevolve', 'description': 'Research code'}],
            'entities': [
                {'id': 'paper-alphaevolve', 'type': 'paper', 'title': 'AlphaEvolve: A coding agent for algorithm discovery', 'canonical_url': 'https://arxiv.org/abs/2506.13131'},
                {'id': 'claim-alphaevolve', 'type': 'claim', 'title': '48 scalar multiplications for 4x4 complex matrix multiplication'}
            ],
            'relations': [{'id': 'rel-1', 'subject': 'paper-alphaevolve', 'predicate': 'reports', 'object': 'claim-alphaevolve', 'source_urls': ['https://arxiv.org/abs/2506.13131'], 'basis': 'primary_source'}],
            'discoveries': [{'id': 'alphaevolve-48', 'title': 'A 48-multiplication algorithm', 'claim': 'The authors report 48 scalar multiplications.', 'scope': '4x4 complex matrices', 'evidence': []}]
        }

    def test_title_search_finds_discovery(self):
        results = search_registry.search_records(self.registries, '48-multiplication')
        self.assertEqual(results[0]['id'], 'alphaevolve-48')

    def test_identifier_search_finds_paper(self):
        results = search_registry.search_records(self.registries, '2506.13131')
        self.assertTrue(any(item['id'] == 'paper-alphaevolve' for item in results))

    def test_type_filter_is_applied(self):
        results = search_registry.search_records(self.registries, 'alphaevolve', record_type='repository')
        self.assertTrue(results)
        self.assertTrue(all(item['record_type'] == 'repository' for item in results))

    def test_relation_traversal_returns_source_and_endpoints(self):
        results = search_registry.related_records(self.registries, 'claim-alphaevolve')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['relation']['source_urls'][0], 'https://arxiv.org/abs/2506.13131')
        self.assertEqual(results[0]['subject']['title'], 'AlphaEvolve: A coding agent for algorithm discovery')

    def test_project_registry_finds_alphaevolve_arxiv_identifier(self):
        results = search_registry.search_records(search_registry.load_registries(), '2506.13131')
        self.assertTrue(any(item['id'] == 'paper-alphaevolve-2025' for item in results))

    def test_project_registry_can_inspect_alphafold_evidence_and_limitations(self):
        record = search_registry.find_record(search_registry.load_registries(), 'alphafold2-casp14-structure-accuracy')
        self.assertIsNotNone(record)
        self.assertIn('evidence', record['record'])
        self.assertIn('limitations', record['record'])

    def test_project_registry_exposes_alphaevolve_claim_relations(self):
        results = search_registry.related_records(search_registry.load_registries(), 'claim-alphaevolve-4x4-48')
        self.assertTrue(results)
        self.assertTrue(all(item['relation']['source_urls'] for item in results))

    def test_cli_show_outputs_full_record(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/search_registry.py'), '--show', 'alphafold2-casp14-structure-accuracy', '--json'], capture_output=True, text=True, check=True)
        self.assertIn('limitations', result.stdout)
        self.assertIn('evidence', result.stdout)

    def test_cli_json_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, records in self.registries.items():
                (Path(tmp) / f'{name}.json').write_text(json.dumps({name: records}), encoding='utf-8')
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/search_registry.py'), '48-multiplication', '--json', '--registry-dir', tmp], capture_output=True, text=True, check=True)
            self.assertIn('alphaevolve-48', result.stdout)

if __name__ == '__main__':
    unittest.main()
