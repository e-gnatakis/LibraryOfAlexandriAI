"""Generate and independently replay a fixed Palmer sample mean rational-arithmetic CVR transfer."""
import argparse
import csv
from fractions import Fraction
from collections import defaultdict
import io
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from inspect_evidence import ROOT, checked, read_local, read_json, require
from validate_registry import check_canonical_admission, verification_record_errors

ARCHIVE = ROOT / "experiments/rational-palmer"
SOURCE = "data/palmer-penguins/penguins_raw.csv"
SOURCE_PIN = "144f623143c9360fd77322a4f86acb06dc198814dbd2669724c63e6457b907bd"
AXIOM_COMMIT = "3c27b6540ccd9dc2669369e99b1dd53ff4d78f56"
AXIOM_TREE = "be4080507c511dc98237217667a0194743282c26"
SCHEMAS = {
    "finite-rational-assertion-0.1.schema.json": "7af8427855059ffa150dd057cf32e2198d0b5e9b6d8dcd29dccee7504c756e73",
    "finite-rational-result-0.1.schema.json": "c81f62a31650779e2431f30e687efee93487990c59975c09a7791bf19c2884ff",
    "verification-record-0.1.schema.json": "a7460f4a781caa37b77a34f0395c0dc0be32fb5b198b7e60ac272d163f352e4b"}
LIB_SCHEMA = "2f85bb8e9fa5c19d5e32d321fdbfcf9490c0d943179a864d7da857a5d0dba705"


def digest(raw):
    return sha256(raw).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def rat(n, d=1):
    f = Fraction(n, d)
    return {"num": f.numerator, "den": f.denominator}


def design():
    raw = checked(ROOT, SOURCE, SOURCE_PIN).decode("utf-8")
    rows = list(csv.DictReader(io.StringIO(raw, newline=""), strict=True))
    require(len(rows) == 344, "unexpected raw row count")
    species = ("Adelie Penguin (Pygoscelis adeliae)",
               "Chinstrap penguin (Pygoscelis antarctica)",
               "Gentoo penguin (Pygoscelis papua)")
    seen = set(); groups = defaultdict(list); excluded = 0
    for row in rows:
        key = (row["Species"], row["studyName"], row["Sample Number"])
        require(None not in row and all(v is not None for v in row.values())
                and key not in seen and key[0] in species, "invalid or duplicate sample")
        seen.add(key)
        sex, mass = row["Sex"], row["Body Mass (g)"]
        require(sex in ("MALE","FEMALE","NA") and (mass=="NA" or re.fullmatch(r"[1-9][0-9]*", mass)),
                "invalid mass or sex")
        if sex == "NA" or mass == "NA":
            excluded += 1
        else:
            groups[key[0],sex].append(int(mass))
    require(excluded==11 and sum(map(len,groups.values()))==333, "complete sample count differs")
    case_rows=[]; cases=[]
    for label, sp in zip(("adelie","chinstrap","gentoo"),species):
        male,female=groups[sp,"MALE"],groups[sp,"FEMALE"]
        ms,fs,nm,nf=sum(male),sum(female),len(male),len(female)
        diff=Fraction(ms*nf-fs*nm,nm*nf)
        require(diff > 0, "observed difference must be positive")
        case_rows.append({"species":sp,"male_sum_g":ms,"female_sum_g":fs,"male_n":nm,"female_n":nf,
                          "difference_g":rat(diff)})
        for negative in ((False,True) if label=="gentoo" else (False,)):
            name=label+("-synthetic-negative" if negative else "-accepted")
            rhs=diff+Fraction(1,3538) if negative else diff
            assertion={"format":"AXIOM-FINITE-RATIONAL-ASSERTION/0.1","claim_id":"palmer-"+name,
                       "variables":[{"name":k,"min":rat(v),"max":rat(v),"step":rat(1)}
                                    for k,v in (("male_sum",ms),("female_sum",fs))],
                       "assumptions":[],"conclusion":{"terms":{"male_sum":rat(1,nm),"female_sum":rat(-1,nf)},
                                                       "op":"eq","rhs":rat(rhs)}}
            cases.append({"case":name,"expected_status":"REJECTED" if negative else "ACCEPTED",
                          "synthetic_negative":negative,"assertion":assertion,"assertion_sha256":digest(encode(assertion)),
                          "actual_difference_g":rat(diff)})
    return {"format":"LIBRARY-PALMER-RATIONAL-DESIGN/0.1","source_path":SOURCE,"source_sha256":SOURCE_PIN,
            "source_rows":344,"complete_rows":333,"excluded_rows":11,"mass_unit":"g",
            "sample_groups":case_rows,"cases":cases,"population_inference":False,"causal_inference":False,
            "raw_measurement_replication":False,"canonical_promotion_authorized":False,
            "claim_relation":"AXIOM-local exact arithmetic on observed complete-case sums and counts only"}


