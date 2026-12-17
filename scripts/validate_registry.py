#!/usr/bin/env python3
"""Validate Library of AlexandriAI registries with semantic and JSON Schema checks."""
import json
import re
import sys
from datetime import date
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
        for event in item["status_history"]:
            valid_date(event["date"], f"{did}.status_history.date")
            require(event["record_status"] in RECORD_STATUSES, f"{did}: invalid historical record_status")

    print(
        f"Registry validation passed: {len(repositories['repositories'])} repositories, "
        f"{len(entities_doc['entities'])} entities, {len(relations_doc['relations'])} relations, "
        f"{len(discoveries['discoveries'])} discoveries (JSON Schema + semantic checks)."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        print(f"Registry validation failed: {exc}", file=sys.stderr)
        sys.exit(1)
