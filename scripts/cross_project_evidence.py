#!/usr/bin/env python3
"""Discover four fixed cross-project archives; regenerate metadata, never execute a backend."""
import argparse
import sys
from inspect_evidence import ROOT, checked, read_json, require
import candidate_intake as intake
import formal_affine_bundle as affine
import noema_cnf_association as cnf
import codata_rounding_axiom as codata
import palmer_flipper_axiom as flipper

# Independent archive pins from the exact adopted revisions, not received paths.
PROFILES = (
    ('formal-affine-bundle', 'Exact affine solution families', '970bcdd348fd0d98d8c219c7ed43040c27542e43', 'f5d048679b10e938f23d5392023bba9a829fda5bf5f7378d98afb2b73d60373a', '2510e299aaaa86a496418cb7a24e87d5a8f5939d60eb3d877c59ab7086ddb3f5', affine),
    ('noema-cnf-bridge', 'NOEMA communication and CNF verification', '7cf1ae2b60ef8ba96c0974d560eb96f2ab73eab4', '02df478b51bd0c2434b8587727c2bbacb39ec1a199a998b3962f69a70760a8d6', 'e4f4d40f61cd53d03762adcdb2501f94bd49c65bd9bf2bdc00bb480a2ac283fe', cnf),
    ('codata-rounding-axiom', 'CODATA displayed-rounding consistency', '058d0664f20fa1a4331451ede3434fec45fba5f1', '560fba5e123f75dfac6df1b46e4e1fa79c27c275daf5aabe0e032b01dd4f1e90', 'bd6ef915306b9ba48f1254248f533e50c9ebbe71c147d19962762c8ec137ca9a', codata),
    ('palmer-flipper-axiom', 'Palmer observed flipper-length arithmetic', 'd6263b7c58c38cc0543fba6a88053f2c7db0e702', 'eddebcb9ea46d8a1ea0c7f3163098ac0914163caaa531bdc79cac6c2217d7376', 'c70bbee1c7fc65147cf00faa5d97ef574c3053d5b5cdc8c329d4d94c53ebc4db', flipper),
)
# No global score: disposition belongs only to the literal assertion and method.
def cases(profile, a, r):
    rows=[]
    for row, replay in zip(a['rows'], r['actual_axiom_receiver_result']['cases'] if profile=='noema-cnf-bridge' else r['actual_rechecks'], strict=True):
        if profile=='formal-affine-bundle':
            require(replay['case']==row['case'] and replay['verification_sha256']==row['verification_sha256'] and replay['actual_independent_recheck']=='MATCHES_ARCHIVED_REPORT','affine recheck binding differs')
            result={'id':row['case'],'literal_claim_id':row['original_claim_id'],'literal_claim':row['original_claim'],'status':row['original_claim_status'],'origin':'FORMAL_EXAMPLE','established':row['established_fact'],'method_outcome':row['verified_bundle_kind'],'detail':row['independent_rational_oracle'],'report_path':row['artifacts']['verification'],'report_sha256':row['verification_sha256'],'source_sha256':row['source_sha256']}
        elif profile=='noema-cnf-bridge':
            require(replay['claim_id']==row['claim_id'] and replay['status']==row['recorded_native_status'] and replay['report_sha256']==row['source_pins']['report_sha256'] and replay['literal_projection_matches'] is True,'CNF receiver binding differs')
            result={'id':row['claim_id'],'literal_claim_id':row['claim_id'],'literal_claim':'Stated CNF is unsatisfiable','status':replay['status'],'origin':'FORMAL_EXAMPLE','established':row['communicated_disposition'],'method_outcome':'AXIOM_RECEIVER_REPLAY','detail':{'literal_NOEMA_disposition':row['communicated_disposition'],'native_reason':row['native_reason'],'proof':row['actual_report_proof'],'refutation':row['actual_report_refutation'],'independent_source_satisfying_assignments':row['independent_finite_source_satisfying_assignments']},'report_path':f"experiments/{profile}/{row['claim_id']}-report.json",'report_sha256':replay['report_sha256'],'source_sha256':row['source_pins']['assertion_sha256']}
        elif profile=='codata-rounding-axiom':
            require(replay['claim_id']==row['claim_id'] and replay['status']==row['claim_status'] and replay['relation']==row['actual_relation'] and replay['report_sha256']==row['report_sha256'] and replay['actual_replay_matches_archived'] is True,'CODATA recheck binding differs')
            result={'id':row['claim_id'],'literal_claim_id':row['claim_id'],'literal_claim':f"Displayed ratio {row['declared_ratio_display']} has relation {row['expected_relation']}",'status':replay['status'],'origin':'SYNTHETIC_CONTROL' if row['synthetic_control'] else 'PUBLISHED_DISPLAY','established':row['actual_relation'],'method_outcome':'EXACT_ROUNDING_INTERVAL','detail':row['independent_rounding_oracle'],'report_path':row['report_path'],'report_sha256':replay['report_sha256'],'source_sha256':a['normalized_source_sha256']}
        else:
            require(replay['claim_id']==row['case'] and replay['status']==row['status'] and replay['actual_mm']==row['actual_mm'] and replay['report_sha256']==row['report_sha256'] and replay['actual_replay_matches_archived'] is True,'Palmer recheck binding differs')
            subject=row['minuend_species']+(' minus '+row['subtrahend_species'] if row['subtrahend_species'] else '')
            result={'id':row['case'],'literal_claim_id':row['case'],'literal_claim':f"{row['metric']} {subject} = {row['expected_mm']} mm",'status':replay['status'],'origin':'SYNTHETIC_CONTROL' if row['synthetic_control'] else 'RECORDED_SAMPLE_CALCULATION','established':row['actual_mm']+' mm','method_outcome':'EXACT_RATIONAL_SAMPLE_ARITHMETIC','detail':{'expected_mm':row['expected_mm'],'actual_mm':row['actual_mm']},'report_path':row['report_path'],'report_sha256':replay['report_sha256'],'source_sha256':a['source_sha256']}
        require(result['status'] in {'ACCEPTED','REJECTED','INCONCLUSIVE'},'unknown scoped status')
        checked(ROOT,result['report_path'],result['report_sha256'])
        rows.append(result)
    require(len({x['id'] for x in rows})==len(rows),'duplicate case')
    return rows

