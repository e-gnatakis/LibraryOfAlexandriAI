"""Generate exact reviewed archive-only workflow explorer data."""
import argparse
from hashlib import sha256
from pathlib import Path
from inspect_evidence import ROOT,read_json
from claim_research_packet import encode,digest
from mixed_workflow_catalog import build, PINS, BASE

OUTPUT=ROOT/"web/workflow-review.json"


def render():
    variants=[]
    for variant in PINS:
        raw=build(variant)
        doc=read_json(raw)
        artifacts=[{k:a[k] for k in ("path","sha256","size_bytes")} for a in doc["artifacts"]]
        artifacts.append({"path":BASE+variant+"/packet.json","sha256":digest(raw),"size_bytes":len(raw)})
        variants.append({"variant":variant,"archived_plan_status":doc["archived_plan_status"],
            "archived_counts":doc["archived_counts"],"archived_decisions":doc["archived_decisions"],
            "source_case_mapping":[{k:row[k] for k in ("step_id","source_claim_context_only","method","claim_id",
                "expected_status","synthetic_negative","archived_state","archived_decision_status","blocked_by",
                "artifact","record","report","source_sha256","design_sha256","manifest_sha256")} for row in doc["source_case_mapping"]],
            "artifacts":artifacts,"axiom_replay_revision":doc["axiom_replay_revision"],
            "axiom_replay_tree":doc["axiom_replay_tree"],"plan_schema_sha256":doc["plan_schema_sha256"],
            "receipt_schema_sha256":doc["receipt_schema_sha256"]})
    return encode({"format":"LIBRARY-WORKFLOW-EXPLORER/0.1","variants":variants,
        "actual_workflow_replayed_by_ui":False,"canonical_promotion_authorized":False,"scientific_truth_established":False})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    expected=render();pin=sha256(expected).hexdigest()
    if args.check:
        if OUTPUT.read_bytes()!=expected or ('const WORKFLOW_REVIEW_SHA256 = "'+pin+'";') not in (ROOT/"web/workflows.js").read_text():
            parser.exit(1,"Workflow explorer snapshot or browser pin drift\n")
        print("Workflow explorer snapshot matches fixed archive")
    else:
        OUTPUT.write_bytes(expected);print(pin)

if __name__=="__main__":main()
