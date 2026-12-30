"""Synthetic metadata cases; no copied proof, source file or executable."""
import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import external_carcara_report as v
from unittest.mock import patch

def enc(obj):return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()+b'\n'
def pair(verdict='VALID',expected='VALID'):
    p={'format':v.PLAN,'plan_id':'synthetic-report','method':v.METHOD,'expected_verdict':expected,'artifacts':{k:{'path':k,'sha256':d} for k,d in [('executable',v.EXECUTABLE),('problem','1'*64),('proof','2'*64)]}}
    raw=enc(p);r={'format':v.REPORT,'plan_id':p['plan_id'],'plan_sha256':v.digest(raw),'method':v.METHOD,'artifact_sha256':{k:x['sha256'] for k,x in p['artifacts'].items()},'expected_verdict':expected,'checker_verdict':verdict,'checker_accepted':verdict=='VALID','expectation_matched':verdict==expected,'returncode':None if verdict=='INCONCLUSIVE' else 1 if verdict=='INVALID' else 0,'stdout_sha256':None if verdict=='INCONCLUSIVE' else v.digest((verdict.lower()+'\n').encode()),**{k:False for k in v.AUTHORITY}}
    return p,r

def view(p,r):
    a,b=enc(p),enc(r);return v.inspect(a,v.digest(a),b,v.digest(b))
class ExternalCarcaraReportTests(unittest.TestCase):
 def test_valid_holey_invalid_and_inconclusive_reported_not_verified(self):
    for verdict in sorted(v.VERDICTS):
        for expected in sorted(v.VERDICTS):
            with self.subTest(verdict=verdict,expected=expected):
                out=view(*pair(verdict,expected));self.assertEqual(out['reported_checker_verdict'],verdict);self.assertIs(out['reported_checker_accepted'],verdict=='VALID');self.assertIs(out['reported_expectation_matched'],verdict==expected)
                for flag in ('artifact_bytes_rechecked','backend_execution_performed','stderr_available','scientific_truth_established','producer_authenticated','source_authenticated','canonical_promotion_authorized'):self.assertIs(out[flag],False)
 def test_both_pins_before_parse(self):
    p,r=pair();a,b=enc(p),enc(r)
    with patch.object(v,'load',side_effect=AssertionError('parsed before pin')):
        for x,y,z,w in ((a,'0'*64,b,v.digest(b)),(a,v.digest(a),b,'0'*64)):
            with self.assertRaisesRegex(ValueError,'INDEPENDENT_PIN_MISMATCH'):v.inspect(x,y,z,w)
 def test_repinned_incoherence(self):
    for verdict,key,val in [('HOLEY','checker_accepted',True),('HOLEY','checker_accepted',1),('HOLEY','returncode',False),('HOLEY','returncode',1),('HOLEY','stdout_sha256',v.digest(b'valid\n')),('VALID','expectation_matched',False),('VALID','plan_sha256','0'*64),('VALID','plan_id','other'),('VALID','expected_verdict','HOLEY'),('VALID','method','other'),('VALID','scientific_truth_established',True),('VALID','producer_authenticated',0),('VALID','artifact_sha256',{'executable':v.EXECUTABLE,'problem':'1'*64,'proof':'0'*64}),('INCONCLUSIVE','returncode',0)]:
        with self.subTest(key=key,val=val):
            p,r=pair(verdict);r[key]=val
            with self.assertRaises(ValueError):view(p,r)
 def test_inconclusive_stderr_unknown_but_invalid_distinct(self):
    p,r=pair('INCONCLUSIVE');r.update(returncode=0,stdout_sha256=v.digest(b'valid\n'));self.assertFalse(view(p,r)['reported_checker_accepted'])
    r.update(returncode=1,stdout_sha256=v.digest(b'invalid\n'))
    with self.assertRaisesRegex(ValueError,'INCONCLUSIVE_CONSISTENCY'):view(p,r)
 def test_no_path_dereference_and_bad_encoding(self):
    p,r=pair();self.assertTrue(view(p,r)['reported_checker_accepted']) # names do not exist here
    for path in ('../outside','/absolute','a\\b','a//b','a:drive','a/./b'):
        x=copy.deepcopy(p);x['artifacts']['proof']['path']=path;y=dict(r,plan_sha256=v.digest(enc(x)))
        with self.assertRaisesRegex(ValueError,'ARTIFACT_PATH'):view(x,y)
    a,b=enc(p),enc(r);bad=b.replace(b'"checker_accepted":true',b'"checker_accepted":true,"checker_accepted":false')
    for z in (bad,b' '+b,b.replace(b'"returncode":0',b'"returncode":0.0')):
        with self.assertRaises(ValueError):v.inspect(a,v.digest(a),z,v.digest(z))
