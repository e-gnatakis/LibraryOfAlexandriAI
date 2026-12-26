#!/usr/bin/env python3
"""Local candidate intake. Never fetch, execute, publish or mutate registry."""
import argparse,csv,io,json,re,sys,unicodedata
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from jsonschema import Draft202012Validator
from inspect_evidence import ROOT,checked,read_local,read_json,require
import source_impact
SCHEMA="eefdc470e0e00d3a564dff96297c511e98dca89e55c9ef5e99aee45453574dd3"
BASE="examples/candidate-intake/"
FROZEN="4a8467ddcc3d435ddcf2ee749042ef360d0d57d9558b0a598f8661e60dfae0f6"
TEMPLATE="4fb741b1f299fa0595b078c6cfb2d02a6d45a7d10dd266bd54bd2c581f390046"
RESERVED_POLICY_REFERENCES={"local-scoped-arithmetic"}
def encode(d):return (json.dumps(d,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2)+"\n").encode()
def digest(b):return sha256(b).hexdigest()
def load(path):
    raw=read_local(path.parent,path.name);require(len(raw)<=65536,"candidate exceeds 64 KiB")
    return raw
def safe_text(value):
    if isinstance(value,str):
        require(not any(unicodedata.category(c) in ("Cc","Cf","Cs","Zl","Zp") for c in value),"unsafe control/format character in candidate text")
    elif isinstance(value,list):
        for v in value:safe_text(v)
    elif isinstance(value,dict):
        for v in value.values():safe_text(v)
