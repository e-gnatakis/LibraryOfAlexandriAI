#!/usr/bin/env python3
"""Exact observed species flipper-length sample contrasts; no population inference."""
import argparse
import csv
from fractions import Fraction
import io
from pathlib import Path
import re
import sys
from inspect_evidence import ROOT, checked, read_local, read_json, require
import candidate_intake as intake
from analyze_palmer_penguin_mass import FIELDS, SPECIES, SOURCE_PIN, LICENSE_PIN

BASE = 'examples/palmer-flipper/'
DATA = 'data/palmer-penguins/'
DESIGN = 'ff88f141663947a8bb549a801f6a2ae9a99668eece5d3f5368c3595665e88010'
SOURCE_COMMIT = '8957207b78d6ccd1b4654a9dd9c9041b657478ab'
COLUMN = 'Flipper Length (mm)'


def parse(raw):
    reader = csv.reader(io.StringIO(raw.decode('utf-8'), newline=''), strict=True)
    require(next(reader, None) == FIELDS, 'unexpected CSV header or selected unit')
    seen, seen_individual, rows = set(), set(), []
    for vals in reader:
        require(len(vals) == len(FIELDS), 'malformed row width')
        d = dict(zip(FIELDS, vals, strict=True))
        study, sample, species, individual = (d[k] for k in ('studyName','Sample Number','Species','Individual ID'))
        require(study in ('PAL0708','PAL0809','PAL0910') and species in SPECIES
                and re.fullmatch(r'[1-9][0-9]*',sample) and re.fullmatch(r'[A-Za-z0-9]+',individual), 'invalid row identity')
        key = (study, species, sample); ikey = (study,species,individual)
        require(key not in seen and ikey not in seen_individual, 'duplicate sample or individual identity')
        seen.add(key);seen_individual.add(ikey)
        val = d[COLUMN]
        require(val == 'NA' or re.fullmatch(r'[1-9][0-9]{0,3}',val), 'invalid flipper length in mm')
        require(d['Sex'] in ('MALE','FEMALE','NA'), 'unexpected source sex flag')
        rows.append((species,study,sample,individual,None if val=='NA' else int(val),d['Sex']=='NA'))
    return rows


def summarize(rows):
    result=[]
    for species in SPECIES:
        group=[r for r in rows if r[0]==species]
        values=[r[4] for r in group if r[4] is not None]
        missing=[[r[1],r[2],r[3]] for r in group if r[4] is None]
        require(values and len(group)==len(values)+len(missing), 'empty or inconsistent sample')
        result.append({'species':species,'source_rows':len(group),'included_rows':len(values),'missing_flipper_rows':len(missing),
                       'sum_mm':sum(values),'mean_mm':str(Fraction(sum(values),len(values))),'min_mm':min(values),'max_mm':max(values),
                       'included_missing_sex_rows':sum(r[4] is not None and r[5] for r in group),'missing_keys':missing})
    contrasts=[]
    for i, sub in enumerate(result):
        for minuend in result[i+1:]:
            # Exact integer cross-products; do not subtract rounded decimals.
            a,b= minuend['sum_mm'], sub['sum_mm'];n,m=minuend['included_rows'],sub['included_rows']
            delta=Fraction(a*m-b*n,n*m)
            contrasts.append({'minuend':minuend['species'],'subtrahend':sub['species'],'difference_mm':str(delta)})
    return {'source_rows':len(rows),'included_rows':sum(r['included_rows'] for r in result),'missing_flipper_rows':sum(r['missing_flipper_rows'] for r in result),'species':result,'contrasts':contrasts}


def calculate(source=None):
    design=read_json(checked(ROOT,BASE+'frozen-expectations.json',DESIGN))
    raw=checked(ROOT,DATA+'penguins_raw.csv',SOURCE_PIN) if source is None else read_local(source.parent,source.name)
    require(intake.digest(raw)==SOURCE_PIN,'source SHA-256 mismatch')
    metadata=checked(ROOT,DATA+'UPSTREAM_DESCRIPTION',LICENSE_PIN)
    require(b'License: CC0\n' in metadata and b'Version: 0.1.1\n' in metadata,'upstream package metadata differs')
    actual=summarize(parse(raw))
    require(all(actual[k]==design[k] for k in actual),'frozen sample oracle differs')
    return {'format':'LIBRARY-PALMER-PENGUINS-FLIPPER-SAMPLE/0.1','source_sha256':SOURCE_PIN,'source_license_metadata_sha256':LICENSE_PIN,
            'source_commit':SOURCE_COMMIT,'source_package_version':'0.1.1','source_column':COLUMN,'unit':'mm','source_license_declared':'CC0',
            'license_independently_verified':False,'frozen_expectations_sha256':DESIGN,'selection':'All pinned observations with positive integer flipper length in mm; exclude only the literal NA flipper-length value. Missing sex and unrelated measurements do not exclude an observation.',
            **actual,'candidate_review_status':'UNREVIEWED','population_inference':False,'causal_inference':False,'raw_measurement_replication':False,'scientific_truth_established':False,'canonical_promotion_authorized':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--source',type=Path);args=parser.parse_args()
    try:sys.stdout.buffer.write(intake.encode(calculate(args.source)))
    except (ValueError,OSError,TypeError,KeyError,csv.Error) as exc:parser.exit(2,'Palmer flipper analysis rejected: '+str(exc)+'\n')


if __name__=='__main__':main()
