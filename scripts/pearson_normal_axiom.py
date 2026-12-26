#!/usr/bin/env python3
"""Bind a fixed normal Pearson synthetic result to exact archived native evidence.

The original #99 binary64 contract and historical EXP019 remain unchanged.
"""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
from inspect_evidence import ROOT, checked, read_json, require

DIR='experiments/exp019-pearson-axiom/'
FREEZE='3ddda5e98db7d66ad650e32555374c64139e7d1a77bc205a247d7876cfcb362f'

def represented(value):
    """Independent literal IEEE-754 sign/exponent/fraction decode, no float."""
    require(type(value) is str and len(value)==16 and value==value.lower(),'invalid binary64 literal')
    try:n=int(value,16)
    except ValueError:raise ValueError('invalid binary64 literal') from None
    require(0<=n<2**64 and f'{n:016x}'==value,'invalid binary64 literal')
    exponent=(n>>52)&2047;fraction=n&((1<<52)-1)
    require(exponent!=2047,'nonfinite source value')
    if exponent:
        mantissa=fraction+(1<<52);power=exponent-1023-52
    else:
        mantissa=fraction;power=-1074
    value=Fraction(mantissa<<power,1) if power>=0 else Fraction(mantissa,1<<-power)
    return -value if n>>63 else value

def centered_numerators(a,b):
    require(len(a)==len(b)==3,'fixed three-pair normal source differs')
    n=len(a)
    c=n*sum(x*y for x,y in zip(a,b,strict=True))-sum(a)*sum(b)
    vx=n*sum(x*x for x in a)-sum(a)**2;vy=n*sum(y*y for y in b)-sum(b)**2
    require(all(v.denominator==1 for v in (c,vx,vy)) and vx>0 and vy>0,'fixed integer centered numerators differ')
    return int(c),int(vx),int(vy)

def midpoint_margins(bits, ratio2):
    n=int(bits,16);exponent=(n>>52)&2047;m=(n&((1<<52)-1))+(1<<52)
    require(exponent==1022 and (1<<52)<m<(1<<53)-1,'outside selected interior normal binade')
    lo,hi=2*m-1,2*m+1;den=1<<54
    # In this fixed case both adjacent magnitudes lie inside the same binade.
    scaled=ratio2*den**2;require(scaled.denominator==1,'scaled square must be integer')
    return {'exponent_unbiased':-1,'significand':m,'midpoint_lower_numerator':lo,'midpoint_upper_numerator':hi,'midpoint_denominator':den,'scaled_square_numerator':int(scaled),'strict_lower_margin':int(scaled)-lo*lo,'strict_upper_margin':hi*hi-int(scaled)}

