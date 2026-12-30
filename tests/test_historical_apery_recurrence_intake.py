import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import candidate_intake as intake
import manual_bibliography as bibliography
import research_candidate_catalog as catalog
import public_reference_packet as packet

D=ROOT/'examples/manual-bibliography'

class HistoricalAperyIntakeTests(unittest.TestCase):
    def test_exact_metadata_and_no_invented_identity(self):
        raw=(D/'schneider-2007-apery-bibliography.json').read_bytes()
        view=json.loads(bibliography.build([raw]));row=view['papers'][0];note=row['observations'][0]
        self.assertEqual(row['identity'],'doi:10.37236/1006')
        self.assertEqual(note['declared_doi'],'10.37236/1006')
        self.assertEqual(note['authors'],['Carsten Schneider'])
        self.assertEqual(note['date_events'],[{'event':'original_issue','value':'2007'},{'event':'published_online','value':'2007-01-29'}])
        self.assertEqual(row['status'],'DISCOVERED');self.assertIsNone(row['claim_status'])
        self.assertEqual(row['calculation_status'],'NOT_PERFORMED')
        self.assertFalse(view['source_authenticated']);self.assertFalse(view['canonical_promotion_authorized'])
        self.assertEqual(note['rights'],{'declaration':None,'url':None})
        forged=json.loads(raw); forged['identity']='numdam:AST_1979__61__11_0';forged['declared_doi']=None
        with self.assertRaisesRegex(ValueError,'supported identity'):
            bibliography.build([json.dumps(forged).encode()])

    def test_author_reported_only_and_duplicate_refusal(self):
        raw=(D/'historical-apery-recurrence-claim.json').read_bytes()
        with patch.object(intake,'arithmetic',side_effect=AssertionError('unexpected calculation')):
            q=intake.queue([raw])
        row=q['rows'][0];c=row['candidate']
        self.assertEqual(c['claim_origin'],'author_reported');self.assertEqual(c['profile'],'generic')
        self.assertEqual(row['review_status'],'UNREVIEWED');self.assertEqual(row['calculation'],{'state':'NOT_PERFORMED'})
        self.assertEqual([x['artifact_sha256'] for x in c['evidence']],[None,None])
        self.assertIn('AST_1979__61__11_0',c['evidence'][0]['locator'])
        for flag in ('canonical_promotion_authorized','registry_mutated','network_used','scientific_truth_established'):
            self.assertIs(q[flag],False)
        self.assertFalse(row['source_authenticated'])
        old=catalog.catalog()
        previous=[(ROOT/r['archive']['path']).read_bytes() for r in old['claims']]
        self.assertEqual(len(intake.queue(previous+[raw])['rows']),9)
        with self.assertRaisesRegex(ValueError,'duplicate'):
            intake.queue([raw,raw])
        self.assertNotIn('doi:10.37236/1006',[p['identity'] for p in old['bibliography']])

    def test_existing_catalog_and_public_packet_exact_unchanged(self):
        self.assertEqual(hashlib.sha256(intake.encode(catalog.catalog())).hexdigest(),'b93647c267ee3daee0cfc5649a0a7607e3d11e7886d8fd1f308d24b42f3f2168')
        self.assertEqual(hashlib.sha256(packet.produce()).hexdigest(),'24912446852484b1a34c81ffbbc986d5288d29ed0460659eeb0f946a0950b49c')

if __name__=='__main__':unittest.main()
