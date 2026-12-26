#!/usr/bin/env python3
"""Noncanonical exact CODATA displayed-rounding association and AXIOM independent replay."""
import argparse
from decimal import Decimal
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
from inspect_evidence import ROOT, checked, read_json, require
import candidate_intake as intake
import codata_metrology as library
import claim_research_packet as p

BASE='experiments/codata-rounding-axiom/'
MANIFEST='e026d74b5ab0ed4ecba840d5009522cb1d154ca1d24764120f3b648d2862f861'
AXIOM_COMMIT='c2360a9c933535a3c745eeb24c9c12854be10e26';AXIOM_TREE='3a6d2521301a485d9591842fb99b710b3c6344b4'


def canonical(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def num(s):return Fraction(Decimal(s))
def bounds(row,display=None):
    value=num(row['value'] if display is None else display);half=num(row['last_printed_unit'])/2
    return value-half,value+half


def archive():
    f=read_json(checked(ROOT,BASE+'frozen-association.json',MANIFEST));require(f['axiom_commit']==AXIOM_COMMIT and f['axiom_tree']==AXIOM_TREE,'unexpected stable backend pins')
    raws={name:checked(ROOT,BASE+name,meta['sha256']) for name,meta in f['artifacts'].items()}
    return f,raws


def inspect():
    f,raw=archive();source_raw=checked(ROOT,library.BASE+'source-values.json',f['normalized_source_sha256']);source=read_json(source_raw)
    checked(ROOT,library.BASE+'frozen-expectations.json',f['library_oracle_sha256'])
    lraw=checked(ROOT,library.BASE+'result.json',f['library_result_sha256']);lreport=library.calculate();require(intake.encode(lreport)==lraw,'original Library arithmetic report differs')
    candidate=checked(ROOT,library.BASE+'candidate.json',f['candidate_sha256']);queue=checked(ROOT,library.BASE+'candidate-queue.json',f['candidate_queue_sha256']);reconstructed=intake.queue([candidate]);require(intake.encode(reconstructed)==queue,'original candidate queue differs');r=reconstructed['rows'][0];c=r['candidate'];e=c['evidence'][0]
    require(c['id']==f['candidate_id'] and c['evidence_ids']==[f['source_evidence_id']] and e['id']==f['source_evidence_id'] and e['artifact_sha256']==source['source_sha256']==f['declared_raw_table_sha256'] and e['license_declared'] is None,'candidate raw-table declaration/source scope differs')
    require(r['review_status']=='UNREVIEWED' and r['calculation']['state']=='NOT_PERFORMED' and len(r['obligations'])==5 and not r['canonical_promotion_authorized'],'generic candidate status differs')
    require(read_json(checked(ROOT,'registry/verification-records.json',p.CANONICAL_PIN))['verification_records']==[],'canonical registry differs')
    e_row,p_row,ratio=source['rows'];el,eh=bounds(e_row);pl,ph=bounds(p_row);require(el>0 and pl>0,'nonpositive denominator scope');lo,hi=pl/eh,ph/el;center=num(p_row['value'])/num(e_row['value'])
    rows=[]
    for case in f['cases']:
        name=case['case'];claim=read_json(raw[name+'-claim.json']);report=read_json(raw[name+'-report.json']);claim_sha=intake.digest(raw[name+'-claim.json']);report_sha=intake.digest(raw[name+'-report.json'])
        require(claim['claim_id']==report['claim_id']==name and claim['source_values_sha256']==report['source_values_sha256']==f['normalized_source_sha256'] and report['source_table_sha256_declared']==f['declared_raw_table_sha256'] and report['claim_sha256']==claim_sha and report['published_rows']==source['rows'],'literal source/claim/report binding differs')
        require(claim['mode']==report['mode']==case['mode'] and claim['expected_relation']==report['expected_relation']==case['expected_relation'],'claim mode or expected relation differs')
        require(claim['format']=='AXIOM-DISPLAYED-ROUNDING-QUOTIENT/0.1' and report['format']=='AXIOM-DISPLAYED-ROUNDING-QUOTIENT-RESULT/0.1' and report['rounding_model']=='closed_half_last_displayed_decimal_quantum' and (claim['synthetic_ratio'] is None if claim['mode']=='PUBLISHED_DISPLAY' else claim['synthetic_ratio']=='1836.152674426'),'claim/report format or synthetic scope differs')
        display=ratio['value'] if claim['mode']=='PUBLISHED_DISPLAY' else claim['synthetic_ratio'];rl,rh=bounds(ratio,display);lower=max(lo,rl);upper=min(hi,rh);overlap=lower<=upper;relation='OVERLAP' if overlap else 'DISJOINT';status='ACCEPTED' if relation==claim['expected_relation'] else 'REJECTED'
        actual={'quotient_interval':[str(lo),str(hi)],'reported_interval':[str(rl),str(rh)],'relation':relation,'status':status,'overlap_witness':str(lower) if overlap else None,'disjoint_gap':None if overlap else str(lower-upper),'central_ratio':str(center)}
        require(all(actual[k]==case[k]==report[k] for k in actual) and report['central_minus_reported']==str(center-num(display)) and report['ratio_display_used']==display,'independent exact rational rounding oracle differs')
        require(all(report[k] is False for k in ('covariance_used','measurement_replication','measurement_uncertainty_propagated','scientific_truth_established','source_identity_authenticated','source_table_rechecked','canonical_promotion_authorized')),'unexpected authority or uncertainty scope')
        require(lreport['exact_arithmetic']['mass_ratio_interval']==actual['quotient_interval'] and (lreport['exact_arithmetic']['reported_ratio_interval'] if claim['mode']=='PUBLISHED_DISPLAY' else lreport['exact_arithmetic']['negative_control_interval'])==actual['reported_interval'],'original Library interval differs')
        rows.append({'claim_id':name,'mode':claim['mode'],'expected_relation':claim['expected_relation'],'actual_relation':relation,'claim_status':status,'claim_sha256':claim_sha,'report_sha256':report_sha,'independent_rounding_oracle':actual,'declared_ratio_display':display,'synthetic_control':claim['mode']!='PUBLISHED_DISPLAY','claim_path':BASE+name+'-claim.json','report_path':BASE+name+'-report.json'})
    return {'format':'LIBRARY-CODATA-AXIOM-ROUNDING-ASSOCIATION/0.1','frozen_manifest_sha256':MANIFEST,'axiom_commit':AXIOM_COMMIT,'axiom_tree':AXIOM_TREE,'library_source_commit':f['library_source_commit'],'normalized_source_sha256':f['normalized_source_sha256'],'declared_raw_table_sha256':f['declared_raw_table_sha256'],'raw_table_available_or_rechecked':False,'library_result_sha256':f['library_result_sha256'],'candidate_id':c['id'],'candidate_review_status':r['review_status'],'candidate_intake_calculation':r['calculation']['state'],'candidate_open_obligations':r['obligations'],'rows':rows,'actual_axiom_replay_performed_by_export':False,'covariance_used':False,'measurement_uncertainty_propagated':False,'measurement_replication':False,'scientific_truth_established':False,'canonical_promotion_authorized':False,'canonical_records':0,'limitations':['Exact three retained factual numeric rows, not full official table rechecked or source authentication; NIST/CODATA credit.','Closed display rounding intervals only; stated standard uncertainty is separate and correlated CODATA adjustment is not evaluated.','Synthetic shifted ratio controls are not publisher values, not measurements, not scientific invalidation of CODATA.']}


def clean(path):
    path=path.resolve()
    def git(*args):return subprocess.check_output(['git','-C',str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git('rev-parse','HEAD')==AXIOM_COMMIT and git('rev-parse','HEAD^{tree}')==AXIOM_TREE and not git('status','--porcelain'),'expected clean exact AXIOM #73 backend')
    return path


def verify(path):
    association=inspect();f,raw=archive();path=clean(path);source=checked(ROOT,library.BASE+'source-values.json',f['normalized_source_sha256']);require(source==checked(path,'examples/rounding-quotient/codata-source-values.json',f['normalized_source_sha256']),'AXIOM normalized source bytes differ');checked(path,'examples/rounding-quotient/frozen-oracle.json',f['axiom_oracle_sha256'])
    for name,v in f['artifacts'].items():require(raw[name]==checked(path,v['axiom_path'],v['sha256']),'AXIOM original claim/report differs')
    sys.path.insert(0,str(path/'src'));from axiom import rounding_quotient
    require(Path(rounding_quotient.__file__).resolve().is_relative_to(path/'src'),'unexpected backend source')
    def replay(claim_raw,source_raw):return rounding_quotient.verify(claim_raw,source_raw,claim_sha256=intake.digest(claim_raw),source_values_sha256=intake.digest(source_raw))
    actual=[]
    for case in f['cases']:
        name=case['case'];r=replay(raw[name+'-claim.json'],source);report=canonical(r);require(report==raw[name+'-report.json'],'actual AXIOM report bytes differ');actual.append({'claim_id':name,'status':r['status'],'relation':r['relation'],'report_sha256':intake.digest(report),'actual_replay_matches_archived':True})
    negatives=[]
    def reject(label,claim,values):
        try:replay(claim,values)
        except ValueError:negatives.append(label)
        else:raise ValueError('actual AXIOM accepted invalid input: '+label)
    claim=read_json(raw['published-overlap-claim.json'])
    altered=read_json(source);altered['rows'][0]['unit']='g';values=canonical(altered);bound={**claim,'source_values_sha256':intake.digest(values)};reject('repinned incompatible mass unit',canonical(bound),values)
    altered=read_json(source);altered['rows'][0]['last_printed_unit']='1e-40';values=canonical(altered);bound={**claim,'source_values_sha256':intake.digest(values)};reject('repinned lexical quantum mismatch',canonical(bound),values)
    altered=read_json(source);altered['rows'][0]['value']='9.1093837130e-31';values=canonical(altered);reject('repinned alternate normalized source with original claim binding',raw['published-overlap-claim.json'],values)
    reject('synthetic control passed as publisher display',canonical({**claim,'synthetic_ratio':'1836.152674426'}),source)
    clean(path)
    return {**association,'actual_axiom_replay_performed':True,'actual_rechecks':actual,'actual_invalid_controls_rejected':negatives}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='action',required=True);sub.add_parser('export');v=sub.add_parser('verify');v.add_argument('--axiom-source',type=Path,required=True);args=parser.parse_args()
    try:sys.stdout.buffer.write(intake.encode(inspect() if args.action=='export' else verify(args.axiom_source)))
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError) as exc:parser.exit(2,'CODATA rounding association rejected: '+str(exc)+'\n')
if __name__=='__main__':main()
