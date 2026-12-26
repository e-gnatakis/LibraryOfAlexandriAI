#!/usr/bin/env python3
"""Resolve exact cross-candidate report references in the pinned public catalog."""
import argparse
import sys

import candidate_intake as intake
from inspect_evidence import ROOT, require
from research_candidate_catalog import catalog
from jsonschema import ValidationError


def candidate_role(row):
    return {"candidate_id": row["candidate"]["id"],
            "candidate_sha256": row["archive"]["sha256"],
            "review_status": row["review_status"],
            "calculation_status": row["calculation_status"]}


def resolve(view, selector):
    """Project roles from a complete, already validated catalog; no source fetch."""
    rows = view["claims"]
    require(any(row["candidate"]["id"] == selector for row in rows),
            "unknown exact catalog candidate ID")
    outgoing, incoming = [], []
    for row in rows:
        consumer = candidate_role(row)
        for evidence in sorted(row["candidate"]["evidence"], key=lambda item: item["id"]):
            digest = evidence["artifact_sha256"]
            providers = []
            if digest is not None:
                for other in rows:
                    if row["candidate"]["id"] == other["candidate"]["id"]:
                        continue
                    for report in other["reports"]:
                        if (digest, evidence["url"]) == (report["sha256"], report["source_url"]):
                            providers.append({**candidate_role(other), "role": "archived_report",
                                              "evidence_id": report["evidence_id"],
                                              "recorded_scope": report["recorded_scope"],
                                              "status": report["status"],
                                              "replayed_by_view": report["replayed_by_view"]})
            providers.sort(key=lambda item: (item["candidate_id"], item["evidence_id"]))
            reference = {"declared_reference": {**consumer, "role": "declared_evidence",
                                                 "evidence_id": evidence["id"],
                                                 "evidence_type": evidence["type"],
                                                 "recorded_scope": evidence["supports"]},
                         "artifact_sha256": digest, "source_url": evidence["url"],
                         "match_status": ("NO_DIGEST" if digest is None else
                                          "NO_CROSS_CANDIDATE_MATCH" if not providers else
                                          "EXACT_REFERENCE_MATCH" if len(providers) == 1 else
                                          "AMBIGUOUS_REFERENCE_MATCH"),
                         "archived_reports": providers}
            if consumer["candidate_id"] == selector:
                outgoing.append(reference)
            if any(provider["candidate_id"] == selector for provider in providers):
                incoming.append(reference)
    selected = next(row for row in rows if row["candidate"]["id"] == selector)
    return {"format": "LIBRARY-CANDIDATE-REPORT-REFERENCES/0.1",
            "manifest_sha256": view["manifest_sha256"],
            "selected_candidate": candidate_role(selected),
            "status": "MATCHES_PRESENT" if incoming or any(r["archived_reports"] for r in outgoing)
                      else "NO_CROSS_CANDIDATE_MATCH",
            "outgoing_declared_evidence": outgoing, "incoming_report_references": incoming,
            "report_replay_performed": False, "network_used": False,
            "registry_mutated": False, "scientific_dependency_inferred": False,
            "scientific_truth_established": False, "canonical_promotion_authorized": False,
            "source_identity_authenticated": False,
            "limitations": ["Exact declared digest AND source URL equality against other catalog rows only.",
                            "Same-candidate archives are excluded; shared report references do not establish claim dependency or validity.",
                            "Missing digest or cross-candidate match does not establish missing evidence elsewhere.",
                            "Ambiguity is retained; no preferred archive or proof is inferred.",
                            "Archived report bytes are checked by the existing catalog, not executed or authenticated."]}


def references(selector, root=ROOT):
    return resolve(catalog(root), selector)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate_id", help="exact public catalog candidate ID")
    args = parser.parse_args()
    try:
        sys.stdout.buffer.write(intake.encode(references(args.candidate_id)))
    except (ValueError, KeyError, TypeError, OSError, ValidationError, RecursionError):
        parser.exit(2, "Candidate report references refused: unknown selector or invalid pinned catalog.\n")


if __name__ == "__main__":
    main()
