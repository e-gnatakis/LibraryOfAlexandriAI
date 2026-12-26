"""Independent exact finite ATG candidate checks; no general theorem or authority."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import candidate_intake as intake

BASE=ROOT/'examples/manual-bibliography'
CLAIM_PIN='8447acd1a298dec66815d722cd9bf94ee8a0df032aeea80fc6418ce436a6538d'
META_PIN='9ee5626546ab41cb9c4fe29adf45e743b7444b34311291d78fbeb0f4405fa6e9'
REPORT_PIN='f9432aa3a2d6944cae597230361cff9b54748199fbf09d6be02df76ad7436f26'
IDENTITY='atg-unit-distance-bridge-01'
UPSTREAM='https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/'
ATG='https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex'
UNIT='https://cdn.openai.com/pdf/74c24085-19b0-4534-9c90-465b8e29ad73/unit-distance-proof.pdf'
FALSE_FLAGS=('canonical_promotion_authorized','finite_graph_and_cut_checks_native_verified',
             'full_atg_theorem_verified','physics_derived','producer_authenticated',
             'scientific_truth_established','source_binary_rechecked',
             'source_identity_authenticated','unit_distance_theorem_verified')


def require(ok):
    if not ok:
        raise ValueError('ATG finite evidence or scope differs')


def rational(x):
    return F(x['num'],x['den'])


def sparse_rank(edges,vertices):
    # Literal support with binary tuples per local vertex; no
    # floating-point matrix rank or AXIOM implementation is imported.
    ports=[[i for i,e in enumerate(edges) if v in e] for v in range(9)]
    left=set(vertices)
    rows={}
    for bits in product((0,1),repeat=len(edges)):
        locals_=tuple(tuple(bits[i] for i in p) for p in ports)
        row=tuple(locals_[i] for i in range(9) if i in left)
        col=tuple(locals_[i] for i in range(9) if i not in left)
        rows.setdefault(row,set()).add(col)
    supports={frozenset(cols) for cols in rows.values()}
    seen=set()
    for cols in supports:
        require(not seen.intersection(cols))
        seen.update(cols)
    # Distinct nonempty disjoint row supports are linearly independent
    # over Q and C, so their count is the exact flattening rank.
    require(sum(len(x) for x in rows.values())==4096)
    return len(supports)


def validate_report(meta,doc,claim):
    require(meta['format']=='AXIOM-ATG-UNIT-DISTANCE-SOURCE-METADATA/0.1' and
            doc['format']=='AXIOM-ATG-UNIT-DISTANCE-REPLAY/0.1' and
            meta['claim_id']==doc['claim_id']==claim['id']==IDENTITY and
            doc['source_metadata_sha256']==META_PIN and
            doc['source_binary_sha256'] is None and meta['source_binary_pin_status']=='NOT_AVAILABLE' and
            all(doc[k] is False for k in FALSE_FLAGS) and
            doc['root_relation_and_irrationality_separate_classical_argument'] is True and
            doc['native_scope']=='formal polynomial residual identity only')
    sources=meta['sources']
    require([(r['id'],r['url']) for r in sources]==[('atg-dec11',ATG),('unit-distance-may20',UNIT)] and
            all(r['source_binary_sha256'] is None for r in sources) and
            sources[0]['edition']=='2026-12-11' and sources[0]['manuscript_title_date']=='2026-12-09' and
            sources[0]['observed_git_blob_sha1']=='0a77d073455e0aad605714aed0fc009598b633a6' and
            sources[1]['announced']=='2026-05-20')
    ev=claim['evidence']
    require(claim['status']=='candidate' and claim['profile']=='generic' and
            claim['proposed_difference_ppm'] is None and len(ev)==4 and
            [e['id'] for e in ev]==claim['evidence_ids'] and
            [e['type'] for e in ev]==['primary_manuscript','primary_manuscript','research_artifact','research_artifact'] and
            [e['url'] for e in ev]==[ATG,UNIT,UPSTREAM+'source-metadata.json',UPSTREAM+'report.json'] and
            [e['artifact_sha256'] for e in ev]==[None,None,META_PIN,REPORT_PIN] and
            all(e['license_declared'] is None and e['license_source_url'] is None for e in ev))
    require(meta['formal_identity']['variables']==['a','b','r'] and
            meta['formal_identity']['left']=='(2a+b*r)^2+(b*r)^2-4(a^2+b^2+a*b*r)' and
            meta['formal_identity']['right']=='2*b^2*(r^2-2)' and
            meta['formal_identity']['expected']=='ACCEPTED' and
            [(x['name'],x['expected']) for x in meta['formal_identity']['negative_controls']]==
            [('wrong-mixed-coefficient','REJECTED'),('drop-residual','REJECTED')])
    require(doc['native_assertion_schema_sha256']=='90570c13b8f23206efb35671e95f3d021575b8513a6598793356777fa5a3beb2' and
            doc['native_certificate_schema_sha256']=='a32cf479c230963f7e0ec8d3c9d5f280ba2aebe33538b7cbf49e4699bdffa4cb')
    native=doc['native_cases']
    require([(r['case'],r['native_status']) for r in native]==
            [('formal-residual-identity','ACCEPTED'),('wrong-mixed-coefficient','REJECTED'),('drop-residual','REJECTED')] and
            native[0]['counterexample'] is None)
    digests=[]
    for row in native:
        require(row['repinned_tamper_refused'] is True and row['scope_flags_false'] is True)
        for k in ('assertion_sha256','certificate_sha256','producer_sha256','verification_sha256'):
            require(re.fullmatch(r'[0-9a-f]{64}',row[k]) is not None)
            digests.append(row[k])
    require(len(set(digests))==12)
    # Formal negative witnesses intentionally substitute unrestricted r,
    # not a root of r^2=2. Check both resulting exact differences.
    for row,mixed in zip(native[1:],(2,1),strict=True):
        w=row['counterexample']
        a,b,r=(rational(w['assignment'][n]) for n in ('a','b','r'))
        lhs=(2*a+b*r)**2+(b*r)**2-4*(a*a+b*b+mixed*a*b*r)
        rhs=2*b*b*(r*r-2) if mixed==2 else F(0)
        require(lhs==rational(w['left']) and rhs==rational(w['right']) and lhs!=rhs and r*r!=2)
    grid=meta['frozen_grid']
    require(grid['a_values']==grid['b_values']==[0,1,2] and
            grid['order']=='a-major then b' and grid['point_formula']=='(a+b*r/2,b*r/2)' and
            grid['unit_predicate']=='A=1 and B=0' and grid['independent_edge_dimension']==2 and
            grid['root_premises']==['r is real; r^2=2','r is irrational by even numerator/denominator contradiction','two embeddings r=+sqrt(2),r=-sqrt(2)'])
    points=list(product(range(3),repeat=2))
    rows=[];edges=[]
    for i,j in combinations(range(9),2):
        a,b=points[i][0]-points[j][0],points[i][1]-points[j][1]
        A,B=a*a+b*b,a*b
        # The exact norm predicate reduces to the Manhattan-neighbour grid
        # criterion since the separate root premise excludes rational r.
        unit=abs(a)+abs(b)==1
        require(unit==(A==1 and B==0))
        rows.append({'A':A,'B_minus':-B,'B_plus':B,'pair':[i,j],
                     'unit_minus':unit,'unit_plus':unit})
        if unit:edges.append([i,j])
    degrees=[sum(v in e for e in edges) for v in range(9)]
    dims=[2**d for d in degrees]
    f=doc['finite_exact'];expect=grid['positive_expected']
    require(len(rows)==36 and len(edges)==12 and
            f['points']==[list(p) for p in points] and f['pairs']==rows and
            f['unit_edges_plus']==f['unit_edges_minus']==edges and
            f['unit_edge_count']==f['edge_wire_cost_conditional']==12 and
            f['degree_sequence']==degrees==expect['degree_sequence'] and
            f['local_dimensions']==dims==expect['local_dimensions'] and
            f['degree_sum']==sum(degrees)==24 and f['maximum_local_dimension']==max(dims)==16 and
            expect['points']==9 and expect['unordered_pairs']==36 and expect['unit_edges_each_embedding']==12 and
            expect['edge_wire_cost']==12 and
            meta['finite_controls']=={'wrong_edge_count':13,'insufficient_maximum_local_dimension':8} and
            f['negative_edge_count_refuted'] is True and f['negative_dim_cap_refuted'] is True)
    cuts=[([0],4),([4],16),([0,2,4,6,8],4096)]
    require(expect['cut_ranks']==[{'vertices':v,'rank':r} for v,r in cuts] and
            len(f['exact_cut_ranks'])==len(cuts))
    for (vertices,rank),row in zip(cuts,f['exact_cut_ranks'],strict=True):
        crossing=sum((a in vertices)!=(b in vertices) for a,b in edges)
        require(row=={'vertices':vertices,'crossing_edges':crossing,'rank':rank,
                      'nonzero_entries':4096,'equal_or_disjoint_rows':True})
    # Coarse control uses the unreduced norm, not A+B*r after the root
    # relation has been dropped. Complete the square exactly.
    coarse=meta['coarse_control']
    require(coarse['da']==coarse['db']==1 and coarse['r_interval']==[-2,2] and
            coarse['omitted_premises']==['r^2=2','r irrational'] and
            coarse['expected_classification']=='INCONCLUSIVE' and
            coarse['original_squared_distance_formula']=='(1+r/2)^2+(r/2)^2 = 1+r+r^2/2')
    def norm(t):
        direct=(1+t/2)**2+(t/2)**2
        require(direct==F(1,2)+(t+1)**2/2)
        return direct
    require(norm(F(-1))==F(1,2) and norm(F(2))==5 and norm(F(-2))==1 and norm(F(0))==1)
    bounds={'lower':{'num':1,'den':2},'upper':{'num':5,'den':1}}
    require(f['coarse_squared_distance_interval']==coarse['expected_squared_distance_interval']==bounds and
            f['coarse_unit_classification']=='INCONCLUSIVE' and
            rational(f['coarse_minimizing_r'])==-1 and rational(f['coarse_maximizing_r'])==2 and
            rational(f['coarse_unit_witness_r'])==0)
    # Verify actual literal support for the three archived sparse cuts last.
    for v,r in cuts:
        require(sparse_rank(edges,v)==r)


class ATGCandidateTests(unittest.TestCase):
    @staticmethod
    def read_fixture(name):
        return (BASE/name).read_bytes()

    def setUp(self):
        prefix='atg-unit-distance-bridge-'
        self.raw=self.read_fixture(prefix+'claim.json')
        meta=self.read_fixture(prefix+'source-metadata.json')
        report=self.read_fixture(prefix+'report.json')
        self.assertEqual(sha256(self.raw).hexdigest(),CLAIM_PIN)
        self.assertEqual(sha256(meta).hexdigest(),META_PIN)
        self.assertEqual(sha256(report).hexdigest(),REPORT_PIN)
        self.assertEqual((len(meta),len(report)),(4275,6730))
        self.claim,self.meta,self.report=map(json.loads,(self.raw,meta,report))

    def test_generic_intake_separate_from_archived_replay(self):
        result=intake.queue([self.raw]);row=result['rows'][0]
        self.assertEqual(row['candidate']['id'],IDENTITY)
        self.assertEqual(row['review_status'],'UNREVIEWED')
        self.assertEqual(row['calculation'],{'state':'NOT_PERFORMED'})
        self.assertIs(result['canonical_promotion_authorized'],False)
        self.assertIs(result['registry_mutated'],False)

    def test_exact_finite_graph_and_native_scope(self):
        validate_report(self.meta,self.report,self.claim)

    def test_repinned_and_misclassified_semantics_refused(self):
        # Independent semantic negatives, not fresh native verifier runs.
        for key in FALSE_FLAGS:
            doc=deepcopy(self.report);doc[key]=True
            with self.assertRaises(ValueError):
                validate_report(self.meta,doc,self.claim)
        for mutate in (
            lambda d:d.update(source_binary_sha256='0'*64),
            lambda d:d['native_cases'][1].update(native_status='ACCEPTED'),
            lambda d:d['finite_exact'].update(unit_edge_count=13),
            lambda d:d['finite_exact']['pairs'][0].update(B_plus=1),
            lambda d:d['finite_exact']['exact_cut_ranks'][2].update(rank=2048),
            lambda d:d['finite_exact'].update(coarse_unit_classification='REJECTED'),
            lambda d:d['finite_exact'].update(coarse_squared_distance_interval={'lower':{'num':0,'den':1},'upper':{'num':4,'den':1}}),
        ):
            doc=deepcopy(self.report);mutate(doc)
            with self.assertRaises(ValueError):
                validate_report(self.meta,doc,self.claim)
        meta=deepcopy(self.meta);meta['sources'][0]['source_binary_sha256']='a'*64
        with self.assertRaises(ValueError):
            validate_report(meta,self.report,self.claim)
        claim=deepcopy(self.claim);claim['evidence'][-1]['artifact_sha256']='a'*64
        with self.assertRaises(ValueError):
            validate_report(self.meta,self.report,claim)


if __name__=='__main__':unittest.main()
