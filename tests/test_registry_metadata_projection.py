"""Independent metadata design and projection regression; no real claims."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'examples/integrated_demo'))
from registry_metadata import project, source_bytes, read_json, SOURCE_PINS


class RegistryMetadataProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.discoveries = read_json(source_bytes('registry/discoveries.json', SOURCE_PINS['registry/discoveries.json']))['discoveries']
        cls.entities = read_json(source_bytes('registry/entities.json', SOURCE_PINS['registry/entities.json']))['entities']

    def test_exact_pinned_public_metadata(self):
        artifacts, report = project(self.discoveries, self.entities)
        self.assertEqual((report['expected_count'], report['matched'], report['mismatched'], report['status']), (7, 7, 0, 'ACCEPTED'))
        self.assertEqual(read_json(artifacts['expected-keys.json'])['keys'], sorted(d['id'] for d in self.discoveries))

    def test_missing_link_rejected_without_shrinking_keyset(self):
        removed = next(e for e in self.entities if 'discovery_id' in e)
        artifacts, report = project(self.discoveries, [e for e in self.entities if e is not removed])
        self.assertEqual((report['expected_count'], report['matched'], report['mismatched'], report['status']), (7, 6, 1, 'REJECTED'))
        self.assertEqual(report['first_difference'], removed['discovery_id'])
        self.assertEqual(len(read_json(artifacts['candidate.json'])['rows']), 7)

    def test_extra_or_duplicate_claim_link_fails_closed(self):
        linked = next(e for e in self.entities if 'discovery_id' in e)
        with self.assertRaisesRegex(ValueError, 'unexpected'):
            project(self.discoveries, self.entities + [{**linked,'id':'extra','discovery_id':'unknown'}])
        with self.assertRaisesRegex(ValueError, 'duplicate claim'):
            project(self.discoveries, self.entities + [linked])


if __name__ == '__main__':
    unittest.main()
