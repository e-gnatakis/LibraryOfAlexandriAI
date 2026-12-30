"""Fetch the local/static claim API with an independently obtained trusted index pin."""
import argparse
from http.client import HTTPException
from hashlib import sha256
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit, urlunsplit
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request

from jsonschema import Draft202012Validator
from inspect_evidence import ROOT, read_json, read_local, require
from export_claim_evidence import canonical
from validate_registry import RELATION_TYPE_PAIRS, assessment_errors

MAX_INDEX = 2 * 1024 * 1024
MAX_DOSSIER = 16 * 1024 * 1024
HEX = re.compile(r"[0-9a-f]{64}")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def digest(raw):
    return sha256(raw).hexdigest()


def base_url(url):
    parsed = urlsplit(url)
    require(parsed.hostname and parsed.username is None and parsed.password is None
            and not parsed.query and not parsed.fragment, "invalid index URL credentials/query/fragment")
    require(parsed.scheme == "https" or (parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "::1", "localhost")),
            "HTTPS required except explicit loopback preview")
    require(parsed.path.endswith("/v0.1/index.json")
            and all(part not in (".", "..") for part in parsed.path.split("/"))
            and "%" not in parsed.path and "\\" not in parsed.path,
            "expected versioned index URL")
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path.removesuffix("index.json"), "", ""))


def get(url, expected, limit, exact_size=None):
    require(HEX.fullmatch(expected) is not None, "invalid SHA-256 pin")
    require(exact_size is None or 0 <= exact_size <= limit, "declared body too large")
    # Explicit caller-supplied endpoint, no redirects and no response-selected hosts.
    opener = build_opener(ProxyHandler({}), NoRedirect())
    request = Request(url, headers={"Accept": "application/json", "Accept-Encoding": "identity"})
    with opener.open(request, timeout=10) as response:
        require(response.status == 200 and response.geturl() == url,
                "unexpected response status or URL")
        require(response.headers.get_content_type() == "application/json", "expected JSON media type")
        require(response.headers.get("Content-Encoding", "identity") == "identity", "encoded response unsupported")
        length = response.headers.get("Content-Length")
        if length is not None:
            require(length.isdecimal() and int(length) <= limit, "invalid or oversized Content-Length")
            if exact_size is not None:
                require(int(length) == exact_size, "Content-Length differs from pin")
        raw = response.read(limit + 1)
    require(len(raw) <= limit and (exact_size is None or len(raw) == exact_size), "body size differs from pin")
    require(digest(raw) == expected, "body SHA-256 differs from pin")
    return raw


def schema_files():
    return {name: read_local(ROOT, "registry/export-schemas/" + name)
            for name in ("index.schema.json", "dossier.schema.json")}


def validate(raw, schema):
    value = read_json(raw)
    validator = Draft202012Validator(read_json(schema))
    errors = list(validator.iter_errors(value))
    require(not errors, "schema validation failed")
    return value



def validate_experimental_source_consistency(dossier):
    """Check internal path/digest bindings without accessing declared files.

    The producer gathers these paths as a unique union of the local source
    references in both staged evidence groups. A nested source digest, when
    present, must equal the corresponding digest in that union. This is a
    consistency check only, not a local file or manifest verification.
    """
    sources = dossier["experimental_source_files"]
    pins = {row["path"]: row["sha256"] for row in sources}
    require(len(pins) == len(sources), "duplicate dossier experimental source path")
    referenced, historical = set(), set()

    def add(path):
        require(isinstance(path, str) and path in pins,
                "dossier experimental source reference lacks a pin")
        referenced.add(path)

    staged = dossier["staged_evidence"]
    for row in staged["exact_target"] + staged["topic_only"]:
        evidence = row.get("evidence")
        require(isinstance(evidence, dict), "dossier staged evidence lacks source metadata")
        for key in ("ledger", "handoff"):
            if key in evidence:
                add(evidence[key])

        nested = evidence.get("source_file_sha256", {})
        require(isinstance(nested, dict), "invalid dossier nested source pins")
        for path, expected in nested.items():
            add(path)
            require(pins[path] == expected, "conflicting dossier experimental source pins")

        if "historical_report" in evidence:
            report = evidence["historical_report"]
            require(isinstance(report, str), "invalid dossier historical report path")
            historical.add(report)

        if "manifest" in evidence:
            add(evidence["manifest"])
            local = evidence.get("local_files")
            require(isinstance(local, (dict, list)), "invalid dossier manifest member references")
            for path in local.values() if isinstance(local, dict) else local:
                add(path)
        else:
            require("local_files" not in evidence, "dossier local files lack a manifest reference")

    require(historical <= referenced, "dossier historical report lacks a source pin")
    require(referenced == set(pins), "dossier experimental source pins differ from staged references")


