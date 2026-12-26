"""Generate a deterministic separate read-only workflow archive API."""
import argparse
from pathlib import Path
import sys

from inspect_evidence import ROOT, require, read_json
from claim_research_packet import encode, digest
from mixed_workflow_catalog import build, PINS

FORMAT="LIBRARY-WORKFLOW-ARCHIVE-INDEX/0.1"
VERSION="workflow/v0.1"
MAX_INDEX=64*1024


def snapshot():
    files={};variants=[]
    for variant in PINS:
        raw=build(variant)
        doc=read_json(raw)
        path=f"packets/{variant}.json"
        files[path]=raw
        variants.append({"variant":variant,"path":path,"sha256":digest(raw),"size_bytes":len(raw),
            "archived_plan_status":doc["archived_plan_status"],"archived_counts":doc["archived_counts"],
            "archived_decisions":doc["archived_decisions"],"library_claim_context_only":doc["library_claim_context_only"]})
    files["index.json"]=encode({"format":FORMAT,"variants":variants,"actual_workflow_replayed_by_api":False,
        "canonical_promotion_authorized":False,"scientific_truth_established":False,
        "limitations":["Exact reviewed workflow archive transport only.",
                       "A NOT_RUN decision remains a deliberate workflow routing outcome.",
                       "Actual AXIOM replay requires a separate trusted local verifier."]})
    require(len(files["index.json"])<=MAX_INDEX,"workflow index too large")
    return files


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    try:
        target=args.destination.resolve()
        require(not target.exists() and not target.is_relative_to(ROOT) and not args.destination.is_symlink()
                and target.parent.is_dir(),"choose new output directory outside repository")
        files=snapshot()
        target.mkdir()
        for name,raw in sorted(files.items()):
            path=target/VERSION/name
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as stream:stream.write(raw)
        sys.stdout.buffer.write(encode({"format":FORMAT,"index_sha256":digest(files["index.json"]),"files":len(files),"variants":2}))
    except (OSError,ValueError,TypeError,KeyError) as exc:
        parser.exit(2,f"Workflow export rejected: {exc}\n")

if __name__=="__main__":main()
