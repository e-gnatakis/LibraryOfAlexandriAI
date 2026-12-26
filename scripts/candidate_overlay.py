#!/usr/bin/env python3
"""Discover three pinned local unreviewed candidates without registry admission."""
import argparse
import sys
from inspect_evidence import ROOT, checked, read_json, require
import candidate_intake as intake
import candidate_review as review
import codata_metrology as metrology

PINS = {
    "examples/candidate-intake/noaa-monthly.json": "4fb741b1f299fa0595b078c6cfb2d02a6d45a7d10dd266bd54bd2c581f390046",
    "examples/candidate-intake/generic-pending.json": "65219922da5a9cd9dca422007de492e9d6840ab3c793c2858c1563982936714e",
    "examples/candidate-intake/example-review-queue.json": "1e887ee8aa0107a92ed851ae76331cbec0c64914eb403c286560715cfe8bd72b",
    "examples/candidate-review/noaa-handoff.json": "25c1ba8dcc3bb580221f374f9dd25bda87e58db9849a5c4d5dceb440f1b84296",
    "examples/candidate-review/generic-defer.json": "d72c6b41e2a84b8b60d210ee39614465b9dea1673268949bc80a87277d1408c7",
    "examples/candidate-review/example-history.json": "4dda65db1a5344a33692b8ada97c11e816f8ea1ff9b0f94584e1d8d59bc30e0a",
    "examples/codata-metrology/candidate.json": "4f9dc7a2d9fe064dc898671990d4442a209ff37451929c9ea299418247200980",
    "examples/codata-metrology/candidate-queue.json": "df86dd2f88659e7ec077e5f0bc789aa9cd350e9ac6f248a5a197c65d51b0c896",
    "examples/codata-metrology/result.json": "20c6d27b1492a29ecb4944c04d0a733d192851b85548e597094874421ccfdfd8",
}
INTAKE = "examples/candidate-intake/"
REVIEW = "examples/candidate-review/"
CODATA = "examples/codata-metrology/"
CODATA_ID = "codata2022-proton-electron-ratio-rounding-consistency"


def snapshot():
    """Reconstruct all pinned artifacts and enforce global candidate/evidence uniqueness."""
    raw = {p: checked(ROOT, p, digest) for p, digest in PINS.items()}
    original = [raw[INTAKE + p] for p in ("noaa-monthly.json", "generic-pending.json")]
    codata = [raw[CODATA + "candidate.json"]]
    all_rows = intake.queue(original + codata)["rows"]
    old_queue = raw[INTAKE + "example-review-queue.json"]
    new_queue = raw[CODATA + "candidate-queue.json"]
    require(old_queue == intake.encode(intake.queue(original)), "candidate queue reconstruction differs")
    require(new_queue == intake.encode(intake.queue(codata)), "CODATA queue reconstruction differs")
    hist_path = REVIEW + "example-history.json"
    hist = review.history(original, old_queue, PINS[INTAKE + "example-review-queue.json"],
                          [raw[REVIEW + p] for p in ("noaa-handoff.json", "generic-defer.json")])
    require(raw[hist_path] == intake.encode(hist), "synthetic history reconstruction differs")
    decisions = {d["declaration"]["candidate_id"]: d for d in hist["decisions"]}
    report_path = CODATA + "result.json"
    report = metrology.calculate()
    require(raw[report_path] == intake.encode(report), "separate CODATA calculation reconstruction differs")
    require(len(all_rows) == 3 and CODATA_ID in {r["candidate"]["id"] for r in all_rows}, "unexpected overlay candidates")
    rows = []
    for r in all_rows:
        c = r["candidate"]
        cid = c["id"]
        is_codata = cid == CODATA_ID
        queue_path = CODATA + "candidate-queue.json" if is_codata else INTAKE + "example-review-queue.json"
        require(r["review_status"] == "UNREVIEWED" and not r["canonical_promotion_authorized"], "unexpected admission status")
        if is_codata:
            require(len(c["evidence"]) == 1 and c["evidence"][0]["artifact_sha256"] == report["source_sha256"], "CODATA source association differs")
            require(r["calculation"]["state"] == "NOT_PERFORMED" and report["candidate_review_status"] == "UNREVIEWED", "unexpected CODATA status")
        decision = decisions.get(cid)
        require((decision is None) == is_codata, "unexpected historic review decision")
        if decision is not None:
            require(decision["declaration"]["declaration_kind"] == "synthetic_test" and not decision["reviewer_authenticated"] and not decision["scientific_review_performed"], "unexpected review authority")
        rows.append({**r, "queue_artifact": {"path": queue_path, "sha256": PINS[queue_path]},
                     "synthetic_review_history": None if decision is None else {"path": hist_path, "sha256": PINS[hist_path], "latest_decision": decision},
                     "separate_scoped_calculation": {"path": report_path, "sha256": PINS[report_path], "report": report} if is_codata else None})
    return sorted(rows, key=lambda r: r["candidate"]["id"])