def source_mapping(frozen,source,result):
    cases={r['case_id']:r for r in source['cases']};results={r['case_id']:r for r in result['synthetic_vector_cases']}
    require(len(cases)==len(source['cases']) and len(results)==len(result['synthetic_vector_cases']),'duplicate original case')
    observed=[]
    for expected in frozen['cases'][:2]:
        key=expected['id'];src=cases[key];actual=results[key]
        a=[represented(v) for v in src['x_bits']];b=[represented(v) for v in src['y_bits']]
        c,vx,vy=centered_numerators(a,b);ratio=Fraction(c*c,vx*vy);bits=src['expected_bits']
        require((c,vx,vy,str(ratio),bits)==(expected['covariance_numerator'],expected['variance_x_numerator'],expected['variance_y_numerator'],expected['exact_r_squared'],expected['selected_bits']),'frozen source arithmetic differs')
        require(actual['expected_bits']==actual['actual_bits']==bits and actual['exact_covariance_sign']==(1 if c>0 else -1) and actual['exact_r_squared']==str(ratio) and actual['independent_exact_midpoint_certificate'] is True,'original observed contract result differs')
        require((int(bits,16)>>63)==(c<0),'source result sign differs')
        margins=midpoint_margins(bits,ratio)
        require(margins==frozen['normal_magnitude'] and margins['strict_lower_margin']>0 and margins['strict_upper_margin']>0,'strict original midpoint mapping differs')
        observed.append({**expected,'exact_input_x_bits':src['x_bits'],'exact_input_y_bits':src['y_bits'],'midpoint_margins':margins})
    e=frozen['cases'][2];require(e['based_on']==observed[0]['id'] and e['origin']=='SYNTHETIC_FALSE_ADJACENT_CONTROL','fixed control identity differs')
    require(int(e['selected_bits'],16)==int(observed[0]['selected_bits'],16)+1,'control not adjacent higher positive')
    c,vx,vy=e['covariance_numerator'],e['variance_x_numerator'],e['variance_y_numerator']
    require((c,vx,vy,e['exact_r_squared'])==(observed[0]['covariance_numerator'],observed[0]['variance_x_numerator'],observed[0]['variance_y_numerator'],observed[0]['exact_r_squared']),'control source differs')
    control=midpoint_margins(e['selected_bits'],Fraction(c*c,vx*vy))
    a=frozen['adjacent_higher_control'];require((control['significand'],control['strict_lower_margin'],control['strict_upper_margin'])==(a['magnitude_significand'],a['strict_lower_margin'],a['strict_upper_margin']) and control['strict_lower_margin']<0,'control midpoint mapping differs')
    return observed+[{**e,'exact_input_x_bits':observed[0]['exact_input_x_bits'],'exact_input_y_bits':observed[0]['exact_input_y_bits'],'midpoint_margins':control}]

def original():
    f=read_json(checked(ROOT,DIR+'frozen-mapping.json',FREEZE))
    require(f['format']=='LIBRARY-PEARSON-NORMAL-AXIOM-PREFREEZE/0.1','wrong frozen mapping profile')
    src,res=(read_json(checked(ROOT,f[key]['path'],f[key]['sha256'])) for key in ('source_frozen_cases','source_actual_result'))
    require(res['frozen_cases_sha256']==f['source_frozen_cases']['sha256'] and res['historical_raw_trace_reexecution_performed'] is False and res['historical_numerical_cause_established'] is False and res['canonical_promotion_authorized'] is False,'original contract scope differs')
    return f,source_mapping(f,src,res)

# These pins identify the adopted AXIOM #78 tree, not the Library producer.
AXIOM_COMMIT='f1cb8f3c49a111b9a2a037c9af8c3fca1598ef1e'
AXIOM_TREE='8ba1f0172859798c406b09c84466816c429af873'
MANIFEST='26ee7aebb41f63b490784eec73a3b663a5b7b01401f936ae942613736e05f7ab'
RATIONAL='finite-rational-assertion-0.1.schema.json'
INTERVAL='polynomial-nonnegativity-0.1.schema.json'
CERT='polynomial-nonnegativity-certificate-0.1.schema.json'

