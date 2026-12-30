"""Opt-in byte-pinned inspection of one external AXIOM Carcara plan/report pair.
No filesystem, network, backend execution, or admission to canonical records.
"""
import hashlib,json,re

PLAN='AXIOM-CARCARA-LOCAL-PLAN/0.1'
REPORT='AXIOM-CARCARA-LOCAL-REPORT/0.1'
VIEW='LIBRARY-EXTERNAL-CARCARA-REPORT-INSPECTION/0.1'
METHOD='check-carcara-1.2.0-linux-amd64'
EXECUTABLE='37fa4204911ea77c9a450fd4585cf9c434fc479b4b7cb572fae496102e6c9773'
VERDICTS={'VALID','INVALID','HOLEY','INCONCLUSIVE'}
ROLES={'executable','problem','proof'}
AUTHORITY={'scientific_truth_established','producer_authenticated','canonical_promotion_authorized','source_authenticated'}
FIELDS={'format','plan_id','plan_sha256','method','artifact_sha256','expected_verdict','checker_verdict','checker_accepted','expectation_matched','returncode','stdout_sha256'}|AUTHORITY

def require(ok,code):
    if not ok: raise ValueError(code)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def valid_pin(value):return type(value) is str and re.fullmatch('[a-f0-9]{64}',value) is not None

def pinned(raw,expected,limit):
    require(type(raw) is bytes and 0<len(raw)<=limit,'INPUT_SIZE')
    require(valid_pin(expected) and digest(raw)==expected,'INDEPENDENT_PIN_MISMATCH')

def unique(items):
    d=dict(items);require(len(d)==len(items),'DUPLICATE_MEMBER');return d

def reject_number(_):raise ValueError('NONINTEGER_NUMBER')

def load(raw):
    try:return json.loads(raw.decode('utf-8'),object_pairs_hook=unique,parse_float=reject_number,parse_constant=reject_number)
    except (UnicodeError,RecursionError,ValueError):raise ValueError('INVALID_JSON') from None

def closed(d,keys,code):require(type(d) is dict and set(d)==keys,code)

def inspect(plan_raw,plan_sha256,report_raw,report_sha256):
    """Returns a *reported* disposition, never a checker verdict of our own."""
    # Both independent pins must match before either artifact is interpreted.
    pinned(plan_raw,plan_sha256,4096);pinned(report_raw,report_sha256,8192)
    p=load(plan_raw);r=load(report_raw)
    closed(p,{'format','plan_id','method','expected_verdict','artifacts'},'PLAN_FIELDS')
    require(p['format']==PLAN and p['method']==METHOD,'PLAN_PROFILE')
    require(type(p['plan_id']) is str and re.fullmatch('[A-Za-z0-9][A-Za-z0-9._:-]{0,127}',p['plan_id']) is not None,'PLAN_ID')
    require(type(p['expected_verdict']) is str and p['expected_verdict'] in VERDICTS,'EXPECTED_VERDICT')
    closed(p['artifacts'],ROLES,'PLAN_ROLES');pins={}
    for role in ROLES:
        x=p['artifacts'][role];closed(x,{'path','sha256'},'ARTIFACT_FIELDS')
        path=x['path'];require(type(path) is str and 0<len(path)<=512 and all(ord(c)>=32 and ord(c)!=127 and not 0xD800<=ord(c)<=0xDFFF for c in path),'ARTIFACT_PATH')
        require(all(part not in ('','.','..') and '\\' not in part and ':' not in part for part in path.split('/')),'ARTIFACT_PATH')
        require(valid_pin(x['sha256']),'ARTIFACT_DIGEST');pins[role]=x['sha256']
    require(pins['executable']==EXECUTABLE,'UNSUPPORTED_EXECUTABLE')
    closed(r,FIELDS,'REPORT_FIELDS')
    # Reports emitted by this exact AXIOM revision use canonical JSON plus newline.
    require(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'==report_raw,'REPORT_ENCODING')
    require(r['format']==REPORT and r['method']==METHOD,'REPORT_PROFILE')
    require(r['plan_id']==p['plan_id'] and r['plan_sha256']==plan_sha256 and r['expected_verdict']==p['expected_verdict'],'PLAN_BINDING')
    require(r['artifact_sha256']==pins,'ARTIFACT_BINDING')
    require(all(r[k] is False for k in AUTHORITY),'AUTHORITY_FLAGS')
    verdict=r['checker_verdict'];require(type(verdict) is str and verdict in VERDICTS,'REPORTED_VERDICT')
    require(r['checker_accepted'] is (verdict=='VALID') and r['expectation_matched'] is (verdict==p['expected_verdict']),'VERDICT_CONSISTENCY')
    code,out=r['returncode'],r['stdout_sha256']
    if verdict!='INCONCLUSIVE':
        require(type(code) is int and code==(1 if verdict=='INVALID' else 0),'EXIT_CONSISTENCY')
        require(out==digest((verdict.lower()+'\n').encode()),'STDOUT_CONSISTENCY')
    else:
        require((code is None and out is None) or (type(code) is int and -(2**31)<=code<2**31 and valid_pin(out)),'INCONCLUSIVE_FIELDS')
        # INVALID ignores stderr. The report cannot infer stderr-dependent VALID/HOLEY.
        require(not (type(code) is int and code==1 and out==digest(b'invalid\n')),'INCONCLUSIVE_CONSISTENCY')
    return {'format':VIEW,'status':'REPORTED_FIELDS_CONSISTENT','plan_sha256':plan_sha256,'report_sha256':report_sha256,'plan_id':p['plan_id'],'artifact_sha256':pins,'reported_checker_verdict':verdict,'reported_checker_accepted':r['checker_accepted'],'reported_expectation_matched':r['expectation_matched'],'artifact_bytes_rechecked':False,'backend_execution_performed':False,'stderr_available':False,'source_authenticated':False,'producer_authenticated':False,'scientific_truth_established':False,'canonical_promotion_authorized':False}