def snapshot():
    profiles=[]
    for profile,title,revision,apin,rpin,module in PROFILES:
        prefix=f'experiments/{profile}'
        apath=prefix+'/association.json';rpath=prefix+'/actual-recheck.json'
        raw=checked(ROOT,apath,apin);a=read_json(raw);r=read_json(checked(ROOT,rpath,rpin))
        require(raw==intake.encode(module.inspect()),'original association reconstruction differs')
        require(all(k in r and r[k]==v for k,v in a.items()),'recheck does not bind original association')
        require(a['canonical_records']==0 and a['canonical_promotion_authorized'] is False and a['scientific_truth_established'] is False,'unexpected authority')
        if profile=='formal-affine-bundle':
            require(r['actual_backend_recheck_performed'] is True,'missing actual affine replay')
            limits=[a['alternate_scope'],'Bounded exact rational formal example; no general solver or scientific truth.']
        elif profile=='noema-cnf-bridge':
            require(r['actual_noema_native_and_bound_equal'] is True and r['actual_axiom_receiver_result']['native_codec_validated'] is False,'missing separate codec/receiver evidence')
            limits=a['limitations']
        else:
            require(r['actual_axiom_replay_performed'] is True and a['candidate_review_status']=='UNREVIEWED' and a['candidate_intake_calculation']=='NOT_PERFORMED','missing replay or candidate state changed')
            limits=a['limitations']
        profiles.append({'profile':profile,'title':title,'library_revision':revision,'axiom_commit':a['axiom_commit'],'noema_commit':a.get('noema_commit'),'association':{'path':apath,'sha256':apin},'recheck':{'path':rpath,'sha256':rpin,'archived_execution':True},'candidate':None if 'candidate_id' not in a else {'id':a['candidate_id'],'review_status':a['candidate_review_status'],'intake_calculation':a['candidate_intake_calculation'],'open_obligations':a['candidate_open_obligations']},'limitations':limits,'cases':cases(profile,a,r)})
    return {'format':'LIBRARY-CROSS-PROJECT-EVIDENCE/0.1','profiles':profiles,'current_export_backend_execution':False,'canonical_promotion_authorized':False,'scientific_truth_established':False,'source_authentication_established':False}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.parse_args()
    try:sys.stdout.buffer.write(intake.encode(snapshot()))
    except (ValueError,OSError,KeyError,TypeError) as exc:parser.exit(2,'Cross-project evidence unavailable: '+str(exc)+'\n')
if __name__=='__main__':main()
