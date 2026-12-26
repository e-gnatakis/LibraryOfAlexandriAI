#!/usr/bin/env python3
"""Build a local, unauthenticated review history over independently reconstructed queue."""
import argparse,re,sys,json
from pathlib import Path
from inspect_evidence import read_local,read_json,require,ROOT
import candidate_intake as intake
DISPOSITIONS=("CHANGES_REQUESTED","DEFERRED","READY_FOR_INDEPENDENT_REVIEW")
DECL_KEYS={"format","queue_sha256","candidate_id","candidate_input_sha256","previous_decision_sha256","reviewer_declared","declaration_kind","disposition","reason","obligations"}
OBL_KEYS={"index","text","note","references"}
def is_sha(v):return isinstance(v,str) and re.fullmatch(r"[a-f0-9]{64}",v) is not None
def text(v,limit):return isinstance(v,str) and 1<=len(v)<=limit and bool(v.strip())
def declaration(raw):
    require(len(raw)<=65536,"review declaration too large");d=read_json(raw);intake.safe_text(d)
    require(isinstance(d,dict) and set(d)==DECL_KEYS and d["format"]=="LIBRARY-REVIEW-DECLARATION/0.1","invalid declaration fields")
    require(is_sha(d["queue_sha256"]) and is_sha(d["candidate_input_sha256"]) and (d["previous_decision_sha256"] is None or is_sha(d["previous_decision_sha256"])),"invalid digest")
    require(isinstance(d["candidate_id"],str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",d["candidate_id"]) is not None,"invalid exact candidate ID")
    require(text(d["reviewer_declared"],200) and text(d["reason"],2000) and d["declaration_kind"] in ("synthetic_test","local_declaration") and d["disposition"] in DISPOSITIONS,"invalid reviewer declaration/disposition")
    require(isinstance(d["obligations"],list) and 1<=len(d["obligations"])<=100,"invalid review obligations")
    for item in d["obligations"]:
        require(isinstance(item,dict) and set(item)==OBL_KEYS and type(item["index"]) is int and text(item["text"],1000) and text(item["note"],2000)
            and isinstance(item["references"],list) and len(item["references"])<=20 and all(text(x,120) for x in item["references"])
            and len(set(item["references"]))==len(item["references"]),"invalid obligation acknowledgment")
    return d
def history(candidate_raws,queue_raw,queue_pin,decl_raws):
    expected=intake.encode(intake.queue(candidate_raws))
    require(is_sha(queue_pin) and intake.digest(queue_raw)==queue_pin and queue_raw==expected,"queue pin or independent recomputation differs")
    require(1<=len(decl_raws)<=40,"one to forty decisions required")
    rows={r["candidate"]["id"]:r for r in read_json(expected)["rows"]};latest={};decisions=[]
    for raw in decl_raws:
        d=declaration(raw);id=d["candidate_id"]
        require(d["queue_sha256"]==queue_pin and id in rows,"wrong queue or candidate")
        row=rows[id];require(row["input_sha256"]==d["candidate_input_sha256"],"wrong candidate input digest")
        require(d["previous_decision_sha256"]==latest.get(id),"wrong candidate predecessor")
        require(len(d["obligations"])==len(row["obligations"]),"missing or extra obligation")
        allowed={e["id"] for e in row["candidate"]["evidence"]}-intake.RESERVED_POLICY_REFERENCES
        if row["calculation"]["state"] in ("SCOPED_ARITHMETIC_MATCH","SCOPED_ARITHMETIC_MISMATCH"):allowed.add("local-scoped-arithmetic")
        for i,(obligation,record) in enumerate(zip(row["obligations"],d["obligations"],strict=True)):
            require(record["index"]==i and record["text"]==obligation,"obligation identity differs")
            require(set(record["references"])<=allowed,"unsupported obligation reference")
        if d["disposition"]=="READY_FOR_INDEPENDENT_REVIEW":
            c=row["candidate"]
            require(row["calculation"]["state"]=="SCOPED_ARITHMETIC_MATCH" and c["provenance"] is not None
                  and all(e[k] is not None for e in c["evidence"] for k in ("locator","artifact_sha256","license_declared","license_source_url")),
                  "ready handoff requires exact scoped arithmetic match and complete source declarations")
        payload={"declaration":d,"declaration_input_sha256":intake.digest(raw),"candidate_review_status":"UNREVIEWED",
            "calculation_state":row["calculation"]["state"],"open_obligations":row["obligations"],"reviewer_authenticated":False,
            "scientific_review_performed":False,"license_independently_verified":False,"canonical_promotion_authorized":False}
        digest=intake.digest(intake.encode(payload));latest[id]=digest;decisions.append({"decision_sha256":digest,**payload})
    return {"format":"LIBRARY-REVIEW-HISTORY/0.1","queue_sha256":queue_pin,"decisions":decisions,"latest_by_candidate":latest,
        "reviewer_authenticated":False,"registry_mutated":False,"canonical_promotion_authorized":False,"scientific_truth_established":False}
def read(path,limit):
    raw=read_local(path.parent,path.name);require(len(raw)<=limit,"input exceeds bound");return raw
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="action",required=True)
    for action in ("inspect","review","submit","verify"):
        opt=sub.add_parser(action);opt.add_argument("--candidate",type=Path,action="append",required=True);opt.add_argument("--queue",type=Path,required=True);opt.add_argument("--queue-sha256",required=True)
        opt.add_argument("--declaration",type=Path,action="append",required=True)
        if action=="submit":
            opt.add_argument("--output-dir",type=Path,required=True);opt.add_argument("--prior-history",type=Path);opt.add_argument("--prior-sha256")
        if action=="verify":opt.add_argument("--history",type=Path,required=True);opt.add_argument("--history-sha256",required=True)
    args=parser.parse_args()
    try:
        candidates=[intake.load(p) for p in args.candidate];queue=read(args.queue,2*1024*1024);decls=[read(p,65536) for p in args.declaration]
        result=history(candidates,queue,args.queue_sha256,decls);raw=intake.encode(result)
        if args.action=="submit":
            require((args.prior_history is None)==(args.prior_sha256 is None),"prior history and digest required together")
            if args.prior_history:
                prior=read(args.prior_history,4*1024*1024);n=len(read_json(prior)["decisions"])
                require(1<=n<len(decls) and is_sha(args.prior_sha256) and intake.digest(prior)==args.prior_sha256
                    and prior==intake.encode(history(candidates,queue,args.queue_sha256,decls[:n])),"prior history differs from independently reconstructed prefix")
            else:
                require(all(d["declaration"]["previous_decision_sha256"] is None for d in result["decisions"]),"submit successor requires prior history and independent digest")
            target=args.output_dir.resolve()
            require(not args.output_dir.is_symlink() and not target.is_relative_to(ROOT) and target.parent.is_dir() and not target.exists(),"choose new output directory outside repository")
            target.mkdir()
            with (target/"history.json").open("xb") as file:file.write(raw)
            print(json.dumps({"history_sha256":intake.digest(raw),"canonical_promotion_authorized":False}))
        elif args.action=="verify":
            incoming=read(args.history,4*1024*1024);require(is_sha(args.history_sha256) and intake.digest(incoming)==args.history_sha256 and incoming==raw,"history pin or independent reconstruction differs")
            print(json.dumps({"status":"MATCHES_LOCAL_REVIEW_HISTORY","history_sha256":intake.digest(raw),"canonical_promotion_authorized":False}))
        elif args.action=="review":
            print("Local review declarations — identities unauthenticated; all obligations open")
            for r in result["decisions"]:
                d=r["declaration"];print("Candidate:",d["candidate_id"],"· Disposition:",d["disposition"],"· Candidate status:",r["candidate_review_status"])
                print("Declaration kind:",d["declaration_kind"],"· Declared reviewer:",d["reviewer_declared"]);print("Declared reason:",d["reason"])
                for j,o in enumerate(r["open_obligations"]):print("OPEN:",o,"· Declared note:",d["obligations"][j]["note"])
            print("History SHA-256:",intake.digest(raw))
        else:sys.stdout.buffer.write(raw)
    except (ValueError,TypeError,KeyError,OSError) as exc:parser.exit(2,f"Review history rejected: {exc}\n")
    except Exception as exc:
        from jsonschema.exceptions import ValidationError
        if isinstance(exc,ValidationError):parser.exit(2,"Candidate schema rejected\n")
        raise
if __name__=="__main__":main()
