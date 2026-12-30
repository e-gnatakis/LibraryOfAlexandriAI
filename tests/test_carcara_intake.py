"""Nonexecuting standalone intake of one exact release and its bibliography."""
import hashlib,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import candidate_intake as intake
import manual_bibliography as bib
import research_candidate_catalog as catalog
import public_reference_packet as packet
D=ROOT/'examples/manual-bibliography';PIN='5cf6733639f1e80d5192d574da5b259548a01544'
class CarcaraIntakeTests(unittest.TestCase):
 def test_paper_bibliography_and_rights(self):
    metadata=(D/'carcara-tacas2023-bibliography.json').read_bytes(); view=json.loads(bib.build([metadata]));row=view['papers'][0];note=row['observations'][0]
    self.assertEqual(row['identity'],'doi:10.1007/978-3-031-30823-9_19');self.assertEqual(note['rights']['url'],'https://creativecommons.org/licenses/by/4.0/');self.assertEqual(note['date_events'],[{'event':'original_issue','value':'2023'}]);self.assertEqual(row['calculation_status'],'NOT_PERFORMED');self.assertFalse(view['source_authenticated']);self.assertFalse(view['canonical_promotion_authorized'])
 def test_candidate_exact_release_and_four_artifact_pins(self):
    raw=(D/'carcara-v120-regression-candidate.json').read_bytes()
    with patch.object(intake,'arithmetic',side_effect=AssertionError('unexpected arithmetic')):q=intake.queue([raw])
    row=q['rows'][0];c=row['candidate'];self.assertEqual(c['claim_origin'],'author_reported');self.assertEqual(row['review_status'],'UNREVIEWED');self.assertEqual(row['calculation'],{'state':'NOT_PERFORMED'});self.assertEqual([x['artifact_sha256'] for x in c['evidence']], [None,None,'cf326da8e77e6d3c9e778a25c4ab74500114c9c0d1817f509801eaaa5a874b44','7b3ee92ab13514f7b2c85e94440dd5f0cf94679a50dfa122a486b3912d67538d','6b749a33b55c501d8daf5e07dd12f1cdbae2d23786a47f87708c151c75d34d04','9bd1169d6b29a4b2bf643458b3c1325540d3b522ada555e447f5acaaa59b441d']);self.assertEqual(len({x['url'] for x in c['evidence'][2:]}),4)
    for x in c['evidence'][2:]:self.assertIn('/blob/'+PIN+'/',x['url']);self.assertTrue(x['license_source_url'].endswith('/'+PIN+'/LICENSE'))
    previous=[(ROOT/x['archive']['path']).read_bytes() for x in catalog.catalog()['claims']];self.assertEqual(len(intake.queue(previous+[raw])['rows']),len(previous)+1)
    with self.assertRaisesRegex(ValueError,'duplicate'):intake.queue([raw,raw])
 def test_existing_catalog_and_reference_packet_unchanged(self):
    self.assertEqual(hashlib.sha256(intake.encode(catalog.catalog())).hexdigest(),'b93647c267ee3daee0cfc5649a0a7607e3d11e7886d8fd1f308d24b42f3f2168');self.assertEqual(hashlib.sha256(packet.produce()).hexdigest(),'24912446852484b1a34c81ffbbc986d5288d29ed0460659eeb0f946a0950b49c')
