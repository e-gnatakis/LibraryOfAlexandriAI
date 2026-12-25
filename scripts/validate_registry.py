#!/usr/bin/env python3
"""Validate Library of AlexandriAI registries with semantic and JSON Schema checks."""
import json
from graphlib import CycleError, TopologicalSorter
import re
import sys
from datetime import date, datetime
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry"
SCHEMA_PATH = REGISTRY / "schema.json"
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RECORD_STATUSES = {"candidate", "under_review", "reviewed", "disputed", "superseded", "rejected"}
PUBLICATION_STATUSES = {"unknown", "preprint", "peer_reviewed", "corrected", "retracted", "withdrawn"}
ENTITY_TYPES = {"repository", "paper", "claim", "artifact", "dataset", "experiment", "review", "person", "organization"}
LICENSE_STATUSES = {"unknown", "confirmed", "mixed", "confirmed_with_restrictions"}
RELATION_TYPE_PAIRS = {
    "reports": {("paper", "claim")},
    "accompanies": {("repository", "paper")},
    "provides_verification_material_for": {("artifact", "claim")},
    "supported_by": {("claim", "paper")},
    "builds_on": {("repository", "repository")},
    "implements": {("repository", "paper")},
    "independently_assesses": {("paper", "claim")},
    "documents_scheme_for": {("repository", "claim")},
    "proves_lower_bound_for": {("paper", "claim")},
    "constrains_lower_side_of_interval_for": {("claim", "claim")},
    "proves_local_optimality_for": {("paper", "claim")},
    "constrains_search_near": {("claim", "claim")},
    "accompanied_by": {("paper", "artifact")},
    "contains": {("artifact", "dataset")},
    "depends_on": {("claim", "artifact"), ("claim", "claim")},
    "supports": {("artifact", "claim")},
    "contradicts": {("artifact", "claim")},
}

VERIFICATION_REGISTRY = "verification-records.json"
VERIFICATION_SCHEMA = "verification-record.schema.json"

REGISTRY_FILES = (
    "repositories.json",
    "entities.json",
    "relations.json",
    "discoveries.json",
)


def load(name):
    path = REGISTRY / name
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def load_schema():
    with SCHEMA_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def schema_errors(document, schema=None, label="registry document"):
    """Return deterministic, human-readable Draft 2020-12 validation errors."""
    schema = schema if schema is not None else load_schema()
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(document),
        key=lambda error: (list(map(str, error.absolute_path)), error.message),
    )
    return [
        f"{label} at $/{'/'.join(map(str, error.absolute_path))}: {error.message}"
        for error in errors
    ]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def valid_date(value, label):
    try:
        date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label}: expected ISO date, got {value!r}")


def valid_url(value, label):
    require(isinstance(value, str) and value.startswith(("https://", "http://")), f"{label}: expected HTTP(S) URL")




def evidence_locator_errors(evidence):
    """Check selector semantics that JSON Schema cannot express portably."""
    locator = evidence.get("locator")
    if locator is None:
        return []
    if locator.get("type") == "TextPositionSelector" and locator.get("end", -1) <= locator.get("start", -1):
        return [f"{evidence['id']}: TextPositionSelector end must be greater than start"]
    return []


def discovery_evidence_errors(discovery):
    """Require pinpoint evidence before a discovery can be marked reviewed."""
    if discovery["record_status"] == "reviewed" and not any(
        evidence.get("locator") for evidence in discovery["evidence"]
    ):
        return [f"{discovery['id']}: reviewed discoveries require at least one exact evidence locator"]
    return []

REPRODUCTION_TYPES = {
    "preserved_output_comparison": "library_preserved_output_comparison",
    "factorization_identity": "library_exact_reproduction",
    "author_checks": "library_reproduction_of_author_verification_scripts",
    "single_certificate": "library_certificate_replay",
}
FORMAL_TYPES = {
    "scoped_library_check": "library_scoped_formal_check",
    "author_reported": "research_preprint",
}


def assessment_errors(discovery):
    """Check that the evidence belongs to this claim and matches the stated scope."""
    errors = []
    history = discovery["status_history"]
    dates = [entry["date"] for entry in history]
    if not history or dates != sorted(dates) or history[-1]["record_status"] != discovery["record_status"]:
        errors.append("history must be chronological and end at the current record status")
    evidence = {item["id"]: item for item in discovery["evidence"]}
    assessment = discovery["assessment"]
    for field, refs, types in (
        ("independent_reproduction", "reproduction_evidence_ids", REPRODUCTION_TYPES),
        ("formal_verification", "formal_evidence_ids", FORMAL_TYPES),
    ):
        expected = types.get(assessment[field])
        ids = assessment[refs]
        if bool(ids) != bool(expected):
            errors.append(f"{refs} inconsistent with {field}")
        for key in ids:
            item = evidence.get(key)
            if (not item or item["type"] != expected or not item.get("url")
                    or (expected and expected.startswith("library_") and not item.get("source_date"))):
                errors.append(f"{refs} references missing or incompatible evidence {key}")
    return errors


