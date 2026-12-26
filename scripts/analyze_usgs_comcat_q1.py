#!/usr/bin/env python3
"""Exact descriptive depth summaries of one pinned USGS ComCat response."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import io
from pathlib import Path
import re
import sys
from inspect_evidence import ROOT, checked, read_local, read_json, require
import candidate_intake as intake

BASE='examples/usgs-comcat-q1/'
DESIGN='90521e41895515362f44f57ef5eeedbd19dad2820f7fbd6d6080c4add7ffb75c'
SOURCE='de8aefd0428ccfecf67fae5dd2a5ce835651406197c515d5be7f59a0bfe3b99e'
VERSION='6184643630b8a8075b0c62de6daf273239a389336ecdd5b7e41070668f0c81e0'
FIELDS='time,latitude,longitude,depth,mag,magType,nst,gap,dmin,rms,net,id,updated,place,type,horizontalError,depthError,magError,magNst,status,locationSource,magSource'.split(',')
START='2024-01-01T00:00:00Z';END='2024-03-31T23:59:59.999Z'
QUERY='https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime='+START+'&endtime='+END+'&minmagnitude=6&eventtype=earthquake&reviewstatus=reviewed&contributor=us&orderby=time-asc'
VERSION_URL='https://earthquake.usgs.gov/fdsnws/event/1/version'


def time_value(text):
    require(re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,3})?Z',text), 'invalid UTC timestamp')
    return datetime.fromisoformat(text.replace('Z','+00:00'))


def decimal_value(text):
    require(re.fullmatch(r'-?(?:0|[1-9][0-9]{0,3})(?:\.[0-9]{1,6})?',text), 'invalid fixed decimal value')
    return Decimal(text)


def parse(raw):
    reader=csv.reader(io.StringIO(raw.decode('utf-8'),newline=''),strict=True)
    require(next(reader,None)==FIELDS,'unexpected source header/units')
    lines=raw.splitlines(keepends=True)
    rows=[];ids=set();prior=None
    for n,vals in enumerate(reader,1):
        require(len(vals)==len(FIELDS) and n<len(lines), 'invalid CSV row width')
        d=dict(zip(FIELDS,vals,strict=True));event=d['id'];t=time_value(d['time'])
        require(re.fullmatch(r'us[a-z0-9]+',event) and event not in ids, 'invalid or duplicate event ID');ids.add(event)
        require(time_value(START)<=t<=time_value(END) and (prior is None or t>=prior),'event time outside ordered fixed UTC interval');prior=t
        require(d['type']=='earthquake' and d['status']=='reviewed' and all(d[k]=='us' for k in ('net','locationSource','magSource')),'event source/type/status outside fixed scope')
        mag=decimal_value(d['mag']);require(Decimal(6)<=mag<=Decimal(10) and d['magType'] in ('mb','mww'),'event magnitude/type outside fixed scope')
        depth=None if d['depth']=='' else decimal_value(d['depth'])
        require(depth is None or Decimal(-100)<=depth<=Decimal(1000),'depth outside documented query units/range')
        rows.append({'event_id':event,'time_utc':d['time'],'mag_type':d['magType'],'mag':mag,'depth_km':depth,'csv_line':n+1,'line_sha256':sha256(lines[n]).hexdigest()})
    require(len(lines)==len(rows)+1 and rows,'non-single-line or empty event data')
    return rows


def exact(d):
    return format(d.normalize(),'f')


def summarize(rows):
    strata=[]
    for kind in sorted({r['mag_type'] for r in rows}):
        events=[r for r in rows if r['mag_type']==kind];depth=sorted(e['depth_km'] for e in events if e['depth_km'] is not None)
        median=(depth[(len(depth)-1)//2]+depth[len(depth)//2])/2 if depth else None
        strata.append({'mag_type':kind,'event_rows':len(events),'depth_present':len(depth),'depth_missing':len(events)-len(depth),
                       'depth_min_km':exact(depth[0]) if depth else None,'depth_median_km':exact(median) if depth else None,'depth_max_km':exact(depth[-1]) if depth else None,
                       'magnitude_min':exact(min(e['mag'] for e in events)),'magnitude_max':exact(max(e['mag'] for e in events))})
    return {'event_rows':len(rows),'unique_event_ids':len({r['event_id'] for r in rows}),'first_time_utc':rows[0]['time_utc'],'last_time_utc':rows[-1]['time_utc'],'strata':strata}


def calculate(source=None):
    frozen=read_json(checked(ROOT,BASE+'frozen-expectations.json',DESIGN))
    require(frozen['source_sha256']==SOURCE and frozen['api_version_sha256']==VERSION, 'source/version pins disagree with frozen provenance')
    require(frozen['source_url']==QUERY and frozen['api_version_url']==VERSION_URL and frozen['start_utc']==START and frozen['end_utc']==END and frozen['min_reported_magnitude']=='6' and frozen['source_contributor']=='us' and frozen['depth_unit']=='km', 'query or unit scope disagrees with frozen provenance')
    raw=checked(ROOT,BASE+'source.csv',SOURCE) if source is None else read_local(source.parent,source.name)
    require(intake.digest(raw)==SOURCE==frozen['source_sha256'] and len(raw)==frozen['source_bytes'] and sha256(raw.splitlines(keepends=True)[0]).hexdigest()==frozen['header_sha256'],'source bytes/header differ')
    version=checked(ROOT,BASE+'api-version.txt',VERSION)
    require(intake.digest(version)==VERSION==frozen['api_version_sha256'] and version.decode()==frozen['api_version'],'API version bytes differ')
    rows=parse(raw);actual=summarize(rows)
    require(all(actual[k]==frozen[k] for k in actual),'independent frozen source summary differs')
    return {'format':'LIBRARY-USGS-COMCAT-DEPTH-SNAPSHOT/0.1','source_sha256':SOURCE,'source_bytes':len(raw),'frozen_expectations_sha256':DESIGN,
            'source_url':frozen['source_url'],'retrieved_utc':frozen['retrieved_utc'],'response_date_utc':frozen['response_date_utc'],
            'api_version':frozen['api_version'],'api_version_sha256':VERSION,'source_credit':frozen['source_credit'],
            'source_terms_url':frozen['source_terms_url'],'field_documentation_url':frozen['field_documentation_url'],
            'source_status':'reviewed','source_contributor':'us','depth_unit':'km','magnitude_threshold':'6','magnitude_types_kept_separate':True,
            'source_review_distinct_from_library_review':True,'candidate_review_status':'UNREVIEWED',
            **actual,'row_provenance':[{'event_id':r['event_id'],'csv_line':r['csv_line'],'line_sha256':r['line_sha256']} for r in rows],
            'catalog_completeness_established':False,'population_inference':False,'hazard_prediction':False,'causal_inference':False,
            'raw_measurement_replication':False,'license_independently_verified':False,'scientific_truth_established':False,'canonical_promotion_authorized':False,
            'limitations':['Only the exact historical returned USGS contributor snapshot; future catalog queries may change.',
                           'Reported hypocenter depths can have different reference surfaces or fixed estimates and uncertainty; not independently measured or uncertainty-propagated.',
                           'Magnitude methods differ and are not pooled or converted; mb is one observation only.',
                           'USGS source review status is not Library scientific review. No catalog completeness, hazard forecast, causal or population inference.']}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--source',type=Path);args=parser.parse_args()
    try:sys.stdout.buffer.write(intake.encode(calculate(args.source)))
    except (ValueError,OSError,TypeError,KeyError,csv.Error) as exc:parser.exit(2,'USGS catalog analysis rejected: '+str(exc)+'\n')


if __name__=='__main__':main()
