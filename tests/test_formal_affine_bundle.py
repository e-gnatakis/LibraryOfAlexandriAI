import json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import formal_affine_bundle as f
import candidate_intake as intake
BASE=ROOT/f.BASE
class FormalAffineBundleTest(unittest.TestCase):
    def test_exact_frozen_source_and_independent_oracle(self):
        raw=(BASE/'association.json').read_bytes();self.assertEqual(intake.digest(raw),'f5d048679b10e938f23d5392023bba9a829fda5bf5f7378d98afb2b73d60373a');self.assertEqual(raw,intake.encode(f.inspect()));d=json.loads(raw);u,c,a,y=d['rows']
        self.assertEqual([(r['original_claim'],r['original_claim_status'],r['verified_bundle_kind']) for r in d['rows']],[('UNIQUE','REJECTED','BASIS_VERIFIED'),('CONSISTENT','ACCEPTED','BASIS_VERIFIED'),('CONSISTENT','ACCEPTED','BASIS_VERIFIED'),('INCONSISTENT','ACCEPTED','INCONSISTENT_VERIFIED')]);self.assertEqual(u['independent_rational_oracle'],c['independent_rational_oracle']);self.assertNotEqual(c['source_sha256'],u['source_sha256']);self.assertEqual(c['source_sha256'],a['source_sha256']);self.assertNotEqual(c['independent_rational_oracle']['basis'],a['independent_rational_oracle']['basis']);self.assertEqual(y['independent_rational_oracle']['dual_times_b'],'1');self.assertFalse(y['complete_family_established']);self.assertFalse(d['canonical_promotion_authorized']);self.assertFalse(d['actual_backend_recheck_performed_by_export'])
        archive=(BASE/'actual-recheck.json').read_bytes();self.assertEqual(intake.digest(archive),'2510e299aaaa86a496418cb7a24e87d5a8f5939d60eb3d877c59ab7086ddb3f5');saved=json.loads(archive);self.assertEqual(len(saved['actual_rechecks']),4);self.assertEqual(len(saved['actual_negative_controls_rejected']),5)
    def test_repinned_source_basis_and_status_mismatch(self):
        original=f.checked;frozen=json.loads((BASE/'frozen-association.json').read_bytes())
        for name,change in [('unique-source.json',lambda d:d.update(claim='CONSISTENT')),('consistent-bundle.json',lambda d:d['basis_assertion']['nullspace_basis'][0][0].update(num=3)),('unique-verification.json',lambda d:d.update(source_claim_status='ACCEPTED'))]:
            value=json.loads((BASE/name).read_bytes());change(value);raw=f.canonical(value);m=json.loads(json.dumps(frozen));m['artifacts'][name]['sha256']=intake.digest(raw);manifest=intake.encode(m)
            def fake(root,path,pin):
                replacement={f.BASE+'frozen-association.json':manifest,f.BASE+name:raw}.get(path)
                if replacement is not None:self.assertEqual(intake.digest(replacement),pin);return replacement
                return original(root,path,pin)
            with self.subTest(name=name),patch.object(f,'MANIFEST',intake.digest(manifest)),patch.object(f,'checked',side_effect=fake),self.assertRaises(ValueError):f.inspect()
if __name__=='__main__':unittest.main()