def cross_collection_errors(repositories_doc, entities_doc, relations_doc, discoveries_doc):
    """Check identity mirrors and relation endpoint types across canonical registries."""
    errors = []
    repository_records = repositories_doc["repositories"]
    entities = entities_doc["entities"]
    repository_entities = [item for item in entities if item["type"] == "repository"]

    record_urls = [item["canonical_url"] for item in repository_records]
    entity_urls = [item.get("canonical_url") for item in repository_entities]
    if len(record_urls) != len(set(record_urls)):
        errors.append("repositories.json contains duplicate canonical_url values")
    if len(entity_urls) != len(set(entity_urls)):
        errors.append("repository entities contain duplicate canonical_url values")
    if set(record_urls) != set(entity_urls):
        missing = sorted(set(record_urls) - set(entity_urls))
        extra = sorted(set(entity_urls) - set(record_urls))
        errors.append(
            f"repository/entity mirrors differ: missing entity URLs={missing}; "
            f"unmatched entity URLs={extra}"
        )

    for item in repository_records:
        license_info = item["license"]
        revision = license_info.get("source_commit")
        if revision is None:
            continue
        prefix = item["canonical_url"] + "/blob/" + revision + "/"
        sources = set(item["source_urls"])
        if not license_info["components"] or any(
                not c["source_url"].startswith(prefix)
                or c["source_url"].split("#", 1)[0] not in sources
                for c in license_info["components"]):
            errors.append(f"{item['id']}: license sources must match the pinned revision and source list")

    by_url = {item["canonical_url"]: item for item in repository_records}
    for mirror in repository_entities:
        source = by_url.get(mirror.get("canonical_url"))
        if source is None:
            continue
        expected = {key: source[key] for key in ("record_status", "areas", "last_checked")}
        expected["license_status"] = source["license"]["status"]
        for key, value in expected.items():
            if mirror.get(key) != value:
                errors.append(f"{mirror['id']}: repository mirror differs on {key}")

    claim_entities = [item for item in entities if item["type"] == "claim"]
    discovery_ids = {item["id"] for item in discoveries_doc["discoveries"]}
    mapped_discovery_ids = [item.get("discovery_id") for item in claim_entities]
    if any(not discovery_id for discovery_id in mapped_discovery_ids):
        errors.append("every claim entity must declare its discovery_id foreign key")
    if len(mapped_discovery_ids) != len(set(mapped_discovery_ids)):
        errors.append("claim entities contain duplicate discovery_id foreign keys")
    if set(mapped_discovery_ids) != discovery_ids:
        errors.append(
            "claim entity discovery_id foreign keys and discovery records differ: "
            f"unmapped discoveries={sorted(discovery_ids - set(mapped_discovery_ids))}; "
            f"unknown discovery references={sorted(set(mapped_discovery_ids) - discovery_ids)}"
        )

    entity_types = {item["id"]: item["type"] for item in entities}
    dependencies = TopologicalSorter()
    discoveries_by_id = {d["id"]: d for d in discoveries_doc["discoveries"]}
    comparisons = {}
    for relation in relations_doc["relations"]:
        if relation["predicate"] == "depends_on":
            dependencies.add(relation["subject"], relation["object"])
        if relation["predicate"] in ("supports", "contradicts"):
            comparisons.setdefault((relation["object"], relation["predicate"]), set()).update(
                relation["source_urls"])
        subject_type = entity_types.get(relation["subject"])
        object_type = entity_types.get(relation["object"])
        allowed_pairs = RELATION_TYPE_PAIRS.get(relation["predicate"])
        if allowed_pairs is None:
            errors.append(f"{relation['id']}: unknown relation predicate {relation['predicate']!r}")
        elif (subject_type, object_type) not in allowed_pairs:
            errors.append(
                f"{relation['id']}: predicate {relation['predicate']!r} does not allow "
                f"{subject_type!r} -> {object_type!r}"
            )
    try:
        dependencies.prepare()
    except CycleError:
        errors.append("circular depends_on path")
    for entity in claim_entities:
        entity_id = entity["id"]
        discovery = discoveries_by_id.get(entity.get("discovery_id"), {})
        assessment = discovery.get("assessment", {})
        if assessment.get("author_claim") != "comparison_target":
            continue
        outcome = assessment.get("details", {}).get("comparison_status")
        direction = {"ACCEPTED": "supports", "REJECTED": "contradicts"}.get(outcome)
        urls = {e["url"] for e in discovery["evidence"]
                if e["id"] in assessment.get("reproduction_evidence_ids", [])}
        if (assessment.get("independent_reproduction") != "preserved_output_comparison"
                or direction is None or not urls.intersection(comparisons.get((entity_id, direction), set()))):
            errors.append(f"{entity_id}: comparison target requires a matching evidence relation")
    return errors


