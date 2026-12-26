"""Finite local allowlist of reviewed auxiliary evidence; not arbitrary intake."""
from build_claim_export import file_record
from inspect_evidence import ROOT, checked, read_json, require
from auxiliary_claim_evidence import CLAIM as NOAA, known_bundle

PALMER = "claim-palmer-penguin-sample-body-mass"
PREFIX = "auxiliary/palmer-rational/"
ARCHIVE = "experiments/rational-palmer/archive/"
MANIFEST_PIN = "39068b7c1102c417e7974b079d4a0eea615d7ed3b923f53cdb9e447ff4fb2f9e"
REPLAY_PIN = "57c6596fbf57cade5e4473a8fd5018862286966479d28f202b406f9ea8bac99c"
SOURCE_PIN = "144f623143c9360fd77322a4f86acb06dc198814dbd2669724c63e6457b907bd"
PRODUCER = "3c27b6540ccd9dc2669369e99b1dd53ff4d78f56"
CASES = ("adelie-accepted","chinstrap-accepted","gentoo-accepted","gentoo-synthetic-negative")


def palmer_bundle():
    raw = checked(ROOT, ARCHIVE+"manifest.json", MANIFEST_PIN)
    manifest = read_json(raw)
    expected = {name for case in CASES for name in
                (case+"-assertion.json",case+"/record.json",case+"/report.json")}
    require(set(manifest["files"])==expected and manifest["source_sha256"]==SOURCE_PIN
            and manifest["axiom_commit"]==PRODUCER
            and manifest["canonical_promotion_authorized"] is False, "unexpected reviewed Palmer manifest")
    files = {PREFIX+"manifest.json":raw,
             PREFIX+"replay.json":checked(ROOT,"experiments/rational-palmer/replay.json",REPLAY_PIN)}
    for path in sorted(expected):
        files[PREFIX+path]=checked(ROOT,ARCHIVE+path,manifest["files"][path])
    outcomes=[{"claim_id":"palmer-"+case,"status":"REJECTED" if case.endswith("negative") else "ACCEPTED",
               "synthetic_negative":case.endswith("negative")} for case in CASES]
    descriptor={"type":"axiom_portable_rational_cvr_transfer","profile":"LIBRARY-PALMER-RATIONAL-AUXILIARY/0.1",
                "claim_id":PALMER,"relation":"derived_arithmetic_only","manifest_sha256":MANIFEST_PIN,
                "source_sha256":SOURCE_PIN,"producer_commit":PRODUCER,"outcomes":outcomes,
                "files":[file_record(path,raw) for path,raw in sorted(files.items())],
                "raw_measurement_replication":False,"canonical_promotion_authorized":False,
                "replay_performed_by_api":False}
    return descriptor,files


CATALOG = {NOAA:known_bundle,PALMER:palmer_bundle}
