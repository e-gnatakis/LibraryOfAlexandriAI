#!/usr/bin/env python3
"""Exact rounding consistency of three published CODATA numbers, not uncertainty inference."""
import argparse,json,sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from inspect_evidence import ROOT,checked,read_json,read_local,require
import candidate_intake as intake
BASE="examples/codata-metrology/"
VALUES="8bb36d6700acd5150bd36750b10b2a6a698b8e2af27993c5fb57471fabeeca1a"
EXPECTED="1c61237f4af014dc34a8d1fabdf92340dcee9f6630e90aacac481d85a6fa5625"
def facts():return read_json(checked(ROOT,BASE+"source-values.json",VALUES))
def verify_source(path):
    d=facts();raw=read_local(path.parent,path.name)
    require(len(raw)==d["source_bytes"] and intake.digest(raw)==d["source_sha256"],"official source bytes differ")
    lines=raw.splitlines(keepends=True)
    require(len(lines)==d["source_lines"] and intake.digest(lines[d["edition_line"]-1])==d["edition_line_sha256"]
            and lines[d["edition_line"]-1].decode().strip()==d["edition"],"source edition differs")
    for row in d["rows"]:
        line=lines[row["line"]-1];require(intake.digest(line)==row["line_sha256"],"source row digest differs")
        s=line.decode().rstrip("\r\n");value=Decimal(s[60:85].replace(" ",""));unc=Decimal(s[85:110].replace(" ",""))
        require(s[:60].strip()==row["quantity"] and value==Decimal(row["value"]) and unc==Decimal(row["standard_uncertainty"])
           and (s[110:].strip() or "1")==row["unit"] and Decimal(1).scaleb(value.as_tuple().exponent)==Decimal(row["last_printed_unit"]),"source numeric row differs")
    return {"status":"MATCHES_PINNED_OFFICIAL_SOURCE_ROWS","source_sha256":d["source_sha256"],"rows_checked":3,"scientific_truth_established":False}
def calculate():
    d=facts();gold=read_json(checked(ROOT,BASE+"frozen-expectations.json",EXPECTED));e,p,r=d["rows"]
    require([x["quantity"] for x in d["rows"]]==["electron mass","proton mass","proton-electron mass ratio"] and [x["unit"] for x in d["rows"]]==["kg","kg","1"],"quantity or unit scope differs")
    def bounds(row,value=None):
        center=Fraction(Decimal(value if value is not None else row["value"]))
        step=Fraction(Decimal(row["last_printed_unit"]));return (center-step/2,center+step/2)
    el,eh=bounds(e);pl,ph=bounds(p);rl,rh=bounds(r)
    require(el>0 and pl>0,"positive mass required")
    lo,hi=pl/eh,ph/el;center=Fraction(Decimal(p["value"]))/Fraction(Decimal(e["value"]))
    diff=center-Fraction(Decimal(r["value"]));nl,nh=bounds(r,gold["negative_control_ratio"])
    # Independent cross-product predicates for rational interval overlap.
    def le(a,b):return a.numerator*b.denominator<=b.numerator*a.denominator
    def overlap(a,b,c,d):return le(a,d) and le(c,b)
    actual={"central_ratio":str(center),"central_minus_reported":str(diff),"mass_ratio_interval":[str(lo),str(hi)],
            "reported_ratio_interval":[str(rl),str(rh)],"expected_overlap":overlap(lo,hi,rl,rh),
            "negative_control_ratio":gold["negative_control_ratio"],"negative_control_interval":[str(nl),str(nh)],"expected_negative_overlap":overlap(lo,hi,nl,nh)}
    require(all(gold[k]==v for k,v in actual.items()),"pre-frozen independent rounding oracle differs")
    return {"format":"LIBRARY-CODATA-ROUNDING-CONSISTENCY/0.1","source_values_sha256":VALUES,"source_sha256":d["source_sha256"],
        "frozen_expectations_sha256":EXPECTED,"published_rows":d["rows"],"exact_arithmetic":actual,
        "rounding_consistency":"OVERLAP","negative_control":"DISJOINT","measurement_uncertainty_propagated":False,"correlation_used":False,
        "raw_measurement_replication":False,"source_file_rechecked_by_export":False,"scientific_truth_established":False,
        "canonical_promotion_authorized":False,"candidate_review_status":"UNREVIEWED",
        "limitations":["Closed half-last-printed-unit intervals are rounding bounds, not standard uncertainty or confidence intervals.",
            "The 2022 CODATA values are a correlated least-squares adjustment; no independent uncertainty propagation or new measurement.",
            "Overlap is numerical display consistency only; disjoint altered value is a synthetic negative control.",
            "Source compilation terms not adjudicated; only three numeric factual rows retained."]}
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="action",required=True)
    sub.add_parser("export");v=sub.add_parser("verify-source");v.add_argument("--source-file",required=True,type=Path)
    args=parser.parse_args()
    try:
        result=calculate() if args.action=="export" else {"source_recheck":verify_source(args.source_file),"calculation":calculate()}
        sys.stdout.buffer.write(intake.encode(result))
    except (OSError,ValueError,TypeError,KeyError) as exc:parser.exit(2,"CODATA metrology rejected: "+str(exc)+"\n")
if __name__=="__main__":main()
