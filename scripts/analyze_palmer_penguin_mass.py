"""Descriptive sample body-mass contrasts from pinned Palmer Penguins raw data."""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import io
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/palmer-penguins"
SOURCE_PIN="144f623143c9360fd77322a4f86acb06dc198814dbd2669724c63e6457b907bd"
LICENSE_PIN="71ffb68cb47285e2ea534da56b2e9af4532148542a063868c38646bd8c990a31"
DESIGN_PIN="98792b04f13d406aeaeb56a0c8fab232b43f03965c6bd1430736326b87aea923"
SPECIES=("Adelie Penguin (Pygoscelis adeliae)","Chinstrap penguin (Pygoscelis antarctica)","Gentoo penguin (Pygoscelis papua)")
FIELDS=["studyName","Sample Number","Species","Region","Island","Stage","Individual ID",
        "Clutch Completion","Date Egg","Culmen Length (mm)","Culmen Depth (mm)","Flipper Length (mm)",
        "Body Mass (g)","Sex","Delta 15 N (o/oo)","Delta 13 C (o/oo)","Comments"]


def require(ok,message):
    if not ok: raise ValueError(message)


def read_pinned(path,pin):
    raw=path.read_bytes()
    require(sha256(raw).hexdigest()==pin,"source SHA-256 mismatch: "+path.name)
    return raw


def parse(raw):
    rows=csv.DictReader(io.StringIO(raw.decode("utf-8"),newline=""),strict=True)
    require(rows.fieldnames==FIELDS,"unexpected raw CSV header")
    seen=set()
    result=[]
    for row in rows:
        require(None not in row and all(v is not None for v in row.values()),"malformed CSV row")
        species,study,sample=row["Species"],row["studyName"],row["Sample Number"]
        require(species in SPECIES and study in ("PAL0708","PAL0809","PAL0910")
                and re.fullmatch(r"[1-9][0-9]*",sample),"invalid sample identity")
        key=(species,study,sample)
        require(key not in seen,"duplicate sample identity")
        seen.add(key)
        sex,mass=row["Sex"],row["Body Mass (g)"]
        require(sex in ("MALE","FEMALE","NA"),"invalid sex (only declared missing NA)")
        require(mass=="NA" or re.fullmatch(r"[1-9][0-9]*",mass),"invalid mass in grams")
        result.append((key,sex,None if mass=="NA" else int(mass)))
    return result


def median(values):
    ordered=sorted(values)
    n=len(ordered)
    return Fraction(ordered[(n-1)//2]+ordered[n//2],2)


def group(rows):
    by_species=defaultdict(list)
    for row in rows:by_species[row[0][0]].append(row)
    result=[]
    for species in SPECIES:
        sample=by_species[species]
        counts={"missing_sex":0,"missing_mass":0,"missing_both":0,"excluded_rows":0}
        masses={"MALE":[],"FEMALE":[]}
        for _,sex,mass in sample:
            missing_sex,missing_mass=sex=="NA",mass is None
            counts["missing_sex"]+=missing_sex
            counts["missing_mass"]+=missing_mass
            counts["missing_both"]+=missing_sex and missing_mass
            if missing_sex or missing_mass:counts["excluded_rows"]+=1
            else:masses[sex].append(mass)
        require(all(masses.values()),"empty complete-case stratum")
        def metrics(values):
            return {"n":len(values),"sum_g":sum(values),"mean_g":str(Fraction(sum(values),len(values))),
                    "median_g":str(median(values))}
        male,female=map(metrics,(masses["MALE"],masses["FEMALE"]))
        require(counts["excluded_rows"]==counts["missing_sex"]+counts["missing_mass"]-counts["missing_both"],
                "missing counts inconsistent")
        require(len(sample)==male["n"]+female["n"]+counts["excluded_rows"],"sample count inconsistent")
        result.append({"species":species,"source_rows":len(sample),"included_rows":male["n"]+female["n"],
                       **counts,"male":male,"female":female,
                       "male_minus_female_mean_g":str(Fraction(male["mean_g"])-Fraction(female["mean_g"])),
                       "male_minus_female_median_g":str(Fraction(male["median_g"])-Fraction(female["median_g"]))})
    return result


def calculate(path):
    raw=read_pinned(path,SOURCE_PIN)
    license_raw=read_pinned(DATA/"UPSTREAM_DESCRIPTION",LICENSE_PIN)
    require(b"License: CC0\n" in license_raw,"expected upstream CC0 declaration")
    read_pinned(DATA/"design.json",DESIGN_PIN)
    rows=parse(raw)
    require(len(rows)==344,"unexpected source row count")
    species=group(rows)
    return {"format":"LIBRARY-PALMER-PENGUINS-BODY-MASS/0.1",
            "source_sha256":SOURCE_PIN,"license_metadata_sha256":LICENSE_PIN,"design_sha256":DESIGN_PIN,
            "source_commit":"8957207b78d6ccd1b4654a9dd9c9041b657478ab","source_package_version":"0.1.1",
            "mass_unit":"g","source_license":"CC0","source_rows":len(rows),
            "complete_rows":sum(x["included_rows"] for x in species),
            "excluded_rows":sum(x["excluded_rows"] for x in species),
            "species":species,"population_inference":False,"causal_inference":False,
            "raw_measurement_replication":False,"canonical_promotion_authorized":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=DATA/"penguins_raw.csv")
    args=parser.parse_args()
    try: print(json.dumps(calculate(args.source),sort_keys=True,indent=2,allow_nan=False))
    except (OSError,ValueError,TypeError,KeyError,csv.Error) as exc:
        parser.exit(2,f"Palmer analysis rejected: {exc}\n")


if __name__=="__main__":main()
