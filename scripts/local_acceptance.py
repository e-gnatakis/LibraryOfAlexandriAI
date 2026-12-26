#!/usr/bin/env python3
"""Integrated local user/agent acceptance journey; no public/scientific acceptance."""
import argparse
import http.client
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from inspect_evidence import ROOT, checked, read_json, require
import candidate_intake as intake
import local_query_api as api
import safe_explorer as safe

FROZEN='examples/local-acceptance/frozen-targets-v05.json'
PIN='58f653f3966c5f50a974c0d10f52af0249ef7880f63a5aa7b172ba2dbd7b38c4'


def run(script,*args):
    p=subprocess.run([sys.executable,'-B',str(ROOT/'scripts'/script),*map(str,args)],cwd=ROOT,capture_output=True,timeout=60)
    require(p.returncode==0,'fixed local command failed: '+script)
    return p.stdout


def get(port,path):
    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=10)
    try:
        conn.request('GET',path);r=conn.getresponse();raw=r.read(8*1024*1024+1)
        require(len(raw)<=8*1024*1024,'HTTP response too large');return r.status,raw,r.getheader('X-Content-SHA256')
    finally:conn.close()


def registry_hashes():
    return {str(p.relative_to(ROOT)):intake.digest(p.read_bytes()) for p in sorted((ROOT/'registry').rglob('*.json'))}


def private_journey(root,expected,port):
    # Synthetic workflow fixture only; no actual person, source review or scientific result.
    raw=checked(ROOT,'examples/candidate-intake/generic-pending.json','65219922da5a9cd9dca422007de492e9d6840ab3c793c2858c1563982936714e');c=read_json(raw)
    c.update(id=expected['synthetic_private_candidate_id'],title='Synthetic local acceptance proposal: culmen length',claim='Synthetic local acceptance proposal to compare recorded culmen lengths by species; no numerical result asserted.',evidence_ids=[expected['synthetic_private_evidence_id']]);c['evidence'][0]['id']=expected['synthetic_private_evidence_id']
    original=root/'candidate.json';original.write_bytes(intake.encode(c));queue_dir=root/'queue';submitted=read_json(run('candidate_intake.py','submit',original,'--output-dir',queue_dir));qpin=submitted['queue_sha256'];queue=queue_dir/'queue.json';q=read_json(queue.read_bytes());row=q['rows'][0]
    require(row['review_status']==expected['private_expected_review'] and row['calculation']['state']==expected['private_expected_intake'] and len(row['obligations'])==expected['private_open_obligations'],'private candidate state differs')
    decl={'format':'LIBRARY-REVIEW-DECLARATION/0.1','candidate_id':c['id'],'candidate_input_sha256':row['input_sha256'],'queue_sha256':qpin,'previous_decision_sha256':None,
          'reviewer_declared':'Synthetic local acceptance fixture, not a person','declaration_kind':'synthetic_test','disposition':expected['private_expected_dispositions'][0],'reason':'Synthetic changes request, source details unresolved.',
          'obligations':[{'index':i,'text':x,'note':'Acknowledged, remains open.','references':c['evidence_ids']} for i,x in enumerate(row['obligations'])]}
    first=root/'declaration1.json';first.write_bytes(intake.encode(decl));h1=root/'history1';base=['--candidate',original,'--queue',queue,'--queue-sha256',qpin,'--declaration',first]
    result=read_json(run('candidate_review.py','submit',*base,'--output-dir',h1));first_pin=result['history_sha256'];first_raw=(h1/'history.json').read_bytes();require(intake.digest(first_raw)==first_pin,'first history pin differs')
    decl.update(previous_decision_sha256=read_json(first_raw)['decisions'][0]['decision_sha256'],disposition=expected['private_expected_dispositions'][1],reason='Synthetic deferred disposition, all obligations open.')
    second=root/'declaration2.json';second.write_bytes(intake.encode(decl));h2=root/'history2';hpin=read_json(run('candidate_review.py','submit',*base,'--declaration',second,'--prior-history',h1/'history.json','--prior-sha256',first_pin,'--output-dir',h2))['history_sha256']
    d=read_json(run('owner_candidate_discovery.py','--root',root,'--candidate','candidate.json','--queue','queue/queue.json','--queue-sha256',qpin,'--declaration',first.name,'--declaration',second.name,'--history','history2/history.json','--history-sha256',hpin,'--query','missing provenance declaration','--json'))
    require(len(d['rows'])==1,'private owner query count differs');r=d['rows'][0]
    require(r['candidate']['id']==c['id'] and r['matched_fields']==['obligations[4]'] and r['review_status']==expected['private_expected_review'] and r['calculation']['state']==expected['private_expected_intake'] and len(r['obligations'])==expected['private_open_obligations'],'owner candidate lookup differs')
    require([x['declaration']['disposition'] for x in r['history']]==expected['private_expected_dispositions'] and all(x['declaration']['declaration_kind']=='synthetic_test' and x['reviewer_authenticated'] is False and not x['scientific_review_performed'] and not x['canonical_promotion_authorized'] for x in r['history']),'synthetic history differs')
    require(not d['canonical_promotion_authorized'] and not d['scientific_review_performed'] and d['reviewer_authenticated'] is False,'unexpected private authority')
    # The same live safe server must NOT expose the temporary private queue or history.
    forbidden=['/'+str(queue).lstrip('/'),'/'+str(h2/'history.json').lstrip('/'),'/web/candidate.json','/queue/queue.json','/history2/history.json','/.git/config']
    denied=[get(port,path)[0] for path in forbidden];require(all(x==expected['forbidden_http_status'] for x in denied),'private or forbidden path exposed')
    return {'candidate_id':c['id'],'queue_sha256':qpin,'history_sha256':hpin,'review_status':r['review_status'],'intake_state':r['calculation']['state'],
            'open_obligations':len(r['obligations']),'synthetic_dispositions':expected['private_expected_dispositions'],'matched_fields':r['matched_fields'],
            'private_paths_denied':len(denied),'denied_status':expected['forbidden_http_status'],'actual_reviewer_authenticated':False,'canonical_promotion_authorized':False}


