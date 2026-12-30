"""Check linkage of a scoped observation, without rerunning external code in intake."""
import collections,copy,hashlib,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import candidate_intake as intake
import research_candidate_catalog as catalog
import public_reference_packet as packet
D=ROOT/'examples/manual-bibliography'
C=D/'carcara-v120-bounded-execution-candidate.json';R=D/'carcara-v120-bounded-execution-report.json';PRE=D/'carcara-v120-regression-candidate.json'
RESULT='c86227e6b866c0c1ba3ee9da571edec91b06100519af9411e07a92fd847e83d0'; ASSET='37fa4204911ea77c9a450fd4585cf9c434fc479b4b7cb572fae496102e6c9773'
class CarcaraExecutionIntakeTests(unittest.TestCase):
 def validate_record(self,r):
    self.assertEqual(r['acceptance_rule'],'returncode == 0 AND UTF-8-decoded stdout (errors=replace), stripped of surrounding whitespace, equals valid')
    groups={}; expected=('exact official fixture','changed source','unknown rule','missing required premise','unbound premise','nonempty ending','hole instead of contradiction')
    for c in r['observed_cases']:
        fixture,case=c['fixture'],c['case'];group=groups.setdefault(fixture,[]);self.assertNotIn(case,group);group.append(case)
        wanted=(0,'valid',True,'accept') if case in ('exact official fixture','earlier contradiction retained') else (0,'holey',False,'not accept') if case=='hole instead of contradiction' else (1,'invalid',False,'not accept')
        self.assertEqual((c['returncode'],c['stdout'],c['accepted'],c['expected']),wanted);self.assertIs(type(c['returncode']),int);self.assertIs(type(c['accepted']),bool)
    self.assertEqual(set(groups),{'elaborate-resolution-implicit-false','elaborate-resolution-empty-premise'})
    self.assertEqual(tuple(groups['elaborate-resolution-implicit-false']),expected)
    self.assertEqual(tuple(groups['elaborate-resolution-empty-premise']), expected[:1]+('earlier contradiction retained',)+expected[1:]);self.assertEqual(len(r['observed_cases']),15)
    self.assertEqual(collections.Counter((c['returncode'],c['stdout']) for c in r['observed_cases']),{(0,'valid'):3,(1,'invalid'):10,(0,'holey'):2})
    self.assertEqual(r['release']['asset_sha256'],ASSET);self.assertEqual(r['original_owner_result_sha256'],RESULT);self.assertEqual(r['independent_replay_result_sha256'],RESULT);self.assertIs(r['exact_result_bytes_equal'],True)
    for k in ('source_rebuild_performed','general_rule_soundness_established','source_authenticated','scientific_truth_established','canonical_promotion_authorized'):self.assertIs(r[k],False)
 def test_execution_record_and_exact_negative_controls(self):
    r=json.loads(R.read_bytes());self.validate_record(r)
    for mutate in ('hole_accept','missing_case','wrong_result_pin','promote','bool_return'):
        q=copy.deepcopy(r)
        if mutate=='hole_accept':next(c for c in q['observed_cases'] if c['stdout']=='holey')['accepted']=True
        elif mutate=='missing_case':q['observed_cases'].pop()
        elif mutate=='wrong_result_pin':q['independent_replay_result_sha256']='0'*64
        elif mutate=='promote':q['canonical_promotion_authorized']=True
        else:q['observed_cases'][0]['returncode']=False
        with self.subTest(mutate=mutate),self.assertRaises(AssertionError):self.validate_record(q)
 def test_nonexecuting_candidate_report_binding_and_distinct_predecessor(self):
    raw=C.read_bytes();c=json.loads(raw);p=json.loads(PRE.read_bytes());r=json.loads(R.read_bytes());self.assertNotEqual(c['id'],p['id']);self.assertEqual(c['id'],r['candidate_id']);self.assertIn(R.name+' SHA-256 '+hashlib.sha256(R.read_bytes()).hexdigest(),c['provenance']);self.assertEqual(c['claim_origin'],'other')
    self.assertEqual(c['evidence'][0]['url'],r['release']['asset_url']);self.assertEqual(c['evidence'][0]['artifact_sha256'],r['release']['asset_sha256']);self.assertEqual(r['fixture_pins'],[{'url':x['url'],'sha256':x['artifact_sha256']} for x in p['evidence'][2:]]);self.assertEqual(r['fixture_pins'],[{'url':x['url'],'sha256':x['artifact_sha256']} for x in c['evidence'][1:]])
    with patch.object(intake,'arithmetic',side_effect=AssertionError('unexpected arithmetic')):q=intake.queue([PRE.read_bytes(),raw])
    self.assertEqual(len(q['rows']),2);self.assertTrue(all(x['calculation']=={'state':'NOT_PERFORMED'} and x['review_status']=='UNREVIEWED' and x['source_authenticated'] is False for x in q['rows']));self.assertFalse(q['scientific_truth_established'])
 def test_existing_catalog_and_reference_packet_unchanged(self):
    self.assertEqual(hashlib.sha256(intake.encode(catalog.catalog())).hexdigest(),'b93647c267ee3daee0cfc5649a0a7607e3d11e7886d8fd1f308d24b42f3f2168');self.assertEqual(hashlib.sha256(packet.produce()).hexdigest(),'24912446852484b1a34c81ffbbc986d5288d29ed0460659eeb0f946a0950b49c')
