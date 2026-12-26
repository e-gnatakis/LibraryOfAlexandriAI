"""Independently certify bounded exact binary64 Pearson candidate outputs."""
from itertools import product
from pathlib import Path
from unittest.mock import patch
from fractions import Fraction
from math import nextafter, inf
import struct
import tempfile
import json
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import audit_exp019_exact_pearson as audit
from exp019_exact_pearson import exact_pearson_binary64

class ExactPearsonContractTest(unittest.TestCase):
    def test_exact_frozen_report_and_historical_legacy_failures(self):
        raw=(ROOT/'experiments/exp019-pearson-contract/result.json').read_bytes()
        self.assertEqual(audit.digest(raw),'18da0e2108130fa453b2ecbd98ce7d30f762cffcba5fd44ce0b860581acd018c')
        d=audit.report();self.assertEqual(raw,(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
        self.assertEqual(len(d['synthetic_vector_cases']),15);self.assertEqual(len(d['exact_rounding_boundaries']),6)
        self.assertEqual(len(d['invalid_controls_rejected']),8)
        self.assertEqual([r['actual_legacy_fsum'] for r in d['synthetic_vector_cases'] if 'actual_legacy_fsum' in r],['ZeroDivisionError','0000000000000000','NaN'])
        self.assertTrue(all(r['independent_exact_midpoint_certificate'] for r in d['synthetic_vector_cases']))
        for k in ('historical_raw_trace_reexecution_performed','historical_numerical_cause_established','historical_statistic_replaced','canonical_promotion_authorized','scientific_truth_established'):self.assertIs(d[k],False)

    def test_exhaustive_729_small_ordered_pairs_exact_midpoint(self):
        vectors=list(product((-2.,0.,2.),repeat=3))
        checked=0
        for x,y in product(vectors,repeat=2):
            ref=audit.independent_ratio(x,y)
            result=exact_pearson_binary64(x,y)
            self.assertTrue(audit.certify_midpoint(result,ref),(x,y,result,ref))
            checked+=1
        self.assertEqual(checked,729)

    def test_limit_mixed_scale_and_permuted_inputs(self):
        # Actual maximum length combines subnormal, ordinary and huge represented
        # values. Independent centered Fraction oracle checks the output exactly.
        a=(0.,2.**-1074,-2.**-1074,1e308,-1e308,1.,-2.)
        b=(-1e308,1.,2.**-1074,-1.,1e308,-2.**-1074,0.)
        x=[a[i%len(a)] for i in range(1024)]
        y=[b[(i*3)%len(b)] for i in range(1024)]
        got=exact_pearson_binary64(x,y)
        self.assertTrue(audit.certify_midpoint(got,audit.independent_ratio(x,y)))
        self.assertEqual(audit.bits(got),audit.bits(exact_pearson_binary64(x[::-1],y[::-1])))
        self.assertEqual(audit.bits(exact_pearson_binary64(x,x)),'3ff0000000000000')

    def test_independent_oracle_rejects_wrong_result_wrong_sign_and_tie(self):
        ref=audit.independent_ratio([1.,2.,3.],[1.,1.,2.])
        result=exact_pearson_binary64([1.,2.,3.],[1.,1.,2.])
        self.assertTrue(audit.certify_midpoint(result,ref))
        self.assertFalse(audit.certify_midpoint(nextafter(result,inf),ref))
        self.assertFalse(audit.certify_midpoint(-result,ref))
        a=Fraction(0.5);b=Fraction(nextafter(0.5,inf));m=(a+b)/2
        self.assertTrue(audit.certify_midpoint(float(a),(1,m*m)))
        self.assertFalse(audit.certify_midpoint(float(b),(1,m*m)))
        tiny=Fraction(1,2**1076)
        self.assertTrue(audit.certify_midpoint(-0.0,(-1,tiny*tiny)))
        self.assertFalse(audit.certify_midpoint(0.0,(-1,tiny*tiny)))

    def test_mutated_fixture_even_repinned_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'frozen.json';d=json.loads(audit.FROZEN.read_bytes())
            d['cases'][0]['expected_bits']='0000000000000000'
            raw=json.dumps(d).encode();p.write_bytes(raw)
            with patch.object(audit,'FROZEN',p),self.assertRaises(ValueError):audit.report()
            with patch.object(audit,'FROZEN',p),patch.object(audit,'PIN',audit.digest(raw)),self.assertRaisesRegex(ValueError,'midpoint certificate'):audit.report()

if __name__=='__main__':unittest.main()
