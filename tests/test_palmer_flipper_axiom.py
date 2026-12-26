import json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import palmer_flipper_axiom as a
import candidate_intake as intake
BASE=ROOT/a.BASE
class PalmerFlipperAXIOMTest(unittest.TestCase):
    def test_exact_frozen_raw_source_and_seven_native_results(self):
        raw=(BASE/'association.json').read_bytes();self.assertEqual(intake.digest(raw),'eddebcb9ea46d8a1ea0c7f3163098ac0914163caaa531bdc79cac6c2217d7376');self.assertEqual(raw,intake.encode(a.inspect()));d=json.loads(raw);self.assertEqual([x['claim_status'] if 'claim_status' in x else x['status'] for x in d['rows']],['ACCEPTED']*6+['REJECTED']);self.assertEqual([x['actual_mm'] for x in d['rows']],['28683/151','3329/17','26714/123','15068/2567','505805/18573','44671/2091','44671/2091']);self.assertEqual(d['rows'][-1]['expected_mm'],'44673091/2091000');self.assertTrue(d['rows'][-1]['synthetic_control']);self.assertEqual(d['sample']['included_rows'],342);self.assertEqual(d['sample']['missing_flipper_rows'],2);self.assertEqual(sum(r['included_missing_sex_rows'] for r in d['sample']['species']),9)
        self.assertEqual(d['candidate_review_status'],'UNREVIEWED');self.assertEqual(d['candidate_intake_calculation'],'NOT_PERFORMED');self.assertEqual(len(d['candidate_open_obligations']),4);self.assertFalse(d['canonical_promotion_authorized'])
        actual=(BASE/'actual-recheck.json').read_bytes();self.assertEqual(intake.digest(actual),'c70bbee1c7fc65147cf00faa5d97ef574c3053d5b5cdc8c329d4d94c53ebc4db');r=json.loads(actual);self.assertEqual(len(r['actual_rechecks']),7);self.assertEqual(len(r['actual_invalid_controls_rejected']),5)
    def test_repinned_source_claim_report_and_false_witness_controls(self):
        original=a.checked;frozen=json.loads((BASE/'frozen-association.json').read_bytes())
        for name,change in [('adelie-mean-claim.json',lambda d:d.update(source_sha256='0'*64)),('adelie-mean-assertion.json',lambda d:d['conclusion']['terms']['minuend_sum'].update(den=152)),('gentoo-minus-chinstrap-false-report.json',lambda d:d.update(status='ACCEPTED')),('gentoo-minus-chinstrap-false-report.json',lambda d:d['rational_result']['counterexample']['conclusion_lhs'].update(num=1)),('chinstrap-mean-report.json',lambda d:d.update(population_inference_performed=True))]:
            v=json.loads((BASE/name).read_bytes());change(v);raw=a.canonical(v);m=json.loads(json.dumps(frozen));m['artifacts'][name]['sha256']=intake.digest(raw);manifest=intake.encode(m)
            def fake(root,path,pin):
                replacement={a.BASE+'frozen-association.json':manifest,a.BASE+name:raw}.get(path)
                if replacement is not None:self.assertEqual(intake.digest(replacement),pin);return replacement
                return original(root,path,pin)
            with self.subTest(name=name),patch.object(a,'MANIFEST',intake.digest(manifest)),patch.object(a,'checked',side_effect=fake),self.assertRaises(ValueError):a.inspect()
if __name__=='__main__':unittest.main()
