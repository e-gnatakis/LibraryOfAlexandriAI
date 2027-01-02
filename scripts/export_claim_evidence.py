#!/usr/bin/env python3
"""Export a deterministic, read-only claim dossier and compare it with a trusted checkout."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from inspect_evidence import ROOT, PINS, MANIFESTS, HANDOFF, inspect, read_json, read_local, require

FORMAT = "LIBRARY-CLAIM-EVIDENCE/0.1"
COLLECTIONS = ("repositories", "entities", "relations", "discoveries", "verification-records")
LIMITS = [
    "Source hashes identify local file bytes, not a publisher or scientific authority.",
    "Only explicitly registered direct edges are exported; no new relationship is inferred.",
    "Experimental topic navigation is not an exact claim binding or canonical admission.",
    "Original remote inputs and proofs are not fetched or executed by this export.",
    "Offline verification compares the dossier to the separately trusted local checkout.",
]


def canonical(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def digest(raw):
    return sha256(raw).hexdigest()


def source_snapshot():
    docs, sources = {}, []
    for name in COLLECTIONS:
        path = f"registry/{name}.json"
        raw = read_local(ROOT, path)
        document = read_json(raw)
        docs[name] = document[name.replace("-", "_")]
        sources.append({"path": path, "sha256": digest(raw),
                        "schema_version": document["schema_version"],
                        "last_updated": document["last_updated"]})
    for name in ("schema.json", "verification-record.schema.json", "lean-bindings.json"):
        path = "registry/" + name
        raw = read_local(ROOT, path)
        read_json(raw)
        sources.append({"path": path, "sha256": digest(raw),
                        "schema_version": None, "last_updated": None})
    return docs, sources


def index_unique(rows, field):
    indexed = {row[field]: row for row in rows}
    require(len(indexed) == len(rows), f"duplicate {field}")
    return indexed


def source_files(rows):
    pins = {}

    def add(path, expected):
        require(pins.setdefault(path, expected) == expected, "conflicting evidence source pins")
        raw = read_local(ROOT, path)
        require(digest(raw) == expected, f"evidence source pin mismatch: {path}")
        return raw

    for row in rows:
        evidence = row["evidence"]
        for key in ("ledger", "handoff"):
            if key in evidence:
                path = evidence[key]
                add(path, PINS[path])
        for path, expected in evidence.get("source_file_sha256", {}).items():
            add(path, expected)
        if "historical_report" in evidence:
            require(evidence["historical_report"] in pins, "historical report lacks source pin")
        if "manifest" in evidence:
            path = evidence["manifest"]
            directory = Path(path).parent
            manifest = read_json(add(path, MANIFESTS[directory.name]))
            files = evidence["local_files"]
            for local in files.values() if isinstance(files, dict) else files:
                member = Path(local).relative_to(directory).as_posix()
                add(local, manifest["member_sha256"][member])
    return [{"path": path, "sha256": pins[path]} for path in sorted(pins)]

def replay_preserved(claim_id):
    """Regenerate the frozen EXP-019 keysets and compare actual preserved values."""
    require(claim_id in ("claim-exp019-qmaps", "claim-exp019-correlations"),
            "preserved replay is only supported for one of the two EXP-019 comparison targets")
    # Optional dependency (the existing EXP-019 workflow uses requirements-ci.txt).
    from replay_exp019_bound_keys import prepare

    raw = read_local(ROOT, HANDOFF)
    require(digest(raw) == PINS[HANDOFF], "handoff source pin mismatch")
    index = read_json(raw)
    artifacts = prepare(index)
    mode = claim_id.removeprefix("claim-exp019-")
    expected = read_json(artifacts[f"{mode}/expected-keys.json"])["keys"]
    reference, candidate = [read_json(artifacts[f"{mode}/{role}.json"])["rows"]
                            for role in ("reference", "candidate")]
    require([row["key"] for row in reference] == [row["key"] for row in candidate] == expected,
            "projected keys differ")
    matched = sum(left["hex"] == right["hex"]
                  for left, right in zip(reference, candidate, strict=True))
    count = len(expected)
    status = "ACCEPTED" if matched == count else "REJECTED"
    target = index["comparisons"][mode]
    require((count, matched, count - matched, status) ==
            (target["expected"], target["matched"], target["mismatched"], target["status"]),
            "fresh preserved-value replay differs from recorded comparison")
    return {"method": "regenerated pinned EXP-019 keyset and exact projected-byte comparison",
            "expected": count, "matched": matched, "mismatched": count - matched,
            "status": status, "projected_file_sha256": {
                name: digest(data) for name, data in sorted(artifacts.items())
                if name.startswith(mode + "/")},
            "raw_strain_rerun": False, "qmap_arrays_compared": False,
            "proofs_executed": False, "truth_established": False}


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


def export_claim(selector, with_replay=False):
    docs, sources = source_snapshot()
    entities = index_unique(docs["entities"], "id")
    discoveries = index_unique(docs["discoveries"], "id")
    claims = [row for row in entities.values() if row["type"] == "claim"
              and selector in (row["id"], row.get("discovery_id"))]
    require(len(claims) == 1, "expected exactly one registered claim/discovery ID")
    claim = claims[0]
    claim_id = claim["id"]
    discovery = discoveries[claim["discovery_id"]]
    relations = index_unique(docs["relations"], "id")
    edges = [row for row in relations.values() if claim_id in (row["subject"], row["object"])]
    endpoints = {edge[field] for edge in edges for field in ("subject", "object")} - {claim_id}
    records = index_unique(docs["verification-records"], "record_id")
    bound = [row for row in records.values()
             if row["claim"]["reference"] == {"kind": "library_entity", "value": claim_id}]

    if claim_id == NOAA:
        # The EXP-019/020 inspector has no staged records for this target.
        # Keep the 0.1 dossier byte-compatible. Its two artifact entities hold the pins.
        check_noaa(entities, edges)
        rows, canonical_count = [], len(records)
    else:
        rows, canonical_count, inspected = inspect(ROOT)
        require(all(inspected[k] == docs[k] for k in inspected) and canonical_count == len(records),
                "registry changed during evidence inspection")
    exact = [row for row in rows if row["claim_id"] == claim_id]
    topic = [row for row in rows if row.get("topic_navigation_id") == claim_id
             and row["claim_id"] != claim_id]
    evidence_pins = source_files(exact + topic)
    replay = replay_preserved(claim_id) if with_replay else None
    # Detect ordinary source changes during inspection. This is not a concurrent
    # or hostile filesystem attestation; a trusted stable checkout is required.
    require(source_snapshot()[1] == sources and source_files(exact + topic) == evidence_pins,
            "source changed during export")
    if claim_id == NOAA:
        check_noaa(entities, edges)
    return {"format": FORMAT, "claim_entity": claim, "discovery": discovery,
            "direct_relations": sorted(edges, key=lambda row: row["id"]),
            "connected_entities": [entities[key] for key in sorted(endpoints)],
            "registry_sources": sources, "experimental_source_files": evidence_pins,
            "canonical_records_for_claim": sorted(bound, key=lambda row: row["record_id"]),
            "canonical_records_in_registry": canonical_count,
            "staged_evidence": {"exact_target": exact, "topic_only": topic},
            "preserved_replay": replay, "canonical_promotion_authorized": False,
            "limitations": LIMITS}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("export", "verify"):
        command = sub.add_parser(name)
        command.add_argument("claim", help="expected exact registered claim/discovery ID")
        command.add_argument("--replay-preserved", action="store_true",
                             help="recompute the EXP-019 preserved-file comparison (optional dependencies)")
        if name == "verify":
            command.add_argument("bundle", type=Path)
    args = parser.parse_args(argv)
    try:
        expected = export_claim(args.claim, args.replay_preserved)
        if args.command == "export":
            result = expected
        else:
            # No path or executable is selected from received bundle contents.
            incoming = read_json(read_local(args.bundle.parent, args.bundle.name))
            require(canonical(incoming) == canonical(expected),
                    "bundle differs from current local snapshot or replay mode")
            result = {"status": "MATCHES_LOCAL_SNAPSHOT",
                      "format": FORMAT, "claim_id": expected["claim_entity"]["id"],
                      "canonical_promotion_authorized": False, "truth_established": False,
                      "preserved_replay_performed": args.replay_preserved}
            if result["claim_id"] == NOAA:
                result.update(artifacts_verified=True, calculation_reproduced=False,
                              independent_replication_performed=False)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2))
    except (OSError, ValueError, KeyError, TypeError, ImportError, RuntimeError) as exc:
        parser.exit(2, f"Claim evidence export failed: {exc}\n")


if __name__ == "__main__":
    main()
