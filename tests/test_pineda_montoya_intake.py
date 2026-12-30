"""Standalone nonexecuting intake for an exact mathematical preprint version."""
import hashlib,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import candidate_intake as intake
import manual_bibliography as bib
import research_candidate_catalog as catalog
import public_reference_packet as packet
D=ROOT/'examples/manual-bibliography';VERSION='2612.16252v1'
class PinedaMontoyaIntakeTests(unittest.TestCase):
 def test_exact_paper_metadata_and_license(self):
    raw=(D/'pineda-montoya-v1-bibliography.json').read_bytes();view=json.loads(bib.build([raw]));row=view['papers'][0];note=row['observations'][0]
    self.assertEqual(row['identity'],'arxiv:'+VERSION);self.assertEqual(note['source']['url'],'https://arxiv.org/abs/'+VERSION);self.assertEqual(note['declared_doi'],'10.48550/arxiv.2612.16252');self.assertEqual(note['date_events'],[{'event':'version_submitted','value':'2026-12-10T07:18:34Z'}]);self.assertEqual(note['rights']['url'],'https://creativecommons.org/licenses/by/4.0/');self.assertEqual(row['calculation_status'],'NOT_PERFORMED');self.assertFalse(view['source_authenticated']);self.assertFalse(view['canonical_promotion_authorized']);self.assertIn('pending',note['source']['locator'])
    changed=json.loads(raw);changed['source']['url']='https://arxiv.org/abs/2612.16252'
    with self.assertRaisesRegex(ValueError,'exact version'):bib.build([json.dumps(changed).encode()])
 def test_candidate_author_reported_scope_and_duplicate_refusal(self):
    raw=(D/'pineda-montoya-v1-apery-boundary-candidate.json').read_bytes()
    with patch.object(intake,'arithmetic',side_effect=AssertionError('unexpected calculation')):q=intake.queue([raw])
    row=q['rows'][0];c=row['candidate'];self.assertEqual(c['claim_origin'],'author_reported');self.assertEqual(c['profile'],'generic');self.assertEqual(row['review_status'],'UNREVIEWED');self.assertEqual(row['calculation'],{'state':'NOT_PERFORMED'});self.assertEqual([x['url'] for x in c['evidence']],['https://arxiv.org/abs/'+VERSION,'https://arxiv.org/html/'+VERSION]);self.assertTrue(all(x['artifact_sha256'] is None for x in c['evidence']));self.assertIn('0≤k<p',c['claim']);self.assertIn('W(1)=1',c['claim']);self.assertTrue(any('D(1)=12' in lim for lim in c['limitations']));self.assertTrue(any('resolver access was unsuccessful' in lim for lim in c['limitations']));self.assertFalse(row['source_authenticated']);self.assertFalse(q['scientific_truth_established'])
    previous=[(ROOT/x['archive']['path']).read_bytes() for x in catalog.catalog()['claims']];self.assertEqual(len(intake.queue(previous+[raw])['rows']),len(previous)+1)
    with self.assertRaisesRegex(ValueError,'duplicate'):intake.queue([raw,raw])
 def test_existing_catalog_and_reference_packet_unchanged(self):
    self.assertEqual(hashlib.sha256(intake.encode(catalog.catalog())).hexdigest(),'b93647c267ee3daee0cfc5649a0a7607e3d11e7886d8fd1f308d24b42f3f2168');self.assertEqual(hashlib.sha256(packet.produce()).hexdigest(),'24912446852484b1a34c81ffbbc986d5288d29ed0460659eeb0f946a0950b49c')
