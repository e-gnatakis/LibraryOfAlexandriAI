#!/usr/bin/env python3
"""Reconstruct three fixed noncanonical candidate/scoped-arithmetic dossiers."""
import argparse
import sys
from inspect_evidence import ROOT, checked, read_json, require
import candidate_intake as intake
import codata_metrology as codata
import analyze_palmer_flipper as palmer
import analyze_usgs_comcat_q1 as usgs
import compare_usgs_snapshot as drift

MANIFEST='examples/candidate-evidence-dossiers/frozen-associations.json'
PIN='e902225d26d329ecc821575177e1675ab7193b1e7a402521d40c320a1c362889'
METHODS={'codata-metrology':codata.calculate,'palmer-flipper':palmer.calculate,'usgs-comcat-q1':usgs.calculate}


def history(pins):
    require(set(pins)=={'actual-repeat','synthetic-reordered','synthetic-drift'},'unexpected history profile')
    rows=[]
    for case in ('actual-repeat','synthetic-reordered','synthetic-drift'):
        path='examples/usgs-comcat-drift/'+case+'-result.json'
        raw=checked(ROOT,path,pins[case]);report=drift.archived(case)
        require(intake.encode(report)==raw,'source history reconstruction differs')
        require(report['old_source_sha256']==usgs.SOURCE and report['declared_query_url']==usgs.QUERY and report['canonical_promotion_authorized'] is False,'source history scope differs')
        require(report['comparison_provenance']['case']==('ACTUAL_RETRIEVAL_RECORDED' if case=='actual-repeat' else 'SYNTHETIC_TEST_ONLY'),'source history kind differs')
        rows.append({'case':case,'path':path,'sha256':pins[case],'report':report})
    return rows


def outcome(profile,report,source_history):
    if profile=='codata-metrology':
        require(report['measurement_uncertainty_propagated'] is False and report['correlation_used'] is False and report['source_file_rechecked_by_export'] is False,'CODATA scope drift')
        return {'rounding_consistency':report['rounding_consistency'],'negative_control':report['negative_control'],'central_ratio':report['exact_arithmetic']['central_ratio']}
    if profile=='palmer-flipper':
        require(report['unit']=='mm' and report['source_column']=='Flipper Length (mm)' and report['population_inference'] is False and report['causal_inference'] is False,'Palmer scope drift')
        return {'source_rows':report['source_rows'],'included_rows':report['included_rows'],'missing_flipper_rows':report['missing_flipper_rows'],
                'species_means_mm':[s['mean_mm'] for s in report['species']],'contrast_mm':[c['difference_mm'] for c in report['contrasts']]}
    require(report['depth_unit']=='km' and report['magnitude_types_kept_separate'] is True and report['hazard_prediction'] is False and report['catalog_completeness_established'] is False,'USGS scope drift')
    return {'event_rows':report['event_rows'],'strata':[{'mag_type':s['mag_type'],'event_rows':s['event_rows'],'median_km':s['depth_median_km']} for s in report['strata']],
            'actual_repeat':source_history[0]['report']['classification'],'synthetic_controls':[s['report']['classification'] for s in source_history[1:]]}