def acceptance():
    expected=read_json(checked(ROOT,FROZEN,PIN));require(version('jsonschema')=='4.26.0','pinned validation dependency differs')
    before=registry_hashes();checks=[]
    def passed(capability,details):checks.append({'capability':capability,'status':'PASS',**details})
    require(safe.MANIFEST==expected['safe_asset_manifest_sha256'],'safe launcher pin differs');rows=safe.preflight();require(len(rows)==expected['safe_asset_count'],'asset count differs')
    with safe.server(0) as server:
        require(server.server_address[0]=='127.0.0.1','not loopback-only');port=server.server_address[1];thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            for path,r in rows.items():
                status,raw,header=get(port,'/'+path);require(status==200 and intake.digest(raw)==header==r['sha256'],'safe asset actual HTTP parity differs')
            passed('safe_loopback_explorer_assets',{'checked_http_assets':len(rows),'manifest_sha256':safe.MANIFEST,'browser_execution_performed':False})
            targets=read_json(checked(ROOT,'examples/local-query-api/frozen-targets.json',expected['query_targets_sha256']))['cases'];require(len(targets)==expected['query_count'],'query count differs')
            outcomes=[]
            for t in targets:
                live=api.verify_client(port,t['target']);cli=run(*t['cli']);require(live==cli and intake.digest(live)==t['expected_body_sha256'],'agent query mismatch');outcomes.append({'name':t['name'],'sha256':intake.digest(live)})
            passed('agent_query_http_cli_parity',{'queries':outcomes})
            for script,path,pin in [('candidate_overlay.py','web/candidate-overlay.json',expected['candidate_overlay_sha256']),('candidate_evidence_dossiers.py','web/candidate-evidence-dossiers.json',expected['candidate_dossiers_sha256'])]:
                status,body,header=get(port,'/'+path);fresh=run(script,'--json');require(status==200 and fresh==body and intake.digest(body)==header==pin,'candidate HTTP export mismatch')
                passed('candidate_overlay_export' if script=='candidate_overlay.py' else 'scoped_candidate_evidence_export',{'sha256':pin,'bytes':len(body),'canonical_promotion_authorized':False})
            status,body,header=get(port,'/web/cross-project-evidence.json');fresh=run('cross_project_evidence.py');require(status==200 and fresh==body and intake.digest(body)==header==expected['cross_project_evidence_sha256'],'cross-project evidence HTTP export mismatch')
            passed('cross_project_evidence_export',{'sha256':header,'bytes':len(body),'backend_execution_performed':False,'canonical_promotion_authorized':False})
            status,body,header=get(port,'/web/research-candidates.json');fresh=run('research_candidate_catalog.py');require(status==200 and fresh==body and intake.digest(body)==header==expected['research_candidate_catalog_sha256'],'research candidate HTTP export mismatch')
            passed('research_candidate_catalog_export',{'sha256':header,'bytes':len(body),'report_replay_performed':False,'canonical_promotion_authorized':False})
            with tempfile.TemporaryDirectory(prefix='library-acceptance-private-') as tmp:
                root=Path(tmp);require(not root.resolve().is_relative_to(ROOT),'private test root is inside repository');passed('private_candidate_submit_review_append_discover',private_journey(root,expected,port))
        finally:server.shutdown();thread.join(10)
    for packet in expected['packets']:
        path='examples/research_packets/'+packet['file'];raw=checked(ROOT,path,packet['sha256']);regenerated=run('claim_research_catalog.py','export',packet['id']);require(regenerated==raw,'research packet bytes differ')
        receipt=read_json(run('claim_research_catalog.py','verify',packet['id'],ROOT/path,'--packet-sha256',packet['sha256']));require(receipt['status']=='MATCHES_LOCAL_RESEARCH_SNAPSHOT' and receipt['local_descriptive_calculation_recomputed'] and not receipt['axiom_replay_performed'] and not receipt['canonical_promotion_authorized'],'research packet scope differs')
        passed('research_packet_local_reconstruction',{'claim_id':packet['id'],'sha256':packet['sha256'],'checked_artifacts':receipt['checked_artifacts'],'axiom_replay_performed':False})
    results=[]
    for r in expected['scoped_results']:
        exact=checked(ROOT,r['artifact'],r['sha256']);fresh=run(r['script'],*r['args']);require(exact==fresh,'scoped result replay differs');results.append({'artifact':r['artifact'],'sha256':r['sha256']})
    passed('local_scoped_calculation_and_source_history_replay',{'reports':results,'fresh_external_source_retrieval_performed':False})
    after=registry_hashes();require(before==after,'registry bytes changed during journey');canonical=read_json((ROOT/'registry/verification-records.json').read_bytes())['verification_records'];require(len(canonical)==expected['canonical_records']==0,'unexpected canonical record count')
    passed('registry_graph_canonical_unchanged',{'registry_file_sha256':after,'canonical_records':0})
    return {'format':'LIBRARY-LOCAL-ACCEPTANCE/0.5','frozen_targets_sha256':PIN,'environment':{'python':sys.version.split()[0],'jsonschema':version('jsonschema')},'checks':checks,
            'not_run':[{'capability':'actual_browser_chrome_navigation','reason':'Separate real Chrome CI suite; this local acceptance command does not execute a browser.'},{'capability':'fresh_external_source_retrieval_or_full_CODATA_raw_table_check','reason':'Pinned offline source/profile only.'},{'capability':'AXIOM_or_Lean_backend_reexecution','reason':'Separate dedicated CI workflows; packet checks here replay bounded local calculations only.'},{'capability':'independent_scientific_review_and_reviewer_authentication','reason':'External scientific/governance gate; synthetic fixture decisions are not real review.'},{'capability':'public_hosting_and_authentication','reason':'Local loopback profile, not public production.'},{'capability':'legal_reuse_project_license_and_full_accessibility','reason':'Separate unresolved rights, governance and accessibility review gates.'}],
            'canonical_promotion_authorized':False,'scientific_truth_established':False,'public_release_authorized':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.parse_args()
    try:sys.stdout.buffer.write(intake.encode(acceptance()))
    except (ValueError,OSError,KeyError,TypeError,subprocess.TimeoutExpired) as exc:parser.exit(2,'Local acceptance failed: '+str(exc)+'\n')
if __name__=='__main__':main()