def validate(raw,existing):
    require(len(raw)<=65536,"candidate exceeds 64 KiB")
    d=read_json(raw);schema=read_json(checked(ROOT,"registry/candidate-intake.schema.json",SCHEMA))
    Draft202012Validator(schema).validate(d)
    safe_text(d)
    ids=[e["id"] for e in d["evidence"]]
    require(all(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",v) is not None for v in [d["id"],*ids,*d["evidence_ids"]]),"invalid exact identifier")
    require(d["claim"].strip().casefold() not in existing["claims"],"duplicate existing candidate/claim")
    all_ids=[d["id"],*ids]
    require(not (set(all_ids)&RESERVED_POLICY_REFERENCES),"reserved policy reference cannot identify candidate/evidence")
    require(len(set(all_ids))==len(all_ids) and not (set(all_ids)&existing["ids"]),"duplicate global candidate/evidence identifier")
    require(set(ids)==set(d["evidence_ids"]),"duplicate/dangling evidence ID")
    for e in d["evidence"]:
        require(not any(c in e["url"] for c in "\r\n\t") and (e["license_source_url"] is None or not any(c in e["license_source_url"] for c in "\r\n\t")),"invalid source URL")
    require((d["profile"]=="noaa-monthly-decades")==(d["proposed_difference_ppm"] is not None),"numeric proposal only for fixed profile")
    return d
def arithmetic(d):
    t=read_json(checked(ROOT,BASE+"noaa-monthly.json",TEMPLATE))
    require({k:v for k,v in d.items() if k!="proposed_difference_ppm"}=={k:v for k,v in t.items() if k!="proposed_difference_ppm"},"known profile must match frozen exact scope and source")
    oracle=read_json(checked(ROOT,BASE+"frozen-expectations.json",FROZEN))
    raw=checked(ROOT,"data/noaa-co2/co2_mm_gl.csv",oracle["monthly_csv_sha256"])
    checked(ROOT,"data/noaa-co2/README.md",oracle["source_document_sha256"])
    rows=csv.DictReader(io.StringIO("\n".join(l for l in raw.decode().splitlines() if not l.startswith("#"))))
    sums=[];counts=[];seen=set();values={}
    for row in rows:
        key=(int(row["year"]),int(row["month"]));require(key not in seen,"duplicate source month");seen.add(key)
        require(1<=key[1]<=12 and re.fullmatch(r"[0-9]+\.[0-9]{2}",row["average"]) is not None,"invalid monthly source value")
        values[key]=int(Decimal(row["average"])*100)
    for start in (1980,2010):
        keys={(y,m) for y in range(start,start+10) for m in range(1,13)}
        require(keys<=values.keys(),"missing month");sums.append(sum(values[k] for k in keys));counts.append(len(keys))
    actual=Decimal(sums[1]-sums[0])/Decimal(12000)
    require(sums==oracle["expected_sum_centippm"] and counts==[120,120] and actual==Decimal(oracle["expected_difference_ppm"]),"independent frozen arithmetic differs")
    return {"state":"SCOPED_ARITHMETIC_MATCH" if actual==Decimal(d["proposed_difference_ppm"]) else "SCOPED_ARITHMETIC_MISMATCH","counts":counts,"sums_centippm":sums,
            "actual_difference_ppm":str(actual),"proposed_difference_ppm":d["proposed_difference_ppm"],"existing_annual_difference_ppm":oracle["annual_difference_ppm"],"source_sha256":oracle["monthly_csv_sha256"],
            "source_terms_note":"Existing pinned Library source documentation records CC0-1.0 and NOAA citation request. No fresh license/source review or endorsement performed.","source_document_sha256":oracle["source_document_sha256"]}
def queue(raws):
    require(1<=len(raws)<=20,"one to twenty candidates required")
    data=source_impact.snapshot()
    existing={"ids":{d["id"] for d in data["discoveries"]}|{e["id"] for e in data["entities"]}|{e["id"] for d in data["discoveries"] for e in d["evidence"]},"claims":{d["claim"].strip().casefold() for d in data["discoveries"]}}
    rows=[]
    for raw in raws:
        d=validate(raw,existing);existing["ids"].update([d["id"],*(e["id"] for e in d["evidence"])]);existing["claims"].add(d["claim"].strip().casefold())
        review=["Independent scientific/source scope review required.","Verify citation, artifact provenance and exact source locator.","Review source-declared license and actual reuse rights; no license assigned by intake.","Assess duplicate/related scientific claims manually; no inferred relationship."]
        if d["provenance"] is None:review.append("Missing provenance declaration.")
        for e in d["evidence"]:
            for key in ("locator","artifact_sha256","license_declared","license_source_url"):
                if e[key] is None:review.append("Missing "+key+" for "+e["id"]+".")
        calculation=arithmetic(d) if d["profile"]=="noaa-monthly-decades" else {"state":"NOT_PERFORMED"}
        if calculation["state"]=="SCOPED_ARITHMETIC_MISMATCH":review.append("Proposed value differs from scoped local arithmetic; correct candidate or explain discrepancy.")
        rows.append({"candidate":d,"input_sha256":digest(raw),"review_status":"UNREVIEWED","calculation":calculation,"obligations":review,
                     "license_independently_verified":False,"source_authenticated":False,"canonical_promotion_authorized":False})
    return {"format":"LIBRARY-CANDIDATE-QUEUE/0.1","schema_sha256":SCHEMA,"registry_source_sha256":source_impact.PINS,"rows":rows,"canonical_promotion_authorized":False,"registry_mutated":False,"network_used":False,"scientific_truth_established":False}
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="action",required=True)
    for action in ("inspect","review","submit","verify"):
        opt=sub.add_parser(action);opt.add_argument("candidates",type=Path,nargs="+")
        if action=="submit":opt.add_argument("--output-dir",required=True,type=Path)
        if action=="verify":opt.add_argument("--queue",type=Path,required=True);opt.add_argument("--queue-sha256",required=True)
    args=parser.parse_args()
    try:
        doc=queue([load(p) for p in args.candidates]);raw=encode(doc)
        if args.action=="submit":
            target=args.output_dir.resolve();require(not args.output_dir.is_symlink() and not target.is_relative_to(ROOT) and target.parent.is_dir() and not target.exists(),"choose new output directory outside repository")
            target.mkdir()
            with (target/"queue.json").open("xb") as f:f.write(raw)
            print(json.dumps({"queue_sha256":digest(raw),"review_status":"UNREVIEWED","registry_mutated":False}))
        elif args.action=="verify":
            incoming=read_local(args.queue.parent,args.queue.name)
            require(len(incoming)<=2*1024*1024,"queue exceeds 2 MiB")
            require(digest(incoming)==args.queue_sha256 and incoming==raw,"queue digest or independent recomputation differs")
            print(json.dumps({"status":"MATCHES_LOCAL_REVIEW_QUEUE","queue_sha256":digest(raw),"canonical_promotion_authorized":False}))
        elif args.action=="review":
            print("Local review queue — no canonical admission")
            for row in doc["rows"]:
                print(f'\nCandidate ID: {row["candidate"]["id"]} · Review status: {row["review_status"]}')
                print("Submitted title:",row["candidate"]["title"])
                print("Scope:",row["candidate"]["scope"]);print("Scoped calculation:",row["calculation"]["state"])
                if "actual_difference_ppm" in row["calculation"]:print("Actual difference:",row["calculation"]["actual_difference_ppm"],"ppm")
                for obligation in row["obligations"]:print(" -",obligation)
            print("\nQueue SHA-256:",digest(raw))
        else:sys.stdout.buffer.write(raw)
    except (ValueError,TypeError,KeyError,OSError) as exc:parser.exit(2,f"Candidate intake rejected: {exc}\n")
    except Exception as exc:
        from jsonschema.exceptions import ValidationError
        if isinstance(exc,ValidationError):parser.exit(2,"Candidate schema rejected: "+exc.message+"\n")
        raise
if __name__=="__main__":main()
