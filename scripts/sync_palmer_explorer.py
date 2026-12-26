"""Generate read-only Palmer auxiliary view from exact trusted local bytes."""
import argparse
from hashlib import sha256
from auxiliary_claim_catalog import PALMER, PREFIX, palmer_bundle
from inspect_evidence import ROOT, checked, read_json
from build_claim_export import encode

OUTPUT=ROOT/"web/palmer-auxiliary-review.json"
RESULT_PIN="561ad242c3a9ddca36c864307bea7f1a0fd03afea3a9ca9092f3a98243de45fb"

def render():
    descriptor, files=palmer_bundle()
    result=read_json(checked(ROOT,"data/palmer-penguins/result.json",RESULT_PIN))
    replay=read_json(files[PREFIX+"replay.json"])
    return encode({"format":"LIBRARY-PALMER-EXPLORER-AUXILIARY/0.1","claim_id":PALMER,
        "discovery_id":"palmer-penguin-sample-body-mass","citation":"Gorman, Williams & Fraser (2014)",
        "doi":"10.1371/journal.pone.0090081","source_commit":result["source_commit"],
        "source_license":result["source_license"],"source_sha256":result["source_sha256"],
        "result_sha256":RESULT_PIN,"source_rows":result["source_rows"],"complete_rows":result["complete_rows"],
        "excluded_rows":result["excluded_rows"],"species":result["species"],"descriptor":descriptor,
        "cases":[{k:c[k] for k in ("case","status","counts","counterexample","record_id")} for c in replay["cases"]],
        "raw_measurement_replication":False,"canonical_promotion_authorized":False,"replay_performed_by_ui":False})

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    expected=render();pin=sha256(expected).hexdigest()
    if args.check:
        if OUTPUT.read_bytes()!=expected or ('const PALMER_AUXILIARY_SHA256 = "'+pin+'";') not in (ROOT/"web/app.js").read_text():
            parser.exit(1,"Palmer auxiliary snapshot or browser pin drift\n")
        print("Palmer auxiliary explorer view matches pinned result and archive")
    else:
        OUTPUT.write_bytes(expected);print(pin)

if __name__=="__main__":
    main()