def validate_staged_comparison_consistency(dossier):
    """Check repeated verdict/count/report/claim bindings, not source contents.

    The current comparison-target exporter includes its inspected experimental
    rows as exact-target staged evidence. A row is not a canonical verification
    record. This check covers present rows only; it cannot detect omission of
    all such rows from a newly pinned snapshot.
    """
    claim_id = dossier["claim_entity"]["id"]
    assessment = dossier["discovery"]["assessment"]
    if assessment["author_claim"] != "comparison_target":
        return
    status = assessment["details"].get("comparison_status")
    for row in dossier["staged_evidence"]["exact_target"]:
        evidence = row["evidence"]
        comparison = evidence.get("comparison")
        historic = evidence.get("historical_record")
        require(isinstance(comparison, dict) and isinstance(historic, dict),
                "dossier staged comparison lacks comparison or historical record")
        verification = historic.get("verification")
        claim = historic.get("claim")
        require(isinstance(verification, dict) and isinstance(claim, dict),
                "dossier staged comparison historical record shape")
        require(row.get("recorded_status") == comparison.get("status")
                == verification.get("status") == status,
                "dossier staged comparison verdict mismatch")
        expected, matched, mismatched = (comparison.get(key) for key in
                                         ("expected", "matched", "mismatched"))
        require(all(type(value) is int for value in (expected, matched, mismatched))
                and expected > 0 and matched >= 0 and mismatched >= 0
                and matched + mismatched == expected,
                "dossier staged comparison counts inconsistent")
        require(status == ("ACCEPTED" if mismatched == 0 else "REJECTED"),
                "dossier staged comparison counts contradict verdict")
        report = verification.get("report")
        report_sha = comparison.get("report_sha256")
        require(isinstance(report, dict) and type(report_sha) is str
                and HEX.fullmatch(report_sha) is not None
                and report.get("sha256") == report_sha,
                "dossier staged comparison report pin mismatch")
        require(claim.get("reference") == {"kind": "library_entity", "value": claim_id},
                "dossier staged comparison historical claim mismatch")


def validate_staged_relation_mirrors(dossier):
    """Compare present staged graph copies with the already checked direct graph.

    The current comparison-target exporter mirrors the selected claim's direct
    relations with their endpoint objects. Topic-only records intentionally
    carry no such edges. This checks only those internal copies, not graph
    completeness or independently identified source content.
    """
    staged = dossier["staged_evidence"]
    for row in staged["topic_only"]:
        require(row.get("recorded_relations") == [],
                "dossier topic-only staged relation mirror must be empty")
    if dossier["discovery"]["assessment"]["author_claim"] != "comparison_target":
        return
    entities = {e["id"]: e for e in [dossier["claim_entity"], *dossier["connected_entities"]]}
    expected = {r["id"]: canonical({"relation": r, "subject": entities[r["subject"]],
                                    "object": entities[r["object"]]})
                for r in dossier["direct_relations"]}
    for row in staged["exact_target"]:
        mirrors = row.get("recorded_relations")
        require(isinstance(mirrors, list), "dossier staged relation mirror shape")
        seen = set()
        for edge in mirrors:
            require(isinstance(edge, dict) and set(edge) == {"relation", "subject", "object"}
                    and isinstance(edge["relation"], dict),
                    "dossier staged relation mirror shape")
            relation_id = edge["relation"].get("id")
            require(type(relation_id) is str and relation_id in expected and relation_id not in seen,
                    "dossier staged relation mirror duplicate or unknown ID")
            require(canonical(edge) == expected[relation_id],
                    "dossier staged relation mirror content differs from direct graph")
            seen.add(relation_id)
        require(seen == set(expected), "dossier staged relation mirror missing direct edge")


