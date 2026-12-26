"""Independent finite N0 arithmetic and exact archive checks; no scientific admission."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from itertools import product, combinations
import json
from math import isqrt
from pathlib import Path
import re
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import candidate_intake as intake

BASE=ROOT/'examples/manual-bibliography'
PREFIX='alpoge-n0-planar-obstruction-'
CLAIM_PIN='d43cf5c79beb2059782c4d7365b6d8a73b84b87c2dba871ea69da634fb366534'
META_PIN='d4eba295237093cb6f0906f641e81fa35f29082a9529d2b15be447c56743f34c'
REPORT_PIN='4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983'
UPSTREAM='https://github.com/e-gnatakis/AXIOM/blob/96af1ba9774158ae03ee2ee2cfad27008aa82675/research/atg-alpoge-n0-bridge/'
RUBINSTEIN='https://github.com/mrubinst/alpoge-claude-rh-explained/blob/012038c8a91a873fe0e3b610a8113ab2eba1e9e6/rh-outline.tex'
ATG='https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L125-L193'
G=[[6,3,3,-10],[3,36,13,18],[3,13,6,3],[-10,18,3,36]]
MINORS=[6,207,138,529]
FALSE_FLAGS=('canonical_promotion_authorized','full_atg_verified','rh_grh_verified',
             'physics_derived','source_authenticated','source_bytes_rechecked')

def require(ok):
    if not ok:
        raise ValueError('N0 evidence or scope differs')

def det(rows):
    a=[list(map(F,r)) for r in rows]; out=F(1)
    for k in range(len(a)):
        piv=next((i for i in range(k,len(a)) if a[i][k]),None)
        if piv is None:return F(0)
        if piv!=k:a[k],a[piv]=a[piv],a[k];out=-out
        q=a[k][k];out*=q
        for i in range(k+1,len(a)):
            t=a[i][k]/q
            for j in range(k+1,len(a)):a[i][j]-=t*a[k][j]
            a[i][k]=0
    return out

def q2(x):
    return sum(x[i]*G[i][j]*x[j] for i,j in product(range(4),repeat=2))

def add(*xs):
    return tuple(sum(t) for t in zip(*xs))
def mul(a,b):
    x,y=a;u,v=b
    return x*u-6*y*v,x*v+y*u+y*v
def conj(a):
    return a[0]+a[1],-a[1]
def neg(a):
    return -a[0],-a[1]

def validate_report(meta,doc,claim):
    require(meta['source']['url']==RUBINSTEIN and meta['source']['author']=='Michael O. Rubinstein' and
            meta['source']['version']=='1.5.15' and meta['source']['date']=='2026-12-11' and
            meta['source']['git_blob']=='c5640a3e204825afd013f87c9756063ccc0cbd35' and
            meta['atg_source']['url']==ATG and meta['atg_source']['commit']=='2c4c41bc28c6b9ea621a8ca587988cfff55c269c' and
            meta['atg_source']['git_blob']=='0a77d073455e0aad605714aed0fc009598b633a6' and meta['atg_source']['source_binary_sha256'] is None)
    ev=claim['evidence']
    require(claim['id']=='alpoge-n0-planar-obstruction-01' and claim['status']=='candidate' and
            claim['profile']=='generic' and claim['proposed_difference_ppm'] is None and
            [e['id'] for e in ev]==claim['evidence_ids'] and
            [e['type'] for e in ev]==['primary_manuscript','primary_manuscript','research_artifact','research_artifact'] and
            [e['url'] for e in ev]==[RUBINSTEIN,ATG,UPSTREAM+'source-metadata.json',UPSTREAM+'report.json'] and
            [e['artifact_sha256'] for e in ev]==[None,None,META_PIN,REPORT_PIN] and
            all(e['license_declared'] is None and e['license_source_url'] is None for e in ev))
    require(doc['source_metadata_sha256']==META_PIN and all(doc[k] is False for k in FALSE_FLAGS) and
            doc['native_scope']=='exact rational matrix rank only')
    c=meta['claims'];require(c['omega_relation']=='omega^2=omega-6' and
          c['H']==[[3,[1,1]],[[2,-1],3]] and c['gram2']==G==doc['gram2'])
    minors=[det([r[:k] for r in G[:k]]) for k in range(1,5)]
    require(minors==MINORS==doc['leading_principal_minors'] and c['gram2_det']==529 and
            c['rank']==4 and c['planar_control_rank']==2 and c['split_control_rank']==4)
    require(det([[2,1,0,0],[1,12,0,0],[0,0,2,1],[0,0,1,12]])==529)
    # Independently derive doubled real Gram from Hermitian ring arithmetic.
    H=(((3,0),(1,1)),((2,-1),(3,0)))
    zero=(0,0); one=(1,0); w=(0,1)
    b=[(one,zero),(w,zero),(zero,one),(zero,w)]
    def herm(x,y):
        return add(*(mul(mul(conj(x[i]),H[i][j]),y[j]) for i,j in product(range(2),repeat=2)))
    require([[2*herm(x,y)[0]+herm(x,y)[1] for y in b] for x in b]==G)
    p=[(0,0,0,0)]+[tuple(int(i==j) for i in range(4)) for j in range(4)]
    D=[[q2(tuple(a-b for a,b in zip(x,y)))/F(2) for y in p] for x in p]
    require(D==doc['distance_squared'] and [[D[0][i]+D[0][j]-D[i][j] for j in range(1,5)] for i in range(1,5)]==G)
    # Positive leading minors, then independent Cauchy bound in the G-inner
    # product. q2(x)<=6 implies x_i²<=6(G^-1)_ii. Exhaust exact box:
    cof=[det([r[:i]+r[i+1:] for j,r in enumerate(G) if i!=j]) for i in range(4)]
    require(cof==[828,138,828,138])
    bounds=[isqrt(int(6*d//529)) for d in cof];require(bounds==[3,1,3,1])
    points=[x for x in product(*(range(-n,n+1) for n in bounds)) if any(x)]
    require(len(points)==440 and min(map(q2,points))==6)
    shell={x for x in points if q2(x)==6}
    reps=[tuple(a+b) for a,b in doc['frame_representatives']]
    require(len(shell)==12==doc['shell_count'] and c['minimum']==doc['min_nonzero_squared_norm']==3 and
            len(reps)==c['frame_pairs']==6 and set(reps)|{tuple(-a for a in x) for x in reps}==shell)
    vectors=[(tuple(x[:2]),tuple(x[2:])) for x in reps]
    directions=[add(mul(x[0],y[1]),neg(mul(x[1],y[0]))) for x,y in combinations(vectors,2)]
    require(len(directions)==15==c['projective_pairs'] and all(x!=zero for x in directions) and
            [list(d) for d in directions]==doc['nonzero_direction_determinants'])
    frames=[[list(add(*(mul(v[i],herm(v,z)) for v in vectors))) for i in range(2)] for z in b]
    expected=[[[9,0],[0,0]],[[0,9],[0,0]],[[0,0],[9,0]],[[0,0],[0,9]]]
    require(frames==expected==doc['frame_images'] and c['frame_sum']==9 and c['frame_length']==3)
    # Independent box is not the producer's smaller norm-ball enumeration.
    norm_elements=[list(x) for x in product(range(-3,4),range(-1,2)) if x[0]**2+x[0]*x[1]+6*x[1]**2<=9]
    require(norm_elements==doc['small_norm_elements'] and len(norm_elements)==15 and doc['enumerated_pairs']==225)
    require(meta['failed_initial_hypothesis']['minimum']==2 and q2((1,0,-1,0))==6 and doc['failed_initial_min2_witness_q']==3)
    native=doc['native'];expect=[('n0-real-gram-rank4','ACCEPTED',4,529),
        ('n0-false-rank2','REJECTED',4,529),('n0-planar-restriction','ACCEPTED',2,207),
        ('split-rank2-hermitian-real-rank4','ACCEPTED',4,529)]
    require(len(native)==4)
    for row,(label,status,rank,minor) in zip(native,expect,strict=True):
        require((row['label'],row['status'],row['verified_rank'],row['minor'])==(label,status,rank,{'num':minor,'den':1}) and
                row['tampered_status']==row['missing_status']=='INCONCLUSIVE' and
                row['tampered_reason']=='factorization_differs_from_matrix')
        require(all(re.fullmatch(r'[0-9a-f]{64}',row[k]) for k in ('assertion_sha256','evidence_sha256','report_sha256','verification_report_sha256','schema_sha256','evidence_schema_sha256')))

class N0CandidateTests(unittest.TestCase):
    def setUp(self):
        self.raw=(BASE/(PREFIX+'claim.json')).read_bytes()
        meta=(BASE/(PREFIX+'source-metadata.json')).read_bytes()
        report=(BASE/(PREFIX+'report.json')).read_bytes()
        self.assertEqual(sha256(self.raw).hexdigest(),CLAIM_PIN)
        self.assertEqual((len(meta),len(report)),(2721,6575))
        self.assertEqual((sha256(meta).hexdigest(),sha256(report).hexdigest()),(META_PIN,REPORT_PIN))
        self.claim,self.meta,self.report=map(json.loads,(self.raw,meta,report))
    def test_generic_intake(self):
        result=intake.queue([self.raw]);row=result['rows'][0]
        self.assertEqual(row['review_status'],'UNREVIEWED')
        self.assertEqual(row['calculation'],{'state':'NOT_PERFORMED'})
        self.assertFalse(result['registry_mutated'])
        self.assertFalse(result['canonical_promotion_authorized'])
    def test_independent_exact_arithmetic(self):
        validate_report(self.meta,self.report,self.claim)
    def test_negative_semantic_controls(self):
        for key in FALSE_FLAGS:
            doc=deepcopy(self.report);doc[key]=True
            with self.assertRaises(ValueError):validate_report(self.meta,doc,self.claim)
        for mutate in (
            lambda d:d.update(min_nonzero_squared_norm=2),
            lambda d:d['gram2'][0].__setitem__(0,4),
            lambda d:d['distance_squared'][1].__setitem__(2,17),
            lambda d:d.update(shell_count=10),
            lambda d:d['native'][1].update(status='ACCEPTED'),
            lambda d:d['native'][2].update(missing_status='REJECTED'),
            lambda d:d['frame_images'][0][0].__setitem__(0,8)):
            doc=deepcopy(self.report);mutate(doc)
            with self.assertRaises(ValueError):validate_report(self.meta,doc,self.claim)
        meta=deepcopy(self.meta);meta['atg_source']['source_binary_sha256']='a'*64
        with self.assertRaises(ValueError):validate_report(meta,self.report,self.claim)
        claim=deepcopy(self.claim);claim['evidence'][-1]['artifact_sha256']='a'*64
        with self.assertRaises(ValueError):validate_report(self.meta,self.report,claim)

if __name__=='__main__':unittest.main()
