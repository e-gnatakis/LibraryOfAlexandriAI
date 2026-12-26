import copy,json,sys,unittest
from unittest.mock import patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import cross_project_evidence as catalog
import candidate_intake as intake

class CrossProjectEvidenceTest(unittest.TestCase):
    def test_exact_export_and_literal_outcomes(self):
        raw=(ROOT/'web/cross-project-evidence.json').read_bytes()
        self.assertEqual(raw,intake.encode(catalog.snapshot()))
        self.assertEqual(intake.digest(raw),'f41fd736ac8f4ad397173bd3928f3085fb2e43fbca9a55cbc36bcc24b400ff1c')
        d=json.loads(raw);a,b,c,p=d['profiles']
        self.assertEqual([(x['literal_claim'],x['status'],x['method_outcome']) for x in a['cases']],[('UNIQUE','REJECTED','BASIS_VERIFIED'),('CONSISTENT','ACCEPTED','BASIS_VERIFIED'),('CONSISTENT','ACCEPTED','BASIS_VERIFIED'),('INCONSISTENT','ACCEPTED','INCONSISTENT_VERIFIED')])
        self.assertNotEqual(a['cases'][0]['source_sha256'],a['cases'][1]['source_sha256'])
        self.assertEqual(a['cases'][1]['source_sha256'],a['cases'][2]['source_sha256'])
        self.assertEqual([x['status'] for x in b['cases']],['ACCEPTED','REJECTED','INCONCLUSIVE'])
        self.assertEqual(b['cases'][2]['detail']['native_reason'],'declared_resolvent_differs_from_exact_resolution')
        self.assertEqual([(x['origin'],x['status'],x['established']) for x in c['cases']],[('PUBLISHED_DISPLAY','ACCEPTED','OVERLAP'),('SYNTHETIC_CONTROL','REJECTED','DISJOINT'),('SYNTHETIC_CONTROL','ACCEPTED','DISJOINT')])
        self.assertEqual([x['established'] for x in p['cases']],['28683/151 mm','3329/17 mm','26714/123 mm','15068/2567 mm','505805/18573 mm','44671/2091 mm','44671/2091 mm'])
        self.assertEqual((p['cases'][-1]['origin'],p['cases'][-1]['status']),('SYNTHETIC_CONTROL','REJECTED'))
        for x,n in [(c,5),(p,4)]:
            self.assertEqual(x['candidate']['review_status'],'UNREVIEWED');self.assertEqual(x['candidate']['intake_calculation'],'NOT_PERFORMED');self.assertEqual(len(x['candidate']['open_obligations']),n)
        for k in ('current_export_backend_execution','canonical_promotion_authorized','scientific_truth_established','source_authentication_established'):self.assertIs(d[k],False)

    def test_tampered_and_coordinated_repin_rejected(self):
        original=catalog.checked
        for profile in catalog.PROFILES:
            name=profile[0];target=f'experiments/{name}/actual-recheck.json'
            def tamper(root,path,sha):
                if path==target:
                    data=json.loads(original(root,path,sha));data['canonical_promotion_authorized']=True
                    return intake.encode(data)
                return original(root,path,sha)
            # Even if the caller's archive reader returned coordinated altered, repinned bytes,
            # the original reconstructed association remains an independent binding.
            with patch.object(catalog,'checked',side_effect=tamper),self.assertRaises(ValueError):catalog.snapshot()
        for name,field in [('formal-affine-bundle','verification_sha256'),('codata-rounding-axiom','status'),('palmer-flipper-axiom','actual_mm')]:
            path=ROOT/'experiments'/name
            a=json.loads((path/'association.json').read_bytes());r=json.loads((path/'actual-recheck.json').read_bytes())
            r['actual_rechecks'][0][field]='wrong'
            with self.assertRaises(ValueError):catalog.cases(name,a,r)
        name='noema-cnf-bridge';path=ROOT/'experiments'/name
        a=json.loads((path/'association.json').read_bytes());r=json.loads((path/'actual-recheck.json').read_bytes())
        r['actual_axiom_receiver_result']['cases'][-1]['status']='ACCEPTED'
        with self.assertRaises(ValueError):catalog.cases(name,a,r)
