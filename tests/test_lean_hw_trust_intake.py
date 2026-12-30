"""Nonexecuting standalone intake of one exact source-reported audit."""
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import candidate_intake as intake
import manual_bibliography as bibliography
import research_candidate_catalog as catalog
import public_reference_packet as packet

D = ROOT / 'examples/manual-bibliography'
VERSION = '2612.19369v1'
PIN = '5adc657a75985fa64abf5205edad5132fd88b116'
DIGESTS = [None,
           '141afeb759c727d6020082c1f57eb2e8f9da17c2bff36c337f6f12a4424b73e8',
           'a2d42f97d8edc5254615554b4bfbaf8e57782d1ae1aec9f194fc766b3f867718',
           'ca0913949f32f8a6604147e0df7be8872a7dbfbb93607a46908abd26dc2703bf']


class LeanHardwareTrustIntakeTests(unittest.TestCase):
    def test_exact_metadata_version_declared_doi_and_rights(self):
        raw = (D / 'lean-hw-trust-v1-bibliography.json').read_bytes()
        view = json.loads(bibliography.build([raw]))
        row = view['papers'][0]
        note = row['observations'][0]
        self.assertEqual(row['identity'], 'arxiv:' + VERSION)
        self.assertEqual(note['source']['url'], 'https://arxiv.org/abs/' + VERSION)
        self.assertEqual(note['date_events'], [{'event':'version_submitted','value':'2026-12-11T20:48:24Z'}])
        self.assertEqual(note['declared_doi'], '10.48550/arxiv.2612.19369')
        self.assertEqual(len(view['source_declared_doi_links']), 1)
        self.assertEqual(note['rights']['url'], 'https://creativecommons.org/licenses/by/4.0/')
        self.assertEqual(row['status'], 'DISCOVERED')
        self.assertIsNone(row['claim_status'])
        self.assertEqual(row['calculation_status'], 'NOT_PERFORMED')
        self.assertFalse(view['source_authenticated'])
        self.assertFalse(view['canonical_promotion_authorized'])
        changed = json.loads(raw)
        changed['source']['url'] = 'https://arxiv.org/abs/2612.19369'
        with self.assertRaisesRegex(ValueError, 'exact version'):
            bibliography.build([json.dumps(changed).encode()])

    def test_author_reported_only_exact_source_pins_and_duplicate_refusal(self):
        raw = (D / 'lean-hw-trust-replay-classification-claim.json').read_bytes()
        with patch.object(intake, 'arithmetic', side_effect=AssertionError('unexpected calculation')):
            queue = intake.queue([raw])
        row = queue['rows'][0]
        claim = row['candidate']
        self.assertEqual(claim['claim_origin'], 'author_reported')
        self.assertEqual(claim['profile'], 'generic')
        self.assertEqual(row['review_status'], 'UNREVIEWED')
        self.assertEqual(row['calculation'], {'state':'NOT_PERFORMED'})
        self.assertEqual([item['artifact_sha256'] for item in claim['evidence']], DIGESTS)
        self.assertEqual(claim['evidence'][0]['url'], 'https://arxiv.org/abs/' + VERSION)
        for item in claim['evidence'][1:]:
            self.assertIn(PIN, item['url'])
            self.assertEqual(item['license_source_url'],
                'https://github.com/yasirmahmud/lean-hw-trust/blob/' + PIN + '/LICENSE-DATA')
        self.assertEqual(claim['evidence_ids'], [item['id'] for item in claim['evidence']])
        for flag in ('canonical_promotion_authorized', 'registry_mutated', 'network_used', 'scientific_truth_established'):
            self.assertIs(queue[flag], False)
        self.assertFalse(row['source_authenticated'])
        previous = [(ROOT / item['archive']['path']).read_bytes() for item in catalog.catalog()['claims']]
        self.assertEqual(len(intake.queue(previous + [raw])['rows']), len(previous)+1)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            intake.queue([raw, raw])

    def test_existing_catalog_and_public_packet_exact_unchanged(self):
        self.assertEqual(hashlib.sha256(intake.encode(catalog.catalog())).hexdigest(),
                         'b93647c267ee3daee0cfc5649a0a7607e3d11e7886d8fd1f308d24b42f3f2168')
        self.assertEqual(hashlib.sha256(packet.produce()).hexdigest(),
                         '24912446852484b1a34c81ffbbc986d5288d29ed0460659eeb0f946a0950b49c')


if __name__ == '__main__':
    unittest.main()
