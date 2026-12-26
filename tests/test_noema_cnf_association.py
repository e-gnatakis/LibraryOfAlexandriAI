import json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import noema_cnf_association as c
import candidate_intake as intake
BASE=ROOT/c.BASE
class CNFAssociationTest(unittest.TestCase):
    def test_exact_pins_independent_source_truth_and_recorded_nonproof(self):
        raw=(BASE/'association.json').read_bytes();self.assertEqual(intake.digest(raw),'02df478b51bd0c2434b8587727c2bbacb39ec1a199a998b3962f69a70760a8d6');self.assertEqual(raw,intake.encode(c.inspect()));d=json.loads(raw);a,b,i=d['rows']
        self.assertEqual([x['recorded_native_status'] for x in d['rows']],['ACCEPTED','REJECTED','INCONCLUSIVE']);self.assertEqual(a['independent_finite_source_satisfying_assignments'],[]);self.assertEqual(a['actual_report_proof']['steps_checked'],3);self.assertEqual(b['actual_report_refutation']['assignment'],{'x':False,'y':True});self.assertEqual(i['independent_finite_source_satisfying_assignments'],[{'x':False,'y':True}]);self.assertIsNone(i['actual_report_proof']);self.assertIsNone(i['actual_report_refutation']);self.assertEqual(i['communicated_disposition'],'NEITHER_ESTABLISHED');self.assertFalse(d['native_codec_or_backend_executed_by_export']);self.assertFalse(d['canonical_promotion_authorized']);self.assertFalse(d['producer_authenticated'])
        actual=(BASE/'actual-recheck.json').read_bytes();self.assertEqual(intake.digest(actual),'e4f4d40f61cd53d03762adcdb2501f94bd49c65bd9bf2bdc00bb480a2ac283fe');v=json.loads(actual);self.assertTrue(v['actual_noema_native_and_bound_equal']);self.assertEqual(v['actual_noema_recorded_report_comparison']['overall'],'MATCH');self.assertEqual(v['actual_axiom_receiver_sha256'],'eecc64daf955b12bc1206694782f3165b7dd9e375e840e0cf02eff09fe56cf7b');self.assertFalse(v['actual_axiom_receiver_result']['native_codec_validated']);self.assertEqual(len(v['actual_negative_controls_rejected']),5)
    def test_repinned_source_projection_and_attribution_mismatch(self):
        original=c.checked;frozen=json.loads((BASE/'frozen-association.json').read_bytes())
        for name,change in [('distributed-contradiction-assertion.json',lambda d:d['clauses'][0].update(literals=[1])),('bound.json',lambda d:d['entries'][0]['report'].update(literal_operations=0)),('bound.json',lambda d:d['entries'][0]['attribution'].update(actor='Other')),('normalized-expected.json',lambda d:d['reports'][2].update(disposition='REFUTATION_OF_STATED_UNSAT')),('invented-resolvent-report.json',lambda d:d.update(satisfiability_established=True))]:
            value=json.loads((BASE/name).read_bytes());change(value);raw=c.canonical(value);m=json.loads(json.dumps(frozen));m['artifacts'][name]['sha256']=intake.digest(raw);manifest=intake.encode(m)
            def fake(root,path,pin):
                replacement={c.BASE+'frozen-association.json':manifest,c.BASE+name:raw}.get(path)
                if replacement is not None:self.assertEqual(intake.digest(replacement),pin);return replacement
                return original(root,path,pin)
            with self.subTest(name=name),patch.object(c,'MANIFEST',intake.digest(manifest)),patch.object(c,'checked',side_effect=fake),self.assertRaises(ValueError):c.inspect()
if __name__=='__main__':unittest.main()
