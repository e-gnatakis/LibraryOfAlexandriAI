#!/usr/bin/env python3
"""Compare caller-pinned USGS catalog snapshots without fetching or replacing data."""
import argparse
import csv
import io
from pathlib import Path
import re
import sys
from inspect_evidence import ROOT, checked, read_local, read_json, require
import candidate_intake as intake
import analyze_usgs_comcat_q1 as usgs

BASE='examples/usgs-comcat-drift/'
MANIFEST='7e385a0e909a390e1303be24841288be8012fea77863a85ed0769b6cbe91069b'
MAX_BYTES=2*1024*1024


def decode_snapshot(raw):
    require(len(raw)<=MAX_BYTES,'snapshot exceeds 2 MiB')
    reader=csv.reader(io.StringIO(raw.decode('utf-8'),newline=''),strict=True)
    require(next(reader,None)==usgs.FIELDS,'unexpected source header/units')
    records=list(reader);lines=raw.splitlines(keepends=True)
    require(len(records)<=20000 and len(lines)==len(records)+1,'unsupported row count or multiline CSV')
    require(all(len(r)==len(usgs.FIELDS) for r in records),'invalid row width')
    docs=[dict(zip(usgs.FIELDS,row,strict=True)) for row in records]
    intake.safe_text(docs)
    # Use the exact historical profile validator on deterministic time ordering;
    # the original row order and bytes remain separate comparison evidence.
    if records:
        ordered=sorted(records,key=lambda r:usgs.time_value(r[0]));stream=io.StringIO(newline='')
        writer=csv.writer(stream,lineterminator='\n');writer.writerow(usgs.FIELDS);writer.writerows(ordered)
        usgs.parse(stream.getvalue().encode('utf-8'))
    ids=[d['id'] for d in docs]
    require(len(ids)==len(set(ids)),'duplicate event ID')
    return {'order':ids,'records':dict(zip(ids,docs,strict=True)),'lines':dict(zip(ids,lines[1:],strict=True)),
            'header':lines[0], 'time_ordered':all(usgs.time_value(a['time'])<=usgs.time_value(b['time']) for a,b in zip(docs,docs[1:]))}


def compare(alternate, alternate_pin, query_url, api_version):
    require(re.fullmatch(r'[0-9a-f]{64}',alternate_pin) is not None,'invalid alternate digest')
    require(intake.digest(alternate)==alternate_pin,'alternate digest mismatch')
    require(query_url==usgs.QUERY and api_version=='2.9.0','declared query or version outside fixed profile')
    # Revalidate base source against the independent frozen #87 manifest.
    usgs.calculate();before=checked(ROOT,usgs.BASE+'source.csv',usgs.SOURCE)
    old=decode_snapshot(before);new=decode_snapshot(alternate);a,b=old['records'],new['records']
    added=sorted(set(b)-set(a));removed=sorted(set(a)-set(b));changes=[]
    for event_id in sorted(set(a)&set(b)):
        fields=[{'field':k,'old':a[event_id][k],'new':b[event_id][k]} for k in sorted(usgs.FIELDS) if a[event_id][k]!=b[event_id][k]]
        if fields:changes.append({'event_id':event_id,'fields':fields})
    order_changed=old['order']!=new['order']
    if before==alternate:kind='SAME_BYTES'
    elif added or removed or changes:kind='RECORDS_CHANGED'
    elif order_changed and old['header']==new['header'] and old['lines']==new['lines']:kind='REORDERED_IDENTICAL_ROWS'
    else:kind='SERIALIZATION_ONLY'
    return {'format':'LIBRARY-USGS-COMCAT-SNAPSHOT-DIFF/0.1','classification':kind,'declared_query_url':query_url,'declared_api_version':api_version,
            'old_source_sha256':usgs.SOURCE,'alternate_source_sha256':alternate_pin,'old_event_rows':len(a),'alternate_event_rows':len(b),
            'row_order_changed':order_changed,'alternate_time_ordered':new['time_ordered'],'added_ids':added,'removed_ids':removed,'changed_fields':changes,
            'caller_source_authenticated':False,'scientific_review_performed':False,'canonical_promotion_authorized':False,'registry_mutated':False,'network_used':False,
            'limitations':['Comparison of exact displayed CSV field strings under one declared query profile; no inferred origin, event merger or changes to physical events.',
                           'Added/removed IDs mean rows in these two snapshots only, not appearance/disappearance of earthquakes.',
                           'No catalog completeness, hazard forecast, causal inference, uncertainty propagation or independent scientific review.']}


def archived(case):
    d=read_json(checked(ROOT,BASE+'frozen-expectations.json',MANIFEST));require(d['query_url']==usgs.QUERY and d['api_version']=='2.9.0' and d['old_source_sha256']==usgs.SOURCE and d['api_version_sha256']==usgs.VERSION,'frozen drift profile differs')
    if case=='actual-repeat':
        expected=d['actual_repeat'];require(expected['source_sha256']==usgs.SOURCE,'recorded repeat was not byte identical')
        raw=checked(ROOT,usgs.BASE+'source.csv',expected['source_sha256']);require(len(raw)==expected['source_bytes'],'repeat byte length differs')
        provenance={'case':'ACTUAL_RETRIEVAL_RECORDED','old_retrieved_utc':d['old_retrieved_utc'],'repeat_retrieved_utc':expected['retrieved_utc'],'repeat_response_date_utc':expected['response_date_utc'],
                    'note':'Original and repeat CSV bytes were compared at recorded retrieval; identical content stored once. This offline replay is not a new fetch.'}
    else:
        expected=d[case.replace('-','_')];raw=checked(ROOT,BASE+case+'.csv',expected['source_sha256']);provenance={'case':'SYNTHETIC_TEST_ONLY','note':'Deliberately modified local bytes, not an actual catalog revision.'}
    result=compare(raw,expected['source_sha256'],d['query_url'],d['api_version'])
    require(all(result[k]==expected[k] for k in ('classification','added_ids','removed_ids','changed_fields')),'frozen comparison oracle differs')
    return {**result,'comparison_provenance':provenance,'frozen_expectations_sha256':MANIFEST}


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    a=sub.add_parser('archived');a.add_argument('--case',choices=('actual-repeat','synthetic-reordered','synthetic-drift'),required=True)
    c=sub.add_parser('compare');c.add_argument('--alternate',required=True,type=Path);c.add_argument('--alternate-sha256',required=True);c.add_argument('--query-url',required=True);c.add_argument('--api-version',required=True)
    args=p.parse_args()
    try:
        if args.mode=='archived':result=archived(args.case)
        else:
            raw=read_local(args.alternate.parent,args.alternate.name);result=compare(raw,args.alternate_sha256,args.query_url,args.api_version)
            result={**result,'comparison_provenance':{'case':'CALLER_SUPPLIED_UNAUTHENTICATED','note':'Caller-declared query/version and digest; not independently retrieved or authenticated.'}}
        sys.stdout.buffer.write(intake.encode(result))
    except (ValueError,OSError,TypeError,KeyError,csv.Error) as exc:p.exit(2,'USGS snapshot comparison rejected: '+str(exc)+'\n')


if __name__=='__main__':main()