def snapshot():
    frozen=read_json(checked(ROOT,MANIFEST,PIN));cases=frozen['profiles']
    require([p['profile'] for p in cases]==list(METHODS),'unexpected reviewed association catalog')
    inputs=[];raw_cases=[]
    for p in cases:
        base='examples/'+p['profile']+'/'
        original=checked(ROOT,base+'candidate.json',p['candidate_sha256']);queue=checked(ROOT,base+'candidate-queue.json',p['queue_sha256']);report=checked(ROOT,base+'result.json',p['report_sha256'])
        inputs.append(original);raw_cases.append((p,base,original,queue,report))
    # Shared IDs/evidence/claim duplicates fail across the three fixed queues.
    combined=intake.queue(inputs)['rows'];require(len(combined)==3,'unexpected combined candidate count')
    source_history=history(frozen['usgs_history_pins'])
    dossiers=[]
    for (p,base,original,queue,report_raw),row in zip(raw_cases,combined,strict=True):
        require(queue==intake.encode(intake.queue([original])),'candidate queue reconstruction differs')
        c=row['candidate'];require(c['id']==p['candidate_id'] and c['claim']==p['candidate_claim'] and c['scope']==p['candidate_scope'],'frozen candidate identity/claim/scope differs')
        require(len(c['evidence'])==1 and c['evidence_ids']==[p['evidence_id']],'unexpected candidate evidence identity');e=c['evidence'][0]
        require(e['id']==p['evidence_id'] and e['artifact_sha256']==p['source_sha256'] and e['url']==p['source_url'] and e['locator']==p['source_locator'],'frozen source evidence binding differs')
        require(row['calculation']['state']==p['intake_state']=='NOT_PERFORMED' and row['review_status']==p['review_status']=='UNREVIEWED' and len(row['obligations'])==p['open_obligations'],'unexpected candidate state or obligations')
        report=METHODS[p['profile']]();require(intake.encode(report)==report_raw,'scoped report reconstruction differs')
        require(report['format']==p['report_format'] and report['source_sha256']==p['source_sha256']==e['artifact_sha256'],'scoped report source or format differs')
        require(report['candidate_review_status']=='UNREVIEWED' and report['canonical_promotion_authorized'] is False and report['scientific_truth_established'] is False and report['raw_measurement_replication'] is False,'report authority drift')
        hist=source_history if p['profile']=='usgs-comcat-q1' else []
        actual=outcome(p['profile'],report,hist);require(actual==p['expected_outcome'],'frozen scoped outcome differs')
        dossiers.append({'profile':p['profile'],'candidate':row,'candidate_original':{'path':base+'candidate.json','sha256':p['candidate_sha256']},
                         'queue_artifact':{'path':base+'candidate-queue.json','sha256':p['queue_sha256']},
                         'scoped_arithmetic':{'path':base+'result.json','sha256':p['report_sha256'],'method_scope':p['method_scope'],'recomputed_local_report_matches':True,'outcome':actual,'report':report},
                         'source_history':hist,'source_binding_scope':'Exact fixed authored association and recomputed report; not scientific proof of submitted claim beyond the method scope.'})
    return {'format':'LIBRARY-CANDIDATE-EVIDENCE-DOSSIERS/0.1','frozen_associations_sha256':PIN,'catalog_scope':'Exactly three fixed archived candidate associations; not arbitrary report ingestion.',
            'source_authenticated':False,'scientific_review_performed':False,'canonical_promotion_authorized':False,'registry_mutated':False,'network_used':False,'dossiers':dossiers}


def render(doc):
    lines=['Candidate evidence dossiers — all UNREVIEWED, no canonical admission',
           'Three fixed authored associations; actual local report recomputation, not external scientific review or source authentication.']
    for d in doc['dossiers']:
        r=d['candidate'];c=r['candidate'];a=d['scoped_arithmetic'];e=c['evidence'][0]
        lines+=['',c['id'],f"Submitted claim: {c['claim']}",f"Scope: {c['scope']}",f"Source: {e['url']}",f"Source evidence: {e['id']} · SHA-256 {e['artifact_sha256']}",f"Source locator: {e['locator']}",f"Declared provenance: {c['provenance']}",f"Source-declared license: {e['license_declared'] or 'not supplied'} (not independently verified)",f"Review status: {r['review_status']}",f"Generic intake calculation: {r['calculation']['state']}",
                f"Separate scoped arithmetic: {a['method_scope']} (recomputed report bytes match)",f"Report SHA-256: {a['sha256']}"]
        for k,v in a['outcome'].items():lines.append(f"  {k}: {v}")
        if d['profile']=='codata-metrology':
            lines.append('Source recheck: full official table not bundled or fetched here; exact retained numeric rows recomputed.')
        for h in d['source_history']:
            hreport=h['report'];hp=hreport['comparison_provenance'];lines.append(f"Source-version history: {hp['case']} — {hreport['classification']} ({h['sha256']})")
            if hp['case']=='ACTUAL_RETRIEVAL_RECORDED':lines.append(f"  Recorded retrievals: {hp['old_retrieved_utc']} and {hp['repeat_retrieved_utc']}; no fresh retrieval here.")
        lines += [f"Arithmetic limitation: {x}" for x in a['report'].get('limitations',[])]
        lines += [f"OPEN obligation: {x}" for x in r['obligations']]
        lines += [f"Limitation: {x}" for x in c['limitations']]
    return '\n'.join(lines)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--profile',choices=tuple(METHODS));parser.add_argument('--json',action='store_true');args=parser.parse_args()
    try:
        doc=snapshot()
        if args.profile:doc={**doc,'dossiers':[r for r in doc['dossiers'] if r['profile']==args.profile]}
        if args.json:sys.stdout.buffer.write(intake.encode(doc))
        else:print(render(doc),end='')
    except (ValueError,OSError,KeyError,TypeError) as exc:parser.exit(2,'Candidate evidence dossiers unavailable: '+str(exc)+'\n')


if __name__=='__main__':main()