def fixed_design():
    expected = encode(design())
    raw = read_local(ROOT, "experiments/rational-palmer/design.json")
    require(raw == expected, "frozen design differs from independently derived complete-case sums/counts")
    return read_json(raw), digest(raw)


def producer(path):
    path = path.resolve()
    def git(*args):
        return subprocess.check_output(["git","-C",str(path),*args],text=True,timeout=20).strip()
    require(git("rev-parse","HEAD")==AXIOM_COMMIT and git("rev-parse","HEAD^{tree}")==AXIOM_TREE
            and not git("status","--porcelain"), "expected clean pinned AXIOM producer")
    for name,pin in SCHEMAS.items():
        checked(path,"src/axiom/schemas/"+name,pin)
    return path


def call(path, command, case, assertion_path, extra):
    env = dict(os.environ,PYTHONPATH=str(path/"src"),PYTHONDONTWRITEBYTECODE="1")
    argv = [sys.executable,"-B","-m","axiom.rational_record",command,str(assertion_path),
            "--input-sha256",case["assertion_sha256"],"--schema-sha256",SCHEMAS["finite-rational-assertion-0.1.schema.json"],
            "--result-schema-sha256",SCHEMAS["finite-rational-result-0.1.schema.json"],"--claim-id",case["assertion"]["claim_id"],
            "--claim-kind","axiom_claim","--expect-status",case["expected_status"],"--source-commit",AXIOM_COMMIT,*extra]
    return read_json(subprocess.check_output(argv,env=env,cwd=path,timeout=60))


def manifest_head(design_pin):
    return {"format":"LIBRARY-PALMER-RATIONAL-TRANSFER/0.1","design_sha256":design_pin,
            "source_sha256":SOURCE_PIN,"axiom_commit":AXIOM_COMMIT,"axiom_tree":AXIOM_TREE,
            "axiom_schema_sha256":SCHEMAS,"library_cvr_schema_sha256":LIB_SCHEMA,
            "canonical_promotion_authorized":False}


def generate(path, target):
    path = producer(path)
    d, dpin = fixed_design()
    target = target.resolve()
    require(not target.exists() and not target.is_relative_to(ROOT) and not target.is_relative_to(path),
            "choose new output directory outside both repositories")
    target.mkdir()
    manifest = manifest_head(dpin)
    manifest["files"] = {}
    for case in d["cases"]:
        key = case["case"]
        rel = key+"-assertion.json"
        (target/rel).write_bytes(encode(case["assertion"]))
        call(path,"run",case,target/rel,["--output-dir",str(target/key)])
        for name in (rel,key+"/record.json",key+"/report.json"):
            manifest["files"][name] = digest(read_local(target,name))
    (target/"manifest.json").write_bytes(encode(manifest))
    return {"manifest_sha256":digest(encode(manifest)),"files":manifest["files"]}


