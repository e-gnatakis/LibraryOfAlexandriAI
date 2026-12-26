"""Independent exact finite distortion arithmetic; no native spectral proof."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import candidate_intake as intake
BASE=ROOT/'examples/manual-bibliography'
PREFIX='alpoge-n0-planar-distortion-'
CLAIM_PIN='8fd5d38ed7894509909be9835173592917d5a802f040fa2c07167a7e5a0b43df'
PRIOR_PIN='4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983'
REPORT_PIN='9d94ad8b0f6c46d97959337811ba546071ea25882bb07d33685a0f008184fc50'
PRIOR_URL='https://github.com/e-gnatakis/AXIOM/blob/96af1ba9774158ae03ee2ee2cfad27008aa82675/research/atg-alpoge-n0-bridge/report.json'
REPORT_URL='https://github.com/e-gnatakis/AXIOM/blob/1ae396664a7f68888ee3c225811d56149ef99f48/research/atg-n0-planar-distortion/report.json'
FALSE_FLAGS=('canonical_promotion_authorized','full_atg_verified','inertia_trace_and_compactness_native_verified','optimality_claimed','physics_derived','rh_grh_verified','source_authenticated')
G=[[6,3,3,-10],[3,36,13,18],[3,13,6,3],[-10,18,3,36]]
D=[[0,3,18,3,18],[3,0,18,3,31],[18,18,0,8,18],[3,3,8,0,18],[18,31,18,18,0]]
MINORS=([1246,10509387,-28025032,-110328795],[2686,45700947,5666917428,69937132005])
POINTS=[[0,0],[-123,111],[221,365],[33,161],[422,-8]]

def require(ok):
    if not ok:raise ValueError('N0 distortion scope or finite evidence differs')

def det(a):
    # Laplace expansion, independently of native factor synthesis.
    if len(a)==1:return a[0][0]
    return sum((-1)**j*x*det([r[:j]+r[j+1:] for r in a[1:]]) for j,x in enumerate(a[0]))

def matmul(a,b):
    return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]

def transpose(a):return list(map(list,zip(*a)))

def validate(prior,doc,claim):
    require(claim['id']=='alpoge-n0-planar-distortion-01' and claim['status']=='candidate' and claim['profile']=='generic' and claim['proposed_difference_ppm'] is None)
    ev=claim['evidence'];require([e['id'] for e in ev]==claim['evidence_ids'] and
        [e['type'] for e in ev]==['research_artifact','research_artifact'] and
        [e['url'] for e in ev]==[PRIOR_URL,REPORT_URL] and [e['artifact_sha256'] for e in ev]==[PRIOR_PIN,REPORT_PIN] and
        all(e['license_declared'] is None and e['license_source_url'] is None for e in ev))
    require(all(doc[k] is False for k in FALSE_FLAGS) and doc['source_report_sha256']==PRIOR_PIN and
            doc['source_base']=='96af1ba9774158ae03ee2ee2cfad27008aa82675' and
            doc['native_scope']=='exact rational matrix rank and signed full-rank minor determinant only' and
            doc['metric']=='max absolute additive squared-distance error among ten labelled pairs')
    require(prior['gram2']==doc['source_twice_gram']==G and prior['distance_squared']==doc['source_distance_squared']==D)
    require([[D[0][i]+D[0][j]-D[i][j] for j in range(1,5)] for i in range(1,5)]==G)
    require([det([r[:k] for r in G[:k]]) for k in range(1,5)]==[6,207,138,529])
    # C^2=C, Cx=x for x=(-sum(y),y); exact restriction B to H via T.
    C=[[F(int(i==j))-F(1,5) for j in range(5)] for i in range(5)]
    require(matmul(C,C)==C)
    B=[[-x/2 for x in r] for r in matmul(matmul(C,D),C)]
    T=[[-1]*4]+[[int(i==j) for j in range(4)] for i in range(4)]
    require(matmul(C,T)==T and matmul(matmul(transpose(T),B),T)==[[F(x,2) for x in r] for r in G])
    J=[[1+int(i==j) for j in range(4)] for i in range(4)]
    require(matmul(transpose(T),T)==J)
    native_expected=[]
    for idx,(scale,shift,lam) in enumerate(((250,127,F(254,1000)),(500,157,F(157,1000)))):
        M=[[scale*G[i][j]-shift*J[i][j] for j in range(4)] for i in range(4)]
        require(M==[[2*scale*(F(G[i][j],2)-lam*J[i][j]) for j in range(4)] for i in range(4)])
        mins=[det([r[:k] for r in M[:k]]) for k in range(1,5)]
        piv=[F(a,b) for a,b in zip(mins,[1]+mins[:-1])]; signs=[1 if x>0 else -1 for x in piv]
        row=doc['signed_minor_checks'][idx]
        require(mins==MINORS[idx] and row['matrix']==M and row['minors']==mins and
                row['ldl_pivots']==[[x.numerator,x.denominator] for x in piv] and row['pivot_signs']==signs and
                signs==([1,1,-1,1] if idx==0 else [1,1,1,1]))
        native_expected.extend((f'n0-distortion-{shift}-minor-{i+1}','ACCEPTED',i+1,m) for i,m in enumerate(mins))
    native_expected.append(('n0-distortion-false-rank3','REJECTED',4,MINORS[0][-1]))
    require(len(doc['native'])==len(native_expected)==9)
    for row,(label,status,rank,minor) in zip(doc['native'],native_expected,strict=True):
        require((row['label'],row['status'],row['verified_rank'],row['signed_minor'])==(label,status,rank,{'num':minor,'den':1}) and row['missing_status']==row['tampered_status']=='INCONCLUSIVE' and row['tampered_reason']=='factorization_differs_from_matrix')
        require(all(re.fullmatch(r'[0-9a-f]{64}',row[k]) for k in ('assertion_sha256','evidence_sha256','verification_report_sha256')))
    # Analytic bridge: a centered planar Gram has rank <=2 on H(dim 4).
    # Its nullspace U(dim >=2) intersects the 3-dimensional spectral space
    # of B above 254/1000; B exceeds 157/1000 throughout H. Thus for an
    # orthogonal rank-2 projector onto a suitable U, trace(P B)>411/1000.
    # sum diag(P)^2>=4/5, sum offdiag(P)^2<=6/5, E has 20 entries.
    trace_lower=F(254,1000)+F(157,1000)
    offdiag_bound=2-F(2*2,5)
    trace_error_factor_sq=F(20,4)*offdiag_bound
    require(trace_lower==F(411,1000) and trace_error_factor_sq==6 and
            trace_lower**2>trace_error_factor_sq*F(1,6)**2 and doc['strict_lower']==[1,6])
    # Upper witness computed directly from integer coordinates.
    require(doc['planar_points_numerator']==POINTS and doc['point_denominator']==100 and doc['squared_distance_denominator']==10000)
    ds=[[sum((a-b)**2 for a,b in zip(x,y)) for y in POINTS] for x in POINTS]
    errors=[[ds[i][j]-10000*D[i][j] for j in range(5)] for i in range(5)]
    mx=max(abs(v) for r in errors for v in r);upper=F(mx,10000)
    require(ds==doc['planar_squared_distance_numerator'] and errors==doc['residual_numerator'] and
            mx==doc['max_residual_numerator']==3164 and upper==F(791,2500) and doc['upper']==[791,2500] and upper>F(31,100))
    require(doc['controls']=={'false_numeric_comparison_rejected':True,'reversed_minor_sign_rejected':True,'witness_fails_upper_31_over_100':True})
    # Attainment is a separate compactness argument: anchor q0=0, use
    # the explicit nonempty sublevel delta<=upper. Each remaining squared
    # norm is bounded by D_0i+upper, finite positive; the sublevel is closed.
    require(all(F(D[0][i])+upper>0 for i in range(1,5)))

class DistortionCandidateTests(unittest.TestCase):
    def setUp(self):
        self.raw=(BASE/(PREFIX+'claim.json')).read_bytes();prior=(BASE/'alpoge-n0-planar-obstruction-report.json').read_bytes();report=(BASE/(PREFIX+'report.json')).read_bytes()
        self.assertEqual((len(prior),len(report)),(6575,9681))
        self.assertEqual(tuple(sha256(x).hexdigest() for x in (self.raw,prior,report)),(CLAIM_PIN,PRIOR_PIN,REPORT_PIN))
        self.claim,self.prior,self.report=map(json.loads,(self.raw,prior,report))
    def test_generic_intake_distinct_from_predecessor(self):
        other=(BASE/'alpoge-n0-planar-obstruction-claim.json').read_bytes();queue=intake.queue([other,self.raw]);row=queue['rows'][1]
        self.assertEqual(row['candidate']['id'],'alpoge-n0-planar-distortion-01');self.assertEqual(row['review_status'],'UNREVIEWED');self.assertEqual(row['calculation'],{'state':'NOT_PERFORMED'})
        self.assertFalse(queue['canonical_promotion_authorized']);self.assertFalse(queue['registry_mutated'])
    def test_independent_exact_arithmetic(self):validate(self.prior,self.report,self.claim)
    def test_semantic_negatives(self):
        for k in FALSE_FLAGS:
            bad=deepcopy(self.report);bad[k]=True
            with self.assertRaises(ValueError):validate(self.prior,bad,self.claim)
        for edit in (lambda d:d.update(strict_lower=[1,5]),lambda d:d.update(upper=[31,100]),lambda d:d['native'][8].update(status='ACCEPTED'),lambda d:d['native'][2]['signed_minor'].update(num=28025032),lambda d:d['native'][0].update(missing_status='REJECTED'),lambda d:d.update(source_report_sha256='0'*64),lambda d:d['signed_minor_checks'][0]['pivot_signs'].__setitem__(2,1),lambda d:d['planar_points_numerator'][1].__setitem__(0,-122)):
            bad=deepcopy(self.report);edit(bad)
            with self.assertRaises(ValueError):validate(self.prior,bad,self.claim)
        prior=deepcopy(self.prior);prior['distance_squared'][1][0]=4
        with self.assertRaises(ValueError):validate(prior,self.report,self.claim)
        claim=deepcopy(self.claim);claim['evidence'][0]['artifact_sha256']='a'*64
        with self.assertRaises(ValueError):validate(self.prior,self.report,claim)

if __name__=='__main__':unittest.main()
