"""Generate and independently replay a fixed NOAA descriptive-arithmetic CVR transfer."""
import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from inspect_evidence import ROOT, checked, read_local, read_json, require
from validate_registry import check_canonical_admission, verification_record_errors

ARCHIVE = ROOT / "experiments/finite-noaa"
SOURCE = "data/noaa-co2/co2_annmean_gl.csv"
SOURCE_PIN = "7b40c6d4f208baa44259e6baafaaa3f878c6e51db3dd77b08055379f35ad0d7c"
AXIOM_COMMIT = "776a94f6e119a48ecef44ca7b8fa853251359c0f"
AXIOM_TREE = "579296f07b03eed68a2ed078f92deef7e32d2b61"
SCHEMAS = {
    "finite-assertion-0.1.schema.json": "1af292a1c72d4835797201d6a86a4013ac63edf5ff5125ab8e6de82ab5117129",
    "local-check-0.2.schema.json": "d2c436ddee217e8c88cf79bfaca217e9e7523b626f2fb84be21a44cd4af988fd",
    "verification-record-0.1.schema.json": "a7460f4a781caa37b77a34f0395c0dc0be32fb5b198b7e60ac272d163f352e4b"}
LIB_SCHEMA = "2f85bb8e9fa5c19d5e32d321fdbfcf9490c0d943179a864d7da857a5d0dba705"


def digest(raw):
    return sha256(raw).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def design():
    raw = checked(ROOT, SOURCE, SOURCE_PIN).decode("utf-8")
    rows = csv.DictReader(line for line in raw.splitlines() if line and not line.startswith("#"))
    require(rows.fieldnames == ["year", "mean", "unc"], "unexpected annual header")
    values = {}
    for row in rows:
        year = int(row["year"])
        require(year not in values and re.fullmatch(r"[0-9]+\.[0-9]{2}", row["mean"]),
                "duplicate year or invalid decimal")
        values[year] = int(row["mean"].replace(".", ""))  # hundredths ppm
    periods = (range(1980, 1990), range(2010, 2020))
    require(all(set(period) <= values.keys() for period in periods), "missing year")
    means = [sum(values[y] for y in period) for period in periods]
    # Ten values in hundredths ppm: their integer sum equals mean in millippm.
    delta = means[1] - means[0]
    cases = []
    for case, rhs, status in (("accepted", delta, "ACCEPTED"), ("negative", delta+1, "REJECTED")):
        assertion = {"format":"AXIOM-FINITE-ASSERTION/0.1", "claim_id":"noaa-annual-difference-millippm-"+case,
                     "variables":[{"name":"early","min":means[0],"max":means[0]},
                                  {"name":"later","min":means[1],"max":means[1]}],
                     "assumptions":[], "conclusion":{"terms":{"early":-1,"later":1},"op":"eq","rhs":rhs}}
        cases.append({"case":case,"expected_status":status,"synthetic_negative":case=="negative",
                      "assertion":assertion,"assertion_sha256":digest(encode(assertion))})
    return {"format":"LIBRARY-NOAA-FINITE-DESIGN/0.1","source_path":SOURCE,"source_sha256":SOURCE_PIN,
            "periods":["1980-1989","2010-2019"],"annual_mean_millippm":means,"difference_millippm":delta,
            "years_per_decade":10,"cases":cases,"raw_measurement_replication":False,
            "claim_relation":"AXIOM-local arithmetic case only; not canonical binding to NOAA scientific claim"}


def fixed_design():
    expected = encode(design())
    raw = read_local(ROOT, "experiments/finite-noaa/design.json")
    require(raw == expected, "frozen design differs from independently derived annual values")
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
    argv = [sys.executable,"-B","-m","axiom.finite_record",command,str(assertion_path),
            "--input-sha256",case["assertion_sha256"],"--schema-sha256",SCHEMAS["finite-assertion-0.1.schema.json"],
            "--envelope-schema-sha256",SCHEMAS["local-check-0.2.schema.json"],"--claim-id",case["assertion"]["claim_id"],
            "--claim-kind","axiom_claim","--expect-status",case["expected_status"],"--source-commit",AXIOM_COMMIT,*extra]
    return read_json(subprocess.check_output(argv,env=env,cwd=path,timeout=60))


def manifest_head(design_pin):
    return {"format":"LIBRARY-FINITE-TRANSFER/0.1","design_sha256":design_pin,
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
        outcome = report["result"]
        negative = case["synthetic_negative"]
        counts = {"domain":1,"applicable":1,"satisfying":0 if negative else 1,"violating":1 if negative else 0}
        require(outcome["counts"]==counts and report["status"]==case["expected_status"],
                "unexpected independent case counts/status")
        witness = {"assignment":{"early":d["annual_mean_millippm"][0],"later":d["annual_mean_millippm"][1]},
                   "assumption_lhs":[],"conclusion_lhs":d["difference_millippm"]}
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
    return {"format":"LIBRARY-NOAA-FINITE-REPLAY/0.1","manifest_sha256":manifest_pin,"cases":results,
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