def verify(path, archive, manifest_pin):
    path = producer(path)
    archive = archive.resolve()
    d, dpin = fixed_design()
    raw = checked(archive,"manifest.json",manifest_pin)
    manifest = read_json(raw)
    require(manifest == {**manifest_head(dpin),"files":manifest["files"]}, "unexpected manifest fields")
    expected_names = {name for case in d["cases"] for name in
                      (case["case"]+"-assertion.json",case["case"]+"/record.json",case["case"]+"/report.json")}
    require(set(manifest["files"])==expected_names,"unexpected file set")
    schema = read_json(checked(ROOT,"registry/verification-record.schema.json",LIB_SCHEMA))
    entities = read_json(read_local(ROOT,"registry/entities.json"))["entities"]
    canonical_raw = read_local(ROOT,"registry/verification-records.json")
    require(not read_json(canonical_raw)["verification_records"], "expected empty canonical registry")
    results = []
    for case in d["cases"]:
        key = case["case"]
        name = key+"-assertion.json"
        assertion = checked(archive,name,manifest["files"][name])
        require(assertion == encode(case["assertion"]), "archived assertion differs from independent design")
        record_path, report_path = key+"/record.json",key+"/report.json"
        record_raw = checked(archive,record_path,manifest["files"][record_path])
        report_raw = checked(archive,report_path,manifest["files"][report_path])
        record = read_json(record_raw)
        report = read_json(report_raw)
        outcome = report
        negative = case["synthetic_negative"]
        counts = {"domain":1,"applicable":1,"satisfying":0 if negative else 1,"violating":1 if negative else 0}
        require(outcome["counts"]==counts and report["status"]==case["expected_status"],
                "unexpected independent case counts/status")
        witness = {"assignment":{v["name"]:v["min"] for v in case["assertion"]["variables"]},
                   "assumption_lhs":[],"conclusion_lhs":case["actual_difference_g"]}
        require(outcome.get("counterexample") == (witness if negative else None),"unexpected counterexample")
        doc = {"schema_version":"0.1","last_updated":"2026-12-26","verification_records":[record]}
        require(not verification_record_errors(doc,schema,entities), "Library portable CVR rejected")
        require(bool(verification_record_errors(doc,schema,entities,require_library_claim=True)),
                "AXIOM-local record unexpectedly resolves canonical claim")
        try:
            check_canonical_admission(record,{})
        except ValueError:
            pass
        else:
            raise ValueError("canonical backend unexpectedly permitted")
        replay = call(path,"recheck",case,archive/name,["--record",str(archive/record_path),"--record-sha256",manifest["files"][record_path],
                      "--report",str(archive/report_path),"--report-sha256",manifest["files"][report_path]])
        require(replay["recorded_status"]==case["expected_status"] and replay["record_id"]==record["record_id"]
                and all(replay[k] is True for k in ("consistent","assertion_recomputed","external_record_digest_checked",
                                                   "external_report_digest_checked","source_commit_field_checked"))
                and all(replay[k] is False for k in ("proofs_executed","producer_authenticated","truth_established","canonical_promotion_authorized")),
                "unexpected replay scope or identity")
        results.append({"case":key,"status":case["expected_status"],"counts":counts,"counterexample":outcome.get("counterexample"),
                        "record_id":record["record_id"],"portable_schema_valid":True,"canonical_admission_denied":True,
                        "actual_replay":replay})
    require(read_local(ROOT,"registry/verification-records.json")==canonical_raw,"canonical registry changed")
    return {"format":"LIBRARY-PALMER-RATIONAL-REPLAY/0.1","manifest_sha256":manifest_pin,"cases":results,
            "canonical_records":0,"canonical_promotion_authorized":False,"raw_measurement_replication":False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    sub.add_parser("design")
    for name in ("generate","verify"):
        command = sub.add_parser(name)
        command.add_argument("--axiom-source",required=True,type=Path)
        command.add_argument("--archive",required=True,type=Path)
        if name=="verify":
            command.add_argument("--manifest-sha256",required=True)
    args = parser.parse_args()
    try:
        if args.command=="design":
            result=design()
        elif args.command=="generate":
            result=generate(args.axiom_source,args.archive)
        else:
            result=verify(args.axiom_source,args.archive,args.manifest_sha256)
        sys.stdout.buffer.write(encode(result))
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"Finite transfer rejected: {exc}\n")


if __name__=="__main__":
    main()
