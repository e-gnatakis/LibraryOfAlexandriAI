#!/usr/bin/env python3
"""Exact noncanonical flipper sample mapping association and actual AXIOM replay."""
import argparse
import csv
from fractions import Fraction
import io
from pathlib import Path
import subprocess
import sys
from inspect_evidence import ROOT, checked, read_json, require
import candidate_intake as intake
import analyze_palmer_flipper as library
import claim_research_packet as p

BASE='experiments/palmer-flipper-axiom/'
MANIFEST='f8df969f6470ed170f03e11a57c4eb86c20672821c0823bff017ce4925a47967'
AXIOM_COMMIT='84558e13e955c5fe3a8736502d36ba76563db21d';AXIOM_TREE='4344dd016854bce1dda17dd2da52d4516f167f3d'
SCHEMA='src/axiom/schemas/finite-rational-assertion-0.1.schema.json'
SOURCE='data/palmer-penguins/penguins_raw.csv'


def fraction(v):return Fraction(v['num'],v['den'])
def wire(v):
    v=Fraction(v);return {'num':v.numerator,'den':v.denominator}
def canonical(d):
    import json
    return (json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def archive():
    f=read_json(checked(ROOT,BASE+'frozen-association.json',MANIFEST));require(f['axiom_commit']==AXIOM_COMMIT and f['axiom_tree']==AXIOM_TREE,'unexpected stable backend pins');raw={name:checked(ROOT,BASE+name,meta['sha256']) for name,meta in f['artifacts'].items()};return f,raw


def independent_sample(raw):
    source=list(csv.DictReader(io.StringIO(raw.decode('utf-8'),newline=''),strict=True));groups=[]
    for species in sorted({r['Species'] for r in source}):
        rows=[r for r in source if r['Species']==species];v=[int(r['Flipper Length (mm)']) for r in rows if r['Flipper Length (mm)']!='NA'];missing=[[r['studyName'],r['Sample Number'],r['Individual ID']] for r in rows if r['Flipper Length (mm)']=='NA']
        require(bool(v),'empty flipper stratum');groups.append({'species':species,'source_rows':len(rows),'included_rows':len(v),'missing_flipper_rows':len(missing),'sum_mm':sum(v),'mean_mm':str(Fraction(sum(v),len(v))),'min_mm':min(v),'max_mm':max(v),'included_missing_sex_rows':sum(r['Sex']=='NA' and r['Flipper Length (mm)']!='NA' for r in rows),'missing_keys':missing})
    return {'source_rows':len(source),'included_rows':sum(g['included_rows'] for g in groups),'missing_flipper_rows':sum(g['missing_flipper_rows'] for g in groups),'species':groups}


def expected_assertion(claim,groups):
    first=groups[claim['minuend_species']];second=groups[claim['subtrahend_species']] if claim['metric']=='contrast' else None
    def variable(name,g):return {'name':name,'min':wire(g['sum_mm']),'max':wire(g['sum_mm']),'step':wire(1)}
    variables=[variable('minuend_sum',first)];terms={'minuend_sum':wire(Fraction(1,first['included_rows']))};actual=Fraction(first['sum_mm'],first['included_rows'])
    if second is not None: variables.append(variable('subtrahend_sum',second));terms['subtrahend_sum']=wire(Fraction(-1,second['included_rows']));actual-=Fraction(second['sum_mm'],second['included_rows'])
    return {'format':'AXIOM-FINITE-RATIONAL-ASSERTION/0.1','claim_id':claim['claim_id'],'variables':variables,'assumptions':[],'conclusion':{'op':'eq','terms':terms,'rhs':claim['expected_mm']}},actual


def inspect():
    f,raw=archive();source=checked(ROOT,SOURCE,f['source_sha256']);sample=independent_sample(source);require(sample==f['sample'],'independent raw flipper sample differs')
    checked(ROOT,library.BASE+'frozen-expectations.json',f['library_oracle_sha256']);lraw=checked(ROOT,library.BASE+'result.json',f['library_report_sha256']);lreport=library.calculate();require(intake.encode(lreport)==lraw and all(lreport[k]==v for k,v in sample.items()),'original Library sample report differs')
    original=checked(ROOT,library.BASE+'candidate.json',f['candidate_sha256']);queue=checked(ROOT,library.BASE+'candidate-queue.json',f['candidate_queue_sha256']);q=intake.queue([original]);require(intake.encode(q)==queue,'original candidate queue differs');r=q['rows'][0];c=r['candidate'];e=c['evidence'][0]
    require(c['id']==f['candidate_id'] and c['evidence_ids']==[f['evidence_id']] and e['id']==f['evidence_id'] and e['artifact_sha256']==f['source_sha256'] and r['review_status']=='UNREVIEWED' and r['calculation']['state']=='NOT_PERFORMED' and len(r['obligations'])==4 and not r['canonical_promotion_authorized'],'original candidate/source/review binding differs')
    require(read_json(checked(ROOT,'registry/verification-records.json',p.CANONICAL_PIN))['verification_records']==[],'canonical registry differs')
    groups={g['species']:g for g in sample['species']};rows=[]
    for case in f['cases']:
        name=case['case'];cl,assertion,report=[read_json(raw[name+'-'+role+'.json']) for role in ('claim','assertion','report')];pins={role+'_sha256':intake.digest(raw[name+'-'+role+'.json']) for role in ('claim','assertion','report')}
        require(cl['claim_id']==assertion['claim_id']==report['claim_id']==name and cl['format']=='AXIOM-PALMER-FLIPPER-SAMPLE-CLAIM/0.1' and report['format']=='AXIOM-PALMER-FLIPPER-SAMPLE-RESULT/0.1','case format/id differs')
        require(cl['source_sha256']==report['source_sha256']==f['source_sha256'] and report['source_commit']=='8957207b78d6ccd1b4654a9dd9c9041b657478ab' and report['claim_sha256']==pins['claim_sha256'] and report['assertion_sha256']==pins['assertion_sha256'] and report['assertion_schema_sha256']==f['assertion_schema_sha256'] and report['assertion_byte_match'] is True,'exact source/claim/assertion/schema binding differs')
        require(all(cl[k]==report[k]==case[k] for k in ('metric','unit','minuend_species','subtrahend_species')) and cl['unit']=='mm','flipper metric/units/groups differ')
        derived,actual=expected_assertion(cl,groups);expected=fraction(cl['expected_mm']);require(assertion==derived and wire(expected)==cl['expected_mm'] and str(actual)==case['actual_mm'] and str(expected)==case['expected_mm'] and fraction(report['actual_mm'])==actual and report['expected_mm']==cl['expected_mm'],'independently compiled singleton assertion or arithmetic differs')
        status='ACCEPTED' if actual==expected else 'REJECTED';require(status==case['status']==report['status'] and report['sample']==sample,'sample or actual native outcome differs')
        rr=report['rational_result'];require(rr['status']==status and rr['canonical_promotion_authorized'] is False and rr['producer_authenticated'] is False and rr['assertion_sha256']==pins['assertion_sha256'] and rr['schema_sha256']==f['assertion_schema_sha256'] and rr['counts']['domain']==rr['counts']['applicable']==1,'native rational result differs')
        if case['synthetic_control']:require(expected-actual==Fraction(1,1000) and rr['counts']['violating']==1 and fraction(rr['counterexample']['conclusion_lhs'])==actual,'false contrast witness differs')
        else:require(expected==actual and rr['counts']['satisfying']==1 and rr['counterexample'] is None,'positive contrast proof differs')
        require(all(report[k] is False for k in ('population_inference_performed','statistical_significance_established','causal_inference_performed','raw_measurement_replication','scientific_truth_established','canonical_promotion_authorized','producer_authenticated')),'unexpected authority flags')
        rows.append({**case,**pins,'compiled_singleton_assertion_matches':True,'native_exact_rational_result':rr,'claim_path':BASE+name+'-claim.json','assertion_path':BASE+name+'-assertion.json','report_path':BASE+name+'-report.json'})
    return {'format':'LIBRARY-PALMER-FLIPPER-AXIOM-ASSOCIATION/0.1','frozen_manifest_sha256':MANIFEST,'axiom_commit':AXIOM_COMMIT,'axiom_tree':AXIOM_TREE,'library_source_commit':f['library_source_commit'],'source_sha256':f['source_sha256'],'library_report_sha256':f['library_report_sha256'],'assertion_schema_sha256':f['assertion_schema_sha256'],'candidate_id':c['id'],'candidate_review_status':r['review_status'],'candidate_intake_calculation':r['calculation']['state'],'candidate_open_obligations':r['obligations'],'sample':sample,'rows':rows,'actual_axiom_replay_performed_by_export':False,'population_inference':False,'causal_inference':False,'field_measurement_replication':False,'scientific_truth_established':False,'canonical_promotion_authorized':False,'canonical_records':0,'limitations':['Recorded sample flipper-length means across species, not the body-mass-by-sex complete-case method.','Independent raw source projection and bounded arithmetic only; no population, statistical, causal or independent measurement conclusion.','Synthetic shifted contrast is not a recorded source value. Candidate review remains separate.']}


def clean(path):
    path=path.resolve()
    def git(*args):return subprocess.check_output(['git','-C',str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git('rev-parse','HEAD')==AXIOM_COMMIT and git('rev-parse','HEAD^{tree}')==AXIOM_TREE and not git('status','--porcelain'),'expected clean exact AXIOM #74 backend');return path


def verify(path):
    association=inspect();f,raw=archive();path=clean(path);source=checked(ROOT,SOURCE,f['source_sha256']);require(source==checked(path,'examples/local-source-api/penguins_raw.csv',f['source_sha256']),'AXIOM raw source differs');schema=checked(path,SCHEMA,f['assertion_schema_sha256']);checked(path,'examples/palmer-flipper/frozen-oracle.json',f['axiom_oracle_sha256'])
    for name,v in f['artifacts'].items():require(raw[name]==checked(path,v['axiom_path'],v['sha256']),'stable AXIOM artifact bytes differ')
    sys.path.insert(0,str(path/'src'));from axiom import palmer_flipper
    require(Path(palmer_flipper.__file__).resolve().is_relative_to(path/'src'),'unexpected backend source')
    def replay(claim_raw,assertion,expect,source_bytes=source,schema_bytes=schema):return palmer_flipper.verify_bytes(claim_raw,source_bytes,assertion,schema_bytes,claim_sha256=intake.digest(claim_raw),source_sha256=intake.digest(source_bytes),assertion_sha256=intake.digest(assertion),assertion_schema_sha256=intake.digest(schema_bytes),expect_status=expect)
    actual=[]
    for case in f['cases']:
        name=case['case'];r=replay(raw[name+'-claim.json'],raw[name+'-assertion.json'],case['status']);out=canonical(r);require(out==raw[name+'-report.json'],'actual AXIOM mapped report differs');actual.append({'claim_id':name,'status':r['status'],'actual_mm':str(fraction(r['actual_mm'])),'report_sha256':intake.digest(out),'actual_replay_matches_archived':True})
    negatives=[]
    def reject(label,*args,**kw):
        try:replay(*args,**kw)
        except ValueError:negatives.append(label)
        else:raise ValueError('actual AXIOM accepted invalid input: '+label)
    claim=raw['adelie-mean-claim.json'];assertion=raw['adelie-mean-assertion.json'];d=read_json(claim);d['unit']='cm';reject('repinned incompatible flipper units',canonical(d),assertion,'ACCEPTED')
    reject('repinned unrelated species assertion',claim,raw['gentoo-mean-assertion.json'],'ACCEPTED')
    altered=source.replace(b',181,3750,',b',182,3750,',1);require(altered!=source,'negative source not changed');reject('repinned mutated original raw source',claim,assertion,'ACCEPTED',source_bytes=altered)
    altered=read_json(schema);altered['title']='Changed schema';reject('repinned rational schema mismatch',claim,assertion,'ACCEPTED',schema_bytes=canonical(altered))
    d=read_json(claim);d['expected_mm']={'num':57366,'den':302};reject('repinned unreduced rational claim',canonical(d),assertion,'ACCEPTED')
    clean(path)
    return {**association,'actual_axiom_replay_performed':True,'actual_rechecks':actual,'actual_invalid_controls_rejected':negatives}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='action',required=True);sub.add_parser('export');v=sub.add_parser('verify');v.add_argument('--axiom-source',type=Path,required=True);args=parser.parse_args()
    try:sys.stdout.buffer.write(intake.encode(inspect() if args.action=='export' else verify(args.axiom_source)))
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError,csv.Error) as exc:parser.exit(2,'Flipper association rejected: '+str(exc)+'\n')
if __name__=='__main__':main()