def search_fields(row):
    """Only explicit source/claim fields; no implicit search over control/status text."""
    c = row["candidate"]
    result = {f"candidate.{k}": c[k] for k in ("id", "title", "claim", "scope", "provenance") if c[k] is not None}
    for i, evidence in enumerate(c["evidence"]):
        for k in ("id", "url", "locator", "supports", "license_declared", "license_source_url", "artifact_sha256"):
            if evidence[k] is not None:
                result[f"candidate.evidence[{i}].{k}"] = evidence[k]
    for i, value in enumerate(row["obligations"]):
        result[f"obligations[{i}]"] = value
    return result


def query(candidate_id=None, literal=None):
    require(candidate_id is None or literal is None, "choose candidate ID or literal query")
    for value in (candidate_id, literal):
        if value is not None:
            require(isinstance(value, str) and 1 <= len(value) <= 256 and bool(value.strip()), "invalid query length")
            intake.safe_text(value)
    rows = snapshot()
    if candidate_id is not None:
        require(candidate_id in {r["candidate"]["id"] for r in rows}, "unknown candidate ID")
        rows = [r for r in rows if r["candidate"]["id"] == candidate_id]
    matched = []
    for row in rows:
        fields = search_fields(row)
        paths = sorted(k for k, v in fields.items() if literal is not None and literal.casefold() in v.casefold())
        if literal is None or paths:
            matched.append({**row, "matched_fields": paths})
    return {"format": "LIBRARY-CANDIDATE-DISCOVERY/0.1", "query": {"candidate_id": candidate_id, "literal": literal},
            "catalog_scope": "Three fixed local archived candidate submissions; no arbitrary queue import.",
            "artifact_integrity_checked": True, "source_authenticated": False,
            "scientific_review_performed": False, "canonical_promotion_authorized": False,
            "registry_mutated": False, "graph_relations_inferred": False, "network_used": False,
            "source_artifact_pins": PINS, "rows": matched}


def render(doc):
    lines = ["Local candidate discovery — UNREVIEWED submissions, not canonical scientific records",
             f"Matches: {len(doc['rows'])} of 3 fixed archived candidates", "Artifact integrity checked; source authentication and scientific review not performed."]
    for r in doc["rows"]:
        c = r["candidate"]
        lines += ["", f"{c['id']} — {c['title']}", f"Submitted claim: {c['claim']}", f"Scope: {c['scope']}",
                  f"Declared provenance: {c['provenance'] or 'not supplied'}", f"Candidate review: {r['review_status']}",
                  f"Intake calculation: {r['calculation']['state']}"]
        if "actual_difference_ppm" in r["calculation"]:
            lines.append(f"Scoped NOAA monthly arithmetic: {r['calculation']['actual_difference_ppm']} ppm (annual comparison: {r['calculation']['existing_annual_difference_ppm']} ppm)")
        for e in c["evidence"]:
            lines += [f"Evidence: {e['id']} — {e['url']}", f"  Supports: {e['supports']}", f"  Locator: {e['locator'] or 'not supplied'}",
                      f"  Artifact SHA-256: {e['artifact_sha256'] or 'not supplied'}", f"  Source-declared license: {e['license_declared'] or 'not supplied'} (not independently verified)",
                      f"  Terms URL: {e['license_source_url'] or 'not supplied'}"]
        if r["synthetic_review_history"] is not None:
            d = r["synthetic_review_history"]["latest_decision"]["declaration"]
            lines += [f"Synthetic example disposition (not actual review): {d['disposition']}", f"  Declared reason: {d['reason']}"]
        else:
            lines.append("Synthetic example disposition: none")
        if r["separate_scoped_calculation"] is not None:
            a = r["separate_scoped_calculation"]
            lines += [f"Separate calculation: {a['report']['rounding_consistency']}; synthetic negative control: {a['report']['negative_control']}",
                      f"  Archived result: {a['path']} ({a['sha256']})", "  Numerical display rounding only; not uncertainty propagation or new measurement."]
        lines += [f"OPEN obligation: {x}" for x in r["obligations"]]
        lines += [f"Limitation: {x}" for x in c["limitations"]]
        if r["matched_fields"]:
            lines.append("Matched fields: " + ", ".join(r["matched_fields"]))
        lines.append(f"Pinned queue: {r['queue_artifact']['path']} ({r['queue_artifact']['sha256']})")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--id")
    group.add_argument("--query")
    parser.add_argument("--json", action="store_true", help="Stable machine-readable output")
    args = parser.parse_args()
    try:
        result = query(args.id, args.query)
        if args.json:
            sys.stdout.buffer.write(intake.encode(result))
        else:
            print(render(result), end="")
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f"Candidate overlay unavailable: {exc}\n")


if __name__ == "__main__":
    main()