def parse_timestamp(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:[.][0-9]+)?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", value, re.I):
        raise ValueError("expected an offset-aware timestamp")
    return datetime.fromisoformat(value.upper().replace("Z", "+00:00"))


def check_lean_binding(record, bindings):
    """Match the challenge and selected comparator policy to a reviewed Library claim."""
    ref = record["claim"]["reference"]
    require(ref["kind"] == "library_entity", "expected a Library claim")
    binding = bindings.get(ref["value"])
    require(binding is not None, "no reviewed Lean binding for this claim")
    verification = record["verification"]
    challenges = [s["sha256"] for s in verification["subject"] if s["role"] == "challenge"]
    require(challenges == [binding["statement_digest"]]
            and record["claim"]["statement_digest"] == challenges[0],
            "challenge does not match the reviewed statement")
    configs = {item["sha256"] for item in verification.get("configuration", [])}
    require(configs.intersection(binding["config_sha256"]), "no reviewed comparator config")
    require("report" in verification, "missing Lean report digest")



def check_canonical_admission(record, bindings):
    """Fail closed outside implemented canonical method-specific intake policy.

    This validates the declared binding and report identity, not proof execution
    or independent human review. Generic portability is intentionally separate.
    """
    verification = record["verification"]
    require(verification["backend"]["name"] == "Lean Lake comparator"
            and verification["method"] == "formal_proof",
            "canonical verification requires a supported reviewed backend and method; "
            "exact-pairs and other methods have no canonical admission policy yet")
    report = verification.get("report", {})
    require(report.get("media_type") == "application/json"
            and record["record_id"] == "cvr:lean:" + report.get("sha256", ""),
            "canonical Lean record requires the reviewed report-digest identity")
    check_lean_binding(record, bindings)


def verification_record_errors(document, schema, entities, *, require_library_claim=False):
    """Validate portable CVRs; the canonical path additionally requires a Library claim."""
    errors = []
    if not isinstance(document, dict):
        return ["verification-records.json must be an object"]
    if document.get("schema_version") != "0.1":
        errors.append("verification-records.json: schema_version must be '0.1'")
    try:
        valid_date(document.get("last_updated"), "verification-records.json.last_updated")
    except ValueError as exc:
        errors.append(str(exc))
    records = document.get("verification_records")
    if not isinstance(records, list):
        return errors + ["verification-records.json: verification_records must be an array"]

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    entity_types = {entity["id"]: entity["type"] for entity in entities}
    seen = set()
    for index, record in enumerate(records):
        record_errors = sorted(
            validator.iter_errors(record),
            key=lambda error: (list(map(str, error.absolute_path)), error.message),
        )
        errors.extend(
            f"verification-records.json record {index} at $/{'/'.join(map(str, error.absolute_path))}: {error.message}"
            for error in record_errors
        )
        if record_errors:
            continue
        record_id = record["record_id"]
        if record_id in seen:
            errors.append(f"duplicate verification record id: {record_id}")
        seen.add(record_id)
        reference = record["claim"]["reference"]
        if reference["kind"] == "library_entity":
            entity_id = reference["value"]
            if entity_types.get(entity_id) != "claim":
                errors.append(
                    f"{record_id}: Library claim reference {entity_id!r} "
                    "must resolve to an existing claim entity"
                )
        elif require_library_claim:
            errors.append(
                f"{record_id}: canonical verification registry requires a resolved Library claim "
                "(reference.kind must be library_entity)"
            )
        # jsonschema's date-time checker depends on optional packages.
        try:
            created, started, completed = (
                parse_timestamp(value) for value in (
                    record["created_at"], record["verification"]["started_at"],
                    record["verification"]["completed_at"],
                )
            )
        except ValueError:
            errors.append(f"{record_id}: invalid timestamp or missing timezone")
            continue
        if completed < started:
            errors.append(f"{record_id}: verification completes before it starts")
        if created < completed:
            errors.append(f"{record_id}: record created before verification completed")
    return errors


