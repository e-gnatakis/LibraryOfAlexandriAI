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
