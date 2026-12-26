#!/usr/bin/env python3
"""Exact noncanonical association for four archived AXIOM affine decisive bundles."""
import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from inspect_evidence import ROOT, checked, read_json, require
import candidate_intake as intake
import claim_research_packet as p

BASE='experiments/formal-affine-bundle/'
MANIFEST='2240c42b875d4aea887a95605b6e159cec51a442072f6532b6e69fd9b365dc5d'
AXIOM_COMMIT='74bee4ef592f15a0f480b071bbdd8b8ba3519d34'
AXIOM_TREE='e7cfd130a239ba1206e67d232cbd82a5284b0ad3'
SCHEMA_ARGS={'linear-system-0.1.schema.json':'--schema-sha256','linear-system-evidence-0.1.schema.json':'--system-evidence-schema-sha256','affine-solution-basis-0.1.schema.json':'--basis-schema-sha256','affine-solution-basis-evidence-0.1.schema.json':'--basis-evidence-schema-sha256','matrix-rank-0.1.schema.json':'--rank-schema-sha256','matrix-rank-evidence-0.1.schema.json':'--rank-evidence-schema-sha256'}


def canonical(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode()

def fraction(v):return Fraction(v['num'],v['den'])
def vector(v):return [fraction(x) for x in v]
def matrix(v):return [vector(x) for x in v]
def product(a,x):return [sum(u*v for u,v in zip(row,x,strict=True)) for row in a]
def strings(xs):return [str(x) for x in xs]


def inspect():
    frozen=read_json(checked(ROOT,BASE+'frozen-association.json',MANIFEST));require(frozen['axiom_commit']==AXIOM_COMMIT and frozen['axiom_tree']==AXIOM_TREE and set(frozen['schemas'])==set(SCHEMA_ARGS),'unexpected backend profile')
    artifacts={k:checked(ROOT,BASE+k,v['sha256']) for k,v in frozen['artifacts'].items()}
    canonical=read_json(checked(ROOT,'registry/verification-records.json',p.CANONICAL_PIN))['verification_records'];require(canonical==[],'unexpected canonical record')
    rows=[];basis_cases={}
    for c in frozen['cases']:
        src,bundle,rep=[read_json(artifacts[c[k]]) for k in ('source','bundle','verification')];source_sha=intake.digest(artifacts[c['source']]);bundle_sha=intake.digest(artifacts[c['bundle']]);report_sha=intake.digest(artifacts[c['verification']])
        require(src['claim']==c['source_claim'] and src['field']=='Q' and rep['source_claim_id']==src['claim_id'] and rep['source_claim']==src['claim'] and rep['source_sha256']==source_sha==bundle['source_sha256'] and rep['bundle_sha256']==bundle_sha,'source claim/digest binding differs')
        require(bundle['source_claim_id']==src['claim_id'] and bundle['source_claim']==src['claim'] and bundle['status']==rep['bundle_kind']==c['family_status'] and bundle['source_claim_status']==rep['source_claim_status']==c['source_status'] and rep['status']=='VERIFIED_DECISIVE_BUNDLE','decisive versus original claim status differs')
        require(rep['original_source_binding_verified'] is True and rep['native_report_byte_match'] is True and all(rep[x] is False for x in ('producer_authenticated','producer_execution_replayed','scientific_truth_established','canonical_promotion_authorized','solver_completeness_claimed')),'unexpected authority or replay scope')
        a,b=matrix(src['matrix']),vector(src['rhs'])
        if c['family_status']=='BASIS_VERIFIED':
            ba=bundle['basis_assertion'];x=vector(ba['particular']);n=matrix(ba['nullspace_basis']);cols=list(zip(*n,strict=True))
            require(ba['matrix']==src['matrix'] and ba['rhs']==src['rhs'] and ba['claim_id']=='generated-affine-basis-'+source_sha,'basis not bound to literal original source')
            require(strings(x)==c['particular'] and [strings(r) for r in n]==c['basis'],'independent frozen affine coordinates differ')
            require(len(a)==3 and len(a[0])==4 and all(a[2][j]==a[0][j]+a[1][j] for j in range(4)) and a[0][0]*a[1][1]-a[0][1]*a[1][0]==2,'independent rank-two oracle differs')
            require(product(a,x)==b and all(product(a,col)==[0,0,0] for col in cols) and n[2][0]*n[3][1]-n[2][1]*n[3][0]!=0,'independent affine-family oracle differs')
            require(len(cols)==4-2==c['nullity'] and c['rank']==2 and rep['basis_columns']==2 and rep['full_solution_family_established'] is True and rep['established_system_fact']=='MULTIPLE_SOLUTIONS' and bundle['inconsistency_evidence'] is None,'unexpected complete-family status')
            require(rep['basis_assertion_sha256']==bundle['basis_assertion_sha256'] and rep['basis_evidence_sha256']==bundle['basis_evidence_sha256'] and rep['native_verification_report_sha256']==bundle['basis_verification_report_sha256'],'embedded proof pins differ')
            basis_cases[c['case']]=(a,b,x,n,source_sha)
            math={'rank':2,'nullity':2,'particular':strings(x),'basis':[strings(r) for r in n]}
        else:
            y=vector(bundle['inconsistency_evidence']['dual']);yb=sum(x*z for x,z in zip(y,b,strict=True));ya=product(list(zip(*a,strict=True)),y)
            require(strings(y)==c['dual'] and str(yb)==c['yb'] and ya==[0,0] and yb!=0,'independent contradiction oracle differs')
            require(bundle['basis_assertion'] is None and bundle['basis_evidence'] is None and bundle['basis_verification_report'] is None and rep['basis_columns'] is None and rep['full_solution_family_established'] is False and rep['established_system_fact']=='INCONSISTENT','unexpected dual family assertion')
            require(rep['inconsistency_evidence_sha256']==bundle['inconsistency_evidence_sha256'] and rep['native_verification_report_sha256']==bundle['inconsistency_verification_report_sha256'],'embedded dual proof pins differ')
            math={'dual':strings(y),'dual_times_a':strings(ya),'dual_times_b':str(yb)}
        rows.append({'case':c['case'],'original_claim_id':src['claim_id'],'original_claim':src['claim'],'original_claim_status':rep['source_claim_status'],'verified_bundle_kind':rep['bundle_kind'],'established_fact':rep['established_system_fact'],'complete_family_established':rep['full_solution_family_established'],'independent_rational_oracle':math,'source_sha256':source_sha,'bundle_sha256':bundle_sha,'verification_sha256':report_sha,'artifacts':{k:BASE+c[k] for k in ('source','bundle','verification')}})
    u,q,alt=[basis_cases[n] for n in ('unique','consistent','alternate')];require(u[:4]==q[:4] and u[4]!=q[4] and q[:2]==alt[:2] and q[4]==alt[4],'literal claim and alternate-source distinction differs')
    n=q[3];require(alt[2]==[x+r[0] for x,r in zip(q[2],n,strict=True)] and alt[3]==[[r[0]+r[1],2*r[0]-r[1]] for r in n] and alt[3]!=n,'alternate change of basis differs')
    return {'format':'LIBRARY-FORMAL-AFFINE-BUNDLE-ASSOCIATION/0.1','frozen_manifest_sha256':MANIFEST,'axiom_commit':AXIOM_COMMIT,'axiom_tree':AXIOM_TREE,'schema_pins':frozen['schemas'],'rows':rows,'alternate_scope':'Same literal CONSISTENT source, different coordinates. The false UNIQUE source has distinct literal claim and digest.','actual_backend_recheck_performed_by_export':False,'canonical_records':0,'canonical_promotion_authorized':False,'scientific_truth_established':False,'producer_authenticated':False,'producer_execution_replayed':False,'solver_completeness_claimed':False}


def backend(path):
    path=path.resolve()
    def git(*args):return subprocess.check_output(['git','-C',str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git('rev-parse','HEAD')==AXIOM_COMMIT and git('rev-parse','HEAD^{tree}')==AXIOM_TREE and not git('status','--porcelain'),'expected clean exact AXIOM #69 checkout')
    frozen=read_json(checked(ROOT,BASE+'frozen-association.json',MANIFEST))
    for name,pin in frozen['schemas'].items():checked(path,'src/axiom/schemas/'+name,pin)
    for name,info in frozen['artifacts'].items():require(checked(ROOT,BASE+name,info['sha256'])==checked(path,info['axiom_path'],info['sha256']),'AXIOM archive bytes differ')
    return path,frozen


def invoke(path,frozen,source,bundle,source_status,family_status,report=None,expected_failure=False,expected_error=None):
    source=Path(source);bundle=Path(bundle)
    args=[sys.executable,'-B','-m','axiom.affine_bundle',str(source),str(bundle),'--input-sha256',intake.digest(source.read_bytes()),'--bundle-sha256',intake.digest(bundle.read_bytes())]
    for name,arg in SCHEMA_ARGS.items():args += [arg,frozen['schemas'][name]]
    args+=['--expect-family-status',family_status,'--expect-source-status',source_status]
    if report is not None:args+=['--compare-report',str(report),'--report-sha256',intake.digest(Path(report).read_bytes())]
    env={**os.environ,'PYTHONPATH':str(path/'src'),'PYTHONDONTWRITEBYTECODE':'1'}
    ret=subprocess.run(args,cwd=path,env=env,capture_output=True,timeout=45)
    if expected_failure:
        require(ret.returncode==2 and not ret.stdout,'negative control not rejected by actual verifier')
        if expected_error is not None:require(expected_error.encode() in ret.stderr,'negative rejected for unexpected reason: '+ret.stderr.decode(errors='replace'))
        return None
    require(ret.returncode==0 and report is not None and ret.stdout==Path(report).read_bytes(),'actual independent verifier did not match archived report')
    return intake.digest(ret.stdout)


def verify(path):
    association=inspect();path,frozen=backend(path);actual=[]
    for c in frozen['cases']:
        digest=invoke(path,frozen,ROOT/BASE/c['source'],ROOT/BASE/c['bundle'],c['source_status'],c['family_status'],ROOT/BASE/c['verification'])
        actual.append({'case':c['case'],'verification_sha256':digest,'actual_independent_recheck':'MATCHES_ARCHIVED_REPORT'})
    negatives=[]
    for c in frozen['negative_controls']:
        invoke(path,frozen,ROOT/BASE/c['source'],ROOT/BASE/c['bundle'],'ACCEPTED','BASIS_VERIFIED',expected_failure=True);negatives.append(c['bundle']+' against '+c['source'])
    # Repin a changed source status or altered basis after all original artifacts are known.
    with tempfile.TemporaryDirectory() as tmp:
        q=Path(tmp)/'altered.json';b=read_json((ROOT/BASE/'consistent-bundle.json').read_bytes());b['source_claim_status']='REJECTED';b['source_claim_established']=False;q.write_bytes(canonical(b));invoke(path,frozen,ROOT/BASE/'consistent-source.json',q,'ACCEPTED','BASIS_VERIFIED',expected_failure=True,expected_error='bundle original source claim disposition differs');negatives.append('repinned false source status')
        b=read_json((ROOT/BASE/'consistent-bundle.json').read_bytes());b['basis_assertion']['nullspace_basis'][0][0]['num']=3
        b['basis_assertion_sha256']=intake.digest(canonical(b['basis_assertion']));b['basis_evidence']['assertion_sha256']=b['basis_assertion_sha256'];b['basis_evidence_sha256']=intake.digest(canonical(b['basis_evidence']));b['basis_verification_report']['assertion_sha256']=b['basis_assertion_sha256'];b['basis_verification_report']['evidence_sha256']=b['basis_evidence_sha256'];b['basis_verification_report_sha256']=intake.digest(canonical(b['basis_verification_report']))
        q.write_bytes(canonical(b));invoke(path,frozen,ROOT/BASE/'consistent-source.json',q,'ACCEPTED','BASIS_VERIFIED',expected_failure=True,expected_error='matrix evidence assertion binding mismatch');negatives.append('repinned altered basis')
    backend(path)
    return {**association,'actual_backend_recheck_performed':True,'actual_rechecks':actual,'actual_negative_controls_rejected':negatives}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='action',required=True);sub.add_parser('export');v=sub.add_parser('verify');v.add_argument('--axiom-source',type=Path,required=True);args=parser.parse_args()
    try:sys.stdout.buffer.write(intake.encode(inspect() if args.action=='export' else verify(args.axiom_source)))
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError) as exc:parser.exit(2,'Formal affine association rejected: '+str(exc)+'\n')
if __name__=='__main__':main()