def validate_dossier_consistency(dossier):
    """Check the existing registry-local invariants visible in a portable dossier.

    The caller has already checked the schema, independently pinned bytes and
    selected claim identity. This is not a full registry or evidence audit.
    """
    validate_experimental_source_consistency(dossier)
    claim = dossier["claim_entity"]
    discovery = dossier["discovery"]
    evidence = discovery["evidence"]
    require(len({item["id"] for item in evidence}) == len(evidence),
            "duplicate dossier evidence ID")
    errors = assessment_errors(discovery)
    require(not errors, "dossier assessment inconsistent with evidence or status history")

    neighbors = dossier["connected_entities"]
    entity_types = {row["id"]: row["type"] for row in [claim, *neighbors]}
    require(len(entity_types) == 1 + len(neighbors), "duplicate dossier entity ID")
    relations = dossier["direct_relations"]
    require(len({row["id"] for row in relations}) == len(relations),
            "duplicate dossier relation ID")
    endpoints = set()
    for row in relations:
        subject, obj = row["subject"], row["object"]
        require(subject != obj and claim["id"] in (subject, obj)
                and subject in entity_types and obj in entity_types,
                "dossier relation not directly incident or missing endpoint")
        pair = (entity_types[subject], entity_types[obj])
        require(pair in RELATION_TYPE_PAIRS[row["predicate"]],
                "dossier relation has incompatible endpoint types")
        endpoints.update((subject, obj))
    require(endpoints - {claim["id"]} == {row["id"] for row in neighbors},
            "dossier connected entities differ from direct relation endpoints")

    # Mirror the registry's comparison-target rule for the selected claim,
    # including the URL of the specifically referenced reproduction evidence.
    assessment = discovery["assessment"]
    if assessment["author_claim"] == "comparison_target":
        direction = {"ACCEPTED": "supports", "REJECTED": "contradicts"}.get(
            assessment["details"].get("comparison_status"))
        urls = {item["url"] for item in evidence
                if item["id"] in assessment["reproduction_evidence_ids"]}
        require(assessment["independent_reproduction"] == "preserved_output_comparison"
                and direction is not None and any(
                    row["object"] == claim["id"] and row["predicate"] == direction
                    and urls.intersection(row["source_urls"]) for row in relations),
                "dossier comparison target lacks matching evidence relation")
    validate_staged_comparison_consistency(dossier)
    validate_staged_relation_mirrors(dossier)


def fetch(url, index_sha, claim=None):
    base = base_url(url)
    schemas = schema_files()
    raw = get(url, index_sha, MAX_INDEX)
    index = validate(raw, schemas["index.schema.json"])
    # The current Library has no admitted canonical CVRs. This consumer
    # deliberately rejects future nonempty canonical snapshots until their
    # binding, identities and complete CVR schema have a reviewed contract.
    require(index["canonical_records_in_registry"] == 0,
            "nonzero canonical verification registry is unsupported by this consumer")
    schema_rows = index["schema_files"]
    require(len(schema_rows) == len(schemas) and {row["path"] for row in schema_rows} == set(schemas),
            "unexpected schema set")
    require(all(row["sha256"] == digest(schemas[row["path"]])
                and row["size_bytes"] == len(schemas[row["path"]]) for row in schema_rows),
            "index schema pins differ from trusted consumer schemas")
    rows = index["claims"]
    ids = {row["claim_id"] for row in rows}
    discoveries = {row["discovery_id"] for row in rows}
    require(rows and len(ids) == len(discoveries) == len(rows), "duplicate or empty claim IDs")
    for row in rows:
        require(ID.fullmatch(row["claim_id"]) is not None
                and row["path"] == f"claims/{row['claim_id']}.json"
                and 0 < row["size_bytes"] <= MAX_DOSSIER,
                "invalid pinned claim path or size")
    if claim is None:
        return raw
    require(claim in ids, "unknown exact claim ID")
    row = next(item for item in rows if item["claim_id"] == claim)
    raw = get(base + row["path"], row["sha256"], MAX_DOSSIER, row["size_bytes"])
    dossier = validate(raw, schemas["dossier.schema.json"])
    require(dossier["claim_entity"]["type"] == "claim"
            and dossier["claim_entity"]["id"] == claim
            and dossier["discovery"]["id"] == row["discovery_id"]
            and dossier["claim_entity"]["discovery_id"] == row["discovery_id"]
            and dossier["claim_entity"]["title"] == row["title"]
            and dossier["registry_sources"] == index["registry_sources"]
            and dossier["canonical_records_in_registry"] == index["canonical_records_in_registry"]
            and dossier["preserved_replay"] is None,
            "dossier identity, snapshot or replay mode differs from index")
    require(dossier["canonical_records_for_claim"] == [],
            "canonical records are unsupported in the zero-record registry")
    validate_dossier_consistency(dossier)
    for item in dossier["staged_evidence"]["exact_target"]:
        require(item.get("claim_id") == claim and item.get("canonical_promotion_authorized") is False,
                "unexpected exact experimental binding")
    for item in dossier["staged_evidence"]["topic_only"]:
        require(item.get("topic_navigation_id") == claim and item.get("claim_id") != claim
                and item.get("canonical_promotion_authorized") is False,
                "unexpected topic-only binding")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index_url")
    parser.add_argument("--index-sha256", required=True, help="independently trusted raw index SHA-256")
    parser.add_argument("--claim", help="exact stable claim entity ID (omit for index)")
    args = parser.parse_args()
    try:
        raw = fetch(args.index_url, args.index_sha256, args.claim)
        sys.stdout.buffer.write(raw)
    except (ValueError, KeyError, TypeError, OSError, HTTPException) as exc:
        parser.exit(2, f"Claim fetch rejected: {exc}\n")


if __name__ == "__main__":
    main()
