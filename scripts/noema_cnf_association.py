#!/usr/bin/env python3
"""Pin original public NOEMA CNF report carriers and actually replay AXIOM receiver."""
import argparse
import itertools
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch
from inspect_evidence import ROOT, checked, read_json, require
import candidate_intake as intake
import claim_research_packet as p

BASE='experiments/noema-cnf-bridge/'
MANIFEST='cdbe0e630e469eb1f3fd63e867eb35bb5105507701a8243f005fb44773c72f40'
NOEMA_COMMIT='413270487310634c2c24d9b63a0551e69674e589';NOEMA_TREE='489bce59d3b784d5d69203d29830c024a310d223'
AXIOM_COMMIT='fcf13f69b413bb4c86bcdd75d8444732afc055a0';AXIOM_TREE='9f016a2bf03fb8ff74ff97e60c5ea501c71f2b0b'
ROLES=('assertion','evidence','report')


def canonical(d):return (json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def archive():
    frozen=read_json(checked(ROOT,BASE+'frozen-association.json',MANIFEST));require(frozen['noema_commit']==NOEMA_COMMIT and frozen['noema_tree']==NOEMA_TREE and frozen['axiom_commit']==AXIOM_COMMIT and frozen['axiom_tree']==AXIOM_TREE,'unexpected stable backend pins')
    raws={name:checked(ROOT,BASE+name,meta['sha256']) for name,meta in frozen['artifacts'].items()}
    return frozen,raws


def satisfying(axiom):
    variables=axiom['variables'];require(variables==['x','y'],'unexpected Boolean scope')
    return [dict(zip(variables,values,strict=True)) for values in itertools.product((False,True),repeat=2) if all(any(values[abs(lit)-1] == (lit>0) for lit in clause['literals']) for clause in axiom['clauses'])]


def inspect():
    frozen,raw=archive();require(read_json(checked(ROOT,'registry/verification-records.json',p.CANONICAL_PIN))['verification_records']==[],'canonical registry differs')
    manifest=read_json(raw['manifest.json']);bound=read_json(raw['bound.json']);normalized=read_json(raw['normalized-expected.json']);require(normalized['contract_status']=='VALID' and normalized['attribution']=='MATCH' and normalized['manifest_sha256']==bound['manifest_sha256']==intake.digest(raw['manifest.json']),'recorded carrier metadata or manifest pin differs')
    rows=[]
    for case,decl,proj,entry,attribution in zip(frozen['cases'],manifest['cases'],normalized['reports'],bound['entries'],normalized['attributions'],strict=True):
        name=case['claim_id'];source,evidence,report=[read_json(raw[name+'-'+role+'.json']) for role in ROLES]
        pins={role+'_sha256':intake.digest(raw[name+'-'+role+'.json']) for role in ROLES}
        require(source['claim_id']==decl['claim_id']==proj['claim_id']==report['claim_id']==name and all(decl[k]==proj[k]==v for k,v in pins.items()),'claim or literal source pins differ')
        require(evidence['assertion_sha256']==report['assertion_sha256']==pins['assertion_sha256'] and report['evidence_sha256']==pins['evidence_sha256'],'native assertion/evidence binding differs')
        literal={k:v for k,v in proj.items() if k!='disposition'};require(len(literal)==17 and literal==entry['report'] and all(v==(pins['report_sha256'] if k=='report_sha256' else report[k]) for k,v in literal.items()),'literal projection differs from native report')
        require(decl['attribution']==entry['attribution']==attribution,'literal attribution differs')
        require(report['status']==proj['status']==case['expected_status'] and report['evidence_kind']==case['evidence_kind'] and report['reason']==case['reason'],'recorded native decision differs')
        require(proj['disposition']=={'ACCEPTED':'PROOF_OF_STATED_UNSAT','REJECTED':'REFUTATION_OF_STATED_UNSAT','INCONCLUSIVE':'NEITHER_ESTABLISHED'}[report['status']],'communicated disposition differs')
        require(all(report[k] is False and proj[k] is False for k in ('producer_authenticated','scientific_truth_established','canonical_promotion_authorized','solver_completeness_claimed')),'unexpected authority flags')
        actual=satisfying(source);require(actual==case['independent_satisfying_assignments'],'independent truth-table oracle differs')
        if report['status']=='ACCEPTED':require(report['unsatisfiability_established'] is True and report['satisfiability_established'] is False and report['verified_proof']['steps_checked']==case['expected_proof_steps']==3 and report['satisfying_assignment'] is None,'proof scope differs')
        elif report['status']=='REJECTED':require(report['satisfiability_established'] is True and report['unsatisfiability_established'] is False and report['satisfying_assignment']['assignment'] in actual and report['verified_proof'] is None,'refutation scope differs')
        else:require(report['satisfiability_established'] is False and report['unsatisfiability_established'] is False and report['verified_proof'] is None and report['satisfying_assignment'] is None and evidence['steps'][0]['resolvent']==[],'nonproof scope differs')
        rows.append({'claim_id':name,'recorded_native_status':report['status'],'communicated_disposition':proj['disposition'],'actual_report_proof':report['verified_proof'],'actual_report_refutation':report['satisfying_assignment'],'native_reason':report['reason'],'independent_finite_source_satisfying_assignments':actual,'source_pins':pins,'literal_noema_report':proj,'declared_attribution':decl['attribution']})
    require(bound['profile']=='NOEMA-CNF-BOUND-REPORTS/0.1' and len(rows)==3,'unexpected fixed carrier shape')
    return {'format':'LIBRARY-NOEMA-CNF-ASSOCIATION/0.1','frozen_manifest_sha256':MANIFEST,'noema_commit':NOEMA_COMMIT,'noema_tree':NOEMA_TREE,'axiom_commit':AXIOM_COMMIT,'axiom_tree':AXIOM_TREE,'original_axiom_source_commit':frozen['original_axiom_source_commit'],'artifacts':frozen['artifacts'],'rows':rows,'native_codec_or_backend_executed_by_export':False,'canonical_records':0,'canonical_promotion_authorized':False,'scientific_truth_established':False,'producer_authenticated':False,'source_authenticated':False,'limitations':['Explicit declared attribution is literal, not identity or source authentication. NOEMA carries a report, not a proof.','Independent Boolean enumeration is a separate small source check; the invented-resolvent proof remains INCONCLUSIVE.','No language superiority, general translator, scientific verification or canonical graph admission.']}


def clean(path,commit,tree):
    path=path.resolve()
    def git(*args):return subprocess.check_output(['git','-C',str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git('rev-parse','HEAD')==commit and git('rev-parse','HEAD^{tree}')==tree and not git('status','--porcelain'),'expected clean exact source checkout')
    return path


def verify(noema,axiom):
    result=inspect();frozen,raw=archive();noema=clean(noema,NOEMA_COMMIT,NOEMA_TREE);axiom=clean(axiom,AXIOM_COMMIT,AXIOM_TREE)
    fixture=read_json(checked(noema,frozen['noema_author_fixture_path'],frozen['noema_author_fixture_sha256']))['base'];checked(axiom,'examples/noema-cnf/frozen-oracle.json',frozen['axiom_oracle_sha256'])
    for name,m in frozen['artifacts'].items():
        if 'noema_fixture_base_role' in m:
            role=m['noema_fixture_base_role'];value=canonical(fixture['normalized_bound']) if role=='normalized_bound_canonical_json' else fixture[role].encode();require(value==raw[name],'NOEMA authored bytes differ')
        if 'noema_raw_report_case' in m:require(fixture['raw_reports'][m['noema_raw_report_case']].encode()==raw[name],'NOEMA recorded report bytes differ')
        if 'axiom_path' in m:require(checked(axiom,m['axiom_path'],m['sha256'])==raw[name],'AXIOM original bytes differ')
    cli=noema/'experiments/cnf-report-contract-01/report_cli.py'
    common=['--manifest-file',str(ROOT/BASE/'manifest.json')];native=['--prior-file',str(ROOT/BASE/'prior.sx'),'--schema-file',str(ROOT/BASE/'schema.sx')]
    def decode(mode,data,extra=(),expected_error=False):
        args=[sys.executable,'-B',str(cli),mode,*common,*(native if mode=='native' else []),*extra];ret=subprocess.run(args,input=data,capture_output=True,timeout=30,cwd=noema)
        if expected_error:require(ret.returncode==2 and not ret.stdout,'NOEMA malformed native control not rejected');return None
        require(ret.returncode==0,'actual NOEMA codec rejected pinned carrier');return ret.stdout
    a=decode('native',raw['wire.sx']);b=decode('bound-json',raw['bound.json']);require(a==b==raw['normalized-expected.json'],'native/bound complete normalization mismatch')
    reports=[]
    for c in frozen['cases']:
        name=c['claim_id'];reports.extend(['--report',name+'='+str(ROOT/BASE/(name+'-report.json'))])
    rec1=decode('native',raw['wire.sx'],reports);rec2=decode('bound-json',raw['bound.json'],reports);require(rec1==rec2 and read_json(rec1)['recorded_report_comparison']['overall']=='MATCH','actual NOEMA recorded report comparison mismatch')
    decode('native',b'not valid native carrier',expected_error=True)
    # Actual independent in-process AXIOM receiver from exact clean source tree.
    sys.path.insert(0,str(axiom/'src'))
    from axiom import noema_cnf
    require(Path(noema_cnf.__file__).resolve().is_relative_to(axiom/'src'),'unexpected AXIOM module source')
    source_artifacts={c['claim_id']:{role:raw[c['claim_id']+'-'+role+'.json'] for role in ROLES} for c in frozen['cases']}
    source_pins={name:{role+'_sha256':intake.digest(blob) for role,blob in artifacts.items()} for name,artifacts in source_artifacts.items()}
    def replay(manifest_raw=raw['manifest.json'],bound_raw=raw['bound.json'],artifacts=source_artifacts,pins=source_pins):
        return noema_cnf.verify_bound(manifest_raw,bound_raw,manifest_sha256=intake.digest(manifest_raw),bound_sha256=intake.digest(bound_raw),source_artifacts=artifacts,source_pins=pins,assertion_schema=raw['cnf-unsat-0.1.schema.json'],evidence_schema=raw['cnf-unsat-evidence-0.1.schema.json'],assertion_schema_sha256=intake.digest(raw['cnf-unsat-0.1.schema.json']),evidence_schema_sha256=intake.digest(raw['cnf-unsat-evidence-0.1.schema.json']))
    receiver=replay();receiver_raw=canonical(receiver);require(intake.digest(receiver_raw)==frozen['axiom_receiver_output_sha256'] and receiver['status']=='REPLAY_MATCH' and receiver['native_codec_validated'] is False and receiver['producer_authenticated'] is False and receiver['canonical_promotion_authorized'] is False,'actual receiver outcome or scope differs')
    require([c['status'] for c in receiver['cases']]==[c['expected_status'] for c in frozen['cases']],'actual receiver statuses differ')
    negatives=['invalid native carrier']
    def reject(label,expect_native_replay=False,**kw):
        with patch.object(noema_cnf.resolution,'verify',wraps=noema_cnf.resolution.verify) as monitored:
            try:replay(**kw)
            except ValueError:negatives.append(label)
            else:raise ValueError('actual receiver accepted negative control: '+label)
            require(monitored.called==expect_native_replay,'negative control rejected at unexpected stage: '+label)
    env=read_json(raw['bound.json']);env['entries'][0]['report']['literal_operations']+=1;reject('repinned reported operation count mismatch',expect_native_replay=True,bound_raw=canonical(env))
    env=read_json(raw['bound.json']);env['entries'][0]['attribution']['actor']='Other';reject('repinned actor declaration mismatch',bound_raw=canonical(env))
    swapped={**source_artifacts,'distributed-contradiction':{**source_artifacts['distributed-contradiction'],'assertion':source_artifacts['satisfiable']['assertion']}};changed={**source_pins,'distributed-contradiction':{**source_pins['distributed-contradiction'],'assertion_sha256':intake.digest(swapped['distributed-contradiction']['assertion'])}};reject('repinned wrong literal assertion',artifacts=swapped,pins=changed)
    report=read_json(source_artifacts['distributed-contradiction']['report']);report['literal_operations']+=1;changed_report=canonical(report);swapped={**source_artifacts,'distributed-contradiction':{**source_artifacts['distributed-contradiction'],'report':changed_report}};changed={**source_pins,'distributed-contradiction':{**source_pins['distributed-contradiction'],'report_sha256':intake.digest(changed_report)}};m=read_json(raw['manifest.json']);m['cases'][0]['report_sha256']=intake.digest(changed_report);env=read_json(raw['bound.json']);env['manifest_sha256']=intake.digest(canonical(m));env['entries'][0]['report']['report_sha256']=intake.digest(changed_report);env['entries'][0]['report']['literal_operations']+=1;reject('coordinated repinned false native report',expect_native_replay=True,manifest_raw=canonical(m),bound_raw=canonical(env),artifacts=swapped,pins=changed)
    clean(noema,NOEMA_COMMIT,NOEMA_TREE);clean(axiom,AXIOM_COMMIT,AXIOM_TREE)
    return {**result,'actual_noema_native_and_bound_equal':True,'actual_noema_normalized_sha256':intake.digest(a),'actual_noema_recorded_report_comparison':read_json(rec1)['recorded_report_comparison'],'actual_axiom_receiver_result':receiver,'actual_axiom_receiver_sha256':intake.digest(receiver_raw),'actual_negative_controls_rejected':negatives}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='action',required=True);sub.add_parser('export');v=sub.add_parser('verify');v.add_argument('--noema-source',type=Path,required=True);v.add_argument('--axiom-source',type=Path,required=True);args=parser.parse_args()
    try:sys.stdout.buffer.write(intake.encode(inspect() if args.action=='export' else verify(args.noema_source,args.axiom_source)))
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError) as exc:parser.exit(2,'CNF association rejected: '+str(exc)+'\n')
if __name__=='__main__':main()
