import json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import codata_rounding_axiom as a
import candidate_intake as intake
BASE=ROOT/a.BASE
class CodataRoundingAxiomTest(unittest.TestCase):
    def test_exact_frozen_candidate_source_and_rounding_oracle(self):
        raw=(BASE/'association.json').read_bytes();self.assertEqual(intake.digest(raw),'560fba5e123f75dfac6df1b46e4e1fa79c27c275daf5aabe0e032b01dd4f1e90');self.assertEqual(raw,intake.encode(a.inspect()));d=json.loads(raw);p,b,c=d['rows']
        self.assertEqual([(r['actual_relation'],r['claim_status'],r['synthetic_control']) for r in d['rows']],[('OVERLAP','ACCEPTED',False),('DISJOINT','REJECTED',True),('DISJOINT','ACCEPTED',True)]);self.assertEqual(p['independent_rounding_oracle']['quotient_interval'],['334524385189000/182187674279','111508128397000/60729224759']);self.assertEqual(p['independent_rounding_oracle']['overlap_witness'],'3672305346851/2000000000');self.assertEqual(b['independent_rounding_oracle']['disjoint_gap'],'120050281401909/121458449518000000000');self.assertEqual(b['independent_rounding_oracle']['disjoint_gap'],c['independent_rounding_oracle']['disjoint_gap'])
        self.assertEqual(d['candidate_review_status'],'UNREVIEWED');self.assertEqual(d['candidate_intake_calculation'],'NOT_PERFORMED');self.assertEqual(len(d['candidate_open_obligations']),5)
        for k in ('raw_table_available_or_rechecked','covariance_used','measurement_uncertainty_propagated','measurement_replication','scientific_truth_established','canonical_promotion_authorized'):self.assertFalse(d[k])
        actual=(BASE/'actual-recheck.json').read_bytes();self.assertEqual(intake.digest(actual),'bd6ef915306b9ba48f1254248f533e50c9ebbe71c147d19962762c8ec137ca9a');v=json.loads(actual);self.assertTrue(v['actual_axiom_replay_performed']);self.assertEqual(len(v['actual_rechecks']),3);self.assertEqual(len(v['actual_invalid_controls_rejected']),4)
    def test_repinned_source_relation_scope_and_report_mismatch(self):
        actual=a.checked;frozen=json.loads((BASE/'frozen-association.json').read_bytes())
        for name,change in [('published-overlap-report.json',lambda d:d.update(source_values_sha256='0'*64)),('synthetic-false-overlap-report.json',lambda d:d.update(status='ACCEPTED')),('published-overlap-report.json',lambda d:d.update(measurement_uncertainty_propagated=True)),('synthetic-disjoint-report.json',lambda d:d.update(disjoint_gap='1')),('published-overlap-claim.json',lambda d:d.update(synthetic_ratio='1836.152674426'))]:
            v=json.loads((BASE/name).read_bytes());change(v);raw=a.canonical(v);m=json.loads(json.dumps(frozen));m['artifacts'][name]['sha256']=intake.digest(raw);manifest=intake.encode(m)
            def fake(root,path,pin):
                replacement={a.BASE+'frozen-association.json':manifest,a.BASE+name:raw}.get(path)
                if replacement is not None:self.assertEqual(intake.digest(replacement),pin);return replacement
                return actual(root,path,pin)
            with self.subTest(name=name),patch.object(a,'MANIFEST',intake.digest(manifest)),patch.object(a,'checked',side_effect=fake),self.assertRaises(ValueError):a.inspect()
if __name__=='__main__':unittest.main()
