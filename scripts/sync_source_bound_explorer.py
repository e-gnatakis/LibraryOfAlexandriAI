"""Generate exact archived source-bound mapping view."""
import argparse
from inspect_evidence import ROOT,read_json,checked
from claim_research_packet import encode,digest
from source_bound_workflow import build,PINS,BASE
from mixed_workflow_catalog import BASE as MIXED,PINS as MIXED_PINS

OUTPUT=ROOT/"web/source-bound-review.json"


def render():
    variants=[];files={}
    def add(path,raw):
        row={"path":path,"sha256":digest(raw),"size_bytes":len(raw)}
        if path in files and files[path]!=row:raise ValueError("conflicting archived bytes")
        files[path]=row
    for variant in PINS:
        raw=build(variant);doc=read_json(raw)
        variants.append({k:doc[k] for k in ("variant","axiom_revision","axiom_tree","binding_schema_sha256","plan_schema_sha256",
                                           "archived_counts","archived_plan_status","legacy_plan_report_sha256","mappings")})
        for row in doc["artifacts"]:
            add(row["path"],checked(ROOT,row["path"],row["sha256"]))
        add(BASE+variant+"/packet.json",raw)
        add(MIXED+variant+"/report.json",checked(ROOT,MIXED+variant+"/report.json",MIXED_PINS[variant]["report.json"]))
        for row in doc["mappings"]:
            for key in ("source","assertion"):
                ref=row[key];add(ref["path"],checked(ROOT,ref["path"],ref["sha256"]))
    return encode({"format":"LIBRARY-SOURCE-BOUND-EXPLORER/0.1","variants":variants,
        "files":[files[path] for path in sorted(files)],"actual_axiom_replayed_by_ui":False,
        "canonical_promotion_authorized":False,"scientific_truth_established":False})


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--check",action="store_true");args=parser.parse_args()
    raw=render();pin=digest(raw)
    if args.check:
        if OUTPUT.read_bytes()!=raw or ('const SOURCE_BOUND_SHA256 = "'+pin+'";') not in (ROOT/"web/source-bound.js").read_text():
            parser.exit(1,"Source-bound explorer snapshot or browser pin drift\n")
        print("Source-bound archive view matches reviewed exact bytes")
    else:OUTPUT.write_bytes(raw);print(pin)

if __name__=="__main__":main()
