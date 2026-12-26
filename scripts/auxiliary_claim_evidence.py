"""Reviewed fixed noncanonical auxiliary evidence profile (NOAA finite transfer)."""
from build_claim_export import file_record
from inspect_evidence import ROOT, checked, read_json, require

CLAIM = "claim-noaa-marine-co2-decade-contrast"
PREFIX = "auxiliary/noaa-finite/"
ARCHIVE = "experiments/finite-noaa/archive/"
MANIFEST_PIN = "53b0a543c56719575a3f7ee018e7a7c11e52181da1c20db69ec83d83efab2033"
REPLAY_PIN = "0e7646bc6d5c6e8d34ae8ffab25cd4865c5f5863f2a4bf2afbbdc599f6c64cbe"
SOURCE_PIN = "7b40c6d4f208baa44259e6baafaaa3f878c6e51db3dd77b08055379f35ad0d7c"
AXIOM_COMMIT = "776a94f6e119a48ecef44ca7b8fa853251359c0f"
OUTCOMES = [
    {"claim_id":"noaa-annual-difference-millippm-accepted","status":"ACCEPTED","synthetic_negative":False},
    {"claim_id":"noaa-annual-difference-millippm-negative","status":"REJECTED","synthetic_negative":True},
]


def known_bundle():
    # Fixed paths, not paths chosen by untrusted received records or a server.
    raw = checked(ROOT, ARCHIVE+"manifest.json", MANIFEST_PIN)
    manifest = read_json(raw)
    expected = {name for case in ("accepted","negative") for name in
                (case+"-assertion.json",case+"/record.json",case+"/report.json")}
    require(set(manifest["files"])==expected and manifest["source_sha256"]==SOURCE_PIN
            and manifest["axiom_commit"]==AXIOM_COMMIT
            and manifest["canonical_promotion_authorized"] is False, "unexpected reviewed manifest scope")
    files = {PREFIX+"manifest.json":raw,
             PREFIX+"replay.json":checked(ROOT,"experiments/finite-noaa/replay.json",REPLAY_PIN)}
    for path in sorted(expected):
        files[PREFIX+path]=checked(ROOT,ARCHIVE+path,manifest["files"][path])
    descriptor = {"type":"axiom_portable_finite_cvr_transfer","profile":"LIBRARY-NOAA-FINITE-AUXILIARY/0.1",
                  "claim_id":CLAIM,"relation":"derived_arithmetic_only","manifest_sha256":MANIFEST_PIN,
                  "source_sha256":SOURCE_PIN,"producer_commit":AXIOM_COMMIT,"outcomes":OUTCOMES,
                  "files":[file_record(path,raw) for path,raw in sorted(files.items())],
                  "raw_measurement_replication":False,"canonical_promotion_authorized":False,
                  "replay_performed_by_api":False}
    return descriptor,files