def main():
    schema = load_schema()
    documents = {name: load(name) for name in REGISTRY_FILES}

    # Validate every registry document against the canonical Draft 2020-12 schema.
    for name, document in documents.items():
        errors = schema_errors(document, schema=schema, label=name)
        require(not errors, "JSON Schema validation failed:\n" + "\n".join(errors[:25]))

    repositories = documents["repositories.json"]
    entities_doc = documents["entities.json"]
    relations_doc = documents["relations.json"]
    discoveries = documents["discoveries.json"]
    verification_records = load(VERIFICATION_REGISTRY)
    verification_schema = load(VERIFICATION_SCHEMA)
    verification_errors = verification_record_errors(
        verification_records, verification_schema, entities_doc["entities"], require_library_claim=True
    )
    require(not verification_errors, "Verification record validation failed:\n" + "\n".join(verification_errors[:25]))
    bindings = load("lean-bindings.json")
    for record in verification_records["verification_records"]:
        check_canonical_admission(record, bindings)
    ids = set()

    for item in repositories["repositories"]:
        rid = item["id"]
        require(ID_RE.fullmatch(rid), f"Invalid repository id: {rid}")
        require(rid not in ids, f"Duplicate id: {rid}")
        ids.add(rid)
        require(item["type"] == "repository", f"{rid}: type must be repository")
        valid_url(item["canonical_url"], f"{rid}.canonical_url")
        valid_date(item["last_checked"], f"{rid}.last_checked")
        require(item["record_status"] in RECORD_STATUSES, f"{rid}: invalid record_status")
        lic = item["license"]
        require(lic["status"] in LICENSE_STATUSES, f"{rid}: invalid license status")
        if lic["status"] == "unknown":
            require(not lic["components"], f"{rid}: unknown license must not list confirmed components")
        if lic["status"] in {"confirmed", "mixed", "confirmed_with_restrictions"}:
            require(bool(lic["components"]), f"{rid}: license components required")
        for component in lic["components"]:
            require(component.get("scope") and component.get("spdx") and component.get("source_url"), f"{rid}: incomplete license component")
            valid_url(component["source_url"], f"{rid}.license.source_url")
        for url in item["source_urls"]:
            valid_url(url, f"{rid}.source_urls")

    entity_ids = set()
    for entity in entities_doc["entities"]:
        eid = entity["id"]
        require(ID_RE.fullmatch(eid), f"Invalid entity id: {eid}")
        require(eid not in entity_ids, f"Duplicate entity id: {eid}")
        entity_ids.add(eid)
        require(entity["type"] in ENTITY_TYPES, f"{eid}: invalid entity type")
        if entity.get("canonical_url"):
            valid_url(entity["canonical_url"], f"{eid}.canonical_url")

    relation_ids = set()
    for relation in relations_doc["relations"]:
        require(relation["id"] not in relation_ids, f"Duplicate relation id: {relation['id']}")
        relation_ids.add(relation["id"])
        require(relation["subject"] in entity_ids, f"{relation['id']}: missing subject {relation['subject']}")
        require(relation["object"] in entity_ids, f"{relation['id']}: missing object {relation['object']}")
        require(relation["subject"] != relation["object"], f"{relation['id']}: self relation is not allowed")
        for url in relation["source_urls"]:
            valid_url(url, f"{relation['id']}.source_urls")

    discovery_ids = set()
    evidence_ids = set()
    for item in discoveries["discoveries"]:
        did = item["id"]
        require(did not in discovery_ids, f"Duplicate discovery id: {did}")
        discovery_ids.add(did)
        require(item["record_status"] in RECORD_STATUSES, f"{did}: invalid record_status")
        require(item["publication_status"] in PUBLICATION_STATUSES, f"{did}: invalid publication_status")
        for ev in item["evidence"]:
            require(ev["id"] not in evidence_ids, f"Duplicate evidence id: {ev['id']}")
            evidence_ids.add(ev["id"])
            valid_url(ev["url"], f"{did}.{ev['id']}.url")
            if ev.get("source_date"):
                valid_date(ev["source_date"], f"{did}.{ev['id']}.source_date")
            locator_errors = evidence_locator_errors(ev)
            require(not locator_errors, "; ".join(locator_errors))
        discovery_errors = discovery_evidence_errors(item) + assessment_errors(item)
        require(not discovery_errors, "; ".join(discovery_errors))
        for event in item["status_history"]:
            valid_date(event["date"], f"{did}.status_history.date")
            require(event["record_status"] in RECORD_STATUSES, f"{did}: invalid historical record_status")

    invariant_errors = cross_collection_errors(repositories, entities_doc, relations_doc, discoveries)
    require(not invariant_errors, "Cross-collection validation failed:\\n" + "\\n".join(invariant_errors))

    targets = sum(d["assessment"]["author_claim"] == "comparison_target"
                  for d in discoveries["discoveries"])
    print(
        f"Registry validation passed: {len(repositories['repositories'])} repositories, "
        f"{len(entities_doc['entities'])} entities, {len(relations_doc['relations'])} relations, "
        f"{len(discoveries['discoveries']) - targets} discoveries, "
        f"{targets} comparison targets (JSON Schema + semantic checks)."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        print(f"Registry validation failed: {exc}", file=sys.stderr)
        sys.exit(1)