def digest(b):return sha256(b).hexdigest()
def encoded(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def pretty(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def rational(n,d=1):
    q=Fraction(n,d);return {'num':q.numerator,'den':q.denominator}

def expected_assertions(rows):
    a,b,wrong=rows
    out={}
    def variable(k,n):return {'name':k,'min':rational(n),'max':rational(n),'step':rational(1)}
    def finite(name,variables,assumptions,conclusion):
        return {'format':'AXIOM-FINITE-RATIONAL-ASSERTION/0.1','claim_id':name,'variables':variables,'assumptions':assumptions,'conclusion':conclusion}
    def positive(var):return {'op':'gt','terms':{var:rational(1)},'rhs':rational(0)}
    for row,name in ((a,'pearson-positive-sign'),(b,'pearson-negative-sign')):
        c,vx,vy=(row[k] for k in ('covariance_numerator','variance_x_numerator','variance_y_numerator'))
        out[name]=finite(name,[variable('C',c),variable('Vx',vx),variable('Vy',vy)],[positive('Vx'),positive('Vy')],{'op':'gt' if c>0 else 'lt','terms':{'C':rational(1)},'rhs':rational(0)})
    c,c2=a['covariance_numerator'],b['covariance_numerator'];v=a['variance_x_numerator']*a['variance_y_numerator']
    require(c*c==c2*c2 and v==b['variance_x_numerator']*b['variance_y_numerator'],'signed squares differ')
    ratio=Fraction(c*c,v);require(ratio==Fraction(3,4),'frozen square ratio differs')
    name='pearson-square-three-quarters'
    out[name]=finite(name,[variable('C_squared',c*c),variable('variance_product',v)],[],{'op':'eq','terms':{'C_squared':rational(1),'variance_product':rational(-ratio.numerator,ratio.denominator)},'rhs':rational(0)})
    def const(n):return {'op':'const','value':rational(n)}
    def add(*args):return {'op':'add','args':list(args)}
    def mul(*args):return {'op':'mul','args':list(args)}
    def power(base,n):return {'op':'pow','base':base,'exponent':n}
    def square_midpoint(z):
        high,low=divmod(z,1<<27);return power(add(mul(const(high),const(1<<27)),const(low)),2)
    scaled_sq=mul(const(3),const(4),power(const(1<<26),4))
    require(3*4*(1<<26)**4==a['midpoint_margins']['scaled_square_numerator'],'scaled square multiplication mismatch')
    for row,name,lower in ((a,'pearson-normal-lower',True),(a,'pearson-normal-upper',False),(wrong,'pearson-adjacent-higher-false-lower',True)):
        m=row['midpoint_margins'];s=square_midpoint(m['midpoint_lower_numerator'] if lower else m['midpoint_upper_numerator'])
        expr=add(scaled_sq,mul(const(-1),s),const(-1)) if lower else add(s,mul(const(-1),scaled_sq),const(-1))
        out[name]={'format':'AXIOM-POLYNOMIAL-NONNEGATIVITY/0.1','claim_id':name,'interval':{'lower':rational(0),'upper':rational(1)},'polynomial':expr,'variable':'t'}
    return out

def archive():
    m=read_json(checked(ROOT,DIR+'native-manifest.json',MANIFEST))
    require(m['format']=='LIBRARY-PEARSON-NORMAL-NATIVE-ARCHIVE/0.1' and m['axiom_commit']==AXIOM_COMMIT and m['axiom_tree']==AXIOM_TREE,'native source revision differs')
    require(set(m['schemas'])=={RATIONAL,INTERVAL,CERT} and set(m['upstream_source'])=={'library-frozen-cases.json','library-result.json'},'native schema/source inventory differs')
    raw={name:checked(ROOT,DIR+'native/'+name,r['sha256']) for name,r in m['artifacts'].items()}
    return m,raw

def inspect():
    f,rows=original();m,raw=archive();expected=expected_assertions(rows)
    design=read_json(raw['frozen-proof-design.json'])
    require(design['library_commit']==f['library_source_commit'] and design['frozen_input_sha256']==f['source_frozen_cases']['sha256'] and design['actual_result_sha256']==f['source_actual_result']['sha256'],'upstream frozen design source differs')
    for row in rows[:2]:
        d=design['source_cases'][row['id']]
        require((d['C'],d['Vx'],d['Vy'],d['r_squared'],d['actual_bits'],d['M'])==(row['covariance_numerator'],row['variance_x_numerator'],row['variance_y_numerator'],row['exact_r_squared'],row['selected_bits'],row['midpoint_margins']['significand']),'native design numeric binding differs')
    require(design['adjacent_higher_bits']==rows[2]['selected_bits'],'upstream synthetic control differs')
    plan=f['planned_native_claims'];require([d['claim_id'] for d in design['assertions']]==[r['id'] for r in plan],'native case order differs')
    schema={k:v['sha256'] for k,v in m['schemas'].items()};archive_rows=[]
    names={'frozen-proof-design.json'}
    for local,native in zip(plan,design['assertions'],strict=True):
        name=local['id'];a=name+'-assertion.json';r=name+'-report.json';names|={a,r};require(raw[a]==encoded(expected[name]),'native source-derived assertion differs: '+name)
        require(native['assertion_sha256']==digest(raw[a]) and native['expected_status']==local['expected_status'],'native design assertion/status differs')
        result=read_json(raw[r])
        require(result['canonical_promotion_authorized'] is False and result['producer_authenticated'] is False and result['assertion_sha256']==digest(raw[a]),'native report authority/identity differs')
        entry={'id':name,'origin':'SYNTHETIC_FALSE_ADJACENT_CONTROL' if local['expected_status']=='REJECTED' else 'OBSERVED_SYNTHETIC_CONTRACT_RESULT','assertion':a,'assertion_sha256':digest(raw[a]),'report':r,'report_sha256':digest(raw[r]),'status':local['expected_status'],'method':local['method']}
        if local['method']=='finite-rational':
            require(result['format']=='AXIOM-FINITE-RATIONAL-RESULT/0.1' and result['claim_id']==name and result['status']=='ACCEPTED' and result['schema_sha256']==schema[RATIONAL] and result['counts']=={'domain':1,'applicable':1,'satisfying':1,'violating':0} and result['formal_assertion_established'] is True and result['counterexample'] is None and result['truth_established'] is False,'finite native report differs')
        else:
            c=name+'-certificate.json';names.add(c);cert=read_json(raw[c]);margin=local['exact_integer_margin_minus_one'];interval=expected[name]['interval'];term=[rational(margin)]
            require(margin==native['strict_integer_margin'] and design['margins_after_subtract_one'][name]==margin and native['certificate_sha256']==digest(raw[c]),'native design certificate differs')
            planned={'format':'AXIOM-NONNEGATIVITY-CERTIFICATE/0.1','claim_id':name,'variable':'t','interval':interval,'status':local['expected_status'],'assertion_sha256':digest(raw[a]),'assertion_schema_sha256':schema[INTERVAL],'certificate_schema_sha256':schema[CERT],'root_bernstein_coefficients':term,'leaves':[{'lower':rational(0),'upper':rational(1),'depth':0,'coefficients':term}] if margin>=0 else None,'counterexample':None if margin>=0 else {'assignment':{'t':rational(0)},'value':rational(margin)}}
            require(cert==planned and raw[c]==encoded(planned),'source-derived independent constant certificate differs')
            require(result['format']=='AXIOM-NONNEGATIVITY-CERTIFICATE-VERIFICATION/0.1' and result['status']=='CERTIFICATE_VALID' and result['verified_outcome']==local['expected_status'] and result['certificate_sha256']==digest(raw[c]) and result['assertion_schema_sha256']==schema[INTERVAL] and result['certificate_schema_sha256']==schema[CERT] and result['scientific_truth_established'] is False and result['nonnegativity_established']==(margin>=0),'native certificate verification report differs')
            entry.update(certificate=c,certificate_sha256=digest(raw[c]),exact_integer_margin_minus_one=margin,witness=cert['counterexample'])
        archive_rows.append(entry)
    require(names==set(raw),'native archive contains unsupported/missing artifact')
    return {'format':'LIBRARY-PEARSON-NORMAL-AXIOM-ASSOCIATION/0.1','library_source_commit':f['library_source_commit'],'frozen_mapping_sha256':FREEZE,'native_manifest_sha256':MANIFEST,'axiom_commit':AXIOM_COMMIT,'axiom_tree':AXIOM_TREE,'source_frozen_cases':f['source_frozen_cases'],'source_actual_result':f['source_actual_result'],'source_cases':rows,'native_cases':archive_rows,'actual_backend_recheck_performed_by_export':False,'historical_raw_trace_reexecution_performed':False,'historical_numerical_cause_established':False,'general_rounding_verification_established':False,'scientific_truth_established':False,'canonical_promotion_authorized':False,'source_authenticated':False,'limitations':f['limits']}

def clean(path):
    import subprocess
    path=path.resolve()
    def git(*args):return subprocess.check_output(['git','-C',str(path),*args],text=True,timeout=20).strip()
    require(path.is_dir() and git('rev-parse','HEAD')==AXIOM_COMMIT and git('rev-parse','HEAD^{tree}')==AXIOM_TREE and not git('status','--porcelain'),'expected clean exact AXIOM #78 backend')
    return path

def verify(path):
    import sys
    association=inspect();m,raw=archive();path=clean(path)
    f,_=original()
    for upstream,key in (('library-frozen-cases.json','source_frozen_cases'),('library-result.json','source_actual_result')):
        pinned=m['upstream_source'][upstream];require(pinned['sha256']==f[key]['sha256'] and checked(path,pinned['path'],pinned['sha256'])==checked(ROOT,f[key]['path'],f[key]['sha256']),'original exact upstream source bytes differ')
    for name,p in m['artifacts'].items():require(raw[name]==checked(path,p['path'],p['sha256']),'native archived bytes differ from stable AXIOM')
    schemas={name:checked(path,p['path'],p['sha256']) for name,p in m['schemas'].items()}
    sys.path.insert(0,str(path/'src'))
    from axiom import rational_check, bernstein_certificate
    for module in (rational_check,bernstein_certificate):require(Path(module.__file__).resolve().is_relative_to(path/'src'),'unexpected backend source')
    def finite(a,expect):return rational_check.check_assertion_bytes(a,digest(a),expect,schema_raw=schemas[RATIONAL])
    def certificate(a,c):return bernstein_certificate.certificate_verification_report(a,schemas[INTERVAL],c,schemas[CERT],digest(a),digest(schemas[INTERVAL]),digest(schemas[CERT]),digest(c))
    actual=[]
    for row in association['native_cases']:
        a=raw[row['assertion']]
        result=finite(a,row['status']) if row['method']=='finite-rational' else certificate(a,raw[row['certificate']])
        require(encoded(result)==raw[row['report']],'actual native AXIOM report bytes differ')
        actual.append({'id':row['id'],'status':row['status'],'actual_native_recheck_matches_archived':True,'report_sha256':row['report_sha256']})
    negatives=[]
    def reject(label,fn,*args):
        try:fn(*args)
        except ValueError:negatives.append(label)
        else:raise ValueError('native verifier accepted invalid control: '+label)
    a=raw['pearson-positive-sign-assertion.json'];d=read_json(a);d['variables'][0]['min']=rational(-3);d['variables'][0]['max']=rational(-3)
    reject('repinned wrong covariance sign',finite,encoded(d),'ACCEPTED')
    a=raw['pearson-normal-lower-assertion.json'];c=read_json(raw['pearson-normal-lower-certificate.json']);c['root_bernstein_coefficients']=[rational(1)];c['leaves'][0]['coefficients']=[rational(1)]
    reject('repinned forged constant coefficient',certificate,a,encoded(c))
    a=raw['pearson-adjacent-higher-false-lower-assertion.json'];c=read_json(raw['pearson-adjacent-higher-false-lower-certificate.json']);c['counterexample']['value']=rational(-1)
    reject('repinned false adjacent witness',certificate,a,encoded(c))
    clean(path)
    return {**association,'actual_backend_recheck_performed':True,'actual_rechecks':actual,'actual_invalid_controls_rejected':negatives}

def main():
    import argparse,sys,subprocess
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='action',required=True);sub.add_parser('export');v=sub.add_parser('verify');v.add_argument('--axiom-source',type=Path,required=True);args=parser.parse_args()
    try:sys.stdout.buffer.write(pretty(inspect() if args.action=='export' else verify(args.axiom_source)))
    except (ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError) as exc:parser.exit(2,'Pearson normal association rejected: '+str(exc)+'\n')
if __name__=='__main__':main()
