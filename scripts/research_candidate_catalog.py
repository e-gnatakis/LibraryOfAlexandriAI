#!/usr/bin/env python3
"""Read-only search of explicitly pinned research candidates; never replay reports."""
import argparse
import re
import sys
from pathlib import PurePosixPath

from jsonschema import ValidationError

import candidate_intake as intake
from inspect_evidence import ROOT, checked, read_json, require
import manual_bibliography as bibliography

MANIFEST = "examples/research-candidate-catalog.json"
PIN = "7bb4f2384bff85d958b5c0078eb86807058afdd7b19a15589061be4c190a6cd0"


def catalog(root=ROOT, query=""):
    manifest = read_json(checked(root, MANIFEST, PIN))
    require(manifest["format"] == "LIBRARY-RESEARCH-CANDIDATE-CATALOG-MANIFEST/0.1",
            "manifest format mismatch")
    seen_paths = set()

    def asset(ref):
        path = ref["path"]
        rel = PurePosixPath(path)
        require(len(rel.parts) == 3 and rel.parts[:2] in (
            ("examples", "manual-paper-candidates"), ("examples", "manual-bibliography"))
            and re.fullmatch(r"[a-z0-9-]+\.json", rel.name) and str(rel) == path,
            "unlisted directory or unsafe catalog path")
        require(path not in seen_paths, "duplicate catalog path")
        seen_paths.add(path)
        return checked(root, path, ref["sha256"])

    papers = {}
    modern = []

    def add_paper(row):
        identity = row["identity"]
        require(identity not in papers, "duplicate bibliographic identity")
        papers[identity] = row

    for ref in manifest["bibliography"]:
        raw = asset(ref)
        note = read_json(raw)
        if note["format"] == bibliography.FORMAT:
            modern.append(raw)
            row = read_json(bibliography.build([raw]))["papers"][0]
            add_paper({**row, "archive": ref})
        else:
            # Older two immutable, separately reviewed notes predate the generic
            # 0.2 schema. Preserve their precision (date only) and distinct versions.
            require(note["format"] == "LIBRARY-MANUAL-BIBLIOGRAPHIC-NOTE/0.1"
                    and note["status"] == "DISCOVERED", "unsupported legacy note")
            for version in note.get("versions", [note]):
                identity = version["identity"]
                require(re.fullmatch(r"(doi:10\.\S+|arxiv:[0-9]{4}\.[0-9]{4,5}v[1-9][0-9]*)", identity),
                        "legacy note requires exact paper/version identity")
                observation = {"identity": identity, "title": version["title"],
                               "authors": note["authors"], "observed_utc_date": note["observed_utc_date"],
                               "discovery_method": note["discovery_method"]}
                if "versions" in note:
                    observation.update(submitted_utc=version["submitted_utc"], url=version["url"],
                                       article_license=note["article_license"],
                                       article_license_url=note["article_license_url"],
                                       declared_doi=note["declared_doi"],
                                       abstract_reported_ramsey_value=version["abstract_reported_ramsey_value"])
                else:
                    observation.update(dates=note["dates"], sources=note["sources"])
                add_paper({"identity": identity, "status": "DISCOVERED", "claim_status": None,
                           "calculation_status": "NOT_PERFORMED", "observations": [observation],
                           "archive": ref, "peer_review_status": None, "retraction_status": None})
    if modern:
        bibliography.build(modern)

    raw_claims = [asset(entry["claim"]) for entry in manifest["claims"]]
    require(all(read_json(raw)["profile"] == "generic" for raw in raw_claims),
            "catalog only supports nonexecuting generic intake")
    queue = intake.queue(raw_claims)
    claims = []
    for entry, row in zip(manifest["claims"], queue["rows"], strict=True):
        candidate = row["candidate"]
        require(candidate["profile"] == "generic" and row["calculation"]["state"] == "NOT_PERFORMED",
                "catalog only supports nonexecuting generic intake")
        contexts = entry["context"]
        ids = [link["identity"] for link in contexts]
        require(len(set(ids)) == len(ids) and all(i in papers for i in ids),
                "duplicate or unknown context identity")
        reports = []
        for ref in entry["reports"]:
            raw = asset(ref)
            matches = [ev for ev in candidate["evidence"]
                       if ev["artifact_sha256"] == ref["sha256"]]
            require(len(matches) == 1, "report must bind one declared evidence item")
            require(isinstance(read_json(raw), dict), "report is not a JSON object")
            reports.append({**ref, "evidence_id": matches[0]["id"],
                            "source_url": matches[0]["url"], "recorded_scope": matches[0]["supports"],
                            "status": "ARCHIVED_SCOPED_RESULT", "replayed_by_view": False})
        claims.append({"candidate": candidate, "archive": entry["claim"],
                       "review_status": row["review_status"], "calculation_status": row["calculation"]["state"],
                       "bibliographic_context": contexts, "reports": reports,
                       "canonical_promotion_authorized": False})

    def matches(row):
        return query.casefold() in intake.encode(row).decode().casefold()

    require(isinstance(query, str) and len(query) <= 256, "query length bound")
    # Context is a search/navigation aid, not a graph relation or inferred claim.
    selected_papers = [p for p in papers.values() if matches(p)]
    selected_ids = {p["identity"] for p in selected_papers}
    selected_claims = [c for c in claims if matches(c) or any(
        link["identity"] in selected_ids for link in c["bibliographic_context"])]
    return {"format": "LIBRARY-RESEARCH-CANDIDATE-CATALOG/0.1", "manifest_sha256": PIN,
            "query": query, "bibliography": sorted(selected_papers, key=lambda p:p["identity"]),
            "claims": sorted(selected_claims, key=lambda c:c["candidate"]["id"]),
            "coverage": {"bibliographic_identities": len(papers), "claim_candidates": len(claims)},
            "network_used": False, "report_replay_performed": False, "registry_mutated": False,
            "scientific_truth_established": False, "canonical_promotion_authorized": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="", help="case-insensitive substring in recorded fields")
    args = parser.parse_args()
    try:
        sys.stdout.buffer.write(intake.encode(catalog(query=args.query)))
    except (ValueError, KeyError, TypeError, OSError, ValidationError, RecursionError):
        parser.exit(2, "Research candidate catalog refused: invalid local artifact, scope or pin.\n")


if __name__ == "__main__":
    main()
