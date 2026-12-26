"""Actual pinned normal-case association and independently derived mapping checks."""
import copy,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import pearson_normal_axiom as a

class PearsonNormalAssociationTest(unittest.TestCase):
    def test_exact_association_and_signed_source_midpoints(self):
        raw=(ROOT/a.DIR/'association.json').read_bytes()
        self.assertEqual(a.digest(raw),'260a0c9a073111c8a1940c6da2a28db38e8cf178530b55f6e942bf8f5c182041')
        d=a.inspect();self.assertEqual(raw,a.pretty(d))
        x,y,c=d['source_cases'];self.assertEqual([r['selected_bits'] for r in (x,y,c)],['3febb67ae8584caa','bfebb67ae8584caa','3febb67ae8584cab'])
        self.assertEqual([r['covariance_numerator'] for r in (x,y,c)],[3,-3,3])
        self.assertEqual([r['midpoint_margins']['strict_lower_margin'] for r in (x,y,c)],[59404585790058263,59404585790058263,-2999121182373433])
        self.assertEqual([r['midpoint_margins']['strict_upper_margin'] for r in (x,y,c)],[2999121182373433,2999121182373433,65402828154805137])
        self.assertEqual([r['origin'] for r in (x,y,c)],['OBSERVED_SYNTHETIC_CONTRACT_RESULT']*2+['SYNTHETIC_FALSE_ADJACENT_CONTROL'])
        self.assertEqual([r['status'] for r in d['native_cases']],['ACCEPTED']*5+['REJECTED'])
        self.assertEqual(d['native_cases'][-1]['witness'],{'assignment':{'t':{'num':0,'den':1}},'value':{'num':-2999121182373434,'den':1}})
        actual=(ROOT/a.DIR/'actual-recheck.json').read_bytes();self.assertEqual(a.digest(actual),'9ba45fd2bd53e9835350a8a13113b7b1a7d07724a38f0e64f127ed2bfc5bd7c7')
        r=json.loads(actual);self.assertEqual({k:r[k] for k in d},d);self.assertIs(r['actual_backend_recheck_performed'],True)
        self.assertTrue(all(x['actual_native_recheck_matches_archived'] for x in r['actual_rechecks']))
        for key in ('historical_raw_trace_reexecution_performed','historical_numerical_cause_established','general_rounding_verification_established','scientific_truth_established','canonical_promotion_authorized','source_authenticated'):
            self.assertIs(d[key],False)

    def test_repin_altered_source_or_observed_bits_rejected(self):
        f,rows=a.original()
        src=json.loads((ROOT/f['source_frozen_cases']['path']).read_bytes());res=json.loads((ROOT/f['source_actual_result']['path']).read_bytes())
        d=copy.deepcopy(src);next(x for x in d['cases'] if x['case_id']=='irrational-root')['y_bits'][0]='4000000000000000'
        with self.assertRaises(ValueError):a.source_mapping(f,d,res)
        d=copy.deepcopy(res);next(x for x in d['synthetic_vector_cases'] if x['case_id']=='irrational-root')['actual_bits']='3febb67ae8584cab'
        with self.assertRaises(ValueError):a.source_mapping(f,src,d)
        d=copy.deepcopy(f);d['cases'][2]['selected_bits']='3febb67ae8584cac'
        with self.assertRaises(ValueError):a.source_mapping(d,src,res)

    def test_independent_mapping_rejects_rehashed_native_transplant(self):
        m,raw=a.archive()
        for name,change in [
          ('pearson-normal-lower-assertion.json',lambda d:d['polynomial']['args'].pop()),
          ('pearson-positive-sign-assertion.json',lambda d:d['variables'][0].update(min={'num':-3,'den':1},max={'num':-3,'den':1})),
          ('pearson-normal-lower-certificate.json',lambda d:d['leaves'][0].update(coefficients=[{'num':1,'den':1}])),
          ('pearson-adjacent-higher-false-lower-report.json',lambda d:d.update(verified_outcome='ACCEPTED',nonnegativity_established=True))]:
            r=dict(raw);obj=json.loads(r[name]);change(obj);r[name]=a.encoded(obj)
            # Even receiving altered/rehashed archive bytes cannot establish the
            # independent source-derived assertion/certificate or native outcome.
            with patch.object(a,'archive',return_value=(m,r)),self.assertRaises(ValueError):a.inspect()

if __name__=='__main__':unittest.main()
