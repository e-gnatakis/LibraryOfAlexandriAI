"""Verify the frozen NOAA graph and local artifacts without running any analysis."""
import argparse
import json
import sys
from pathlib import Path

from export_claim_evidence import (FORMAT, LIMITS, ROOT, canonical, digest, index_unique,
                                   read_json, read_local, require, source_snapshot)

NOAA = "claim-noaa-marine-co2-decade-contrast"


def check_noaa(entities, edges):
    """Check only the three local artifacts bound by this registry claim."""
    dataset = "artifact-noaa-global-co2-pinned"
    report = "artifact-noaa-global-co2-report"
    links = {(edge["subject"], edge["predicate"], edge["object"]) for edge in edges}
    require({(NOAA, "depends_on", dataset), (report, "supports", NOAA)} <= links,
            "missing NOAA evidence link")
    pins = entities[dataset]["source_sha256"]
    require(isinstance(pins, dict) and set(pins) == {"co2_annmean_gl.csv", "co2_mm_gl.csv"},
            "unexpected NOAA input set")
    # Paths come only from this fixed set, never from a received bundle.
    for name, pin in sorted({**pins, "result.json": entities[report]["sha256"]}.items()):
        raw = read_local(ROOT, "data/noaa-co2/" + name)
        require(digest(raw) == pin, f"NOAA artifact mismatch: {name}")
        if name == "result.json":
            result = read_json(raw)
            require(isinstance(result, dict) and result.get("source_sha256") == pins,
                    "NOAA report references different inputs")


def export_noaa(selector):
    docs, sources = source_snapshot()
    entities = index_unique(docs["entities"], "id")
    claim = entities[NOAA]
    key = "noaa-marine-co2-decade-contrast"
    require(selector in (NOAA, key) and claim["discovery_id"] == key and claim["type"] == "claim",
            "expected the registered NOAA decade contrast")
    discovery = index_unique(docs["discoveries"], "id")[key]
    relations = index_unique(docs["relations"], "id")
    edges = [e for e in relations.values() if NOAA in (e["subject"], e["object"])]
    endpoints = {e[k] for e in edges for k in ("subject", "object")} - {NOAA}
    records = index_unique(docs["verification-records"], "record_id")
    bound = [row for row in records.values()
             if row["claim"]["reference"] == {"kind": "library_entity", "value": NOAA}]
    check_noaa(entities, edges)
    # This profile preserves the exact original dossier for one graph snapshot.
    # Fail on drift instead of silently omitting newly registered evidence.
    dossier = {"format": FORMAT, "claim_entity": claim, "discovery": discovery,
               "direct_relations": sorted(edges, key=lambda e: e["id"]),
               "connected_entities": [entities[k] for k in sorted(endpoints)],
               "registry_sources": sources, "experimental_source_files": [],
               "canonical_records_for_claim": bound, "canonical_records_in_registry": len(records),
               "staged_evidence": {"exact_target": [], "topic_only": []},
               "preserved_replay": None, "canonical_promotion_authorized": False, "limitations": LIMITS}
    require(source_snapshot()[1] == sources, "registry changed during export")
    require(digest(encode(dossier)) == "f991af4ebf227c66b66f7a46a6fc5ad06ba815a8adf6c7ca3080bf08775f73ae",
            "different registry snapshot, review this frozen profile before updating it")
    return dossier


def encode(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("export", "verify"):
        command = sub.add_parser(name)
        command.add_argument("claim")
        if name == "verify":
            command.add_argument("bundle", type=Path)
    args = parser.parse_args()
    try:
        result = export_noaa(args.claim)
        if args.action == "verify":
            incoming = read_json(read_local(args.bundle.parent, args.bundle.name))
            require(canonical(incoming) == canonical(result), "bundle differs from current local snapshot")
            result = {"status": "MATCHES_LOCAL_SNAPSHOT", "claim_id": NOAA, "format": FORMAT,
                      "artifacts_verified": True, "calculation_reproduced": False,
                      "independent_replication_performed": False, "preserved_replay_performed": False,
                      "truth_established": False, "canonical_promotion_authorized": False}
        sys.stdout.buffer.write(encode(result))
    except (OSError, KeyError, TypeError, ValueError, RecursionError) as exc:
        parser.exit(2, f"NOAA evidence check failed: {exc}\n")


if __name__ == "__main__":
    main()
