"""Generate the read-only NOAA auxiliary evidence view from reviewed local bytes."""
import argparse
from hashlib import sha256
import json

from auxiliary_claim_evidence import known_bundle, CLAIM, PREFIX
from inspect_evidence import ROOT, checked, read_json
from build_claim_export import encode

OUTPUT = ROOT / "web/auxiliary-review.json"
CANONICAL_PIN = "c6fb299ba3b5878911cf6e6bea01a9425db286b48a47547e8467c4a979383f0a"
RESULT_PIN = "21092c7eb3e503aec589a4e7628ebc47b2995d2d2f247e51d751ecef86290faa"


def render():
    descriptor, files = known_bundle()
    result = read_json(checked(ROOT,"data/noaa-co2/result.json",RESULT_PIN))
    replay = read_json(files[PREFIX+"replay.json"])
    return encode({"format":"LIBRARY-EXPLORER-AUXILIARY/0.1",
                   "claim_id":CLAIM,"discovery_id":"noaa-marine-co2-decade-contrast",
                   "citation":"Lan, X., Tans, P. and K.W. Thoning, NOAA GML, version 2026-12",
                   "doi":"10.15138/9N0H-ZH07","license":"CC0-1.0",
                   "source_file_creation_date":result["source_file_creation_date"],
                   "source_sha256":result["source_sha256"],"result_sha256":RESULT_PIN,
                   "periods":result["periods"],"annual":result["annual"],
                   "monthly_difference_ppm":result["monthly"]["difference_ppm"],
                   "descriptor":descriptor,
                   "cases":[{"case":c["case"],"status":c["status"],"counts":c["counts"],
                             "counterexample":c["counterexample"],"record_id":c["record_id"]}
                            for c in replay["cases"]],
                   "raw_measurement_replication":False,"canonical_promotion_authorized":False,
                   "replay_performed_by_ui":False})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    expected=render()
    if args.check:
        app=(ROOT/"web/app.js").read_text()
        canonical=checked(ROOT,"registry/verification-records.json",CANONICAL_PIN)
        if (read_json(canonical)["verification_records"] or OUTPUT.read_bytes()!=expected
                or ('const CANONICAL_EMPTY_SHA256 = "'+CANONICAL_PIN+'";') not in app
                or ('const AUXILIARY_SHA256 = "'+sha256(expected).hexdigest()+'";') not in app):
            parser.exit(1,"Auxiliary explorer snapshot or browser pin drift; regenerate snapshot and update browser pin\n")
        print("Auxiliary explorer view matches pinned archive and result")
    else:
        OUTPUT.write_bytes(expected)
        print(sha256(expected).hexdigest())


if __name__=="__main__":
    main()
