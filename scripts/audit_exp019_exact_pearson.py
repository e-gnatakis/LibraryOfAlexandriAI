#!/usr/bin/env python3
"""Replay frozen synthetic Pearson contract with independent exact midpoint oracle."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from math import copysign, inf, isfinite, isnan, nextafter
from pathlib import Path
import struct
import sys
from exp019_exact_pearson import exact_pearson_binary64, _round_pearson
from exp019_deterministic_correlation import pearson_correlation_fsum

ROOT=Path(__file__).resolve().parents[1]
FROZEN=ROOT/'experiments/exp019-pearson-contract/frozen-cases.json'
PIN='840fffbef10f02a60a661eacdf92609c6f0dbbc4a95bb64b236ce44e77ff4697'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):return sha256(raw).hexdigest()


def decode_bits(value):
    require(type(value) is str and len(value)==16,'invalid frozen bit string')
    b=bytes.fromhex(value);require(len(b)==8,'invalid frozen binary64')
    return struct.unpack('>d',b)[0]


def bits(value):return None if value is None else struct.pack('>d',value).hex()


def independent_ratio(first,second):
    """Independent Fraction centered sums, not the kernel's integer raw sums."""
    x,y=list(map(Fraction,first)),list(map(Fraction,second))
    mx,my=sum(x)/len(x),sum(y)/len(y)
    dx,dy=[a-mx for a in x],[b-my for b in y]
    xx,yy=sum(a*a for a in dx),sum(b*b for b in dy)
    if not xx or not yy:return None
    xy=sum(a*b for a,b in zip(dx,dy,strict=True))
    return (-1 if xy<0 else 1 if xy>0 else 0,xy*xy/(xx*yy))


def certify_midpoint(result, expected):
    """Independent exact rounding interval certificate via adjacent floats.

    Check midpoint boundaries of the returned representable against exact
    squared mathematical magnitude. At equality the result's low bit must be
    even. Check sign separately, including underflow-to-zero.
    """
    if expected is None:return result is None
    if type(result) is not float or not isfinite(result) or abs(result)>1:return False
    sign, ratio2=expected
    if sign==0:return bits(result)=='0000000000000000'
    if copysign(1.,result)!=sign:return False
    mag=abs(result);q=Fraction(mag);up=Fraction(nextafter(mag,inf));upper=(q+up)/2
    even=(int(bits(mag),16)&1)==0
    if ratio2>upper*upper or (ratio2==upper*upper and not even):return False
    if mag:
        low=Fraction(nextafter(mag,0.));lower=(low+q)/2
        if ratio2<lower*lower or (ratio2==lower*lower and not even):return False
    return True


def legacy(x,y):
    try:
        r=pearson_correlation_fsum(x,y)
        return 'NaN' if r is not None and isnan(r) else bits(r)
    except (ValueError,OverflowError,ZeroDivisionError) as exc:
        return type(exc).__name__


def report():
    raw=FROZEN.read_bytes();require(digest(raw)==PIN,'frozen examples pin differs');f=json.loads(raw)
    require(f['format']=='EXP019-EXACT-PEARSON-PREFREEZE/0.1','unknown frozen profile')
    require(digest((ROOT/'scripts/exp019_deterministic_correlation.py').read_bytes())==f['historical_fsum_source_sha256'],'historical fsum source changed')
    require(digest((ROOT/'experiments/exp019-replay/followup-archive-audit.json').read_bytes())==f['historical_archive_audit_sha256'],'historical audit changed')
    rows=[]
    for row in f['cases']:
        x,y=[decode_bits(v) for v in row['x_bits']],[decode_bits(v) for v in row['y_bits']]
        # Derive exact expected correlation before invoking the candidate.
        ref=independent_ratio(x,y)
        expected=None if row['expected_bits'] is None else decode_bits(row['expected_bits'])
        require(certify_midpoint(expected,ref),'frozen expected value fails independent exact midpoint certificate')
        actual=exact_pearson_binary64(x,y)
        require(bits(actual)==row['expected_bits'] and certify_midpoint(actual,ref),'exact contract differs: '+row['case_id'])
        result={'case_id':row['case_id'],'expected_bits':row['expected_bits'],'actual_bits':bits(actual),'independent_exact_midpoint_certificate':True,'exact_r_squared':None if ref is None else str(ref[1]),'exact_covariance_sign':None if ref is None else ref[0]}
        if 'observed_legacy_fsum' in row:
            observed=legacy(x,y);require(observed==row['observed_legacy_fsum'],'legacy synthetic observation differs')
            result['actual_legacy_fsum']=observed
        rows.append(result)
    boundaries=[]
    for row in f['rounding_boundaries']:
        a,b=Fraction(decode_bits(row['lower_bits'])),Fraction(decode_bits(row['upper_bits']))
        require(bits(nextafter(float(a),inf))==row['upper_bits'],'frozen boundaries not adjacent')
        m=(a+b)/2;delta=(b-a)/4
        results={}
        for label,target,expected in [('below',m-delta,row['below_midpoint']),('tie',m,row['exact_midpoint_ties_even']),('above',m+delta,row['above_midpoint'])]:
            got=_round_pearson(target.numerator,target.denominator**2)
            require(bits(got)==expected and certify_midpoint(got,(1,target**2)),'exact rounding boundary differs')
            negative=_round_pearson(-target.numerator,target.denominator**2)
            require(certify_midpoint(negative,(-1,target**2)) and (int(bits(negative),16)^int(bits(got),16))==1<<63,'negative rounding boundary differs')
            results[label]={'positive_bits':bits(got),'negative_bits':bits(negative),'independent_exact_midpoint_certificate':True}
        boundaries.append({'lower_bits':row['lower_bits'],'upper_bits':row['upper_bits'],'results':results})
    a=[1.,2.,3.]
    invalid=[('different lengths',a,a[:-1]),('fewer than three',a[:-1],a[:-1]),('more than 1024',[1.]*1025,[2.]*1025),('non-float value',[1,2.,3.],a),('NaN',[float('nan'),2.,3.],a),('positive infinity',[float('inf'),2.,3.],a),('negative infinity',[float('-inf'),2.,3.],a),('non-list/tuple input',iter(a),a)]
    require([label for label,_,_ in invalid]==f['invalid_controls'],'invalid control design differs')
    rejected=[]
    for label,x,y in invalid:
        try:exact_pearson_binary64(x,y)
        except ValueError:rejected.append(label)
        else:raise ValueError('invalid input accepted: '+label)
    return {'format':'EXP019-EXACT-PEARSON-CONTRACT/0.1','frozen_cases_sha256':PIN,'historical_fsum_source_unchanged':True,'historical_archive_audit_unchanged':True,'synthetic_vector_cases':rows,'exact_rounding_boundaries':boundaries,'invalid_controls_rejected':rejected,'historical_raw_trace_reexecution_performed':False,'historical_numerical_cause_established':False,'historical_statistic_replaced':False,'canonical_promotion_authorized':False,'scientific_truth_established':False}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.parse_args()
    try:sys.stdout.buffer.write((json.dumps(report(),sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
    except (ValueError,OSError,KeyError,TypeError) as exc:parser.exit(2,'Exact Pearson contract rejected: '+str(exc)+'\n')
if __name__=='__main__':main()
